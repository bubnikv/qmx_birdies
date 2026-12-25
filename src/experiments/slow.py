"""Slow tuning (~1.5 Hz real LO steps): fit the slope of every tracked line and compare with the integer prediction."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from hough import load
from residual import lines
from model import *
def tracks(fn):
    meta,P=load(fn); L=meta[:,1]; out=[]
    if np.ptp(L)<20: return meta,out
    idx=np.unique(P[:,0])
    R=lines(np.median(L)); seen=set(); lm=np.median(L)
    for f0,fam,p,i,j in R:
        for sg in (1,-1):
            pr=f0+sg*p*(P[:,1]-lm); m=(abs(P[:,2]-pr)<5)&(abs(P[:,2])>300)
            if m.sum()<12 or np.ptp(P[m,1])<20: continue
            A=np.polyfit(P[m,1]-lm,P[m,2],1); k=(round(A[0]),round(A[1]/4))
            if k in seen or abs(A[0])<.5: continue
            seen.add(k); out.append((np.median(P[m,3]),A[0],A[1],fam,int(p),int(i),int(j),int(m.sum()),np.std(P[m,2]-np.polyval(A,P[m,1]-lm))))
    return meta,sorted(out,reverse=True)
if __name__=="__main__":
    for fn in sys.argv[1:]:
        meta,o=tracks(fn); print(f"== {fn} LO {meta[:,1].min():.1f}..{meta[:,1].max():.1f}  tracks {len(o)}")
        for a,s,f,fam,p,i,j,n,sd in o[:12]: print(f"   {a:6.1f} dBFS slope {s:+8.3f} (model {p:3d}) f0 {f:8.1f}  {fam} i{i} j{j} pts {n} rms {sd:.2f} Hz")
