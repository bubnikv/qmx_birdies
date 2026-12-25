"""Does a PL divider change leave I/Q phasing wrong after normal tuning resumes? 40m harmonic k=61."""
import numpy as np, time
from qmx import *
from plexp import setpl, frac
from model import PWM, amp
F=61*PWM; D=7100300
with QMX() as q:
    def m(t):
        r=q.pll(); z=q.grab(12288,.15); f=F-r[0]; a=amp(z,np.array([f,-f])); print(f"{t:44s} N{r[1]:3d} direct {a[0]:6.1f} image {a[1]:6.1f}")
    q.tune(D); m("start, firmware tuning")
    for N in (118,90,84):
        q.tune(D); r=q.pll(); setpl(q,N,frac(r[0]+20,N)); m(f"PL N={N}")
        q.tune(D+10); m("  then tune +10 Hz"); q.tune(D+1000); m("  then tune +1 kHz"); time.sleep(.5); m("  same, 0.7 s later")
        q.tune(14100000); q.tune(D); m("  after 20m and back")
        q.tune(D); setpl(q,126,frac(q.pll()[0]+20,126)); m("  PL back to N=126"); q.tune(D+10); m("  then tune +10 Hz")
        q.cmd("Q91"); q.cmd("MU"); time.sleep(.6); q.cmd("Q91"); q.tune(D); m("  MU; (reload config)")
