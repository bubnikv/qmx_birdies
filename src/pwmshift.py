"""Can the supply PWM divider (168 MHz/1444 now) always be chosen so that no strong supply harmonic falls in the +-24 kHz window?"""
import numpy as np
from gridopt import RANGE
div=np.arange(1380,1509); 
for P in ((1,),(1,3,5,7)):
    print("LO harmonics kept clear:",P)
    for b,(a,z) in RANGE.items():
        L=np.arange(a,z+1,500.); ok=np.ones((len(L),len(div)),bool)
        for p in P: x=p*L[:,None]; w=168e6/div; ok&=abs(x-np.round(x/w)*w)>24.5e3
        now=ok[:,list(div).index(1444)]; d=np.where(ok,abs(div-1444),999).min(1); print(f"  {b}: clear now {now.mean():.0%}, clear with a chosen divider {ok.any(1).mean():.0%}, largest change needed {d.max()} counts ({d.max()/1444:.1%})")
