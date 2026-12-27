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
d.dot(5.9,6.9); d.w((5.9,6.9),(5.9,6.2),c=B); d.a.add_patch(Rectangle((5.78,5.6),.24,.6,fc="white",ec=B,lw=1.6,zorder=3)); d.t(6.15,5.9,"B  R1 33 Ω",B,ha="left",fs=9.5); d.w((5.9,5.6),(5.9,3.6),c=B); d.dot(5.9,4.85,B)
d.w((5.9,4.85),(6.6,4.85),c=B); d.cap(6.6,4.85,"B  C2 0.1 µF\nat pins 5, 3",B,L=.8)
d.w((9.5,6.9),(9.5,5.6),(10.6,5.6)); d.dot(9.5,5.6); d.w((9.5,5.6),(9.5,4.9),(10.6,4.9)); d.t(10.5,5.76,"VDD",G,ha="right",fs=8.5); d.t(10.5,5.06,"VDDO",G,ha="right",fs=8.5)
d.part(6.6,3.0,9.0,"",B); d.t(7.7,2.68,"C  R2 47–100 Ω",B,fs=9.5); d.dot(9.0,3.0); d.w((9.0,3.0),(9.0,4.35),(10.6,4.35)); d.w((9.0,3.0),(9.0,1.5),(10.6,1.5)); d.t(10.5,4.51,"XA",G,ha="right",fs=8.5); chips(d); d.save("clock_proposed")
# ---- pin level sketch
d=D(11,5.6,14,7.4,"Working on IC202 (SOT-23-5, seen from above)")
d.a.add_patch(FancyBboxPatch((5,2.0),2.6,3.2,boxstyle="round,pad=0,rounding_size=.12",fc="#f2f2f2",ec=K,lw=1.8)); d.t(6.3,3.6,"IC202\n74AHC1G00",fs=11); d.a.add_patch(Circle((5.3,4.9),.09,color=K))
for y,n,m in ((4.7,1,"input"),(3.6,2,"input"),(2.5,3,"GND")): d.a.add_patch(Rectangle((4.4,y-.17),.6,.34,fc="#cccccc",ec=K)); d.t(4.7,y,str(n),fs=9.5); d.t(4.25,y,m,G,ha="right",fs=9.5)
for y,n in ((4.7,5),(2.5,4)): d.a.add_patch(Rectangle((7.6,y-.17),.6,.34,fc="white",ec=B,lw=2)); d.t(7.9,y,str(n),B,fs=9.5,fontweight="bold")
d.t(7.75,4.3,"VCC, lifted",B,ha="left",fs=9.5); d.t(7.75,2.1,"output, lifted",B,ha="left",fs=9.5)
d.part(8.2,4.7,11.6,"R1 33 Ω",B); d.a.add_patch(Rectangle((11.6,4.48),.9,.44,fc="#e0c068",ec=K)); d.t(12.05,4.05,"old pad 5\n(supply)",G,fs=9.5)
d.part(8.2,2.5,11.6,"R2 47–100 Ω",B); d.a.add_patch(Rectangle((11.6,2.28),.9,.44,fc="#e0c068",ec=K)); d.t(12.05,1.85,"old pad 4\n(clock net)",G,fs=9.5)
d.w((8.4,4.7),(8.4,5.9),(6.5,5.9),c=B); d.w((6.5,5.7),(6.5,6.1),c=B,lw=2.5); d.w((6.36,5.7),(6.36,6.1),c=B,lw=2.5); d.w((6.36,5.9),(3.0,5.9),(3.0,1.5),(4.7,1.5),(4.7,2.33),c=B); d.dot(8.4,4.7,B); d.t(6.43,6.4,"C2 0.1 µF, as short as possible across the top of the chip",B,fs=9.5)
d.t(.1,.55,"Pins 1, 2 and 3 stay soldered. Not to scale.",G,ha="left",fs=9.5); d.save("ic202_mod")
# ---- modification I (HARDWARE.md): own regulator for the synthesizer
d=D(13,6,16.2,8,"Modification I: blue parts are new")
d.t(.5,4.6,"VDD\n3.3 V",fs=9.5); d.part(.9,4.6,2.7,"L201 47 µH",kind="l"); d.w((2.7,4.6),(8.4,4.6)); d.dot(3.1,4.6); d.cap(3.1,4.6,"C201, C202\n2 × 0.1 µF")
d.box(4.9,1.2,1.7,1.2,"TCXO\n25 MHz"); d.dot(5.75,4.6); d.w((5.75,4.6),(5.75,2.4)); d.part(6.6,1.8,7.9,"C203",kind="c",dy=.42); d.box(7.9,1.2,1.9,1.2,"IC202\ngate"); d.w((8.4,4.6),(8.4,2.4)); d.dot(8.4,4.6)
d.t(.55,6.6,"VCC\n5 V",fs=9.5); d.w((.95,6.6),(4.9,6.6),c=B); d.dot(3.1,6.6,B); d.cap(3.1,6.6,"1 µF",B,L=.8); d.box(4.9,6.1,2.6,1.0,"3.3 V regulator,\nlow noise",B,fs=10); d.w((6.2,6.1),(6.2,5.75),c=B); d.gnd(6.2,5.75,B)
d.w((7.5,6.6),(10.9,6.6),(10.9,4.5),(11.7,4.5),c=B); d.dot(9.1,6.6,B); d.cap(9.1,6.6,"1 µF",B,L=.8); d.dot(10.9,5.2,B); d.w((10.9,5.2),(11.7,5.2),c=B); d.t(11.6,5.36,"VDD",G,ha="right",fs=8.5); d.t(11.6,4.66,"VDDO",G,ha="right",fs=8.5)
d.w((9.55,4.6),(10.2,4.6),c=O,ls=(0,(2,2))); d.w((8.4,4.6),(9.3,4.6)); d.t(9.75,4.6,"×",O,fs=20,fontweight="bold"); d.t(9.75,4.15,"cut here",O,fs=9.5)
d.box(11.7,3.1,2.2,2.6,"IC204\nMS5351M\nsynthesizer"); d.w((9.8,1.8),(10.9,1.8),(10.9,3.6),(11.7,3.6)); d.t(11.6,3.76,"XA",G,ha="right",fs=8.5); d.dot(10.9,1.8); d.w((10.9,1.8),(11.7,1.8)); d.t(11.8,1.8,"to the CPU",ha="left",fs=9.5); d.w((13.9,4.4),(14.5,4.4)); d.t(14.6,4.4,"LO to\nthe mixer",ha="left",fs=9.5)
d.t(.3,.35,"The TCXO and the gate stay on the old supply: the CPU needs their clock before it can switch on the 5 V.",G,ha="left",fs=9.5); d.save("modi_circuit")
# ---- modifications F and M (HARDWARE.md): one cut in the audio clock line, three things to try
d=D(13,7.4,17.4,9.9,"")
for y,l,c,s in ((7.0,"Today, and as a control after the cut: a wire bridge",K,0),(4.0,"F  Slower edges: resistor and small capacitor",B,1),(.6,"M  Own oscillator: the CPU's clock is no longer used",B,2)):
    d.t(.2,y+2.35,l,c,ha="left",fs=12,fontweight="bold"); d.box(.3,y,2.7,1.5,"CPU IC203\nPC9, pin 66",fs=9.5); d.w((3.0,y+.75),(4.6,y+.75)); d.w((7.0,y+.75),(11.2,y+.75)); d.dot(11.2,y+.75); d.w((11.2,y+.75),(11.2,y+1.35),(12.0,y+1.35)); d.w((11.2,y+.75),(11.2,y+.15),(12.0,y+.15))
    d.box(12.0,y+.95,4.9,.8,"ADC IC407, SCKI, pin 18",fs=9.5); d.box(12.0,y-.25,4.9,.8,"DAC IC401, MCLK, pin 4",fs=9.5); d.t(9.3,y+1.0,"24.58 MHz" if s<2 else "24.576 MHz",G,fs=9)
    if s==0: d.w((4.6,y+.75),(7.0,y+.75)); d.t(5.8,y+1.05,"cut here, then bridge",O,fs=9.5); d.t(5.8,y+.75,"×",O,fs=18,fontweight="bold")
    if s==1: d.part(4.6,y+.75,7.0,"47 Ω",B); d.dot(7.3,y+.75,B); d.cap(7.3,y+.75,"22 pF",B,L=.8)
    if s==2: d.t(4.75,y+.75,"×",O,fs=18,fontweight="bold"); d.t(4.75,y+.4,"open",O,fs=9.5); d.box(5.3,y-.35,2.4,.8,"oscillator\n24.576 MHz",B,fs=9.5); d.part(7.7,y+.05,9.3,"47 Ω",B,dy=.3); d.w((9.3,y+.05),(9.7,y+.05),(9.7,y+.75),c=B); d.dot(9.7,y+.75,B); d.w((6.5,y+.45),(6.5,y+1.35),c=B); d.part(6.5,y+1.35,8.6,"33 Ω",B,dy=.3); d.t(8.7,y+1.35,"VDD 3.3 V",ha="left",fs=9.5); d.w((6.5,y+1.05),(5.9,y+1.05),c=B); d.dot(6.5,y+1.05,B); d.t(5.75,y+1.4,"0.1 µF to ground",B,ha="right",fs=9); d.w((5.9,y+1.05),(5.9,y+1.4),c=B)
