"""Amplitude AND phase of the 25 MHz combs in two radio states, at identical PLL registers.
 python phasecmp.py rec <name>            record (~2.5 min, receive only) -> data/work/state_<name>.npz ; three passes: D=+1100, D=-2100, D=+1100 again
 python phasecmp.py cmp <ref> <new>       ref/new: a recorded name, or 'curve' (dummy load, earlier session)
Each comb has one unknown time phase; it is fitted out, so only phases of birdies relative to each other are compared."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, time, numpy as np
from curves import combs
from collect import BANDS
DS=(1100.,-2100.,1100.)
def rec(name):
    from qmx import QMX
    M=[];Z=[];t0=time.time();bad=0
    with QMX() as q:
        for ps,d in enumerate(DS[:int(sys.argv[3]) if len(sys.argv)>3 else 3]):
            for bi,b in enumerate(BANDS):
                for p,k in combs(b):
                    r=q.tune(round(k*25e6/p+d/p+12000.7)); z=q.grab(24000,.13)
                    if q.pll()!=r: bad+=1; continue
                    M.append((bi,ps,p,k,d,time.time(),*r)); Z.append(z.astype(np.complex64))
        fl=q.flags
    np.savez(f"data/work/state_{name}.npz",meta=np.array(M,float),iq=np.array(Z)); print(f"{name}: {len(M)} recordings, {bad} rejected, flags {fl}, {time.time()-t0:.0f}s")
def load(name):
    """{(band,p,q,D,pass):(registers,iq)}"""
    if name=="curve":
        o={}
        for bi,b in enumerate(BANDS):
            d=np.load(f"data/work/curve_{b}.npz")
            mt=d["meta"]; Z=d["iq"]
            for i,m in enumerate(mt):
                if m[2] in DS: o[(bi,m[0],m[1],m[2])]=[(tuple(m[4:9]),Z[i].copy())]
            del Z
        return o
    d=np.load(f"data/work/state_{name}.npz"); o={}
    for m,z in zip(d["meta"],d["iq"]): o.setdefault((int(m[0]),m[2],m[3],m[4]),[]).append((tuple(m[6:11]),z))
    return o
def lines(x,y,p,q):
    """x,y=(registers,iq): per line rows [k,side,dBref,dBnew,dphase deg] and change in dB; None if registers differ"""
    from phasors import dwell
    from curvefit import theta
    if x[0]!=y[0]: return None
    a,b=[dwell(v[1],int(p),int(q),v[0][0]) for v in (x,y)]; n=min(len(a[1]),len(b[1])); P0,M0,P,M=a[1][:n],a[2][:n],b[1][:n],b[2][:n]
    t=theta(P,M,P0,M0); e=np.exp(1j*np.arange(1,n+1)*t); s=np.sum(abs(P0)**2+abs(M0)**2); ns=max(a[3],b[3]); R=[]
    for sd,(u,v) in enumerate(((P0*e,P),(M0*e,M))):
        for k in range(n):
            if abs(u[k])>12*ns and abs(u[k])>10**(-100/20): R.append((k+1,sd,20*np.log10(abs(u[k])),20*np.log10(abs(v[k])),np.degrees(np.angle(v[k]*np.conj(u[k])))))
    return np.array(R).reshape(-1,5),10*np.log10((np.sum(abs(P-P0*e)**2+abs(M-M0*e)**2)+1e-14)/s),s
def compare(A,B,label):
    print(f"\n{label}\nband lines | level change median, 10..90% | phase change |median|, 90% (deg) | +/- pair: phase between the two sides, |median|, 90% | total change dB"); out=[]
    for bi,b in enumerate(BANDS):
        L=[];C=[];PR=[];miss=0
        for key in A:
            if key[0]!=bi or key not in B: continue
            r=lines(A[key][0],B[key][-1],key[1],key[2])
            if r is None: miss+=1; continue
            R,c,s=r
            if len(R)<3: continue
            L.append(np.c_[R,np.full(len(R),key[1]),np.full(len(R),key[2]),np.full(len(R),key[3])]); C.append(c)
            for k in set(R[:,0]):
                w=R[R[:,0]==k]
                if len(w)==2: PR.append((w[0,4]-w[1,4]+180)%360-180)
        if not L: print(b,"none, register mismatch",miss); continue
        L=np.concatenate(L); g=L[:,3]-L[:,2]; f=abs(L[:,4]); PR=np.abs(PR) if PR else np.array([np.nan]); out.append((b,L))
        print(f"{b} {len(L):4d} | {np.median(g):+5.1f}, {np.quantile(g,.1):+5.1f}..{np.quantile(g,.9):+5.1f} | {np.median(f):5.1f}, {np.quantile(f,.9):5.1f} | {np.median(PR):5.1f}, {np.quantile(PR,.9):5.1f} (n {len(PR)}) | {np.median(C):.1f}   mismatched {miss}")
    return out
if __name__=="__main__":
    if sys.argv[1]=="rec": rec(sys.argv[2])
    else:
        a,b=sys.argv[2:4]; A,B=load(a),load(b)
        for n,S in ((a,A),(b,B)):
            if n!="curve": compare({k:v[:1] for k,v in S.items() if len(v)>1},S,f"REPEATABILITY within '{n}' (pass 1 against pass 3)")
        compare(A,B,f"CHANGE from '{a}' to '{b}'")
