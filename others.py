"""Birdies reported by other QMX owners on groups.io, checked against the formula. LO = dial - 12000 - CW offset (CW) or dial - 12000 (USB/digi)."""
import numpy as np
from model import *
from residual import lines
print("N6HAN sources Fx: nearest i*25 MHz + j*6.144958 MHz (|i|<=16,|j|<=40), 168 MHz clocks")
for Fx,n in ((875000134,124),(190493720,27),(98319332,7),(147362661,7),(400000020,19)):
    c=[(abs(i*REF+j*FMOD-Fx),i,j) for i in range(0,40) for j in range(-40,41)]+[(abs(k*PWM-Fx),"PWM",k) for k in (round(Fx/PWM),)]+[(abs(k*TIM-Fx),"TIM",k) for k in (round(Fx/TIM),)]
    c.sort(key=lambda t:t[0]); print(f"  {Fx} n={n}: "+"; ".join(f"i={i} j={j} off {d:.0f} Hz" for d,i,j in c[:3]), "| j*FMOD=k*MCLK:",[ (j/4) for d,i,j in c[:1] if i==0])
R=[("KC7XE 14074.100 USB, ~915 Hz, 320 Hz per 10 Hz",14074100,0,915,32),("VA2WLM 14074.80 CW700, 820 Hz tone",14074800,700,820,None),("G0FCU 7030.02 CW",7030020,700,700,None),("G0FCU 7030.47 CW",7030470,700,700,None),("YO3GFH 7029.32 USB",7029320,0,700,None),("YO3GFH 7029.77 USB",7029770,0,700,None),("YO3GFH 14011.50 USB",14011500,0,700,None),("YO3GFH 10108.40 USB",10108400,0,700,None),("G0KLH 14074.41 CW",14074410,700,700,None),("N6HAN 14060.100 CW650, 818 Hz",14060100,650,818,7),("N6HAN 7069.000 CW650, 717 Hz",7069000,650,717,124),("N6HAN 7069.204 CW650, 621 Hz",7069204,650,621,124),("KC7XE 14060.08 CW700",14060080,700,700,None),("KK7ER 7061.0 CW700",7061000,700,700,None),("KC7XE 7060.52 CW650",7060520,650,650,None),("KC7XE 7059.54 CW650",7059540,650,650,None),("K8DDV 18115.00 CW700, gone at +32 Hz",18115000,700,700,None),("Anders 29559.309, IQ 12699",29559309,700,699,11)]
rng=np.random.default_rng(0)
def cand(dial,off,tone):
    o=[]
    for d in (0,-1,-2,-3,-4):
        for f,fam,p,i,j in lines(dial-12000-off+d):
            if fam in "TAMS" and abs(abs(f)-12000-tone)<250: o.append((fam,int(p),int(i),int(j),round(abs(f)-12000),d))
    return o
strong=lambda x:(x[0]=="T" and x[1]<=130) or (x[0]=="M") or (x[0]=="S" and x[1]<=5)
hit=[]
for name,dial,off,tone,n in R:
    c=[x for x in cand(dial,off,tone) if strong(x)]; seen={}
    for x in c: seen.setdefault(x[:4],[]).append((x[4],x[5]))
    hit.append(bool(seen)); print(name,"->"," | ".join(f"{k[0]} p={k[1]} i={k[2]} j={k[3]}: audio {v[0][0]}..{v[-1][0]} Hz" for k,v in seen.items()) or "none among strong families")
ch=np.mean([any(strong(x) for x in cand(r[1]+rng.integers(-60000,60000),r[2],r[3])) for r in R for _ in range(20)])
print("matched",sum(hit),"of",len(hit),"; same test at random dials nearby: %.0f %%"%(100*ch))
