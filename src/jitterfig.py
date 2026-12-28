"""Pictures that explain the noise bands of the audio clock (docs/AUDIO_CLOCK_NOISE.md). Measured values from data/clock_*.csv; drawings and simulations say so.
'maps' needs data/work/noisemap_*.npz and noisefit_*.npz from experiments/clock_noise.py noisemap, bands.
  python src/jitterfig.py      -> docs/fig/jitter_*.png"""
import numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from figures import BL,OR,INK,MUT,GR,rd,clean,save
MCLK=25*117/119
def bare(a): a.set_yticks([]); a.spines[["top","right","left"]].set_visible(False)
def meet():
    fig,(a,b)=plt.subplots(2,1,figsize=(10,6.6),constrained_layout=True,gridspec_kw=dict(height_ratios=[1,1.35])); LO=21.068
    a.axhline(0,color="#999999",lw=1); bare(a); a.set(xlim=(0,166),ylim=(-.75,1.15),xlabel="MHz"); a.set_title("Multiples of the LO (blue, dial 21.080 MHz) and of the audio clock (orange, 24.58 MHz)")
    for p in range(1,8): a.plot([p*LO]*2,[0,.4],color=BL,lw=3); a.text(p*LO,.45,f"{p} × LO",ha="center",fontsize=9)
    for k in range(1,7): a.plot([k*MCLK]*2,[0,-.35],color=OR,lw=3); a.text(k*MCLK,-.41,f"{k} × clock",ha="center",va="top",fontsize=9)
    a.annotate("they meet at 147.48 MHz",(147.48,.65),(100,.92),fontsize=9.5,va="center",arrowprops=dict(arrowstyle="-|>",color=INK))
    R=[r for r in rd("clock_noise_shape") if r["harmonic"]=="6" and float(r["to_kHz"])<=300]; x=[(float(r["from_kHz"])+float(r["to_kHz"]))/14 for r in R]; y=[float(r["extra_noise_dB"]) for r in R]
    b.plot(x,y,"o-",color=BL,lw=2,ms=8,mec="white"); clean(b); b.set(xlabel="distance of the dial from 21.080 MHz, kHz (both sides taken together)",ylabel="extra noise, dB",xlim=(0,38),ylim=(-.3,7)); b.set_title("Measured: the noise rises where they meet")
    b.annotate("dial 21.074 MHz",(5.7,5.1),(9,6.2),fontsize=9.5,va="center",arrowprops=dict(arrowstyle="-|>",color=INK)); b.text(25.5,1.25,"30 kHz away: quiet again",fontsize=9.5)
    save(fig,"jitter_meeting","1. Where the noise is")
