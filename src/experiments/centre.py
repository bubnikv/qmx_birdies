"""Noise hump at the centre (LO) against band and PLL setting: same LO made fully integer (b=0, even N) and with fractional PLL settings.
 python src/experiments/centre.py rec <name>   -> data/work/centre_<name>.npz    python src/experiments/centre.py list
Kinds: int  a whole, N whole;  frac  exactly the same LO from other N, PLL fractional;  off  ordinary setting 300 Hz beside;  near  1.7 Hz beside;
typ  ordinary dials as the firmware sets them."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time, numpy as np
from fractions import Fraction
from collect import BANDS
SEC=10
R=25000000
def abc(f,N):
    """exact PLL setting for the LO f (a Fraction) with output divider N"""
    x=(f*N/R).limit_denominator(1048575); a=x.numerator//x.denominator; return N,a,(x-a).numerator,(x-a).denominator
def settings():
    J=[]
    for b in BANDS:
        lo,hi=(x-12e3 for x in BANDS[b]); S={}
        for N in range(4,127,2):
            for a in range(22,38):
                f=Fraction(R*a,N)
                if lo<=f<=hi: S.setdefault(f,[]).append((N,a))
        fs=sorted(S,key=lambda f:(-len(S[f]),abs(f-(lo+hi)/2)))[:3]
        for f in fs:
            for N,a in S[f][:3]: J.append((b,"int",f,N))
            whole={n for n,_ in S[f]}; fr=[n for n in range(4,127,2) if n not in whole and 560e6<=n*f<=915e6]; fr=[fr[i] for i in np.unique(np.linspace(0,len(fr)-1,4).astype(int))] if fr else []
            J+=[(b,"frac",f,n) for n in fr]; N0=S[f][0][0]
            J+=[(b,"off",f+Fraction(3003,10),N0),(b,"near",f+Fraction(17,10),N0)]
        J+=[(b,"typ",Fraction(int(x)),0) for x in lo+(hi-lo)*np.array([.137,.461,.813])]
    return J
def psd(z):
    """offset (Hz) and noise density (dBFS/Hz) on a log grid, both sides; medians, so single lines do not count"""
    n=len(z); w=np.hanning(n); P=abs(np.fft.fft((z-z.mean())*w))**2/np.sum(w**2)/48007.484; f=abs(np.fft.fftfreq(n,1/48007.484)); e=np.geomspace(1.5,3000,34); c=np.sqrt(e[1:]*e[:-1])
    return c,np.array([10*np.log10(np.median(P[(f>=a)&(f<b)])/.693+1e-30) for a,b in zip(e,e[1:])]),P,f
def report(name):
    """data/work/centre_<name>.npz -> table of noise density, width and energy"""
    d=np.load(f"data/work/centre_{name}.npz"); M,Z=d["meta"],d["iq"]; B=list(BANDS); K=["int","frac","off","near","typ"]; R=[]
    for m,z in zip(M,Z):
        c,p,P,f=psd(z); fl=10*np.log10(np.median(P[(f>4000)&(f<20000)])/.693); at=lambda x:np.interp(np.log(x),np.log(c),p); e=np.geomspace(1.5,3000,34); bw=2*np.diff(e)
        noise=10*np.log10(np.sum(10**(p/10)*bw)); lines=10*np.log10(np.sum(P[(f>1.5)&(f<3000)])*48007.484/len(z)); ab=np.where(p>fl+10)[0]; wid=c[ab.max()] if len(ab) else 0
        half=np.cumsum(10**(p/10)*bw); w50=np.interp(.5,half/half[-1],e[1:]); R.append((int(m[0]),int(m[1]),m[3],int(m[4]),m[6]==0,at(3),at(10),at(100),at(1000),fl,noise,lines,wid,w50))
    return np.array(R,float),B,K
if __name__=="__main__":
    J=settings()
    if sys.argv[1]=="show":
        R,B,K=report(sys.argv[2]); print("band kind n | noise density dBFS/Hz at 3, 10, 100, 1000 Hz, floor | noise energy within 3 kHz, all energy incl. lines (dBFS) | half width to floor+10 dB, half of the energy within (Hz)")
        for b in range(6):
            for k in range(5):
                s=(R[:,0]==b)&(R[:,1]==k)
                if s.any(): v=np.median(R[s],0); print(f"{B[b]} {K[k]:4s} {s.sum():2d} | "+" ".join("%.1f"%x for x in v[5:10])+" | %.1f %.1f | %.0f %.0f"%tuple(v[10:14]))
        sys.exit()
    if sys.argv[1]=="list":
        for j in J: print(j)
        print(len(J),"settings,",len(J)*(SEC+.6),"s"); sys.exit()
    from qmx import QMX
    rng=np.random.default_rng(3); o=rng.permutation(len(J)); M=[];Z=[];rej=0; B=list(BANDS); K=["int","frac","off","near","typ"]; print(time.ctime(),len(J),flush=True)
    with QMX() as q:
        for n,i in enumerate(o):
            b,kd,f,N=J[i]
            try:
                r=q.tune(round(f+12000)); r=q.set_pl(*abc(f,N)) if N else r; z=q.grab(SEC*48000,.9)
                if q.pll()!=r: raise RuntimeError("registers changed")
            except RuntimeError as e: rej+=1; print("rejected",J[i],str(e)[:100],flush=True); continue
            M.append((B.index(b),K.index(kd),time.time(),*r)); Z.append(z)
            if n%20==0: print(n,"flags",q.flags,flush=True)
        fl=q.flags
    np.savez(f"data/work/centre_{sys.argv[2]}.npz",meta=np.array(M,float),iq=np.array(Z)); print("CENTREDONE",len(M),"rejected",rej,"flags",fl,flush=True)
