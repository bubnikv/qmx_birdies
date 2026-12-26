"""The receiver as sampling oscilloscope. If p*LO is a few hundred Hz (D) from a multiple of a clock, the baseband repeats with 1/D and shows, slowed
down, how the disturbance depends on the time between clock edge and LO edge.   python src/experiments/scopes.py <name>  -> data/work/scopes_<name>.npz
Receive only, registers read before and after. Kinds: N  same LO from many output dividers; M  against the audio master clock; F  against the
sample rate; fine  small D (few ps resolution); T  reference settings, repeated between the blocks."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time, numpy as np
from fractions import Fraction
from model import REF, FMOD, FS
MCLK=4*FMOD
def abc(lo,N):
    x=Fraction(lo*N/REF).limit_denominator(1048575); a=x.numerator//x.denominator; r=x-a; return N,a,r.numerator,r.denominator
def jobs():
    T=[(7,2),(7,4),(7,6),(14,3)]; J=[]
    ref=[("T",p,q,D,(q*REF+D)/p,0,.5) for p,q in T+[(40,29)] for D in (250,-250)]
    for rep in range(2):
        J+=ref
        for p,q in T:
            for D in (250,-250):
                lo=(q*REF+D)/p; Ns=[n for n in range(4,127,2) if 545e6<=n*lo<=920e6]; Ns=Ns[::max(1,len(Ns)//13)]+([126] if 126 in Ns else [])
                J+=[("N",p,q,D,lo,n,.5) for n in dict.fromkeys(Ns)]
        J+=ref+[("M",p,k,D,(k*MCLK+D)/p,0,4.) for p,k in T+[(17,7),(19,14)] for D in (250,-250)]
        J+=[("F",1,round(f/FS),130,round(f/FS)*FS+130,0,8.) for f in (5.36e6,7.09e6,14.2e6,18.1e6,21.2e6)]
        J+=[("fine",p,q,D,(q*REF+D)/p,0,8.) for p,q in T for D in (-60,60)]
    return J+ref
if __name__=="__main__":
    from qmx import QMX
    J=jobs(); print(time.ctime(),len(J),"dwells, about %.0f s"%sum(j[6]+.25 for j in J),flush=True); M=[];Z=[];rej=0;t0=time.time(); K={k:i for i,k in enumerate("T N M F fine".split())}
    with QMX() as q:
        for i,(kd,p,k,D,lo,N,s) in enumerate(J):
            try:
                r=q.tune(round(lo+12000)); r=q.set_pl(*abc(lo,N or r[1])); z=q.grab(int(s*48000),.15); r2=q.pll()
                if r2!=r: raise RuntimeError("registers changed")
            except RuntimeError as e: rej+=1; print("rejected",kd,p,k,D,N,str(e)[:110],flush=True); continue
            M.append((K[kd],p,k,D,time.time(),*r)); Z.append(z)
            if i%100==0: print(i,"%.0f s"%(time.time()-t0),"flags",q.flags,flush=True)
        fl=q.flags
    np.savez(f"data/work/scopes_{sys.argv[1]}.npz",meta=np.array(M,float),len=np.array([len(z) for z in Z]),iq=np.concatenate(Z)); print("SCOPEDONE",len(M),"rejected",rej,"flags",fl,flush=True)
def load(name):
    d=np.load(f"data/work/scopes_{name}.npz"); e=np.cumsum(d["len"]); iq=d["iq"]; return d["meta"],[iq[b-n:b] for b,n in zip(e,d["len"])]
