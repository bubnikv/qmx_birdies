"""Aliasing spectrum recorder. The strongest birdies are the generators; exact offsets D come from the PLL registers (read before/after).
Stores no raw audio: for every dwell and p=1..130 the FFT bins around the folded +D and -D, plus an averaged noise spectrum.  -> data/work/alias_<n>.npz
 python alias_rec.py list   show the schedule only"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, time, csv, numpy as np
from model import REF, FMOD, FS, PWM, wrap
NS=240000; HB=24; P=np.arange(1,131)
def schedule():
    J=[]
    for p,q,sg in ((28,16,(1,-1)),(14,12,(1,-1))):
        for s in sg:
            for f in np.arange(20e3,30.01e3,100.): J.append(("edge",p,q*REF,s*f,1))
        for m in (2,4,8,16,32,64):
            for x in np.arange(-24e3,24.1e3,1e3): J.append(("stage",p,q*REF,-(m*FS+x),1))
        for f in np.geomspace(31e3,6.0e6,40): J.append(("coarse",p,q*REF,-f,1))
    best={}
    for b in ("60m","40m","30m","20m","17m","15m"):
        for r in csv.DictReader(open(f"data/birdie_levels_{b}.csv")):
            j=int(r["j"])
            if r["family"]=="A" and 1<=abs(j)<=4 and int(r["p"])<=64: best.setdefault(abs(j),[]).append((float(r["max_dBFS"]),int(r["p"]),int(r["i"]),j))
    for a,l in best.items():
        _,p,i,j=max(l)
        for x in np.arange(-30e3,30.1e3,500.): J.append(("mod",p,i*REF,j*FMOD+x,1))
    for d in (9.7e3,-9.7e3,24.4e3,24.8e3,25.2e3,2*FS+9.3e3,2*FS-9.3e3,-2*FS-9.3e3,4*FS+9.3e3,8*FS-9.3e3): J.append(("smps",1,61*PWM,d,12))
    for k in range(100,130):
        for s in (1,):
            lo=k*PWM-FMOD-5300.
            if 7.0e6<lo<7.28e6: J.append(("smpsmod",1,k*PWM,-FMOD-5300.,12))
    return J
if __name__=="__main__":
    J=schedule(); d=np.array([(F+D)/p+12000 for _,p,F,D,_ in J]); n=np.array([x[4] for x in J])
    for t in dict.fromkeys(x[0] for x in J): m=[i for i,x in enumerate(J) if x[0]==t]; print(t,len(m),"dials %.3f..%.3f MHz"%(d[m].min()/1e6,d[m].max()/1e6),sorted({(J[i][1],round(J[i][2]/1e6,3)) for i in m}))
    print("radio time %.0f min"%(np.sum(n*NS/FS+.45)/60*1.03))
    if "list" in sys.argv: sys.exit()
    from qmx import QMX
    w=np.arange(NS); w=sum(c*np.cos(2*np.pi*k*w/NS) for k,c in enumerate((.35875,-.48829,.14128,-.01168))).astype(np.float32); w/=w.sum()
    order=np.random.default_rng(5).permutation(len(J)); refs=[("ref",28,16*REF,9700.,1),("ref",14,12*REF,9700.,1),("ref",1,61*PWM,-9700.,1)]
    jobs=[]; tl=1e9
    for i in order:
        if tl>600: jobs+=refs; tl=0
        jobs.append(J[i]); tl+=J[i][4]*5.4
    jobs+=refs; out=[]; part=0; t0=time.time(); err=0
    def save():
        global out,part
        if out: np.savez(f"data/work/alias_{part}.npz",tag=np.array([o[0] for o in out]),meta=np.array([o[1] for o in out]),bins=np.array([o[2] for o in out]),psd=np.array([o[3] for o in out],np.float32)); part+=1; out=[]
    with QMX() as q:
        for c,(tag,p,F,D,rep) in enumerate(jobs):
            try:
                r=q.tune(round((F+D)/p+12000.7))
                for k in range(rep):
                    z=q.grab(NS,.3 if k==0 else 0.); 
                    X=np.fft.fft((z-z.mean())*w); off=P*r[0]-np.round((P*r[0])/REF)*REF
                    if tag in("mod","smps","smpsmod") or p*r[0]-F!=off[p-1]: off=off.copy(); off[p-1]=p*r[0]-F
                    if p==1 and tag!="ref": off[0]=r[0]-F
                    B=np.empty((len(P),2,2*HB+1),np.complex64)
                    for s in (0,1):
                        c0=np.round(wrap((1-2*s)*off)/FS*NS).astype(int); B[:,s]=X[(c0[:,None]+np.arange(-HB,HB+1))%NS]
                    A=abs(X)**2; psd=np.array([np.median(a) for a in np.array_split(A,960)])
                    out.append((tag,(p,F,p*r[0]-F,k,*r,time.time()),B,psd))
                if q.pll()!=r: err+=1; del out[-rep:]
            except RuntimeError as e: err+=1; print("skip",tag,p,D,e,flush=True)
            if len(out)>=150: save(); print(f"{c+1}/{len(jobs)} {time.time()-t0:.0f}s errors {err} audio flags {q.flags}",flush=True)
        save()
    print("ALIASDONE errors",err,flush=True)