d.save("modm_circuit")
# ---- modification L (HARDWARE.md): supply pin of the CPU's PLLs
d=D(13,5.2,17.4,6.6,"")
for x,l,c in ((.3,"Today",K),(8.6,"With modification L: blue parts are new",B)): d.t(x,6.25,l,c,ha="left",fs=13,fontweight="bold")
for x0,new in ((0,False),(8.6,True)):
    d.t(x0+.55,4.6,"VDD\n3.3 V",fs=9.5); d.part(x0+1,4.6,x0+2.8,"L202 47 µH",kind="l"); d.w((x0+2.8,4.6),(x0+6.0,4.6),c=K if new else O,lw=1.5 if new else 3); d.box(x0+6.0,1.9,2.0,3.3,"CPU\nIC203\n\nPLLs"); d.dot(x0+3.2,4.6); d.cap(x0+3.2,4.6,"C214\n0.1 µF")
    d.t(x0+5.9,4.83,"pin 22, VDDA",G,ha="right",fs=8.5); d.w((x0+6.0,2.4),(x0+5.6,2.4),(x0+5.6,2.15)); d.gnd(x0+5.6,2.15); d.t(x0+5.5,2.62,"pin 20, VSSA",G,ha="right",fs=8.5)
    if new: d.dot(x0+4.7,4.6,B); d.w((x0+4.7,4.6),(x0+4.7,4.3),c=B); d.a.add_patch(Rectangle((x0+4.58,3.75),.24,.55,fc="white",ec=B,lw=1.6,zorder=3)); d.t(x0+4.95,4.03,"1 Ω",B,ha="left",fs=9.5); d.cap(x0+4.7,3.75,"22 µF",B,L=.8)
