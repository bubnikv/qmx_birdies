"""Is the noise above and below the clock line equally strong? Reads a result of qmx_noise_check.py.
  python src/experiments/lopsided.py SEND_THIS_FILE.zip   -> data/clock_noise_lopsided.csv, for the 13th and 11th multiple
Noise at audio frequency f comes from f = p*LO - F, so F lies p*LO - f - k*MCLK above the clock multiple. The receiver's fall-off is removed.
Upper and lower half of the window are kept apart: faults of the receiver would have opposite signs in them."""
import os, sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,os.path.dirname(H)]
import csv, io, zipfile, numpy as np
from qmx_noise_check import HILLS, MCLK
d=np.load(io.BytesIO(zipfile.ZipFile(sys.argv[1]).read("spectra.npz"))); m,f,P=d["meta"],d["f"],10**(d["centi_dB"]/1000.); T=[]
E=np.array([.4,1.2,2,3,4,5,6.5,8,10,12.5,15,18,22])*1e3; E=np.r_[-E[::-1],E]
for h in (1,3):
    b,p,k=HILLS[h][:3]; q=np.load(f"data/work/noisefit_{b.replace(' ','')}.npz"); fl,fp=float(q["c"][0]),float(q["fp"]); A={}
    for ps in (0,1):
        g=(m[:,1]==h)&(m[:,0]==ps); D=p*m[g,3]-k*MCLK; F=np.broadcast_to(f,(g.sum(),len(f))); V=D[:,None]-F; Y=(P[g]/fl-1)*(1+(F/fp)**2)
        for half in (1,-1):
            c=(half*F>2500)&(half*F<22000)
            for lo,hi in zip(E,E[1:]):
                s=c&(V>=lo)&(V<hi)
                if lo*hi>0 and s.sum()>25: v=float(np.median(Y[s])); A[(ps,half,(lo+hi)/2)]=v; T.append((k,p,ps,"upper" if half>0 else "lower",f"{lo/1e3:g}",f"{hi/1e3:g}",f"{v:.2f}"))
    r=[(A[(ps,s,v)]-A[(ps,s,-v)])/(A[(ps,s,v)]+A[(ps,s,-v)]) for ps,s,v in A if 3.4e3<v<14e3 and (ps,s,-v) in A]; print(b,k,"lopsidedness 3 to 15 kHz: %.3f +- %.3f, all %d values positive: %s"%(np.mean(r),np.std(r),len(r),min(r)>0),"= %.1f dB"%(10*np.log10((1+np.mean(r))/(1-np.mean(r)))))
with open("data/clock_noise_lopsided.csv","w",newline="") as o: csv.writer(o).writerows(["harmonic LO_multiple pass half_of_window from_kHz to_kHz extra_noise".split()]+T)
