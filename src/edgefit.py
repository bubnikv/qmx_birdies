"""Edge-sampling model of the T lines, per band, cross-validated.
Four LO switching edges e=0..3 sample the 25 MHz-harmonic disturbance h(F), F=q*25 MHz:
  cI = h*sum a_e u_e,  cQ = h*sum b_e u_e,  u_e = j^(p e) exp(j 2 pi F d_e)   (a_e,b_e real weights, d_e edge skew)
Fit to the direction of (cI,cQ), i.e. +/- imbalance and psi together; h(F) cancels. Score: residual of the best-aligned
line vector in dB (0 = no information, -20 = 10 % error). Null models: one constant vector; one vector per p mod 4."""
import sys, numpy as np
from scipy.optimize import least_squares
def data(b,snr=15):
    R=np.load(f"data/work/coef_{b}.npy"); m=np.maximum(R[:,3],R[:,4]); R=R[(m>R[:,8]+snr)&(R[:,6]>.9)]
    v=np.c_[10**(R[:,9]/20),10**(R[:,10]/20)*np.exp(1j*np.radians(R[:,11]))]; return R,v/np.linalg.norm(v,axis=1)[:,None]
def model(x,p,F,sk=True):
    a=x[:4];b=x[4:8];d=np.r_[0,x[8:11]] if sk else np.zeros(4); e=np.arange(4)
    u=1j**((p[:,None]*e)%4)*np.exp(2j*np.pi*F[:,None]*d*1e-3); return np.c_[u@a,u@b]          # F MHz, d ns
def cross(v,m): m=m/(np.linalg.norm(m,axis=1)[:,None]+1e-9); return v[:,0]*m[:,1]-v[:,1]*m[:,0]
def fit(p,F,v,sk,starts,rng):
    best=None
    def r(x): c=cross(v,model(x,p,F,sk)); return np.r_[c.real,c.imag,.03*(np.linalg.norm(x[:8])-1)]
    for _ in range(starts):
        x=np.r_[rng.normal(size=8)/2.8,rng.normal(size=3)*.4] if sk else rng.normal(size=8)/2.8
        s=least_squares(r,x,loss="soft_l1",f_scale=.15,max_nfev=60)
        if best is None or s.cost<best.cost: best=s
    return best.x
def princ(v): return np.linalg.svd(v,full_matrices=False)[2][0]
def db(c): return 10*np.log10(np.mean(abs(c)**2)),20*np.log10(np.median(abs(c)))
if __name__=="__main__":
    for b in sys.argv[1:]:
        R,v=data(b); p=R[:,0].astype(int);F=R[:,1]*25.; n=len(p); rng=np.random.default_rng(1); fold=rng.permutation(n)%5
        C={k:np.zeros(n,complex) for k in ("const","mod4","edge","edge+skew")}
        for f in range(5):
            tr=fold!=f; te=~tr
            C["const"][te]=cross(v[te],np.tile(princ(v[tr]),(te.sum(),1)))
            M=np.array([princ(v[tr&(p%4==k)]) if (tr&(p%4==k)).sum()>1 else princ(v[tr]) for k in range(4)]); C["mod4"][te]=cross(v[te],M[p[te]%4])
            for nm,sk in (("edge",False),("edge+skew",True)):
                x=fit(p[tr],F[tr],v[tr],sk,24 if sk else 10,rng); C[nm][te]=cross(v[te],model(x,p[te],F[te],sk))
        x=fit(p,F,v,True,40,rng); s=np.linalg.norm(x[:8])
        print(f"{b}: {n} lines. held-out error dB (power mean / median): "+"  ".join(f"{k} {db(c)[0]:.1f}/{db(c)[1]:.1f}" for k,c in C.items())+f"\n     I weights {np.round(x[:4]/s,2)} Q weights {np.round(x[4:8]/s,2)} skew ns {np.round(x[8:],3)}  in-sample {db(cross(v,model(x,p,F)))[0]:.1f}",flush=True)
        np.save(f"data/work/edge_{b}.npy",x)
