"""Weak lines beside the audio clock harmonics: comparison frequency of the CPU's audio PLL (25 MHz/17), supply converters, 58.333 kHz timer.
And: does CPU load by CAT queries change the noise? Receive only, dummy load.
  python src/experiments/clock_lines.py rec     4.5 minutes on the radio -> data/work/mclk_lines.npz
  python src/experiments/clock_lines.py eval    -> data/clock_lines.csv
Each line is looked for at two dials, far from all other known birdies. A timing error of the clock grows in proportion to the number of
the harmonic (slope 1), an amplitude error does not (slope 0)."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import csv, threading, numpy as np
FS=48007.4837; MCLK=25e6*117/119; LINE={"harmonic":0.,"PLL comparison":25e6/17,"58.333 kHz timer":168e6/2880,"supply 116.343 kHz":168e6/1444}
def jobs():
    from residual import lines
    J=[]
    for p,k in ((7,6),(15,13),(21,18),(7,4),(19,11),(21,12)):
        for n,d in LINE.items():
            for s in ((1,) if d==0 else (1,-1)):
                F=k*MCLK+s*d; c=[]
                for D in range(3000,17001,250):
                    for g in (1,-1):
                        dial=round((F+g*D)/p)+12000; lo=dial-12000; f=p*lo-F
                        if not(20.96e6<dial<21.46e6 or 13.96e6<dial<14.36e6): continue
                        q=np.array([x[0] for x in lines(lo) if abs(x[0]-f)>1 and abs(x[0]+f)>1]); q=(q+FS/2)%FS-FS/2; c.append((min(abs(q-f).min(),abs(q+f).min()),dial))
                if not c: print("outside the bands:",k,n,s); continue
                c.sort(reverse=True); b=next((x for x in c if abs(x[1]-c[0][1])*p>2500),c[1]); J+=[(p,k,n,s,c[0][1]),(p,k,n,s,b[1])]
    return J
def record():
    from qmx import QMX
    J=jobs(); rng=np.random.default_rng(21); meta=[];lo=[];Z=[];Q=[];ZQ=[];n=[0]
    with QMX() as q:
        q.log=open("data/work/mclk_noise_pll.csv","a",buffering=1)
        if q.ask("Q9")!="Q91" or q.ask("TQ")!="TQ0": raise SystemExit("unexpected state")
        for i in rng.permutation(len(J)):
            r=q.tune(J[i][4]); fl=q.flags; z=q.grab(2*48000,.2)
            if q.pll()!=r or q.flags!=fl: print("discarded",J[i]); continue
            meta.append([str(x) for x in (*J[i],*(float(v) for v in r))]); Z.append(z)
        for rep in range(8):
            for dial in rng.permutation([21081570,21140000]):
                for poll in rng.permutation([0,1]):
                    r=q.tune(int(dial)); fl=q.flags; stop=threading.Event()
                    def ask():
                        while not stop.is_set(): q.ask("FA"); q.ask("PL"); n[0]+=2
                    t=threading.Thread(target=ask)
                    if poll: t.start()
                    z=q.grab(2*48000,.25); stop.set()
                    if poll: t.join()
                    if q.pll()!=r or q.flags!=fl: print("discarded",dial,poll); continue
                    Q.append((rep,dial,poll)); ZQ.append(z)
        print("kept",len(Z),"of",len(J),"and",len(ZQ),"of 32; CAT answers",n[0],"dropouts",q.flags)
    np.savez("data/work/mclk_lines.npz",meta=np.array(meta),iq=np.array(Z),pmeta=np.array(Q),piq=np.array(ZQ))
def evaluate():
    d=np.load("data/work/mclk_lines.npz"); R={}; old={"carrier":"harmonic","pfd":"PLL comparison","58":"58.333 kHz timer","116":"supply 116.343 kHz"}
    for m,z in zip(d["meta"],d["iq"]):
        p,k,n,s=int(m[0]),int(m[1]),old.get(m[2],m[2]),int(m[3]); lo=float(m[5].replace("np.float64(","").rstrip(")")); f=p*lo-k*MCLK-s*LINE[n]
        N=len(z); t=np.arange(N)/FS; w=np.hanning(N); w/=w.sum(); z=(z-z.mean())*w; A=lambda x:abs(np.sum(z*np.exp(-2j*np.pi*x*t))); B=[]
        for g in (1,-1):
            o=np.arange(-3,3.01,.1); a=np.array([A(g*f+x) for x in o]); nb=np.sqrt(np.mean([A(g*f+x)**2 for x in (-61,-47,-38,-29,-21,-13,13,21,29,38,47,61)])); i=a.argmax(); B.append((20*np.log10(a[i]),20*np.log10(a[i]/nb),g*o[i]))
        R.setdefault((n,k,p,s),[]).append(max(B))
    ref={k:np.mean([x[0] for x in v]) for (n,k,p,s),v in R.items() if n=="harmonic"}; T=[]; G={}
    for (n,k,p,s),v in sorted(R.items()):
        ok=all(x[1]>11 and abs(x[2])<.35 for x in v); rel=np.mean([x[0] for x in v])-ref[k]; ps=2*10**(rel/20)/(2*np.pi*k*MCLK)*1e12
        T.append((n,k,p,"" if n=="harmonic" else "+" if s>0 else "-",f"{(k*MCLK+s*LINE[n])/1e6:.6f}",*(f"{x[0]:.1f}" for x in v),*(f"{x[1]:.1f}" for x in v),f"{max(abs(x[2]) for x in v):.1f}","yes" if ok else "no","" if n=="harmonic" else f"{rel:.1f}","" if n=="harmonic" else f"{ps:.0f}"))
        if ok and n!="harmonic" : G.setdefault(n,{}).setdefault(k,[]).append(rel)
    with open("data/clock_lines.csv","w",newline="") as g: csv.writer(g).writerows(["line harmonic LO_multiple side MHz level_1_dBFS level_2_dBFS over_noise_1_dB over_noise_2_dB largest_frequency_error_Hz clearly_seen dB_to_harmonic timing_shift_ps_peak".split()]+T)
    for t in T: print(*t)
    for n,q in G.items():
        u=[(k,10*np.log10(np.mean(10**(np.array(v)/10)))) for k,v in sorted(q.items()) if k!=4 and k!=12]; print(n,"slope %.2f"%np.polyfit(20*np.log10([a for a,_ in u]),[b for _,b in u],1)[0],"(harmonics 6, 11, 13, 18)")
    L=1024; w=np.hanning(L); f=np.fft.fftfreq(L,1/FS); q=d["pmeta"]
    fl=lambda z:10*np.log10(np.median((np.mean([abs(np.fft.fft((z[i:i+L]-z.mean())*w))**2 for i in range(0,len(z)-L+1,L//2)],0)/(w@w)/FS)[(abs(f)>3000)&(abs(f)<20000)])); v=np.array([fl(z) for z in d["piq"]])
    for dial in (21081570,21140000):
        x=np.array([v[(q==(r,dial,1)).all(1)][0]-v[(q==(r,dial,0)).all(1)][0] for r in range(8)]); print(dial,"noise with CAT queries minus without: %+.3f +- %.3f dB"%(x.mean(),x.std(ddof=1)/np.sqrt(len(x))))
if __name__=="__main__": {"rec":record,"eval":evaluate}[sys.argv[1]]()
