"""ADC-modulator folding: p*LO - q*25M - j*FMOD, by j, with detuned control; amplitude relative to noise."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from model import *
from model import _w
for band in sys.argv[1:]:
    d=np.load(f"data/work/sweep_{band}.npz"); L=d['meta'][:,1]; iq=d['iq']; nz=2**16
    F=[20*np.log10(abs(np.fft.fft(z*_w,nz))+1e-12) for z in iq]; fl=[np.median(x) for x in F]
    p=np.arange(1,131)
    print(f"== {band}   j: lines hits max dBFS (p) | control hits")
    for j in range(-8,9):
        r=[]
        for sc in (1.0,1.0007):
            n=h=0; best=(-200,0,0)
            for i in range(1,len(L)):
                Dt=p*L[i]-np.round(p*L[i]/REF)*REF; Dt=np.abs(Dt[abs(Dt)<26.4e3])
                x=p*L[i]-j*FMOD*sc; D=x-np.round(x/REF)*REF; m=(abs(D)<23.9e3)&(abs(D)>1500)
                for pp,f in zip(p[m],D[m]):
                    if j and len(Dt) and np.min(abs(abs(f)-Dt))<60: continue
                    a=max(F[i][int(round(s*f/FS*nz))%nz] for s in (1,-1)); n+=1
                    if a-fl[i]>15: h+=1; best=max(best,(a,pp,L[i]))
            r.append((n,h,best))
        print(f"  j={j:+d} {r[0][0]:4d} {r[0][1]:4d} {r[0][1]/max(r[0][0],1):.2f}  {r[0][2][0]:6.1f} (p{r[0][2][1]}, LO {r[0][2][2]/1e6:.4f}) | {r[1][1]}")
