"""Step-by-step pictures for BIRDIES.md (which, sides), FIRMWARE_PROPOSAL.md (fw_*), SUPPRESSOR.md (sup_*) and job 7 of HANDOFF.md (tinysa).
Titles say what is measured, calculated or simulated. which, sides, fw_shift, fw_live and sup_start need recordings in data/work.
  python src/explainfig.py [names]      -> docs/fig/*.png"""
import sys, os, subprocess, tempfile, numpy as np, matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from figures import BL,OR,INK,MUT,GR,clean,save
FS=25e6*117/(17*28*128); PWM=168e6/1444
CM=LinearSegmentedColormap.from_list("b",["#ffffff","#cfe0fa","#86b1f0","#257de0","#0d3f80","#04162e"])
def spec(z,n):
    """level of the strongest line in groups of bins, dBFS"""
    w=np.blackman(len(z)); w/=w.sum(); S=np.fft.fftshift(abs(np.fft.fft((z-z.mean())*w))); f=np.fft.fftshift(np.fft.fftfreq(len(z),1/FS)); m=len(z)//n*n
    return f[:m].reshape(-1,n).mean(1)/1e3,20*np.log10(S[:m].reshape(-1,n).max(1)+1e-9),20*np.log10(np.median(S[:m].reshape(-1,n),1)+1e-9)
def ex(k):
    d=np.load("data/work/examples.npz"); i=list(d["name"]).index(k); return d["iq"][i],d["reg"][i],int(d["dial"][i])
def long(b,lo,hi):
    d=np.load(f"data/work/long0_{b}.npz"); M=d["meta"]; s=np.where((M[:,0]>=lo)&(M[:,0]<=hi))[0]; x=(d["hi"][s].astype(np.int32)*256+d["lo"][s])/2.**23
    return M[s,0],M[s,1],x[...,0]+1j*x[...,1]
