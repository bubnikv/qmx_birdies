"""Birdies against the synthesizer configuration: ordinary dials, the same LO made with VCO 550...900 MHz. Receive only.
 python src/experiments/vcoscan.py rec <name> [seed] [dials per band] [bands, e.g. 17m,15m: then every even N]  -> data/work/vcoscan_<name>.npz (float32 I,Q; meta: band, dial index, firmware's own setting?, time, LO, N, a, b, c)"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time, numpy as np
from fractions import Fraction
from collect import BANDS
SEC=3; TARGETS=(560,600,640,680,720,780,840,890)
def plan(per=8,seed=11,only=None):
    rng=np.random.default_rng(seed); J=[]
    for b,name in enumerate(BANDS):
        if only and name not in only: continue
        lo,hi=BANDS[name]
        for d in range(per):
            dial=int(lo+(hi-lo)*(d+rng.random())/per)//50*50; f=dial-12000; J+=[(b,d,dial,0)]*2
            J+=[(b,d,dial,n) for n in (range(4,127,2) if only else sorted({min(126,2*round(t*1e6/f/2)) for t in TARGETS})) if 540e6<n*f<910e6]
    return [J[i] for i in rng.permutation(len(J))]
if __name__=="__main__":
    v=sys.argv[3:]; J=plan(int(v[1]) if len(v)>1 else 8,int(v[0]) if v else 11,v[2].split(',') if len(v)>2 else None); print(time.ctime(),len(J),"settings, about",round(len(J)*(SEC+.65)/60),"min",flush=True)
    if sys.argv[1]!="rec": sys.exit()
    from qmx import QMX
    M=[];rej=0; raw=f"data/work/vcoscan_{sys.argv[2]}.raw"   # samples go to disk at once, a scan is larger than the free memory
    with QMX() as q, open(raw,"wb") as F:
        for i,(b,d,dial,N) in enumerate(J):
            try:
                r=q.tune(dial)
                if N: x=Fraction((dial-12000)*N,25000000).limit_denominator(1048575); a=int(x); r=q.set_pl(N,a,(x-a).numerator,(x-a).denominator)
                z=q.grab(SEC*48000,.5)
                if q.pll()!=r: raise RuntimeError("registers changed")
            except RuntimeError as e: rej+=1; print("rejected",dial,N,str(e)[:100],flush=True); continue
            M.append((b,d,N==0,time.time(),*r)); F.write(np.stack([z.real,z.imag],1).astype(np.float32).tobytes())
            if i%50==0: print(i,"flags",q.flags,flush=True)
        fl=q.flags
    I=np.memmap(raw,np.float32,"r",shape=(len(M),SEC*48000,2)); np.savez(f"data/work/vcoscan_{sys.argv[2]}.npz",meta=np.array(M,float),iq=I); I._mmap.close(); os.remove(raw); print("SCANDONE",len(M),"rejected",rej,"flags",fl,flush=True)
