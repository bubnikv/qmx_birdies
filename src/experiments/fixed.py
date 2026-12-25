"""Exact frequencies of the fixed baseband lines (mix down, decimate, fine DFT)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from model import *
F0=(1000,2000,3000.4,1500.23,6000.9,13850.42)
if len(sys.argv)>1:
    ps=int(sys.argv[1]); d=np.load(f"data/work/spot_pass{ps}.npz"); Z=d["iq"]; n=np.arange(240000); w=np.hanning(240000).astype(np.float32); m=np.arange(480)*500
    LO=[np.exp(-2j*np.pi*f/FS*n).astype(np.complex64) for f in F0]; g=np.arange(-10,10.001,.02); E=np.exp(-2j*np.pi*np.outer(g,m)/FS); R=[[] for _ in F0]
    for z in Z:
        zz=(z-z.mean())*w
        for i,l in enumerate(LO):
            for x in (zz*l,np.conj(zz)*l):
                X=abs(E@x.reshape(480,500).sum(1)); c=abs(g)<.4; j=int(np.argmax(np.where(c,X,0))); nb=np.median(X[abs(g)>3])
                if X[j]>8*nb and abs(g[j])<.37: a=np.log(X[j-1:j+2]); R[i].append(F0[i]+g[j]+.02*.5*(a[0]-a[2])/(a[0]-2*a[1]+a[2]))
    for f,o in zip(F0,R):
        if len(o)>2: print(f"{f:9.2f} pass {ps}: {np.median(o):.4f} +- {1.25*np.std(o)/np.sqrt(len(o)):.4f} Hz n {len(o)}")
else:
    u=np.load("data/work/usbcount.npy"); m=u[:,0]>u[0,0]+5; r=np.polyfit(u[m,0]-u[0,0],u[m,1],1)[0]; pc=FS/r; print(f"USB 1 ms frame rate predicted from sample counting: {1000*pc:.4f} Hz on the TCXO scale")
    f=13850.420; k=np.arange(1,400)
    for nm,c in (("PWM",PWM),("58333.33",TIM),("FMOD/2",FMOD/2),("fs/32",FS/32),("25 MHz",25e6),("PC 1 kHz",1000*pc)): print("  13850.42 from",nm,[int(i) for i in k[abs(abs(wrap(k*c))-f)<.02]],"(chance hits 0.7)")
    N=np.arange(400,65537)
    for c in (84e6,168e6): print("  timer",c/1e6,"MHz /n:",[(int(a),round(c/a,2)) for a in N[abs(abs(wrap(c/N))-f)<.02]],"(chance hits %.1f)"%(len(N)*.04/24000*1))
