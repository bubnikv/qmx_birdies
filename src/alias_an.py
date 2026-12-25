"""Aliasing curve from data/work/alias_*.npz. Level of the generator line per dwell, both output sides, against the local noise.  -> data/work/alias_levels.npz"""
import glob, numpy as np
def load():
    T=[];M=[];L=[];N=[]
    for f in sorted(glob.glob("data/work/alias_[0-9]*.npz"),key=lambda s:int("".join(c for c in s if c.isdigit()))):
        d=np.load(f); T+=list(d["tag"]); m=d["meta"]; M.append(m); B=d["bins"]
        for i in range(len(m)):
            b=B[i,int(m[i,0])-1]; P=abs(b)**2
            L.append(P[:,20:29].max(1)); N.append(np.median(np.concatenate([P[:,:18],P[:,31:]],1),1))
    return np.array(T),np.concatenate(M),10*np.log10(np.array(L)),10*np.log10(np.array(N))
if __name__=="__main__":
    T,M,L,N=load(); np.savez("data/work/alias_levels.npz",T=T,M=M,L=L,N=N); FS=48007.48424
    p,F,D=M[:,0],M[:,1],M[:,2]; t=M[:,-1]; sn=L-N
    print("REF")
    for pp in (28,14,1):
        m=(T=="ref")&(p==pp); print(pp,"n",m.sum(),"level",L[m].max(1).round(1)[::3],"sd %.2f"%L[m].max(1).std(),"span %.0f min"%((t[m].max()-t[m].min())/60), "side",(L[m,0]>L[m,1]).mean())
    print("noise in bin dBFS",np.median(N).round(1))
    for pp in (28,14):
      for s in (1,-1):
        m=(T=="edge")&(p==pp)&(np.sign(D)==s); o=np.argsort(abs(D[m])); d=abs(D[m])[o]; l=L[m][o]; n=N[m][o]
        print("edge p",pp,"sign",s); 
        for k in range(0,len(d),4): print("  %.1f kHz %7.1f %7.1f  noise %.1f"%(d[k]/1e3,*l[k],n[k].mean()))
    for tag in ("stage","coarse","mod"):
        for pp in sorted(set(p[T==tag])):
            m=(T==tag)&(p==pp); hit=m&((sn>14).any(1)); print(tag,"p",int(pp),"n",m.sum(),"seen",hit.sum())
            for i in np.where(hit)[0][np.argsort(abs(D[hit]))]: 
                r=D[i]/FS; print("   D %.1f kHz = %.3f fs  %7.1f %7.1f noise %.1f"%(D[i]/1e3,r,*L[i],N[i].mean()))