def tag(a,x,y,t,**k): a.text(x,y,t,fontsize=9,color=INK,bbox=dict(fc="white",ec="none",alpha=.85,pad=1.5),**k)
def which():
    fig,ax=plt.subplots(2,2,figsize=(12,9.4),constrained_layout=True); ax=ax.ravel()
    d=np.load("data/work/fine_20m.npz"); P=[spec(z,16) for z in d["iq"]]; ax[0].pcolormesh(P[0][0],d["meta"][:,0]/1e6,[p[1] for p in P],cmap=CM,vmin=-120,vmax=-75,shading="nearest",rasterized=True)
    ax[0].set_title("A  25 MHz reference: strongly tilted lines on both sides\n4 kHz of dial are shown here, 40 in the others")
    for a,b,lo,hi,v,t in ((ax[1],"40m",7.088e6,7.128e6,(-125,-90),"B  Supply: one line, no mirror image,\nstays at one radio frequency"),(ax[2],"15m",21.295e6,21.335e6,(-143,-122),"C  Audio clock: a whole area becomes noisy"),(ax[3],"40m",7.02e6,7.06e6,(-132,-108),"D  Fixed tones: upright lines,\nthe dial does not move them")):
        D,L,Z=long(b,lo,hi); P=[spec(z,480 if a is ax[2] else 120) for z in Z]; a.pcolormesh(P[0][0],D/1e6,[p[2 if a is ax[2] else 1] for p in P],cmap=CM,vmin=v[0],vmax=v[1],shading="nearest",rasterized=True); a.set_title(t)
        if a is ax[1]: a.annotate("7.0970 MHz",((61*PWM-L[len(L)//3])/1e3,D[len(D)//3]/1e6),xytext=(-70,-22),textcoords="offset points",ha="right",bbox=dict(fc="white",ec="none",pad=1.5),fontsize=9.5,arrowprops=dict(arrowstyle="-|>",color=INK))
        if a is ax[3]:
            q=np.median([p[1] for p in P],0); print("fixed tones",[(round(float(P[0][0][i]),2),round(float(q[i]))) for i in range(1,len(q)-1) if q[i]>np.median(q)+5 and q[i]>=max(q[i-1],q[i+1])])
    for a in ax: a.set(xlim=(-24,24),xlabel="distance from the LO, kHz",ylabel="dial, MHz"); a.ticklabel_format(useOffset=False,style="plain"); a.yaxis.set_major_formatter("{x:.4f}" if a is ax[0] else "{x:.3f}"); a.axvline(12,color=OR,lw=1.2)
    tag(ax[0],12.3,d["meta"][:,0].max()/1e6-.0003,"your dial",va="top")
    save(fig,"which","Which birdie is this? Measured, dummy load; darker is stronger, each picture has its own scale")
def sides():
    fig,ax=plt.subplots(2,1,figsize=(10.5,6.4),constrained_layout=True,sharex=True,sharey=True)
    for a,k,t in zip(ax,("ft8_firmware","supply_40m"),("25 MHz birdies, dial 14.0741 MHz: the strong lines have a partner at the same distance on the other side","Supply lines, dial 7.1000 MHz: no partner of similar strength")):
        z,r,dial=ex(k); f,P,_=spec(z[-8*48007:],100); a.plot(f,P,color=BL,lw=1); a.axvline(0,color=MUT,lw=1,ls=(0,(4,3))); a.set_title(t); a.set_ylabel("level, dBFS")
        if k[0]=="f":
            for y in (6.4,12.83,19.2):
                l=[P[abs(f-s*y)<.15].max() for s in (-1,1)]; print(k,y,np.round(l,1)); a.annotate("",(-y,max(l)+4),(y,max(l)+4),arrowprops=dict(arrowstyle="<->",color=OR,lw=1.5))
        else:
            for m in range(55,66):
                y=(m*PWM-r[0])/1e3
                if abs(y)<23: l=[P[abs(f-s*y)<.15].max() for s in (1,-1)]; print(m,round(y,2),np.round(l,1)); a.text(y,l[0]+4,f"{m*PWM/1e6:.4f} MHz",ha="center",fontsize=9.5); a.annotate("nothing similar here",(-y,-128),(-y,-98),ha="center",fontsize=9.5,arrowprops=dict(arrowstyle="-|>",color=INK))
    ax[0].set(ylim=(-140,-52),xlim=(-24,24)); ax[1].set_xlabel("distance from the LO, kHz"); clean(*ax); save(fig,"sides","One side or both? Measured")
def fw_shift():
    fig,ax=plt.subplots(3,1,figsize=(10.5,8.2),constrained_layout=True); z,r,_=ex("ft8_firmware"); y,q,_=ex("ft8_better"); s=(q[0]-r[0])/1e3; A=spec(z[-8*48007:],40); C=spec(y[-8*48007:],40); c0=12.0009; 
    for a,(f,P,_),c,t in zip(ax,(A,C),(c0,c0-s),("1  The firmware's LO: a birdie falls into the audio passband",f"2  LO moved up by {1e3*s:.0f} Hz: the birdies jump away, your station moves by only {1e3*s:.0f} Hz")):
        a.axvspan(c+.15,c+3.05,color=OR,alpha=.2,lw=0); a.axvline(c,color=OR,lw=1.6); a.plot(f,P,color=BL,lw=1); a.set(xlim=(8,18),ylim=(-140,-62),xlabel="distance from the LO, kHz",ylabel="level, dBFS"); a.set_title(t); a.text(c-.1,-68,"your dial",ha="right",fontsize=9.5); a.text(c+1.6,-68,"what you hear",ha="center",fontsize=9.5)
        i=(f>c+.15)&(f<c+3.05); print("passband strongest",round(P[i].max(),1),"at audio",round(1e3*(f[i][P[i].argmax()]-c)))
    a=ax[2]; a.plot(1e3*(A[0]-c0),A[1],color=OR,lw=1.6,label="before"); a.plot(1e3*(C[0]-c0+s),C[1],color=BL,lw=1.2,label="after"); a.set(xlim=(150,3050),ylim=(-140,-62),xlabel="audio frequency in your ear, Hz",ylabel="level, dBFS"); a.set_title(f"3  The digital mixer moves everything back by {1e3*s:.0f} Hz: same dial, same pitch, the loud birdie is gone"); a.legend(frameon=False,loc="upper right")
    clean(*ax); save(fig,"fw_shift","The trick in three steps. Measured at dial 14.0741 MHz, dummy load; step 3 calculated from the same recordings")
def fw_live():
    x=np.load("data/work/firmware_live.npy"); fig,ax=plt.subplots(1,2,figsize=(12,5),constrained_layout=True,sharey=True,gridspec_kw=dict(width_ratios=[48,72]))
    for a,k,t in zip(ax,(1,0),("48 dials where the formula expects a birdie","72 dials at random")):
        R=x[x[:,0]==k]; R=R[np.argsort(-R[:,6])]; i=np.arange(1,len(R)+1); a.vlines(i,R[:,8],R[:,6],color="#cccccc",lw=1.5); a.plot(i,R[:,6],"o",color=OR,ms=6,mec="white",label="firmware's LO"); a.plot(i,R[:,8],"o",color=BL,ms=6,mec="white",label="LO chosen by the formula"); a.set_title(t); a.set_xlabel("dials, worst first"); print(k,len(R),np.median(R[:,[6,8]],0),R[:,[6,8]].max(0))
    ax[0].set_ylabel("strongest line you would hear, dBFS"); ax[1].legend(frameon=False,loc="upper right"); clean(*ax); save(fig,"fw_live","120 dials, measured with both LO settings. About −122 dBFS is the noise in this test")
def fw_supply():
    fig,a=plt.subplots(figsize=(10.5,3.9),constrained_layout=True); d=7095.5; a.axvspan(d+.15,d+3.05,color=OR,alpha=.2,lw=0); a.text(d+1.6,2.62,"what you hear\nat dial 7.0955 MHz",ha="center",va="center",fontsize=9.5)
    for y,n in enumerate((1445,1444,1443)):
        f=61*168e3/n; a.plot([f,f],[y-.3,y+.3],color=BL,lw=3.5); a.text(f+.15,y,f"{f/1e3:.4f} MHz",va="center",fontsize=9.5); print(n,f)
    a.set_yticks([0,1,2],["1445 counts","1444 counts (today)","1443 counts"]); a.set(ylim=(-.5,3),xlim=(7089,7105),xlabel="radio frequency, kHz"); clean(a); a.grid(axis="y",visible=False); save(fig,"fw_supply","One count of the supply timer is enough: the 61st supply harmonic. Calculated")
def sup_idea():
    fig,ax=plt.subplots(3,1,figsize=(10.5,5.8),constrained_layout=True,sharex=True,sharey=True); t=np.linspace(0,20,2400); st=.5*np.sin(2*np.pi*.9*t+.6)*np.exp(-((t-10)/4.5)**2); b=np.sin(2*np.pi*.62*t+1)
    for a,y,c,l in zip(ax,(st+b,b,st),(INK,OR,BL),("What the receiver delivers: a weak station and a birdie together","The copy: frequency calculated, strength and phase learned","The difference: the station alone")): a.plot(t,y,color=c,lw=1.8); a.set_title(l); a.set_yticks([]); a.spines[["top","right","left"]].set_visible(False)
    ax[2].set_xlabel("time, ms"); save(fig,"sup_idea","How a birdie is subtracted. Drawing")
def sup_notch():
    rng=np.random.default_rng(5); n=1<<18; f=np.fft.rfftfreq(n,1/8000.); X=np.fft.rfft(rng.standard_normal(n))*np.exp(-((f-1100)/650)**2)*(f>150); X+=np.fft.rfft(rng.standard_normal(n)*3e-3); b=2*np.sqrt(np.mean(np.fft.irfft(X)**2))*np.sin(2*np.pi*830*np.arange(n)/8000); T=X+np.fft.rfft(b); N=T*(abs(f-830)>75)
    fig,ax=plt.subplots(1,3,figsize=(12,3.9),constrained_layout=True,sharey=True)
    for a,S,t in zip(ax,(T,N,X),("Station with a birdie","Notch filter: the birdie is gone,\nand part of the station too","Subtraction: only the birdie is gone")):
        z=np.fft.irfft(S); L=1024; h=np.hanning(L); P=10*np.log10(np.mean([abs(np.fft.rfft(z[i:i+L]*h))**2 for i in range(0,n-L,L//2)],0)); a.plot(np.fft.rfftfreq(L,1/8.),P,color=BL,lw=1.8); a.set_title(t); a.set(xlim=(0,3),xlabel="audio frequency, kHz",ylim=(-22,58))
    ax[0].set_ylabel("level, dB"); clean(*ax); save(fig,"sup_notch","Why not simply a notch filter? Simulated")
def sup_start():
    z,r,_=ex("bad_firmware"); t=tempfile.mkdtemp(); A,O=os.path.join(t,"i"),os.path.join(t,"o"); z.astype(np.complex64).tofile(A); print(subprocess.run([os.path.abspath("src/cpp/run_file.exe"),A,O,*(str(int(v)) for v in r[1:]),"10"],capture_output=True,text=True).stdout.strip()); o=np.fromfile(O,np.complex64)
    fig,ax=plt.subplots(2,1,figsize=(11,7),constrained_layout=True,sharex=True); L=2048; h=np.blackman(L); h/=h.sum(); I=np.arange(0,int(1.6*FS)-L,256)
    for a,x,l in zip(ax,(z,o),("Without the suppressor","With the suppressor")):
        S=np.array([np.fft.fftshift(abs(np.fft.fft(x[i:i+L]*h))) for i in I]).T.reshape(-1,8,len(I)).max(1); im=a.pcolormesh((I+L/2)/FS,np.fft.fftshift(np.fft.fftfreq(L,1/FS)).reshape(-1,8).mean(1)/1e3,20*np.log10(S+1e-9),cmap=CM,vmin=-122,vmax=-75,shading="nearest",rasterized=True); a.set_title(l); a.set_ylabel("distance from the LO, kHz"); a.set_ylim(-24,24)
    ax[1].axvline(.256,color=OR,lw=1.5)
    for x,s in ((.09,"learns"),(.32,"subtracts, and keeps correcting itself")): tag(ax[1],x,20,s)
    ax[1].set_xlabel("time, s"); fig.colorbar(im,ax=ax,label="level, dBFS",pad=.01).outline.set_visible(False); save(fig,"sup_start","After a quarter of a second of learning the birdies are gone. Recording from the radio, dial 14.2982 MHz, dummy load")
def sup_near():
    fig,a=plt.subplots(figsize=(10,4.8),constrained_layout=True); d=np.logspace(-3,.3,300)
    for T,c,M in ((10,BL,((.01,-5.6),(.1,-.1),(1,0))),(30,OR,((.01,-1.5),(.1,0),(1,0)))):
        x=2*np.pi*d*T; a.plot(d,20*np.log10(x/np.sqrt(1+x*x)),color=c,lw=2,label=f"averaging time {T} s"); a.plot(*zip(*M),"o",color=c,ms=8 if T==10 else 14,mec="white",zorder=5 if T==10 else 4); print(T,[(m,round(20*np.log10(2*np.pi*m[0]*T/np.hypot(1,2*np.pi*m[0]*T)),2)) for m in M])
    a.set_xscale("log"); a.set_xticks([.001,.01,.1,1],["0.001","0.01","0.1","1"]); a.set(xlabel="distance between the station's carrier and the birdie, Hz",ylabel="what is left of the carrier, dB",ylim=(-26,2)); clean(a); a.legend(frameon=False,loc="lower right"); save(fig,"sup_near","What happens to a steady carrier beside a birdie? Lines calculated, dots tested with carriers added to recordings")
def tinysa():
    rng=np.random.default_rng(8); f=np.linspace(-250,250,290); fig,ax=plt.subplots(1,3,figsize=(13,4.7),constrained_layout=True,sharey=True)
    for a,(l,h,t,s,c) in zip(ax,((-60,1,"Clock is noisy","the line stands on a hill",147.479),(-60,0,"Clock is clean","only the line and the flat floor",150),(-90,1,"Signal too weak: decides nothing","the hill is there, but below the floor",147.479))):
        L=10**(l/10); p=L*10**(-(f/3.2)**2*.6)+h*L*.01/(1+(f/55)**2)+L*10**(-6.3)/(1+(f/100)**2)+1e-10; a.plot(f,10*np.log10(p)+rng.normal(0,.5,len(f)),color=BL,lw=1.4); a.set_title(f"{t}\ncentre {c:.3f} MHz" ); a.set_xlabel("distance from the centre, kHz"); a.text(0,-48,s,ha="center",fontsize=9.5)
    ax[0].annotate("about 20 dB",(22,-80),(80,-70),fontsize=9.5,arrowprops=dict(arrowstyle="-|>",color=INK)); ax[0].set(ylim=(-108,-43),ylabel="level on the screen, dBm"); clean(*ax); save(fig,"tinysa","What the tinySA should show. Simulated: span 500 kHz, resolution 3 kHz, floor assumed at −100 dBm")
if __name__=="__main__":
    for n in sys.argv[1:] or ("which","sides","fw_shift","fw_live","fw_supply","sup_idea","sup_notch","sup_start","sup_near","tinysa"): globals()[n]()
