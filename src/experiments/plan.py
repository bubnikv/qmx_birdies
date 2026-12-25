"""Worst distance from an arbitrary LO to a 'clean' LO = 25M*A/D, D=N*c<=Dmax, N even 6..126, VCO 600-900M."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from collect import BANDS
def clean(l0,l1,Dmax):
    out={}
    for N in range(6,127,2):
        for c in range(1,Dmax//N+1):
            D=N*c
            for A in range(int(l0/25e6*D),int(l1/25e6*D)+2):
                f=25e6*A/D
                if l0<=f<=l1 and 600e6<=f*N<=900e6: out.setdefault(round(f,3),(N,A,c))
    return out
if __name__=="__main__":
    for Dmax in (900,):
        for b,(a,z) in BANDS.items():
            C=clean(a-20e3,z+20e3,Dmax); f=np.array(sorted(C)); f=f[(f>a-14e3)&(f<z-10e3)]
            g=np.diff(f); print(b,Dmax,"clean LOs",len(f),"median gap %.0f max gap %.0f Hz"%(np.median(g),g.max()))
