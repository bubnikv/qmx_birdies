"""Noise bands: excess noise power (linear, relative to the band's quiet floor) as a sum of humps at p*LO = k*CLOCK. Which clock, which p,k?"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from scipy.optimize import nnls
from noiseband_lib import floors
from model import *
MCLK=4*FMOD
def main():
    X=[];Y=[];B=[]
    for b in ("60m","40m","30m","20m","17m","15m"):
        lo,f=floors(b); g=f.mean(1); base=np.percentile(g,25); X.append(lo); Y.append(10**((g-base)/10)-1); B+=[b]*len(lo)
    lo=np.concatenate(X); y=np.concatenate(Y); B=np.array(B)
    def fit(clk,sig=62e3,pm=64,km=20):
        C=[];K=[]
        for k in range(1,km+1):
            for p in range(1,pm+1):
                D=p*lo-k*clk
                if (abs(D)<1.5*sig).any(): C.append(np.exp(-.5*(D/sig)**2)); K.append((p,k))
        A=np.array(C).T; a,_=nnls(np.c_[A,np.ones(len(y))],y); r=y-A@a[:-1]-a[-1]; return K,a[:-1],1-r.var()/y.var(),len(K)
    print("clock scan, fraction of the noise variation explained:")
    for n,c in (("MCLK 24.5798",MCLK),("MCLK +0.3%",MCLK*1.003),("MCLK -0.3%",MCLK*.997),("MCLK +1%",MCLK*1.01),("MCLK -1%",MCLK*.99),("25 MHz",25e6),("24 MHz (168/7)",24e6),("21 MHz (168/8)",21e6),("28 MHz",28e6)):
        K,a,r2,nk=fit(c); print(f"  {n:16s} R2 {r2:.3f} ({nk} humps)")
    for s in (35e3,45e3,55e3,65e3,75e3,90e3): print(f"  width sigma {s/1e3:.0f} kHz: R2 {fit(MCLK,s)[2]:.3f}")
    K,a,r2,_=fit(MCLK); o=np.argsort(-a)
    print("humps > 0.15 (dial = LO+12k):")
    for i in o:
        if a[i]>.15: p,k=K[i]; print(f"  p={p:2d} k={k:2d}  source {k*MCLK/1e6:6.1f} MHz  LO {k*MCLK/p/1e3:9.1f}  dial {k*MCLK/p/1e3+12:9.1f}  +{10*np.log10(1+a[i]):.1f} dB  {'odd' if p%2 else 'EVEN'}")
    ev=sum(a[i] for i in range(len(K)) if K[i][0]%2==0); print("share of even p: %.1f %%"%(100*ev/a.sum()))
    for b in ("20m","15m"):
        for p,k in ((7,4),(19,11),(7,6),(15,13)):
            s=(B==b); D=p*lo[s]-k*MCLK
            if abs(D).min()<5e3: print(f"shape {b} p={p} k={k}: "+" ".join(f"{c:+d}:{np.median(y[s][abs(D/1e3-c)<13]):.2f}" for c in range(-250,251,25) if (abs(D/1e3-c)<13).any()))
main()
