"""Explanatory figures of the documents, from data/*.csv only (except 'examples', which needs data/work/examples.npz).
  python src/figures.py path birth rise divider slow drift vco image centre supply examples      -> docs/fig/*.png"""
import csv, sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
BL,OR,INK,MUT,GR="#257de0","#f47230","#191919","#666666","#e7e7e7"
plt.rcParams.update({"font.family":["Segoe UI","DejaVu Sans"],"font.size":10,"text.color":INK,"axes.edgecolor":"#999999","axes.labelcolor":MUT,"xtick.color":MUT,"ytick.color":MUT,"axes.titlesize":10.5,"axes.titlelocation":"left"})
B=["60m","40m","30m","20m","17m","15m"]; sp=lambda b:b.replace("m"," m"); rd=lambda n:list(csv.DictReader(open(f"data/{n}.csv"))); lin=lambda x:10**(np.asarray(x,float)/10); db=lambda x:10*np.log10(x)
def clean(*A):
    for a in A: a.grid(color=GR,lw=.8); a.set_axisbelow(True); a.spines[["top","right"]].set_visible(False)
def save(fig,n,title,**k): fig.suptitle(title,x=.012,ha="left",fontsize=12.5); fig.savefig(f"docs/fig/{n}.png",dpi=130); plt.close(fig); print(n)
def path():
    fig,a=plt.subplots(figsize=(11.5,6.1)); a.set(xlim=(0,115),ylim=(0,61)); a.axis("off"); fig.subplots_adjust(0,0,1,.93)
    def box(x,y,w,h,t,c="#ffffff",e="#999999",s=9.5): a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.25,rounding_size=1",fc=c,ec=e,lw=1.3)); a.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=s)
    def arr(p,q,c=MUT,ls="-",lw=1.6): a.annotate("",q,p,arrowprops=dict(arrowstyle="-|>",color=c,lw=lw,ls=ls,shrinkA=0,shrinkB=0))
    y=33
    for x,w,t in ((2,12,"antenna\nsocket"),(18,15,"input filters"),(37,15,"mixer\n(switch)"),(56,15,"preamplifier"),(75,15,"ADC\n48 kHz"),(94,15,"USB, PC\nor CPU")): box(x,y,w,9,t,"#f5f5f5")
    for x in (14.3,33.3,52.3,71.3,90.3): arr((x,y+4.5),(x+3.4,y+4.5),INK)
    box(37,16,15,9,"synthesizer\nLO"); arr((44.5,25.3),(44.5,32.7),INK); a.text(45.5,28.4,"switches the mixer\n4 times per LO cycle",fontsize=8.5,color=MUT,va="center")
    box(8,16,17,9,"25 MHz\nreference","#e4effb",BL); arr((25.3,20.5),(36.7,20.5),INK)
    arr((25.3,18),(36.7,18),BL,(0,(4,3))); a.text(31,13.6,"1 via the shared\nsupply (suspected)",fontsize=8.5,color=BL,ha="center",va="center")
    box(75,16,15,9,"audio clocks\n24.58, 6.145 MHz","#e4effb",BL,9); arr((82.5,25.3),(82.5,32.7),INK); arr((74.7,24.5),(52.5,33),BL,(0,(4,3))); a.text(66.5,24.6,"2 into the mixer\n(path unknown)",fontsize=8.5,color=BL,ha="center",va="top")
    box(18,50,24,8,"supply converters\n116.34 kHz and multiples","#e4effb",BL,9); arr((34,49.7),(35.2,38.4),BL); a.text(36.6,46.3,"3 at the mixer input: proven;\n   by wire or magnetically: open",fontsize=8.5,color=BL,va="center")
    box(94,50,15,8,"USB 1 kHz,\nfirmware 1.5 kHz","#e4effb",BL,9); arr((101.5,49.7),(86,42.4),BL,(0,(4,3))); a.text(93,46,"4",fontsize=8.5,color=BL,ha="right")
    a.text(2,5.5,"1  25 MHz harmonics, up to −62 dBFS        2  audio clock lines, up to −80, and noise bands        3  supply lines, about −90        4  fixed tones, −106 and below",fontsize=9)
    a.text(2,1.8,"solid blue: entry point shown by measurement      dashed blue: suspected",fontsize=9,color=MUT); save(fig,"path","Where the birdies come from")
