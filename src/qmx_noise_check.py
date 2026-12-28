#!/usr/bin/env python3
"""QMX noise check: measures the noise hills of the audio clock on any QRP Labs QMX or QMX+. Guide: docs/NOISE_CHECK.md
RECEIVE ONLY. Never sends a transmit command. Changes the dial and switches IQ mode on, and restores both at the end.
  START_NOISE_CHECK.bat                     Windows: double-click, does everything
  python qmx_noise_check.py                 the same by hand; needs numpy pyserial sounddevice; 50 ohm dummy load on the antenna socket
  python qmx_noise_check.py --simulate      without a radio, to try the program
Options: --port COM6   --yes (skip the question)
Result: SEND_THIS_FILE.zip (settings, spectra, table; no serial number, call sign, port or computer name) and a picture, noise_result.html.
KEEP_THIS_FILE.npz holds 3-second recordings around one hill, for the jitter test of experiments/clock_noise.py."""
import argparse, csv, io, json, os, sys, time, webbrowser, zipfile
import numpy as np
from qmx_birdie_check import Radio
REF=25e6; MCLK=REF*117/119; FS=MCLK/512; L=1024; f=np.fft.fftshift(np.fft.fftfreq(L,1/FS)); W=np.hanning(L)
HEARD=(f>12.2e3)&(f<15.2e3); WIDE=(abs(f)>2e3)&(abs(f)<22e3)
# band, p, k (p x LO = k x clock), first and last dial from the meeting point, step; then the same for the dense part around the dip; all Hz
HILLS=(("10 m",7,8,-53000,57000,500,-4000,8000,100),("15 m",15,13,-15000,15000,500,-1500,3000,50),("15 m",7,6,-30000,30000,1000,-3000,7000,200),("20 m",19,11,-15000,15000,500,-1500,3000,50),("20 m",7,4,-30000,30000,1000,-3000,7000,200))
def grid(h):
    lo,hi,st,a,b,fine=HILLS[h][3:]; return np.unique(np.r_[np.arange(lo,hi+1,st),np.arange(a,b+1,fine)])
meet=lambda p,k:k*MCLK/p+12000                                       # dial in USB: the LO is 12 kHz lower

class Noise(Radio):
    def grab(s,n=48000,settle=.2):
        need=n+int(settle*48000)
        with s.cv:
            s.buf=[]; s.n=0
            if not s.cv.wait_for(lambda:s.n>=need,timeout=need/48000+3): raise RuntimeError("the sound from the radio stopped")
            raw=b"".join(s.buf)
        a=np.frombuffer(raw,np.uint8)[:need*6].reshape(-1,3).astype(np.int32); v=((a[:,0]|a[:,1]<<8|a[:,2]<<16)^0x800000)-0x800000
        return ((v[0::2]+1j*v[1::2])/8388608)[-n:].astype(np.complex64)
class Simulated:
    """a radio with noise hills shaped like those of the reference radio"""
    fw="simulated"; api="none"; flags=0
    def __init__(s): s.r=np.random.default_rng(3)
    def tune(s,dial): s.l=dial-12000.; return s.l,64
    def lo(s): return s.l,64
    def grab(s,n=48000,settle=0):
        F=np.fft.fftfreq(n,1/FS); P=np.ones(n)
        for _,p,k,*_ in HILLS: v=F-(p*s.l-k*MCLK); P+=14*(.35+.65*v*v/(v*v+15e3**2))/(1+(v/(1e4*k**.7))**2)
        x=s.r.normal(size=n)+1j*s.r.normal(size=n); return (np.fft.ifft(x*np.sqrt(P*n/2))*10**(-136.5/20)*FS**.5).astype(np.complex64)
    def close(s): pass

