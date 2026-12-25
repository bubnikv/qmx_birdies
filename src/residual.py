"""Full birdie model as a predictor, and a completeness check against detected peaks."""
import sys, numpy as np
from hough import load
from model import *
LIM=26.3e3
def lines(lo,sc=1.0):
    """arrays (f, family, p, i, j). Families: T tcxo, A modulator alias/mix, M master-clock harmonic, S smps, U timer, L sample clock"""
    R=[]
    def add(fam,p,F,i,j):
        D=p*lo-F; m=abs(D)<LIM
        for s in (1,-1): R.extend(zip(s*D[m],[fam]*m.sum(),p[m],i[m],j[m]))
    p=np.arange(1,301); q=np.round(p*lo/REF); add("T",p,q*REF,q,0*p)
    for ps,js in ((np.arange(1,41),np.r_[-40:0,1:41]),(np.arange(41,161),np.r_[-8:0,1:9])):
        P,J=(a.ravel() for a in np.meshgrid(ps,js)); i=np.round((P*lo-J*FMOD*sc)/REF); add("A",P,i*REF+J*FMOD*sc,i,J)
    p=np.arange(1,61); k=np.round(p*lo/(4*FMOD*sc)); add("M",p,k*4*FMOD*sc,0*p,k)
    for fam,c in (("S",PWM),("U",TIM),("L",FS)):
        for h in range(1,16,2):
            k=np.round(h*lo/(c*sc))+np.array([-1,0,1]); add(fam,np.full(3,h),k*c*sc,0*k,k)
    return R
def explain(P,tol=4,sc=1.0,fmin=1000):
    ok=[];left=[]
    for i in np.unique(P[:,0]):
        if i==0: continue
        q=P[P[:,0]==i]; pr=wrap(np.array([x[0] for x in lines(q[0,1],sc)]))
        for r in q:
            if abs(r[2])<fmin: continue
            (ok if np.min(abs(wrap(pr-r[2])))<tol else left).append(r)
    return np.array(ok),np.array(left)
if __name__=="__main__":
    for band in sys.argv[1:]:
        meta,P=load(f"data/work/sweep_{band}.npz"); ok,left=explain(P); n=len(ok)+len(left)
        cov=np.mean([len(lines(l))*8/48007 for l in meta[::10,1]])
        print(f"== {band}: peaks beyond 1 kHz {n}, explained {len(ok)} ({len(ok)/n:.0%}), chance coverage {cov:.1%}")
        for t in (-90,-100,-105,-110):
            a=(ok[:,3]>t).sum(); b=(left[:,3]>t).sum(); print(f"   above {t} dBFS: {a} explained, {b} not")
        w=left[np.argsort(-left[:,3])][:14]; print("   left:"," ".join(f"{x[1]/1e6:.4f}:{x[2]:.0f}@{x[3]:.0f}" for x in w))
        np.save(f"data/work/left_{band}.npy",left)
