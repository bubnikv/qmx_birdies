"""Per-dwell audit: LO from the PLL registers vs LO derived from the received internal lines themselves.
usage: provenance.py file.npz ...   -> verified / unverifiable / contradicted, and data/work/ok_<name>.npy masks"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, os, numpy as np
from hough import peaks
from model import *
COL={"validate":2,"comb_pass":4,"spot_pass":2,"plexp":0}
SRC=[(1,k*PWM) for k in range(40,190)]
def rf_lo(z,lo,span=40e3):
    """vote for the LO among all candidates within +-span using strong peaks; independent of the registers except for the search range"""
    f,a,e=peaks(z[:12288],16); m=(abs(f)>700); f=f[m]; a=a[m]
    if not len(f): return None
    o=np.argsort(-a)[:6]; f=f[o]; c=[]
    for i,x in enumerate(f):
        for p in range(1,131):
            for s in (1,-1):
                for q in range(int((p*(lo-span))//REF),int((p*(lo+span))//REF)+2):
                    L=(q*REF+s*x)/p
                    if abs(L-lo)<span: c.append((L,p,i))
        for p,F in SRC:
            if abs(F-x-lo)<span: c.append((F-x,1,i))       # one-sided, direct, LO harmonic 1
    return np.array(c),len(f),a.max()
def audit(fn):
    d=np.load(fn,allow_pickle=True); b=os.path.basename(fn)[:-4]; col=next((v for k,v in COL.items() if b.startswith(k)),1); L=d['meta'][:,col].astype(float); st=[];err=[]
    for z,lo in zip(d['iq'],L):
        r=rf_lo(z,lo)
        if r is None or len(r[0])==0: st.append(0); continue
        c,n,a=r; near=c[abs(c[:,0]-lo)*np.maximum(c[:,1],1)<4]         # line position agrees within 4 Hz at baseband
        k=len(set(near[:,2]))
        if k>=1: st.append(1); j=near[np.argmax(near[:,1])]; err.append(j[0]-lo)
        else: st.append(-1 if a>-95 else 0)
    st=np.array(st); np.save(f"data/work/ok_{b}.npy",st); e=np.array(err) if err else np.array([np.nan])
    print(f"{b:22s} dwells {len(st):4d}  verified {np.sum(st==1):4d}  no usable line {np.sum(st==0):4d}  contradicted {np.sum(st==-1):3d}   LO(RF)-LO(registers): median {np.median(e):+.3f} Hz, 95% within {np.quantile(abs(e),.95):.2f} Hz",flush=True)
for fn in sys.argv[1:]: audit(fn)
