"""Same LO, different output divider N => only the Si5351 VCO frequency (N*LO) changes. Birdies, DC skirt and DC level versus VCO."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from model import *
d=np.load("data/work/plexp.npz"); T=d["tag"]; M=d["meta"]; Z=d["iq"]; NS=48000; n=np.arange(NS)
w=sum(c*np.cos(2*np.pi*k*n/NS) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w/=w.sum(); f=np.fft.fftfreq(NS,1/FS)
for b in ("17m","20m","40m"):
    print(b)
    for t,m,z in zip(T,M,Z):
        if t[0]!="B" or t[1]!=b: continue
        S=abs(np.fft.fft((z-z.mean())*w))**2; sk=[10*np.log10(np.median(S[(abs(f)>=a)&(abs(f)<c)])) for a,c in ((60,160),(320,900),(2100,2900))]
        F=np.where((abs(f)>1200)&(abs(f)<22e3),S,0); pk=[]
        for _ in range(3): k=np.argmax(F); pk.append(f"{f[k]:.0f}:{10*np.log10(F[k]):.0f}"); F[max(0,k-8):k+9]=0
        v=m[0]*m[1]/1e6; print(f"  {t[2]:4s} VCO {v:6.1f} MHz {'IN ' if 600<=v<=900 else 'OUT'} DC {20*np.log10(abs(z.mean())):6.1f} dBFS  skirt 60-160/320-900/2100-2900 Hz {sk[0]:.1f} {sk[1]:.1f} {sk[2]:.1f}  top birdies {' '.join(pk)}")
