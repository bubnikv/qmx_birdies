"""Detector response at LO harmonics p=1..12, probed by k*PWM lines at the detector input. Stored: band p control strong-side/other-side/noise power."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from model import *
from residual import lines
NS=48000; t=np.arange(NS); w=sum(c*np.cos(2*np.pi*k*t/NS) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w/=w.sum()
b=sys.argv[1]; d=np.load(f"data/work/long0_{b}.npz"); M=d["meta"]; hi=d["hi"]; lo=d["lo"]; R=[]
for i in range(1,len(M)):
    L=M[i,1]; v=(hi[i].astype(np.int32)<<8)|lo[i]; z=(v[:,0]+1j*v[:,1])/8388608; A=abs(np.fft.fft((z-z.mean())*w))**2
    occ=np.r_[[wrap(x[0]) for x in lines(L) if x[1] in "TAMUL"],1e9]; g=lambda f:A[(int(round(f/FS*NS))+np.arange(-1,2))%NS].max()
    for p in range(1,13):
        for sc in (1.,1.0007):
            c=PWM*sc; k=np.floor(p*L/c)
            for kk in (k,k+1):
                f=kk*c-p*L                       # +f expected for p=1,5,9 ; -f for p=3,7,11
                if not 1700<abs(f)<22e3 or min(np.min(abs(occ-f)),np.min(abs(occ+f)))<15 or abs(abs(f)%500-250)>235: continue
                R.append((p,sc>1,g(f),g(-f),np.median([g(s*f+o) for s in (1,-1) for o in (-61,-37,43,71)])))
np.save(f"data/work/harm_{b}.npy",np.array(R,float))
