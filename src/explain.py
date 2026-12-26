"""Explain the birdies in a recording, without a radio. Needs numpy, scipy, matplotlib.
  python src/explain.py data/samples/ft8_firmware.wav [picture.png]
Reads the 24 bit I/Q WAV file and the synthesizer registers from data/samples/index.csv, prints every line found together with the clock that explains
it, and optionally draws the spectrum. With --cf32 out.cf32 it also writes the samples for src/cpp/run_file (the suppressor)."""
import csv, os, sys, numpy as np
from birdies import predict
FS=48007.4837
def load(fn):
    from scipy.io import wavfile
    x=wavfile.read(fn)[1].astype(float)/2**31; r=next(r for r in csv.DictReader(open(os.path.join(os.path.dirname(fn) or ".","index.csv"))) if r["file"]==os.path.basename(fn))
    N,a,b,c=(int(r[k]) for k in "Nabc"); return x[:,0]+1j*x[:,1],25e6*(a+b/c)/N,r
def spectrum(z):
    """tone level in dBFS per bin, noise around each bin"""
    n=len(z); w=np.hanning(n); P=abs(np.fft.fftshift(np.fft.fft((z-z.mean())*w)))**2/w.sum()**2; f=np.fft.fftshift(np.fft.fftfreq(n,1/FS)); bl=2048; m=n//bl*bl
    N=np.interp(np.arange(n),(np.arange(m//bl)+.5)*bl,np.median(P[:m].reshape(-1,bl),1)/.693); return f,P,N
def peaks(f,P,N,over=30):
    ok=(P>N*over)&(P>=np.roll(P,1))&(P>np.roll(P,-1))&(abs(f)>300)&(abs(f)<23000); return [k for k in np.where(ok)[0] if P[max(0,k-20):k+21].max()==P[k]]
NAME={"T":"25 MHz","M":"audio master clock","A":"25 MHz with 6.145 MHz","S":"supply 116.34 kHz","U":"58.333 kHz","L":"sample clock"}
if __name__=="__main__":
    fn=sys.argv[1]; z,lo,r=load(fn); f,P,N=spectrum(z); K=peaks(f,P,N); M=predict(lo,floor=-140.); db=lambda x:10*np.log10(x)
    print(f"dial {int(r['dial'])/1e6:.4f} MHz, LO {lo:.3f} Hz\n   tone from LO   in USB     level   formula p*LO - F"); hit=0
    for k in sorted(K,key=lambda k:-P[k])[:40]:
        c=[x for x in M if abs(x[1]-f[k])<2.5]; x=c[0] if c else None; hit+=bool(c); print(f"{f[k]:12.1f} Hz {f[k]-12000:8.0f} {db(P[k]):8.1f}   "+(f"p = {x[3]}, {NAME[x[2]]}"+(f" x {x[4]}" if x[2]=="T" else "") if x else "not explained by the main families"))
    print(f"{hit} of {min(len(K),40)} explained within 2.5 Hz")
    if "--cf32" in sys.argv: o=sys.argv[sys.argv.index("--cf32")+1]; z.astype(np.complex64).tofile(o); print("suppressor: run_file",o,"out.cf32",r["N"],r["a"],r["b"],r["c"],"10")
    pic=[a for a in sys.argv[2:] if a.endswith(".png")]
    if pic:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        s=len(f)//4000; m=len(f)//s*s; fig,a=plt.subplots(figsize=(10,4),constrained_layout=True); a.plot(f[:m].reshape(-1,s).mean(1)/1e3,db(P[:m].reshape(-1,s).max(1)),lw=.8,color="#257de0")
        for k in sorted(K,key=lambda k:-P[k])[:12]:
            c=[x for x in M if abs(x[1]-f[k])<2.5]
            if c: a.annotate(f"p={c[0][3]}",(f[k]/1e3,db(P[k])),xytext=(0,4),textcoords="offset points",ha="center",fontsize=8)
        a.set(xlabel="distance from the LO, kHz",ylabel="dBFS",title=os.path.basename(fn)); a.grid(color="#e7e7e7"); fig.savefig(pic[0],dpi=130)
