"""Tests for USB, I2S and other digital clocks as birdie sources, with +0.07% detuned clocks as control (long-sweep pass 0)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from longsweep import load
from model import *
from residual import lines
NS=48000; t=np.arange(NS); w=sum(c*np.cos(2*np.pi*k*t/NS) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w/=w.sum()
C={"USB PHY 48 MHz":48e6,"USB bit 12 MHz":12e6,"168 MHz CPU":168e6,"84 MHz bus":84e6,"42 MHz bus":42e6,"I2S master 24.58 MHz":4*FMOD,"I2S bit 3.07 MHz":FMOD/2}
R={}
for b in sys.argv[1:]:
    M,_=np.load(f"data/work/long0_{b}.npz")["meta"],0; d=np.load(f"data/work/long0_{b}.npz"); hi=d["hi"]; lo=d["lo"]
    for i in range(1,len(M)):
        L=M[i,1]; v=(hi[i].astype(np.int32)<<8)|lo[i]; z=(v[:,0]+1j*v[:,1])/8388608; A=abs(np.fft.fft((z-z.mean())*w))**2
        occ=[wrap(x[0]) for x in lines(L) if x[1] in "TAS"]; occ=np.r_[occ,1e9]
        g=lambda f:A[(int(round(wrap(f)/FS*NS))+np.arange(-1,2))%NS].max()
        for n,c in C.items():
            for sc in (1.,1.0007):
                p=np.arange(1,61); k=np.round(p*L/(c*sc)); D=p*L-k*c*sc
                if n!="I2S master 24.58 MHz" and "I2S" in n: ok=(k%2==1)&(k>0)
                elif "I2S" in n: ok=k>0
                else: ok=(k>0)&((k*c/25e6)%1!=0)
                for x,pp in zip(D[ok&(abs(D)<22e3)],p[ok&(abs(D)<22e3)]):
                    if abs(x)<1700 or np.min(abs(occ-x))<12 or np.min(abs(occ+x))<12 or abs(abs(x)%500-250)>235: continue
                    s=max(g(x),g(-x)); nb=np.median([g(e*x+o) for e in (1,-1) for o in (-61,-37,43,71)]); R.setdefault((n,sc),[]).append((s,nb,b,pp,L))
for n in C:
    for sc in (1.,1.0007):
        v=R.get((n,sc),[]); 
        if not v: print(n,sc,"no positions"); continue
        s=np.array([x[0] for x in v]); nb=np.array([x[1] for x in v]); h=s>12*nb; m=int(np.argmax(s/nb)); print(f"{n:22s} {'true   ' if sc==1 else 'control'} positions {len(v):4d} seen {h.sum():3d} ({h.mean():.0%}) strongest seen {10*np.log10(s[h].max()) if h.any() else float('nan'):.0f} dBFS (band {v[m][2]} p{v[m][3]})")
