"""Quadrature vs divider N, using directly received internal harmonics as the test tone."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from qmx import *
from plexp import setpl, frac
from model import *
T=[("60m",46*PWM,1,(126,124,116,114)),("40m",61*PWM,1,(126,122,118,102,90,84)),("30m",87*PWM,1,(84,76,74,70,64)),("20m",44*FMOD,19,(64,58,52,46,44,42)),("17m",56*FMOD,19,(32,34,42,46,48)),("15m",182*PWM,1,(28,30,32,34,42))]
with QMX() as q:
    for b,F,p,Ns in T:
        lo=(F-(7100. if p==1 else -7100.))/p; o=[]
        for N in Ns:
            q.tune(round(lo+12000)); r,ok=setpl(q,N,frac(lo,N)); f=F-p*r[0]
            v=[]
            for _ in range(3):
                z=q.grab(12288,.13); v.append([10**(x/10) for x in amp(z,np.array([f,-f,f+61,-f+61]))])
            t,i,n1,n2=10*np.log10(np.mean(v,0)); o.append(f"N{N}{'' if ok else '(rej)'} {t:.0f}/{i:.0f}")
        print(f"{b} f {f:.0f} noise {n1:.0f}: tone/image dBFS "+"  ".join(o))
