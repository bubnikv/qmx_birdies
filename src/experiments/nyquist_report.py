"""Test: do lines beyond +-fs/2 fold back into the passband (analog + digital filter too weak)?  And does folding change tuning speed?"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import glob, sys, numpy as np
from model import *
from residual import lines
def win(n): t=np.arange(n); w=sum(c*np.cos(2*np.pi*k*t/n) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); return w/w.sum()
def pw(zw,f): return abs(np.sum(zw*np.exp(-2j*np.pi*f/FS*np.arange(len(zw)))))**2
EDGE=((22,24),(24,24.6),(24.6,25.4),(25.4,26.3),(26.3,30),(30,40),(40,60),(60,100),(100,500))
B={(float(e[0]),float(e[1])):[] for e in EDGE}
for fn in glob.glob("data/work/nyq_*.npy"):
    for r in np.load(fn): B[r[0],r[1]].append(r[2:])
B={tuple(k):v for k,v in B.items()}
print("offset of the line from the LO -> level at its folded position, relative to the same line's own in-band level")
for e,x in B.items():
    x=np.array(x)
    if len(x)<3: continue
    r=(x[:,1]-x[:,2])/x[:,0]; w=x[:,0]; est=np.sum(x[:,1]-x[:,2])/np.sum(w); se=np.std(x[:,1]-x[:,2])*np.sqrt(len(x))/np.sum(w); hit=np.mean(x[:,1]>12*x[:,2])
    print(f"  {e[0]:5.1f}-{e[1]:5.1f} kHz: n {len(x):4d}  seen {hit:4.0%}  "+(f"mean level {10*np.log10(est):6.1f} dB" if est>3*se else f"nothing: below {10*np.log10(max(est,0)+3*se):6.1f} dB (3 sigma)"))
print("tuning speed of folded and unfolded lines (51 tiny dial steps each)")
for fn,L in (("slow_14074000",(("T",16,9,0),("T",32,18,0),("T",48,27,0))),("slow_5358000",(("A",90,19,1),("T",159,34,0)))):
    d=np.load(f"data/work/{fn}.npz"); lo=d['meta'][:,1]
    for fam,p,i,j in L:
        F=i*REF+j*FMOD
        for s in (1,-1):
            x=[];y=[]
            for l,z in zip(lo[1:],d['iq'][1:]):
                D=s*(p*l-F); zw=(z-z.mean())*win(len(z)); g=np.arange(-12,12.1,1.0); a=[pw(zw,wrap(D)+o) for o in g]; c=int(np.argmax(a))
                if 0<c<24 and a[c]>16*np.median(a[:4]+a[-4:]): u=np.log(np.array(a[c-1:c+2])); y.append(wrap(D)+g[c]+.5*(u[0]-u[2])/(u[0]-2*u[1]+u[2])); x.append(l)
            if len(x)>20: D=s*(p*np.mean(x)-F); c=np.polyfit(np.array(x)-np.mean(x),y,1); print(f"  {fn[5:]} {fam} p={p}: true offset {D:+9.0f} Hz{' (+%d x 6.145 MHz)'%j if j else ''}, appears at {np.mean(y):+9.0f} Hz {'FOLDED' if abs(D)>FS/2 or j else 'direct'}; measured speed {c[0]:+8.3f} Hz per Hz of tuning")
