"""Is the change between two loads one simple rule per band? Models, fitted on half the combs and tested on the other half:
 gain: P'=aP, M'=dM ;  mix: P'=aP+bM, M'=cP+dM ;  mix4: mix with own coefficients per harmonic number p mod 4.   python loadrule.py <ref> <new>"""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import sys, numpy as np
from phasecmp import load, BANDS
from phasors import dwell
def data(a,b):
    A,B=load(a),load(b); O={}
    for k in A:
        if k in B and A[k][0][0]==B[k][-1][0]:
            u,v=[dwell(x[1],int(k[1]),int(k[2]),x[0][0]) for x in (A[k][0],B[k][-1])]
            O.setdefault(k[0],{}).setdefault((k[1],k[2]),[]).append((k[1]*np.arange(1,len(u[1])+1),u[1],u[2],v[1],v[2]))
    return O
def cls(kp,m): return (kp%4).astype(int) if m=="mix4" else np.zeros(len(kp),int)
def pred(C,d,m):
    c=C[cls(d[0],m)]; return c[:,0]*d[1]+c[:,1]*d[2],c[:,2]*d[1]+c[:,3]*d[2]
def phase(d,X,Y):
    k=np.arange(1,len(X)+1); s=d[3]*np.conj(X)+d[4]*np.conj(Y); g=np.linspace(0,2*np.pi,2048,endpoint=False); t=g[np.argmax(np.real(np.exp(-1j*np.outer(g,k))@s))]
    for _ in range(6):
        e=s*np.exp(-1j*k*t); q=np.sum(k*k*e.real); t+=np.sum(k*e.imag)/q if q>0 else 0
    return np.exp(-1j*k*t)
def fit(L,m):
    C=np.tile(np.array([1,0,0,1],complex),(4,1))
    for _ in range(30 if m!="none" else 0):
        R=[[[],[]] for _ in range(4)]; Q=[[[],[]] for _ in range(4)]
        for d in L:
            e=phase(d,*pred(C,d,m)); w=1/np.sqrt(np.sum(abs(d[1])**2+abs(d[2])**2)); c=cls(d[0],m)
            for j in range(4):
                s=c==j
                for h in (0,1): R[j][0].append(np.c_[d[1],d[2]][s]*w); break
                Q[j][0].append((d[3]*e)[s]*w); Q[j][1].append((d[4]*e)[s]*w)
        for j in range(4):
            V=np.concatenate(R[j][0]); 
            if len(V)<6: continue
            for h in (0,1):
                y=np.concatenate(Q[j][h])
                if m=="gain": C[j,3*h]=np.vdot(V[:,h],y)/np.vdot(V[:,h],V[:,h])
                else: C[j,2*h:2*h+2]=np.linalg.lstsq(V,y,rcond=None)[0]
    return C
def resid(C,L,m):
    r=[]
    for d in L:
        X,Y=pred(C,d,m); e=phase(d,X,Y); r.append(10*np.log10(np.sum(abs(d[3]*e-X)**2+abs(d[4]*e-Y)**2)/np.sum(abs(d[3])**2+abs(d[4])**2)))
    return r
if __name__=="__main__":
    O=data(*sys.argv[1:3]); print("median residual dB on held-out combs (lower = rule explains the change)")
    for b in sorted(O):
        K=[k for k in O[b] if max(np.sum(abs(d[1])**2+abs(d[2])**2) for d in O[b][k])>1e-8]; K=[K[i] for i in np.random.default_rng(3).permutation(len(K))]; T={m:[] for m in ("none","gain","mix","mix4")}
        for m in T:
            for f in (0,1): C=fit([d for i,k in enumerate(K) if i%2!=f for d in O[b][k]],m); T[m]+=resid(C,[d for i,k in enumerate(K) if i%2==f for d in O[b][k]],m)
        C=fit([d for k in K for d in O[b][k]],"mix")[0]; print(list(BANDS)[b],"combs",len(K),{m:round(float(np.median(v)),1) for m,v in T.items()},"mix a,b,c,d:"," ".join("%.2f@%.0f"%(abs(x),np.degrees(np.angle(x))) for x in C))
