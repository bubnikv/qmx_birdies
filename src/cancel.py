"""Filtering test on recorded IQ: predict line frequencies from the PL readback only, then remove them.
 A: least-squares amplitude from the first half of a dwell, subtracted from the second half (true prediction)
 B: narrow tracking notch = least-squares over 0.128 s blocks (removes +-~8 Hz around each line)"""
import numpy as np
from model import *
from birdies import predict
h=6144
def resid(z,f):
    w=np.hanning(len(z)); w/=w.sum(); n=np.arange(len(z)); return 20*np.log10(abs(np.sum(z*w*np.exp(-2j*np.pi*f/FS*n)))+1e-12)
import sys
for b in sys.argv[1:]:
    d=np.load(f"data/work/sweep_{b}.npz"); gA=[];gB=[];cost=[];nl=[]
    for i in range(1,len(d["iq"]),1 if b=="30m" else 3):
        z=d['iq'][i]; lo=d['meta'][i,1]; P=[x for x in predict(lo,-104.) if abs(x[1])>300]
        if not P or P[0][0]<-92: continue
        f=[]; 
        for x in P:
            if all(abs(x[1]-y)>12 for y in f): f.append(x[1])
        f=np.array(f); n=np.arange(2*h); E=np.exp(2j*np.pi*np.outer(n,f)/FS); a=np.linalg.lstsq(E[:h],z[:h],rcond=None)[0]; r=z[h:]-E[h:]@a
        a2=np.linalg.lstsq(E[h:],z[h:],rcond=None)[0]; r2=z[h:]-E[h:]@a2
        for g in f[:2]:
            u=resid(z[h:],g)
            if u>-92: gA.append(u-resid(r,g)); gB.append(resid(r2,g))
        nl.append(len(f)); cost.append(2*len(f)*8/48007)
    print(f"{b}: strong lines {len(gA)}, predicted subtraction median {np.median(gA):.0f} dB (10%..90% {np.quantile(gA,.1):.0f}..{np.quantile(gA,.9):.0f}); after tracking notch residual median {np.median(gB):.0f} dBFS; lines removed/window {np.mean(nl):.1f}, spectrum lost {100*np.mean(cost):.2f}%")
