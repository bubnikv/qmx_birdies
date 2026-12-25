"""Best set of panadapter centre frequencies: every wanted centre has a grid point within +-1 kHz, birdie energy minimal.
 python gridopt.py check <band>   predicted vs measured energy on the slow sweep (independent of the level tables)
 python gridopt.py grid  <band>   optimise -> data/quiet_dials_<band>.csv
 python gridopt.py pick  <Hz>     best grid dial for a wanted panadapter centre
Cost of one LO = total power (dB) of predicted birdies in +-22 kHz, |f|>300 Hz (the strongest line dominates it, so it limits both
total and maximum). Every wanted centre gets a dial within 1 kHz that is as good as the best one there (+1 dB)."""
import csv, sys, os, numpy as np
from model import *
from birdies import levels
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RANGE={"60m":(5.250e6,5.450e6),"40m":(7.0e6,7.3e6),"30m":(10.1e6,10.15e6),"20m":(14.0e6,14.35e6),"17m":(18.068e6,18.168e6),"15m":(21.0e6,21.45e6)}
W=22e3; G=300.; ERR=(-2.8,-1.4,0.)     # firmware LO is 0..4 Hz below dial-12k
def sources(b,lo0,lo1):
    """(p, F, power, side) for all sources that can reach the window"""
    T,t=levels(b); S=[]
    tl=lambda p: float(np.interp(p,t[:,0],t[:,1]))
    def seen(fam,p,i,j,est):
        v=T.get((fam,p,i,j)); return v if v is not None else est
    for p in range(1,301):
        for q in range(int(np.floor((p*lo0-W)/REF)),int(np.ceil((p*lo1+W)/REF))+1):
            if q>=0 and p*lo0-W<=q*REF<=p*lo1+W: S.append((p,q*REF,seen("T",p,q,0,tl(p)),0))
    for (fam,p,i,j),v in T.items():
        if fam=="A": S.append((p,i*REF+j*FMOD,v,0))
        elif fam=="M": S.append((p,4*j*FMOD,v,0))
        elif fam in "SUL": S.append((p,j*{"S":PWM,"U":TIM,"L":FS}[fam],v,1 if p%4==1 else -1))
    for p in range(1,41):                 # folding products not seen individually: family estimate
        for j in (-3,-2,-1,1,2,3):
            for i in range(int(np.floor((p*lo0-W-j*FMOD)/REF)),int(np.ceil((p*lo1+W-j*FMOD)/REF))+1):
                F=i*REF+j*FMOD
                if p*lo0-W<=F<=p*lo1+W and ("A",p,i,j) not in T: S.append((p,F,tl(p)-(32 if abs(j)==1 else 42),0))
    return np.array(S)
def cost(b,LO):
    """(total dB, strongest dB) for each LO"""
    LO=np.asarray(LO,float); S=sources(b,LO.min(),LO.max()); tot=np.full(len(LO),1e-13); mx=np.full(len(LO),-130.)
    for p,F,L,side in S:
        D=F-p*LO; m=(abs(D)<W)&(abs(D)>G)
        if side: m&=(np.sign(D)==side)        # f=+(F-p*LO) for p%4==1, mirrored otherwise: one line, always one side of zero
        if side: m=(abs(D)<W)&(abs(D)>G)
        tot[m]+=10**(L/10)*(1 if side else 1.5); mx[m]=np.maximum(mx[m],L)
    return 10*np.log10(tot),mx
