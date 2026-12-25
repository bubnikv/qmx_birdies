"""Evaluate validate.npz (firmware LO vs clean LO) and plexp.npz (integer vs fractional PLL)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from hough import spectra, peaks
from model import *
from model import _w
def metrics(z):
    f,a,e=peaks(z,12); m=abs(f)>1000; return m.sum(), (a[m].max() if m.any() else np.nan), 10*np.log10(np.sum(10**(a[m]/10))+1e-14)
def val():
    d=np.load("data/work/validate.npz"); M=d['meta']; iq=d['iq']; B=d['bands']; out=[]
    print("dial MHz   band | firmware: peaks strongest total | clean: LO shift, N, c, peaks strongest total | gain dB")
    for k in range(0,len(M),2):
        a=metrics(iq[k]); b=metrics(iq[k+1]); out.append((*a,*b,M[k+1][1]))
        print(f"{M[k][0]/1e6:.6f} {B[k//2]} | {a[0]:3d} {a[1]:7.1f} {a[2]:7.1f} | {M[k+1][2]-M[k][2]:+7.0f} N{M[k+1][3]:.0f} c{M[k+1][6]:.0f} {b[0]:3d} {b[1]:7.1f} {b[2]:7.1f} | {a[2]-b[2]:+5.1f}{'' if M[k+1][1]>0 else '  REJECTED'}")
    o=np.array(out); ok=o[:,6]>0
    s=lambda x:np.nan_to_num(x,nan=-120)
    print(f"accepted {ok.sum()}/{len(o)}; firmware strongest median {np.median(s(o[ok,1])):.1f} worst {s(o[ok,1]).max():.1f}, mean peaks {o[ok,0].mean():.1f}; clean strongest median {np.median(s(o[ok,4])):.1f} worst {s(o[ok,4]).max():.1f}, mean peaks {o[ok,3].mean():.1f}")
def skirt():
    d=np.load("data/work/plexp.npz"); M=d['meta']; T=d['tag']; W=32768; n=np.arange(W)
    w=sum(c*np.cos(2*np.pi*k*n/W) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w/=np.sqrt((w**2).sum()*FS)
    f=np.fft.fftfreq(W,1/FS); bands=((15,40),(40,80),(80,160),(160,320),(320,640),(640,1280),(5000,20000))
    print("DC skirt, median density dBFS/Hz in offset bands",bands)
    for m,t,z in zip(M,T,d['iq']):
        if t[0]!="A" or not m[-1]: continue
        S=np.mean([abs(np.fft.fft(z[i:i+W]*w))**2 for i in range(0,len(z)-W+1,W//4)],0); g=abs(f)
        print(f" {t[1]} N{m[1]:3.0f} {m[2]:.0f}+{m[3]:.0f}/{m[4]:.0f} {t[2]:7s} DC {20*np.log10(abs(z.mean())+1e-9):6.1f} |"," ".join(f"{10*np.log10(np.median(S[(g>=a)&(g<b)])):7.1f}" for a,b in bands))
    print("divider choice: level of TCXO lines (same LO, N varies)")
    p=np.arange(1,121)
    for m,t,z in zip(M,T,d['iq']):
        if t[0]!="B": continue
        if not m[-1]: print("  ",t,"rejected"); continue
        z=z[:12288]; D=p*m[0]-np.round(p*m[0]/REF)*REF; k=np.where((abs(D)<23e3)&(abs(D)>1200))[0]
        a=[max(amp(z,np.array([D[i],-D[i]]))) for i in k]
        print(f"   {t[1]} N{m[1]:3.0f} VCO {m[0]*m[1]/1e6:6.1f} total {10*np.log10(sum(10**(x/10) for x in a)+1e-14):6.1f} | "+" ".join(f"p{p[i]}:{x:.0f}" for i,x in list(zip(k,a))[:12]))
if __name__=="__main__": globals()[sys.argv[1]]()
