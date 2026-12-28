"""Where does the noise beside the audio clock harmonics come from? Receive only, dummy load.
  python src/experiments/clock_noise.py rec     about 4 minutes on the radio -> data/work/mclk_noise.npz, mclk_wide.npz
  python src/experiments/clock_noise.py sim     check of the method on simulated noise: no jitter, then 40 % jitter
  python src/experiments/clock_noise.py eval    -> data/clock_noise_relation.csv
  python src/experiments/clock_noise.py shape   -> data/clock_noise_shape.csv, from the band sweeps of collect.py
  python src/experiments/clock_noise.py bands   -> data/clock_noise_bands.csv: expected and measured noise at every dial, after 'noisemap', which reads longsweep.py's recordings
  python src/experiments/clock_noise.py dip     -> data/clock_noise_dip.csv: noise close to the clock multiples
Two tests. (1) mirrored: clock jitter makes the noise above and below ONE harmonic mirror images with opposite sign. Amplitude noise has
the same sign, so a mixture of both cancels. (2) same side: jitter shifts ALL harmonics together, in proportion to their number, so the noise
beside the 6th and the 12th or 18th harmonic must rise and fall together. This also works further out, and nothing cancels."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import csv, numpy as np
FS=48007.4837; MCLK=25e6*117/119; L=1024; w=np.hanning(L); W2=(w@w)*FS; fv=np.fft.fftfreq(L,1/FS); df=FS/L; FLOOR=10**-13.62
BIN=((.5,2),(2,5),(5,8),(8,11),(11,14),(14,17.5),(17.5,21),(21,25),(25,30),(30,35))      # distance from the harmonic, kHz
def record():
    from qmx import QMX
    M=MCLK; rng=np.random.default_rng(11)
    A=[(p,k,round((k*M+D)/p)+12000) for p,k in ((7,6),(7,4)) for D in (-12000,-8000,-4500,4500,8000,12000)]+[(0,0,d) for d in (21074000,21140000,14110000)]
    B=[(D,round((6*M+D)/7)+12000) for a in (1500,5000,8000,11000,14000,17000,20000) for D in (a,-a)]+[(0,21140000)]
    with QMX() as q:
        q.log=open("data/work/mclk_noise_pll.csv","a",buffering=1)
        if q.ask("Q9")!="Q91" or q.ask("TQ")!="TQ0": raise SystemExit("unexpected state")
        for name,J,sec in (("mclk_noise",A,6),("mclk_wide",B,3)):
            meta=[];Z=[]
            for ps in range(2):
                for i in rng.permutation(len(J)):
                    r=q.tune(J[i][-1]); fl=q.flags; z=q.grab(sec*48000,.3)
                    if q.pll()!=r or q.flags!=fl: print("discarded",J[i]); continue
                    meta.append((ps,*J[i],*r)); Z.append(z)
            np.savez(f"data/work/{name}.npz",meta=np.array(meta,float),iq=np.array(Z)); print(name,"kept",len(Z),"of",2*len(J),"dropouts",q.flags)
def carrier(z,f): return np.mean(z*np.exp(-2j*np.pi*f/FS*np.arange(len(z)))*np.hanning(len(z)))*2
def stronger(z,f):
    """every line is received twice, at +f and -f: use the stronger copy, turned so that it sits at +f"""
    a,b=carrier(z,f),carrier(np.conj(z),f); return (z,a) if abs(a)>=abs(b) else (np.conj(z),b)
def spec(z,f):
    y=z*np.exp(-2j*np.pi*f/FS*np.arange(len(z))); return np.array([np.fft.fft(y[i:i+L]*w) for i in range(0,len(z)-L+1,L//2)])
def clean(P): return P<1.5*np.array([np.median(np.take(P,range(i-15,i+16),mode="wrap")) for i in range(L)])   # leaves out single lines
def relation(Z,Ds,base,shift=0.,orders=(1,2,3)):
    """{(order, from, to): [(share of the extra noise, extra noise, relation, bins)]}; shift = wrong place, as a control"""
    R={}
    for z,D in zip(Z,Ds):
        z=z-z.mean(); z1,c1=stronger(z,D); X1=spec(z1,D); P1=(abs(X1)**2).mean(0); k1=clean(P1)
        for m in orders:
            if abs(m*D)>=22000: continue
            zm,cm=(z1,c1) if m==1 else stronger(z,m*D); Xm=X1 if m==1 else spec(zm,m*D); Pm=(abs(Xm)**2).mean(0); km=clean(Pm)
            V=np.arange(-41500,41500,df); v1=-V if m==1 else V; ok=(abs(D+v1)<22000)&(abs(m*D+V+shift)<22000)&(abs(V)>500)&(abs(D+v1)>400)
            if m==1: ok&=V>0
            i1=np.round(v1[ok]/df).astype(int)%L; im=np.round((V[ok]+shift)/df).astype(int)%L; g=k1[i1]&km[im]; i1,im,vv=i1[g],im[g],abs(V[ok][g])
            a=X1[:,i1]*np.conj(c1)/abs(c1); b=Xm[:,im]*np.conj(cm)/abs(cm); C=(b*(a if m==1 else np.conj(a))).mean(0)
            S=C/W2/(m*abs(cm)/abs(c1))
            for lo,hi in BIN:
                s=(vv>=lo*1e3)&(vv<hi*1e3)
                if s.sum()>15: R.setdefault((m,lo,hi),[]).append((S[s].mean(),(P1[i1]/W2-base)[s].mean(),(C/np.sqrt(P1[i1]*Pm[im]))[s].mean(),s.sum()))
    return R
def table(R,C,k):
    T=[]
    for (m,lo,hi),r in sorted(R.items()):
        r=np.array(r); wt=r[:,3].real; av=lambda x:(x*wt).sum()/wt.sum(); c=np.array(C[(m,lo,hi)]) if (m,lo,hi) in C else None; e=av(r[:,1]).real; rho=av(r[:,2]); sh=av(r[:,0])/e
        T.append((k,"mirrored" if m==1 else f"with harmonic {m*k}",lo,hi,len(r),f"{rho.real:.3f}",f"{rho.imag:.3f}",f"{abs(sh.real):.2f}" ,"" if c is None else f"{abs((c[:,2]*c[:,3]).sum()/c[:,3].sum()):.3f}"))
    return T
HEAD="harmonic test from_kHz to_kHz recordings relation_real relation_imag share_of_extra_noise control_relation".split()
def evaluate():
    d=np.load("data/work/mclk_wide.npz"); m=d["meta"]; q=m[:,1]==0; Z=d["iq"]; base=np.mean([np.median((abs(spec(z-z.mean(),0))**2).mean(0))/W2 for z in Z[q]]); D=7*m[~q,3]-6*MCLK
    T=table(relation(Z[~q],D,base),relation(Z[~q],D,base,700.),6)
    d=np.load("data/work/mclk_noise.npz"); m=d["meta"]; Z=d["iq"]; base=np.mean([np.median((abs(spec(z-z.mean(),0))**2).mean(0))/W2 for z in Z[m[:,3]==14110000]]); s=(m[:,1]==7)&(m[:,2]==4); D=7*m[s,4]-4*MCLK
    T+=table(relation(Z[s],D,base,0.,(1,)),relation(Z[s],D,base,700.,(1,)),4)
    with open("data/clock_noise_relation.csv","w",newline="") as g: csv.writer(g).writerows([HEAD]+T)
    for t in T: print(*t)
def simulate():
    N=144000; t=np.arange(4*N)/(4*FS)
    for share in (0.,.4):
        rng=np.random.default_rng(5); Z=[]; Ds=(1500,-5000,8000,-11000,14000,-17000,20000)*2
        for D in Ds:
            c=10**(-77/20); S=share*3*FLOOR/c**2; F=np.fft.rfftfreq(4*N,1/(4*FS)); x=np.fft.irfft(np.sqrt(S*4*N*4*FS/2)*(rng.standard_normal(2*N+1)+1j*rng.standard_normal(2*N+1))*(F<60e3),4*N)
            s=sum(a*np.exp(1j*m*x+2j*np.pi*m*D*t) for m,a in ((1,c),(2,10**(-98/20)*np.exp(1j)),(3,10**(-87/20)*np.exp(2j)))); G=np.fft.fft(s); z=np.fft.ifft(np.r_[G[:N//2],G[-N//2:]]/4)
            nd=FLOOR*FS*(1+3*(1-share)); Z.append(z+np.sqrt(nd/2)*(rng.standard_normal(N)+1j*rng.standard_normal(N)))
        print("simulated share",share)
        for r in table(relation(Z,Ds,FLOOR),relation(Z,Ds,FLOOR,700.),6): print("  ",*r)
def shape():
    """extra noise against the distance p*LO - k*MCLK, and the VCO noise that would explain the slope outside the loop"""
    E=(0,10,20,30,45,60,80,100,130,170,220,300,400,600,900); T=[]
    for b,p,k,car in (("15m",7,6,-76.4),("15m",15,13,-75.),("20m",7,4,None),("20m",19,11,None)):
        d=np.load(f"data/work/sweep_{b}.npz"); x=abs(p*d["meta"][:,1]-k*MCLK)/1e3; s=(abs(fv)>3000)&(abs(fv)<20000)
        y=np.array([np.median((abs(spec(z-z.mean(),0))**2).mean(0)[s])/W2 for z in d["iq"]]); fl=np.percentile(y,15)
        for lo,hi in zip(E,E[1:]):
            g=(x>=lo)&(x<hi)
            if not g.any(): continue
            e=np.median(y[g])/fl-1; f=(lo+hi)/2*1e3; v=""
            if car and lo>=100 and e>.08: v=f"{10*np.log10(e*fl)-car+20*np.log10(172.0588e6/(k*MCLK)*f/1e6):.0f}"
            T.append((k,p,lo,hi,g.sum(),f"{10*np.log10(max(1+e,1e-3)):.2f}",v))
    with open("data/clock_noise_shape.csv","w",newline="") as g: csv.writer(g).writerows(["harmonic LO_multiple from_kHz to_kHz recordings extra_noise_dB VCO_noise_dBc_per_Hz_at_1MHz".split()]+T)
    for t in T: print(*t)
def fall(f,fp): return 1/(1+(np.asarray(f,float)/fp)**2)    # the hill noise gets weaker towards the edges of the window, as behind one low-pass filter
def parts(k,h0,D,f,fp,dw):
    """four shapes for one meeting point, D = p*LO - k*MCLK: received at +f or at -f, each without and with a dip of width dw beside the clock multiple"""
    h=h0*k**.7; D=np.asarray(D,float)[...,None]; R=[]
    for g in (1,-1): v2=(g*f-D)**2; H=fall(f,fp)/(1+v2/h**2); R+=[H,H*v2/(v2+dw**2)]
    return R
def noisemap():
    """average spectrum of every recording of longsweep.py, 256 points"""
    N=256; v=np.hanning(N); f=np.fft.fftshift(np.fft.fftfreq(N,1/FS))
    for b in BANDS:
        LO=[];P=[];pas=[]
        for ps in (0,1):
            d=np.load(f"data/work/long{ps}_{b}.npz"); hi=d["hi"]; lw=d["lo"]
            for i,m in enumerate(d["meta"]):
                x=(hi[i].astype(np.int32)*256+lw[i])/2**23; z=x[:,0]+1j*x[:,1]; z=z-z.mean(); j=np.arange(0,len(z)-N+1,N//2)[:,None]+np.arange(N)
                P.append(np.fft.fftshift((abs(np.fft.fft(z[j]*v,axis=1))**2).mean(0))/(v@v)/FS); LO.append(m[1]); pas.append(ps)
        np.savez(f"data/work/noisemap_{b}.npz",lo=LO,P=np.array(P,np.float32),f=f,ps=pas); print(b,len(LO))
BANDS=("60m","40m","30m","20m","17m","15m")
def bands():
    """places from the clocks alone; per band one floor, width, fall-off and dip width, per meeting point height, side and dip fitted on pass 0. Pass 1 (other dials, other time) is the test"""
    from math import gcd; from scipy.optimize import nnls
    T=[]; X=[]
    for b in BANDS:
        d=np.load(f"data/work/noisemap_{b}.npz"); LO,P,f,ps=(d[n] for n in ("lo","P","f","ps")); g=[np.arange(i,i+5) for i in range(18,238,5) if abs(f[i:i+5]).min()>2500]; fg=np.array([f[i].mean() for i in g]); Y=np.array([np.median(P[:,i],1) for i in g]).T; tr=ps==0; ok=Y<1.25*np.array([np.median(Y[:,max(0,i-4):i+5],1) for i in range(len(g))]).T    # ok: no single line there
        def fit(clock,plain=False):
            M=[(p,k) for p in range(1,63) for k in range(1,21) if gcd(p,k)==1 and abs(p*LO-k*clock).min()<3e5]; best=None
            def go(h0,fp,dw):
                nonlocal best
                A=np.stack([np.ones(Y.shape)]+[q for p,k in M for q in parts(k,h0,p*LO-k*clock,fg,fp,dw)],-1); w=ok[tr]/Y[tr]; c,r=nnls((A[tr]*w[...,None]).reshape(-1,A.shape[-1]),ok[tr].ravel().astype(float))
                if best is None or r<best[0]: best=(r,h0,c,A@c,fp,dw)
            go(1e4,1e9 if plain else 3e4,8e3)
            for _ in range(1 if plain else 3):       # one number after the other, on pass 0 only
                for h0 in (6e3,8e3,1e4,1.2e4,1.5e4,1.9e4): go(h0,best[4],best[5])
                if plain: break
                for fp in (1.5e4,1.9e4,2.4e4,3e4,4e4,6e4,1e9): go(best[1],fp,best[5])
                for dw in (3e3,4.5e3,6e3,8e3,1.1e4,1.5e4,2e4,2.7e4): go(best[1],best[4],dw)
            return (M,)+best[1:]
        M,h0,c,Q,fp,dw=fit(MCLK); fl=c[0]; Q0=fit(MCLK,True)[3]; rms=lambda q: np.sqrt(np.mean((10*np.log10(Y/q))[ok&~tr[:,None]&(Q0>1.4*fl)]**2)) if (Q0>1.4*fl).any() else 0.; m=10*np.log10(np.median(Y,1)/fl); q=10*np.log10(np.median(Q,1)/fl); t=~tr; ex=lambda q: 100*(1-np.var((m-q)[t])/np.var(m[t]))
        bad=[ex(10*np.log10(np.median(fit(MCLK*u)[3],1)/fl)) for u in (.994,1.005)]
        print(f"{b}: floor {10*np.log10(fl):.1f} dBFS/Hz, width {h0:.0f} Hz x k^0.7, fall-off {fp:.0f} Hz, dip width {dw:.0f} Hz, error across the window at the hills {rms(Q):.2f} dB (without fall-off {rms(Q0):.2f}), explains {ex(q):.0f} % of the variation of pass 1, deviation {np.std((m-q)[t]):.2f} dB; with a clock 0.6 % too low / 0.5 % too high {bad[0]:.0f} / {bad[1]:.0f} %"); H=[]
        for n,(p,k) in enumerate(M):
            lo=k*MCLK/p; top=float(np.median(sum(a*x for a,x in zip(c[1+4*n:5+4*n],parts(k,h0,np.array([0.]),fg,fp,dw)))))/fl; H.append(top)
            if top>.07 and LO.min()<lo<LO.max(): print(f"   {p} x LO = {k} x MCLK, dial {(lo+12000)/1e6:.4f} MHz: +{10*np.log10(1+top):.1f} dB")
        for p in range(1,12):       # noise bands of 25 MHz mixed with MCLK? left-over noise where p*LO = i*25 MHz + k*MCLK, away from the bands above
            for k in (*range(-12,0),*range(1,13)):
                i=round((p*LO.mean()-k*MCLK)/25e6); n=abs(p*LO-i*25e6-k*MCLK)<2e4
                if i and (n&t).sum()>2 and q[n].max()<1: X.append((round(float((m-q)[n&t].mean()),2),b,p,i,k,round((i*25e6+k*MCLK)/p/1e6+.012,4)))
        for s in np.argsort(LO): T.append((b,f"{LO[s]+12000:.0f}",ps[s],f"{m[s]:.2f}",f"{q[s]:.2f}"))
        np.savez(f"data/work/noisefit_{b}.npz",M=M,c=c,h0=h0,fp=fp,dw=dw,top=H)
    x=np.array([a[0] for a in X]); print(f"25 MHz x MCLK mixtures: {len(X)} places, left-over noise {x.mean():+.2f} dB on average, scatter {x.std():.2f}, largest",sorted(X,reverse=True)[:4])
    with open("data/clock_noise_bands.csv","w",newline="") as g: csv.writer(g).writerows(["band dial_Hz pass measured_dB expected_dB".split()]+T)
def dip():
    """extra noise against the distance from ONE clock multiple, the two received sides separated, both passes apart"""
    from scipy.optimize import nnls
    E=np.r_[0,1.5,4,8,13,20,30,42,56,75,100,130,170,220,330]*1e3; n=len(E); T=[]
    for b,p,k in (("20m",7,4),("15m",7,6),("20m",19,11),("15m",15,13)):
        d=np.load(f"data/work/noisemap_{b}.npz"); f=d["f"]; nf=np.load(f"data/work/noisefit_{b}.npz"); G=fall(f,float(nf["fp"])); fl=float(nf["c"][0])*10**13.65; R=[]
        for ps in (0,1):
            D=p*d["lo"]-k*MCLK; s=(d["ps"]==ps)&(abs(D)<3e5); D=D[s]; x=d["P"][s]*10**13.65; md=np.array([np.median(x[:,max(0,i-6):i+7],1) for i in range(len(f))]).T; g=(abs(f)>2500)&(abs(f)<20500)&(x<1.35*md)&(x>.6*md)
            y=x[g]; F=np.broadcast_to(f,x.shape)[g]; gf=np.broadcast_to(G,x.shape)[g]; DD=np.broadcast_to(D[:,None],x.shape)[g]; a=np.digitize(abs(F-DD),E)-1; c=np.digitize(abs(F+DD),E)-1; q=(a<n-1)&(c<n-1); y,a,c,gf=y[q],a[q],c[q],gf[q]; gp=.5; w=1/np.maximum(y,1); r=np.arange(len(y))
            for _ in range(25):
                A=np.zeros((len(y),n-1)); A[r,a]+=gp*gf; A[r,c]+=(1-gp)*gf; co=nnls((A*w[:,None])[::2],((y-fl)*w)[::2])[0]; u=gf*(co[a]-co[c]); z=y-fl-gf*co[c]; gp=np.clip((u*z*w*w).sum()/(u*u*w*w).sum(),0,1)
            R.append(co/fl); print(k,"share received at +f %.2f"%gp,np.round(R[-1],2))
        T+=[(k,p,E[i]/1e3,E[i+1]/1e3,f"{R[0][i]:.3f}",f"{R[1][i]:.3f}") for i in range(n-1)]
    with open("data/clock_noise_dip.csv","w",newline="") as g: csv.writer(g).writerows(["harmonic LO_multiple from_kHz to_kHz extra_noise_pass0 extra_noise_pass1".split()]+T)
if __name__=="__main__": {"noisemap":noisemap,"bands":bands,"dip":dip,"rec":record,"sim":simulate,"eval":evaluate,"shape":shape}[sys.argv[1]]()
