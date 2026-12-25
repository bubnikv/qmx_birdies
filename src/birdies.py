"""QMX birdie predictor and clean-LO planner.

  python birdies.py predict 14074000            lines in the 48 kHz window with the firmware's LO (approx)
  python birdies.py plan 14074000 [halfspan]    best LO near dial-12k; prints the PL command and dial to use
Before the next normal tune send PL with the ORIGINAL divider (or change band): firmware 1_04_007 does not
rewrite the output divider, so the radio would otherwise sit on LO = VCO/N_old (qmx.QMX.tune does this).
Baseband f: LO at 0, dial at +12000.  RF of a line on the display = LO + f.
"""
import csv, os, sys, numpy as np
from functools import lru_cache
from model import *
from residual import lines
NDIV={"60m":126,"40m":126,"30m":84,"20m":64,"17m":32,"15m":28}      # read back with PL; on fw 1_04_007
EDGE={"60m":(5.2,5.5),"40m":(6.9,7.4),"30m":(10.0,10.25),"20m":(13.9,14.45),"17m":(18,18.25),"15m":(20.9,21.55)}
def band(hz): return next((b for b,(a,z) in EDGE.items() if a<=hz/1e6<=z),None)
@lru_cache(None)
def levels(b):
    fn=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"data",f"birdie_levels_{b}.csv")
    T={}
    if os.path.exists(fn):
        for r in csv.DictReader(open(fn)): T[(r["family"],int(r["p"]),int(r["i"]),int(r["j"]))]=float(r["max_dBFS"])
    t=np.array(sorted((k[1],v) for k,v in T.items() if k[0]=="T")) if T else np.array([[7,-77],[28,-65],[60,-78],[120,-100],[300,-108]])
    return T,t
def level(b,fam,p,i,j):
    """dBFS: measured if this source was seen in the sweep, else a family estimate"""
    T,t=levels(b); v=T.get((fam,p,i,j))
    if v is not None: return v
    if fam=="T": return float(np.interp(p,t[:,0],t[:,1])) if len(t) else -100.
    if fam=="M": return -95. if p<30 else -108.
    if fam=="A": return float(np.interp(p,t[:,0],t[:,1]))-(32 if abs(j)==1 else 42 if abs(j)<=3 else 50) if len(t) else -115.
    return -114.
def predict(lo,floor=-112.,guard=300.):
    b=band(lo+12e3); out=[]
    for f,fam,p,i,j in lines(lo):
        if fam in "SUL" and (f>0)!=((p%4==1)==(p*lo-{"S":PWM,"U":TIM,"L":FS}[fam]*j<0)): continue   # one-sided: direct pickup
        a=level(b,fam,int(p),int(i),int(j)); fw=float(wrap(f))
        if a>floor and abs(fw)>guard: out.append((a,fw,fam,int(p),int(i),int(j)))
    return sorted(out,reverse=True)
def clean_los(lo,half,Dmax=940):
    """25M*A/D with D=N*c small: all p*LO-q*25M products are 0 or >= 25M/D (> ADC passband)"""
    S={}
    for N in range(6,127,2):
        if not 600e6<=lo*N<=900e6: continue
        for c in range(1,Dmax//N+1):
            D=N*c
            for A in range(int(np.ceil((lo-half)/REF*D)),int((lo+half)/REF*D)+1):
                f=REF*A/D
                if f not in S or c<S[f][3]: S[f]=(N,A//c,A%c,c)
    return S
def plan(dial,half=6000.,b=None):
    lo=dial-12e3; b=b or band(dial); best=[]
    for f,(N,a,num,c) in clean_los(lo,half).items():
        L=[x for x in predict(f) if x[2]!="T"]        # T is out of band by construction
        s=10*np.log10(sum(10**(x[0]/10) for x in L)+1e-13); best.append((s,abs(f-lo),f,N,a,num,c,len(L)))
    best.sort(key=lambda t:(round(t[0]),t[1]))
    L=predict(lo-.7); s=10*np.log10(sum(10**(x[0]/10) for x in L)+1e-13)      # firmware's own LO: keep it unless clearly beaten
    if not best or s<=best[0][0]+3: best.insert(0,(s,0.,lo,0,0,0,0,len(L)))
    return best
if __name__=="__main__":
    d=float(sys.argv[2])
    if sys.argv[1]=="predict":
        for a,f,fam,p,i,j in predict(d-12000.7): print(f"{f:9.0f} Hz  {a:6.1f} dBFS  {fam} p={p} i={i} j={j}  slope {p}")
    else:
        for s,o,f,N,a,num,c,n in plan(d,float(sys.argv[3]) if len(sys.argv)>3 else 6000.)[:5]:
            if not N: print(f"firmware LO is already as good: residual {s:.0f} dBFS in {n} lines, no PL needed"); continue
            print(f"LO {f:.3f} ({f-d+12000:+.0f} Hz) residual {s:.0f} dBFS in {n} lines: dial {round(f+12000)}; PL{N}|{a}|{num}|{c or 1};")
