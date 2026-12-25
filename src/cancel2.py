"""Time-domain check of the comb model on held-out dwells: spectrum before/after subtracting the synthesised comb. Interpolation test: leave one LO offset out."""
import glob, numpy as np
from curvefit import *
F=sorted(glob.glob("data/work/comb_pass*.npz")); W={}
for fn in F:
    d=np.load(fn)
    for m,b,z in zip(d['meta'],d['band'],d['iq']):
        D=m[0]*m[4]-m[1]*REF; W.setdefault((str(b),int(m[0]),int(m[1])),[]).append((float(m[2]),int(fn[-5]),int(m[5]),(D,*extract(z,D,min(KM,int(22500//abs(D)))))))
print("(B) leave-one-offset-out: polynomial in D from the other 3 LOs, predicting an LO never seen (interior offsets only)")
R=[]
for k,v in W.items():
    for off in (1310.,2470.):
        tr=[x[3] for x in v if x[0]!=off]; te=[x[3] for x in v if x[0]==off]
        if len({x[2] for x in v})>1: N=[x[2] for x in v if x[0]==off][0]; tr=[x[3] for x in v if x[0]!=off and x[2]==N]
        if len(tr)<4: continue
        s=score(fitcomb(tr,deg=1,it=12),te); R.append(10*np.log10(s[:,1].sum()/s[:,0].sum()))
print("  residual dB quantiles 10/50/90:",np.quantile(R,[.1,.5,.9]).round(1),"n",len(R))
# amplitude-only knowledge versus amplitude+phase: scramble psi/chi with the right amplitudes
rng=np.random.default_rng(0); a=[]
for k,v in W.items():
    tr=[x[3] for x in v if x[0]==1310.]; 
    if len(tr)<2: continue
    C=fitcomb(tr[:-1],deg=0,it=6); mp,mm=predict(C,tr[-1][0],len(tr[-1][1])); r=[]
    for _ in range(20): D,P,M=tr[-1]; pp=mp*np.exp(2j*np.pi*rng.random(len(mp))); qq=mm*np.exp(2j*np.pi*rng.random(len(mm))); t=theta(P,M,pp,qq); e=np.exp(1j*np.arange(1,len(P)+1)*t); r.append(np.sum(abs(P-pp*e)**2+abs(M-qq*e)**2)/np.sum(abs(P)**2+abs(M)**2))
    a.append(10*np.log10(np.mean(r)))
print("  control: right amplitudes, random phases -> residual dB median",round(np.median(a),1))
