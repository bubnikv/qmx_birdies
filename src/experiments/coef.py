"""Complex T-line coefficients from the RF-verified sweep dwells -> data/work/coef_<band>.npy
row: p q n  |A+|dB |A-|dB  psi R_psi  sd_dB  noise_dB  |cI|dB |cQ|dB arg(cQ/cI)
A+ at f=+(p*LO-q*25M), A- at the mirror. cI=(A+ + A-*)/2, cQ=(A+ - A-*)/2j are the I and Q channel phasors."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from model import *
from residual import lines
N=12288; n=np.arange(N); w=sum(c*np.cos(2*np.pi*k*n/N) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w/=w.sum()
def A(z,f): return np.sum(z*w*np.exp(-2j*np.pi*f/FS*n))
def run(b):
    d=np.load(f"data/work/sweep_{b}.npz"); ok=np.load(f"data/work/ok_sweep_{b}.npy"); L=d['meta'][:,1]; G={}
    for i in range(1,len(L)):
        if ok[i]<1: continue
        lo=L[i]; z=d['iq'][i]-d['iq'][i].mean(); p=np.arange(1,301); q=np.round(p*lo/REF); D=p*lo-q*REF; k=np.where((abs(D)<22.5e3)&(abs(D)>250))[0]
        if not len(k): continue
        nf=np.median([abs(A(z,s)) for s in (5333.,-7411.,9127.,-12953.,17219.)])
        for x in k: G.setdefault((int(p[x]),int(q[x])),[]).append((A(z,D[x]),A(z,-D[x]),nf))
    R=[]
    for (p,q),v in G.items():
        v=np.array(v); a,m=v[:,0],v[:,1]; nf=np.median(abs(v[:,2])); s=a*m; ap,am=(np.sqrt(max(np.mean(abs(x)**2)-nf**2,1e-14)) for x in (a,m))
        if max(ap,am)<6*nf: continue
        psi=np.angle(s.sum()); r=abs(s.sum())/abs(s).sum()
        cp=ap; cm=am*np.exp(-1j*psi)                     # gauge arg(A+)=0 => A-* has phase -psi
        cI=(cp+cm)/2; cQ=(cp-cm)/2j
        R.append((p,q,len(v),20*np.log10(ap),20*np.log10(am),np.degrees(psi),r,np.std(20*np.log10(abs(a)+1e-9)),20*np.log10(nf),20*np.log10(abs(cI)),20*np.log10(abs(cQ)),np.degrees(np.angle(cQ/cI))))
    R=np.array(R); np.save(f"data/work/coef_{b}.npy",R); return R
if __name__=="__main__":
    for b in sys.argv[1:]:
        R=run(b); g=np.gcd(R[:,0].astype(int),R[:,1].astype(int)); print(f"== {b}: {len(R)} T sources; |A+|-|A-| dB and psi by p mod 4 (sources >15 dB over noise)")
        s=R[np.maximum(R[:,3],R[:,4])>R[:,8]+15]
        for m in range(4):
            x=s[s[:,0]%4==m]
            if len(x)==0: continue
            u=np.exp(1j*np.radians(x[:,5])).mean(); df=x[:,3]-x[:,4]
            print(f"  p%4={m}: n {len(x):3d}  imbalance {np.median(df):+5.1f} (10-90% {np.quantile(df,.1):+.0f}..{np.quantile(df,.9):+.0f})  psi mean {np.degrees(np.angle(u)):+4.0f} concentration {abs(u):.2f} | cQ/cI dB {np.median(x[:,10]-x[:,9]):+.1f}")
