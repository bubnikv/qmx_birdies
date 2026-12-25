"""Shared envelope g(q*25M) + band offset c_b; compare c_b, DC skirt and 1500 Hz line with 20log10(f)."""
import numpy as np, re
B=("60m","40m","30m","20m","17m","15m"); f=np.array([5.34,7.14,10.11,14.16,18.11,21.21])
E=[np.load(f"data/work/tenv_{b}.npy") for b in B]
kn=np.array([100,250,375,500,650,800,1000,1300,1700,2200,3000]); rows=[];y=[]
def hat(F):
    v=np.zeros(len(kn)); F=np.clip(F,kn[0],kn[-1]); i=min(np.searchsorted(kn,F,side='right')-1,len(kn)-2); t=(F-kn[i])/(kn[i+1]-kn[i]); v[i]=1-t; v[i+1]=t; return v
for i,e in enumerate(E):
    for p,F,a in e:
        if a<-114 or F>3000: continue
        c=np.zeros(6); c[i]=1; rows.append(np.r_[hat(F),c[1:]]); y.append(a)
X=np.array(rows); y=np.array(y); w=np.ones(len(y))
for _ in range(20): s=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0]; r=y-X@s; w=1/np.sqrt(1+(r/5)**2)
cov=np.linalg.inv((X*w[:,None]).T@(X*w[:,None]))*np.median(abs(r))**2*2.2
print("lines",len(y),"robust residual sd %.1f dB"%(1.4826*np.median(abs(r))))
print("shared envelope (60m reference): "+" ".join(f"{k}MHz:{v:.0f}" for k,v in zip(kn,s)))
c=np.r_[0,s[len(kn):]]; ce=np.r_[0,np.sqrt(np.diag(cov))[len(kn):]]
T=open("data/work/tr_60m.txt").read()+"".join(open(f"data/work/tr_{b}.txt").read() for b in B[1:]); sk=np.array([[float(x) for x in l.split()] for l in re.findall(r"floor: ([-\d ]+)",T)]); l15=np.array([float(x) for x in re.findall(r"1500 Hz line (-\d+)",T)])
J=20*np.log10(f/f[0]); print("band           ",*B); print("20log f        ",*J.round(1)); print("birdie offset  ",*c.round(1),"+-",*ce.round(1)); print("1500 Hz line   ",*(l15-l15[0])); print("skirt 160-320  ",*(sk[:,1]-sk[0,1])); print("skirt 320-640  ",*(sk[:,2]-sk[0,2]))
for n,v in (("birdies",c),("1500 Hz",l15),("skirt160",sk[:,1]),("skirt320",sk[:,2])):
    a=np.polyfit(np.log10(f),v,1); print(f"  {n}: slope {a[0]:.0f} dB/decade (jitter predicts 20), rms {np.std(v-np.polyval(a,np.log10(f))):.1f} dB")
