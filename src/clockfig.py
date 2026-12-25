"""Circuit drawings for CLOCK_FILTER_PROPOSAL.md -> docs/fig/clock_now.png, clock_proposed.png, ic202_mod.png"""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle
K="#191919"; G="#666666"; B="#257de0"; O="#f47230"
plt.rcParams.update({"font.family":"sans-serif","font.size":10})
class D:
    def __init__(s,w,h,x,y,title): s.f,s.a=plt.subplots(figsize=(w,h),dpi=140); s.a.set_xlim(0,x); s.a.set_ylim(0,y); s.a.set_aspect("equal"); s.a.axis("off"); s.a.text(.1,y-.15,title,fontsize=13,fontweight="bold",color=K,va="top")
    def w(s,*p,c=K,lw=1.5,**k): s.a.plot([q[0] for q in p],[q[1] for q in p],color=c,lw=lw,solid_capstyle="round",**k)
    def dot(s,x,y,c=K): s.a.add_patch(Circle((x,y),.055,color=c,zorder=5))
    def t(s,x,y,m,c=K,ha="center",va="center",fs=10,**k): s.a.text(x,y,m,color=c,ha=ha,va=va,fontsize=fs,**k)
    def box(s,x,y,w,h,m,c=K,fs=10.5): s.a.add_patch(Rectangle((x,y),w,h,fc="white",ec=c,lw=1.8,zorder=2)); s.t(x+w/2,y+h/2,m,c,fs=fs,zorder=3)
    def gnd(s,x,y,c=K):
        for i,q in enumerate((.18,.11,.05)): s.w((x-q,y-.07*i),(x+q,y-.07*i),c=c)
    def cap(s,x,y0,m,c=K,L=1.0,side=1,pol=False):
        """vertical capacitor from (x,y0) down to ground"""
        a=y0-L/2+.06; b=y0-L/2-.06; s.w((x,y0),(x,a),c=c); s.w((x-.2,a),(x+.2,a),c=c,lw=2.5); s.w((x-.2,b),(x+.2,b),c=c,lw=2.5); s.w((x,b),(x,y0-L),c=c); s.gnd(x,y0-L,c); s.t(x+.28*side,y0-L/2,m,c,ha="left" if side>0 else "right",fs=9.5)
        if pol: s.t(x-.28,a+.12,"+",c,fs=10)
    def part(s,x0,y,x1,m,c=K,kind="r",dy=.32):
        """horizontal two-terminal part, body centred"""
        m0=(x0+x1)/2; h=.36; s.w((x0,y),(m0-h,y),c=c); s.w((m0+h,y),(x1,y),c=c)
        if kind=="l":
            th=np.linspace(0,np.pi,20)
            for i in range(4): s.w(*[(m0-h+.09+.18*i-.09*np.cos(q),y+.12*np.sin(q)) for q in th],c=c)
        elif kind=="c": s.w((m0-h,y),(m0-.06,y),c=c); s.w((m0+.06,y),(m0+h,y),c=c); s.w((m0-.06,y-.2),(m0-.06,y+.2),c=c,lw=2.5); s.w((m0+.06,y-.2),(m0+.06,y+.2),c=c,lw=2.5)
        else: s.a.add_patch(Rectangle((m0-h,y-.12),2*h,.24,fc=c if kind=="fb" else "white",ec=c,lw=1.6,zorder=3))
        s.t(m0,y+dy,m,c,fs=9.5)
    def save(s,n): s.f.savefig(f"docs/fig/{n}.png",bbox_inches="tight",facecolor="white",pad_inches=.12); plt.close(s.f)
def chips(d,c=K):
    d.box(10.6,4.1,2.2,2.0,"IC204\nMS5351M\nsynthesizer"); d.box(10.6,.9,2.2,1.2,"STM32\nclock input PH0"); d.w((12.8,5.1),(13.4,5.1)); d.t(13.5,5.1,"CLK0, CLK1\nto the mixer\nIC403",ha="left",fs=9.5)
