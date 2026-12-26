"""Clock supply filter: present QMX circuit versus proposal. Linear model with ASSUMED parasitics (see values). -> docs/fig/filter_response.png"""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
f=np.logspace(3,9,3000); s=2j*np.pi*f
par=lambda *z:1/sum(1/x for x in z)
cap=lambda C,ESL=.8e-9,ESR=.02: 1/(s*C)+s*ESL+ESR
ind=lambda L,R,C: par(s*L+R,1/(s*C))
FB=.38+par(s*1.5e-6,620+0*s,1/(s*1e-12))      # 600 ohm @100 MHz bead: R || L || C approximation
SER=33+s*.5e-9                                # step B: R1, one 33 ohm resistor (the bead FB + 10 ohm is the stronger variant)
L201=ind(47e-6,1.,8e-12); T=s*2e-9            # 2 nH of trace/pin between gate and the shared node
def node(extra=None):
    z=[cap(.1e-6),cap(.1e-6)]
    if extra is not None: z.append(extra)
    return par(*z)
now=node(); new=node(cap(22e-6,2e-9,1.))
H=lambda C:C/(C+L201)                         # VDD rail -> shared node
# gate supply current -> voltage on the node that feeds the synthesizer
def gate(N,filt,ser=None):
    N=par(N,L201)
    if not filt: return N
    loc=cap(.1e-6); return loc/(loc+(SER if ser is None else ser)+T+N)*N
g0,g1=gate(now,0),gate(new,1); gb=gate(now,1)
RC=lambda R,C=20e-12:1/(1+s*(R+25)*C)
db=lambda x:20*np.log10(abs(x)); at=lambda y,x:np.interp(np.log10(x),np.log10(f),y)
if __name__=="__main__":
    k=np.argmax(db(H(now))); print(f"rail->node now: peak {db(H(now))[k]:.1f} dB at {f[k]/1e3:.0f} kHz; 58.33k {at(db(H(now)),58333):.1f}, 116.3k {at(db(H(now)),116343):.1f}")
    k=np.argmax(db(H(new))); print(f"rail->node new: peak {db(H(new))[k]:.1f} dB at {f[k]/1e3:.1f} kHz; 58.33k {at(db(H(new)),58333):.1f}, 116.3k {at(db(H(new)),116343):.1f}")
    for x in (25e6,100e6,400e6): print(f"{x/1e6:.0f} MHz gate noise on node: now {at(db(g0),x):.1f} dBohm, new {at(db(g1),x):.1f}, change with 22 ohm {at(db(gate(new,1,22+s*.5e-9))-db(g0),x):.1f}, 33 ohm {at(db(g1)-db(g0),x):.1f}, bead + 10 ohm {at(db(gate(new,1,FB+10))-db(g0),x):.1f} dB")
    for R in (47,100): print(f"series {R} ohm: "+", ".join(f"{x/1e6:.0f} MHz {at(db(RC(R))-db(RC(0)),x):.1f} dB" for x in (25e6,100e6,400e6)),f"10-90% rise {2.2*(R+25)*20e-3:.1f} ns")
    lg=par(cap(.1e-6),1e9+0*s); print("node->gate pin, highest peak in dB: 33 ohm",round(db(lg/(lg+SER)).max(),1),"bead + 10 ohm",round(db(lg/(lg+FB+10)).max(),1),"bead alone",round(db(lg/(lg+FB)).max(),1))
    plt.rcParams.update({"font.family":"sans-serif","font.size":10,"text.color":"#191919","axes.edgecolor":"#999999","axes.labelcolor":"#666666","xtick.color":"#666666","ytick.color":"#666666"})
    fig,ax=plt.subplots(1,2,figsize=(11,4.3),dpi=150)
    for a,(y0,y1,t,yl) in zip(ax,((db(H(now)),db(H(new)),"Supply noise reaching the synthesizer","dB relative to the 3.3 V rail"),(db(g0),db(g1),"Clock-gate noise reaching the synthesizer","dB relative to 1 V per ampere"))):
        a.semilogx(f,y0,color="#f47230",lw=2,label="Now"); a.semilogx(f,y1,color="#257de0",lw=2,label="Proposed"); a.set_title(t,loc="left",fontsize=11,fontweight="bold"); a.set_ylabel(yl); a.grid(color="#e7e7e7",lw=.7); a.set_axisbelow(True); a.spines[["top","right"]].set_visible(False); a.legend(frameon=False,loc="upper right" if a is ax[0] else "upper left")
    a=ax[0]; a.set_xlim(1e3,3e6); a.set_ylim(-80,35)
    for x,n in ((58333,"58 kHz\ntimer"),(116343,"116 kHz\nsupply")): a.axvline(x,color="#999999",lw=1,ls=":"); 
    a.text(52e3,-77,"58 kHz\ntimer",ha="right",va="bottom",fontsize=9,color="#666666"); a.text(130e3,-77,"116 kHz\nsupply PWM",ha="left",va="bottom",fontsize=9,color="#666666")
    a=ax[1]; a.set_xlim(1e6,1e9); a.set_ylim(-90,25); a.axvline(4e8,color="#999999",lw=1,ls=":"); a.text(3.6e8,23,"400 MHz: strongest\nbirdie harmonics",ha="right",va="top",fontsize=9,color="#666666")
    a.set_xticks([1e6,1e7,1e8,1e9],["1 MHz","10 MHz","100 MHz","1 GHz"]); ax[0].set_xticks([1e3,1e4,1e5,1e6],["1 kHz","10 kHz","100 kHz","1 MHz"])
    fig.text(.01,.005,"Calculated with assumed part parasitics, not measured. Coupling through ground and the clock trace is not included.",fontsize=9,color="#666666"); fig.tight_layout(rect=(0,.04,1,1)); fig.savefig("docs/fig/filter_response.png")
