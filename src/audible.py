"""How often a birdie falls into the audio passband (300 to 2700 Hz above the dial) with the firmware's own LO, from data/birdie_levels_*.csv.
  python src/audible.py <band> [number of random dials]        levels are the highest ever measured for each line, so this is a pessimistic count"""
import sys, numpy as np
from birdies import predict
R={"60m":(5.35,5.45),"40m":(7.0,7.2),"30m":(10.1,10.15),"20m":(14.0,14.35),"17m":(18.068,18.168),"15m":(21.0,21.45)}
b=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 1500; r=np.random.default_rng(5); L=[]
for d in r.uniform(*R[b],n):
    d=round(d*1e5)*10; L.append(max([a for a,f,*_ in predict(d-12000.7,floor=-115.) if 12300<f<14700],default=-200))
L=np.array(L); print(b,n,"dials; share with a line in the passband above -110, -100, -90, -80, -70 dBFS:"," ".join("%.1f %%"%(100*np.mean(L>x)) for x in (-110,-100,-90,-80,-70)))
