"""Amplitude + phase model of all TCXO birdies.
 build <bands>: fit data/work/curve_<band>.npz -> data/line_amplitude_phase_<band>.json
 test  <bands>: (1) held-out curve dwells, (2) campaign passes at other LOs, (3) the original sweeps at random dials
synth(band, lo, N) gives, for every comb in the window: D and the complex lines at +-kD, up to ONE unknown time phase th per comb
(line k carries e^{jk th}; the mirror line conj)."""
import sys, os, json, glob, numpy as np
from curvefit import extract, theta, KM
from model import REF, FS, wrap
FMAX=22.5e3; X0=2e4
def basis(x,deg): return np.vander(x,deg+1,increasing=True)
def fit(dw,degs=(5,4,3),it=30,snr=4.):
    """dw list of (D,P,M,noise). joint fit of curves and per-dwell phase, robust weights"""
    K=max(len(d[1]) for d in dw); nf=np.median([d[3] for d in dw])
    S=[np.sqrt(np.mean([abs(d[1][k])**2+abs(d[2][k])**2 for d in dw if len(d[1])>k])) for k in range(K)]
    ks=[k for k in range(K) if S[k]>snr*nf and sum(len(d[1])>k for d in dw)>=4]
    if not ks: return None
    # gauge start: smallest k carries the phase
    k0=ks[0]+1; th=np.array([np.angle(d[1][k0-1] if S[k0-1] and abs(d[1][k0-1])>abs(d[2][k0-1]) else d[2][k0-1])/k0 if len(d[1])>=k0 else 0. for d in dw])
    dw=[d for d in dw]; C={}
    for r in range(it):
        for k in ks:
            I=[i for i,d in enumerate(dw) if len(d[1])>k]; x=np.array([(k+1)*dw[i][0]/X0 for i in I]); y=np.array([[dw[i][1][k],dw[i][2][k]] for i in I])*np.exp(-1j*(k+1)*th[I])[:,None]
            dg=min(5 if r>8 else 1,max(0,(len(I)-3)//2)); V=basis(x,dg); w=np.ones(len(I))
            for _ in range(4): c=np.linalg.lstsq(V*w[:,None],y*w[:,None],rcond=None)[0]; e=np.sqrt(np.sum(abs(y-V@c)**2,1)); s=np.median(e)+.3*nf; w=1/np.sqrt(1+(e/(2.5*s))**2)
            C[k+1]=(c,x.min(),x.max())
        for i,(D,P,M,_) in enumerate(dw):
            mp,mm=evalc(C,D,len(P)); th[i]=theta(P,M,mp,mm)
    return C
def evalc(C,D,K):
    mp=np.zeros(K,complex); mm=np.zeros(K,complex)
    for k,(c,a,b) in C.items():
        if k<=K: x=np.clip(k*D/X0,a,b); v=basis(np.array([x]),len(c)-1)@c; mp[k-1],mm[k-1]=v[0]
    return mp,mm
def dwell(z,p,q,lo):
    D=p*lo-q*REF; K=min(KM,int(FMAX//abs(D))); P,M=extract(z,D,K); n=len(z); w=np.hanning(n); w/=w.sum(); t=np.arange(n)
    nf=np.median([abs(np.sum(z*w*np.exp(-2j*np.pi*f/FS*t))) for f in (5333.,-7411.,9127.,-12953.,17219.,-20333.)]); return D,P,M,nf
def load(b):
    d=np.load(f"data/work/curve_{b}.npz"); G={}
    for m,z in zip(d['meta'],d['iq']): G.setdefault((int(m[0]),int(m[1]),int(m[5])),[]).append(dwell(z,int(m[0]),int(m[1]),m[4]))
    return G
def build(b,save=True,G=None,keep=None):
    G=G or load(b); T={}
    for key,dw in G.items():
        dw=dw if keep is None else [d for i,d in enumerate(dw) if keep(i)]
        if len(dw)<4: continue
        C=fit(dw)
        if C: T[key]=C
    if save: json.dump([dict(p=p,q=q,N=N,lines={k:dict(plus=[[x.real,x.imag] for x in c[:,0]],minus=[[x.real,x.imag] for x in c[:,1]],xmin=a,xmax=z) for k,(c,a,z) in C.items()}) for (p,q,N),C in T.items()],open(f"data/line_amplitude_phase_{b}.json","w"))
    return T
def loadmodel(b):
    T={}
    for r in json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"data",f"line_amplitude_phase_{b}.json"))):
        T[r["p"],r["q"],r["N"]]={int(k):(np.array([[complex(*x),complex(*y)] for x,y in zip(v["plus"],v["minus"])]),v["xmin"],v["xmax"]) for k,v in r["lines"].items()}
    return T
def synth(T,lo,N):
    """[(p0,q0,D,P[],M[])] for every comb with a line inside the passband at this LO"""
    o=[]
    for (p,q,n),C in T.items():
        D=p*lo-q*REF
        if n==N and 1<abs(D)<FMAX: K=min(KM,int(FMAX//abs(D))); o.append((p,q,D,*evalc(C,D,K)))
    return o
def waveform(D,P,M,th,n):
    t=np.arange(n)*2*np.pi*D/FS; z=np.zeros(n,complex)
    for k in range(1,len(P)+1): z+=P[k-1]*np.exp(1j*k*(th+t))+np.conj(M[k-1]*np.exp(1j*k*(th+t)))   # extract() returns conj(line at -kD)
    return z
def resid(C,d):
    D,P,M,nf=d; mp,mm=evalc(C,D,len(P)); t=theta(P,M,mp,mm); e=np.exp(1j*np.arange(1,len(P)+1)*t); return np.sum(abs(P)**2+abs(M)**2),np.sum(abs(P-mp*e)**2+abs(M-mm*e)**2),nf,2*len(P)*nf**2*1.93
def rep(nm,R):
    R=np.array(R)
    if len(R): R=np.c_[R[:,0],np.maximum(R[:,1]-R[:,3],R[:,0]*1e-7),R[:,2]]; x=10*np.log10(R[:,1]/R[:,0]); print(f"   {nm}: n {len(R)}, comb power median {10*np.log10(np.median(R[:,0])):.0f} dBFS, residual dB 10/50/90% {np.quantile(x,.1):.1f}/{np.median(x):.1f}/{np.quantile(x,.9):.1f}, worst {x.max():.1f}",flush=True)
if __name__=="__main__":
    for b in sys.argv[2:]:
        G=load(b)
        if sys.argv[1]=="build": T=build(b,G=G); print(b,len(T),"combs",sum(map(len,T.values())),"line pairs",flush=True)
        T=loadmodel(b); print("==",b)
        H=build(b,save=False,G=G,keep=lambda i:i%4!=1); R=[resid(H[k],d) for k,dw in G.items() if k in H for i,d in enumerate(dw) if i%4==1]; rep("held-out curve dwells",[r for r in R if r[0]>1e-9])
        R=[]
        for fn in glob.glob("data/work/comb_pass*.npz"):
            c=np.load(fn)
            for m,bb,z in zip(c['meta'],c['band'],c['iq']):
                k=(int(m[0]),int(m[1]),int(m[5]))
                if bb==b and k in T: R.append(resid(T[k],dwell(z[:24000],k[0],k[1],m[4])))
        rep("campaign passes (other LOs, other run)",R)
        s=np.load(f"data/work/sweep_{b}.npz"); ok=np.load(f"data/work/ok_sweep_{b}.npy"); R=[]
        for i in range(1,len(ok)):
            if ok[i]<1: continue
            L=s['meta'][i]
            for (p,q,N),C in T.items():
                D=p*L[1]-q*REF
                if N==int(L[2]) and 300<abs(D)<FMAX: r=resid(C,dwell(s['iq'][i],p,q,L[1])); R.append(r) if r[0]>1e-9 else None
        rep("original sweeps, random dials, RF-verified",R)
