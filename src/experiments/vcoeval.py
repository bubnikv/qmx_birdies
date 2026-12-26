"""Evaluate vcoscan recordings: birdie power against VCO, compared with the firmware's own setting at the same dial.
 python src/experiments/vcoeval.py <name>"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from collect import BANDS
FS=48007.484; REF=25e6; dB=lambda x:10*np.log10(np.maximum(x,1e-20))
def one(z,lo):
    """all found lines (total, strongest, median, count), power of predicted 25 MHz lines by harmonic range, noise; centre +-2.5 kHz left out"""
    n=len(z); w=np.hanning(n); P=abs(np.fft.fft((z-z.mean())*w))**2/w.sum()**2; f=np.fft.fftfreq(n,1/FS); o=np.argsort(f); P=P[o]; f=f[o]
    bl=n//96; m=n//bl*bl; med=np.median(P[:m].reshape(-1,bl),1)/.693; N=np.interp(np.arange(n),(np.arange(len(med))+.5)*bl,med); ok=(abs(f)>2500)&(abs(f)<22500)
    pk=ok&(P>N*20)&(P>=np.roll(P,1))&(P>np.roll(P,-1)); i=np.where(pk)[0]; i=i[[P[max(0,k-9):k+10].max()==P[k] for k in i]] if len(i) else i
    L=P[i]; aud=(f[i]>12200)&(f[i]<15000); R=[]
    p=np.arange(1,1400); D=p*lo-np.round(p*lo/REF)*REF
    for a,b in ((0,1200),(1200,2200),(2200,30000)):
        s=(p*lo/1e6>=a)&(p*lo/1e6<b)&(abs(D)>2500)&(abs(D)<22500); g=np.r_[D[s],-D[s]]; k=np.unique(np.searchsorted(f,g)); k=k[k<n-3]
        R.append(sum(max(P[j-2:j+3].max()-3*N[j],0) for j in k))
    return [L.sum(),L.max() if len(L) else 1e-20,np.median(L) if len(L) else 1e-20,len(L),L[aud].sum(),*R,np.median(N[ok])*n/1.5/FS]
if __name__=="__main__":
    d=np.load(f"data/work/vcoscan_{sys.argv[1]}.npz"); M=d["meta"]; Z=d["iq"]; X=np.array([one(z[:,0]+1j*z[:,1],m[4]) for z,m in zip(Z,M)]); B=list(BANDS); np.savez(f"data/work/vcoeval_{sys.argv[1]}.npz",M=M,X=X)
    vco=M[:,4]*M[:,5]/1e6; print("All lines outside the centre +-2.5 kHz, mean over dials. dBFS; lines of the 25 MHz family by RF of the harmonic; noise dBFS/Hz")
    print("band VCO MHz (n) | total, strongest, median line, number | <1.2 GHz, 1.2-2.2, >2.2 GHz | total against firmware setting, same dial: median [quartiles] dB | noise")
    for b in range(6):
        if not (M[:,0]==b).any(): continue
        fw={}
        for i in np.where((M[:,0]==b)&(M[:,2]==1))[0]: fw.setdefault(M[i,1],[]).append(X[i,0])
        def row(s,t):
            x=X[s]; dd=np.array([dB(X[i,0])-dB(np.mean(fw[M[i,1]])) for i in np.where(s)[0]]); q=np.quantile(dd,[.25,.5,.75])
            print(f"{B[b]} {t:9s} {s.sum():2d} | {dB(x[:,0].mean()):6.1f} {dB(x[:,1].max()):6.1f} {dB(np.median(x[:,2])):6.1f} {x[:,3].mean():5.0f} | "+" ".join("%6.1f"%dB(x[:,k].mean()) for k in (5,6,7))+f" | {q[1]:+5.1f} [{q[0]:+.1f} {q[2]:+.1f}] | {dB(np.median(x[:,8])):.1f}")
        s=(M[:,0]==b)&(M[:,2]==1); row(s,f"firmw {np.median(vco[s]):.0f}")
        for a,c in ((540,590),(590,615),(615,660),(660,700),(700,750),(750,810),(810,865),(865,912)):
            s=(M[:,0]==b)&(M[:,2]==0)&(vco>=a)&(vco<c)
            if s.any(): row(s,f"{a}-{c}")
