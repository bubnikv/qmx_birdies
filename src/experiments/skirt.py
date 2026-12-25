"""Repeat integer vs fractional DC skirt, interleaved, 7 repeats each."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from fractions import Fraction as Fr
from qmx import *
from plexp import setpl, frac
from collections import defaultdict
W=32768; n=np.arange(W); w=sum(c*np.cos(2*np.pi*k*n/W) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w/=np.sqrt((w**2).sum()*48007.5)
B=((6,15),(15,40),(40,80),(80,160),(160,320),(320,640),(640,1280)); f=abs(np.fft.fftfreq(W,1/48007.5)); R=defaultdict(list)
with QMX() as q:
    for r in range(7):
        for b,A,N in (("20m",Fr(9,16),64),("15m",Fr(6,7),28)):
            lo=float(A)*25e6
            for k,x in (("integer",A*N),("+30Hz",frac(lo+30,N)),("+450Hz",frac(lo+450,N))):
                q.tune(round(lo+12000)); _,ok=setpl(q,N,x); assert ok; z=q.grab(W,.45); S=abs(np.fft.fft((z-z.mean())*w))**2
                R[b,k].append([10*np.log10(np.mean(S[(f>=a)&(f<c)])) for a,c in B])
print("mean density dBFS/Hz (std of repeats) in",B)
for k,v in R.items(): v=np.array(v); print(f"{k[0]} {k[1]:8s}"," ".join(f"{a:7.1f}({s:.1f})" for a,s in zip(v.mean(0),v.std(0))))
