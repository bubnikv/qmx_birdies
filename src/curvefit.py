"""Joint amplitude+phase model of a TCXO comb.  One dwell, comb p0/q0, D=p0*LO-q0*25M, one unknown time phase th:
   z(t) = sum_k  P_k(kD) e^{jk th} e^{j2pi kD t}  +  conj(M_k(kD) e^{jk th}) e^{-j2pi kD t}
P_k, M_k: complex polynomials in x=kD/20kHz, one pair per source (p,q)=k(p0,q0) and per output divider N. Frequencies come from the PLL registers only."""
import sys, numpy as np
from model import *
KM=24
def win(n): t=np.arange(n); w=sum(c*np.cos(2*np.pi*k*t/n) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); return w/w.sum()
def extract(z,D,kmax):
    """complex lines at +-kD: arrays P (at +kD), M (conj of the one at -kD)"""
    n=len(z); w=win(n); z=(z-z.mean())*w; t=np.arange(n); E=np.exp(-2j*np.pi*D/FS*t); e=np.ones(n,complex); P=[];M=[]
    for k in range(1,kmax+1): e=e*E; P.append(np.sum(z*e)); M.append(np.conj(np.sum(z*np.conj(e))))
    return np.array(P),np.array(M)
def theta(P,M,mp,mm):
    """best common phase th maximising Re sum conj(model) data e^{-jk th} (grid + refine)"""
    k=np.arange(1,len(P)+1); c=P*np.conj(mp)+M*np.conj(mm); g=np.linspace(0,2*np.pi,2048,endpoint=False); s=np.real(np.exp(-1j*np.outer(g,k))@c); t=g[np.argmax(s)]
    for _ in range(6): e=c*np.exp(-1j*k*t); a=np.sum(k*e.imag); b=np.sum(k*k*e.real); t+=a/b if b>0 else 0
    return t
def poly(x,deg): return np.vander(x,deg+1,increasing=True)
def fitcomb(dw,deg=3,it=25):
    """dw: list of (D,P,M). Returns coef dict k->(cp,cm,deg,n)"""
    K=max(len(d[1]) for d in dw); th=np.zeros(len(dw))
    # start: use k of the strongest line for the phase gauge
    for i,(D,P,M) in enumerate(dw): th[i]=np.angle(P[0]) if abs(P[0])>abs(M[0]) else np.angle(M[0])
    C={}
    for r in range(it):
        for k in range(1,K+1):
            I=[i for i,d in enumerate(dw) if len(d[1])>=k]
            if not I: continue
            x=np.array([k*dw[i][0]/2e4 for i in I]); g=np.exp(-1j*k*th[I]); dg=min(deg,max(0,(len(I)-1)//2)); V=poly(x,dg)
            C[k]=tuple(np.linalg.lstsq(V,np.array([dw[i][s][k-1] for i in I])*g,rcond=None)[0] for s in (1,2))+(len(I),x.min(),x.max())
        for i,(D,P,M) in enumerate(dw): mp,mm=predict(C,D,len(P)); th[i]=theta(P,M,mp,mm)
    return C
def predict(C,D,K):
    mp=np.zeros(K,complex);mm=np.zeros(K,complex)
    for k in range(1,K+1):
        if k in C: c=C[k]; x=np.clip(k*D/2e4,c[3],c[4]); mp[k-1]=np.polyval(c[0][::-1],x); mm[k-1]=np.polyval(c[1][::-1],x)
    return mp,mm
def score(C,dw):
    """held-out dwell: only th is fitted. returns power before, after (sum of comb line powers)"""
    o=[]
    for D,P,M in dw:
        mp,mm=predict(C,D,len(P)); t=theta(P,M,mp,mm); e=np.exp(1j*np.arange(1,len(P)+1)*t)
        o.append((np.sum(abs(P)**2+abs(M)**2),np.sum(abs(P-mp*e)**2+abs(M-mm*e)**2),t))
    return np.array(o)
if __name__=="__main__":
    print("(A) coefficients from all earlier passes at each LO, predicting the last pass at the same LO: amplitude+phase repeatability"); import glob
    F=sorted(glob.glob("data/work/comb_pass*.npz")); W={}
    for fn in F:
        d=np.load(fn)
        for m,b,z in zip(d['meta'],d['band'],d['iq']): D=m[0]*m[4]-m[1]*REF; W.setdefault((b,int(m[0]),int(m[1]),m[2]),{})[int(fn[-5])]=(D,*extract(z,D,min(KM,int(22500//abs(D)))))
    R=[]
    for k,v in W.items():
        ps=sorted(v)
        if len(ps)<2: continue
        C=fitcomb([v[p] for p in ps[:-1]],deg=0,it=8); s=score(C,[v[ps[-1]]])[0]; R.append((10*np.log10(s[0]),10*np.log10(s[1]/s[0]))); print(k,f"comb power {R[-1][0]:.1f} dBFS, residual after predicted subtraction {R[-1][1]:.1f} dB")
    R=np.array(R); print("median residual",np.median(R[:,1]),"worst",R[:,1].max())
