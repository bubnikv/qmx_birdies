"""Final clock census of the blind search: assign every strict source to the PLL / divider that makes it, incl. sidebands."""
import sys, numpy as np
from collections import Counter, defaultdict
from model import *
MC=4*FMOD; PFD=25e6/17; b0=None
def mult(F,c,tol,kmax=10**9): k=round(F/c); return k if 0<k<=kmax and abs(F-k*c)<tol else None
I=np.arange(-40,41)
def carrier(F,tol):
    k=mult(F,FMOD/2,tol)
    if k: return "I2S clock harmonic",(f"{k//8} x MCLK" if k%8==0 else f"{k//2} x 6.145M" if k%2==0 else f"{k} x 3.07M")
    k=mult(F,12e6,tol) 
    if k: return "CPU main PLL (336/168/48/12 MHz)",f"{12*k} MHz"
    i=I[I!=0]; r=F-i*25e6; j=np.round(r/FMOD); e=abs(r-j*FMOD)+(abs(j)>160)*1e9
    if e.min()<tol: q=np.argmin(np.where(e<tol,abs(j)+abs(i),1e9)); return "25 MHz x I2S clock",f"{i[q]}x25M{int(j[q]):+d}x6.145M"
    return None
def who(F,tol=2.4):
    c=carrier(F,tol)
    if c: return c
    k=mult(F,PWM,tol)
    if k: return "Supply PWM",f"k{k}"
    k=mult(F,TIM,tol)
    if k: return "58.33 kHz timer",f"k{k}"
    k=mult(F,FS,tol,3000)
    if k: return "fs (LRCK)",f"k{k}"
    k=mult(F,1e6,tol)
    if k: return "CPU main PLL (336/168/48/12 MHz)",f"{k} MHz"
    for nm,s in (("audio PLL reference 1.47M",PFD),("PWM",PWM),("58.33k",TIM),("USB 1 kHz",1e3),("supply loop 30 Hz",30.)):
        for n in (1,-1,2,-2,3,-3):
            if abs(n)>1 and nm[0] in "Us": continue
            for h in (MC,12e6,25e6)+((PWM,) if nm[0]=="s" else ()):
                k=mult(F-n*s,h,tol)
                if k: return f"sideband: {nm}",f"{k} x {h/1e6:.4g}M {n:+d}"
    return None
if __name__=="__main__":
    rng=np.random.default_rng(5); T=Counter(); U=0; ctl=[]; Q=0; SB=defaultdict(list); UL=[]
    for b in ("60m","40m","30m","20m","17m","15m"):
        H=np.load(f"data/work/blind_{b}.npz")["hits"]; H=H[(H[:,5]>=.99)|((H[:,3]>=8)&(H[:,5]>=.8))]; H=H[H[:,4]>=21]   # 21: above what two chance hits of three can give
        G={}
        for p,s,F,n,m,g in H: G.setdefault((int(p),round(F/6)),[]).append((s,F,n,m))
        C=Counter()
        for (p,_),v in G.items():
            F=max(v,key=lambda t:t[3])[1]; w=who(F); Q+=1; C[w[0] if w else "UNKNOWN"]+=1
            if not w: UL.append((b,p,round(F,1)))
            elif w[0].startswith("side"): SB[w[0]].append(f"{b} p{p} {w[1]}")
            ctl+=[who(F+rng.uniform(2e3,2e5)*rng.choice([-1,1])) is not None for _ in range(6)]
        T+=C; print(b,dict(C))
    print("TOTAL",Q,dict(T),"\nchance match",f"{np.mean(ctl):.2%}","\nunknown:",UL)
    for k,v in SB.items(): print(k,len(v),v[:8])