def birth():
    fig,(a,b)=plt.subplots(2,1,figsize=(9.5,5.2),constrained_layout=True,gridspec_kw=dict(height_ratios=[1.15,1]))
    LO=14.2862; a.set(xlim=(0,108),ylim=(-.62,1.0)); a.axhline(0,color="#999999",lw=1); a.set_yticks([]); a.spines[["top","right","left"]].set_visible(False)
    for q in range(1,5): a.plot([25*q]*2,[0,-.3],color=OR,lw=3); a.text(25*q,-.36,f"{q} × 25",ha="center",va="top",color=INK,fontsize=9)
    for p in range(1,8): a.plot([p*LO]*2,[0,.38],color=BL,lw=3); a.text(p*LO,.42,f"{p} × LO",ha="center",fontsize=9)
    a.set_title("Multiples of the LO (blue, 14.2862 MHz) and of the 25 MHz reference (orange)"); a.annotate("almost equal: 100.0034 and 100 MHz",(100,.52),(62,.82),fontsize=9.5,arrowprops=dict(arrowstyle="-|>",color=INK)); a.set_xlabel("MHz")
    d=7*LO*1e3-1e5; b.set(xlim=(-24,24),ylim=(0,1.5)); b.set_yticks([]); b.spines[["top","right","left"]].set_visible(False)
    for k in range(1,7):
        for s in (-1,1): b.plot([s*k*d]*2,[0,1/k**.5],color=BL,lw=3); b.text(s*k*d,1/k**.5+.05,f"p={7*k}",ha="center",fontsize=8.5)
    b.axvline(0,color="#999999",lw=1); b.text(0,1.28,"LO",ha="center",color=MUT); b.set_title("What the receiver shows: tones at ±3.4 kHz, and at twice, three times … that distance from 14, 21 … × LO"); b.set_xlabel("distance from the LO, kHz (heights are only symbolic)"); save(fig,"birth","How a birdie is born")
def rise():
    P={}
    for b in B:
        for r in rd("birdie_levels_"+b):
            if r["family"]=="T": P.setdefault(int(r["i"]),{}).setdefault(b,[]).append((float(r["LO_zero_MHz"]),float(r["median_dBFS"])))
    fig,(a,b2)=plt.subplots(1,2,figsize=(11,4.4),constrained_layout=True); X=[];Y=[]
    for q,D in P.items():
        L=sorted(tuple(np.median(l,0)) for l in D.values())
        if len(L)<3: continue
        x=np.array([l[0] for l in L]); y=np.array([l[1] for l in L]); X+=list(np.log10(x)-np.log10(x).mean()); Y+=list(y-y.mean())
        a.plot(x,y,"-",color=BL,lw=.7,alpha=.25)
    s=np.dot(X,Y)/np.dot(X,X); xx=np.array([5.2,21.5]); a.plot(xx,-96+s*np.log10(xx/5.2),color=OR,lw=2.5); a.text(5.3,-66,f"orange: average slope,\n{s:.0f} dB per factor of ten",color=INK,ha="left"); a.set_xscale("log"); a.set_xticks([5,7,10,14,21],["5","7","10","14","21"]); a.minorticks_off(); a.set(xlabel="LO, MHz",ylabel="level, dBFS",title="Each line: the same harmonic of 25 MHz on several bands")
    F=np.array([(q*25,max(v[1] for l in D.values() for v in l)) for q,D in P.items()]); m=F[:,0]<3000; b2.plot(F[m,0],F[m,1],"o",ms=5,color=BL,mec="white",mew=.7); b2.axvspan(375,450,color=OR,alpha=.2,lw=0); b2.text(480,-60,"375 to 450 MHz: strongest on most bands"); b2.set(xlabel="frequency of the 25 MHz harmonic, MHz",ylabel="strongest level on any band, dBFS",title="Which harmonics matter",ylim=(None,-56)); clean(a,b2); save(fig,"rise","Birdies get stronger on the higher bands"); print("slope",s,len(X))