d.t(.3,1.0,"Coil and capacitor swing together at 73 kHz.\nSupply noise near that frequency arrives stronger at the PLL.",O,ha="left",fs=10); d.t(8.9,1.0,"The large capacitor swallows the noise,\nthe 1 Ω resistor stops the swinging.",B,ha="left",fs=10); d.save("modl_circuit")
# ---- its effect, calculated: coil with 1 ohm, load 200 ohm
f=np.logspace(3,6,1500); q=lambda f,n: (lambda w: (lambda Z: 20*np.log10(abs(Z/(Z+1+w*47e-6)*(1+1/200))))(1/(w*1e-7+1/200+(1/(1+1/(w*22e-6)) if n else 0))))(2j*np.pi*np.asarray(f,float))
fig,a=plt.subplots(figsize=(10,4.8),constrained_layout=True); a.axhline(0,color=G,lw=1); a.plot(f/1e3,q(f,0),color=O,lw=2.2); a.plot(f/1e3,q(f,1),color=B,lw=2.2); a.set_xscale("log"); a.set(xlim=(1,1000),ylim=(-62,24),xlabel="frequency of the supply noise, kHz",ylabel="noise at the PLL's pin against the supply, dB"); a.set_xticks([1,10,100,1000],["1","10","100","1000"])
a.grid(color="#e7e7e7",lw=.8); a.set_axisbelow(True); a.spines[["top","right"]].set_visible(False); a.set_title("Calculated: what the filter in front of the PLL lets through",loc="left",fontsize=12.5)
for x,l,h in ((58.333,"58.3 kHz timer","right"),(116.343,"116.3 kHz supply","left")):
    u,v=float(q(x*1e3,0)),float(q(x*1e3,1)); a.annotate("",(x,v+1),(x,u-1),arrowprops=dict(arrowstyle="-|>",color=K,lw=1.4)); a.plot([x],[u],"o",color=O,ms=8,mec="white"); a.plot([x],[v],"o",color=B,ms=8,mec="white"); a.text(x*(.93 if h=="right" else 1.75),-12 if h=="right" else -7,f"{l}:\n{u-v:.0f} dB less",ha=h,va="center",fontsize=9.5)
