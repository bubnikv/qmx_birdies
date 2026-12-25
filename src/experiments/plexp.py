"""PL experiments: (A) integer vs fractional feedback at the same LO -> DC skirt; (B) divider choice vs birdie level at bad spots."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time, numpy as np
from fractions import Fraction as Fr
from qmx import *
def setpl(q,N,x):
    a=int(x); fr=x-a; b,c=(fr.numerator,fr.denominator) if fr else (0,1)
    r=q.set_pl(N,a,b,c)
    return r, int(r[1])==N and abs(r[0]-25e6*float(x)/N)<.01
def frac(lo,N,c=1048573): return Fr(int(round(lo*N/25e6*c)),c)
if __name__=="__main__":
    M=[];IQ=[];T=[]
    with QMX() as q:
        for b,A,Ns in (("20m",Fr(9,16),(64,48,56,42)),("40m",Fr(2,7),(126,84,98)),("15m",Fr(6,7),(28,42,36)),("30m",Fr(17,42),(84,))):
            lo=float(A)*25e6
            for N in Ns:
                for kind,x in (("exact",A*N),("+3Hz",frac(lo+3,N)),("+400Hz",frac(lo+400,N))):
                    q.tune(round(lo+12000)); r,ok=setpl(q,N,x); IQ.append(q.grab(48000,.5)); M.append((*r,ok)); T.append(("A",b,kind))
        for b,lo,Ns in (("20m",14286400.,(64,62,60,56,52,48,46,44,42)),("17m",18056200.,(32,34,36,38,40,42,44,46,48)),("40m",7143400.,(126,120,112,104,98,92,86))):
            for N in Ns:
                q.tune(round(lo+12000)); r,ok=setpl(q,N,frac(lo,N)); IQ.append(q.grab(48000,.2)); M.append((*r,ok)); T.append(("B",b,f"N{N}"))
        print("xruns",q.flags)
    np.savez("data/work/plexp.npz",meta=np.array(M,float),iq=np.array(IQ),tag=np.array(T))
    print(len(M),"settings; rejected:",[t for t,m in zip(T,M) if not m[-1]])
