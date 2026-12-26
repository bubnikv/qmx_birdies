"""Strong stations outside the band: how much the QMX input filters hold back, and what is left. A calculation, not a measurement. -> docs/fig/strong_filters.png, docs/fig/strong_levels.png
Values: 20 m low-pass filter (180 p, 330 p, 180 p, 27 p trap, 60 p diode bus) and 20/17 m input filter (68 p, 1.15 uH) of the QMX+ as given by Dan, KE9ELM; coils 546 nH from the Chebyshev design they
resemble. ASSUMED: the filters of the other bands are the same filter scaled in frequency; switches 10 ohm; detector 50 to 250 ohm."""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
db=lambda x:20*np.log10(np.abs(x)+1e-15)
G={"60 / 40 m":(10.2,6.2),"30 / 20 m":(20.,12.),"17 / 15 m":(30.,19.5)}   # low-pass cut-off, resonance of the input filter, MHz
def loss(f,g,R=100.):
    """voltage at the detector relative to the generator, dB; f in MHz"""
    f=np.atleast_1d(np.asarray(f,float)); fc,f0=G[g]; k=20/fc; s=2j*np.pi*f*1e6; one=np.ones_like(s); zero=0*s
    sh=lambda Y:np.array([[one,zero],[Y,one]]); se=lambda Z:np.array([[one,Z],[zero,one]]); m=lambda A,B:np.einsum("ijn,jkn->ikn",A,B)
    L=546e-9*k; trap=1/(1/(s*L)+s*27e-12*k); X=130.; Lb=X/(2*np.pi*f0*1e6); Cb=1/(2*np.pi*f0*1e6*X)
    M=se(50*one)
    for e in (sh(s*180e-12*k),se(trap),sh(s*330e-12*k),se(s*L+2),sh(s*(180e-12*k+60e-12)),se(2+1/(s*1e-9)+20+s*Lb+1/(s*Cb))): M=m(M,e)
    return db(1/(M[0,0]+M[0,1]/R))
rel=lambda f,dial,g:[float(loss(f,g,R)[0]-loss(dial,g,R)[0]) for R in (50.,250.)]
ST=-20.   # dBm, a strong broadcast station in the evening on a full-size antenna (assumed)
#      name, dial MHz, station MHz, filter group, response of detector/ADC to it relative to the dial (dB), certain?
W=[("Mirror image, station in the band",7.17,7.146,"60 / 40 m",-37,"measured"),
   ("3rd LO harmonic: 40 m hears 13 m broadcast",7.17,3*7.158,"60 / 40 m",20*np.log10(1/3),"theory"),
   ("2nd LO harmonic: 40 m hears 20 m",7.10,2*7.088,"60 / 40 m",20*np.log10(1/2)-6,"guess"),
   ("5th LO harmonic: 15 m hears FM radio",21.10,5*21.088,"17 / 15 m",20*np.log10(1/5),"theory"),
   ("25 MHz sideband of the LO: 40 m hears 16 m broadcast",7.14,25-7.128,"60 / 40 m",-65,"upper limit"),
   ("ADC clock 6.145 MHz: 17 m hears 25 m broadcast",18.10,18.088-6.145,"17 / 15 m",-80,"guess"),
   ("ADC clock 6.145 MHz: 15 m hears 19 m broadcast",21.40,21.388-6.145,"17 / 15 m",-80,"guess")]
