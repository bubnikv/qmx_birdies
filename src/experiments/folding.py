"""TCXO family amplitude vs offset |p*LO-q*25M|, measured where it should alias, against noise."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np, sys
from model import *
for band in sys.argv[1:]:
    d=np.load(f"data/work/sweep_{band}.npz"); L=d['meta'][:,1]; iq=d['iq']; rng=np.random.default_rng(0); rows=[]
    for p in range(2,129):
        D=p*L-np.round(p*L/REF)*REF
        for i in np.where(abs(D)<150e3)[0]:
            for s in (1,-1):
                f=wrap(s*D[i])
                if abs(f)<800: continue
                a=amp(iq[i],np.array([f,f+97,f-97,f+151,f-151])); rows.append((p,abs(D[i]),s,a[0],np.median(a[1:]),L[i]))
    R=np.array(rows); np.save(f"data/work/fold_{band}.npy",R); e=R[:,3]-R[:,4]
    print(band,"offset bin kHz | n | hits>12dB | strongest dBFS (p)")
    for a,b in ((0,20),(20,23.5),(23.5,24.5),(24.5,26),(26,30),(30,48),(48,96),(96,150)):
        m=(R[:,1]>=a*1e3)&(R[:,1]<b*1e3); h=m&(e>12)
        if m.any():
            t=R[h][np.argsort(-R[h][:,3])][:3]
            print(f"  {a:5}-{b:<5} {m.sum():5d} {h.sum():4d} "+"  ".join(f"{x[3]:.1f}(p{x[0]:.0f},{x[1]/1e3:.1f}k)" for x in t))
    m=(R[:,1]<20e3); print("  amplitude by p:")
    for p in sorted(set(R[m][:,0])):
        r=R[m&(R[:,0]==p)]; x=r[:,3]; ee=r[:,3]-r[:,4]
        if ee.max()>12: print(f"   p={p:3.0f} q={round(p*r[0,5]/REF):3d} n={len(r):3d} max {x.max():6.1f} med {np.median(x):6.1f} dBFS  hit {np.mean(ee>12):.2f}")
