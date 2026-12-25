"""Self-correcting canceller test on the slow sweep: first half of each 1 s dwell adapts, second half is scored.
Per line, the table value may be corrected by at most LIM of its size, so a station on top of a birdie can only be touched by that much."""
import sys, os, numpy as np
from phasors import *
from curvefit import theta
LIM=.25; H=24000
def adapt(P,M,mp,mm,nf):
    th=theta(P,M,mp,mm); e=np.exp(1j*np.arange(1,len(P)+1)*th); o=[]
    for x,m in ((P,mp),(M,mm)):
        d=x/e-m; a=abs(d); s=np.maximum(0,1-(1.5*nf/np.maximum(a,1e-12))**2)      # shrink corrections that are only noise
        d=d*s; o.append(m+d*np.minimum(1,LIM*abs(m)/np.maximum(abs(d),1e-12)))
    return o
def res(P,M,mp,mm): t=theta(P,M,mp,mm); e=np.exp(1j*np.arange(1,len(P)+1)*t); return np.sum(abs(P-mp*e)**2+abs(M-mm*e)**2)
rng=np.random.default_rng(1)
for b in sys.argv[1:]:
    T=loadmodel(b)
    for ps in (0,1):
        fn=f"data/work/long{ps}_{b}.npz"
        if not os.path.exists(fn): continue
        d=np.load(fn); m=d["meta"]; hi=d["hi"]; lo=d["lo"]; A=[]; J=[]
        for i in range(1,len(m)):
            L,N=m[i,1],int(m[i,2]); z=None
            for (p,q,n),C in T.items():
                D=p*L-q*REF
                if n!=N or not 300<abs(D)<FMAX: continue
                if z is None: v=(hi[i].astype(np.int32)<<8)|lo[i]; z=(v[:,0]+1j*v[:,1]).astype(np.complex64)/8388608
                a=dwell(z[:H],p,q,L); c=dwell(z[H:],p,q,L); mp,mm=evalc(C,D,len(a[1])); pw=np.sum(abs(c[1])**2+abs(c[2])**2)
                if pw<1e-9: continue
                n2=2*len(a[1])*c[3]**2*1.93; ap,am=adapt(a[1],a[2],mp,mm,a[3]); fl=lambda x:10*np.log10(max(x-n2,pw*1e-6)/pw)
                A.append((fl(res(c[1],c[2],mp,mm)),fl(res(c[1],c[2],ap,am))))
                k=int(np.argmax(abs(mp))); g=abs(mp[k])*np.exp(2j*np.pi*rng.random()); a1=a[1].copy(); a1[k]+=g; bp,bm=adapt(a1,a[2],mp,mm,a[3]); c1=c[1].copy(); c1[k]+=g
                t=theta(c1,c[2],bp,bm); J.append(20*np.log10(abs(c1[k]-bp[k]*np.exp(1j*(k+1)*t))/abs(g)))
        A=np.array(A); print(f"{b} pass {ps}: n {len(A):2d} table only {np.median(A[:,0]):6.1f} dB (90% {np.quantile(A[:,0],.9):.1f}) -> self-corrected {np.median(A[:,1]):6.1f} dB (90% {np.quantile(A[:,1],.9):.1f}); equal station on birdie: median {np.median(J):+.1f} dB, 10-90% {np.quantile(J,.1):+.1f}..{np.quantile(J,.9):+.1f}",flush=True)
