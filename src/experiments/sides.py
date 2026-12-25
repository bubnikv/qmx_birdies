"""Claims: (a) birdies equally strong at +f and -f (OK1IAK), (b) odd LO harmonics stronger than even (AB1WX's question). From the 1 kHz sweeps."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from model import *
R={}
n=np.arange(12288)
for b in ("60m","40m","30m","20m","17m","15m"):
    d=np.load(f"data/work/sweep_{b}.npz"); m=d["meta"]; Z=d["iq"]
    for i in range(len(m)):
        lo=m[i,1]; p=np.arange(1,61); T=[("T",pp,pp*lo-np.round(pp*lo/REF)*REF) for pp in p]+[("M",pp,pp*lo-np.round(pp*lo/(4*FMOD))*4*FMOD) for pp in p]+[("S",pp,pp*lo-np.round(pp*lo/PWM)*PWM) for pp in(1,3,5)]
        T=[t for t in T if 1000<abs(t[2])<15000]
        if not T: continue
        D=np.array([t[2] for t in T]); a=amp(Z[i],D); c=amp(Z[i],-D)
        for t,x,y in zip(T,a,c):
            if max(x,y)>-100: R.setdefault(t[0],[]).append((t[1],x,y))
for f,v in R.items():
    v=np.array(v); r=abs(v[:,1]-v[:,2]); print(f"{f}: {len(v)} lines above -100 dBFS, |difference of the two sides| median {np.median(r):.1f} dB, 10..90% {np.percentile(r,10):.1f}..{np.percentile(r,90):.1f}, within 3 dB: {np.mean(r<3):.0%}, over 15 dB: {np.mean(r>15):.0%}")
    if f in "TM":
        t=np.maximum(v[:,1],v[:,2])
        for lo,hi in ((1,20),(21,40),(41,60)): s=(v[:,0]>=lo)&(v[:,0]<=hi); o=v[:,0]%2==1; print(f"    p {lo}-{hi}: odd median {np.median(t[s&o]):.0f} dBFS (n={np.sum(s&o)}), even {np.median(t[s&~o]):.0f} (n={np.sum(s&~o)}); side difference odd {np.median(r[s&o]):.1f}, even {np.median(r[s&~o]):.1f} dB")
