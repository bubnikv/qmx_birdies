"""Decisive test: a strong birdie (LO harmonic p) inside the passband serves as the 'station'. Same LO within 3 Hz: 'dirty' fraction with the interpolator sideband at +-o, and the clean fraction k/256. Prediction: carrier + 20log10(p/(256 N))."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time, numpy as np
from qmx import QMX
from cleangrid import setpl, REF, FS
S=[]
for N,p,q0 in((126,56,16),(64,28,16),(32,40,29),(28,14,12),(28,19,16)):
    Xs=[X for X in range(round(q0*256*N/p)-40,round(q0*256*N/p)+41) if 1500<abs(REF*(p*X/N/256-q0))<16000]
    S+=[(N,p,q0,X) for X in Xs[:1]+Xs[-1:]]
if __name__=="__main__":
    M=[];Z=[]
    with QMX() as q:
        for rep in range(2):
            for i,(N,p,q0,X) in enumerate(S):
                for o in(0,4300,-6100):
                    t=X+o/REF; a=int(t//256); r=setpl(q,N,a,*((X%256,256) if o==0 else (round((t-256*a)/256*999983),999983))); M.append((i,o,*r)); Z.append(q.grab(6*48000,.2))
        print("flags",q.flags)
    np.savez("data/work/cleantest2.npz",meta=np.array(M,float),iq=np.array(Z),S=np.array(S))
    M=np.array(M); n=len(Z[0]); w=np.blackman(n); w/=w.sum(); T=np.arange(n)/FS; amp=lambda z,f:abs(np.dot((z-z.mean())*w,np.exp(-2j*np.pi*f*T))); db=lambda v:20*np.log10(v+1e-12)
    for i,(N,p,q0,X) in enumerate(S):
        for o in(4300,-6100):
            k=np.where((M[:,0]==i)&(M[:,1]==o))[0]; c=np.where((M[:,0]==i)&(M[:,1]==0))[0]; m=M[k[0]]; x=256*m[5]/m[6]; o2=(x-round(x))*REF; D=p*m[2]-q0*REF; Dc=p*M[c[0],2]-q0*REF
            f=[s for s in(D+o2,D-o2,-D+o2,-D-o2) if 1000<abs(s)<22500]; car=max(np.mean([amp(Z[j],s*D) for j in k]) for s in(1,-1)); dirty=[db(np.mean([amp(Z[j],s) for j in k])) for s in f]; bes=db(np.mean([amp(Z[j],s+e) for j in k for s in f for e in(-83,-59,71,97)]))
            clean=[db(np.mean([amp(Z[j],s+np.sign(s)*0) for j in c])) for s in f]
            print(f"N={N} p={p} LO {m[2]:.1f}/{M[c[0],2]:.1f} ({m[2]-M[c[0],2]:+.2f} Hz) carrier {db(car):.0f}: predicted {db(car*p/(256*N)):.0f}, dirty",np.round(dirty).astype(int),"clean",np.round(clean).astype(int),f"beside {bes:.0f}")
