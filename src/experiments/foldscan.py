"""Long-dwell folding scan: strongest TCXO lines placed 15..200 kHz from the LO; 5 s dwells, registers checked before/after."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from qmx import *
if __name__=="__main__":
    K=(15,20,22,23,23.7,24.4,24.8,25.2,25.6,26,26.4,27,28.3,30.1,33.3,37.1,42.7,51.3,60.9,71.3,86.7,107.3,137.9,176.3)
    with QMX() as q:
        for p,i,b in ((28,16,"20m"),(14,12,"15m")):
            M=[];Z=[]
            for s in (1,-1):
                for f in K:
                    if b=="15m" and s<0: continue      # stay on the N=26 side
                    r=q.tune(round((i*25e6+s*f*1e3)/p+12000.7)); z=q.grab(240000,.25); assert q.pll()==r; M.append((p,i,s*f*1e3,*r)); Z.append(z)
            np.savez(f"data/work/foldscan_{b}.npz",meta=np.array(M,float),iq=np.array(Z)); print(b,len(M),"flags",q.flags,flush=True)