def divider():
    R=rd("divider_test"); fig,ax=plt.subplots(1,3,figsize=(11,3.9),constrained_layout=True,sharey=True)
    for a,b in zip(ax,("40m","20m","15m")):
        for r,c,l in ((0,BL,"N divisible by 4"),(2,OR,"other even N")): S=[x for x in R if x["band"]==b and int(x["N"])%4==r]; a.plot([float(x["VCO_MHz"]) for x in S],[float(x["birdie_power_dBFS"]) for x in S],"o",color=c,mec="white",ms=7,label=l)
        a.set_title(f"{sp(b)}, LO {float(S[0]['LO_Hz'])/1e6:.4f} MHz"); a.set_xlabel("synthesizer's internal oscillator, MHz")
    ax[0].set_ylabel("power of all birdies, dBFS"); ax[0].set_ylim(-75,-45); ax[0].legend(frameon=False,loc="lower left"); clean(*ax); save(fig,"divider","Same LO made with many dividers: the birdies hardly change, except far below 600 MHz")
def slow():
    R=rd("slow_motion"); fig,ax=plt.subplots(1,3,figsize=(11,3.7),constrained_layout=True)
    for a,b in zip(ax,("40m","20m","15m")):
        t=[float(r[b+"_time_ns"]) for r in R]; a.plot(t,[float(r[b+"_I_1e-6"]) for r in R],color=BL,lw=1.8,label="I"); a.plot(t,[float(r[b+"_Q_1e-6"]) for r in R],color=OR,lw=1.8,label="Q"); a.set_title(sp(b)); a.set_xlabel("LO edge against 25 MHz edge, ns"); a.set_xlim(0,max(t))
    ax[0].set_ylabel("receiver output, millionths of full scale"); ax[0].legend(frameon=False,ncol=2); clean(*ax); save(fig,"slow_motion","The disturbance itself, seen in slow motion")
def drift():
    R=rd("warmup_and_stability"); fig,ax=plt.subplots(1,2,figsize=(11,4.1),constrained_layout=True)
    for lo,hi,c,n,ls in ((6,8,"#999999","40 m","-"),(13,15,BL,"20 m","-"),(17,19,OR,"17 m","-"),(20,22,INK,"15 m","--")):
        S=np.array([(float(r["minutes_since_power_on"]),float(r["level_change_dB"]),float(r["phase_change_deg"])) for r in R if lo<float(r["LO_MHz"])<hi]); t=S[:,0]; ed=np.r_[np.geomspace(1.5,60,13),np.arange(150,300,12)]
        for a,k in zip(ax,(1,2)):
            P=[(np.median(t[s]),np.median(S[s,k])) for s in ((t>=u)&(t<v) for u,v in zip(ed,ed[1:])) if s.sum()>1]; P=np.array(P); g=np.where(np.diff(np.log(P[:,0]))>.8)[0]
            for q in np.split(P,g+1): a.plot(q[:,0],q[:,1],ls,color=c,lw=2,label=n if q is np.split(P,g+1)[0] or q[0,0]==P[0,0] else None)
    for a,y in zip(ax,("level, dB","phase, degrees")): a.set_xscale("log"); a.set_xticks([2,5,10,20,50,100,200],["2","5","10","20","50","100","200"]); a.minorticks_off(); a.set_xlabel("minutes since power-on (no recording between the two parts)"); a.set_title("Typical change of "+y+", against the end")
    ax[1].legend(frameon=False); clean(*ax); save(fig,"warmup","Warm-up after eight hours off, then stable")
