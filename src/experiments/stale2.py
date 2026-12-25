"""Hypothesis: after PL with divider N1, a normal tune programs VCO for the default N0 but leaves divider N1 -> LO = VCO/N1."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from qmx import *
from plexp import setpl, frac
from model import PWM, amp
with QMX() as q:
    for N1 in (118,122,130 if 0 else 114,90):
        for off in (0,3000,-4000):
            D=7100300+off; q.tune(14100000); r0=q.tune(D); N0=r0[1]
            setpl(q,N1,frac(r0[0]+20,N1)); r=q.tune(D+100); z=q.grab(24576,.15)[:12288]
            true=r[0]*N0/N1; k=round(true/PWM); f=k*PWM-true; g=61*PWM-r[0]
            c=np.median(amp(z,f+np.array([-333,-211,177,291,407]))); print(f"N1={N1} PL reports LO {r[0]:.1f}; if stale LO {true:.1f}: harmonic {k} at {f:8.0f} Hz -> {amp(z,f)[0]:.1f} dBFS (nearby noise {c:.1f}); at reported LO expected {g:.0f} Hz -> {amp(z,g)[0]:.1f}")
    q.tune(14100000)
