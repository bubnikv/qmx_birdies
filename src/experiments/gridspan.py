"""Benefit of retuning by at most 1..5 kHz. Predicted: best LO within +-h for every wanted centre, and number of dials needed.
Measured: on the slow sweep, take the best-PREDICTED recorded dial within +-h and report its MEASURED birdie power."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, csv, numpy as np
from gridopt import *
for b in sys.argv[1:]:
    a,z=RANGE[b]; H=5000.; L=np.arange(a-H,z+H+10,10.)
    for D in range(1,1500): L=np.r_[L,np.round(REF/D*np.arange(np.ceil((a-H)*D/REF),np.floor((z+H)*D/REF)+1))]
    L=np.unique(L); C=np.max([cost(b,L+e)[0] for e in ERR],0); K=np.maximum(C,-108.); U=np.arange(a,z+1,10.)
    d=np.load(f"data/work/energy_{b}.npz"); o=np.argsort(d["LO"]); lo=d["LO"][o]; E=d["E"][o]; P=cost(b,lo)[0]
    q=lambda x:f"{np.median(x):.0f}/{np.quantile(x,.9):.0f}/{x.max():.0f}"
    print(f"{b} h=0 dials - pred {q(np.interp(U,L,C))} meas {q(E)} n {len(E)}")
    for h in (1000.,2000.,3000.,4000.,5000.):
        i0=np.searchsorted(L,U-h); i1=np.searchsorted(L,U+h,side="right"); v=np.array([C[x:y].min() for x,y in zip(i0,i1)]); vk=np.maximum(v,-108.)
        left=np.ones(len(U),bool); n=0
        while left.any():
            k=np.argmax(left); idx=np.arange(i0[k],i1[k]); idx=idx[K[idx]<=vk[k]+1]; best=None
            m=[np.sum(left[(s:=slice(np.searchsorted(U,L[i]-h),np.searchsorted(U,L[i]+h,side='right')))]&(K[i]<=vk[s]+1)) for i in idx]
            i=idx[np.lexsort((C[idx],-np.array(m)))[0]]; left&=~((abs(U-L[i])<=h)&(K[i]<=vk+1)); n+=1
        M=np.array([E[(j:=np.where(abs(lo-u)<=h)[0])[np.argmin(P[j])]] for u in lo])
        print(f"{b} h={h/1000:.0f}k dials {n} pred {q(v)} meas {q(M)} worse>3dB {np.mean(M>E+3):.0%}",flush=True)
