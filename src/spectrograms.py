"""Annotated spectrograms from the fine sweeps: dial against audio offset from the LO, 10 Hz dial steps. python src/spectrograms.py [names]"""
import sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
REF=25e6; FS=REF*117/(17*28*128); MCLK=REF*117/119; PWM=168e6/1444
CM=LinearSegmentedColormap.from_list("b",["#ffffff","#cfe0fa","#86b1f0","#257de0","#0d3f80","#04162e"]); INK="#191919"; MUT="#666666"
plt.rcParams.update({"font.family":"Segoe UI","font.size":9,"text.color":INK,"axes.edgecolor":"#e7e7e7","axes.labelcolor":MUT,"xtick.color":MUT,"ytick.color":MUT})
T={"40m":"40 m, worst spot 7.1549 MHz","20m":"20 m, worst spot 14.2977 MHz","15m":"15 m, worst spot 21.4406 MHz","ft8":"20 m, FT8 segment 14.0744 MHz","17m":"17 m, worst spot 18.1370 MHz"}
for name in sys.argv[1:] or T:
    d=np.load(f"data/work/fine_{name}.npz"); M,Z=d["meta"],d["iq"]; n=Z.shape[1]; w=np.blackman(n); w/=w.sum()
    S=np.fft.fftshift(abs(np.fft.fft((Z-Z.mean(1,keepdims=True))*w,axis=1)),axes=1); f=np.fft.fftshift(np.fft.fftfreq(n,1/FS)); S=S[:,:n//4*4].reshape(len(S),-1,4).max(2); f=f[:n//4*4].reshape(-1,4).mean(1); P=20*np.log10(S+1e-9)
    dial,lo=M[:,0]/1e6,M[:,1]; fig,ax=plt.subplots(figsize=(11,7.6),dpi=140); im=ax.pcolormesh(f/1e3,dial,P,cmap=CM,vmin=-125,vmax=-75,shading="nearest",rasterized=True)
    got=[]
    for fam,ps,F in(("25 MHz",range(1,131),REF),("MCLK",range(1,41),MCLK),("supply",(1,3,5),PWM)):
        for p in ps:
            k=np.round(p*lo.mean()/F); y=p*lo-k*F
            for s in(1,-1):
                ok=(abs(y)<23500)&(abs(y)>250)
                if ok.sum()<25: continue
                j=np.where(ok)[0]; L=np.median([P[i,max(0,np.argmin(abs(f-s*y[i]))-1):np.argmin(abs(f-s*y[i]))+2].max() for i in j[::5]])
                got.append((L,fam,p,int(k),s,y,j))
    got.sort(key=lambda g:-g[0]); used=[]
    for L,fam,p,k,s,y,j in got:
        if L<-112 or len(used)>=16: break
        c=[i for i in j if all(abs(s*y[i]/1e3-a)>5.6 or abs(dial[i]-b)>.00016 for a,b in used) and abs(y[i])<20500 and abs(dial[i]-dial.mean())<.00185]
        if not c: continue
        i=min(c,key=lambda i:abs(dial[i]-dial.mean()-(.0015 if len(used)%2 else -.0015))); used.append((s*y[i]/1e3,dial[i])); ax.annotate(f"{p}·LO − {k}·{fam}" if s>0 else f"{k}·{fam} − {p}·LO",(s*y[i]/1e3,dial[i]),xytext=(5 if y[i]*s<0 else -5,0),textcoords="offset points",ha="left" if y[i]*s<0 else "right",fontsize=7.5,color=INK,va="center",bbox=dict(fc="white",ec="none",alpha=.82,pad=1))
    ax.axvline(12,color="#f47230",lw=1); ax.text(12.15,dial[-1]-.00005,"the dial (LO + 12 kHz)",color=INK,fontsize=8,va="top",bbox=dict(fc="white",ec="none",alpha=.82,pad=1))
    ax.set(xlabel="audio frequency = offset from the LO, kHz",ylabel="dial, MHz",xlim=(-24,24)); ax.ticklabel_format(useOffset=False,style="plain"); ax.yaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%.4f"))
    ax.set_title(f"QMX birdies, {T[name]}: dummy load, 10 Hz dial steps",loc="left",fontsize=12,color=INK); cb=fig.colorbar(im,pad=.015); cb.set_label("line level, dBFS"); cb.outline.set_visible(False); [x.set_visible(False) for x in ax.spines.values()]
    fig.tight_layout(); fig.savefig(f"docs/fig/fig_spectrogram_{name}.png"); plt.close(fig); print(name,[(round(float(g[0])),g[1],g[2],g[3],g[4]) for g in got[:8]])
