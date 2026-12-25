"""True audio sample rate relative to the 25 MHz TCXO, measured from TCXO-comb lines, and which STM32F446 PLL settings give it."""
import glob, numpy as np
from math import gcd
REF=25e6; N=72000; n=np.arange(N); w=np.hanning(N)
E=[]
for fn in sorted(glob.glob("data/work/comb_pass*.npz")):
    d=np.load(fn)
    for m,z in zip(d['meta'],d['iq']):
        p,q,lo=m[0],m[1],m[4]; D=p*lo-q*REF; z=z-z.mean()
        for k in range(1,int(22500//abs(D))+1):
            for s in (1,-1):
                f0=s*k*D/48007.48; g=np.fft.fft(z*w*np.exp(-2j*np.pi*f0*n),4*N); a=abs(g); j=np.r_[np.arange(-40,41)]; i=j[np.argmax(a[j])]
                if abs(i)==40: continue
                y0,y1,y2=np.log(a[[i-1,i,i+1]]); nu=f0+(i+.5*(y0-y2)/(y0-2*y1+y2))/(4*N); snr=a[i]/np.median(a[2000:20000])
                if snr>300 and abs(k*D)>6000: E.append((s*k*D/nu,abs(k*D)*snr))
E=np.array(E); fs=np.average(E[:,0],weights=E[:,1]**2); sd=1.4826*np.median(abs(E[:,0]-np.median(E[:,0]))); se=sd/np.sqrt(len(E))
print(f"FS measured (25 MHz scale): {fs:.5f} Hz, median {np.median(E[:,0]):.5f}, scatter {sd:.5f}, n {len(E)}  => {(fs/48000-1)*1e6:+.3f} ppm; 25e6*117/(17*7*512) = {25e6*117/(17*7*512):.5f}")
# STM32F446 PLLI2S: VCOin=REF/M (1..2 MHz), VCO=VCOin*N 100..432, R 2..7; MCLK=VCO/R/(2*DIV+ODD) or straight; fs=MCLK/256 or /512
S={}
for M in range(12,26):
    for Nn in range(50,433):
        v=REF/M*Nn
        if not 100e6<=v<=432e6: continue
        for R in range(2,8):
            for dv in range(1,60):
                for os_ in (256,512):
                    x=v/R/dv/os_; 
                    if abs(x/48000-1)<400e-6: S.setdefault(round(x,6),[]).append((M,Nn,R,dv,os_))
c=sorted(S,key=lambda x:abs(x-48000)); print("closest achievable to 48000:",[(round(x,3),f"{(x/48000-1)*1e6:+.1f} ppm",S[x][0]) for x in c[:4]])
c=sorted(S,key=lambda x:abs(x-fs)); print("closest to the measured value:",[(round(x,4),f"{(x/fs-1)*1e6:+.3f} ppm",S[x][:3]) for x in c[:3]])
c=sorted({x for x,l in S.items() if any(t[0]==25 for t in l)},key=lambda x:abs(x-48000)); print("with M=25 (1 MHz) only:",[(round(x,3),f"{(x/48000-1)*1e6:+.1f} ppm") for x in c[:3]])
