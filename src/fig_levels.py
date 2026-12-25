"""Overview: at which dial each comb closes on the LO, and how strong its strongest line is."""
import csv, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
INK="#191919"; MUT="#666666"; plt.rcParams.update({"font.family":"Segoe UI","font.size":9,"text.color":INK,"axes.labelcolor":MUT,"xtick.color":MUT,"ytick.color":MUT})
B={"60m":(5.25,5.45),"40m":(7.0,7.3),"30m":(10.1,10.15),"20m":(14.0,14.35),"17m":(18.068,18.168),"15m":(21.0,21.45)}
fig,ax=plt.subplots(3,2,figsize=(11,8.6),dpi=140,sharey=True)
for a,(b,(lo,hi)) in zip(ax.flat,B.items()):
    R=[(r["family"],int(r["p"]),float(r["LO_zero_MHz"])+.012,float(r["max_dBFS"])) for r in csv.DictReader(open(f"data/birdie_levels_{b}.csv"))]; R=[r for r in R if lo-.003<=r[2]<=hi+.003]
    for fam,c,l,m in(("A","#9a9a9a","25 MHz mixed with audio clock","s"),("M","#f47230","audio master clock","^"),("T","#257de0","25 MHz harmonics","o")):
        S=[r for r in R if r[0]==fam]
        if S: a.vlines([r[2] for r in S],-115,[r[3] for r in S],color=c,lw=1,alpha=.55); a.plot([r[2] for r in S],[r[3] for r in S],m,color=c,ms=5.5,mec="white",mew=.8,label=l)
    used=[]
    for f,p,x,y in sorted(R,key=lambda r:-r[3]):
        if len(used)==5 or y<-88: break
        if all(abs(x-u)>.1*(hi-lo) for u in used): used.append(x); a.annotate(f"{x:.4f}",(x,y),xytext=(0,6),textcoords="offset points",ha="center",fontsize=8,color=INK)
    a.set_title(b.replace("m"," m"),loc="left",color=INK,fontsize=10.5); a.set(xlim=(lo-.003,hi+.003),ylim=(-115,-52)); a.grid(axis="y",color="#e7e7e7",lw=.8); a.set_axisbelow(True); [s.set_visible(False) for s in a.spines.values()]; a.tick_params(length=0); a.ticklabel_format(useOffset=False)
for a in ax[:,0]: a.set_ylabel("strongest line, dBFS")
for a in ax[-1]: a.set_xlabel("dial at which the comb closes on the LO, MHz")
h,l=ax[0,1].get_legend_handles_labels(); H={}
for a in ax.flat:
    for x,y in zip(*a.get_legend_handles_labels()): H[y]=x
fig.legend(H.values(),H.keys(),loc="upper right",ncol=3,frameon=False,bbox_to_anchor=(.99,.975)); fig.suptitle("Bad dial spots of the QMX, dummy load",x=.012,ha="left",fontsize=13,color=INK); fig.tight_layout(rect=(0,0,1,.965)); fig.savefig("docs/fig/fig_levels.png")
