"""Frozen phasor model vs the slow sweep passes (never used in the fit): comb residual per band and pass, plus best single complex gain per band as drift indicator."""
import sys, os, numpy as np
from phasors import *
for b in sys.argv[1:]:
    T=loadmodel(b)
    for ps in (0,1):
        fn=f"data/work/long{ps}_{b}.npz"
        if not os.path.exists(fn): print(b,ps,"not recorded yet"); continue
        d=np.load(fn); M=d["meta"]; hi=d["hi"]; lo=d["lo"]; R=[]; G=[]
        for i in range(1,len(M)):
            L,N=M[i,1],int(M[i,2]); z=None
            for (p,q,n),C in T.items():
                D=p*L-q*REF
                if n!=N or not 300<abs(D)<FMAX: continue
                if z is None: v=(hi[i].astype(np.int32)<<8)|lo[i]; z=(v[:,0]+1j*v[:,1]).astype(np.complex64)/8388608
                w=dwell(z,p,q,L)
                r=resid(C,w)
                if r[0]<1e-9: continue
                R.append(r); mp,mm=evalc(C,w[0],len(w[1])); G.append((np.sum(abs(w[1])**2+abs(w[2])**2),np.sum(abs(mp)**2+abs(mm)**2)))
        R=np.array(R); G=np.array(G); x=10*np.log10(np.maximum(R[:,1]-R[:,3],R[:,0]*1e-7)/R[:,0]); g=10*np.log10(G[:,0]/G[:,1])
        print(f"{b} pass {ps} ({(M[0,6]-1798205400)/60:+.0f} min from curves): combs {len(R):3d}, residual dB 10/50/90% {np.quantile(x,.1):.1f}/{np.median(x):.1f}/{np.quantile(x,.9):.1f}, power vs model median {np.median(g):+.2f} dB",flush=True)
