"""Turn the recordings of 26 December 2026 in data/work/ into the small tables data/*.csv that src/figures.py and the documents use.
  python src/experiments/export.py vco | image | centre | scope | divider | drift | samples | states"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.append(os.path.dirname(os.path.abspath(__file__)))  # shared modules in src/
import csv, re, numpy as np
from model import FS, REF
B=["60m","40m","30m","20m","17m","15m"]; db=lambda x:10*np.log10(np.maximum(x,1e-20))
def save(fn,head,rows):
    with open("data/"+fn,"w",newline="") as f: w=csv.writer(f); w.writerow(head); w.writerows(rows)
    print(fn,len(rows),"rows")
def vco():
    rows=[]
    for run in "abc":
        fn=f"data/work/vcoeval_{run}.npz"
        if not os.path.exists(fn): continue
        d=np.load(fn)
        for m,x in zip(d["M"],d["X"]): rows.append([run,B[int(m[0])],int(m[1]),"firmware" if m[2]==1 else "test","%.1f"%m[4],int(m[5]),"%.1f"%(m[4]*m[5]/1e6),*["%.1f"%db(v) for v in (x[0],x[1])],int(x[3]),*["%.1f"%db(v) for v in (x[5],x[6],x[7],x[8])]])
    save("vco_scan.csv",["run","band","dial_no","setting","LO_Hz","N","VCO_MHz","total_dBFS","strongest_dBFS","lines","below_1200MHz_dBFS","1200_to_2200MHz_dBFS","above_2200MHz_dBFS","noise_dBFS_per_Hz"],rows)
def image():
    rows=[]
    for l in open("data/work/quadtest_long.log"):
        m=re.match(r"(\S+) \| (\S+) \| (4k\S*)\s+N=\s*(\d+)\s+(\S+) image\s+(\S+) \(noise\s+(\S+)\)",l)
        if m: rows.append([m[1],m[2],m[4],m[3],m[5],m[6],m[7]])
    save("image_test.csv",["line_MHz","line_offset_Hz","N","class","line_dBFS","image_dB","noise_dB"],rows)
def centre():
    from centre import report
    R,_,K=report("a"); save("centre_noise.csv",["band","setting","LO_Hz","N","PLL_integer","density_3Hz","density_10Hz","density_100Hz","density_1kHz","floor","energy_3kHz_dBFS","half_energy_width_Hz"],[[B[int(r[0])],K[int(r[1])],"%.1f"%r[2],int(r[3]),int(r[4]),*["%.1f"%v for v in r[5:11]],"%.0f"%r[13]] for r in R])
def scope():
    d=np.load("data/work/scopes_a.npz"); M,L,iq=d["meta"],d["len"],d["iq"]; e=np.cumsum(L); ng=400; cols=[]; head=[]
    for p,q in ((7,2),(7,4),(7,6)):
        i=next(i for i in range(len(M)) if M[i,0]==0 and M[i,1]==p and M[i,2]==q and M[i,3]==250); z=iq[e[i]-L[i]:e[i]]; D=p*M[i,5]-q*REF
        n=len(z); t=np.arange(n)/FS; w=np.hanning(n); w/=w.sum(); K=int(22500//abs(D)); k=np.r_[-K:0,1:K+1]; c=np.array([np.sum((z-np.sum(z*w))*w*np.exp(-2j*np.pi*kk*D*t)) for kk in k])
        W=(np.exp(2j*np.pi*np.outer(np.arange(ng)/ng,k))@c)[::-1]; j=int(np.argmax(abs(W))); W=np.roll(W,ng//4-j); tau=np.arange(ng)/ng/(q*25e6)*1e9; b={2:"40m",4:"20m",6:"15m"}[q]
        cols+=[tau,W.real*1e6,W.imag*1e6]; head+=[b+"_time_ns",b+"_I_1e-6",b+"_Q_1e-6"]; print(b,"D %.2f Hz, LO %.3f, N %d"%(D,M[i,5],M[i,6]))
    save("slow_motion.csv",head,[["%.3f"%v for v in r] for r in np.array(cols).T])
def divider():
    d=np.load("data/work/scopes_a.npz"); M,L,iq=d["meta"],d["len"],d["iq"]; e=np.cumsum(L); rows=[]
    for i in range(len(M)):
        if M[i,0]==1 and M[i,3]==250 and M[i,1]==7: z=iq[e[i]-L[i]:e[i]]; rows.append([{2:"40m",4:"20m",6:"15m"}[int(M[i,2])],"%.1f"%M[i,5],int(M[i,6]),"%.1f"%(M[i,5]*M[i,6]/1e6),"%.2f"%db(np.mean(abs(z-z.mean())**2))])
    save("divider_test.csv",["band","LO_Hz","N","VCO_MHz","birdie_power_dBFS"],rows)
def drift():
    import coldstart as cs
    n=24000; tc=(np.arange(n)-n/2)/FS; w=np.hanning(n); w/=w.sum(); T0=1798263384.211; S=[]
    for a,b in (("data/work/cold.csv","data/work/cold.bin"),):      # cold0 (first 100 s) holds other LOs than its labels say: not used
        R=[r for r in csv.reader(open(a)) if len(r)>8 and r[0]!="round"]; X=np.memmap(b,np.uint8,"r"); m=min(len(R),len(X)//(n*6)); print(a,len(R),"rows",len(X)/(n*6),"dwells"); S+=[(r,X,i) for i,r in enumerate(R[:m])]
    def iq(X,i): a=np.array(X[i*n*6:(i+1)*n*6]).reshape(-1,3).astype(np.int32); v=((a[:,0]|a[:,1]<<8|a[:,2]<<16)^0x800000)-0x800000; return (v[0::2]+1j*v[1::2])/8388608
    J={}
    for s in S:
        r=s[0]
        if r[1]!="spot": J.setdefault(tuple(r[1:5]),[]).append(s)
    rows=[]
    for key,L in J.items():
        p,q=int(key[1]),int(key[2]); C=[];k=None;E0={}
        for r,X,i in L:
            lo=float(r[6]); D=p*lo-q*REF; K=min(int(22000//abs(D)),60)
            if k is None: k=np.r_[1:K+1,-(np.r_[1:K+1])]
            z=iq(X,i)
            if r[6] not in E0: E0={r[6]:np.exp(-2j*np.pi*np.outer(k*D,tc))*w}
            C.append(E0[r[6]]@(z-z.mean()))
        A=np.array(C); ref=np.mean([A[-1]],0); s=abs(ref)>10**(-98/20)
        if s.sum()<3: continue
        x=np.linspace(-np.pi,np.pi,4097)[:-1]; E=np.exp(-1j*np.outer(x,k[s]))
        for (r,_,_),a in zip(L,A):
            a=a[s]; b=ref[s]; t=x[np.argmax((E@(a*np.conj(b))).real)]
            for _ in range(12): u=a*np.conj(b)*np.exp(-1j*k[s]*t); t+=np.sum(k[s]*u.imag)/np.sum(k[s]**2*abs(a*b))
            a=a*np.exp(-1j*k[s]*t); u=a/b; rows.append(["%.2f"%((float(r[5])-T0)/60),f"{p}/{q}","%.3f"%(float(r[6])/1e6),int(s.sum()),"%.3f"%np.median(20*np.log10(abs(u))),"%.2f"%np.degrees(np.median(abs(np.angle(u)))),"%.1f"%db(np.sum(abs(a-b)**2)/np.sum(abs(b)**2))])
    save("warmup_and_stability.csv",["minutes_since_power_on","comb_p/q","LO_MHz","lines","level_change_dB","phase_change_deg","total_change_dB"],sorted(rows,key=lambda r:float(r[0])))
def samples(fn="data/work/examples.npz",out="data/samples"):
    """10 s of three recordings as 24 bit WAV, and index.csv with the registers"""
    import wave
    d=np.load(fn); rows=[]
    for k,what in (("ft8_firmware","example A of docs/BIRDIES.md, 100 Hz above the FT8 frequency"),("bad_firmware","example B, beside one of the worst spots"),("supply_40m","harmonics of the switching supply at 7.0970 MHz")):
        i=list(d["name"]).index(k); z=d["iq"][i][:480000]; v=np.round(np.c_[z.real,z.imag]*8388608).clip(-8388608,8388607).astype("<i4"); b=np.frombuffer(v.tobytes(),np.uint8).reshape(-1,4)[:,:3].tobytes()
        with wave.open(f"{out}/{k}.wav","wb") as w: w.setnchannels(2); w.setsampwidth(3); w.setframerate(48000); w.writeframes(b)
        r=d["reg"][i]; rows.append([k+".wav",int(d["dial"][i]),*(int(x) for x in r[1:]),"%.4f"%r[0],what])
    with open(out+"/index.csv","w",newline="") as f: w=csv.writer(f); w.writerow(["file","dial","N","a","b","c","LO_Hz","content"]); w.writerows(rows)
def states(names=("asis1","asis2","dim","batt","back12"),heads=("12V_a","12V_b","backlight_off","9V","12V_again")):
    """level of each line in each state of supply and backlight"""
    from states import jobs,level,lines,U,S,REF
    J=jobs(); D=[np.load(f"data/work/state_{n}.npz") for n in names]
    with open("data/supply_and_backlight.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["family","source_MHz","tone_Hz"]+[h+"_dBFS" for h in heads]+["noise_dBFS"])
        for i,j in enumerate(J):
            for side in (0,1):
                R=[level(d["iq"][i],lines(j,d["lo"][i])[side]) for d in D]
                if min(p-n for p,n in R[:2])<12: continue
                w.writerow([j[0],"%.4f"%(j[1]*{"U":U,"S":S,"T":REF}[j[0]]/1e6),"%.0f"%lines(j,D[0]["lo"][i])[side]]+["%.1f"%p for p,n in R]+["%.1f"%np.median([n for p,n in R])])
if __name__=="__main__":
    for a in sys.argv[1:]: globals()[a]()
