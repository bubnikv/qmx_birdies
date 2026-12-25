"""Blind clock search on the slow sweep. For every LO harmonic p and side, stack whitened spectra on the source-frequency axis F=p*LO-+f:
any internal clock, known or not, shows up as a fixed F. 25 MHz (T) and folding (A) lines are masked first.
Also the median spectrum over all dwells of a band = everything at a fixed baseband frequency.  -> data/work/blind_<band>.npz"""
import sys, ctypes, numpy as np
from scipy.stats import gamma
from model import *
from residual import lines
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)   # below normal: the recorder has priority
except Exception: pass
NS=48000; BW=FS/NS; t=np.arange(NS); w=sum(c*np.cos(2*np.pi*k*t/NS) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w=(w/w.sum()).astype(np.float32)
b=sys.argv[1]; PM=60; LO=[]; W=[]; MED=[]
for ps in (0,1):
    d=np.load(f"data/work/long{ps}_{b}.npz"); M=d["meta"]; hi=d["hi"]; lo=d["lo"]
    for i in range(1,len(M)):
        v=(hi[i].astype(np.int32)<<8)|lo[i]; z=(v[:,0]+1j*v[:,1]).astype(np.complex64)/8388608
        P=np.fft.fftshift(abs(np.fft.fft((z-z.mean())*w))**2).astype(np.float32); m=np.median(P.reshape(240,200),1); base=np.interp(np.arange(NS),np.arange(240)*200+100,m); S=P/base.astype(np.float32)
        S[NS//2-1200:NS//2+1200]=np.nan
        f=np.array([x[0] for x in lines(M[i,1]) if x[1] in "TA"]); f=wrap(f); c=np.round(f/BW).astype(int)+NS//2
        for o in range(-6,7): S[np.clip(c+o,0,NS-1)]=np.nan
        W.append(np.minimum(S,30).astype(np.float16)); LO.append(M[i,1])
    del hi,lo,d
W=np.array(W); LO=np.array(LO)
# fixed baseband lines
med=np.array([np.nanmean(np.minimum(W[:,k:k+2000].astype(np.float32),8),0) for k in range(0,NS,2000)]).ravel(); n=len(LO); exp=np.nanmedian(med); sd=1.4826*np.nanmedian(abs(med-exp))
fx=[(round((k-NS//2)*BW,2),round((med[k]-exp)/sd,1)) for k in range(3,NS-3) if med[k]>exp+7*sd and med[k]==np.nanmax(med[k-5:k+6])]
for f,_ in fx:
    k=int(round(f/BW))+NS//2; W[:,max(0,k-5):k+6]=np.nan
H=[]
for p in range(1,PM+1):
    for s in (1,-1):
        c=np.round(p*LO/BW).astype(np.int64); base=c.min()-NS//2; L=int(c.max()-c.min()+NS+2); A=np.zeros(L,np.float32); C=np.zeros(L,np.int16); G=np.zeros(L,np.int16)
        for j in range(n):
            x=W[j] if s>0 else np.r_[W[j][1:],W[j][:1]][::-1]          # f=s*(F-p*LO)
            x=x.astype(np.float32); ok=~np.isnan(x); a=c[j]-NS//2-base; A[a:a+NS]+=np.where(ok,x,0); C[a:a+NS]+=ok; G[a:a+NS]+=np.where(ok,x>4,False)
        lut=np.r_[[np.inf]*3,gamma.isf(1e-11,np.arange(3,C.max()+1))*1.443]; q=np.where((A>lut[C])&(G>=.5*C))[0]
        while len(q):
            k=q[np.argmax(A[q]/C[q])]; H.append((p,s,(base+k)*BW,C[k],A[k]/C[k],G[k]/C[k])); q=q[abs(q-k)>8]
np.savez(f"data/work/blind_{b}.npz",hits=np.array(H),fixed=np.array(fx)); print(b,"dwells",n,"moving sources",len(H),"fixed lines",len(fx),flush=True)
