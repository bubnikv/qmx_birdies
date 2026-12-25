"""What does the QMX firmware itself choose? Interpolator sideband offset r*25 MHz for the settings read back in the sweep files."""
import numpy as np, glob
for f in sorted(glob.glob("data/work/fine_*.npz")):
    m=np.load(f)["meta"]; dial,lo,N,a,b,c=m.T[:6]; x=256*b/c; r=np.abs(x-np.round(x)); d=r*25e6; g=25e6/(256*N)
    e=np.abs(lo-np.round(lo/g)*g)
    print(f,"N",int(N[0]),"c",np.unique(c)[:4].astype(int),len(np.unique(c)),"offset kHz quantiles",np.round(np.quantile(d,[0,.1,.5,.9,1])/1e3,1),
      "share <24k %.3f <100k %.3f <500k %.3f"%tuple((d<v).mean() for v in(24e3,1e5,5e5)),"level dBc %.0f"%(-20*np.log10(256*N[0])),"clean grid %.0f Hz, max shift %.0f"%(g[0],e.max()))
