"""Reported noise bands (3524 7037 14055 21087 28110 kHz): is the noise floor raised where p*LO = k*MCLK, p=7? From the sweeps already recorded."""
import glob, numpy as np
from model import *
MCLK=4*FMOD; n=np.arange(4096); w=np.hanning(4096)
def floor(z):
    S=np.mean([abs(np.fft.fft((z[i:i+4096]-z.mean())*w))**2 for i in range(0,len(z)-4095,2048)],0)/(w@w)/FS; f=np.fft.fftfreq(4096,1/FS)
    return [10*np.log10(np.median(S[(f*s>3000)&(f*s<20000)])) for s in(1,-1)]
for b in ("60m","40m","30m","20m","17m","15m"):
    d=np.load(f"data/work/sweep_{b}.npz"); m=d["meta"]; Z=d["iq"]; lo=m[:,1]; F=np.array([floor(z) for z in Z]); f=F.mean(1); base=np.median(f)
    print(f"{b}: {len(f)} dials, floor median {base:.1f} dBFS/Hz, 5..95% {np.percentile(f,5)-base:+.1f} {np.percentile(f,95)-base:+.1f}")
    i=np.argsort(-f)[:10]; print("   highest:"," ".join(f"{lo[j]/1e3:.0f}:{f[j]-base:+.1f}" for j in sorted(i,key=lambda j:lo[j])))
    k=round(7*np.median(lo)/MCLK); D=7*lo-k*MCLK
    for c in np.arange(-400,401,50): 
        s=abs(D/1e3-c)<25
        if s.any(): print(f"   7LO-{k}MCLK {c:+4d} kHz: {np.median(f[s])-base:+.2f} (n={s.sum()})",end="")
    print()
