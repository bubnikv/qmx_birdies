"""Phase-coherent birdie suppressor. Frequencies fixed by the PLL registers; amplitude and phase tuned. Causal, block by block.
 mode 'line': every line acquires alone (least squares over T0), then averages with growing memory up to tau
 mode 'comb': 25 MHz lines start from remembered values, only the common phase theta is found fast; then slow tuning with tau
 python suppress.py self | live | eval"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, time, numpy as np
from model import REF, FS
from phasors import loadmodel, synth
from birdies import predict, band
from curvefit import theta
B=1024
class Memory(dict): pass           # (band,N,p,q,k,side) -> complex gain on the table value, learned on the current antenna
_T={}
def table(b):
    if b not in _T: _T[b]=loadmodel(b)
    return _T[b]
class Suppressor:
    def __init__(s,lo,N,tau=10.,mode="comb",mem=None,T0=.25,floor=-112.,clip=True):
        s.b=band(lo+12e3); s.tau=tau; s.mode=mode; s.mem=mem if mem is not None else Memory(); s.clip=clip; f=[0.];init=[0j];tag=[None]; s.N=N
        for p,q,D,P,M in synth(table(s.b),lo,N):
            for k in range(1,len(P)+1):
                for side,v in ((1,P[k-1]),(-1,M[k-1])):
                    if 20*np.log10(abs(v)+1e-12)>floor and abs(k*D)>250: f.append(side*k*D); init.append(v); tag.append((p,q,k,side))
        for a,fw,fam,p,i,j in predict(lo,floor):
            if min(abs(fw-x) for x in f)>1.5: f.append(fw); init.append(0j); tag.append(None)
        s.f=np.array(f); s.init=np.array(init); s.tag=tag; s.n=0; s.buf=[]; s.n0=int(T0*FS)//B*B; s.a=None; s.nz=None
        s.step=np.exp(2j*np.pi*s.f*B/FS); s.E0=np.exp(2j*np.pi*np.outer(s.f,np.arange(B))/FS); s.ph=np.ones(len(f),complex)
    def fit(s,z):
        n=len(z); w=np.hanning(n)+1e-3; E=np.exp(2j*np.pi*np.outer(s.f,np.arange(n))/FS); G=(E.conj()*w)@E.T; r=(E.conj()*w)@z; a=np.linalg.solve(G+np.eye(len(G))*w.sum()*3e-3,r); e=z-a@E; s.nz=np.sqrt(np.median(abs(e)**2)*1.44); return a
    def acquire(s,z):
        s.a=s.fit(z); s.trust=np.zeros(len(s.f),bool)
        if s.mode=="comb":
            C={}
            for i,t in enumerate(s.tag):
                if t: C.setdefault(t[:2],[]).append(i)
            for I in C.values():
                g=np.array([s.mem.get((s.b,s.N)+s.tag[i],1.) for i in I]); K=max(s.tag[i][2] for i in I); mp=np.zeros(K,complex);mm=mp.copy();P=mp.copy();M=mp.copy()
                for i,gi in zip(I,g):
                    _,_,k,sd=s.tag[i]
                    if sd>0: mp[k-1]=s.init[i]*gi; P[k-1]=s.a[i]
                    else: mm[k-1]=s.init[i]*gi; M[k-1]=np.conj(s.a[i])
                th=theta(P,M,mp,mm); known=all((s.b,s.N)+s.tag[i] in s.mem for i in I if abs(s.init[i])>1e-5)
                for i,gi in zip(I,g):
                    _,_,k,sd=s.tag[i]; v=s.init[i]*gi*np.exp(1j*k*th); v=v if sd>0 else np.conj(v); s.init[i]=s.init[i]*np.exp(1j*k*th) if sd>0 else np.conj(s.init[i]*np.exp(1j*k*th))
                    if known: s.a[i]=v; s.trust[i]=True
    def process(s,z):
        """one block of B samples in, cleaned block out"""
        assert len(z)==B
        if s.a is None:
            s.buf.append(z); s.n+=B; s.ph=s.ph*s.step
            if s.n>=s.n0: s.acquire(np.concatenate(s.buf)); s.buf=[]
            return z
        E=s.E0*s.ph[:,None]; e=z-s.a@E; c=(E.conj()@e)/B; t=s.n/FS
        mu=np.where(s.trust,B/FS/s.tau,B/FS/min(t,s.tau))
        if s.clip: L=6*s.nz/np.sqrt(B)+.5*abs(s.a); c=c*np.minimum(1,L/np.maximum(abs(c),1e-15))
        s.a=s.a+mu*c; s.a[0]+=.05*c[0]; s.n+=B; s.ph=s.ph*s.step; return e
    def learn(s,least=2.):
        """remember the tuned values as gains on the table"""
        if s.a is None or s.n/FS<least or s.mode!="comb": return
        for i,t in enumerate(s.tag):
            if t and abs(s.init[i])>0: s.mem[(s.b,s.N)+t]=s.a[i]/s.init[i] if t[3]>0 else np.conj(s.a[i]/s.init[i])
def run(z,lo,N,**k):
    s=Suppressor(lo,N,**k); n=len(z)//B; o=np.concatenate([s.process(z[i*B:(i+1)*B]) for i in range(n)]); return s,o
def power(z,f):
    n=len(z); w=np.blackman(n); w/=w.sum(); t=np.arange(n)/FS; g=lambda x:abs(np.sum(z*w*np.exp(-2j*np.pi*x*t)))**2; nf=np.median([g(x) for x in (5333.,-7411.,9127.,-12953.,17219.,-20333.)])
    return np.array([g(x) for x in f]),nf
def score(z,o,s):
    a,nf=power(z,s.f[1:]); c,_=power(o,s.f[1:]); m=a>max(1e-10,30*nf); return 10*np.log10(a[m].sum()+1e-20),10*np.log10(max(c[m].sum()-m.sum()*nf*1.4,nf*.3)/max(a[m].sum(),1e-20)),int(m.sum()),10*np.log10(c[m].max()/a[m].max()) if m.any() else 0
if __name__=="__main__" and sys.argv[1]=="self":
    rng=np.random.default_rng(2); lo=14287000.123; T=synth(table("20m"),lo,64); n=int(20*FS)//B*B; t=np.arange(n)/FS
    print("combs",[(p,q,round(D),len(P)) for p,q,D,P,M in T])
    mem=Memory()
    for trial in range(2):
        z=2.7e-5*(rng.normal(size=n)+1j*rng.normal(size=n))/1.4+3e-3
        for p,q,D,P,M in T:
            th=rng.uniform(0,6.28)
            for k in range(1,len(P)+1): g=np.exp(1j*np.radians(25)*np.sin(3*k)); z+=g*P[k-1]*np.exp(1j*k*(th+2*np.pi*D*t))+np.conj(g*M[k-1]*np.exp(1j*k*(th+2*np.pi*D*t)))
        for md in("line","comb"):
            for tau in(1,10):
                m=mem if md=="comb" else Memory(); t0=time.time(); s,o=run(z,lo,64,tau=tau,mode=md,mem=m); el=time.time()-t0; r=[score(z[int(a*FS):int(b*FS)],o[int(a*FS):int(b*FS)],s)[1] for a,b in((.3,1.3),(2,4),(15,20))]
                print(f"trial {trial} {md} tau {tau}: residual dB at 0.3-1.3 / 2-4 / 15-20 s: {np.round(r,1)}, lines {len(s.f)}, CPU {el/20:.1%} of real time")
                if md=="comb" and tau==10: s.learn()
