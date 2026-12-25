"""Does skipping PLL settings help? Firmware's own setting vs the nearest setting with a denominator dividing 256 (no 1/256-VCO-period interpolation error).
A: dials where the firmware puts the interpolator sideband into the passband (taken from data/pll_settings_log.csv). Carrier: LO leakage at 0 Hz.
B: does the clean grid bring other spurs? A denominator of 256 repeats every 97.7 kHz; the p=7 birdie shows LO spurs that far away folded into the passband.
Receive only. A/B alternate. Every setting is read back (qmx.py)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, csv, time, numpy as np
from qmx import QMX
REF=25e6; FS=REF*117/(17*28*128)
CAR=((126,7,2,7.0e6,7.3e6),(64,7,4,14.0e6,14.35e6),(28,20,17,21.0e6,21.45e6),(28,13,11,21.0e6,21.45e6))
def setpl(q,N,a,b,c):
    """fw 1_04_007 ignores PL if it moves the LO more than about 500 Hz from the dial's own LO (plprobe2.py): put the dial there first"""
    r=q.tune(round(REF*(a+b/c)/N)+12001); assert r[1]==N
    time.sleep(.1); return q.set_pl(N,a,b,c)
def plan():
    seen={}; A=[]
    for r in csv.reader(open("data/pll_settings_log.csv")):
        if r[1]!="tune": continue
        d,N,a,b,c=int(r[2]),*map(int,r[4:8]); x=256*b/c; o=abs(x-round(x))*REF
        if 1500<o<21000 and d not in seen: seen[d]=1; A.append((N,o,d))
    byN={}
    for n,o,d in A: byN.setdefault(n,[]).append((n,o,d))
    A=[(*v[i],0) for v in byN.values() for i in sorted(set(np.linspace(0,len(v)-1,2).astype(int)))]
    # same thing on the other bands, made on purpose: denominator 999983, large like the firmware's, LO within 1 Hz of a clean one
    for N,o,d in((126,6300,7100000),(126,9100,7180000),(84,7700,10120000),(64,6700,14150000),(64,11300,14250000),(32,8300,18100000)):
        X=round((d-12000)*N*256/REF); X+=X%2==0; A.append((N,o,d,X))
    B=[]
    for N,p,q0,lo,hi in CAR:
        X=np.arange(np.ceil((lo-12000)*N*256/REF),(hi-12000)*N*256/REF).astype(int); D=REF*(p*X/N/256-q0); al=D-np.round(D/97656.25)*97656.25
        ok=X[(abs(al)>2000)&(abs(al)<21000)&(abs(D)>40000)&(abs(D)<1.5e6)&(X%2==1)]; ok=ok[np.argsort(abs(REF*(p*ok/N/256-q0)))][:4]; B+=[(N,int(x),p,q0) for x in ok]
    return A,B
if __name__=="__main__":
    A,B=plan(); print("A",A); print("B",B)
    if sys.argv[1:]!=["run"]: sys.exit()
    M=[];Z=[]
    with QMX() as q:
        for rep in range(3):
            for i,(N,o,d,X) in enumerate(A):
                r=q.tune(d)
                if X: assert r[1]==N; r=setpl(q,N,X//256,round((X%256+o/REF)/256*999983),999983)
                M.append((0,i,0,d,*r)); Z.append(q.grab(8*48000,.2)); X=round(r[0]*r[1]*256/REF); r=setpl(q,r[1],X//256,X%256,256); M.append((0,i,1,d,*r)); Z.append(q.grab(8*48000,.2))
        for rep in range(2):
            for i,(N,X,_,_) in enumerate(B):
                d=round(REF*X/256/N)+12001; r=q.tune(d); assert r[1]==N; M.append((1,i,0,d,*r)); Z.append(q.grab(8*48000,.2)); r=setpl(q,N,X//256,X%256,256); M.append((1,i,1,d,*r)); Z.append(q.grab(8*48000,.2))
        for i,(N,p,q0,lo,hi) in enumerate(CAR):
            d=round((q0*REF+5000)/p)+12001; M.append((2,i,0,d,*q.tune(d))); Z.append(q.grab(8*48000,.2))
        print("flags",q.flags)
    np.savez("data/work/cleangrid.npz",A=np.array(A,float),B=np.array(B),meta=np.array(M,float),iq=np.array(Z)); print("CLEANDONE",flush=True)
