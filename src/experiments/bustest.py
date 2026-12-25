"""Bus activity test, interleaved: idle / CAT queries only (USB traffic) / rewriting identical PLL registers (I2C traffic) at 20 per second. Clean LO, no comb in band."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time, numpy as np
from qmx import *
from birdies import plan
from model import FS as FT
if __name__=="__main__":
    O=[]
    with QMX() as q:
        for dial in (7074500,14074500,21094500):
            s,o,f,N,a,num,c,n=next(x for x in plan(dial) if x[3]); q.tune(round(f+12000)); r=q.set_pl(N,a,num,c or 1); time.sleep(.5)
            for rep in range(5):
                for mode in ("idle","cat","i2c"):
                    with q.lock: q.buf,q.n=[],0
                    t0=time.time()
                    while time.time()-t0<3.6:
                        if mode=="cat": q.ask("PL")
                        if mode=="i2c": q.cmd(f"PL{N}|{a}|{num}|{c or 1}")
                        time.sleep(.05)
                    with q.lock: raw=b"".join(q.buf)
                    x=np.frombuffer(raw,np.uint8)[:len(raw)//6*6].reshape(-1,3).astype(np.int32); v=((x[:,0]|x[:,1]<<8|x[:,2]<<16)^0x800000)-0x800000; z=(v[0::2]+1j*v[1::2])[-160000:]/8388608
                    assert q.pll()==r; z=z-z.mean(); B=z[:len(z)//4096*4096].reshape(-1,4096)*np.hanning(4096); S=np.mean(abs(np.fft.fft(B))**2,0)/(4096*.375)/FT; fr=abs(np.fft.fftfreq(4096,1/FT))
                    O.append((dial,mode,*[10*np.log10(np.median(S[(fr>=l)&(fr<h)])) for l,h in ((100,320),(320,1000),(2000,20000))],20*np.log10(abs(z).max()/np.sqrt(np.mean(abs(z)**2)))))
    print("median of 5: dBFS/Hz at 100-320, 320-1000, 2k-20k Hz; peak/rms dB")
    for d in (7074500,14074500,21094500):
        for m in ("idle","cat","i2c"): v=np.array([o[2:] for o in O if o[:2]==(d,m)]); print(d,m,np.median(v,0).round(1),"sd",v.std(0).round(1))
    print("BUSDONE")