def what():
    rng=np.random.default_rng(4); fig,ax=plt.subplots(2,2,figsize=(11,5.4),constrained_layout=True,gridspec_kw=dict(width_ratios=[1.7,1])); n=8; e=np.arange(2*n+1)/2.; j=rng.normal(0,.075,2*n+1); N=1<<16; t=np.arange(N); w=np.hanning(N)
    ph=np.convolve(rng.standard_normal(N+400),np.exp(-np.arange(401)/60.),"valid"); ph*=.22/ph.std()
    for r,(E,p,l) in enumerate(((e,0*ph,"A perfect clock"),(e+j,ph,"A clock with jitter"))):
        a,b=ax[r]; bare(a); a.set(xlim=(-.1,n+.1),ylim=(-.25,1.35)); a.set_xticks([]); a.set_title(l+(": every edge comes exactly on time (grey lines)" if r==0 else ": the edges come a little early or late"))
        for g in e: a.axvline(g,color="#cccccc",lw=1,ymin=.05,ymax=.9)
        a.step(E,np.arange(len(E))%2,where="post",color=BL,lw=2.2)
        s=np.exp(2j*np.pi*.25*t+1j*p)+1e-3*(rng.standard_normal(N)+1j*rng.standard_normal(N)); L=1024; h=np.hanning(L); P=np.mean([abs(np.fft.fft(s[i:i+L]*h))**2 for i in range(0,N-L,L//2)],0); f=np.fft.fftfreq(L)-.25; o=np.argsort(f); P=10*np.log10(P/P.max()); q=abs(f[o])<.06
        b.plot(f[o][q],P[o][q],color=BL,lw=2); bare(b); b.set_xticks([0]); b.set_xticklabels(["clock frequency"]); b.set_ylim(-90,8); b.set_title("Its spectrum: one sharp line" if r==0 else "Its spectrum: the line stands on a hill of noise")
    fig.supxlabel("Drawing, jitter strongly exaggerated; spectra simulated",fontsize=9,color=MUT); save(fig,"jitter_what","2. What jitter is")
def multiples():
    fig,ax=plt.subplots(3,1,figsize=(10,5.6),constrained_layout=True,sharex=True); T=1e3/MCLK; t=np.linspace(0,T,2000)
    for a,k in zip(ax,(1,6,18)):
        a.plot(t,np.sin(2*np.pi*k*t/T),color=BL,lw=2); a.plot(t,np.sin(2*np.pi*k*(t-.6)/T),color=OR,lw=2); bare(a); a.set_ylim(-1.2,1.2)
        a.set_title(("The clock itself, " if k==1 else f"Its {k}th multiple, ")+f"{k*MCLK:.1f} MHz: 0.6 ns is {100*.6*k/T:.0f} % of a cycle".replace("1 % of","1.5 % of" if k==1 else "1 % of"))
    ax[2].set_xlabel("time, ns. Blue: on time. Orange: 0.6 ns late. Calculated"); save(fig,"jitter_multiples","3. The same delay disturbs a high multiple much more")
def together():
    rng=np.random.default_rng(3); sm=lambda:(lambda y:y/y.std())(np.convolve(rng.standard_normal(460),np.hanning(25),"valid")); fig=plt.figure(figsize=(11,7.2),constrained_layout=True); g=fig.add_gridspec(2,2,height_ratios=[1,1.35])
    c=sm(); D=((c+.25*sm(),c+.25*sm(),"If the clock is the cause: they rise and fall together"),(sm(),sm(),"If the causes are separate: no relation"))
    for i,(u,v,l) in enumerate(D):
        a=fig.add_subplot(g[0,i]); a.plot(u+3.2,color=BL,lw=2); a.plot(v-3.2,color=OR,lw=2); bare(a); a.set_xticks([]); a.set_ylim(-7,8); a.set_title(l); a.text(0,6.6,"noise beside the 6th multiple",fontsize=9); a.text(0,-.2,"noise beside the 18th multiple",fontsize=9); a.set_xlabel("time (simulated)")
    a=fig.add_subplot(g[1,:]); R=[r for r in rd("clock_noise_relation") if r["test"]=="with harmonic 18" and float(r["from_kHz"])>=2 and float(r["to_kHz"])<=25]; x=[(float(r["from_kHz"])+float(r["to_kHz"]))/2 for r in R]; y=[100*float(r["share_of_extra_noise"]) for r in R]
    a.plot(x,y,"o-",color=BL,lw=2,ms=8,mec="white"); a.axhline(0,color=MUT,lw=1.5,ls=(0,(4,3))); clean(a); a.set(xlim=(2,25),ylim=(-6,108),xlabel="distance from the clock multiple, kHz",ylabel="common part of the extra noise, %")
    a.text(3.2,y[0]+7,f"{y[0]:.0f} %",ha="center"); a.text(x[-1],y[-1]+4,f"{y[-1]:.0f} %",ha="center"); a.text(13.5,4,"simulated noise without any jitter: 0 to 1 %",color=INK,fontsize=9.5); a.set_title("Measured in the QMX: most of the noise is common to both")
    save(fig,"jitter_together","4. The test: listen beside two multiples at the same time")
def path():
    fig,a=plt.subplots(figsize=(11.5,5.2)); a.set(xlim=(0,115),ylim=(0,52)); a.axis("off"); fig.subplots_adjust(0,0,1,.93)
    def box(x,y,w,h,t,c="#f5f5f5",e="#999999"): a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.25,rounding_size=1",fc=c,ec=e,lw=1.4)); a.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=9.5)
    def arr(p,q,c=INK,ls="-"): a.annotate("",q,p,arrowprops=dict(arrowstyle="-|>",color=c,lw=1.7,ls=ls,shrinkA=0,shrinkB=0))
    a.add_patch(FancyBboxPatch((19,9),76,27,boxstyle="round,pad=0.25,rounding_size=1",fc="white",ec="#999999",lw=1.2,ls=(0,(4,3)))); a.text(20.5,33.4,"inside the CPU",fontsize=9,color=MUT)
    box(2,22,13,9,"25 MHz\nreference"); box(22,22,11,9,"÷ 17"); box(39,22,15,9,"comparator\n1.47 MHz"); box(60,22,16,9,"oscillator\n172 MHz","#fdeee6",OR); box(81.5,22,11,9,"÷ 7 and\noutput pin","#fdeee6",OR); box(100,22,13,9,"ADC, DAC\n24.58 MHz"); box(49,11,15,6,"÷ 117")
    for p,q in ((15.3,21.7),(33.3,38.7),(54.3,59.7),(76.3,81.2),(92.8,99.7)): arr((p,26.5),(q,26.5))
    a.plot([68,68,64.4],[21.7,14,14],color=INK,lw=1.7); a.plot([48.7,46.5],[14,14],color=INK,lw=1.7); arr((46.5,14),(46.5,21.7))
    box(56,41,24,6,"3.3 V supply of the PLL","#fdeee6",OR); arr((68,40.7),(68,31.4),OR); a.text(77,33.4,"1",fontsize=12,color=INK,ha="center"); a.text(94,33.4,"3",fontsize=12,color=INK,ha="center"); a.text(82.5,44,"2",fontsize=12,color=INK,va="center")
    a.text(2,4.4,"Three suspects, orange:   1  the oscillator itself is restless      2  its supply is not clean      3  the output stage adds the error",fontsize=9.5); a.text(2,1.2,"The comparator checks the oscillator 1.47 million times per second and corrects it.",fontsize=9.5,color=MUT)
    save(fig,"jitter_path","7. How the CPU makes the audio clock")
def lines():
    fig,ax=plt.subplots(1,3,figsize=(11,4.3),constrained_layout=True,sharey=True); R=[r for r in rd("clock_lines") if r["clearly_seen"]=="yes" and r["line"]!="harmonic" and int(r["harmonic"])>4]
    for a,n,l in zip(ax,("PLL comparison","supply 116.343 kHz","58.333 kHz timer"),("PLL comparator, 1.47 MHz","Supply converters, 116.3 kHz","Timer, 58.3 kHz")):
        S=[(int(r["harmonic"]),float(r["dB_to_harmonic"])) for r in R if r["line"]==n]; x,y=np.array(S).T; a.plot(x,y,"o",color=BL,ms=8,mec="white",label="measured lines"); m=np.mean(y-20*np.log10(x)); k=np.array([5.5,20]); a.plot(k,m+20*np.log10(k),color=OR,lw=2,label="slope of a pure timing error"); a.plot(k,[y.mean()]*2,color=MUT,lw=1.5,ls=(0,(4,3)),label="slope of a pure strength error")
        a.set_xscale("log"); a.set_xticks([6,8,11,13,18],["6","8","11","13","18"]); a.minorticks_off(); a.set_title(l); a.set_xlabel("multiple of the audio clock")
    ax[0].set_ylabel("line against the clock multiple, dB"); clean(*ax); h,l=ax[0].get_legend_handles_labels(); fig.legend(h,l,loc="outside lower center",ncol=3,frameon=False); save(fig,"jitter_lines","10. Known disturbances, seen beside the clock's multiples")
def overview():
    R=rd("clock_noise_bands"); N={"40m":((7,2),(45,13),(24,7),(41,12),(17,5)),"20m":((7,4),(33,19),(19,11),(31,18)),"17m":((19,14),),"15m":((7,6),(15,13),(23,20))}; fig,ax=plt.subplots(4,1,figsize=(11,11.5),constrained_layout=True)
    for a,b in zip(ax,N):
        S=[r for r in R if r["band"]==b]; x=np.array([float(r["dial_Hz"])/1e6 for r in S]); m=np.array([float(r["measured_dB"]) for r in S]); e=np.array([float(r["expected_dB"]) for r in S]); t=np.array([r["pass"]=="1" for r in S]); top=max(np.sort(m)[-3],e.max())
        a.plot(x,e,color=OR,lw=2,label="expected from the clock frequencies"); a.plot(x[t],m[t],"o",color=BL,ms=4,mec="white",mew=.4,label="measured"); clean(a); a.set(xlim=(x.min(),x.max()),ylim=(-.17*top-.3,top*1.35+.3),ylabel="extra noise, dB"); a.set_title(b.replace("m"," m"))
        for p,k in N[b]:
            c=k*MCLK/p+.012; n=abs(x-c)<.004; a.text(c,max(e[n].max(),np.sort(m[n])[-2])+top*.05,f"{p} × LO = {k} × clock\n{c:.3f}",ha="center",va="bottom",fontsize=8.5)
        z=[float(r["LO_zero_MHz"])+.012 for r in rd("birdie_levels_"+b) if r["family"]=="T" and float(r["max_dBFS"])>-76]; a.plot(z,[-.08*top-.15]*len(z),"^",color=INK,ms=7,label="strongest birdies of the 25 MHz reference")
    ax[-1].set_xlabel("dial, MHz"); h,l=ax[0].get_legend_handles_labels(); fig.legend(h,l,loc="outside lower center",ncol=3,frameon=False); save(fig,"jitter_bands","5. Expected and measured noise at every dial")
def maps():
    import sys; sys.path.insert(0,"src/experiments"); from clock_noise import parts; from matplotlib.colors import LinearSegmentedColormap; import matplotlib.patheffects as pe
    cm=LinearSegmentedColormap.from_list("b",["#ffffff","#a9c9f2",BL,"#0b2f63"]); o=[pe.withStroke(linewidth=3,foreground="white")]
    U=(("15m",7,6),("15m",15,13),("20m",7,4),("20m",19,11)); fig,ax=plt.subplots(4,2,figsize=(12.5,18),constrained_layout=True,sharex=True)
    for (a,e),(b,p,k) in zip(ax,U):
        d=np.load(f"data/work/noisemap_{b}.npz"); q=np.load(f"data/work/noisefit_{b}.npz"); LO=d["lo"]; f=d["f"]; c=k*MCLK*1e6/p; s=np.argsort(LO); s=s[abs(LO[s]-c)<2.5e4]; y=(LO[s]+12000)/1e6; yy=np.linspace(y[0],y[-1],500); fl=q["c"][0]; Q=np.ones((500,len(f)))
        for n,(pp,kk) in enumerate(q["M"]): Q+=sum(u/fl*v for u,v in zip(q["c"][1+4*n:5+4*n],parts(kk,float(q["h0"]),pp*(yy*1e6-12000)-kk*MCLK*1e6,f,float(q["fp"]),float(q["dw"]))))
        for g,Y,Z,t in ((a,y,d["P"][s]/fl,"measured"),(e,yy,Q,"expected, with the sources")):
            im=g.pcolormesh(f/1e3,Y,10*np.log10(Z),cmap=cm,vmin=0,vmax=14,shading="nearest",rasterized=True); g.axvspan(-1.6,1.6,color="#dddddd",lw=0); g.set(xlim=(-23.5,23.5),ylim=(y[0],y[-1])); g.set_title(f"{b.replace('m',' m')}: {t}"); g.yaxis.set_major_formatter(plt.FormatStrFormatter("%.3f"))
        a.set_ylabel("dial, MHz"); B=rd("birdie_levels_"+b); near=[r for r in B if abs(float(r["LO_zero_MHz"])*1e6-c)<2.4e4 and int(r["p"])<=60]; near.sort(key=lambda r:-float(r["max_dBFS"])); lab=[(c/1e6+.012,f"{p} × LO = {k} × clock: noise hill",OR)]
        for x in ([-23.5,-17],[17,23.5]):
            for g in (1,-1): e.plot(x,c/1e6+.012+g*np.array(x)/1e3/p,color=OR,lw=2,path_effects=o)
        for fam,n in (("A",2),("T",3)):
            for r in [r for r in near if r["family"]==fam and (fam=="T" or r["i"]!="0")]:
                P=int(r["p"]); z=float(r["LO_zero_MHz"])+.012; i,j=int(r["i"]),int(r["j"])
                if n==0 or min(abs(z-l[0]) for l in lab)<.0016: continue
                n-=1; ls="-" if fam=="T" else (0,(3,2))
                for g in (1,-1): e.plot([-23.5,23.5],[z-g*.0235/P,z+g*.0235/P],color=INK,ls=ls,lw=1.2,path_effects=o)
                lab.append((z,f"{P} × LO = {i} × 25 MHz"+("" if fam=="T" else f" {'+' if j>0 else '−'} {abs(j)} × ¼ clock")+": line",INK))
        for r in [r for r in B if r["family"]=="S" and int(r["p"])<=3 and float(r["median_dBFS"])>-122]:
            P=int(r["p"]); z=float(r["LO_zero_MHz"])+.012; g=1 if P%4==3 else -1; ys=z+g*np.array([-.0235,.0235])/P
            if ys.max()>y[0]+.004 and ys.min()<y[-1]-.004: e.plot([-23.5,23.5],ys,color=MUT,lw=1.2,ls=(0,(1,1.5)),path_effects=o); xm=next((v for v in (10.,-10.,17.,-17.,-20.,20.) if y[0]+.0015<z+g*v/1e3/P<y[-1]-.0015),10.); e.text(xm,z+g*xm/1e3/P,f"supply, {P} × LO",fontsize=7.5,color=INK,ha="center",va="center",clip_on=True,bbox=dict(fc="white",ec="none",pad=.8,alpha=.85))
        for z,t,_ in lab: e.annotate(t,(1,z),(1.02,z),xycoords=("axes fraction","data"),fontsize=8.5,va="center",color=INK,fontweight="bold" if "hill" in t else "normal")
    for g in ax[-1]: g.set_xlabel("audio frequency = distance from the LO, kHz")
    fig.colorbar(im,ax=ax,location="bottom",shrink=.5,aspect=45,pad=.01,label="noise and lines above a quiet dial, dB"); save(fig,"jitter_maps","6. What the receiver sees around four meeting points")
def dial():
    """why the dip is heard beside the meeting point: the same recordings as waterfall slices and along the dial"""
    import sys; sys.path.insert(0,"src/experiments"); from clock_noise import parts; M=MCLK*1e6; p,k=15,13; db=lambda v:10*np.log10(v)
    d=np.load("data/work/noisemap_15m.npz"); q=np.load("data/work/noisefit_15m.npz"); f=d["f"]; fl=q["c"][0]; model=lambda lo,F:db(1+sum(a/fl*z for n,(pp,kk) in enumerate(q["M"]) if q["c"][1+4*n:5+4*n].any() for a,z in zip(q["c"][1+4*n:5+4*n],parts(int(kk),float(q["h0"]),pp*np.atleast_1d(lo)-kk*M,F,float(q["fp"]),float(q["dw"])))))
    u=(d["lo"]-k*M/p)/1e3; S=np.where(d["ps"]==1)[0]; W=(f>12.2e3)&(f<15.2e3); lev=lambda i:float(db(np.median(d["P"][i,W])/fl)); F=np.linspace(-23e3,23e3,700); fig=plt.figure(figsize=(13,8.8),constrained_layout=True); g=fig.add_gridspec(2,3); T=[]
    for j,(x,t) in enumerate(((-.1,"1  Dial at the meeting point"),(.9,"2  Dial 0.9 kHz higher"),(2.,"3  Dial 2 kHz higher"))):
        i=S[np.argmin(abs(u[S]-x))]; D=p*u[i]; a=fig.add_subplot(g[0,j]); a.axvspan(12.2,15.2,color=OR,alpha=.28,lw=0); m=np.array([np.median(d["P"][i][max(0,n-3):n+4]) for n in range(len(f))]); s=(abs(f)>2000)&(abs(f)<23000); a.plot(f[s]/1e3,db(m[s]/fl),".",color=INK,ms=4.5); a.plot(F/1e3,model(d["lo"][i],F)[0],color=BL,lw=2.2); clean(a)
        if abs(D)<24: a.axvline(D,color=OR,lw=1.8,ls=(0,(4,3)))
        a.set(xlim=(-24,24),ylim=(0,16.5),xlabel="waterfall: distance from the LO, kHz"); a.set_title(f"{t}\nclock line at {D:+.0f} kHz"+("" if abs(D)<24 else ", outside the waterfall")); a.text(11.5,15.4,"you hear the strip",ha="right",va="center",fontsize=9); T.append((u[i],lev(i),j+1)); print(j+1,"line %.1f kHz, heard %.1f dB"%(D,lev(i)))
        if j==0: a.set_ylabel("noise, dB")
    b=fig.add_subplot(g[1,:]); b.axvspan(12.2/p,15.2/p,color=OR,alpha=.28,lw=0); b.axvline(0,color=OR,lw=1.8,ls=(0,(4,3))); v=np.linspace(-5,5,400); b.plot(v,db((10**(model(v*1e3+k*M/p,np.linspace(12.2e3,15.2e3,31))/10)).mean(1)),color=BL,lw=2.2)
    n=[i for i in S if abs(u[i])<5]; b.plot(u[n],[lev(i) for i in n],"o",color=INK,ms=8,mec="white"); clean(b); b.set(xlim=(-5,5),ylim=(0,13),xlabel="dial, distance from the meeting point, kHz",ylabel="noise in the strip you hear, dB"); b.set_title("The same recordings along the dial: one dot per dial. The numbers belong to the three slices above")
    for x,y,t in T: b.annotate(str(t),(x,y),xytext=(0,-26),textcoords="offset points",ha="center",va="center",fontsize=11,fontweight="bold",bbox=dict(boxstyle="circle",fc="white",ec=INK))
    save(fig,"jitter_dial","9. Where you hear the dip: dial 21.315 MHz. Black: measured. Blue: model, fitted to other recordings. Dashed: clock line (top), meeting point (bottom)")
def dense():
    """the four hills in small dial steps, from data/clock_noise_dense.csv"""
    R=rd("clock_noise_dense"); fig,ax=plt.subplots(2,2,figsize=(12.5,8),constrained_layout=True); N={(15,13):"21.315 MHz: 15 × LO meets 13 × clock",(19,11):"14.242 MHz: 19 × LO meets 11 × clock",(7,6):"21.080 MHz: 7 × LO meets 6 × clock",(7,4):"14.058 MHz: 7 × LO meets 4 × clock"}
    for a,((p,k),t) in zip(ax.flat,N.items()):
        S=[r for r in R if (int(r["LO_multiple"]),int(r["clock_multiple"]))==(p,k)]; x,m,e=(np.array([float(r[c]) for r in S]) for c in ("from_centre_kHz","measured_dB","expected_dB")); w=np.array([r["pass"]=="1" for r in S]); L=(-3.2,4.2) if p>7 else (-5,8)
        a.axvline(0,color=OR,lw=1.8,ls=(0,(4,3))); a.axvspan(12.2/p,15.2/p,color=OR,alpha=.28,lw=0); a.plot(x,e,color=BL,lw=2)
        a.plot(x[~w],m[~w],"o",color=INK,ms=4.5,label="measured, first pass"); a.plot(x[w],m[w],"o",mfc="white",mec=INK,ms=4.5,label="measured, second pass"); clean(a); a.set(xlim=L,ylim=(0,13 if k==13 else 8)); a.set_title(t)
        if k==4: a.axvspan(-15.2/21,-12.2/21,color=MUT,alpha=.25,lw=0); a.text(-.65,.35,"21 × LO meets\n12 × clock,\nmirrored",ha="center",va="bottom",fontsize=9)
    for a in ax[:,0]: a.set_ylabel("extra noise in the strip you hear, dB")
    for a in ax[1]: a.set_xlabel("dial, distance from the calculated centre, kHz")
    ax[0,0].legend(frameon=False,loc="lower left"); save(fig,"jitter_dense","11. Our QMX in small dial steps. Black: measured. Blue: calculated, fitted to earlier recordings.\nOrange: calculated centre (dashed) and calculated place of the gap (strip)")
def lopsided():
    """noise above and below the clock line, from data/clock_noise_lopsided.csv"""
    R=rd("clock_noise_lopsided"); fig,ax=plt.subplots(1,2,figsize=(12,4.6),constrained_layout=True)
    for a,(k,t) in zip(ax,((13,"13th multiple of the clock (dial 21.315 MHz)"),(11,"11th multiple of the clock (dial 14.242 MHz)"))):
        v={}
        for r in R:
            if int(r["harmonic"])==k: v.setdefault((float(r["from_kHz"])+float(r["to_kHz"]))/2,[]).append(float(r["extra_noise"]))
        x=np.array(sorted(v)); y=np.array([np.mean(v[i]) for i in x]); top=y.max(); y=y/top*100; n=x<0; u=x>0
        for i in x: a.plot([i]*len(v[i]),np.array(v[i])/top*100,"o",color="#b5b5b5",ms=3.5,label="single results: two passes, two halves of the window" if i==x[0] else None)
        a.plot(-x[n],y[n],color=MUT,lw=1.6,ls=(0,(3,2)),label="left side, mirrored for comparison"); a.plot(x[n],y[n],"-o",color=BL,lw=2,ms=5,mec="white"); a.plot(x[u],y[u],"-o",color=BL,lw=2,ms=5,mec="white",label="measured, average"); a.axvline(0,color=OR,lw=1.8,ls=(0,(4,3)))
        clean(a); a.set(ylim=(0,135),xlim=(-21,21),xlabel="distance from the clock line, kHz"); a.set_title(t); a.text(-.5,3,"clock line",ha="right",fontsize=9)
    ax[0].set_ylabel("extra noise, % of its highest value"); ax[0].legend(frameon=False,loc="upper left",fontsize=9); save(fig,"jitter_lopsided","12. The noise is stronger above the clock line than below it")
def dip():
    R=rd("clock_noise_dip"); fig,ax=plt.subplots(1,3,figsize=(11.5,4.3),constrained_layout=True)
    for a,k in zip(ax,(6,11,13)):
        S=[r for r in R if int(r["harmonic"])==k]; x=[(float(r["from_kHz"])+float(r["to_kHz"]))/2 for r in S]; u,v=(np.array([float(r[f"extra_noise_pass{i}"]) for r in S]) for i in (0,1)); m=(u+v)/2; t=m.max()
        a.plot(x,m/t*100,color=BL,lw=2); a.plot(x,u/t*100,"o",color=BL,ms=6,mec="white",label="first pass"); a.plot(x,v/t*100,"s",color=OR,ms=5.5,mec="white",label="second pass"); a.set_xscale("symlog",linthresh=10,linscale=.8); a.set_xticks([0,5,10,30,100,300],["0","5","10","30","100","300"]); a.minorticks_off(); a.set(ylim=(0,118),xlim=(0,300),xlabel="distance from the clock multiple, kHz"); a.set_title(f"{k}th multiple of the clock")
    ax[0].set_ylabel("extra noise, % of its highest value"); clean(*ax); ax[2].legend(frameon=False,loc="upper right"); ax[1].annotate("less noise close\nto the clock line",(3,45),(1.0,83),fontsize=9.5,arrowprops=dict(arrowstyle="-|>",color=INK)); save(fig,"jitter_dip","8. Right beside the clock line the noise is weaker: the PLL at work")
if __name__=="__main__": meet(); what(); multiples(); together(); path(); lines(); overview(); maps(); dip(); dial(); dense(); lopsided()
