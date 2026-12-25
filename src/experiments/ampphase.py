"""Amplitude and phase invariants of the TCXO combs from the campaign passes -> data/work/comb_table.csv
 A+_k, A-_k: complex lines at +-(k*D), D=p0*LO-q0*25M.  psi_k=arg(A+_k A-_k), chi_k=arg(A+_k)-k*arg(A+_1): both free of time origin and delay."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import csv, glob, numpy as np
from collections import defaultdict
from model import *
N=72000; n=np.arange(N); w=sum(c*np.cos(2*np.pi*k*n/N) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w/=w.sum()
def cstat(v): v=np.array(v); u=v/abs(v); m=u.mean(); return np.degrees(np.angle(m)),abs(m)
G=defaultdict(list); W=[]
for fn in sorted(glob.glob("data/work/comb_pass*.npz")):
    ps=int(fn[-5]); d=np.load(fn)
    for m,b,z in zip(d['meta'],d['band'],d['iq']):
        p0,q0,off,t,lo=m[:5]; D=p0*lo-q0*REF; zw=(z-z.mean())*w; K=int(22500//abs(D)); a=[None]
        for k in range(1,min(K,24)+1): e=np.exp(-2j*np.pi*k*D/FS*n); a.append((np.sum(zw*e),np.sum(zw*np.conj(e))))
        nf=np.median([abs(np.sum(zw*np.exp(-2j*np.pi*(D*k+s)/FS*n))) for k in (1,2,3) for s in (173,-219)])
        for k in range(1,len(a)): G[b,int(p0),int(q0),k].append((ps,off,*a[k],a[1][0],nf))
if __name__=="__main__":
    rows=[]; sp=[];so=[];rp=[];rc=[]
    for (b,p0,q0,k),v in G.items():
        Ap=np.array([x[2] for x in v]); Am=np.array([x[3] for x in v]); A1=np.array([x[4] for x in v]); nf=np.median([x[5] for x in v]); P=np.array([x[0] for x in v]); O=np.array([x[1] for x in v])
        dp=20*np.log10(abs(Ap)); dm=20*np.log10(abs(Am)); psi,R=cstat(Ap*Am); chi,Rc=cstat(Ap*np.conj(A1/abs(A1))**k)
        s=max(np.median(dp),np.median(dm))-20*np.log10(nf)
        if s<20: continue
        # repeatability: between passes at fixed offset; variation with offset within a pass
        r_pass=np.mean([np.std(dp[O==o]) for o in set(O) if (O==o).sum()>1] or [np.nan]); r_off=np.mean([np.std(dp[P==q]) for q in set(P) if (P==q).sum()>1] or [np.nan])
        rows.append((b,p0,q0,k,k*p0,k*q0*25,np.median(dp),np.median(dm),psi,R,chi,Rc,r_pass,r_off,len(v)))
    with open("data/work/comb_table.csv","w",newline="") as g: c=csv.writer(g); c.writerow("band p0 q0 k p F_MHz plus_dBFS minus_dBFS psi_deg R_psi chi_deg R_chi sd_between_passes_dB sd_with_offset_dB n".split()); c.writerows([[x if not isinstance(x,float) else round(x,3) for x in map(lambda y: float(y) if isinstance(y,np.floating) else y,r)] for r in rows])
    r=np.array([[float(x) for x in q[6:14]] for q in rows]); sel=r[:,0]>-95
    print("lines tabulated",len(rows),"| strong ones",sel.sum()); q=lambda x:f"median {np.nanmedian(x):.2f}, 90% {np.nanquantile(x,.9):.2f}"
    print("amplitude sd between passes dB:",q(r[sel,6])); print("amplitude sd over LO offsets dB:",q(r[sel,7])); print("phase lock R(psi):",f"median {np.median(r[sel,3]):.4f}, worst 10% {np.quantile(r[sel,3],.1):.3f}"," R(chi):",f"median {np.median(r[sel,5]):.4f}, worst 10% {np.quantile(r[sel,5],.1):.3f}")
    df=abs(r[sel,0]-r[sel,1]); print("|A+|/|A-| imbalance dB:",q(df),"max %.1f"%df.max())
    for x in rows:
        if x[3]<=6 and max(x[6],x[7])>-80: print(f"{x[0]} {x[1]}/{x[2]} k{x[3]} p{x[4]} F{x[5]}: {x[6]:.1f} {x[7]:.1f} psi {x[8]:+.0f} (R{x[9]:.3f}) chi {x[10]:+.0f} (R{x[11]:.3f}) sd pass {x[12]:.2f} off {x[13]:.2f}")
