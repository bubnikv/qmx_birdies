"""Cold start: waits until the radio is switched on, then records the same dials again and again (receive only, PLL registers read before
and after each dwell).   python src/experiments/coldstart.py <minutes> [minutes between rounds]  -> data/work/cold.bin (24 bit I/Q), data/work/cold.csv (one row per dwell)
Without a pause for the first 12 minutes, then one round per minute. Kinds: scope = LO next to 25 MHz*q/p, baseband shows the disturbance in slow
motion; comb = the settings of warm.py, comparable with the recordings of 25 December; spot = supply line, noise band, quiet dial."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time, numpy as np
import serial.tools.list_ports as lp
J=[("scope",7,2,250),("scope",7,2,-250),("scope",7,4,250),("scope",7,4,-250),("scope",7,6,250),("scope",7,6,-250),("scope",40,29,250),("scope",14,3,250),("scope",37,15,250)]
SPOT=(7104200,21315000,18100000)
def comb_set():
    from collect import BANDS
    d=np.load("data/work/state_dummy2.npz"); m=d["meta"]; B=list(BANDS); P={}
    for i in np.where(m[:,1]==0)[0]:
        b=B[int(m[i,0])]
        if b in("20m","17m","15m"): P.setdefault(b,[]).append((20*np.log10(np.sqrt(np.mean(abs(d["iq"][i]-d["iq"][i].mean())**2))),int(m[i,2]),int(m[i,3])))
    return [("comb",p,q,1100) for b in P for _,p,q in sorted(P[b],reverse=True)[:5]]
if __name__=="__main__":
    jobs=J+comb_set()+[("spot",0,s,0) for s in SPOT]
    import sounddevice as sd
    import qmx
    print(time.ctime(),"waiting for the radio,",len(jobs),"dials",flush=True); q=None; seen=None
    while q is None:
        if any(p.device=="COM6" for p in lp.comports()):
            seen=seen or time.time()
            try:
                sd._terminate(); sd._initialize(); q=qmx.QMX()
                if len(q.saved["FA"])!=13 or q.saved["FR"] not in("FR0","FR1"): q.close(); q=None; raise RuntimeError("radio still starting, bad CAT answers")
                q.digi=True
            except Exception as e: print("%.1f s"%(time.time()-seen),repr(e)[:120],flush=True); time.sleep(.5)
        else: time.sleep(.3)
    print(time.ctime(),"open %.1f s after USB appeared; state"%(time.time()-seen),q.saved,flush=True)
    N=24000; rd=0; t0=seen; rej=0
    with q, open("data/work/cold.bin","ab") as F, open("data/work/cold.csv","a") as C:
        C.write("# usb_seen %.3f\nround,kind,p,q,D,time,LO,N,a,b,c,flags,usb_samples\n"%seen)
        while time.time()-t0<float(sys.argv[1])*60:
            t1=time.time()
            for kind,p,k,D in jobs:
                dial=k if kind=="spot" else round(k*25e6/p+D/p+12000.7 if kind=="comb" else k*25e6/p+D/p+12000)
                try:
                    r=q.tune(dial); z=q.grab(N,.13)
                    if q.pll()!=r: rej+=1; continue
                except Exception as e: rej+=1; print("skipped",kind,p,k,repr(e)[:100],flush=True); q.dirty=False; time.sleep(.2); continue
                v=np.round(np.stack([z.real,z.imag],-1).astype(np.float64)*8388608).astype("<i4"); F.write(v.view(np.uint8).reshape(-1,4)[:,:3].tobytes())
                C.write(f"{rd},{kind},{p},{k},{D},{time.time():.3f},{r[0]:.6f},{r[1]},{r[2]},{r[3]},{r[4]},{q.flags},{q.n}\n")
            F.flush(); C.flush(); rd+=1
            if rd<4 or rd%10==0: print(rd,"rounds, %.0f s, rejected %d, audio flags %d"%(time.time()-t0,rej,q.flags),flush=True)
            if len(sys.argv)>2 or time.time()-t0>720: time.sleep(max(0,60*float(sys.argv[2] if len(sys.argv)>2 else 1)-(time.time()-t1)))
    print("COLDDONE",rd,"rounds, rejected",rej,flush=True)
def load(kind=None):
    """rows (dict of arrays) and a function i -> complex samples"""
    import csv
    L=[l for l in open("data/work/cold.csv") if l[0]!="#"]; R=list(csv.DictReader(L)); m=np.memmap("data/work/cold.bin",np.uint8,"r").reshape(-1,24000,2,3)
    def iq(i): a=m[i].astype(np.int32); v=((a[...,0]|a[...,1]<<8|a[...,2]<<16)^0x800000)-0x800000; return (v[:,0]+1j*v[:,1]).astype(np.complex64)/8388608
    return R,iq