def vco():
    R=rd("vco_scan"); fig,ax=plt.subplots(2,3,figsize=(11,6),constrained_layout=True,sharey=True); O={}
    for a,b in zip(ax.flat,B):
        fw={};X=[]
        for r in R:
            if r["band"]==b and r["setting"]=="firmware": fw.setdefault((r["run"],r["dial_no"]),[]).append(lin(r["total_dBFS"])); O[b]=float(r["VCO_MHz"])
        for r in R:
            k=(r["run"],r["dial_no"])
            if r["band"]==b and r["setting"]=="test" and k in fw: X.append((float(r["VCO_MHz"]),float(r["total_dBFS"])-db(np.mean(fw[k])),int(r["N"])%4,int(r["N"])))
        X=np.array(X); a.axhline(0,color=INK,lw=1); a.axvspan(530,600,color="#999999",alpha=.18,lw=0); a.axvspan(900,925,color="#999999",alpha=.18,lw=0); a.axvline(O[b],color=OR,lw=2); a.plot(X[:,0],X[:,1],"o",ms=3.5,color=BL,alpha=.3,mew=0)
        ed=np.arange(535,940,40); P=np.array([(np.mean(X[s,0]),np.median(X[s,1])) for s in ((X[:,0]>=u)&(X[:,0]<v) for u,v in zip(ed,ed[1:])) if s.sum()>3]); a.plot(P[:,0],P[:,1],color=BL,lw=2.5); a.set(title=sp(b),ylim=(-10,10),xlim=(530,925)); print(b,len(X)," ".join("%.0f:%+.1f"%tuple(v) for v in P))
    for a in ax[:,0]: a.set_ylabel("birdie power against\nthe firmware's setting, dB")
    for a in ax[1]: a.set_xlabel("internal oscillator (VCO), MHz")
    clean(*ax.flat); save(fig,"vco_scan","Which oscillator frequency is best?  Orange: what the firmware uses. Grey: outside the data sheet range. Line: median")
def image():
    R=rd("image_test"); fig,a=plt.subplots(figsize=(8.6,3.9),constrained_layout=True)
    for i,(l,n) in enumerate((("5.2355","60 m, 5.2355 MHz"),("7.2133","40 m, 7.2133 MHz"),("10.1219","30 m, 10.1219 MHz"))):
        for d,c,k,t in ((-.13,BL,"4k","N divisible by 4"),(.13,OR,"4k+2","other even N")):
            v=np.array([float(r["image_dB"]) for r in R if r["line_MHz"]==l and r["class"]==k]); a.plot(v,i+d+np.linspace(-.07,.07,len(v)),"o",ms=5,color=c,alpha=.5,mew=0,label=t if i==0 else None); a.plot([np.median(v)]*2,[i+d-.12,i+d+.12],color=INK,lw=2.5); a.text(np.median(v),i+d+(.14 if d>0 else -.14),"%.0f"%np.median(v),ha="center",va="bottom" if d>0 else "top",fontsize=9)
    a.set_yticks(range(3),[ "60 m, 5.2355 MHz","40 m, 7.2133 MHz","30 m, 10.1219 MHz"],color=INK); a.set_ylim(-.45,2.75); a.set_xlabel("mirror image against the line itself, dB (left is better)"); a.legend(frameon=False,ncol=2,loc="upper left"); clean(a); a.grid(axis="y",visible=False); save(fig,"image_test","Mirror image: on 30 m the output divider matters")
def centre():
    R=rd("centre_noise"); fig,a=plt.subplots(figsize=(8.6,4),constrained_layout=True)
    for k,c,l,d in (("int",BL,"PLL and divider whole numbers",-.2),("frac",OR,"same LO, PLL fractional",0),("near",INK,"1.7 Hz beside a whole-number setting",.2)):
        for i,b in enumerate(B):
            v=[float(r["energy_3kHz_dBFS"]) for r in R if r["band"]==b and r["setting"]==k]; a.plot([i+d]*len(v),v,"o",ms=6,color=c,alpha=.6,mew=0,label=l if i==0 else None); a.plot([i+d-.08,i+d+.08],[np.median(v)]*2,color=c,lw=2.5); print(b,k,len(v),"%.1f"%np.median(v))
    a.set_xticks(range(6),[sp(b) for b in B]); a.set_ylabel("noise within 3 kHz of the LO, dBFS"); a.legend(frameon=False,loc="upper left",fontsize=9); a.set_ylim(None,-76); clean(a); a.grid(axis="x",visible=False); save(fig,"centre_noise","Noise in the centre: a whole-number PLL does not lower it")
