#!/usr/bin/env python3
"""QMX birdie check: confirms (or refutes) on another QRP Labs QMX/QDX-style radio that its receiver birdies follow
        f = +-(p*LO - F)      p = integer, F = a multiple of a clock inside the radio
RECEIVE ONLY. The script never sends a transmit command. It changes the dial frequency and switches IQ mode on, and restores both.

  pip install numpy pyserial sounddevice
  python qmx_birdie_check.py --simulate        try the analysis without a radio (must say CONFIRMED)
  python qmx_birdie_check.py --simulate-null   same with a birdie-free radio     (must say NOT CONFIRMED)
  python qmx_birdie_check.py                   real run, about 5 minutes; 50 ohm dummy load on the antenna socket
Options: --port COM6 or /dev/ttyACM0   --bands 40m,20m   --yes (skip the question)   --out result.json
Close SDR/WSJT-X/terminal programs first. The result file holds no serial number, call sign, port or computer name.
Needs firmware with the CAT command "PL;" (receive PLL registers); tested with 1_04_007."""
import argparse, json, sys, time, threading
import numpy as np
REF=25e6; FMOD=REF*117/(17*28); FS=FMOD/128; CPU=168e6; PWMDIV=1444; NS=48000
BANDS={"80m":(3.5e6,3.8e6),"60m":(5.25e6,5.45e6),"40m":(7.0e6,7.3e6),"30m":(10.1e6,10.15e6),"20m":(14.0e6,14.35e6),"17m":(18.055e6,18.168e6),"15m":(21.0e6,21.45e6),"12m":(24.89e6,24.99e6),"10m":(28.0e6,29.7e6)}
t=np.arange(NS); WIN=sum(c*np.cos(2*np.pi*k*t/NS) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); WIN/=WIN.sum()

SUPPLY={"60m":(45,46),"40m":(61,62),"30m":(87,),"17m":(155,156),"15m":(183,184)}      # supply harmonics that were strong on the reference radio

class Radio:
    def __init__(s,port=None):
        import serial, sounddevice as sd
        from serial.tools import list_ports
        if not port:
            # QRP Labs USB id, or its name. The radio can show several ports; take the first that answers PL;
            c=[p.device for p in list_ports.comports() if (p.vid,p.pid)==(0x0483,0xa34c) or any(k in f"{p.description} {p.manufacturer} {p.product}".upper() for k in ("QMX","QRP LABS","QDX"))]
            for d in c:
                try:
                    with serial.Serial(d,115200,timeout=.5,write_timeout=1) as x:
                        x.reset_input_buffer(); x.write(b"PL;"); port=d if x.read_until(b";").startswith(b"PL") else None
                except (serial.SerialException,OSError) as e: print(f"{d}: {e}")
                if port: break
            if not port: sys.exit(f"No QMX port answered PL; (tried {c or 'none found'}). Is another program using it, or the firmware too old? Or name it with --port.")
        dv=[(i,d,sd.query_hostapis(d["hostapi"])["name"]) for i,d in enumerate(sd.query_devices()) if any(k in d["name"].upper() for k in ("QMX","QDX")) and d["max_input_channels"]>=2]
        if not dv: sys.exit("No QMX sound input with 2 channels found.")
        dv.sort(key=lambda x:("WDM-KS" not in x[2],"WASAPI" not in x[2]))         # raw access first: no Windows resampling
        s.s=serial.Serial(port,115200,timeout=.5); s.s.reset_input_buffer(); s.saved={k:s.ask(k) for k in ("FA","FB","FR","Q9")}; s.st=None
        try:
            s.fw=s.ask("VN"); s.vfo="FB" if s.saved["FR"]=="FR1" else "FA"
            if s.saved["Q9"]!="Q91": s.cmd("Q91")
            s.buf=[]; s.n=0; s.flags=0; s.cv=threading.Condition(); err=None
            for i,d,api in dv:
                try: s.st=sd.RawInputStream(device=i,samplerate=48000,channels=2,dtype="int24",latency="high",callback=s._cb); s.st.start(); s.api=api; break
                except Exception as e: err=e; s.st=None
            if s.st is None: raise RuntimeError(f"cannot open the sound input: {err}")
            s.lo()                                                                  # fails early if PL; is not supported
        except BaseException: s.close(); raise
    def _cb(s,data,frames,tm,status):
        with s.cv: s.flags+=bool(status); s.buf.append(bytes(data)); s.n+=frames; s.cv.notify_all()
    def cmd(s,c): s.s.write((c+";").encode())
    def ask(s,c): s.s.reset_input_buffer(); s.cmd(c); return s.s.read_until(b";").decode(errors="replace").rstrip(";")
    def lo(s):
        r=s.ask("PL")
        try: _,N,a,b,c=(int(x) for x in r[2:].split("|")); return REF*(a+b/c)/N,N
        except Exception: raise RuntimeError(f"radio does not answer PL; (got {r!r}). Firmware too old?")
    def tune(s,dial):
        w=f"{s.vfo}{int(dial):011d}"; s.cmd(w)
        for _ in range(30):
            if s.ask(s.vfo)==w: break
            time.sleep(.01)
        else: raise RuntimeError(f"dial did not reach {dial}")
        return s.lo()
    def grab(s,settle=.2):
        need=NS+int(settle*48000)
        with s.cv:
            s.buf=[]; s.n=0
            if not s.cv.wait_for(lambda:s.n>=need,timeout=need/48000+3): raise RuntimeError("sound input stalled")
            raw=b"".join(s.buf)
        a=np.frombuffer(raw,np.uint8)[:need*6].reshape(-1,3).astype(np.int32); v=((a[:,0]|a[:,1]<<8|a[:,2]<<16)^0x800000)-0x800000
        return ((v[0::2]+1j*v[1::2])/8388608)[-NS:]
    def close(s):
        if s.st: s.st.stop(); s.st.close()
        for k in ("FA","FB","Q9"):
            if len(s.saved.get(k,""))>2: s.cmd(s.saved[k])
        time.sleep(.2); s.s.close()

