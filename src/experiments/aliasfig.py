"""docs/fig/aliasing.png: measured fall-off past the band edge, and shape of 'folded' lines against ordinary ones."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from model import FS, wrap
B,O,I,G2,GR="#257de0","#f47230","#191919","#666666","#e7e7e7"
z=np.load("data/work/alias_levels.npz"); T,M,L=z["T"],z["M"],z["L"]; h=np.load("data/work/shape.npz"); G=h["G"]
fig,(a,b)=plt.subplots(1,2,figsize=(12,4.8),facecolor="white")
for p,F,c,n in ((28,16*25e6,B,"harmonic 28 on 20m"),(14,12*25e6,O,"harmonic 14 on 15m")):
    m=np.isin(T,["edge","stage","coarse"])&(M[:,0]==p)&(abs(M[:,2])<240e3)&(abs(wrap(M[:,2]))>1500)&(abs(abs(wrap(M[:,2]))-3000)>15); x=abs(M[m,2])/1e3; y=L[m].max(1)-L[(T=="ref")&(M[:,0]==p)].max(1).mean(); a.plot(x,y,".",ms=6,color=c,label=n)
a.axvspan(2*FS/1e3-22,2*FS/1e3+22,color=GR,zorder=0); a.text(2*FS/1e3,-52,"weak spot around\n96 kHz: about -65 dB",ha="center",color=I,fontsize=9)
a.text(190,-64,"nothing found:\nmeasurement limit",color=G2,fontsize=9,ha="center"); a.set_xlabel("Offset from the receiver centre (kHz)"); a.set_ylabel("Level relative to in-band (dB)"); a.set_title("Signals past the band edge fold back only very weakly",loc="left",fontsize=11,color=I); a.legend(frameon=False,fontsize=9,loc="upper right")
R=np.median(h["R"],0); A=h["A"]
b.fill_between(G,A.min(0),A.max(0),color=O,alpha=.15,lw=0,label="same, range of 8 lines")
b.plot(G,np.median(A,0),"o-",lw=2,ms=6,color=O,label="lines near multiples of 6.145 MHz (median)"); b.plot(G,R,"o-",lw=2,ms=6,color=B,label="ordinary 25 MHz lines (median of 145)")
b.axhline(0,color=G2,lw=1.2,ls="--",label="expected if folded in the ADC (flat)"); b.set_ylim(-14,4.5)
b.set_xlabel("Offset from zero, or from the multiple of 6.145 MHz (kHz)"); b.set_ylabel("Level relative to each line's peak (dB)"); b.set_title("'Folded' birdies droop like ordinary ones",loc="left",fontsize=11,color=I); b.legend(frameon=False,fontsize=9,loc="lower center")
for x in (a,b):
    x.grid(color=GR,lw=.8); x.set_axisbelow(True); x.tick_params(colors=G2)
    for s in ("top","right"): x.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("docs/fig/aliasing.png",dpi=110)
