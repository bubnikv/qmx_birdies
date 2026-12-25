import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import os, numpy as np
from model import *
n=4096; w=np.hanning(n); fr=np.fft.fftfreq(n,1/FS)
def floor(z):
    S=np.mean([abs(np.fft.fft((z[i:i+n]-z.mean())*w))**2 for i in range(0,len(z)-n+1,n//2)],0)/(w@w)/FS
    return [10*np.log10(np.median(S[(fr*s>3000)&(fr*s<20000)])) for s in(1,-1)]
def floors(b):
    fn=f"data/work/floor_{b}.npz"
    if not os.path.exists(fn):
        d=np.load(f"data/work/sweep_{b}.npz"); Z=d["iq"]; np.savez(fn,lo=d["meta"][:,1],f=np.array([floor(z) for z in Z]))
    d=np.load(fn); return d["lo"],d["f"]
