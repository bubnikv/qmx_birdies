"""Tests of src/firmware/birdie_avoid.c (build src/firmware/build.bat first).
check: against a floating point calculation.  stats: how often a clean LO exists.  live: on the radio, dummy load, receive only: passband +150..+3050 Hz (USB), firmware's LO against the chosen one.
The shift is made by tuning the dial, so the LO is where the algorithm wants it; the passband is then looked at 12000 - shift Hz above the LO."""
import ctypes as C, os, sys, time, numpy as np
D=C.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),"firmware","birdie_avoid.dll"))
class Rq(C.Structure): _fields_=[(n,C.c_int32) for n in("dial","ifhz","lo","hi","maxs","step")]
class Rs(C.Structure): _fields_=[("shift",C.c_int32),("cost",C.c_uint32),("cost0",C.c_uint32)]
D.ba_choose_lo.restype=Rs; D.ba_cost.restype=C.c_uint32; D.ba_choose_pwm.restype=C.c_uint32
REF=25e6; MCLK=REF*117/119; FS=REF*117/(17*28*128); BANDS={"60m":(5.2585e6,5.45e6),"40m":(7.0e6,7.3e6),"30m":(10.1e6,10.15e6),"20m":(14.0e6,14.35e6),"17m":(18.068e6,18.168e6),"15m":(21.0e6,21.45e6)}; E=(150,3050)
def choose(d,maxs=2000,step=50): return D.ba_choose_lo(C.byref(Rq(int(d),12000,*E,maxs,step)))
def cost(lo,a,b): return D.ba_cost(C.c_uint32(int(lo)),C.c_int32(int(a)),C.c_int32(int(b)),C.c_uint32(0xffffffff))
def slow(lo,a,b):
    c=0
    for p in range(1,301):
        d=p*lo-round(p*lo/REF)*REF; g=40+p/2; w=8 if p<=60 else 5 if p<=130 else 2
        c+=w*any(a-g<=s*d<=b+g for s in(1,-1))
        if p<=100:
            for j in range(1,9): c+=any(a-40<=s*(e:=x-round(x/REF)*REF)<=b+40 for x in(p*lo-j*MCLK/4,p*lo+j*MCLK/4) for s in(1,-1))
        if p<=60: d=p*lo-round(p*lo/MCLK)*MCLK; c+=5*any(a-g<=s*d<=b+g for s in(1,-1))
    return c
def rnd(n,seed): r=np.random.default_rng(seed); return [(b,int(x)) for b,(lo,hi) in BANDS.items() for x in np.sort(r.uniform(lo,hi-3000,n))]
if __name__=="__main__":
    m=sys.argv[1]
    if m=="check":
        L=[(d-12000+s,12000-s) for _,d in rnd(150,1) for s in(0,)]+[(d-12000,12000) for _,d in rnd(2000,2) if choose(d,0).cost0>0][:300]; bad=[(lo,c,cost(lo,c+E[0],c+E[1]),slow(lo,c+E[0],c+E[1])) for lo,c in L]; bad2=[x for x in bad if x[2]!=x[3]]; print(len(L),"LOs, nonzero",sum(x[3]>0 for x in bad),"different",len(bad2),bad2[:5])
    elif m=="stats":
        for b in BANDS:
            X=[choose(d) for bb,d in rnd(4000,3) if bb==b]; c0=np.array([x.cost0 for x in X]); c=np.array([x.cost for x in X]); s=abs(np.array([x.shift for x in X])); T=[d for bb,d in rnd(4000,3) if bb==b]
            pw=[D.ba_choose_pwm(C.c_uint32(d-x.shift*-1-12000),C.c_int32(12000-x.shift+E[0]),C.c_int32(12000-x.shift+E[1]),1444,20) for d,x in zip(T,X)]; hit=[p!=1444 for p in pw]
            print(b,f"passband hit: any {np.mean(c0>0):.1%}, 25 MHz or MCLK line {np.mean(c0>=2):.1%} -> after shift any {np.mean(c>0):.2%}; shift needed median {np.median(s[c0>0]):.0f}, 90 % {np.quantile(s[c0>0],.9):.0f}, max {s.max()} Hz | supply change needed {np.mean(hit):.1%}, largest {max(abs(p-1444) for p in pw)} counts")
        t=time.perf_counter(); n=20000; [D.ba_cost(C.c_uint32(14062000+i),C.c_int32(12150),C.c_int32(15050),C.c_uint32(0xffffffff)) for i in range(n)]; print(f"PC: {(time.perf_counter()-t)/n*1e6:.1f} us per LO")
    elif m=="live":
        from qmx import QMX
        J=[(0,b,d) for b,d in rnd(12,11)]; B=[(b,d) for b,d in rnd(4000,12) if choose(d,0).cost0>=5]; r=np.random.default_rng(13)
        for b in BANDS: Q=[x for x in B if x[0]==b]; J+=[(1,*Q[i]) for i in r.choice(len(Q),8,replace=False)]
        R=[]; n=48000; w=np.blackman(n); w/=w.sum(); fr=np.fft.fftfreq(n,1/FS)
        with QMX() as q:
            for k,b,d in J:
                x=choose(d); row=[k,int(b[:2]),d,x.shift,x.cost0,x.cost]
                for s in((0,x.shift) if x.shift else (0,)):
                    q.tune(d+s); z=q.grab(n,.15); S=abs(np.fft.fft((z-z.mean())*w)); c=12000-s; I=(fr>=c+E[0])&(fr<=c+E[1]); row+=[20*np.log10(S[I].max()),20*np.log10(np.median(S[I]))]
                if not x.shift: row+=row[-2:]
                R.append(row)
            print("dropouts",q.flags)
        np.save("data/work/firmware_live.npy",np.array(R)); R=np.array(R)
        for k,t in((0,"random dials"),(1,"dials where the formula expects a birdie")):
            A=R[R[:,0]==k]; print(f"{t}: {len(A)}, shifted {np.sum(A[:,3]!=0)}; strongest line in the passband, dBFS, median / 90 % / worst: firmware {np.median(A[:,6]):.0f} / {np.quantile(A[:,6],.9):.0f} / {A[:,6].max():.0f}, chosen {np.median(A[:,8]):.0f} / {np.quantile(A[:,8],.9):.0f} / {A[:,8].max():.0f}; >12 dB over the peak-free level: {np.sum(A[:,6]-A[:,7]>22)} -> {np.sum(A[:,8]-A[:,9]>22)}; worse by >3 dB: {np.sum(A[:,8]>A[:,6]+3)}; noise change {np.median(A[:,9]-A[:,7]):+.1f} dB")
            for x in sorted(A.tolist(),key=lambda x:-x[8])[:4]: print("   still worst:",[round(v) for v in x])
