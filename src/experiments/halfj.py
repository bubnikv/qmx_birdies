"""Is the 6.145 MHz family true folding at the ADC modulator rate (integer j only), or clock mixing (bit clock 64 fs = j/2, word clock) into the LO?"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from model import *
from residual import lines
def win(n): t=np.arange(n); w=sum(c*np.cos(2*np.pi*k*t/n) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); return w/w.sum()
w=win(12288); n=np.arange(12288)
def pw(zw,f): return abs(np.sum(zw*np.exp(-2j*np.pi*f/FS*n)))**2
S={}
for b in sys.argv[1:]:
    d=np.load(f"data/work/sweep_{b}.npz"); L=d['meta'][:,1]
    for lo,z in zip(L[1:],d['iq'][1:]):
        zw=(z-z.mean())*w; occ=np.array([x[0] for x in lines(lo) if x[1] in "TMS"]); occ=np.r_[wrap(occ),1e9]
        for J in (0.25,0.5,0.75,1,1.25,1.5,1.75,2,2.5,3,3.5,4):
            for s in (1,-1):
                p=np.arange(1,61); F=s*J*FMOD; D=p*lo-F; D=D-np.round(D/REF)*REF
                for x in D[abs(D)<22e3]:
                    if abs(x)<1500 or np.min(abs(occ-x))<30 or np.min(abs(occ+x))<30: continue
                    a=(pw(zw,x)+pw(zw,-x))/2; c=np.mean([pw(zw,x+o) for o in (-43,47)]+[pw(zw,-x+o) for o in (-43,47)]); S.setdefault(J,[]).append((a,c))
np.save("data/work/halfj_"+"_".join(sys.argv[1:])+".npy",np.array([(J,*x) for J,v in S.items() for x in v]))
