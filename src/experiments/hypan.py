"""Analysis of hyp.py recordings. python hypan.py <test...>; 'self' = check the estimator on synthetic data"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from ast import literal_eval
from model import REF, FMOD, FS
from residual import lines
MCLK=4*FMOD; db=lambda x:20*np.log10(np.maximum(x,1e-12))
def win(n): t=np.arange(n)/n; w=sum(c*np.cos(2*np.pi*k*t) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); return w/w.sum()
def A(z,f):
    n=len(z); w=win(n); t=np.arange(n)/FS; return np.array([abs(np.sum(z*w*np.exp(-2j*np.pi*x*t))) for x in np.atleast_1d(f)])
def load(t): d=np.load(f"data/work/hyp_{t}.npz"); return [literal_eval(k) for k in d["key"]],d["meta"],d["iq"]
def nf(z):  # noise density dBFS/Hz
    n=4096; w=np.hanning(n); fr=abs(np.fft.fftfreq(n,1/FS)); S=np.mean([abs(np.fft.fft((z[i:i+n]-z.mean())*w))**2 for i in range(0,len(z)-n+1,n//2)],0)/(w@w)/FS; return 10*np.log10(np.median(S[(fr>3000)&(fr<20000)]))
def teeth():
    K,M,Z=load("teeth"); T={}
    for k,m,z in zip(K,M,Z):
        p,q,N=k; D=p*m[0]-q*REF; T.setdefault((p,q),{}).setdefault(N,[]).append(db(A(z,[D,-D,2*D,-2*D])))
    print("level dBFS of the line at +D / -D (D=6250 Hz) for each output divider N, same LO; * = N equal to p (or p = 2N); repeat spread")
    ex=[]
    for (p,q),d in T.items():
        s=[];top={}
        for N,v in sorted(d.items()): a=np.mean(v,0); top[N]=10*np.log10(10**(a[0]/10)+10**(a[1]/10)); s.append(f"{N}{'*' if p in(N,2*N) else ''}:{a[0]:.0f}/{a[1]:.0f}")
        sp=max(np.ptp([x[0] for x in v]) for v in d.values()); oth=[top[N] for N in top if p not in(N,2*N)]
        for N in top:
            if p in(N,2*N): ex.append(top[N]-np.median(oth))
        print(f"p={p} q={q} LO {(q*REF+6250)/p/1e6:.4f} MHz: "+"  ".join(s)+f"  | sum both sides, spread over N {np.ptp(list(top.values())):.1f} dB, repeat {sp:.1f} dB")
    print("N=p (or p/2) minus median of other N, dB:",np.round(ex,1),"median %.1f"%np.median(ex))
def suzuki():
    K,M,Z=load("suzuki"); n=Z.shape[1]; w=win(n); fr=np.fft.fftfreq(n,1/FS); P={}
    for (N,),m,z in zip(K,M,Z): P.setdefault(N,[]).append(abs(np.fft.fft((z-z.mean())*w))**2)
    S={N:np.mean(v,0) for N,v in P.items()}; cs={30:125,32:625,34:625,36:625,38:625,40:125,42:625}
    L=np.array([x[0] for x in lines(21060000.0)]); ref=np.median([s for s in S.values()],0)
    for N,s in sorted(S.items()):
        df=REF/(N*cs[N]); kk=np.arange(1,int(22000/df)+1); f=np.r_[kk*df,-kk*df]; f=f[(abs(f)>700)&(np.array([np.min(abs(L-x)) for x in f])>6)]
        g=lambda f,o=0:np.array([s[(round((x+o)*n/FS))%n+np.arange(-1,2)-(n if (round((x+o)*n/FS))%n+1>=n else 0)].max() for x in f]); c=np.concatenate([g(f,o) for o in (-97,-61,-43,37,59,83)])
        big=np.sort(g(f))[::-1][:3]
        print(f"N={N} c={cs[N]} predicted comb {df:.1f} Hz: {len(f)} teeth, median {10*np.log10(np.median(g(f))):.1f} dBFS, controls beside them {10*np.log10(np.median(c)):.1f}; strongest teeth {np.round(10*np.log10(big),0)}, controls max {10*np.log10(c.max()):.0f}; noise {np.mean([nf(z) for (k,),z in zip(K,Z) if k==N]):.1f} dBFS/Hz")
    pk={}
    for N,s in S.items():
        for i in np.where((s>np.roll(s,1))&(s>=np.roll(s,-1))&(s>1e-12)&(abs(fr)>700)&(abs(fr)<22000))[0]: pk.setdefault(round(fr[i]),{})[N]=round(10*np.log10(s[i]))
    print("peaks above -120 dBFS (by N) and distance to the nearest formula line:")
    for f,d in sorted(pk.items(),key=lambda t:-max(t[1].values()))[:25]: print("  ",f,d,"nearest %.1f Hz"%np.min(abs(L-f)))
def comb(t):
    K,M,Z=load(t)
    for k,m,z in sorted(zip(K,M,Z),key=lambda x:str(x[0])):
        r=abs(np.array([0.])); step=6250.; z=z-z.mean()
        if t=="interp":
            f=np.array([s*h*step for h in(1,2,3) for s in(1,-1)]); c=np.concatenate([f+o for o in(-211,-131,-73,57,119,241)]); print(k,"N",int(m[1]),f"LO {m[0]/1e6:.4f}","lines at 6250/12500/18750 +/-:",np.round(db(A(z,f))),"| beside: median %.0f max %.0f"%(np.median(db(A(z,c))),db(A(z,c)).max()))
        else:
            p,q,mm,D=k; D=p*m[0]-q*REF; s=1 if A(z,D)>A(z,-D) else -1; a0=db(A(z,s*D))[0]; f=np.array([s*D+o for o in(6250,-6250,12500,-12500)]); f=f[abs(f)<23000]; c=np.concatenate([f+o for o in(-211,-131,-73,57,119,241)]); a=db(A(z,f)); lim=np.percentile(db(A(z,c)),90)
            print(f"p={p} q={q} m={mm} N={int(m[1])} carrier {s*D:.0f} Hz {a0:.0f} dBFS; sidebands at",dict(zip(f.round().astype(int).tolist(),a.round().tolist())),f"beside 90% {lim:.0f}; on the LO: strongest {a.max()-a0-20*np.log10(p):.0f} dBc, limit {lim-a0-20*np.log10(p):.0f} dBc")
def band():
    K,M,Z=load("band"); T={}
    for (p,k,D,g),m,z in zip(K,M,Z): x=p*m[0]-k*MCLK; T.setdefault((p,k),{}).setdefault(D,{})[g]=(nf(z),max(A(z,[x,-x])) if abs(x)<13e3 else np.nan)
    dd=[]
    for (p,k),t in sorted(T.items(),key=lambda u:u[0][1]):
        D=sorted(t); n1=np.array([t[d][1][0] for d in D]); n0=np.array([t[d][0][0] for d in D]); dd+=list(n0-n1); base=min(np.median(n1[[0,1]]),np.median(n1[[-1,-2]])); e=10**((n1-base)/10)-1; x=np.array(D)/1e3
        from scipy.optimize import curve_fit
        q,_=curve_fit(lambda x,a,x0,w,c:c+a/(1+((x-x0)/w)**2),x,e,p0=(max(e),0,60,0),maxfev=9000); G,_=curve_fit(lambda x,a,x0,w,c:c+a*np.exp(-np.log(2)*((x-x0)/w)**2),x,e,p0=(max(e),0,60,0),maxfev=9000)
        car=[db(t[d][g][1]) for d in D for g in(0,1) if abs(d)<13e3]; ped=10*np.log10(max(G[0],1e-9)*abs(G[2])*2.13e3)+base
        print(f"k={k} ({k*MCLK/1e6:.0f} MHz) p={p}: noise +{n1.max()-base:.1f} dB, centre {G[1]:+.1f} kHz, half width Gauss {abs(G[2]):.0f} Lorentz {abs(q[2]):.0f} kHz; carrier {np.round(car)}; pedestal total {ped:.0f} dBFS; volume zero minus set: {np.median(n0-n1):+.2f} dB")
    print("all, volume zero minus set: median %+.2f, sd %.2f dB"%(np.median(dd),np.std(dd)))
def dials():
    K,M,Z=load("dials"); T={}
    for (d,o,s),m,z in zip(K,M,Z): T.setdefault((d,o),{})[s]=(m[0],z)
    for (d,o),t in T.items():
        lo,z=t[0]; n=len(z); w=win(n); S=abs(np.fft.fft((z-z.mean())*w))**2; fr=np.fft.fftfreq(n,1/FS); s=(abs(fr)>11300)&(abs(fr)<13600); i=np.where(s&(S>np.roll(S,1))&(S>=np.roll(S,-1)))[0]; i=i[np.argsort(-S[i])][:4]; L=lines(lo); nz=10*np.log10(np.median(S[s]))
        print(f"dial {d} offset {o}: LO {lo:.1f}, noise {nz:.0f} dBFS/bin")
        for j in i:
            c=sorted(((abs(x[0]-fr[j]),)+x[1:] for x in L if abs(x[0]-fr[j])<4),key=lambda u:u[0])[:2]; print(f"    {fr[j]:+.0f} Hz (audio {abs(fr[j])-12000:+.0f}) {10*np.log10(S[j]):.0f} dBFS  formula: {[(a[1],int(a[2]),int(a[3]),int(a[4])) for a in c] or 'none'}")
        for st in(-10,10):
            if st in t: l2,z2=t[st]; S2=abs(np.fft.fft((z2-z2.mean())*w))**2; j=np.where(s)[0]; j=j[np.argmax(S2[j])]; print(f"    dial {st:+d}: strongest there {fr[j]:+.0f} Hz {10*np.log10(S2[j]):.0f} dBFS")
def click():
    K,M,Z=load("click"); T={}
    for (d,k,n),z in zip(K,Z):
        z=z[z!=0]; z=z-np.median(z.real)-1j*np.median(z.imag); r=np.sqrt(np.median(abs(z[:14000])**2)*1.44); e=abs(z)[14000:]; T.setdefault((d,k),[]).append((e.max()/r,db(e.max()),(e>5*r).sum()/48,np.sqrt(np.mean(abs(z[-6000:])**2))/r))
    for k,v in T.items(): v=np.array(v); print(k,"peak/noise %.1f (max %.1f), peak %.0f dBFS, above 5x noise for %.1f ms, settled noise ratio %.2f"%(np.median(v[:,0]),v[:,0].max(),np.median(v[:,1]),np.median(v[:,2]),np.median(v[:,3])))
def self():
    rng=np.random.default_rng(1); n=48000; z=1e-6*(rng.normal(size=n)+1j*rng.normal(size=n))+1e-4*np.exp(2j*np.pi*6250*np.arange(n)/FS); print("tone -80:",db(A(z,[6250,-6250])).round(1),"noise expected %.1f got %.1f"%(10*np.log10(2e-12/FS),nf(z)))
for t in sys.argv[1:]: print("=====",t); (lambda:comb(t))() if t in("interp","carrier") else globals()[t]()
