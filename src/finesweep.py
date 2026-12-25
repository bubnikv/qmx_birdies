"""Fine sweeps (10 Hz steps over 4 kHz) through bad spots for spectrograms, then the first-visit check (band change, then a strong comb)."""
import time, numpy as np
from qmx import QMX
from model import REF
S={"40m":7154900,"20m":14297700,"15m":21440600,"ft8":14074400,"17m":18137000}
if __name__=="__main__":
    with QMX() as q:
        for n,c in S.items():
            t=time.time(); M=[];Z=[]
            for d in range(c-2000,c+2001,10): r=q.tune(d); Z.append(q.grab(8192,.13)); M.append((d,*r))
            np.savez(f"data/work/fine_{n}.npz",meta=np.array(M,float),iq=np.array(Z)); print(n,len(M),f"{time.time()-t:.0f}s flags {q.flags}",flush=True)
        M=[];Z=[]
        for rep in range(4):
            for other,(p,k) in ((21094600,(7,2)),(7100000,(7,4))):
                q.tune(other); time.sleep(2); t=time.time(); r=q.tune(round((k*REF+2600)/p+12000.7)); z=q.grab(int(5*48000),.02); M.append((p,k,time.time()-t,*r)); Z.append(z)
        np.savez("data/work/firstvisit.npz",meta=np.array(M,float),iq=np.array(Z)); print("FINEDONE flags",q.flags,flush=True)
