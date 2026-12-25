"""Does a birdie move in amplitude/phase just after a band change? 0.1 s steps, then C++ suppressor result."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import os, tempfile, numpy as np, subprocess
from suppress_free import *
d=np.load("data/work/firstvisit.npz"); M,Z=d["meta"],d["iq"]; T=os.path.join(tempfile.gettempdir(),"fv")
for m,z in zip(M,Z):
    p,k,dt,lo,N,a,b,c=m; f=p*lo-k*25e6; n=4800; w=np.hanning(n); w/=w.sum(); t=np.arange(len(z))/FS
    v=np.array([np.sum(z[i:i+n]*w*np.exp(-2j*np.pi*f*t[i:i+n])) for i in range(0,len(z)-n+1,n)]); r=v/v[-10:].mean()
    z.astype(np.complex64).tofile(T+".cf32"); subprocess.run([os.path.abspath("src/cpp/run_file.exe"),T+".cf32",T+"o.cf32",*[str(int(x)) for x in(N,a,b,c)],"10"],capture_output=True); o=np.fromfile(T+"o.cf32",np.complex64); s=Free(lo)
    print(f"p={p:.0f} LO {lo:.1f} f={f:.0f} {20*np.log10(abs(v[-1])):.0f} dBFS | amp dB",np.round(20*np.log10(abs(r[[0,1,2,3,5,10,20,40]])),2),"phase",np.round(np.degrees(np.angle(r[[0,1,2,3,5,10,20,40]])),1),"| residual .3-1.3, 3-5 s:",[round(float(score(z[int(i*FS):int(j*FS)],o[int(i*FS):int(j*FS)],s)[1]),1) for i,j in((.3,1.3),(3,4.95))])
