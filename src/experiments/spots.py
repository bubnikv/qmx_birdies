"""Direct (S,M) and alias (A) lines in 5 s dwells: level, repeatability, image, linewidth, slow AM/PM."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np, glob
from model import *
SRC={"S46":(1,46*PWM),"S61":(1,61*PWM),"S62":(1,62*PWM),"S87":(1,87*PWM),"S121":(1,121*PWM),"S156":(1,156*PWM),"S182":(1,182*PWM),"M19":(19,44*FMOD),"M21":(21,48*FMOD),"A4":(4,2*REF+FMOD),"M19b":(19,56*FMOD)}
N=240000; n=np.arange(N); w=np.blackman(N); w/=w.sum(); out={}
for fn in sorted(glob.glob("data/work/spot_pass*.npz")):
    d=np.load(fn)
    for nm,m,z in zip(d['name'],d['meta'],d['iq']):
        p,F=SRC[str(nm)]; f=p*m[2]-F; z=z-z.mean(); a=[np.sum(z*w*np.exp(-2j*np.pi*s*f/FS*n)) for s in (1,-1)]
        s=1 if abs(a[0])>abs(a[1]) else -1; y=z*np.exp(-2j*np.pi*s*f/FS*n); b=y[:N//4800*4800].reshape(-1,4800).mean(1)  # 0.1 s
        ph=np.unwrap(np.angle(b)); t=np.arange(len(b))*.1; c=np.polyfit(t,ph,1)
        sb=20*np.log10(max(abs(np.sum(z*w*np.exp(-2j*np.pi*(s*f+o)/FS*n))) for o in (500.08,-500.08,1000.16,-1000.16,1500.23,-1500.23))/max(abs(a[0]),abs(a[1])))
        out.setdefault(str(nm),[]).append((f,*(20*np.log10(abs(np.array(a)))),np.std(20*np.log10(abs(b))),c[0]/2/np.pi,np.degrees(np.std(ph-np.polyval(c,t))),sb,np.degrees(np.angle(a[0]*a[1]))))
for k,v in out.items():
    v=np.array(v); print(f"{k:5s} f {v[0,0]:8.1f}  +side {v[:,1].mean():6.1f} (sd {v[:,1].std():.2f})  -side {v[:,2].mean():6.1f} (sd {v[:,2].std():.2f})  AM in 5 s {v[:,3].mean():.2f} dB  freq err {v[:,4].mean()*1e3:+.0f} mHz  PM {v[:,5].mean():.1f} deg  500 Hz-comb sidebands {v[:,6].mean():.0f} dBc  psi {v[:,7].round(0)}")
