"""Free-running oscillators drift, so they do not stack at one F. Follow unexplained peaks from dwell to dwell on F=p*LO-+f,
allowing +-40 Hz change per step. Chains of >=7 dwells count. Control: dwell order shuffled."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, ctypes, numpy as np
from model import *
from residual import lines
from identify2 import cls
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
except Exception: pass
NS=48000; BW=FS/NS; t=np.arange(NS); w=sum(c*np.cos(2*np.pi*k*t/NS) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w=(w/w.sum()).astype(np.float32)
FIX=np.array([m*PWM/42 for m in range(1,9)]+[1500.234*k for k in range(1,15)]+[999.99*k for k in range(1,23)])
b=sys.argv[1]; LO=[];PK=[]
d=np.load(f"data/work/long0_{b}.npz"); M=d["meta"]; hi=d["hi"]; lo=d["lo"]; st=max(1,len(M)//450)
for i in range(1,len(M)):
    v=(hi[i].astype(np.int32)<<8)|lo[i]; z=(v[:,0]+1j*v[:,1]).astype(np.complex64)/8388608
    P=np.fft.fftshift(abs(np.fft.fft((z-z.mean())*w))**2); m=np.median(P.reshape(240,200),1); S=P/np.interp(np.arange(NS),np.arange(240)*200+100,m)
    k=np.where((S[1:-1]>12)&(S[1:-1]>=S[:-2])&(S[1:-1]>=S[2:]))[0]+1; f=(k-NS//2)*BW; k=k[(abs(f)>1500)&(abs(f)<23e3)]; f=(k-NS//2)*BW
    ex=np.sort(np.r_[wrap(np.array([x[0] for x in lines(M[i,1])])),FIX,-FIX]); j=np.clip(np.searchsorted(ex,f),1,len(ex)-1); f=f[np.minimum(abs(ex[j]-f),abs(ex[j-1]-f))>5]
    LO.append(M[i,1]); PK.append(f)
LO=np.array(LO)
def chains(order,minlen=7,tol=40.):
    out=[]
    for p in list(range(1,14))+[15,17,19,21]:
        for s in (1,-1):
            act=[]                       # (F,len,first F,misses)
            for i in order:
                F=p*LO[i]+s*PK[i]; new=[]; used=np.zeros(len(F),bool)
                for a in act:
                    if len(F):
                        q=np.argmin(abs(F-a[0]))
                        if abs(F[q]-a[0])<tol and not used[q]: used[q]=True; new.append((F[q],a[1]+1,a[2],0)); continue
                    if a[3]<1 and abs(a[0]-p*LO[i])<23e3: new.append((a[0],a[1],a[2],a[3]+1))
                    elif a[1]>=minlen: out.append((p,s,*a[:3]))
                act=new+[(x,1,x,0) for x in F[~used]]
            out+=[(p,s,*a[:3]) for a in act if a[1]>=minlen]
    return out
o=np.argsort(LO); real=chains(o); ctl=chains(np.random.default_rng(3).permutation(o))
print(f"== {b}: {len(LO)} dwells, unexplained peaks/dwell {np.mean([len(x) for x in PK]):.1f}; chains >=7: {len(real)} (shuffled control {len(ctl)})")
unk=[]
for p,s,F,n,F0 in sorted(real,key=lambda x:-x[3]):
    c=cls(F,p,2.5) or cls(F0,p,2.5); 
    if c is None: unk.append(f"p{p}{'+' if s>0 else '-'} {F0:.0f}->{F:.0f} n{n}")
print("   not matched to a known clock:",len(unk),"; ".join(unk[:14]))