a.text(90,17,"today: stronger than the supply noise itself",fontsize=9.5,va="center"); a.text(1.15,-13,"with modification L",fontsize=9.5); a.text(1.05,1.5,"0 dB: passes unchanged",fontsize=8.5,color=G); fig.savefig("docs/fig/modl_filter.png",dpi=130); plt.close(fig)
# ---- finding the place
d=D(12,6.2,15.4,8,"Finding C214: it is wired to pins 20 to 22 of the CPU (seen from above)")
d.a.add_patch(FancyBboxPatch((9.2,.9),5.2,5.9,boxstyle="round,pad=0,rounding_size=.12",fc="#f2f2f2",ec=K,lw=1.8)); d.t(11.8,3.9,"IC203\nCPU, 100 pins",fs=11); d.a.add_patch(Circle((9.6,6.4),.12,color=K)); d.t(9.85,6.4,"pin 1",G,ha="left",fs=9)
Y={1:6.4,2:6.05,19:4.25,20:3.6,21:2.95,22:2.3,23:1.65,25:1.15}
for n,y in Y.items(): h=n in (20,21,22); d.a.add_patch(Rectangle((8.65,y-.12),.55,.24,fc=O if n in (21,22) else "#cccccc",ec=K,lw=1)); d.t(9.35,y,str(n),K,ha="left",fs=9,fontweight="bold" if h else "normal") if n>2 else None
d.t(8.92,5.2,"⋮",fs=14)
d.w((8.65,2.3),(4.0,2.3),c=O,lw=2.5); d.w((8.65,2.95),(8.2,2.95),(8.2,2.3),c=O,lw=2.5); d.dot(8.2,2.3,O); d.w((8.65,3.6),(4.0,3.6)); d.t(8.5,2.02,"VDDA, VREF+",G,ha="right",fs=9); d.t(8.5,3.85,"ground (VSSA)",G,ha="right",fs=9)
d.part(1.2,2.3,4.0,"L202 47 µH",kind="l"); d.t(.9,2.3,"VDD",ha="right",fs=9.5)
d.w((6.0,3.6),(6.0,3.03)); d.w((6.0,2.87),(6.0,2.3),c=O); 
for y in (3.03,2.87): d.w((5.75,y),(6.25,y),lw=3)
d.t(6.35,2.95,"C214",ha="left",fs=10); d.dot(6.0,3.6); d.dot(6.0,2.3,O)
d.dot(4.6,3.6,B); d.dot(4.6,2.3,B); d.w((4.6,3.6),(4.6,3.33),c=B); d.w((4.35,3.33),(4.85,3.33),c=B,lw=3); d.w((4.35,3.2),(4.85,3.2),c=B,lw=3); d.w((4.6,3.2),(4.6,2.95),c=B); d.a.add_patch(Rectangle((4.48,2.5),.24,.45,fc="white",ec=B,lw=1.6,zorder=3)); d.w((4.6,2.5),(4.6,2.3),c=B); d.t(4.25,3.27,"22 µF",B,ha="right",fs=10); d.t(4.35,2.73,"1 Ω",B,ha="right",fs=10)
d.t(.1,6.05,"Check with an ohmmeter, radio off and unplugged:\n1  one end of C214: about 0 Ω to pin 22\n2  the other end: about 0 Ω to ground\n3  the end at pin 22 also leads straight to one end of L202\nOther capacitors reach pin 22 only through the coil.",ha="left",va="center",fs=9.8); d.t(.1,.55,"Connections, not the real positions of the parts. Not to scale.",G,ha="left",fs=9.5); d.save("modl_place")