# ---- present circuit
d=D(12.5,6,15.2,8,"Now: the clock gate shares its supply node with the synthesizer")
d.t(.5,6.9,"VDD\n3.3 V",fs=9.5); d.part(.9,6.9,2.7,"L201 47 µH",kind="l"); d.w((2.7,6.9),(9.5,6.9),c=O,lw=3); d.t(6.6,7.2,"shared supply node",O,fs=10.5,fontweight="bold")
for x,m in ((3.2,"C201\n0.1 µF"),(4.7,"C202\n0.1 µF")): d.dot(x,6.9,O); d.cap(x,6.9,m)
d.box(1.0,2.4,1.7,1.2,"TCXO\n25 MHz"); d.w((1.4,3.6),(1.4,4.6)); d.t(1.4,4.8,"shared node",O,fs=9)
d.part(2.7,3.0,4.3,"C203",kind="c",dy=.42); d.box(4.3,2.4,2.3,1.2,"IC202 gate\n74AHC1G00"); d.w((5.9,3.6),(5.9,6.9),c=O,lw=2.2); d.dot(5.9,6.9,O); d.t(6.05,4.6,"supply spikes at\nevery clock edge",O,ha="left",fs=9.5)
d.w((9.5,6.9),(9.5,5.6),(10.6,5.6),c=O,lw=2.2); d.dot(9.5,5.6,O); d.w((9.5,5.6),(9.5,4.9),(10.6,4.9),c=O,lw=2.2); d.t(10.5,5.76,"VDD",G,ha="right",fs=8.5); d.t(10.5,5.06,"VDDO",G,ha="right",fs=8.5)
d.w((6.6,3.0),(8.6,3.0)); d.dot(8.6,3.0); d.w((8.6,3.0),(8.6,4.35),(10.6,4.35)); d.w((8.6,3.0),(8.6,1.5),(10.6,1.5)); d.t(10.5,4.51,"XA",G,ha="right",fs=8.5); d.t(7.5,2.72,"3.3 V fast edges",G,fs=9); chips(d); d.save("clock_now")
# ---- proposal
d=D(12.5,6,15.2,8,"Proposed: blue parts are new")
d.t(.5,6.9,"VDD\n3.3 V",fs=9.5); d.part(.9,6.9,2.7,"L201 47 µH",kind="l"); d.w((2.7,6.9),(9.5,6.9)); 
d.dot(3.1,6.9); d.cap(3.1,6.9,"C201\n0.1 µF"); d.dot(4.4,6.9); d.cap(4.4,6.9,"C202\n0.1 µF"); d.dot(7.7,6.9,B); d.cap(7.7,6.9,"A  C1 22 µF\ntantalum\nESR ≈ 1 Ω",B,pol=True)
d.box(1.0,2.4,1.7,1.2,"TCXO\n25 MHz"); d.w((1.4,3.6),(1.4,4.6)); d.t(1.4,4.8,"quiet node",G,fs=9)
d.part(2.7,3.0,4.3,"C203",kind="c",dy=.42); d.box(4.3,2.4,2.3,1.2,"IC202 gate\n74AHC1G00")
d.dot(5.9,6.9); d.w((5.9,6.9),(5.9,6.45),c=B); d.a.add_patch(Rectangle((5.78,5.85),.24,.6,fc=B,ec=B,zorder=3)); d.t(6.15,6.15,"B  FB1 600 Ω",B,ha="left",fs=9.5); d.w((5.9,5.85),(5.9,5.6),c=B); d.a.add_patch(Rectangle((5.78,5.0),.24,.6,fc="white",ec=B,lw=1.6,zorder=3)); d.t(6.15,5.3,"B  R1 10 Ω",B,ha="left",fs=9.5); d.w((5.9,5.0),(5.9,3.6),c=B); d.dot(5.9,4.85,B)
d.w((5.9,4.85),(6.6,4.85),c=B); d.cap(6.6,4.85,"B  C2 0.1 µF\nat pins 5, 3",B,L=.8)
d.w((9.5,6.9),(9.5,5.6),(10.6,5.6)); d.dot(9.5,5.6); d.w((9.5,5.6),(9.5,4.9),(10.6,4.9)); d.t(10.5,5.76,"VDD",G,ha="right",fs=8.5); d.t(10.5,5.06,"VDDO",G,ha="right",fs=8.5)
d.part(6.6,3.0,9.0,"",B); d.t(7.7,2.68,"C  R2 47–100 Ω",B,fs=9.5); d.dot(9.0,3.0); d.w((9.0,3.0),(9.0,4.35),(10.6,4.35)); d.w((9.0,3.0),(9.0,1.5),(10.6,1.5)); d.t(10.5,4.51,"XA",G,ha="right",fs=8.5); chips(d); d.save("clock_proposed")
# ---- pin level sketch
d=D(11,5.6,14,7.4,"Working on IC202 (SOT-23-5, seen from above)")
d.a.add_patch(FancyBboxPatch((5,2.0),2.6,3.2,boxstyle="round,pad=0,rounding_size=.12",fc="#f2f2f2",ec=K,lw=1.8)); d.t(6.3,3.6,"IC202\n74AHC1G00",fs=11); d.a.add_patch(Circle((5.3,4.9),.09,color=K))
for y,n,m in ((4.7,1,"input"),(3.6,2,"input"),(2.5,3,"GND")): d.a.add_patch(Rectangle((4.4,y-.17),.6,.34,fc="#cccccc",ec=K)); d.t(4.7,y,str(n),fs=9.5); d.t(4.25,y,m,G,ha="right",fs=9.5)
for y,n in ((4.7,5),(2.5,4)): d.a.add_patch(Rectangle((7.6,y-.17),.6,.34,fc="white",ec=B,lw=2)); d.t(7.9,y,str(n),B,fs=9.5,fontweight="bold")
d.t(7.75,4.3,"VCC, lifted",B,ha="left",fs=9.5); d.t(7.75,2.1,"output, lifted",B,ha="left",fs=9.5)
d.part(8.2,4.7,9.9,"R1 10 Ω",B); d.part(9.9,4.7,11.6,"FB1",B,kind="fb"); d.a.add_patch(Rectangle((11.6,4.48),.9,.44,fc="#e0c068",ec=K)); d.t(12.05,4.05,"old pad 5\n(supply)",G,fs=9.5)
d.part(8.2,2.5,11.6,"R2 47–100 Ω",B); d.a.add_patch(Rectangle((11.6,2.28),.9,.44,fc="#e0c068",ec=K)); d.t(12.05,1.85,"old pad 4\n(clock net)",G,fs=9.5)
d.w((8.4,4.7),(8.4,5.9),(6.5,5.9),c=B); d.w((6.5,5.7),(6.5,6.1),c=B,lw=2.5); d.w((6.36,5.7),(6.36,6.1),c=B,lw=2.5); d.w((6.36,5.9),(3.0,5.9),(3.0,1.5),(4.7,1.5),(4.7,2.33),c=B); d.dot(8.4,4.7,B); d.t(6.43,6.4,"C2 0.1 µF, as short as possible across the top of the chip",B,fs=9.5)
d.t(.1,.55,"Pins 1, 2 and 3 stay soldered. Not to scale.",G,ha="left",fs=9.5); d.save("ic202_mod")
