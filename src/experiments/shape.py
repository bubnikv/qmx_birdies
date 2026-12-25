"""In-band shape: level of ordinary 25 MHz lines versus offset D, next to the folded lines around the modulator multiples (data/work/alias_levels.npz)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from model import FS
from curvefit import win
G=np.array([-20.5,-15,-11,-8.3,-5.7,-3.7,3.7,5.7,8.3,11,15,20.5])
if __name__=="__main__":
    R=[];S=[]
    for b in ("60m","40m","30m","20m","17m","15m"):
        d=np.load(f"data/work/curve_{b}.npz"); M,Z=d["meta"],d["iq"]; w=win(24000); t=np.arange(24000)
        for p0,q0 in sorted(set(map(tuple,M[:,:2]))):
            m=(M[:,0]==p0)&(M[:,1]==q0); v={}
            for i in np.where(m)[0]:
                D=p0*M[i,4]-q0*25e6; z=(Z[i]-Z[i].mean())*w; v[D]=[20*np.log10(abs(np.sum(z*np.exp(-2j*np.pi*s*D/FS*t)))) for s in (1,-1)]
            x=np.array(sorted(v)); y=np.array([v[k] for k in x]); 
            for s in (0,1):
                r=np.array([y[np.argmin(abs(x-g*1e3)),s] for g in G])
                if r.max()>-95: R.append(r-r.max()); S.append((b,int(p0),int(q0),s,round(r.max(),1)))
    R=np.array(R); print("in-band T lines",len(R)); print("offset kHz",G); print("median dB rel. to own peak",np.median(R,0).round(1)); print("spread (peak-min) quartiles",np.percentile(-R.min(1),[10,25,50,75,90]).round(1))
    z=np.load("data/work/alias_levels.npz"); T,M,L=z["T"],z["M"],z["L"]; A=[]
    for p,F in sorted(set(map(tuple,M[T=="mod"][:,:2]))):
        m=(T=="mod")&(M[:,0]==p)&(M[:,1]==F); D=M[m,2]; k=np.round(D.mean()/FS/128); x=(D-k*128*FS)/1e3; l=L[m]
        for s in (0,1): r=np.array([np.median(l[np.argsort(abs(x-g))[:3],s]) for g in G]); A.append(r-r.max()); print("folded p%d F%d k%d side%d"%(p,F/1e6,k,s),A[-1].round(1),"peak-min %.1f"%-A[-1].min())
    print("folded median",np.median(A,0).round(1))
    np.savez("data/work/shape.npz",G=G,R=R,A=np.array(A))
