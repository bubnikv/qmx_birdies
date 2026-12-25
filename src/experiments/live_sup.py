"""Live suppressor on the QMX (receive only): cleaned in real time while recording. python live_sup.py rec | plan | eval <band>"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, time, numpy as np
from fractions import Fraction as Fr
from suppress import *
from birdies import NDIV
def jobs():
    J=[]
    for b,dl in (("40m",(7000e3,7300e3)),("20m",(14000e3,14350e3)),("15m",(21000e3,21450e3))):
        c=[]
        for (p,q,N) in table(b):
            if N!=NDIV[b]: continue
            for D in(2600.,):
                lo=(q*REF+D)/p
                if dl[0]<lo+12e3<dl[1]:
                    x=[y for y in synth(table(b),lo,N) if y[0]==p]
                    if x: c.append((np.sum(abs(x[0][3])**2+abs(x[0][4])**2),p,q))
        c=sorted(c,reverse=True)[:3]
        for _,p,q in c:
            for D,tag in((2600,"first"),(2600,"again"),(3400,"new LO"),(2600,"return")): J.append((b,p,q,D,tag,6))
        J.append((b,c[0][1],c[0][2],2600,"long",90))
    return J
def live():
    from qmx import QMX
    mem=Memory(); O=[]; LONG={}
    with QMX() as q:
        for b,p,k,D,tag,sec in jobs():
            r=q.tune(round((k*REF+D)/p+12000.7)); time.sleep(.15)
            with q.lock: q.buf,q.n=[],0
            s1=Suppressor(r[0],r[1],tau=10,mode="comb",mem=mem); s2=Suppressor(r[0],r[1],tau=10,mode="line"); raw=b""; Z=[];A1=[];A2=[]; busy=0; lag=0; need=int(sec*FS)//B
            while len(Z)<need:
                with q.lock:
                    q.lock.wait_for(lambda:q.n>=B,timeout=3); raw+=b"".join(q.buf); q.buf,q.n=[],0
                while len(raw)>=B*6 and len(Z)<need:
                    x=np.frombuffer(raw[:B*6],np.uint8).reshape(-1,3).astype(np.int32); raw=raw[B*6:]; v=((x[:,0]|x[:,1]<<8|x[:,2]<<16)^0x800000)-0x800000; z=(v[0::2]+1j*v[1::2])/8388608
                    t=time.perf_counter(); A1.append(s1.process(z).astype(np.complex64)); A2.append(s2.process(z).astype(np.complex64)); busy+=time.perf_counter()-t; Z.append(z.astype(np.complex64)); lag=max(lag,len(raw)//6)
            if q.pll()!=r: raise RuntimeError("registers changed")
            s1.learn(); z,a1,a2=map(np.concatenate,(Z,A1,A2)); f=lambda a,t0,t1:score(z[int(t0*FS):int(t1*FS)],a[int(t0*FS):int(t1*FS)],s1)
            w=((.3,1.3),(3,5.8))+(((60,88),) if sec>80 else ()); R1=[f(a1,*x) for x in w]; R2=[f(a2,*x) for x in w]
            print(f"{b} p={p} q={k} D={p*r[0]-k*REF:.0f} {tag}: birdies {R1[0][0]:.0f} dBFS ({R1[0][2]} lines) | comb: "+" ".join(f"{x[1]:.0f}" for x in R1)+" dB | line: "+" ".join(f"{x[1]:.0f}" for x in R2)+f" dB | trusted {int(s1.trust.sum())}/{len(s1.f)} CPU {busy/sec:.1%} max lag {lag/48:.0f} ms flags {q.flags}",flush=True)
            if sec>80: np.savez(f"data/work/sup_{b}.npz",iq=z,lo=r[0],N=r[1])
    import json; json.dump({repr(k):[v.real,v.imag] for k,v in mem.items()},open("data/work/sup_memory.json","w")); print("SUPDONE",flush=True)
def evaluate(b):
    d=np.load(f"data/work/sup_{b}.npz"); z=d["iq"][:int(80*FS)//B*B].astype(complex); lo=float(d["lo"]); N=int(d["N"]); t=np.arange(len(z))/FS; on=t>=20; last=slice(int(55*FS),int(79*FS))
    for tau in(1,10,30):
        s,o=run(z,lo,N,tau=tau,mode="line"); r=score(z[last],o[last],s); a,nf=power(z[last],s.f[1:]); i=1+int(np.argmax(a)); f0=s.f[i]; A0=np.sqrt(a[i-1]); L=[]
        for g in(0,20):
            for df in(0,.01,.1,1):
                c=np.where(on,A0*10**(g/20)*np.exp(2j*np.pi*(f0+df)*t),0); _,o2=run(z+c,lo,N,tau=tau,mode="line"); y=(o2-o)[last]; cc=c[last]; h=np.vdot(cc,y)/np.vdot(cc,cc); left=np.sqrt(np.mean(abs(y-h*cc)**2))/A0; L.append(f"+{g}dB@{df}Hz: carrier {20*np.log10(abs(h)+1e-9):+.1f} dB, side error {20*np.log10(left+1e-9):.0f}")
        print(f"{b} tau {tau:2d} s: birdies {r[0]:.0f} dBFS, residual {r[1]:.0f} dB; strongest {f0:.0f} Hz {20*np.log10(A0):.0f} dBFS\n     "+"\n     ".join(L),flush=True)
if __name__=="__main__":
    if sys.argv[1]=="plan": J=jobs(); print(J,sum(j[5]+.6 for j in J)/60,"min")
    elif sys.argv[1]=="rec": live()
    else: evaluate(sys.argv[2])
