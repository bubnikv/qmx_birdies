"""Do T lines with p close to the output divider N stand out? (fractional-divider spurs m*VCO-q*25MHz alias to p=m*N-k)"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import csv, numpy as np
from model import *
NB={"60m":126,"40m":126,"30m":84,"20m":64,"17m":32,"15m":28}
for b,N in NB.items():
    T=[(int(r["p"]),int(r["i"]),float(r["max_dBFS"])) for r in csv.DictReader(open(f"data/birdie_levels_{b}.csv")) if r["family"]=="T"]
    p=np.array([t[0] for t in T]); v=np.array([t[2] for t in T])
    out=[]
    for m in (.5,1,2):
        near=abs(p-m*N)<=3; ref=(abs(p-m*N)>3)&(abs(p-m*N)<=max(12,.25*N))
        if near.any() and ref.any(): out.append(f"m={m}: near {np.max(v[near]):.0f}/{np.median(v[near]):.0f} ({near.sum()}) around {np.max(v[ref]):.0f}/{np.median(v[ref]):.0f} ({ref.sum()})")
    print(b,N,"max/median:",' | '.join(out))
    big=sorted([(v[i],p[i],T[i][1]) for i in range(len(p)) if p[i]>60],reverse=True)[:8]; print("    strongest with p>60:",[(int(a[1]),a[2],round(a[0])) for a in big])
d=np.load("data/work/plexp.npz"); T=d["tag"]; M=d["meta"]; Z=d["iq"]; print("plexp",Z.shape,M.shape,[tuple(t) for t in T[:3]],M[0])
NS=Z.shape[1]; n=np.arange(NS); w=sum(c*np.cos(2*np.pi*k*n/NS) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w/=w.sum()
for b in ("17m","20m","40m"):
    I=[i for i,t in enumerate(T) if t[0]=="B" and t[1]==b]; R={}
    for i in I:
        lo=M[i][0]; p=np.arange(1,301); q=np.round(p*lo/REF); D=p*lo-q*REF; k=(abs(D)>400)&(abs(D)<20000)
        for pp,qq,dd in zip(p[k],q[k],D[k]):
            a=max(20*np.log10(abs(np.sum(Z[i]*w*np.exp(-2j*np.pi*s*dd/FS*n)))+1e-12) for s in(1,-1)); R.setdefault((int(pp),int(qq)),{})[int(M[i][1])]=(a,dd)
    print(b,"LO",sorted({round(M[i][0],1) for i in I}),"N",[int(M[i][1]) for i in I])
    for kk,v in sorted(R.items()):
        a=[x[0] for x in v.values()]
        if max(a)>-108: print("   p,q",kk,"D %.0f"%list(v.values())[0][1]," ".join(f"{N}:{x[0]:.0f}" for N,x in sorted(v.items())))
