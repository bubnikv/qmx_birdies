"""Measure the level of every predicted, isolated line in a band sweep -> data/birdie_levels_<band>.csv"""
import sys, csv, numpy as np
from collections import defaultdict
from model import *
from model import _w
from residual import lines
for band in sys.argv[1:]:
    d=np.load(f"data/work/sweep_{band}.npz"); L=d['meta'][:,1]; nz=2**16; T=defaultdict(list); nd=[]
    for i in range(1,len(L)):
        S=20*np.log10(abs(np.fft.fft(d['iq'][i]*_w,nz))+1e-12); fl=np.median(S); nd.append(fl)
        R=lines(L[i]); f=np.array([r[0] for r in R]); k=np.round(wrap(f)/FS*nz).astype(int)
        a=np.max([S[(k+o)%nz] for o in (-1,0,1)],0)
        for n,r in enumerate(R):
            if abs(r[0])<1200 or abs(r[0])>22e3: continue
            if a[n]-fl<14: T[(r[1],int(r[2]),int(r[3]),int(r[4]))].append((a[n],0,r[0],L[i])); continue
            near=np.abs(wrap(f-f[n]))<30; near[n]=False
            if near.any() and r[1]!="T": continue      # attribute shared positions to the strongest family
            T[(r[1],int(r[2]),int(r[3]),int(r[4]))].append((a[n],1,r[0],L[i]))
    rows=[]
    for (fam,p,i,j),v in T.items():
        h=[x for x in v if x[1]]
        if len(h)>=max(1,.5*len(v)/2) and (len(h)>=2):
            F={"T":i*REF,"A":i*REF+j*FMOD,"M":4*j*FMOD,"S":j*PWM,"U":j*TIM,"L":j*FS}[fam]
            up=[x[0] for x in h if x[2]>0]; dn=[x[0] for x in h if x[2]<0]
            rows.append((fam,p,i,j,F/p/1e6,len(h),len(v),max(x[0] for x in h),float(np.median([x[0] for x in h]))))
    rows.sort(key=lambda r:-r[7])
    with open(f"data/birdie_levels_{band}.csv","w",newline="") as g:
        w=csv.writer(g); w.writerow("family p i j LO_zero_MHz hits lines max_dBFS median_dBFS".split()); w.writerows([(*r[:4],f"{r[4]:.6f}",*r[5:7],f"{r[7]:.1f}",f"{r[8]:.1f}") for r in rows])
    c=defaultdict(list); [c[r[0]].append(r[7]) for r in rows]
    print(f"{band}: noise {np.median(nd):.1f} dBFS/bin(~7.8Hz ENBW), sources {len(rows)}: "+", ".join(f"{k} {len(v)} (max {max(v):.0f})" for k,v in c.items()))
