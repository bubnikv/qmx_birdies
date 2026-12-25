"""PA3FWM: phase steps of 1/256 VCO period. Residual fraction 256*b/c mod 1 = r -> sawtooth at r*25 MHz, first sideband on the LO = LO/(256*VCO). No free parameter.
Test signal: a birdie at LO harmonic p, which magnifies LO phase errors p times."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from hypan import *
K,M,Z=load("carrier")
for k,m,z in zip(K,M,Z):
    p,q,mm,_=k; lo,N,a,b,c=m; z=z-z.mean(); r=(256*b/c)%1; fs=min(r,1-r)*REF; D=p*lo-q*REF; s=1 if A(z,D)>A(z,-D) else -1; car=A(z,s*D)[0]; f=np.array([s*D+fs,s*D-fs]); ok=abs(f)<23000
    c0=np.sqrt(np.mean(A(z,np.concatenate([f[ok]+o for o in(-211,-131,-73,57,119,241)]))**2)); v=A(z,f[ok]); th=lo/(256*N*lo)*1.0
    print(f"LO {lo/1e6:.4f} VCO {N*lo/1e6:.0f} p={p} m={mm}: predicted at +-{fs:.0f} Hz, {20*np.log10(lo/(256*N*lo)):.1f} dBc on the LO -> {20*np.log10(p*lo/(256*N*lo)*car):.0f} dBFS; measured",np.round(db(v)),f"beside {db(c0):.0f}")
print("dials, 25 MHz family up to p=1200 (LO rounding +-6 Hz):")
for n,d,o,au in(("7059.54",7059540,(650,700),(550,800)),("7061.0",7061000,(650,700),(550,800)),("18115.0",18115000,(650,700),(550,800))):
    for off in o:
        H=[]
        for p in range(1,1201):
            for e in range(-6,1):
                x=p*(d-off-12000+e)-round(p*(d-off-12000+e)/REF)*REF
                if au[0]<abs(x)-12000<au[1]: H.append((p,e))
        print(n,off,"p (LO error Hz):",H[:12])
K,M,Z=load("dials")
print("unlabelled peaks seen:")
for k,m,z in zip(K,M,Z):
    if k[0] in(7061000,18115000):
        n=len(z); S=abs(np.fft.fft((z-z.mean())*win(n))); fr=np.fft.fftfreq(n,1/FS); i=np.where((abs(fr)>9000)&(abs(fr)<16000)&(S>np.roll(S,1))&(S>np.roll(S,-1)))[0]; i=i[np.argsort(-S[i])][:3]; p=np.arange(1,1201); D=p*m[0]-np.round(p*m[0]/REF)*REF
        print(k,f"LO {m[0]:.2f}",[(round(fr[j]),round(db(S[j])),[int(x) for x in p[abs(abs(D)-abs(fr[j]))<3]][:3]) for j in i])
