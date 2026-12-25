"""Blind law search: peaks f_i at LO_i; for each signed slope p, cluster (f - p*LO) mod fs.
usage: hough.py file.npz [...]"""
import sys, numpy as np
from qmx import FS
FS_TRUE=25e6/17*117/7/512   # 48007.48 Hz: STM32 I2S PLL, all clocks derive from the TCXO
from scipy.ndimage import median_filter
N=8192; n=np.arange(N)
W=sum(c*np.cos(2*np.pi*k*n/N) for k,c in enumerate((.35875,-.48829,.14128,-.01168)))
def spectra(z):
    X=[np.fft.fftshift(np.fft.fft(z[i:i+N]*W)) for i in (0,4096)]
    return 10*np.log10((abs(X[0])**2+abs(X[1])**2)/2/W.sum()**2+1e-20)
def peaks(z,thr=12):
    p=spectra(z); fl=median_filter(p[::8],65,mode='wrap').repeat(8); e=p-fl
    k=np.where((e>thr)&(p>np.roll(p,1))&(p>=np.roll(p,-1))&(p>=np.roll(p,2))&(p>=np.roll(p,-2)))[0]
    y0,y1,y2=p[(k-1)%N],p[k],p[(k+1)%N]; d=.5*(y0-y2)/(y0-2*y1+y2)
    f=(k+d-N//2)*FS_TRUE/N; m=abs(f)>250
    return f[m],p[k][m],e[k][m]
def load(fn):
    d=np.load(fn); lo=d['meta'][:,1]; P=[]
    for i,z in enumerate(d['iq']):
        f,a,e=peaks(z); P+= [(i,lo[i],*t) for t in zip(f,a,e)]
    return d['meta'],np.array(P)
def hough(P,pmax=80,tol=6,minpts=5,top=40):
    used=np.zeros(len(P),bool); out=[]
    ps=[p for p in range(-pmax,pmax+1)]
    while len(out)<top:
        best=(0,)
        idx=np.where(~used)[0]
        for p in ps:
            r=np.sort(((P[idx,2]-p*P[idx,1])%FS)); r2=np.r_[r,r[:200]+FS]
            c=np.searchsorted(r2,r+2*tol)-np.arange(len(r)); j=c.argmax()
            if c[j]>best[0]: best=(c[j],p,(r[j]+tol)%FS)
        if best[0]<minpts: break
        c,p,r=best; m=~used&(abs((P[:,2]-p*P[:,1]-r+FS/2)%FS-FS/2)<=tol*1.3); used|=m
        q=P[m]; out.append((len(set(q[:,0])),p,r,q[:,3].max(),q[:,4].max(),q[:,1].min(),q[:,1].max()))
    return out,used
if __name__=="__main__":
    for fn in sys.argv[1:]:
        meta,P=load(fn); o,u=hough(P)
        print(f"== {fn} dwells {len(meta)} peaks {len(P)} explained {u.sum()}")
        for c,p,r,a,e,l0,l1 in o: print(f"  n={c:4d} slope {p:+4d} residue {r:8.0f}  max {a:6.1f} dBFS {e:5.1f} dB SNR  LO {l0/1e6:.4f}-{l1/1e6:.4f}")
