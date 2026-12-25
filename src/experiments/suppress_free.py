"""The C++ version (src/cpp) has replaced this one: it forgets start-up errors faster, so results differ slightly.
Suppressor without any measured table: frequencies from the formula only, amplitude starts at zero, a line is subtracted only once it stands out of the noise.
 python suppress_free.py self | eval <band>"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from suppress import Suppressor, B, FS, REF, score, run
from model import FMOD, PWM
def formula_lines(lo,pT=130,pM=40,pS=5,fmin=250.,fmax=23000.):
    f=[]
    for p in range(1,pT+1): f.append(p*lo-round(p*lo/REF)*REF)
    for p in range(1,pM+1): f.append(p*lo-round(p*lo/(4*FMOD))*4*FMOD)
    for p in range(1,pS+1,2): f.append(p*lo-round(p*lo/PWM)*PWM)
    o=[0.]
    for x in f:
        for y in(x,-x):
            if fmin<abs(y)<fmax and min(abs(y-u) for u in o)>1.5: o.append(y)
    return np.array(o)
class Free(Suppressor):
    def __init__(s,lo,N=None,tau=10.,T0=.25,gate=4.,clip=True):
        s.tau=tau; s.mode="line"; s.clip=clip; s.gate=gate; s.f=formula_lines(lo); s.tag=[None]*len(s.f); s.n=0; s.buf=[]; s.n0=int(T0*FS)//B*B; s.a=None; s.nz=None
        s.step=np.exp(2j*np.pi*s.f*B/FS); s.E0=np.exp(2j*np.pi*np.outer(s.f,np.arange(B))/FS); s.ph=np.ones(len(s.f),complex)
    def process(s,z):
        if s.a is None: return super().process(z)
        E=s.E0*s.ph[:,None]; e=z-s.a@E; c=(E.conj()@e)/B; t=s.n/FS; T=min(t,s.tau); g=B/FS/T
        if s.clip: L=6*s.nz/np.sqrt(B)+.5*abs(s.a); c=c*np.minimum(1,L/np.maximum(abs(c),1e-15))
        sig=abs(s.a)>s.gate*s.nz/np.sqrt(T*FS); sig[0]=True; o=z-(s.a*sig)@E          # tuned always, subtracted only when significant
        s.a=s.a+g*c; s.a[0]+=.05*c[0]; s.n+=B; s.ph=s.ph*s.step; s.on=sig; return o
def runfree(z,lo,**k): s=Free(lo,**k); n=len(z)//B; return s,np.concatenate([s.process(z[i*B:(i+1)*B]) for i in range(n)])
if __name__=="__main__":
    if sys.argv[1]=="self":
        rng=np.random.default_rng(0); L=[len(formula_lines(x)) for b in((6.988e6,7.288e6),(13.988e6,14.338e6),(20.988e6,21.438e6)) for x in rng.uniform(*b,300)]; print("lines tracked per dial: median %d, 90%% %d, max %d"%(np.median(L),np.percentile(L,90),max(L)))
        from phasors import synth
        from suppress import table
        import time
        n=int(20*FS)//B*B; t=np.arange(n)/FS
        for b,N,p0,q0 in(("20m",64,7,4),("15m",28,7,6),("40m",126,7,2)):
            lo=(q0*REF+2600)/p0; z=2.7e-5*(rng.normal(size=n)+1j*rng.normal(size=n))/1.4+3e-3
            for p,q,D,P,M in synth(table(b),lo,N):
                for k in range(1,len(P)+1): z+=P[k-1]*np.exp(2j*np.pi*k*D*t+1j*k)+np.conj(M[k-1]*np.exp(2j*np.pi*k*D*t+1j*k))
            c=time.time(); s,o=runfree(z,lo); c=time.time()-c; print(b,"lines",len(s.f),"subtracted",int(s.on.sum())-1,"residual dB at .3-1.3 / 2-4 / 15-20 s",[round(score(z[int(x*FS):int(y*FS)],o[int(x*FS):int(y*FS)],s)[1],1) for x,y in((.3,1.3),(2,4),(15,20))],f"CPU {c/20:.1%}")
    else:
        b=sys.argv[2]; d=np.load(f"data/work/sup_{b}.npz"); z=d["iq"].astype(complex); lo=float(d["lo"]); s,o=runfree(z,lo); s2,o2=run(z,lo,int(d["N"]),tau=10,mode="line",mem=None)
        for nm,ss,oo in(("formula only",s,o),("my table's line list",s2,o2)): print(b,nm,"lines",len(ss.f),[score(z[int(x*FS):int(y*FS)],oo[int(x*FS):int(y*FS)],s) for x,y in((.3,1.3),(3,5.8),(60,85))])
