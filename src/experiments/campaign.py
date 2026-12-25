"""Slow amplitude/phase campaign: TCXO combs at 24 rational spots x 4 offsets, and S/M/A spots; 3 interleaved passes."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, time, numpy as np
from qmx import *
COMB={"60m":((14,3),(19,4),(23,5),(37,8)),"40m":((7,2),(25,7),(31,9),(32,9),(39,11)),"30m":((42,17),(37,15),(52,21)),
      "20m":((7,4),(16,9),(23,13),(25,14),(30,17)),"17m":((18,13),(29,21),(40,29)),"15m":((7,6),(13,11),(19,16),(20,17))}
OFF=(1310.,-1310.,2470.,4110.)
SPOT=[("S46",5357000),("S61",7100300),("S62",7220000),("S87",10130300),("S121",14082000),("S156",18155000),("S182",21182000),("M19",14235000),("M21",14051000),("A4",14043000),("M19b",18124000)]
if __name__=="__main__":
    with QMX() as q:
        for ps in range(3):
            t0=time.time(); M=[];Z=[];T=[];x=q.flags
            for b,L in COMB.items():
                for p0,q0 in L:
                    for o in OFF:
                        r=q.tune(round(q0*25e6/p0+o/p0+12000.7)); Z.append(q.grab(72000,.25)); M.append((p0,q0,o,time.time(),*r)); T.append(b)
            np.savez(f"data/work/comb_pass{ps}.npz",meta=np.array(M,float),band=np.array(T),iq=np.array(Z))
            M=[];Z=[]
            for n,d in SPOT: r=q.tune(d); Z.append(q.grab(240000,.4)); M.append((d,time.time(),*r))
            np.savez(f"data/work/spot_pass{ps}.npz",meta=np.array(M,float),name=np.array([s[0] for s in SPOT]),iq=np.array(Z))
            print(f"pass {ps} {time.time()-t0:.0f}s xruns {q.flags-x}",flush=True)
    print("DONE",flush=True)
