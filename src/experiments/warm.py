"""Warm-up / power-cycle recorder: the same 25 MHz combs on 20, 17 and 15m again and again (D=+1100, registers checked).
 python warm.py rec <minutes>   continuous for 6 min, then one round per minute -> data/work/warm.npz (saved every 5 rounds)
Compare with the dummy-load recording made before the power cycle (data/work/state_dummy2.npz)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, time, numpy as np
from curves import combs
from collect import BANDS
if __name__=="__main__":
    from qmx import QMX
    d=np.load("data/work/state_dummy2.npz"); m=d["meta"]; B=list(BANDS); P={}
    for i in np.where(m[:,1]==0)[0]:
        b=B[int(m[i,0])]
        if b in("20m","17m","15m"): P.setdefault(b,[]).append((20*np.log10(np.sqrt(np.mean(abs(d["iq"][i]-d["iq"][i].mean())**2))),int(m[i,2]),int(m[i,3])))
    J=[(b,p,q) for b in P for _,p,q in sorted(P[b],reverse=True)[:5]]; print(time.ctime(),"set",J,flush=True)
    M=[];Z=[];t0=time.time();rd=0
    with QMX() as q:
        print("state on opening:",[q.ask(c) for c in ("FA","FB","FR","MD","Q9","TQ")],flush=True)
        while time.time()-t0<float(sys.argv[2])*60:
            t1=time.time()
            for b,p,k in J:
                r=q.tune(round(k*25e6/p+1100/p+12000.7)); z=q.grab(24000,.13)
                if q.pll()==r: M.append((B.index(b),0,p,k,1100.,time.time(),*r)); Z.append(z.astype(np.complex64))
            rd+=1
            if rd==1 or rd%5==0: np.savez("data/work/warm.npz",meta=np.array(M,float),iq=np.array(Z)); print(rd,"rounds %.0f s flags %s"%(time.time()-t0,q.flags),flush=True)
            if time.time()-t0>360: time.sleep(max(0,60-(time.time()-t1)))
    np.savez("data/work/warm.npz",meta=np.array(M,float),iq=np.array(Z)); print("WARMDONE",rd,flush=True)
