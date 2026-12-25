"""Test: do lines beyond +-fs/2 fold back into the passband (analog + digital filter too weak)?  And does folding change tuning speed?"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import glob, sys, numpy as np
from model import *
from residual import lines
def win(n): t=np.arange(n); w=sum(c*np.cos(2*np.pi*k*t/n) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); return w/w.sum()
def pw(zw,f): return abs(np.sum(zw*np.exp(-2j*np.pi*f/FS*np.arange(len(zw)))))**2
EDGE=((22,24),(24,24.6),(24.6,25.4),(25.4,26.3),(26.3,30),(30,40),(40,60),(60,100),(100,500))
W={}
for fn in sorted(glob.glob("data/work/comb_pass*.npz"))+sorted(glob.glob("data/work/curve_[1-6]*.npz")):
    d=np.load(fn); cv="curve" in fn
    for i,(m,z) in enumerate(zip(d['meta'],d['iq'])): b=fn[-7:-4] if cv else str(d['band'][i]); W.setdefault((b,int(m[0]),int(m[1])),[]).append((m[4],z-z.mean()))
B={e:[] for e in EDGE}
BND=sys.argv[1]
for (b,p0,q0),v in W.items():
    if b!=BND: continue
    inb={}; out=[]
    for lo,z in v:
        zw=z*win(len(z)); D=p0*lo-q0*REF; nf=np.median([pw(zw,f) for f in (5333.,-7411.,9127.,-12953.,17219.)])
        occ=np.array([x[0] for x in lines(lo) if x[1] in "TAMSU"]); occ=wrap(occ[abs(occ)<26300])
        for k in range(1,25):
            f=k*D
            if abs(f)<20e3: inb.setdefault(k,[]).append((pw(zw,f)+pw(zw,-f))/2)
            elif abs(f)>22e3 and abs(f)<5e5:
                s=[wrap(f),wrap(-f)]
                if abs(f)>26300 and min(np.min(abs(occ-x)) for x in s)<40: continue      # another known line sits there
                if min(abs(abs(s[0])%500.077-c) for c in (0,500.077))<25 or abs(s[0])<1200: continue
                c=np.mean([pw(zw,x+o) for x in s for o in (-37.,41.)]); out.append((k,abs(f)/1e3,(pw(zw,s[0])+pw(zw,s[1]))/2,c))
    for k,f,a,c in out:
        if k in inb and np.median(inb[k])>1e-9:           # in-band parent stronger than -90 dBFS
            for e in EDGE:
                if e[0]<=f<e[1]: B[e].append((np.median(inb[k]),a,c))
np.save(f"data/work/nyq_{BND}.npy",np.array([(e[0],e[1],*x) for e,v in B.items() for x in v]).reshape(-1,5))
