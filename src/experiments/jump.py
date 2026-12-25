"""SMPS harmonic strength against time after a dial jump of given size (40m k=61 at 7096.953 kHz, 30m k=87)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np, time
from qmx import *
from model import PWM, FS as FT
def track(z,f,n=9600):
    w=np.hanning(n); w/=w.sum(); t=np.arange(n); return [20*np.log10(abs(np.sum(z[i:i+n]*w*np.exp(-2j*np.pi*f/FT*t)))+1e-12) for i in range(0,len(z)-n+1,n)]
raw=[]
with QMX() as q:
    for b,k,target in (("40m",61,7100300),("30m",87,10130300)):
        for j in (0,300,1000,2000,3000,5000,10000,20000,-20000):
            q.tune(target-j); time.sleep(.9); r=q.tune(target) if j else q.pll(); z=q.grab(FS*2,0.0); f=k*PWM-r[0]; a=track(z,f)
            print(f"{b} jump {j:+6d}: "+" ".join(f"{x:.0f}" for x in a)); raw.append(z)
np.save("data/work/jump.npy",np.array(raw))
