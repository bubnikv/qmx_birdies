"""Noise close to the centre of four noise hills, measured with qmx_noise_check.py in small dial steps.
  python src/experiments/dense_dial.py SEND_THIS_FILE.zip   -> data/clock_noise_dense.csv
measured_dB: noise in the strip heard in USB (12.2 to 15.2 kHz above the LO) above the quiet floor of the band.
expected_dB: the calculation of clock_noise.py bands, fitted to other recordings (needs data/work/noisefit_*.npz)."""
import os, sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,os.path.dirname(H)]
import csv, io, zipfile, numpy as np
from qmx_noise_check import HILLS, HEARD, meet
from clock_noise import parts, MCLK
d=np.load(io.BytesIO(zipfile.ZipFile(sys.argv[1]).read("spectra.npz"))); m,P=d["meta"],10**(d["centi_dB"]/1000.); F=np.linspace(12.2e3,15.2e3,31); T=[]
for h,(b,p,k,*_) in enumerate(HILLS):
    g=m[:,1]==h
    if not g.any(): continue
    q=np.load(f"data/work/noisefit_{b.replace(' ','')}.npz"); c=q["c"]; lo=m[g,3]; Q=np.ones((len(lo),len(F)))
    for n,(pp,kk) in enumerate(q["M"]): Q+=sum(a/c[0]*z for a,z in zip(c[1+4*n:5+4*n],parts(int(kk),float(q["h0"]),pp*lo-kk*MCLK,F,float(q["fp"]),float(q["dw"]))))
    y=10*np.log10(np.median(P[g][:,HEARD],1)/c[0]); e=10*np.log10(Q.mean(1)); x=(lo+12000-meet(p,k))/1e3; s=np.argsort(x)
    T+=[(b.replace(" ",""),p,k,int(m[g,0][i]),f"{(lo[i]+12000)/1e3:.3f}",f"{x[i]:.3f}",f"{y[i]:.2f}",f"{e[i]:.2f}") for i in s]
    near=(abs(x)<3.5); sm=lambda v:np.convolve(v[s],np.ones(5)/5,"same"); w=(x[s]>-1.4)&(x[s]<2.9) if p>7 else (x[s]>-2.8)&(x[s]<4)
    print(b,p,k,"measured-expected: mean %+.2f, scatter %.2f dB near the centre; lowest place measured %+.2f expected %+.2f kHz"%((y-e)[near].mean(),(y-e)[near].std(),x[s][w][np.argmin(sm(y)[w])],x[s][w][np.argmin(sm(e)[w])]))
with open("data/clock_noise_dense.csv","w",newline="") as f: csv.writer(f).writerows(["band LO_multiple clock_multiple pass dial_USB_kHz from_centre_kHz measured_dB expected_dB".split()]+T)
