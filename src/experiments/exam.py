"""Blind exam of the birdie predictor.  python exam.py predict <seed> | rec | score
predict writes data/blind_test_predictions.json (random dials, lines with levels) BEFORE any measurement; rec records 1 s per dial; score compares."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, json, time, hashlib, numpy as np
from birdies import predict, NDIV
from gridopt import RANGE, cost
from residual import lines
from phasors import loadmodel, synth
from model import *
NP={"30m":8}; NS=48000; FN="data/blind_test_predictions.json"
def ph(b,lo,N): return [(round(20*np.log10(abs(v)+1e-9),2),round(float(s*k*D),2),p*k,q*k) for p,q,D,P,M in synth(loadmodel(b),lo,N) for s,V in ((1,P),(-1,M)) for k,v in enumerate(V,1)]
if __name__=="__main__":
    if sys.argv[1]=="predict":
        rng=np.random.default_rng(int(sys.argv[2])); J=[]
        for b,(a,z) in RANGE.items():
            for c in np.sort(rng.uniform(a,z,NP.get(b,12))):
                d=round(c+12000); lo=d-12000.7; J.append(dict(band=b,dial=d,table=[(round(float(x[0]),1),x[1],x[2],*x[3:]) for x in predict(lo,floor=-112)],phasor={N:ph(b,lo,N) for N in {NDIV[b],26 if b=="15m" else NDIV[b]}},total=float(cost(b,[lo])[0][0])))
        json.dump(dict(made=time.ctime(),jobs=J),open(FN,"w")); print(time.ctime(),len(J),"dials, lines predicted",sum(len(j["table"]) for j in J),"sha256",hashlib.sha256(open(FN,"rb").read()).hexdigest()[:16])
    elif sys.argv[1]=="rec":
        from qmx import QMX
        J=json.load(open(FN))["jobs"]; M=[];Z=[];t0=time.time(); print("start",time.ctime())
        with QMX() as q:
            for j in J:
                r=q.tune(j["dial"]); z=q.grab(NS,.15); assert q.pll()==r; M.append((*r,time.time())); Z.append(z.astype(np.complex64))
            fl=q.flags
        np.savez("data/work/exam_rec.npz",meta=np.array(M,float),iq=np.array(Z)); print(len(M),"recordings, flags",fl,"%.0f s"%(time.time()-t0))
    else:
        J=json.load(open(FN))["jobs"]; d=np.load("data/work/exam_rec.npz"); M,Z=d["meta"],d["iq"]; n=np.arange(NS); w=sum(c*np.cos(2*np.pi*k*n/NS) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); w/=w.sum(); rng=np.random.default_rng(1)
        FF={"T":lambda i,j:i*REF,"A":lambda i,j:i*REF+j*FMOD,"M":lambda i,j:4*j*FMOD,"S":lambda i,j:j*PWM,"U":lambda i,j:j*TIM,"L":lambda i,j:j*FS}
        fix=np.array([m*PWM/42 for m in (2,3,5,7,8)]+[1500.234*k for k in range(1,15)]+[999.99*k for k in range(1,24)])
        H={};EL={};EP={};PK=[0,0,0];UN=[];TT={};CT=[0,0];S0=[]
        for j,m,z in zip(J,M,Z):
            lo,N,b=m[0],int(m[1]),j["band"]; S=abs(np.fft.fft((z-z.mean())*w))**2; md=np.repeat(np.median(S.reshape(240,200),1),200)
            def look(f,t=2): k=int(round(f/FS*NS)); r=np.arange(k-t,k+t+1)%NS; g=r[np.argmax(S[r])]; return 10*np.log10(S[g]),10*np.log10(S[g]/md[g])
            allf=np.array([wrap(x[0]) for x in lines(lo)]); every=np.r_[allf,fix,-fix]
            L=[]
            for a,f0,fam,p,i,jj in j["table"]: D=p*lo-FF[fam](i,jj); f=min((D,-D),key=lambda x:abs(wrap(x)-f0)); L.append((a,float(wrap(f)),fam,p,i))
            for a,f,fam,p,i in L:
                if abs(f)>22.5e3 or abs(f)<400: continue
                if any(abs(f-x[1])<7 and x[0]>a-15 and x[2:]!=(fam,p,i) for x in L) or np.min(abs(abs(f)-fix))<7: continue
                l,sn=look(f); s=sn>12
                if a>-105: h=H.setdefault(fam,[0,0]); h[0]+=s; h[1]+=1
                if a>-105 and s: EL.setdefault(fam,[]).append(l-a)
                if a>-105:
                    g=f+rng.choice([-1,1])*rng.uniform(40,500)
                    if np.min(abs(every-g))>8 and abs(g)<22.5e3: CT[0]+=look(g)[1]>12; CT[1]+=1
            for a,f0,p,q in j["phasor"].get(str(N),[]):
                D=p*lo-q*REF; f=D if f0*(p*(j["dial"]-12000.7)-q*REF)>0 else -D
                if a<-95 or abs(f)>22.5e3 or abs(f)<400 or any(abs(f-x[1])<7 and x[0]>a-15 and x[3:]!=(p,q) for x in L): continue
                EP.setdefault(b,[]).append((look(f)[0]-a,p))
            f=np.fft.fftfreq(NS,1/FS); pk=np.where((S>np.roll(S,1))&(S>=np.roll(S,-1))&(S>10**(-105/10))&(S>40*md)&(abs(f)>400)&(abs(f)<22.5e3))[0]
            for g in pk:
                if any(S[(g+o)%NS]>S[g] for o in range(-4,5)): continue
                PK[1]+=1; x=np.min(abs(every-f[g])); PK[0]+=x<2.5; S0.append(np.mean([np.min(abs(every-f[g]-o))<2.5 for o in (37,-53,71,-89)]))
                if x>=2.5: UN.append((b,round(lo),round(f[g],1),round(10*np.log10(S[g]),1)))
            h=(S>20*md)&(abs(f)>300)&(abs(f)<22e3)
            for x in fix[:19]: h&=abs(abs(f)-x)>7
            TT.setdefault(b,[]).append((j["total"],10*np.log10(1e-13+S[h].sum()/2)))
        print("A. every measured peak above -105 dBFS: %d of %d at a formula frequency (chance %.0f%%); unexplained:"%(PK[0],PK[1],100*np.mean(S0)),UN[:12])
        print("B. predicted above -105 dBFS and seen:",{k:tuple(int(x) for x in v) for k,v in H.items()},"| control positions",[int(x) for x in CT])
        q=lambda v:"median %+.1f, half within %+.1f..%+.1f, 10-90%% %+.1f..%+.1f, n %d"%(np.median(v),*np.quantile(v,[.25,.75,.1,.9]),len(v))
        print("C. level error (measured-predicted dB), simple table:"); [print("  ",k,q(v)) for k,v in EL.items()]
        print("D. level error, amplitude model for 25 MHz lines > -95 dBFS:"); [print("  ",b,q([x[0] for x in v])) for b,v in EP.items()]; print("   ALL",q([x[0] for v in EP.values() for x in v]))
        from numpy import argsort as s
        print("E. total birdie power per dial:"); A=[]
        for b,v in TT.items(): v=np.array(v); A+=list(v); print("  ",b,"measured-predicted",q(v[:,1]-v[:,0]),"rank corr %.2f"%np.corrcoef(s(s(v[:,0])),s(s(v[:,1])))[0,1])
        A=np.array(A); print("   ALL rank corr %.2f"%np.corrcoef(s(s(A[:,0])),s(s(A[:,1])))[0,1])
