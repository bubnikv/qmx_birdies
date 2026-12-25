"""Firmware LO vs planned clean LO at random dials (seeded before measuring) + known bad spots."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time, numpy as np
from qmx import *
from collect import BANDS
from birdies import plan
NS=12288
if __name__=="__main__":
    rng=np.random.default_rng(77); D=[]
    for b,(a,z) in BANDS.items(): D+=[(b,float(round(x))) for x in rng.uniform(a+5e3,z-5e3,9)]
    D+=[("20m",14074000.),("20m",14298000.),("40m",7074000.),("40m",7155500.),("15m",21074000.),("17m",18100000.),("30m",10136000.),("60m",5357000.)]
    P=[plan(d,5000.)[0] for b,d in D]; M=[];IQ=[]
    with QMX() as q:
        for (b,d),pl in zip(D,P):
            r=q.tune(d); IQ.append(q.grab(NS,.13)); M.append((d,0,*r))
            s,o,f,N,a,num,c,n=pl; q.tune(round(f+12000)); r=q.set_pl(N,a,num,c or 1); ok=abs(r[0]-f)<.01 and int(r[1])==N
            if not ok: print("PL rejected",b,d,pl,r)
            IQ.append(q.grab(NS,.13)); M.append((d,1 if ok else -1,*r))
        print("xruns",q.flags)
    np.savez("data/work/validate.npz",meta=np.array(M,float),iq=np.array(IQ),bands=np.array([b for b,_ in D]))
