"""Where is the 1444-divider SMPS harmonic absent although it should be in the window? Then find the divider in use."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from model import *
from model import _w
from residual import lines
H={"60m":46,"40m":(61,62),"30m":87}; nz=2**16
def find(z,lo,ps=(1,3,5)):
    S=20*np.log10(abs(np.fft.fft(z*_w,nz))+1e-12); T=np.array([wrap(x[0]) for x in lines(lo) if x[1] in "TAM"]); best=[]
    for n in range(1200,1800):
        c=168e6/n
        for p in ps:
            for k in (np.floor(p*lo/c),np.ceil(p*lo/c)):
                f=(k*c-p*lo)*(1 if p%4==1 else -1)
                if 300<abs(f)<23.9e3 and np.min(abs(T-f))>20: best.append((round(S[int(round(f/FS*nz))%nz]),n,p,int(k),round(f)))
    return sorted(best,reverse=True)[:3]
def report(name,L,D,iq,ks,tag):
    pres=[];miss=[]
    for i in range(len(L)):
        for k in np.atleast_1d(ks):
            f=k*PWM-L[i]
            if 300<abs(f)<22e3: (pres if amp(iq[i],f)[0]>-112 else miss).append((D[i],round(f),i,k))
    print(f"{name} {tag}: present {len(pres)} absent {len(miss)}; absent at dial(kHz):offset "," ".join(f"{m[0]/1e3:.2f}:{m[1]}" for m in miss[:24]))
    return miss
for b in H:
    d=np.load(f"data/work/sweep_{b}.npz"); m=report(b,d['meta'][:,1],d['meta'][:,0],d['iq'],H[b],"sweep")
    for x in m[:3]: print("     candidates",x[0],find(d['iq'][x[2]],d['meta'][x[2],1]))
v=np.load("data/work/validate.npz"); M=v['meta']; B=np.repeat(v['bands'],2)
for b in H:
    for w,t in ((0,"validate firmware LO"),(1,"validate clean LO")):
        s=(B==b)&(M[:,1]==w); m=report(b,M[s][:,2],M[s][:,0],v['iq'][s],H[b],t)
        for x in m[:3]: print("     candidates",x[0],find(v['iq'][s][x[2]],M[s][x[2],2]))
