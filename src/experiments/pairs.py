"""+f/-f pairs in the slow-tune runs: amplitude ratio, phase sum psi=arg(A+ A-), stability R (1=locked), vs LO noise skirt."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from model import *
from model import _w
from residual import lines
n=np.arange(12288)
def ca(z,f): return np.sum(z*_w*np.exp(-2j*np.pi*f/FS*n))
for fn in sys.argv[1:]:
    d=np.load(fn); L=d['meta'][:,1]; iq=d['iq']; pairs={}
    # skirt and 1500 Hz line: pseudo-correlation
    C=0;Pp=0;Pm=0;b15=[]
    N=4096; w=np.hanning(N)
    for z in iq[1:]:
        z=z-z.mean()
        for k in range(0,12288-N+1,N//2):
            X=np.fft.fft(z[k:k+N]*w); a=X[14:56]; b=X[-np.arange(14,56)]; C=C+np.sum(a*b); Pp+=np.sum(abs(a)**2); Pm+=np.sum(abs(b)**2)
        b15.append(ca(z,FS/32)*ca(z,-FS/32))
    b15=np.array(b15)
    print(f"== {fn} LO {L.mean()/1e6:.5f}: skirt 160-650 Hz +/- ratio {10*np.log10(Pp/Pm):+.1f} dB, coherence {abs(C)/np.sqrt(Pp*Pm):.2f}, psi {np.degrees(np.angle(C)):+.0f} | 1500 Hz line psi {np.degrees(np.angle(b15.sum())):+.0f} R {abs(b15.sum())/abs(b15).sum():.2f}")
    for i in range(1,len(L)):
        seen=set(); R=lines(L[i]); F=np.array([abs(x[0]) for x in R])
        for f,fam,p,ii,j in R:
            if fam=="L" or (fam,p,ii,j) in seen or not 1700<abs(f)<23000: continue
            seen.add((fam,p,ii,j)); D={"T":p*L[i]-ii*REF,"A":p*L[i]-ii*REF-j*FMOD,"M":p*L[i]-4*j*FMOD,"S":p*L[i]-j*PWM,"U":p*L[i]-j*TIM}[fam]
            if fam!="T" and np.sum(abs(F-abs(f))<25)>2: continue
            pairs.setdefault((fam,int(p),int(ii),int(j)),[]).append((ca(iq[i],D),ca(iq[i],-D)))
    rows=[]
    for k,v in pairs.items():
        v=np.array(v)
        if len(v)<20: continue
        a,b=np.sqrt(np.mean(abs(v)**2,0)); 
        if 20*np.log10(max(a,b))<-108: continue
        s=v[:,0]*v[:,1]; rows.append((20*np.log10(max(a,b)),k,20*np.log10(a),20*np.log10(b),np.degrees(np.angle(s.sum())),abs(s.sum())/abs(s).sum(),len(v)))
    for r in sorted(rows,reverse=True)[:9]: print(f"   {r[1][0]} p={r[1][1]:3d} i={r[1][2]:3d} j={r[1][3]:3d}  +(p*LO-F) {r[2]:6.1f}  -(p*LO-F) {r[3]:6.1f}  diff {r[2]-r[3]:+5.1f} dB  psi {r[4]:+4.0f}  R {r[5]:.2f}")
