"""Test of the reflection idea with three loads. Lossless-line model: x(G)=x0+c*G/(1-s*G), G=0,-1,+1 -> open-load = r*(short-load), r the SAME complex number for all lines at one LO.
Phases th_s, th_o of each recording are free. Control: the same fit with the short's changes shuffled between lines.  python reflect.py <load> <short> <open>"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from phasecmp import load, BANDS
from phasors import dwell
from curvefit import theta
G=np.linspace(-np.pi,np.pi,72,endpoint=False)
def fit(k,x,s,o):
    """min over th_s, th_o, r of |(o e - x) - r (s e - x)|^2 / |o e_best - x|^2"""
    best=(9,0)
    base=theta_v(k,o,x); n0=np.sum(abs(o*np.exp(-1j*k*base)-x)**2); ts=theta_v(k,s,x)
    span=G/6
    for _ in range(3):
        O=np.exp(-1j*np.outer(base+span,k))*o-x; S=np.exp(-1j*np.outer(ts+span,k))*s-x
        ss=np.sum(abs(S)**2,1); so=O@S.conj().T; e=np.sum(abs(O)**2,1)[:,None]-abs(so)**2/ss[None]; i,j=np.unravel_index(np.argmin(e),e.shape)
        best=(e[i,j]/n0,so[i,j]/ss[j]); base+=span[i]; ts+=span[j]; span=span/6
    return best
def theta_v(k,y,x):
    s=y*np.conj(x); g=np.linspace(0,2*np.pi,2048,endpoint=False); return g[np.argmax(np.real(np.exp(-1j*np.outer(g,k))@s))]
if __name__=="__main__":
    A,S,O=[load(n) for n in sys.argv[1:4]]; rng=np.random.default_rng(4)
    print("explained: share of the open-load change left over by the one-number rule (dB, lower=better); control = lines shuffled")
    for bi,b in enumerate(BANDS):
        E=[];C=[];R=[]
        for key in A:
            if key[0]!=bi or key not in S or key not in O or not(A[key][0][0]==S[key][0][0]==O[key][0][0]): continue
            d=[dwell(X[key][0][1],int(key[1]),int(key[2]),X[key][0][0][0]) for X in (A,S,O)]; n=len(d[0][1]); kk=np.arange(1,n+1); k=np.r_[kk,kk]
            x,s,o=[np.r_[v[1],v[2]] for v in d]; m=(abs(x)+abs(s)+abs(o))/3>10**(-97/20)
            if m.sum()<8: continue
            k,x,s,o=k[m],x[m],s[m],o[m]; e,r=fit(k,x,s,o); E.append(e); R.append((d[0][0],key[1],r))
            for _ in range(6): p=rng.permutation(len(k)); C.append(fit(k,x,x+(s*np.exp(-1j*k*theta_v(k,s,x))-x)[p],o)[0])
        if E: print(b,"n",len(E),"left over %.1f dB, control %.1f dB; same-r values:"%(10*np.log10(np.median(E)),10*np.log10(np.median(C)))," ".join("%.2f@%.0f"%(abs(r),np.degrees(np.angle(r))) for _,_,r in R[:12]))
