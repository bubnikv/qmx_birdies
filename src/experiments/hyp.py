"""Live tests of hypotheses published by others (groups.io, PA3FWM). Receive only. python hyp.py rec <test...> | plan
 teeth  : 25 MHz lines at the SAME LO with different output dividers N. Synthesizer spurs m*VCO-q*25MHz are strong only at p=m*N(-k); mixed harmonics do not care.
 suzuki : AB1WX's table for LO 21.060000 MHz: 7 divider sets, identical LO, spur spacing 25MHz/(N*c) predicted 0.95 .. 6.7 kHz
 interp : fraction 1/m + tiny: PLL / phase-interpolator (PA3FWM, 1/128 steps) spurs at multiples of 6250 Hz, where no strong 25 MHz line can be
 carrier: the same, next to a strong birdie used as test signal: phase spurs on the LO show as its sidebands, magnified p times
 band   : noise bands p*LO=k*MCLK, volume as set / zero (DAC data all zero), interleaved
 dials  : dial positions reported by others that the formula did not explain
 click  : transient after rewriting the PLL: same values / other fraction / other N"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, time, numpy as np
from fractions import Fraction as Fr
from math import gcd
from model import REF, FMOD
R=25000000; MCLK=4*FMOD
def setting(lo,N):
    f=Fr(lo)*N/R; a=f.numerator//f.denominator; g=f-a
    if g.denominator>1048575: g=g.limit_denominator(1048575)
    return N,a,g.numerator,g.denominator
def Ns(lo,n,must=()):
    e=[N for N in range(8,128,2) if 600e6<=N*lo<=900e6]; k=[e[i] for i in np.unique(np.linspace(0,len(e)-1,min(n,len(e))).round().astype(int))]
    return sorted(set(k)|{N for N in must if N in e})
TEETH=[(118,25),(126,27),(88,25),(102,29),(122,35),(124,35),(114,33),(84,34),(44,25),(62,35),(58,33),(66,37),(40,29),(65,47),(62,45),(34,29),(32,27)]
def teeth():
    for p,q in TEETH:
        lo=(Fr(q)*R+6250)/p
        for N in Ns(lo,7,(p,p+2,p-2)): yield (p,q,N),lo,setting(lo,N)
SUZ=[(30,25,34,125),(32,26,598,625),(34,28,401,625),(36,30,204,625),(38,32,7,625),(40,33,87,125),(42,35,238,625)]
def interp():
    for b,N,a in (("40m",88,24),("20m",44,24),("15m",34,28)):
        for m in (1,2,4,8,16,32,64,128,256):
            aa=a+1 if m==1 else a; lim={"40m":(6.99e6,7.28e6),"20m":(13.99e6,14.33e6),"15m":(20.99e6,21.43e6)}[b]
            for j in sorted(range(1,m+1,2),key=lambda j:abs(j/m-.5-.013)) if m>1 else [0]:
                r=aa+Fr(j,m)+Fr(1,m*4000); lo=r*R/N
                if lim[0]<lo<lim[1]: yield (b,m,j),lo,(N,aa,(r-aa).numerator,(r-aa).denominator); break
CAR=[(28,16),(28,24),(18,13),(25,14),(21,18),(19,16),(63,18),(66,19),(37,21),(30,17),(13,11),(20,17),(33,28),(26,22)]
def carrier():
    for p,q in CAR:
        g=gcd(p,q); p0,q0=p//g,q//g
        for m in (8,16,32,64,128):
            best=None
            for N in range(16,128,2):
                x=Fr(q0,p0)*N
                if not 24<=x<=36: continue
                a=int(x); 
                for j in range(int((x-a)*m)-1,int((x-a)*m)+3):
                    if not(0<j<m and j%2): continue
                    r=a+Fr(j,m)+Fr(1,m*4000); lo=r*R/N; D=float(p0*lo-q0*R); Dp=D*g
                    if 300<abs(D) and 1200<abs(Dp)<11000 and min(abs((6250/D+k)%1-.5) for k in(0,))<.42 and (best is None or abs(abs(Dp)-6000)<best[0]): best=(abs(abs(Dp)-6000),lo,(N,a,(r-a).numerator,(r-a).denominator),Dp)
            if best: yield (p,q,m,round(best[3])),best[1],best[2]
BANDS=[(17,5),(7,4),(19,11),(31,18),(7,6),(15,13),(19,14)]
DIAL=[(7059540,700),(7059540,650),(7061000,700),(18115000,700),(18115000,650),(14060080,650),(14074100,0)]
def rec(t):
    from qmx import QMX
    M=[];Z=[];t0=time.time(); rng=np.random.default_rng(3)
    with QMX() as q:
        ag=q.ask("AG"); print(t,"start; AG",ag,"FA/FB",q.saved,flush=True)
        def pl(lo,s,n,settle=.15):
            r=q.tune(round(float(lo)+12000)); r=q.set_pl(*s); z=q.grab(n,settle)
            if q.pll()!=r or abs(r[0]-float(lo))>.02: raise RuntimeError(f"registers {r} wanted {float(lo)}")
            return r,z
        try:
            if t in("teeth","suzuki","interp","carrier"):
                J=list(teeth())*2 if t=="teeth" else [((s[0],),Fr(21060000),s) for s in SUZ]*4 if t=="suzuki" else list(interp()) if t=="interp" else list(carrier())
                n={"teeth":36000,"suzuki":192000,"interp":192000,"carrier":192000}[t]
                for i in rng.permutation(len(J)):
                    k,lo,s=J[i]; r,z=pl(lo,s,n); M.append((repr(k),*r)); Z.append(z)
            if t=="band":
                on=ag[2:]; loud=int(on or 0); hi=f"AG0{loud if loud>0 else 120:03d}"
                J=[(p,k,D) for p,k in BANDS for D in (-250e3,-180e3,-130e3,-95e3,-70e3,-48e3,-28e3,-12e3,-3e3,3e3,12e3,28e3,48e3,70e3,95e3,130e3,180e3,250e3)]
                for i in rng.permutation(len(J)):
                    p,k,D=J[i]; r=q.tune(round((k*MCLK+D)/p+12000.7))
                    for g in rng.permutation(2):
                        q.cmd("AG0000" if g==0 else hi); time.sleep(.05); z=q.grab(24000,.2); M.append((repr((p,k,D,int(g))),*r)); Z.append(z)
                print("AG while testing",hi,flush=True)
            if t=="dials":
                for d,o in DIAL:
                    for st in(-10,0,10): r=q.tune(d-o+st); M.append((repr((d,o,st)),*r)); Z.append(q.grab(144000,.15))
            if t=="click":
                for d in (7074500,14074500,21094500):
                    r=q.tune(d); lo=Fr(r[0]).limit_denominator(10**7); N0=r[1]
                    A=setting(lo,N0); Bs=setting(lo+Fr(37,1),N0); C=setting(lo,N0+2 if (N0+2)*r[0]<900e6 else N0-2)
                    q.set_pl(*A); time.sleep(.3)
                    for rep in range(6):
                        for kind,s,back in (("none",None,None),("same",A,None),("fraction",Bs,A),("divider",C,A)):
                            with q.lock: q.buf,q.n=[],0
                            time.sleep(.35); 
                            if s: q.cmd("PL%d|%d|%d|%d"%s); q.dirty=True
                            time.sleep(.75)
                            with q.lock: raw=b"".join(q.buf)
                            x=np.frombuffer(raw,np.uint8)[:len(raw)//6*6].reshape(-1,3).astype(np.int32); v=((x[:,0]|x[:,1]<<8|x[:,2]<<16)^0x800000)-0x800000
                            z=((v[0::2]+1j*v[1::2])/8388608).astype(np.complex64)[:42000]; z=np.r_[z,np.zeros(42000-len(z),np.complex64)]
                            M.append((repr((d,kind,len(raw)//6)),*q.pll())); Z.append(z)
                            if back: q.set_pl(*back); time.sleep(.3)
        finally:
            if ag[2:]: q.cmd(f"AG0{int(ag[2:]):03d}"); time.sleep(.1); print("AG restored to",q.ask("AG"),flush=True)
        print(t,"flags",q.flags,flush=True)
    np.savez(f"data/work/hyp_{t}.npz",key=np.array([m[0] for m in M]),meta=np.array([m[1:] for m in M],float),iq=np.array(Z)); print(f"{t}: {len(M)} recordings {time.time()-t0:.0f}s HYPDONE",flush=True)
if __name__=="__main__":
    if sys.argv[1]=="plan":
        T=list(teeth()); print("teeth",len(T),"x2; lines",len(TEETH),"c max",max(s[3] for _,_,s in T)); I=list(interp()); print("interp",[(k,s,round(float(l))) for k,l,s in I]); C=list(carrier()); print("carrier",len(C)); [print("  ",k,s,round(float(l))) for k,l,s in C]
        for s in SUZ: assert Fr(R)*(s[1]+Fr(s[2],s[3]))/s[0]==21060000,s
        bad=[s for _,l,s in T+I+C if not(599e6<R*(s[1]+s[2]/s[3])<901e6)]; print("VCO out of 600-900:",bad)
    else:
        for t in sys.argv[2:]: rec(t)