def measured(b):
    NS=48000; BW=FS/NS; t=np.arange(NS); w=sum(c*np.cos(2*np.pi*k*t/NS) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w=(w/w.sum()).astype(np.float32)
    f=np.fft.fftshift(np.fft.fftfreq(NS,1/FS)); use=(abs(f)>G)&(abs(f)<W)
    for x in [m*PWM/42 for m in (2,3,5,7,8)]+[1500.234*k for k in range(1,13)]+[999.99*k for k in range(1,5)]: use&=abs(abs(f)-x)>7
    LO=[];E=[];X=[]
    for ps in (0,1):
        d=np.load(os.path.join(HERE,f"data/work/long{ps}_{b}.npz")); M=d["meta"]; hi=d["hi"]; lo=d["lo"]
        for i in range(1,len(M)):
            v=(hi[i].astype(np.int32)<<8)|lo[i]; e,x=energy((v[:,0]+1j*v[:,1]).astype(np.complex64)/8388608,w,use); LO.append(M[i,1]);E.append(e);X.append(x)
    return np.array(LO),np.array(E),np.array(X)
def energy(z,w,use):
    n=len(z); P=np.fft.fftshift(abs(np.fft.fft((z-z.mean())*w))**2); m=np.median(P.reshape(-1,200),1); B=np.interp(np.arange(n),np.arange(n//200)*200+100,m); h=use&(P>20*B)
    pk=h&(P>=np.r_[0,P[:-1]])&(P>=np.r_[P[1:],0]); return 10*np.log10(1e-13+P[h].sum()/2.0),10*np.log10(max(1e-13,P[pk].max() if pk.any() else 0))
def optimise(b,half=1000.,step=10,floor=-108.,slack=1.):
    """For every wanted centre u the best achievable cost v(u)=min over |L-u|<=half. Return the fewest dials found that give each u
    a point within +-half with cost <= v(u)+slack (costs below `floor`, about the visible limit, count as equal)."""
    a,z=RANGE[b]; L=np.arange(a-half,z+half+step,step)
    for D in range(1,1500): L=np.r_[L,np.round(REF/D*np.arange(np.ceil((a-half)*D/REF),np.floor((z+half)*D/REF)+1))]
    L=np.unique(L); R=[cost(b,L+e) for e in ERR]; C=np.max([r[0] for r in R],0); X=np.max([r[1] for r in R],0); K=np.maximum(C,floor)
    U=np.arange(a,z+1,step); i0=np.searchsorted(L,U-half); i1=np.searchsorted(L,U+half,side="right"); v=np.array([K[x:y].min() for x,y in zip(i0,i1)])
    left=np.ones(len(U),bool); o=[]
    while left.any():
        k=np.argmax(left); idx=np.arange(i0[k],i1[k]); idx=idx[K[idx]<=v[k]+slack]          # candidates for the lowest unserved centre
        n=[np.sum(left&(abs(U-L[i])<=half)&(K[i]<=v+slack)) for i in idx]; best=idx[np.lexsort((C[idx],-np.array(n)))[0]]
        o.append(best); left&=~((abs(U-L[best])<=half)&(K[best]<=v+slack))
    return L,C,X,sorted(o),U,v
if __name__=="__main__":
    b=sys.argv[2]
    if sys.argv[1]=="pick":
        u=float(b); b=next((k for k,(a,z) in RANGE.items() if a<=u<=z),None)
        if b is None: sys.exit("outside the measured ranges")
        g=[(float(r["pred_total_dBFS"]),abs(float(r["centre_Hz"])-u),float(r["centre_Hz"])) for r in csv.DictReader(open(os.path.join(HERE,f"data/quiet_dials_{b}.csv"))) if abs(float(r["centre_Hz"])-u)<=1000]
        now=max(cost(b,[u+e])[0][0] for e in ERR); m=min(x[0] for x in g); c,_,f=min((x for x in g if x[0]<=m+1),key=lambda x:x[1])
        print(f"centre {u:.0f}: predicted birdie power {max(now,-120):.0f} dBFS\nuse    {f:.0f} ({f-u:+.0f} Hz), dial {f+12000:.0f}: {c:.0f} dBFS"+("  (no real gain, stay)" if now<=c+3 else ""))
    elif sys.argv[1]=="check":
        LO,E,X=measured(b); np.savez(os.path.join(HERE,f"data/work/energy_{b}.npz"),LO=LO,E=E,X=X); C,M=cost(b,LO); r=lambda x,y:np.corrcoef(np.argsort(np.argsort(x)),np.argsort(np.argsort(y)))[0,1]
        q=np.argsort(C); k=len(q)//10
        print(f"{b}: {len(LO)} dials; rank correlation predicted/measured energy {r(C,E):.2f}, strongest {r(M,X):.2f}; error median {np.median(C-E):+.1f} dB, 10-90% {np.quantile(C-E,.1):+.1f}..{np.quantile(C-E,.9):+.1f}; measured energy: best-predicted 10% {np.median(E[q[:k]]):.0f}, all {np.median(E):.0f}, worst-predicted 10% {np.median(E[q[-k:]]):.0f} dBFS; worst single: {E[q[:k]].max():.0f} / {E.max():.0f}")
    else:
        L,C,X,o,U,v=optimise(b); g=L[o]
        with open(os.path.join(HERE,f"data/quiet_dials_{b}.csv"),"w",newline="") as fh:
            w=csv.writer(fh); w.writerow(["centre_Hz","dial_Hz","pred_total_dBFS","pred_strongest_dBFS"]); w.writerows([(f"{x:.0f}",f"{x+12000:.0f}",f"{max(C[i],-120):.1f}",f"{X[i]:.1f}") for x,i in zip(g,o)])
        a,z=RANGE[b]; got=np.array([min(C[i] for i in o if abs(L[i]-u)<=1000) for u in U]); cu=np.interp(U,L,C); near=np.array([min(abs(g-u)) for u in U])
        print(f"{b}: {len(g)} dials, median spacing {np.median(np.diff(g)):.0f} Hz, farthest needed {near.max():.0f}; predicted total birdie power dBFS (median / 90% / worst): as tuned {np.median(cu):.0f}/{np.quantile(cu,.9):.0f}/{cu.max():.0f}  grid {np.median(got):.0f}/{np.quantile(got,.9):.0f}/{got.max():.0f}")
