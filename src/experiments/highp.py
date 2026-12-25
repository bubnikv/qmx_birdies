import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np, sys
from model import *
b=sys.argv[1]; K=np.load(f"data/work/left_{b}.npy"); K=K[K[:,3]>-107]; meta=np.load(f"data/work/sweep_{b}.npz")['meta']
u={(int(r[0]),round(abs(r[2]))):r for r in K}; K=np.array(list(u.values()))
def t(ps,sc=1.0):
    n=0; pp=[]
    for r in K:
        h=[]
        for s in (1,-1):
            for j in (0,):
                e=ps*r[1]*sc+s*r[2]; e-=np.round(e/REF)*REF; h+=list(ps[abs(e)<1.5])
        n+=bool(h); pp+=h[:1]
    return n,pp
print(b,"independent leftovers >-107 dBFS:",len(K),"in dwells",len(set(K[:,0])),"of",len(meta))
for a,z in ((301,600),(601,1500),(1501,4000)):
    ps=np.arange(a,z); n,pp=t(ps); c,_=t(ps,1.00001); print(f"  T with p {a}-{z}: {n}, detuned control {c}")
c=np.bincount(K[:,0].astype(int),minlength=len(meta)); top=np.argsort(-c)[:8]
print("  leftovers/dwell quantiles",np.quantile(c,(.1,.5,.9,1)),"worst LO",[(round(meta[i,1]/1e6,4),int(c[i])) for i in top])
i=top[0]; q=np.sort(K[K[:,0]==i][:,2]); print("  worst dwell f:",q.round(0)[:40])
