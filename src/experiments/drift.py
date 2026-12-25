"""Same PLL registers, different times: how much do comb amplitudes/phases change? Reference = pass 0. Also delay-equivalent of the change."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from phasors import dwell
from curvefit import theta
from model import REF
D=[np.load(f"data/work/comb_pass{p}.npz") for p in range(3)]
for b in sys.argv[1:]:
    O={1:[],2:[]}; same=0; dt={1:[],2:[]}; A={1:[],2:[]}
    Z=[d["iq"] for d in D]
    for i in np.where(D[0]["band"]==b)[0]:
        m=[d["meta"][i] for d in D]; w=[dwell(z[i][:48000],int(m[0][0]),int(m[0][1]),x[4]) for z,x in zip(Z,m)]
        for p in (1,2):
            if not np.array_equal(m[p][4:9],m[0][4:9]): continue
            P0,M0,P,M=w[0][1],w[0][2],w[p][1],w[p][2]; s=np.sum(abs(P)**2+abs(M)**2)
            if s<1e-8: continue
            t=theta(P,M,P0,M0); e=np.exp(1j*np.arange(1,len(P)+1)*t); n2=4*len(P)*w[0][3]**2*1.93
            O[p].append(10*np.log10(max(np.sum(abs(P-P0*e)**2+abs(M-M0*e)**2)-n2,s*1e-6)/s)); dt[p].append((m[p][3]-m[0][3])/60); A[p].append(10*np.log10(s/np.sum(abs(P0)**2+abs(M0)**2)))
    print(f"{b}: "+"  |  ".join(f"after {np.median(dt[p]):.1f} min: change {np.median(O[p]):.1f} dB (worst {np.max(O[p]):.1f}), level {np.median(A[p]):+.3f} dB, n {len(O[p])}" for p in (1,2)))
