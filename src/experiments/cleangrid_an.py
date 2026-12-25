import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import numpy as np
from cleangrid import *
from suppress_free import formula_lines
d=np.load("data/work/cleangrid.npz"); M,Z=d["meta"],d["iq"]; A=[(int(a),b,int(c),int(e)) for a,b,c,e in d["A"]]; B=[tuple(map(int,b)) for b in d["B"]]; n=Z.shape[1]; w=np.blackman(n); w/=w.sum(); T=np.arange(n)/FS
db=lambda x:20*np.log10(np.abs(x)+1e-12); amp=lambda z,f:np.abs(np.dot((z-z.mean())*w,np.exp(-2j*np.pi*f*T)))
OFF=(-97,-71,-43,37,61,89)
def beside(z,f): return np.sqrt(np.mean([amp(z,f+o)**2 for o in OFF]))
def floor(z): 
    S=np.abs(np.fft.fft((z-z.mean())*w)); f=np.fft.fftfreq(n,1/FS); return db(np.median(S[(abs(f)>1000)&(abs(f)<22000)]))
print("A: sideband in the passband, dBFS (mean of 3); firmware setting | clean setting at its own LO, same frequency"); 
for i,(N,o,dial,_) in enumerate(A):
    R=[]
    for s in(0,1):
        k=np.where((M[:,0]==0)&(M[:,1]==i)&(M[:,2]==s))[0]
        if s==0: m=M[k[0]]; x=256*m[7]/m[8]; o=abs(x-round(x))*REF; lo0=m[4]
        else: shift=M[k[0]][4]-lo0
        R.append([[db(np.sqrt(np.mean([g(Z[j],f)**2 for j in k]))) for g in(amp,beside)] for f in(o,-o)]+[np.mean([floor(Z[j]) for j in k])])
    L=formula_lines(lo0); near=[min(abs(np.array([l if np.isscalar(l) else l[0] for l in L])-f),default=9e9) for f in(o,-o)]
    a,b=R; print(f"N={N:3d} dial {dial} +-{o:7.0f} Hz | firmware +{a[0][0]:.0f} (beside {a[0][1]:.0f}) -{a[1][0]:.0f} ({a[1][1]:.0f}) | clean {b[0][0]:.0f} ({b[0][1]:.0f}) {b[1][0]:.0f} ({b[1][1]:.0f}) | median floor {a[2]:.2f} {b[2]:.2f} | LO shift {shift:.0f} Hz | next formula line {near[0]:.0f} {near[1]:.0f} Hz")
print("B: carriers"); C=[]
for i,(N,p,q0,_,_) in enumerate(CAR):
    j=np.where((M[:,0]==2)&(M[:,1]==i))[0][0]; D=p*M[j,4]-q0*REF; C.append(max(db(amp(Z[j],D)),db(amp(Z[j],-D)))); print(N,p,f"{D:.0f} Hz {C[-1]:.0f} dBFS")
print("spur folded from multiples of 97.7 kHz: level at +-f0, dBFS, and per LO in dBc")
for i,(N,X,p,q0) in enumerate(B):
    D=REF*(p*X/N/256-q0); f0=D-round(D/97656.25)*97656.25; c=C[[(a[0],a[1]) for a in CAR].index((N,p))]; R=[]
    for s in(0,1):
        k=np.where((M[:,0]==1)&(M[:,1]==i)&(M[:,2]==s))[0]; R.append([max(db(np.sqrt(np.mean([amp(Z[j],f)**2 for j in k]))) for f in(f0,-f0)),db(np.sqrt(np.mean([beside(Z[j],f)**2 for j in k for f in(f0,-f0)]))),np.mean([floor(Z[j]) for j in k])])
    print(f"N={N} p={p} X={X} carrier {D/1e3:.0f} kHz away f0={f0:.0f}: firmware {R[0][0]:.0f} (beside {R[0][1]:.0f}) clean {R[1][0]:.0f} ({R[1][1]:.0f}) -> <= {R[1][0]-c-20*np.log10(p):.0f} dBc on the LO; floor {R[0][2]:.2f} {R[1][2]:.2f}")