def examples(fn="data/work/examples.npz",out="examples"):
    """two dials: firmware LO, better LO, firmware LO with the suppressor. Also prints the numbers for docs/BIRDIES.md"""
    import subprocess, os, tempfile; from explain import spectrum, FS
    d=np.load(fn); n=list(d["name"]); fig,ax=plt.subplots(2,3,figsize=(12,6.2),constrained_layout=True,sharex=True,sharey=True); t=tempfile.mkdtemp()
    for r,(k,lab,tone) in enumerate((("ft8","A: dial 14.0741 MHz",32),("bad","B: dial 14.2982 MHz",28))):
        i,j=n.index(k+"_firmware"),n.index(k+"_better"); z=d["iq"][i]; N,a,b,c=(int(v) for v in d["reg"][i][1:]); A,O=os.path.join(t,"i.cf32"),os.path.join(t,"o.cf32"); z.astype(np.complex64).tofile(A)
        print(subprocess.run([os.path.abspath("src/cpp/run_file.exe"),A,O,str(N),str(a),str(b),str(c),"10"],capture_output=True,text=True).stdout.strip()); m=8*48007; T=[]
        for col,(x,ti,lo) in enumerate(((z,"as the radio tunes",d["reg"][i][0]),(d["iq"][j],"better LO, %+.0f Hz"%(d["reg"][j][0]-d["reg"][i][0]),d["reg"][j][0]),(np.fromfile(O,np.complex64),"birdies subtracted",d["reg"][i][0]))):
            f,P,Nz=spectrum(x[-m:]); ok=(abs(f)>2500)&(abs(f)<22500); L=ok&(P>Nz*20)&(P>=np.roll(P,1))&(P>np.roll(P,-1)); T.append(db(P[L].sum()+1e-20)); s=len(f)//3000; q=len(f)//s*s; g=ax[r,col]; g.axvspan(12.3,14.7,color=OR,alpha=.22,lw=0); g.plot(f[:q].reshape(-1,s).mean(1)/1e3,db(P[:q].reshape(-1,s).max(1)),color=BL,lw=.9); g.set_title((lab+", " if col==0 else "")+ti)
            pas=ok&(f>12300)&(f<14700); h=np.where(pas)[0][np.argmax(P[pas])]; print(lab,ti,"LO %.3f total %.1f strongest %.1f in passband %.1f dBFS at %.1f Hz (USB %.1f)"%(lo,T[-1],db(P[ok].max()),db(P[h]),f[h],f[h]-12000))
    ax[0,0].text(13.5,-62,"what you\nhear in USB",ha="center",fontsize=8.5,color=INK); ax[0,0].set(ylim=(-140,-55),xlim=(-24,24))
    for g in ax[1]: g.set_xlabel("distance from the LO, kHz")
    for g in ax[:,0]: g.set_ylabel("level, dBFS")
    clean(*ax.flat); save(fig,out,"Two dials with a dummy load: birdies as they are, avoided, and subtracted")
def supply():
    """change of each line with the backlight off, on 9 V, and back on 12 V"""
    R=list(csv.DictReader(open("data/supply_and_backlight.csv"))); fig,ax=plt.subplots(1,3,figsize=(12,4.6),constrained_layout=True,sharey=True,gridspec_kw={"width_ratios":(6,5,8)})
    for g,(fam,ti) in zip(ax,(("T","25 MHz family"),("S","Supply lines, 116 kHz multiples"),("U","58.333 kHz lines"))):
        L=[r for r in R if r["family"]==fam]; ref=[(float(r["12V_a_dBFS"])+float(r["12V_b_dBFS"]))/2 for r in L]; x=np.arange(len(L))
        for k,c,m,la,dx in (("12V_again","#999999","s","back on 12 V",-.2),("backlight_off",BL,"o","backlight off",0),("9V",OR,"D","9 V power bank",.2)): g.plot(x+dx,[float(r[k+"_dBFS"])-a for r,a in zip(L,ref)],m,color=c,ms=7,mec="white",label=la)
        g.axhspan(-1,1,color="#e7e7e7",alpha=.6,lw=0,zorder=0); g.set_xticks(x,["%s\n%s"%(("%.0f"%float(r["source_MHz"])) if fam=="T" else "%.2f"%float(r["source_MHz"]),"%+.0f k"%(float(r["tone_Hz"])/1e3)) if fam=="T" else "%.2f"%float(r["source_MHz"]) for r in L],fontsize=8.5,rotation=0 if fam=="T" else 45); g.set_title(ti); g.set_xlabel("frequency of the source, MHz")
    ax[0].set_ylabel("change against 12 V, dB"); ax[0].legend(loc="lower left",frameon=False); clean(*ax.flat); save(fig,"supply_and_backlight","Supply and backlight change the supply lines, not the strong birdies")
if __name__=="__main__":
    for n in sys.argv[1:]: globals()[n]()
