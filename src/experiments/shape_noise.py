"""Is the in-band droop digital? A digital droop must also bend the noise floor. Plus stability of the reference dwells and check of odd stage hits."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import glob, numpy as np
from model import FS
from alias_an import load
if __name__=="__main__":
    T,M,L,N=load(); FL=len(glob.glob("data/work/alias_[0-9]*.npz")); P=np.concatenate([np.load(f"data/work/alias_{i}.npz")["psd"] for i in range(FL)])
    assert len(P)==len(M)
    fr=np.fft.fftfreq(240000,1/FS); f=np.array([a.mean() for a in np.array_split(fr,960)]); f[480]=np.nan
    lo=M[:,4]
    for a,b in ((5e6,8e6),(8e6,12e6),(12e6,16e6),(16e6,19e6),(19e6,22e6)):
        m=(lo>a)&(lo<b); 
        if m.sum()<5: continue
        S=10*np.log10(np.median(P[m],0)); g=np.array([2,4,6,8,10,12,15,18,20,22,23])*1e3
        v=np.array([np.nanmedian(S[abs(abs(f)-x)<500]) for x in g]); print("LO %.0f-%.0f MHz n %d noise rel. 10 kHz:"%(a/1e6,b/1e6,m.sum()),dict(zip((g/1e3).astype(int).tolist(),(v-v[4]).round(2).tolist())))
    for pp in (28,14,1):
        m=(T=="ref")&(M[:,0]==pp); t=(M[m,-1]-M[m,-1].min())/60; l=L[m].max(1); print("ref p",pp,"slope %.3f dB/h"%(np.polyfit(t,l,1)[0]*60),"range %.2f"%np.ptp(l),"registers",len(set(map(tuple,M[m][:,4:9]))))
    B=np.concatenate([np.load(f"data/work/alias_{i}.npz")["bins"][:,0] for i in range(FL)])
    m=(T=="smps")&(abs(M[:,2]-86715)<60); x=10*np.log10((abs(B[m,0])**2).mean(0)); print("smps +86.7 kHz, 49 bins side0",x[0].round(0)); print(" side1",x[1].round(0))
