"""Strict version: a source must be seen in EVERY dwell that covers it (cap 30 => two chance hits of three give snr ~20), n>=3.
Then match to the lattice i*25M + j*3.0725M (I2S PLL tree), CPU tree, PWM, 58.33k, fs, and PWM sidebands of those. Control: shifted F."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from collections import Counter
from model import *
MC=4*FMOD; B=FMOD/2
I,J=np.meshgrid(np.arange(-40,41),np.arange(-160,161)); LAT=(I*25e6+J*B).ravel(); II=I.ravel(); JJ=J.ravel()
def lat(F,tol):
    e=abs(LAT-F); ok=np.where(e<tol)[0]
    if not len(ok): return None
    k=ok[np.argmin(abs(JJ[ok])+abs(II[ok])*.5)]; return int(II[k]),int(JJ[k])
def one(F,c,tol): k=round(F/c); return k if k>0 and abs(F-k*c)<tol else None
def cls(F,p,tol):
    r=lat(F,tol)
    if r:
        i,j=r; q,m=divmod(j,8); n=f"{q:+d}xMCLK" if m==0 else (f"{j//2:+d}xFMOD" if j%2==0 else f"{j:+d}xBCK")
        return ("I2S-tree" if i==0 else "25M+I2S",(f"{i}x25M " if i else "")+n)
    k=one(F,12e6,tol)
    if k: return ("USB/CPU",f"{12*k} MHz")
    k=one(F,168e6,tol) or None
    if k: return ("USB/CPU",f"{168*k} MHz")
    k=one(F,PWM,tol+.0008*F/1e5*0+.6)
    if k: return ("PWM",f"k{k}")
    k=one(F,TIM,tol)
    if k: return ("58.33k",f"k{k}")
    k=one(F,1e6,tol)
    if k: return ("USB/CPU",f"{k} MHz")
    k=one(F,FS,tol)
    if k: return ("fs",f"k{k}")
    for n in range(-6,7):
        if n:
            r=lat(F-n*PWM,tol)
            if r and abs(r[1])<=48: return ("PWM sideband",f"{r[0]}x25M{r[1]:+d}xBCK{n:+d}xPWM")
            k=one(F-n*PWM,12e6,tol)
            if k: return ("PWM sideband",f"{12*k}MHz{n:+d}xPWM")
    return None
rng=np.random.default_rng(1)
for b in (sys.argv[1:] if __name__=="__main__" else []):
    H=np.load(f"data/work/blind_{b}.npz")["hits"]; H=H[(H[:,5]>=.99)|((H[:,3]>=8)&(H[:,5]>=.8))]; H=H[H[:,4]>=8]
    G={}
    for p,s,F,n,m,g in H: G.setdefault((int(p),round(F/4)),[]).append((s,F,n,m))
    R=[]
    for (p,_),v in G.items(): x=max(v,key=lambda t:t[3]); R.append((p,x[1],"both" if len({t[0] for t in v})>1 else "+-"[int(x[0]<0)],int(x[2]),x[3]))
    C={}
    for r in R: c=cls(r[1],r[0],1.3); C.setdefault(c[0] if c else "UNKNOWN",[]).append((r,c[1] if c else f"{r[1]:.1f}"))
    ctl=np.mean([cls(r[1]+rng.uniform(2e3,9e3)*rng.choice([-1,1]),r[0],1.3) is not None for _ in range(8) for r in R])
    print(f"== {b}: {len(R)} strict sources; unknown {len(C.get('UNKNOWN',[]))}; chance match {ctl:.1%}")
    for k,v in sorted(C.items(),key=lambda t:-len(t[1])):
        v.sort(key=lambda t:-t[0][4]); print(f"  {k} {len(v)} (sides {dict(Counter(x[0][2] for x in v))}): "+"; ".join(f"p{r[0]} {n} [{r[2]} n{r[3]} {r[4]:.0f}]" for r,n in v[:16]))
