"""Slow independent sweep of all bands: 500 Hz grid as two interleaved, time-separated passes (random +-100 Hz jitter), 1 s dwells,
PLL registers read before and after every dwell. Stored as packed 24-bit samples; use load()."""
import sys, time, numpy as np
from collect import BANDS
NS=48000
def load(fn,i=None):
    d=np.load(fn); hi,lo=d["hi"],d["lo"]
    if i is not None: hi,lo=hi[i],lo[i]
    v=(hi.astype(np.int32)<<8)|lo; return d["meta"],(v[...,0]+1j*v[...,1]).astype(np.complex64)/8388608
if __name__=="__main__":
    from qmx import QMX
    rng=np.random.default_rng(11)
    with QMX() as q:
        for ps in (0,1):
            for b in BANDS:
                lo,hi=BANDS[b]; dial=np.arange(lo+500*ps,hi+1,1000.)+rng.integers(-100,101,len(np.arange(lo+500*ps,hi+1,1000.)))
                H=np.empty((len(dial),NS,2),np.int16); L=np.empty((len(dial),NS,2),np.uint8); M=[]; bad=0; t0=time.time()
                for i,d in enumerate(dial):
                    r=q.tune(int(d)); z=q.grab(NS,.15)
                    if q.pll()!=r: bad+=1
                    v=np.round(np.stack([z.real,z.imag],-1).astype(np.float64)*8388608).astype(np.int32); H[i]=v>>8; L[i]=v&255; M.append((int(d),*r,time.time()))
                np.savez(f"data/work/long{ps}_{b}.npz",meta=np.array(M,float),hi=H,lo=L); print(f"pass {ps} {b}: {len(dial)} dwells {time.time()-t0:.0f}s, register mismatches {bad}, audio flags {q.flags}",flush=True)
    print("LONGDONE",flush=True)
