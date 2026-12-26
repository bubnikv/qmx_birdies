"""Is CLK1 exactly 90 degrees from CLK0 for N=4k and N=4k+2? The supply lines enter like radio signals; their image shows the I/Q error. Receive only."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from fractions import Fraction
from qmx import QMX
FS=48007.484; F1=168e6/1444
def amp(z,f):
    n=len(z); w=np.hanning(n); t=np.arange(n)/FS; return np.sum((z-z.mean())*w*np.exp(-2j*np.pi*f*t))/w.sum()
db=lambda x:20*np.log10(abs(x)+1e-12); rng=np.random.default_rng(1); rows=[]; LONG=len(sys.argv)>1; SEC=12 if LONG else 5   # any argument: long version, more offsets
J=[(n,off,N) for n,Ns in ((45,(104,112,120,106,114,122)),(62,(80,92,100,82,90,98)),(87,(60,72,80,58,70,82))) for off in ((9130,-7270,5310,-11890,14730,-16410,18270,-4630) if LONG else (9130,-7270)) for N in Ns]
with QMX() as q:
    for i in rng.permutation(len(J)):
        n,off,N=J[i]; dial=round(n*F1-off)+12000; q.tune(dial); x=Fraction((dial-12000)*N,25000000).limit_denominator(1048575); a=int(x); p=q.set_pl(N,a,(x-a).numerator,(x-a).denominator); z=q.grab(SEC*48000,.6)
        f=n*F1-p[0]; s=np.arange(-1.,1.01,.05); A=[amp(z,f+d) for d in s]; k=int(np.argmax(np.abs(A))); f+=s[k]; m=amp(z,-f); c=np.median([abs(amp(z,-f+d)) for d in np.r_[-30:-5:3,6:31:3]]); rows.append((n,off,N%4,N,db(A[k]),db(m)-db(A[k]),db(c)-db(A[k])))
        if q.ask("TQ")!="TQ0": raise SystemExit("unexpected TQ state")
    print("flags",q.flags)
print("line MHz | line side Hz | class: N, line dBFS, image dB below line (noise dB below line)")
for r in sorted(rows): print(f"{r[0]*F1/1e6:.4f} | {r[1]:+d} | {'4k  ' if r[2]==0 else '4k+2'} N={r[3]:3d} {r[4]:7.1f} image {r[5]:6.1f} (noise {r[6]:6.1f}); half a VCO period would give {20*np.log10(np.tan(np.pi/r[3]/2)):.0f}")
