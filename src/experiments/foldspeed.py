"""Same birdie before and after it crosses the Nyquist edge: tuning speed on each side."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from model import *
def win(n): t=np.arange(n); w=sum(c*np.cos(2*np.pi*k*t/n) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); return w/w.sum()
w=win(12288); n=np.arange(12288)
def pw(zw,f): return abs(np.sum(zw*np.exp(-2j*np.pi*f/FS*n)))**2
for fn,p,i in (("slow_14074000",48,27),("slow_5358000",159,34),("slow_14074000",32,18)):
    d=np.load(f"data/work/{fn}.npz")
    for s in (1,-1):
        R=[]
        for l,z in zip(d['meta'][1:,1],d['iq'][1:]):
            D=s*(p*l-i*REF)
            if abs(D)>25.6e3: continue
            zw=(z-z.mean())*w; g=np.arange(-12,12.1,1.); a=np.array([pw(zw,wrap(D)+o) for o in g]); c=int(np.argmax(a))
            if 0<c<24 and a[c]>16*np.median(np.r_[a[:4],a[-4:]]): u=np.log(a[c-1:c+2]); R.append((l,D,wrap(D)+g[c]+.5*(u[0]-u[2])/(u[0]-2*u[1]+u[2]),10*np.log10(a[c])))
        R=np.array(R)
        for nm,m in (("inside",abs(R[:,1])<FS/2),("FOLDED",abs(R[:,1])>FS/2)):
            if m.sum()>4: r=R[m]; c=np.polyfit(r[:,0]-r[:,0].mean(),r[:,2],1); print(f"{fn[5:]} p={p} side {s:+d} {nm}: {m.sum():2d} dwells, true {r[:,1].min():+.0f}..{r[:,1].max():+.0f} Hz, seen at {r[:,2].min():+.0f}..{r[:,2].max():+.0f}, level {np.median(r[:,3]):.0f} dBFS, speed {c[0]:+.3f} Hz/Hz")
