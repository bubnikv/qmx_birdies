"""Level of a strong line at its folded position vs true offset, 5 s dwells."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np, zipfile
from model import *
n=np.arange(240000); w=sum(c*np.cos(2*np.pi*k*n/240000) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w/=w.sum()
for b in ("20m","15m"):
    d=np.load(f"data/work/foldscan_{b}.npz"); M=d["meta"]; Z=d["iq"]; o=[]
    for m,z in zip(M,Z):
        D=m[0]*m[3]-m[1]*REF; zw=(z-z.mean())*w; e=lambda f: abs(np.sum(zw*np.exp(-2j*np.pi*wrap(f)/FS*n)))**2
        a=max(e(D),e(-D)); c=np.median([e(s*D+x) for s in (1,-1) for x in (-13.7,-7.9,8.3,14.9)]); o.append((D/1e3,10*np.log10(a),10*np.log10(c)))
    o.sort(key=lambda t:abs(t[0])); ref=max(x[1] for x in o)
    print(b,"strongest side; ref %.1f dBFS"%ref); print("  "+"  ".join(f"{x[0]:+.1f}k:{x[1]-ref:.0f}{'' if x[1]>x[2]+12 else '(noise)'}" for x in o))
