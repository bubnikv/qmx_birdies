"""Radio check of the retuning grid: every grid dial, plus random centres (seeded) with their assigned grid dial. Receive only."""
import csv, sys, numpy as np, ctypes
from qmx import *
from gridopt import RANGE, G, W, energy, optimise
from model import FS as FT, PWM
NS=24000
def grid(b): return np.array([float(r["centre_Hz"]) for r in csv.DictReader(open(f"data/quiet_dials_{b}.csv"))]),np.array([float(r["pred_total_dBFS"]) for r in csv.DictReader(open(f"data/quiet_dials_{b}.csv"))])
def report(b,g,c,E,C,flags):
    best=np.array([min((c[i],E[np.argmin(abs(E[:,1]-g[i])),7]) for i in np.where(abs(g-x)<=1005.5)[0])[1] for x in C[:,1]])
    d=C[:,7]-best; print(f"{b}: grid {len(E)} dials measured total median {np.median(E[:,7]):.0f}, 90% {np.quantile(E[:,7],.9):.0f}, worst {E[:,7].max():.0f}; random centres {len(C)}: median {np.median(C[:,7]):.0f}, 90% {np.quantile(C[:,7],.9):.0f}, worst {C[:,7].max():.0f} -> after retuning median {np.median(best):.0f}, 90% {np.quantile(best,.9):.0f}, worst {best.max():.0f}; better by >3 dB {np.sum(d>3)}, worse by >3 dB {np.sum(d<-3)}; audio flags {flags}",flush=True)
if __name__=="__main__":
    if sys.argv[1:2]==["saved"]:
        for b in sys.argv[2:]: R=np.load(f"data/work/gridlive_{b}.npz")["R"]; report(b,*grid(b),R[R[:,0]==0],R[R[:,0]==1],"n/a")
        sys.exit()
    t=np.arange(NS); w=sum(c*np.cos(2*np.pi*k*t/NS) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w=(w/w.sum()).astype(np.float32); f=np.fft.fftshift(np.fft.fftfreq(NS,1/FT)); use=(abs(f)>G)&(abs(f)<W)
    for x in [m*PWM/42 for m in (2,3,5,7,8)]+[1500.234*k for k in range(1,13)]+[999.99*k for k in range(1,5)]: use&=abs(abs(f)-x)>12
    rng=np.random.default_rng(2025)
    with QMX() as q:
        for b in (sys.argv[1:] or RANGE):
            g,c=grid(b); a,z=RANGE[b]; u=np.sort(rng.uniform(a,z,len(g)//3)); R=[]
            q.tune(round(g[0]+12000)); q.grab(NS,1.)
            for kind,L in sorted([(0,x) for x in g]+[(1,x) for x in u],key=lambda t:t[1]):
                r=q.tune(round(L+12000)); e,x=energy(q.grab(NS,.15),w,use); R.append((kind,L,*r,e,x))
            R=np.array(R); np.savez(f"data/work/gridlive_{b}.npz",R=R); E=R[R[:,0]==0]; C=R[R[:,0]==1]
            report(b,g,c,E,C,q.flags)
    print("GRIDDONE",flush=True)
