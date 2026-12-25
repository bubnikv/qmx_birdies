"""Absolute-frequency law search: F = p*LO + s*f_bb (no ADC folding). Reports sources and names them."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from hough import load
PWM=168e6/1444
FMOD=25e6/17*117/28          # PCM1804 modulator clock, 128 fs
def name(F,tol,n=3):
    """simplest i*25M + j*FMOD + k*PWM + l*42M (CPU 168/84/42) + m*48M combinations within tol"""
    c=[]
    for j in list(range(-40,41)):
        for l in range(-6,7):
            for m in (0,1,-1,2,-2):
                r=F-j*FMOD-l*42e6-m*48e6
                i=round(r/25e6)
                if abs(i)<=40:
                    d=r-i*25e6; cost=abs(i)*.5+abs(j)*.5+2*(j!=0)+abs(l)+3*(l!=0)+3*abs(m)+3*(m!=0)
                    if abs(d)<tol: c.append((cost,f"{i}*25M{j:+d}*fmod{l:+d}*42M{m:+d}*48M".replace("+0*fmod","").replace("+0*42M","").replace("+0*48M",""),d))
    k=round(F/PWM)
    if abs(F-k*PWM)<tol: c.append((4,f"{k}*PWM",F-k*PWM))
    return " | ".join(f"{t}({d:+.1f})" for _,t,d in sorted(c)[:n])
def search(P,pmax=130,tol=7,minpts=3,top=70,eps=0.0):
    f=P[:,2]*(1+eps); used=np.zeros(len(P),bool); out=[]
    cand=[]
    while len(out)<top:
        idx=np.where(~used)[0]; best=(0,)
        for p in range(1,pmax+1):
            for s in (1,-1):
                F=np.sort(p*P[idx,1]+s*f[idx]); c=np.searchsorted(F,F+2*tol)-np.arange(len(F)); j=c.argmax()
                sc=c[j]-(0.02*p)
                if c[j]>=minpts and sc>best[0]: best=(sc,p,s,F[j]+tol)
        if best[0]==0: break
        _,p,s,Fc=best; Fa=p*P[:,1]+s*f; m=~used&(abs(Fa-Fc)<tol*1.4); used|=m; q=P[m]
        w=q[:,4]; Fm=np.average(Fa[m],weights=w)
        out.append((m.sum(),p,s,Fm,Fa[m].std(),q[:,3].max(),q[:,4].max(),q[:,1].min(),q[:,1].max()))
    return out,used
if __name__=="__main__":
    for fn in sys.argv[1:]:
        meta,P=load(fn); P=P[abs(P[:,2])>420]; o,u=search(P)
        print(f"== {fn}: peaks {len(P)} explained {u.sum()}")
        for n,p,s,F,sd,a,e,l0,l1 in sorted(o,key=lambda t:-t[6]):
            print(f" n={n:3d}/{48e3/p/1e3:4.1f} p={p:3d} {'+' if s>0 else '-'} F={F/1e6:12.6f} sd{sd:4.1f} max {a:6.1f} dBFS snr {e:4.1f} LO {l0/1e6:.4f}-{l1/1e6:.4f}  {name(F,2.5)}")
