"""Complex amplitude curves A+-(D) of every TCXO comb p0/q0 (p0<=64) in the ham bands, plus S and M lines. PLL registers read before and after
each dwell; running USB sample count logged against the PC clock. -> data/work/curve_<band>.npz, data/work/curve_spots.npz, data/work/usbcount.npy"""
import sys, time, numpy as np
from math import gcd, ceil, floor
from qmx import *
from collect import BANDS
from model import PWM, FMOD
D1=np.array([400,1100,2100,3700,5700,8300,11000,15000,20500.]); D1=np.r_[-D1[::-1],D1]
def combs(b,pmax=64):
    lo,hi=(x-12e3 for x in BANDS[b]); return [(p,q) for p in range(1,pmax+1) for q in range(ceil((p*lo-22e3)/25e6),floor((p*hi+22e3)/25e6)+1) if gcd(p,q)==1]
SP=[("S",1,h,h*PWM) for h in (46,61,62,87,121,122,123,156,181,182,183,184)]+[("M",19,44,44*FMOD),("M",21,48,48*FMOD),("M",19,56,56*FMOD)]
class Q(QMX):
    tot=0; log2=[]
    def _cb(self,data,frames,t,status):
        self.tot+=frames; self.log2.append((time.perf_counter(),self.tot)); super()._cb(data,frames,t,status)
if __name__=="__main__":
    if "list" in sys.argv: c={b:combs(b) for b in BANDS}; print({b:len(v) for b,v in c.items()},sum(map(len,c.values()))); print(c); sys.exit()
    rng=np.random.default_rng(7)
    with Q() as q:
        bad=0
        def dwell(dial,n):
            global bad
            r=q.tune(dial); z=q.grab(n,.13); r2=q.pll()
            if r2!=r: raise RuntimeError(f"registers changed during dwell {r} {r2}")
            return r,z
        for b in BANDS:
            t0=time.time(); C=combs(b); J=[(p,k,d) for p,k in C for d in D1]; J=[J[i] for i in rng.permutation(len(J))]; M=[];Z=np.empty((len(J),24000),np.complex64)
            for i,(p,k,d) in enumerate(J): r,Z[i]=dwell(round(k*25e6/p+d/p+12000.7),24000); M.append((p,k,d,time.time(),*r))
            np.savez(f"data/work/curve_{b}.npz",meta=np.array(M,float),iq=Z); print(f"{b} {len(J)} dwells {time.time()-t0:.0f}s flags {q.flags}",flush=True)
        M=[];Z=[]
        for f,p,h,F in SP:
            for d in (-19000,-11000,-5200,-2200,2300,5300,11100,19100): r,z=dwell(round((F+d)/p+12000.7),48000); M.append(("SM".index(f),p,h,d,*r)); Z.append(z)
        np.savez("data/work/curve_spots.npz",meta=np.array(M,float),iq=np.array(Z)); np.save("data/work/usbcount.npy",np.array(q.log2)); print("flags",q.flags,"ALLDONE",flush=True)
