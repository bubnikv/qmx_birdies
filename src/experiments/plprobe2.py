import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time
from qmx import QMX
with QMX() as q:
    for d in(10120000,7100000,21200000):
        for s in(0,50,-50,200,-200,400,-400,580,1000,-1000,2000,-2000,5000):
            r=q.tune(d); N,a,b,c=r[1:]; x=(r[0]+s)*N/25e6; C=999983; q.dirty=True; q.s.reset_input_buffer(); A=int(x); B=round((x-A)*C); q.cmd(f"PL{N}|{A}|{B}|{C}"); time.sleep(.1); g=q.pll(); print(d,"shift",s,"OK" if g[1:]==(N,A,B,C) else f"NO, shift is {g[0]-r[0]:.1f}",flush=True)