noise=lambda f,c,d:-174+c-d*np.log10(f)+10*np.log10(2400)   # ITU-R P.372 man-made noise, 2.4 kHz
if __name__=="__main__":
    print("filter loss relative to the dial, detector 50 / 250 ohm")
    for g,(d,fs) in {"60 / 40 m":(7.1,(1,3.7,6,9.6,11.8,14.2,15.4,17.7,21.6,35.5,98)),"30 / 20 m":(14.1,(1,3.7,7.3,9.6,11.8,15.4,17.7,21.6,28.2,42.3,98)),"17 / 15 m":(21.1,(1,3.7,7.3,9.6,11.8,14.2,15.4,17.7,42.2,63.3,98))}.items():
        print(g,"dial",d,"; ".join("%g: %.0f/%.0f"%((x,)+tuple(rel(x,d,g))) for x in fs))
    T=[]
    for n,d,f,g,r,c in W:
        a=rel(f,d,g); lo,hi=sorted(a); T.append((n,d,f,lo,hi,r,ST+r+lo,ST+r+hi,noise(d,72.5,27.7),noise(d,53.6,28.6),c)); print("%-55s dial %6.2f station %7.3f filter %4.0f..%4.0f receiver %4.0f -> %5.0f..%5.0f dBm; band noise %4.0f / %4.0f  %s"%T[-1])
    ip3=-123+1.5*85; print("IP3 from Sherwood %.0f dBm; two stations at %.0f dBm in the pass band: %.0f dBm; each weakened 10 dB: %.0f dBm"%(ip3,ST,3*ST-2*ip3,3*(ST-10)-2*ip3))
    plt.rcParams.update({"font.family":"sans-serif","font.size":10,"text.color":"#191919","axes.edgecolor":"#999999","axes.labelcolor":"#666666","xtick.color":"#666666","ytick.color":"#666666"})
    BC=[(5.9,6.2),(7.2,7.45),(9.4,9.9),(11.6,12.1),(13.57,13.87),(15.1,15.83),(17.48,17.9),(21.45,21.85)]; HAM={"60 / 40 m":[(5.35,5.37),(7.,7.2)],"30 / 20 m":[(10.1,10.15),(14.,14.35)],"17 / 15 m":[(18.07,18.17),(21.,21.45)]}
    f=np.logspace(0,np.log10(120),900); fig,ax=plt.subplots(3,1,figsize=(8.6,8),sharex=True,constrained_layout=True)
    for a,g in zip(ax,G):
        d=np.mean(HAM[g][1])
        for x,y in BC: a.axvspan(x,y,color="#f47230",alpha=.28,lw=0)
        a.axvspan(88,108,color="#f47230",alpha=.28,lw=0)
        for x,y in HAM[g]: a.axvspan(x,max(y,x*1.008),color="#257de0",alpha=.25,lw=0)
        A=loss(f,g,50)-loss(d,g,50)[0]; B=loss(f,g,250)-loss(d,g,250)[0]; a.fill_between(f,A,B,color="#257de0",alpha=.35,lw=0); a.plot(f,(A+B)/2,color="#257de0",lw=2)
        a.set_xscale("log"); a.set_xlim(1,120); a.set_ylim(-80,8); a.set_yticks([-80,-60,-40,-20,0]); a.grid(color="#e7e7e7"); a.set_axisbelow(True); a.spines[["top","right"]].set_visible(False); a.set_title(g+" filters",loc="left",fontsize=10.5,color="#191919"); a.set_ylabel("dB")
    ax[0].text(1.05,-70,"orange: broadcast bands (right: FM radio)\nblue stripes: the bands you listen to",color="#666666",va="center",fontsize=9)
    ax[2].set_xticks([1,2,5,10,20,50,100],["1","2","5","10","20","50","100"]); ax[2].set_xlabel("frequency of the station, MHz")
    fig.suptitle("The input filters hardly weaken neighbouring broadcast bands (calculated)",x=.01,ha="left",fontsize=12); fig.savefig("docs/fig/strong_filters.png",dpi=130); plt.close(fig)
    fig,a=plt.subplots(figsize=(8.6,4.4),constrained_layout=True)
    for i,t in enumerate(T[::-1]):
        a.plot([t[9],t[8]],[i,i],color="#d9d9d9",lw=11,solid_capstyle="butt",zorder=1); m=(t[6]+t[7])/2
        if t[7]-t[6]>1.5: a.plot(t[6:8],[i,i],color="#257de0",lw=4,solid_capstyle="round",zorder=2)
        a.plot(m,i,"o",ms=9,mfc="#257de0" if t[10] in("measured","theory") else "white",mec="#257de0",mew=2,zorder=3)
    a.set_yticks(range(len(T)),[t[0] for t in T[::-1]],color="#191919",fontsize=9); a.set_xlabel("equivalent level at the dial, dBm"); a.grid(axis="x",color="#e7e7e7"); a.set_axisbelow(True); a.spines[["top","right","left"]].set_visible(False); a.tick_params(axis="y",length=0)
    fig.suptitle("What a -20 dBm station leaves on your dial (calculated)\ngrey: band noise, quiet rural to residential; open circles: guess or upper limit",x=.01,ha="left",fontsize=11); fig.savefig("docs/fig/strong_levels.png",dpi=130)
