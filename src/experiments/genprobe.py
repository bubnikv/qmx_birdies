"""First look at the built-in signal generator (CAT C2, synthesizer output CLK2, 100 kohm to the antenna node). Receive only.
 python src/experiments/genprobe.py"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time, numpy as np
from qmx import QMX
FS=48007.484
def level(z,f):
    n=len(z); w=np.hanning(n); t=np.arange(n)/FS; return 20*np.log10(abs(np.sum((z-z.mean())*w*np.exp(-2j*np.pi*f*t)))/w.sum()+1e-12)
with QMX() as q:
    c0=q.ask("C2"); print("C2 before:",repr(c0),"TQ:",q.ask("TQ"),flush=True)
    try:
        for dial in (7112000,14212000,21212000):
            q.cmd("C20"); time.sleep(.2); r=q.tune(dial); z0=q.grab(48000,.6); g=round(r[0])+3000
            q.cmd(f"C2{g}"); time.sleep(.3); a=q.ask("C2"); p=q.pll(); z=q.grab(48000,.6); fo=g-p[0]
            q.cmd("C20"); time.sleep(.3); o=q.ask("C2"); z1=q.grab(48000,.6)
            print(f"{dial}: LO {r[0]:.1f} -> {p[0]:.1f} with generator, asked {g}, C2 says {a!r}, after off {o!r}; at +{fo:.0f} Hz: off {level(z0,fo):.1f}, on {level(z,fo):.1f}, off again {level(z1,fo):.1f} dBFS; image on {level(z,-fo):.1f}; peak {abs(z).max():.4f}; TQ {q.ask('TQ')}",flush=True)
    finally:
        q.cmd("C2"+(c0[2:] if c0.startswith("C2") and c0[2:].isdigit() else "0")); time.sleep(.2); print("C2 left at",q.ask("C2"),flush=True)
