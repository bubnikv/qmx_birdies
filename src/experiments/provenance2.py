"""Second stage: dwells not verified by stage 1, tested with the full line model, against a wrong-LO control (+137.3 Hz)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, os, numpy as np
from hough import peaks
from model import *
from residual import lines
from provenance import COL
tot=[0,0,0]
for fn in sys.argv[1:]:
    b=os.path.basename(fn)[:-4]; d=np.load(fn,allow_pickle=True); st=np.load(f"data/work/ok_{b}.npy"); col=next((v for k,v in COL.items() if b.startswith(k)),1); L=d['meta'][:,col].astype(float); left=[]; n1=n2=c2=0
    hp=np.arange(301,1500)
    for i in np.where(st!=1)[0]:
        f,a,e=peaks(d['iq'][i][:12288],12); m=(abs(f)>1000)&(abs(abs(f)-1500.2)>5); f=f[m];a=a[m]
        def match(lo):
            pr=wrap(np.array([x[0] for x in lines(lo)])); D=hp*lo-np.round(hp*lo/REF)*REF; D=D[abs(D)<24e3]; pr=np.r_[pr,D,-D]; return np.array([np.min(abs(wrap(pr-x)))<1.6 for x in f],bool)
        if len(f)==0: continue
        g=match(L[i]); h=match(L[i]+137.3); c2+=h.any()
        if g.any(): n1+=st[i]==0; n2+=st[i]==-1; st[i]=2
        elif st[i]==-1: left.append((round(L[i]/1e6,6),round(a.max())))
    np.save(f"data/work/ok_{b}.npy",st)
    print(f"{b:20s} stage 1 {np.sum(st==1):4d}, stage 2 adds {np.sum(st==2):4d} (of them {n2} earlier 'contradicted'; wrong-LO control would add {c2}), quiet dwells {np.sum(st==0):4d}, still contradicted {np.sum(st==-1)} {left[:6]}",flush=True)
