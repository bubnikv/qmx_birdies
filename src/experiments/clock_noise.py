"""Where does the noise beside the audio clock harmonics come from? Receive only, dummy load.
  python src/experiments/clock_noise.py rec     about 4 minutes on the radio -> data/work/mclk_noise.npz, mclk_wide.npz
  python src/experiments/clock_noise.py sim     check of the method on simulated noise: no jitter, then 40 % jitter
  python src/experiments/clock_noise.py eval    -> data/clock_noise_relation.csv
  python src/experiments/clock_noise.py shape   -> data/clock_noise_shape.csv, from the band sweeps of collect.py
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
if __name__=="__main__": {"rec":record,"sim":simulate,"eval":evaluate,"shape":shape}[sys.argv[1]]()
