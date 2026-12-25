"""Birdie count/level and DC skirt per band from the sweeps (firmware LO)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from hough import peaks
from model import *
from model import _w
b=sys.argv[1]; d=np.load(f"data/work/sweep_{b}.npz"); L=d['meta'][1:,1]; iq=d['iq'][1:]; f0=L.mean()
n5=[];n95=[];mx=[]; tot=[]
for z in iq:
    f,a,e=peaks(z,12); m=abs(f)>1700; a=a[m]; n5.append((a>-105).sum()); n95.append((a>-95).sum()); mx.append(a.max() if len(a) else -115); tot.append(np.sum(10**(a/10)))
N=12288; w=np.hanning(N); fr=abs(np.fft.fftfreq(N,1/FS)); S=np.median([abs(np.fft.fft((z-z.mean())*w))**2/(w**2).sum()/FS for z in iq],0)/.693
D=[10*np.log10(np.median(S[(fr>=x)&(fr<y)])) for x,y in ((60,160),(160,320),(320,640),(640,1000),(5000,20000))]
l15=np.median([max(amp(z,np.array([FS/32,-FS/32]))) for z in iq])
# T-family envelope by p and by absolute frequency q*25M
R={}
for z,lo in zip(iq,L):
    p=np.arange(1,301); x=p*lo; q=np.round(x/REF); dd=x-q*REF; k=np.where((abs(dd)<22e3)&(abs(dd)>1300))[0]
    for i in k: a=amp(z,np.array([dd[i],-dd[i]])); R.setdefault((int(p[i]),int(q[i])),[]).append(10*np.log10(np.mean(10**(a/10))))
E=np.array([(p,q*25,np.median(v)) for (p,q),v in R.items()]); np.save(f"data/work/tenv_{b}.npy",E)
env=" ".join(f"{int(lo_)}-{int(hi)}MHz:{np.median(E[(E[:,1]>=lo_)&(E[:,1]<hi)][:,2]):.0f}" for lo_,hi in ((0,150),(150,300),(300,450),(450,600),(600,900),(900,1300),(1300,2000),(2000,3000),(3000,6000)) if ((E[:,1]>=lo_)&(E[:,1]<hi)).any())
print(f"{b} LO {f0/1e6:.2f}: lines/window >-105: {np.mean(n5):.2f}, >-95: {np.mean(n95):.2f}; windows with a line >-85: {np.mean(np.array(mx)>-85):.0%}; mean birdie power {10*np.log10(np.mean(tot)):.1f} dBFS; 1500 Hz line {l15:.0f}; skirt dBFS/Hz 60-160,160-320,320-640,640-1k,floor: "+" ".join(f"{x:.0f}" for x in D)+f"\n     T median level by q*25M: {env}")