def spec(z):
    z=z-z.mean(); return np.fft.fftshift(np.mean([abs(np.fft.fft(z[i:i+L]*W))**2 for i in range(0,len(z)-L+1,L//2)],0))/((W@W)*FS)
def take(q,dial,n=48000):
    """one recording, kept only if the synthesizer registers read the same before and after and no sound was lost"""
    for _ in range(3):
        a=q.tune(dial); fl=q.flags; z=q.grab(n,.2); b=q.lo()
        if a==b and q.flags==fl and abs(a[0]-(dial-12000))<1500: return a[0],z
    return None
def quiet(y,w):
    """level that the quietest tenth of the dial range stays below; w = dial range each recording stands for"""
    o=np.argsort(y); return y[o][np.searchsorted(np.cumsum(w[o]),.1*w.sum())]
def centre(dial,y,guess,p,k,w):
    """meeting point that the measured noise asks for: position, width and height of one hill plus a flat floor"""
    best=None; w=w/y**2; hi=10*np.log10(np.percentile(y,95))      # equal weight in dB; height as measured
    for x0 in np.arange(-6000,6001,50.):
        for h in np.geomspace(1.5e4,1.6e5,12):
            A=np.stack([np.ones(len(y)),1/(1+((dial-guess-x0)*p/h)**2)],1); c=np.linalg.solve(A.T@(A*w[:,None]),A.T@(w*y)); e=(w*(A@c-y)**2).sum()
            if c[0]>0 and (best is None or e<best[0]): best=(e,guess+x0,hi,1-e/(w*(y-(w@y)/w.sum())**2).sum())
    return best[1:]
def measure(q,say=print):
    J=[]
    for ps in (0,1):
        for h,(b,p,k,*_) in enumerate(HILLS): J+=[(ps,h,round(meet(p,k)+d)) for d in grid(h)[ps::2]]
    R=[]; lost=0; skip=set(); t0=time.time()
    for i,(ps,h,d) in enumerate(J):
        if i%10==0 and i: r=(time.time()-t0)/i*(len(J)-i)/60; print(f"\r  {100*i//len(J):3d} % done, about {r:.0f} minutes left   ",end="",flush=True)
        if h in skip: continue
        try: x=take(q,d)
        except RuntimeError as e:
            if "dial did not reach" not in str(e): raise
            x=None
        if x is None:
            lost+=1; first=not any(r[1]==h for r in R) and sum(j[1]==h and j[0]==ps for j in J[:i+1])>=3
            if first: skip.add(h); say(f"\n  {HILLS[h][0]}: This radio does not tune there, skipped")
            continue
        R.append((ps,h,d,x[0],spec(x[1])))
    print("\r  100 % done                              "); return R,lost
def raw(q,p,k):
    """3-second recordings with the clock line at chosen places in the window, twice in random order"""
    D=[a*s for a in (1500,5000,8000,11000,14000,17000,20000) for s in (1,-1)]; M=[]; Z=[]; r=np.random.default_rng(11)
    for ps in (0,1):
        for i in r.permutation(len(D)):
            x=take(q,round((k*MCLK+D[i])/p)+12000,144000)
            if x: M.append((ps,p,k,D[i],x[0])); Z.append(x[1])
    return np.array(M,float),np.array(Z)
def picture(H):
    o=['<!DOCTYPE html><meta charset="utf-8"><title>QMX noise check</title><body style="font:16px sans-serif;max-width:900px;margin:20px auto"><h2>Noise hills of your radio</h2><p>Dots: measured noise in the part that you hear in USB, compared with a quiet dial. Dashed line: the place calculated from the clocks, before any measurement. Orange strip: here the noise may be a little weaker again.</p>']
    for t,x,y,m,p in H:
        X=lambda v:60+(v-x.min())/(x.max()-x.min())*800; T=max(6,y.max()+1); Y=lambda v:230-(min(v,T)+1)/(T+1)*200
        o.append(f'<h3>{t}</h3><svg viewBox="0 0 880 270" width="100%"><rect x="{X(m+12200/p):.0f}" y="30" width="{max(2,X(3000/p)-X(0)):.0f}" height="200" fill="#f47230" opacity=".28"/><line x1="{X(m):.0f}" x2="{X(m):.0f}" y1="30" y2="230" stroke="#f47230" stroke-width="2" stroke-dasharray="6 5"/>')
        o+=[f'<line x1="60" x2="860" y1="{Y(v):.0f}" y2="{Y(v):.0f}" stroke="#ddd"/><text x="50" y="{Y(v)+5:.0f}" text-anchor="end" font-size="14">{v}</text>' for v in range(0,int(T)+1,3)]
        s=10000 if x.max()-x.min()>4e4 else 5000 if x.max()-x.min()>1.5e4 else 1000
        o+=[f'<text x="{X(v):.0f}" y="252" text-anchor="middle" font-size="14">{v/1e3:.0f}</text>' for v in np.arange(np.ceil(x.min()/s)*s,x.max(),s)]+[f'<circle cx="{X(a):.1f}" cy="{Y(b):.1f}" r="3.5" fill="#257de0"/>' for a,b in zip(x,y)]
        o.append('<text x="60" y="20" font-size="14">extra noise, dB</text><text x="860" y="268" text-anchor="end" font-size="14">dial, kHz</text></svg>')
    return "\n".join(o)
def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--port"); ap.add_argument("--yes",action="store_true"); ap.add_argument("--simulate",action="store_true"); o=ap.parse_args()
    print("\nQMX NOISE CHECK\nThis program only listens. It never switches the radio to transmit.\n")
    if not (o.yes or o.simulate):
        print("Please check:\n  1. The antenna is OFF and a 50 ohm dummy load is on the antenna socket.\n  2. The radio is on and connected with the USB cable.\n  3. WSJT-X and all other radio programs are closed.\n")
        if input("Is all of this done? Type  y  and press Enter: ").strip().lower() not in ("y","yes","j","ja"): sys.exit("Stopped. Nothing was changed.")
    try:
        import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)     # Windows: do not fall asleep during the run
    except Exception: pass
    try: q=Simulated() if o.simulate else Noise(o.port)
    except (SystemExit,Exception) as e: sys.exit(f"\nThe radio was not found, or it did not answer.\n  - Is it switched on, and is the USB cable connected?\n  - Are WSJT-X and all other radio programs closed?\nThen switch the radio off and on, and start again.\n\nDetails for us: {e}")
    M=Z=None
    try:
        print(f"Radio found, firmware {q.fw}.\nMeasuring. Please do not touch the radio.")
        R,lost=measure(q)
        if not R: raise RuntimeError("no usable measurement")
        have={r[1] for r in R}; h=0 if 0 in have else 2 if 2 in have else None
        if h is not None: print("Last part, about 2 minutes ..."); M,Z=raw(q,*HILLS[h][1:3])
    finally: q.close()
    P=np.array([r[4] for r in R]); meta=np.array([r[:4] for r in R],float); T=[]; H=[]; S=[]; print("\nRESULT")
    for h,(b,p,k,*_) in enumerate(HILLS):
        g=meta[:,1]==h
        if g.sum()<20: continue
        m=meet(p,k); d=meta[g,3]+12000; ear=np.median(P[g][:,HEARD],1); wide=np.median(P[g][:,WIDE],1); u=np.argsort(d); w=np.empty(len(d)); w[u]=np.gradient(d[u]); fe,fw=(quiet(v,w) for v in (ear,wide)); x,top,r2=centre(d,wide/fw,m,p,k,w); db=10*np.log10(ear/fe)
        S.append(dict(band=b,LO_multiple=p,clock_multiple=k,calculated_kHz=round(m/1e3,2),found_kHz=round(x/1e3,2),height_dB=round(float(top),1),explained=round(float(r2),2)))
        print(f"  {b}: noise hill calculated at {m/1e3:.1f} kHz, "+(f"found at {x/1e3:.1f} kHz, {top:.0f} dB high" if r2>.5 and top>1 else "no clear hill found")); c=(d>=m+HILLS[h][6]-1)&(d<=m+HILLS[h][7]+1); H+=[(f"{b}: calculated at {m/1e3:.1f} kHz",d,db,m,p),(f"{b}: the centre of the same hill, enlarged",d[c],db[c],m,p)]
        T+=[(b,int(a),round(e/1e3,3),round(float(v),2),round(float(10*np.log10(w/fw)),2)) for a,e,v,w in zip(meta[g,0],d,db,wide)]
    info=dict(program="qmx_noise_check 3",firmware=q.fw,sound=q.api,recordings=len(R),discarded=lost,sound_dropouts=q.flags,hills=S); b=io.BytesIO(); np.savez_compressed(b,meta=meta,f=f,centi_dB=np.round(1000*np.log10(P+1e-20)).astype(np.int16)); c=io.StringIO(newline=""); csv.writer(c).writerows([("band","pass","dial_USB_kHz","noise_heard_dB","noise_whole_window_dB")]+T); page=picture(H)
    with zipfile.ZipFile("SEND_THIS_FILE.zip","w",zipfile.ZIP_DEFLATED) as z: z.writestr("info.json",json.dumps(info,indent=1)); z.writestr("spectra.npz",b.getvalue()); z.writestr("table.csv",c.getvalue()); z.writestr("noise_result.html",page)
    if Z is not None and len(Z): np.savez("KEEP_THIS_FILE.npz",meta=M,iq=Z)
    open("noise_result.html","w",encoding="utf8").write(page)
    print(f"  recordings {len(R)}, discarded {lost}, sound dropouts {q.flags}\n\nFINISHED. The radio has its old settings again.\nPlease send this file:\n  {os.path.abspath('SEND_THIS_FILE.zip')}")
    if not o.simulate: webbrowser.open("file:///"+os.path.abspath("noise_result.html").replace("\\","/"))
if __name__=="__main__":
    try: main()
    except KeyboardInterrupt: sys.exit("\nStopped.")
    except Exception as e: sys.exit(f"\nIT DID NOT WORK: {e}\nPlease send a photo or a copy of this window.")
