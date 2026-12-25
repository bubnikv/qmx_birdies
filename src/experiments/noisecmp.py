"""Noise 100-320 Hz from the centre and at 2-20 kHz (medians), same dials, three states"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from phasecmp import load, BANDS
S=[load(n) for n in ("curve","short1","dummy2")]; f=abs(np.fft.fftfreq(24000,1/48007.48)); w=np.hanning(24000)
def nz(z): P=abs(np.fft.fft((z-z.mean())*w/w.sum()))**2; return [10*np.log10(np.median(P[(f>a)&(f<b)])) for a,b in ((100,320),(2e3,20e3))]
for i,b in enumerate(BANDS):
    K=[k for k in S[0] if k[0]==i and all(k in s for s in S)]; v=np.array([[nz(s[k][0][1]) for s in S] for k in K]); d=np.median(v[:,1:]-v[:,:1],0); print(b,"near centre: short %+.1f dummy2 %+.1f | 2-20 kHz: short %+.1f dummy2 %+.1f"%(d[0,0],d[1,0],d[0,1],d[1,1]))