class Simulated:
    """Radio with (or without) birdies obeying the law, for testing the analysis"""
    fw="simulated"; api="none"; flags=0
    def __init__(s,null): s.null=null; s.r=np.random.default_rng(1)
    def tune(s,dial): s.l=dial-12000-s.r.uniform(0,3); return s.l,64
    def grab(s,settle=0):
        z=(s.r.normal(size=NS)+1j*s.r.normal(size=NS))*10**(-93/20)/2**.5
        if not s.null:
            for p,D in zip(*tcxo(s.l)):
                a=10**(level(p)/20)*np.exp(2j*np.pi*s.r.random()); z=z+a*np.exp(2j*np.pi*D/FS*t)+.6*np.conj(a)*np.exp(-2j*np.pi*D/FS*t)
            for p in (1,3,5,7):
                k=np.round(p*s.l/PWM(PWMDIV)); D=(k*PWM(PWMDIV)-p*s.l)*(1 if p%4==1 else -1)
                if abs(D)<24e3: z=z+10**(-112/20)*np.exp(2j*np.pi*D/FS*t)
        return z
    def close(s): pass

def PWM(div): return CPU/div
def level(p): return np.interp(p,[1,7,28,60,120,300],[-85,-77,-68,-80,-100,-110])          # typical 25 MHz birdie, dBFS
def tcxo(lo,pmax=300,w=22.5e3):
    p=np.arange(1,pmax+1); D=p*lo-np.round(p*lo/REF)*REF; m=abs(D)<w; return p[m],D[m]
def spec(z): return abs(np.fft.fft((z-z.mean())*WIN))**2
def look(S,f,tol=3):
    """(dB above local noise, dBFS, exact Hz) of the strongest bin within +-tol of f"""
    k=int(round(f/FS*NS)); r=np.arange(k-tol,k+tol+1); q=r[np.argmax(S[r%NS])]; nb=np.r_[np.arange(k-160,k-20),np.arange(k+20,k+160)]; n=np.median(S[nb%NS])
    a,b,c=(np.log(S[(q+d)%NS]) for d in (-1,0,1)); x=q+.5*(a-c)/(a-2*b+c) if a<b>c else q
    return 10*np.log10(S[q%NS]/n),10*np.log10(S[q%NS]),x*FS/NS
def clean(f,others,gap=25): return len(others)==0 or np.min(abs(others-f))>gap
def total(S):
    f=np.fft.fftfreq(NS,1/FS); m=np.median(S.reshape(240,200),1).repeat(200); h=(S>20*m)&(abs(f)>300)&(abs(f)<22e3)
    for x in (1500.23,3000.47,6000.94,13850.42,1000,2000): h&=abs(abs(f)-x)>7
    return 10*np.log10(1e-13+S[h].sum()/2)
