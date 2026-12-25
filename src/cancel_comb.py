"""Reference birdie canceller: subtract every TCXO comb predicted from the PLL registers and the phasor table.
Only ONE number per comb (its time phase) is estimated from the signal, so a real station on top of a birdie survives.
 python cancel_comb.py <band>...   test on the RF-verified original sweeps, with and without an injected signal"""
import sys, numpy as np
from phasors import *
def estimate(z,lo,N,T,floor=1e-10):
    """[(D, P, M, th)] for the combs in the window; joint estimate, strongest first"""
    o=[]; r=z-z.mean()
    for p,q,D,P,M in sorted(synth(T,lo,N),key=lambda c:-np.sum(abs(c[3])**2+abs(c[4])**2)):
        if np.sum(abs(P)**2+abs(M)**2)<floor or abs(D)<250: continue
        dP,dM=extract(r,D,len(P)); w=1/np.maximum(np.sqrt((abs(P)**2+abs(M)**2)/2),1e-6)**.0
        # robust: lines whose measured level disagrees strongly with the table (a station sits there) are left out of the phase estimate
        use=np.ones((2,len(P)),bool)
        for _ in range(3):
            th=theta(dP*use[0],dM*use[1],P,M); e=np.exp(1j*np.arange(1,len(P)+1)*th); ep=abs(dP-P*e); em=abs(dM-M*e); s=np.median(np.r_[ep,em])
            use=np.array([ep<np.maximum(.35*abs(P),4*s),em<np.maximum(.35*abs(M),4*s)])
            if use.sum()<1: use[:]=True; break
        o.append((D,P,M,th)); r=r-waveform(D,P,M,th,len(z))
    return o
def cancel(z,lo,N,T):
    y=z.astype(complex).copy()
    for D,P,M,th in estimate(z,lo,N,T): y-=waveform(D,P,M,th,len(z))
    return y
if __name__=="__main__":
    rng=np.random.default_rng(3)
    for b in sys.argv[1:]:
        T=loadmodel(b); s=np.load(f"data/work/sweep_{b}.npz"); ok=np.load(f"data/work/ok_sweep_{b}.npy"); R=[];J=[]
        for i in range(1,len(ok)):
            lo,N=s['meta'][i][1],int(s['meta'][i][2]); C=[c for c in synth(T,lo,N) if np.sum(abs(c[3])**2+abs(c[4])**2)>10**-8.5 and abs(c[2])>300]
            if ok[i]<1 or not C: continue
            z=s['iq'][i].astype(complex); y=cancel(z,lo,N,T); c=C[0]; k=int(np.argmax(np.maximum(abs(c[3]),abs(c[4]))))+1; f=k*c[2]*(1 if abs(c[3][k-1])>abs(c[4][k-1]) else -1)
            w=np.blackman(len(z)); w/=w.sum(); t=np.arange(len(z)); L=lambda x: abs(np.sum(x*w*np.exp(-2j*np.pi*f/FS*t)))
            R.append((20*np.log10(L(z)),20*np.log10(L(y))))
            g=L(z)*np.exp(2j*np.pi*rng.random()); y2=cancel(z+g*np.exp(2j*np.pi*f/FS*t),lo,N,T); got=np.sum(y2*w*np.exp(-2j*np.pi*f/FS*t)); J.append(20*np.log10(abs(got/g)))
        R=np.array(R)
        if len(R): print(f"{b}: {len(R)} dwells; strongest birdie median {np.median(R[:,0]):.0f} -> {np.median(R[:,1]):.0f} dBFS (median reduction {np.median(R[:,0]-R[:,1]):.0f} dB, worst {np.min(R[:,0]-R[:,1]):.0f}); a station of equal strength exactly on the birdie comes out at {np.median(J):+.1f} dB (10-90%: {np.quantile(J,.1):+.1f}..{np.quantile(J,.9):+.1f})")
