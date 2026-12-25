"""Match every blind source (p,F) to the clock tree. Control: the same test with all F shifted by random 2-9 kHz."""
import sys, glob, numpy as np
from model import *
MC=4*FMOD
def near(F,c): k=np.round(F/c); return k,F-k*c
def classify(F,p,tol):
    k,e=near(F,MC)
    if abs(e)<tol and k>0: return f"I2S PLL/MCLK {int(k)}x24.58M"
    k,e=near(F,PWM)
    if abs(e)<tol: return f"PWM k={int(k)}"
    k,e=near(F,1e6)
    if abs(e)<tol: return f"CPU-tree {int(k)} MHz"
    k,e=near(F,.5e6)
    if abs(e)<tol: return f"CPU-tree {k/2:.1f} MHz"
    k,e=near(F,FMOD/2)
    if abs(e)<tol: return f"BCK {int(k)}x3.07M"
    k,e=near(F,TIM)
    if abs(e)<tol: return f"58.33k k={int(k)}"
    k,e=near(F,25e6/17)
    if abs(e)<tol: return f"I2S PFD {int(k)}x1.4706M"
    k,e=near(F,FS)
    if abs(e)<tol: return f"fs k={int(k)}"
    for c,nm in ((25e6,"25M"),(MC,"24.58M"),(1e6,"1M")):
        for n in range(1,9):
            for s in (1,-1):
                k,e=near(F-s*n*PWM,c)
                if abs(e)<tol and k>0: return f"{int(k)}x{nm} {'+-'[int(s<0)]} {n}xPWM"
    for n in range(1,5):
        for s in (1,-1):
            k,e=near(F-s*n*TIM,25e6)
            if abs(e)<tol and k>0: return f"{int(k)}x25M {'+-'[int(s<0)]} {n}x58.33k"
    for j in range(-12,13):
        for h in (1,.5):
            k,e=near(F-j*h*FMOD,25e6)
            if abs(e)<tol and k>0: return f"{int(k)}x25M {j*h:+.1f}x6.145M"
    return None
if __name__=="__main__":
    rng=np.random.default_rng(0)
    for b in sys.argv[1:]:
        d=np.load(f"data/work/blind_{b}.npz"); H=d["hits"]; fx=d["fixed"]; M={}
        for p,s,F,n,m,g in H: M.setdefault((int(p),round(F/3)),[]).append((s,F,n,m,g))
        L=[]
        for (p,_),v in M.items(): v=max(v,key=lambda x:x[3]); L.append((v[3],p,v[1],"both" if len(M[p,_])>1 else "+-"[int(v[0]<0)],v[2],v[4]))
        L.sort(reverse=True); tol=1.6; C={}; un=[]
        for m,p,F,sd,n,g in L:
            c=classify(F,p,tol); key="?" if c is None else c.split(" ")[0] if "25M" not in c and "x24.58M " not in c and "x1M" not in c else "mix"
            C.setdefault(key,[]).append((m,p,F,sd,n,c)); 
        ct=np.mean([classify(F+rng.uniform(2e3,9e3)*rng.choice([-1,1]),p,tol) is not None for _ in range(3) for m,p,F,sd,n,g in L]) if L else 0
        print(f"== {b}: {len(L)} sources, identified {sum(len(v) for k,v in C.items() if k!='?')}, chance rate per source {ct:.0%}")
        for k,v in sorted(C.items(),key=lambda t:-len(t[1])): print(f"  {k:9s} {len(v):4d}: "+"; ".join(f"p{x[1]} {x[5] or '%.1f'%x[2]} [{x[3]} n{int(x[4])} snr{x[0]:.0f}]" for x in v[:14]))
        print("  fixed lines (Hz, sigma):"," ".join(f"{f:.1f}({s:.0f})" for f,s in fx))
