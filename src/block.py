import numpy as np
from model import *
from model import _w
print("fs/32 =",FS/32)
for b in ("60m","40m","30m","20m","17m","15m"):
    d=np.load(f"data/work/sweep_{b}.npz"); L=d['meta'][:,1]; acc=0; cnt=0; f=np.arange(200,4000,0.5)
    nz=2**17; S=np.mean([abs(np.fft.fft(z*_w,nz))**2 for z in d['iq'][1::3]],0)   # incoherent stack: tuning-independent lines stay
    med=np.median([10*np.log10(abs(np.fft.fft(z*_w,nz))**2+1e-20) for z in d['iq'][1::6]],0)
    fr=np.fft.fftfreq(nz,1/FS); o=np.argsort(fr); fr=fr[o]; med=med[o]
    from scipy.ndimage import median_filter
    e=med-median_filter(med,401); pk=[i for i in np.where((e>3)&(abs(fr)>120))[0] if e[i]==e[max(0,i-60):i+61].max()]
    pk=sorted(pk,key=lambda i:-e[i])[:12]; print(b,"fixed lines:"," ".join(f"{fr[i]:.1f}:{med[i]:.0f}(+{e[i]:.0f})" for i in pk))
