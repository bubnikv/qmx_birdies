import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from hough import spectra, peaks
from model import *
INK,INK2,GRID,AX="#191919","#666666","#e7e7e7","#c2c2c2"; BLUE,ORANGE="#257de0","#f47230"
plt.rcParams.update({"font.family":"Segoe UI","font.size":10,"text.color":INK,"axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"axes.edgecolor":AX,"axes.spines.top":False,"axes.spines.right":False,"figure.facecolor":"white"})
SEQ=LinearSegmentedColormap.from_list("b",["#ffffff","#cce3fd","#84b9f3","#338ced","#1b64be","#0e3d7e"])
def waterfall(fn,out,title,note):
    d=np.load(fn); L=d['meta'][:,1]; o=np.argsort(L,kind="stable"); S=np.array([spectra(z) for z in d['iq']])[o]; L=L[o]
    S=S.reshape(len(L),-1,8).max(2); f=np.linspace(-FS/2,FS/2,S.shape[1])/1e3
    fig,ax=plt.subplots(figsize=(10,5.4)); e=L-L.mean(); y=np.r_[e[0]-1.5,(e[1:]+e[:-1])/2,e[-1]+1.5]; keep=np.r_[True,np.diff(L)>.1]
    yy=e[keep]; ed=np.r_[yy[0]-1.5,(yy[1:]+yy[:-1])/2,yy[-1]+1.5]
    m=ax.pcolormesh(np.r_[f-.0234,f[-1]+.0234],ed,S[keep],cmap=SEQ,vmin=-118,vmax=-75,rasterized=True)
    ax.set_xlabel("Baseband frequency, kHz (LO at 0, dial frequency at +12)"); ax.set_ylabel(f"LO change, Hz (centre {L.mean()/1e6:.6f} MHz)")
    ax.axvline(12,color=INK2,lw=.8,ls=(0,(4,3))); ax.text(12.15,ed[-1],"dial",va="bottom",color=INK2,fontsize=9)
    fig.text(.065,.965,title,fontsize=13,weight="bold",va="top"); fig.text(.065,.915,note,fontsize=9.5,color=INK2,va="top")
    c=fig.colorbar(m,ax=ax,pad=.02); c.set_label("dBFS"); c.outline.set_visible(False); fig.subplots_adjust(top=.83,left=.085,right=.99,bottom=.11); fig.savefig(out,dpi=140); plt.close(fig)
def bands():
    fig,axs=plt.subplots(3,2,figsize=(11,8),sharey=True)
    for ax,b in zip(axs.flat,("60m","40m","30m","20m","17m","15m")):
        d=np.load(f"data/work/sweep_{b}.npz"); L=d['meta'][1:,1]; y=[]
        for z in d['iq'][1:]:
            f,a,e=peaks(z,12); m=abs(f)>1700; y.append(a[m].max() if m.any() else -112)
        x=(L+12e3)/1e6; y=np.array(y); ax.vlines(x,-112,y,color=BLUE,lw=1); ax.set_title(b,loc="left",fontsize=11,weight="bold",color=INK)
        ax.set_ylim(-112,-55); ax.grid(axis="y",color=GRID,lw=.8); ax.set_axisbelow(True); ax.margins(x=.01); i=np.argmax(y); ax.annotate(f"{x[i]:.3f} MHz, {y[i]:.0f}",(x[i],y[i]),xytext=(4,2),textcoords="offset points",fontsize=9,color=INK2,ha="left" if i<len(x)*.75 else "right"); ax.ticklabel_format(useOffset=False)
    for ax in axs[-1]: ax.set_xlabel("Dial frequency, MHz")
    for ax in axs[:,0]: ax.set_ylabel("dBFS")
    fig.text(.06,.985,"Strongest birdie anywhere in the 48 kHz window, firmware LO, 50 Ω load",fontsize=13,weight="bold",va="top"); fig.text(.06,.955,"One sample per kHz of dial. Lines closer than 1.7 kHz to the LO are left out. Noise floor is about -128 dBFS per bin.",fontsize=9.5,color=INK2,va="top")
    fig.tight_layout(rect=(0,0,1,.93)); fig.savefig("docs/fig/bands.png",dpi=140); plt.close(fig)
def compare():
    from eval_exp import metrics
    d=np.load("data/work/validate.npz"); M=d['meta']; iq=d['iq']; B=d['bands']; r=[]
    for k in range(0,len(M),2):
        if M[k+1][1]>0: r.append((M[k][0]/1e6,B[k//2],*[max(-112,np.nan_to_num(metrics(iq[k+o])[1],nan=-112)) for o in (0,1)]))
    r.sort(); fig,ax=plt.subplots(figsize=(10,11)); y=np.arange(len(r))[::-1]
    a=np.array([t[2] for t in r]); c=np.array([t[3] for t in r]); ax.hlines(y,np.minimum(a,c),np.maximum(a,c),color=AX,lw=1.5,zorder=1)
    ax.scatter(a,y,s=46,color=ORANGE,zorder=3,edgecolor="white",lw=1.5,label="Firmware LO"); ax.scatter(c,y,s=46,color=BLUE,zorder=3,edgecolor="white",lw=1.5,label="Clean LO set with PL")
    ax.set_yticks(y,[f"{t[0]:.4f}  {t[1]}" for t in r],fontsize=8.5); ax.set_xlabel("Strongest birdie more than 1 kHz from the LO, dBFS"); ax.grid(axis="x",color=GRID,lw=.8); ax.set_axisbelow(True); ax.set_ylim(-1,len(r)); ax.legend(frameon=False,loc="lower right",bbox_to_anchor=(1,1.0),ncol=2)
    fig.text(.02,.985,"Clean LO choice against the firmware's LO",fontsize=13,weight="bold",va="top"); fig.text(.02,.962,"Same dial areas, LO moved by at most 5 kHz, 50 Ω load. -112 means nothing found.",fontsize=9.5,color=INK2,va="top")
    fig.tight_layout(rect=(0,0,1,.95)); fig.savefig("docs/fig/clean_lo.png",dpi=140); plt.close(fig)
if __name__=="__main__":
    w=sys.argv[1:]
    if "bands" in w: bands()
    if "compare" in w: compare()
    if "slow" in w:
        waterfall("data/work/slow_14074000.npz","docs/fig/slow_14074.png","14.074 MHz tuned in 1.5 Hz steps: every birdie has its own integer slope","51 dwells. Vertical lines do not move with tuning. A real signal would move 1 Hz per Hz and look vertical here.")
        waterfall("data/work/slow_21441300.npz","docs/fig/slow_21441.png","21.4413 MHz tuned in 1.7 Hz steps","51 dwells. Slopes +7 to beyond +100 Hz per Hz of LO, mirrored about the LO.")