def plan(centre):
    """best centre within +-1 kHz using only the 25 MHz family"""
    L=np.arange(centre-1000,centre+1001,20.); c=np.zeros(len(L)); p=np.arange(1,301); w=10**(level(p)/10)
    for e in (-2.8,-1.4,0): x=np.outer(L+e,p); D=abs(x-np.round(x/REF)*REF); c=np.maximum(c,((D<22e3)&(D>300))@w)
    return L[np.argmin(c)]

def supply(q,b,div=PWMDIV):
    """[harmonic, MHz, dBFS, dB above noise] of supply lines, each at a fixed place in the window clear of 25 MHz birdies, 3 s average"""
    out=[]
    for k in SUPPLY.get(b,()):
        F=k*PWM(div)
        for x in (9700.,-9700.,6100.,-6100.,13100.,-13100.):
            pp,DD=tcxo(F-x)
            if clean(x,np.r_[DD,-DD],60): break
        try: lo,_=q.tune(round(F-x+12000)); 
        except RuntimeError: continue
        if abs(lo-(F-x))>200: continue
        S=np.mean([spec(q.grab(.2 if i==0 else 0)) for i in range(3)],0); snr,lv,_=look(S,F-lo); out.append((k,round(F/1e6,4),round(float(lv),1),round(float(snr),1)))
    return out

