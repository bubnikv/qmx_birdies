"""Warm-up result: every round against the recording before the power cycle (dummy2) and against the latest round."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from phasecmp import load, lines, BANDS
d=np.load("data/work/warm.npz"); m,Z=d["meta"],d["iq"]; m[:,0]=m[:,0]; A=load("dummy2"); t=(m[:,5]-m[0,5])/60; n=len(set(map(tuple,m[:,[0,2,3]]))); R=np.arange(len(m))//n; last=R.max() if np.sum(R==R.max())==n else R.max()-1
L={tuple(m[i,[0,2,3]]):(tuple(m[i,6:11]),Z[i]) for i in np.where(R==last)[0]}
print("min | per band: vs before power cycle: median |dphase| deg, dlevel dB, total change dB || vs latest round: same")
want=sorted(set([0,1,2,4,8,16,24]+list(range(30,last+1,5))+[last]))
for r in want:
    if r>last: continue
    s="%5.1f"%t[R==r].mean()
    for bi in (3,4,5):
        for ref in (0,1):
            V=[];C=[]
            for i in np.where((R==r)&(m[:,0]==bi))[0]:
                x=A[(bi,m[i,2],m[i,3],1100.)][0] if ref==0 else L[tuple(m[i,[0,2,3]])]; o=lines(x,(tuple(m[i,6:11]),Z[i]),m[i,2],m[i,3])
                if o is not None and len(o[0])>1: V.append(o[0]); C.append(o[1])
            if V: v=np.concatenate(V); s+=" | %s%s %4.1f %+4.1f %5.1f"%(list(BANDS)[bi]," " if ref==0 else "L",np.median(abs(v[:,4])),np.median(v[:,3]-v[:,2]),np.median(C))
            else: s+=" | none"
    print(s)
