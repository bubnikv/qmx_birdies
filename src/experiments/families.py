"""Forward test of each clock family with a detuned-clock control (same line count, wrong frequency)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np, sys
from model import *
band=sys.argv[1]; d=np.load(f"data/work/sweep_{band}.npz"); L=d['meta'][:,1]; iq=d['iq']
SP=[np.fft.fft(z*_w) for z in iq] if False else None
from model import _w
nz=2**17; F=[20*np.log10(abs(np.fft.fft(z*_w,nz))+1e-12).astype(np.float32) for z in iq]
fl=[np.median(x) for x in F]
def A(i,f): return F[i][np.round(f/FS*nz).astype(int)%nz]
def tcxo_near(i):   # mask list of strong TCXO lines in this dwell
    p=np.arange(1,129); D=p*L[i]-np.round(p*L[i]/REF)*REF; return D[abs(D)<26.3e3]
T=[tcxo_near(i) for i in range(len(L))]
def test(gen,label,scale=1.0,show=0):
    H={}; n=h=0
    for i in range(len(L)):
        for key,f in gen(L[i],scale):
            if abs(f)>23.9e3 or abs(f)<1500 or (len(T[i]) and np.min(abs(abs(f)-abs(T[i])))<60): continue
            a=A(i,f)-fl[i]; n+=1; ok=a>14; h+=ok; H.setdefault(key,[]).append((a+fl[i],ok))
    print(f"{label:34s} clock x{scale:<8} lines {n:6d} hits {h:5d} = {h/max(n,1):.3f}")
    if show:
        good=[(max(x[0] for x in v),np.mean([x[1] for x in v]),len(v),k) for k,v in H.items() if np.mean([x[1] for x in v])>.6 and len(v)>=2]
        for m,r,c,k in sorted(good,reverse=True)[:show]: print(f"     {k}: max {m:.1f} dBFS hit {r:.2f} n {c}")
def gM(maxp,maxj,maxi=40):
    ps=np.arange(1,maxp+1); js=np.array([j for j in range(-maxj,maxj+1) if j])
    J,Pp=np.meshgrid(js,ps)
    def g(lo,s):
        x=Pp*lo-J*FMOD*s; i=np.round(x/REF); D=x-i*REF; m=(abs(D)<23.9e3)&(abs(i)<=maxi)&(Pp*lo>0)
        return [((f"p{p}",f"i{int(a)}",f"j{j}"),v) for p,a,j,v in zip(Pp[m],i[m],J[m],D[m])]
    return g
def gK(clk,ps):
    def g(lo,s):
        o=[]
        for p in ps:
            k=round(p*lo/(clk*s)); 
            for kk in (k-1,k,k+1):
                D=(p*lo-kk*clk*s)*(1 if p%4==3 else -1); o.append(((f"p{p}",f"k{kk}"),D))
        return o
    return g
for s,sh in ((1.0,25),(1.0007,0),(0.9991,0)): test(gM(16,32),"p*LO - i*25M - j*fmod",s,sh)
for p in (1,3,5,7,9,11,13):
    for s in (1.0,1.0007): test(gK(PWM,[p]),f"PWM via LO harmonic {p}",s)
for p in (1,3,5,7):
    for s in (1.0,1.0007): test(gK(TIM,[p]),f"58.33k via LO harmonic {p}",s)
