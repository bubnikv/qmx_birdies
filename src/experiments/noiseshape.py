"""Shape of the noise bands. Data noise: same width for every k. Clock jitter: pedestal that widens and gains on the carrier as k grows.
Fine spectra: each 1 kHz-step sweep recording gives noise density at source offset p*LO -+ f - k*MCLK."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from scipy.optimize import curve_fit
from noiseband_lib import floors
from model import *
MCLK=4*FMOD
L=lambda x,a,x0,w,c:c+a/(1+((x-x0)/w)**2); G=lambda x,a,x0,w,c:c+a*np.exp(-np.log(2)*((x-x0)/w)**2)
print("band p k | centre kHz | half width at half height, source kHz (Gauss, Lorentz fit; rms misfit) | peak dB")
W=[]
for b,p,k in (("20m",7,4),("15m",7,6),("40m",17,5),("20m",19,11),("15m",15,13),("60m",59,13),("40m",45,13),("20m",31,18),("17m",19,14),("60m",46,10)):
    lo,f=floors(b); g=f.mean(1); y=10**((g-np.percentile(g,25))/10)-1; x=(p*lo-k*MCLK)/1e3; s=abs(x)<350
    if s.sum()<15: print(b,p,k,"too few"); continue
    r=[]
    for F in (G,L):
        try: q,_=curve_fit(F,x[s],y[s],p0=(max(y[s]),0,60,0),maxfev=9000); r.append((abs(q[2]),q[1],q[0],np.std(y[s]-F(x[s],*q))))
        except Exception as e: r.append((np.nan,)*4)
    print(f"{b} p={p} k={k:2d} | {r[0][1]:+6.1f} | {r[0][0]:6.1f} ({r[0][3]:.3f})  {r[1][0]:6.1f} ({r[1][3]:.3f}) | +{10*np.log10(1+r[0][2]):.1f}"); W.append((k,r[0][0]))
    if b in("20m","15m") and p in(7,19,15): # carrier strength in the same recordings
        d=np.load(f"data/work/sweep_{b}.npz"); m=d["meta"]; D=p*m[:,1]-k*MCLK; c=[]
        for i in np.where((abs(D)>1000)&(abs(D)<20000))[0]: c.append(max(amp(d["iq"][i],D[i])[0],amp(d["iq"][i],-D[i])[0]))
        base=10**(np.percentile(g,25)/10); ped=10*np.log10(r[0][2]*base*r[0][0]*1e3*2*1.064)
        print(f"      carrier {np.median(c):.0f} dBFS (n={len(c)}), noise pedestal total {ped:.0f} dBFS -> pedestal/carrier {ped-np.median(c):+.0f} dB")
