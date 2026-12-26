"""Compare states of the radio (backlight bright or dim, supply A or B): the same 20 settings in each state, dummy load, receive only.
  python src/experiments/states.py rec bright1        about 3 minutes, writes data/work/state_bright1.npz
  python src/experiments/states.py cmp bright1 dim bright2     level of each line in each state, dB over the noise and change against the first
Lines: U = multiples of 58.333 kHz (source unknown), S = supply converters, T = 25 MHz harmonics."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time, numpy as np
from birdies import predict
FS=48007.4837; SEC=8; U=168e6/2880; S=168e6/1444; REF=25e6
BANDS=[(5.35e6,5.45e6),(7.0e6,7.2e6),(10.1e6,10.15e6),(14.0e6,14.35e6),(18.068e6,18.168e6),(21.0e6,21.45e6)]
def far(f,lo,own):
    """distance in Hz of tone f from the nearest predicted birdie of another family"""
    return min([abs(f-x[1]) for x in predict(lo,floor=-125.) if x[2]!=own]+[9e9])
def jobs():
    J=[]
    for fam,F,n in (("U",U,2),("S",S,1)):
        for a,b in BANDS:
            got=0
            for k in range(int(a//F),int(b//F)+2):
                rf=k*F; best=None
                if abs(rf/U-round(rf/U))<.02 and fam=="S": continue        # both families coincide
                if abs(rf/S-round(rf/S))<.002 and fam=="U": continue
                for off in range(3000,20000,250):
                    lo=round(rf-off); dial=lo+12000
                    if not a-20e3<dial<b+20e3: continue
                    d=min(far(rf-lo,lo,fam),far(lo-rf,lo,fam)); best=max(best or (0,),(d,dial,k))
                if best and best[0]>60 and got<n: J.append((fam,k,best[1])); got+=1
    return J+[("T",q,round(q*REF/p+3000/p*2)+12000,p) for p,q in ((7,2),(7,4),(7,6))]
def level(z,f):
    n=len(z); t=np.arange(n)/FS; w=np.hanning(n); w/=w.sum(); x=z*w; g=lambda f:abs(np.sum(x*np.exp(-2j*np.pi*f*t)))**2
    N=np.median([g(f+s*d/(n/FS)) for s in (-1,1) for d in (7,11,16,23,31,40)])/.693; P=max(g(f+d) for d in (-.05,0,.05)); return 10*np.log10(P),10*np.log10(N)
def lines(j,lo):
    if j[0]=="T": d=j[3]*lo-j[1]*REF; return (d,-d)
    F=U if j[0]=="U" else S; return (j[1]*F-lo,lo-j[1]*F)
if __name__=="__main__":
    if sys.argv[1]=="rec":
        from qmx import QMX
        J=jobs(); Z=[]; L=[]; print(time.ctime(),len(J),"settings, about %.0f s"%(len(J)*(SEC+.4)),flush=True)
        with QMX() as q:
            for j in J:
                r=q.tune(j[2]); z=q.grab(int(SEC*FS),.25)
                if q.pll()!=r: raise SystemExit("registers changed")
                Z.append(z); L.append(r[0])
            print("audio flags",q.flags)
        np.savez(f"data/work/state_{sys.argv[2]}.npz",lo=L,iq=np.array(Z),t=time.time()); print("STATEDONE",sys.argv[2])
    elif sys.argv[1]=="cmp":
        J=jobs(); D=[np.load(f"data/work/state_{n}.npz") for n in sys.argv[2:]]; print("line".ljust(34)+"".join(n.rjust(22) for n in sys.argv[2:])+"   (dBFS / over noise / change)")
        for i,j in enumerate(J):
            for side in (0,1):
                R=[level(d["iq"][i],lines(j,d["lo"][i])[side]) for d in D]
                if max(p-n for p,n in R)<12: continue
                F={"U":U,"S":S,"T":REF}[j[0]]; print(f"{j[0]} {j[1]*F/1e6:9.4f} MHz {lines(j,D[0]['lo'][i])[side]:+9.0f} Hz".ljust(34)+"".join(f"{p:8.1f}/{p-n:5.1f}/{p-R[0][0]:+6.1f} " for p,n in R))
    else:
        for j in jobs(): lo=j[2]-12000; print(j,["%.0f"%x for x in lines(j,lo)])