def run(q,bands,say=print):
    rng=np.random.default_rng(7); R=dict(firmware=q.fw,audio_api=q.api,bands={}); T=[];C=[];FQ=[];SP=[];TR=[]
    for b in bands:
        a,z=BANDS[b]; fr=[]
        for p in range(3,61):
            for k in range(int(np.ceil(p*a/REF)),int(p*z/REF)+1):
                if np.gcd(p,k)==1: fr.append((p,k))
        B=dict(lines=[],skirt=None); h=n=ch=cn=0; sk=[]
        for p0,q0 in fr[:4]:
            for D0 in (3100.,-4300.):
                try: lo,N=q.tune(round((q0*REF+D0)/p0+12000))
                except RuntimeError as e: say(f"  {b}: {e}"); break
                if abs(lo-(q0*REF+D0)/p0)>getattr(q,'tol',200): say(f"  {b}: the radio did not tune there, band skipped"); break
                S=spec(q.grab()); pp,DD=tcxo(lo); allf=np.r_[DD,-DD]; f=np.fft.fftfreq(NS,1/FS); sk.append(10*np.log10(np.median(S[(abs(f)>100)&(abs(f)<320)]))); SP.append((b,lo,S))
                for p,D in zip(pp,DD):
                    if p>60 or p%p0 or abs(D)<800: continue
                    x=[look(S,s*D) for s in (1,-1)]; hit=max(x)[0]>13; h+=hit; n+=1; B["lines"].append((int(p),round(D,1),round(x[0][1],1),round(x[1][1],1)))
                    if hit: m=max(x); T.append(m[2]-np.sign(m[2])*abs(D)); FQ.append((abs(D),abs(m[2])))
                    for _ in range(3):
                        g=D+rng.choice([-1,1])*rng.uniform(60,500)
                        if abs(g)<23e3 and clean(g,allf) and clean(-g,allf): ch+=max(look(S,g)[0],look(S,-g)[0])>13; cn+=1
        if not n: continue
        B.update(tested=n,seen=int(h),control_tested=cn,control_seen=int(ch),skirt=float(np.median(sk)),strongest=max(max(l[2:]) for l in B["lines"]))
        cv=[]
        for c in (fr[0][1]*REF/fr[0][0]+700,rng.uniform(a+2e3,z-2e3)):       # one bad spot, one random centre
            l1,_=q.tune(round(c+12000)); e1=total(spec(q.grab())); c2=plan(c); l2,_=q.tune(round(c2+12000)); e2=total(spec(q.grab())); cv.append((round(c),round(c2-c),round(float(e1),1),round(float(e2),1)))
        B["supply"]=supply(q,b); B["retune"]=cv; R["bands"][b]=B; TR.append((np.mean(BANDS[b]),B["strongest"],B["skirt"]))
        say(f"{b:4s} 25 MHz family: {h}/{n} predicted birdies seen, {ch}/{cn} at control positions; strongest {B['strongest']:.0f} dBFS; noise near centre {B['skirt']:.0f}")
        if B["supply"]: say("     supply lines: "+"; ".join(f"{f:.4f} MHz "+(f"{l:.0f} dBFS" if n>10 else f"not visible (below {l:.0f})") for k,f,l,n in B["supply"]))
        say("     retuning by <=1 kHz: "+"; ".join(f"centre {c/1e6:.4f} MHz {e1:.0f} -> {e2:.0f} dBFS ({d:+d} Hz)" for c,d,e1,e2 in cv))
    tot=sum(B["tested"] for B in R["bands"].values()); seen=sum(B["seen"] for B in R["bands"].values()); ct=sum(B["control_tested"] for B in R["bands"].values()); cs=sum(B["control_seen"] for B in R["bands"].values())
    if FQ:
        D,m=np.array(FQ).T; k=D>4e3; r=m[k]/D[k]; R["sample_rate_Hz"]=float(FS/np.median(r)) if k.any() else None; R["position_error_Hz"]=float(np.median(np.abs(T)))
    # supply PWM: try every divider of the 168 MHz CPU clock; correct side for p%4, wrong side as control
    def pw(div,side):
        h=n=0
        for b,lo,S in SP:
            pp,DD=tcxo(lo); av=np.r_[DD,-DD]
            for p in (1,3,5,7):
                k0=round(p*lo/PWM(div))
                for k in (k0-1,k0,k0+1):
                    f=(k*PWM(div)-p*lo)*(1 if p%4==1 else -1)*side
                    if 900<abs(f)<22.5e3 and clean(f,av): h+=look(S,f,2)[0]>11; n+=1
        return h,n
    dv=list(range(1380,1501)); sc=[]; 
    for d in dv: h,n=pw(d,1); sc.append(h/max(n,1))
    o=np.argsort(sc)[::-1]; best=dv[o[0]]; h,n=pw(best,1); wr,wn=pw(best,-1); second=sc[o[1]]
    R["pwm"]=dict(divider=best,freq_Hz=PWM(best),seen=int(h),tested=n,wrong_side_seen=int(wr),wrong_side_tested=wn,next_best_rate=float(second)); R["audio_dropouts"]=q.flags
    few=tot<10; A=not few and seen/tot>.5 and seen/tot>5*max(cs,1)/max(ct,1); P=n>5 and h/n>.4 and h/n>1.5*second and h/n>2*wr/max(wn,1); G=[x for B in R["bands"].values() for x in B["retune"]]
    gain=float(np.median([x[2]-x[3] for x in G[::2]])) if G else 0.
    say("\nRESULT"); say(f"1. 25 MHz law      : {'TOO FEW LINES TO JUDGE' if few else 'CONFIRMED' if A else 'NOT CONFIRMED'}  {seen}/{tot} predicted, {cs}/{ct} control"+(f", position error {R['position_error_Hz']:.2f} Hz" if FQ else ""))
    if FQ and R["sample_rate_Hz"]: say(f"2. sample rate     : {R['sample_rate_Hz']:.2f} Hz from the birdies (reference radio 48007.48)")
    say(f"3. supply PWM      : {'CONFIRMED' if P else 'NOT CONFIRMED'}  best 168 MHz/{best} = {PWM(best):.1f} Hz (reference 168 MHz/1444), {h}/{n} seen, wrong side {wr}/{wn}")
    say(f"4. small retuning  : median improvement at bad spots {gain:.0f} dB"); say(f"   audio dropouts {q.flags}"+("" if not q.flags else "  -> repeat the run"))
    R["verdict"]=dict(tcxo_law=bool(A),pwm=bool(P),retune_gain_dB=gain); return R

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--port"); ap.add_argument("--bands",default="60m,40m,30m,20m,17m,15m"); ap.add_argument("--yes",action="store_true"); ap.add_argument("--out",default="qmx_birdie_result.json"); ap.add_argument("--simulate",action="store_true"); ap.add_argument("--simulate-null",action="store_true"); o=ap.parse_args()
    bands=[b for b in o.bands.split(",") if b in BANDS]
    if o.simulate or o.simulate_null: q=Simulated(o.simulate_null)
    else:
        if not o.yes and input("Dummy load connected, other radio programs closed? Receive only, about 5 minutes. [y/N] ").lower()!="y": sys.exit("stopped")
        q=Radio(o.port)
    try: R=run(q,bands)
    finally: q.close()
    json.dump(R,open(o.out,"w"),indent=1,default=float); print("saved",o.out)
