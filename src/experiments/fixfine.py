"""Exact frequency, level and side balance of the fixed lines; prediction = m*PWM/42 (beats PWM x whole-MHz clocks)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from model import *
b=sys.argv[1]; NS=48000; BW=FS/NS; t=np.arange(NS); w=np.hanning(NS); w/=w.sum(); u=PWM/42
d=np.load(f"data/work/long0_{b}.npz"); n=len(d["meta"]); sel=np.arange(1,n,max(1,n//100)); hi=d["hi"]; lo=d["lo"]; A=[]
for i in sel:
    v=(hi[i].astype(np.int32)<<8)|lo[i]; z=(v[:,0]+1j*v[:,1])/8388608; A.append((abs(np.fft.fft((z-z.mean())*w))**2).astype(np.float32))
A=np.array(A); nf=np.median(A,0)
for m in range(1,9):
    o=[]
    for s in (1,-1):
        f=s*m*u; k=round(f/BW); r=np.arange(k-60,k+61); a=A[:,r%NS]; base=np.median(a); a=np.where(a.max(1,keepdims=True)>4000*base,np.nan,a); P=np.nanmedian(a,0)/.693; N=np.median(np.r_[P[:50],P[71:]]); E=P-N; q=60+np.argmax(P[58:63])-2; c=E[q-1:q+2]; sg=np.std(np.r_[P[:50],P[71:]])
        fr=np.sum(np.clip(c,0,None)*r[q-1:q+2])/np.sum(np.clip(c,1e-30,None))*BW; o.append(f"{'+' if s>0 else '-'}: {(P[q]-N)/sg:5.1f} sigma, {10*np.log10(max(P[q]-N,1e-20)):7.1f} dBFS, at {abs(fr):.2f}")
    print(f"{b} m={m} pred {m*u:9.2f}  "+"  ".join(o))
