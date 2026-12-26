from clockfig import D,K,G,B,O
d=D(12.5,7.2,15.2,9.4,"Other places to filter: blue parts are new")
# R510
d.t(.1,8.45,"D  Feed resistor R510 (only boards of Rev 1)",ha="left",fontweight="bold"); d.t(.6,7.4,"+12 V"); d.part(1.0,7.4,2.9,"5.1 kΩ",B); d.dot(2.9,7.4,B); d.part(2.9,7.4,4.8,"5.1 kΩ",B); d.cap(2.9,7.4,"10 nF, 50 V",B,L=.95); d.w((4.8,7.4),(5.8,7.4)); d.t(5.9,7.4,"receive switch Q508\n(antenna path)",ha="left",fs=9.5); d.t(4.0,8.0,"replaces R510 (10 kΩ)",G,fs=9)
# R517
d.t(8.6,8.45,"E  Junction of R516, R517, L514",ha="left",fontweight="bold"); d.t(9.0,7.4,"VCC"); d.part(9.4,7.4,11.1,"R517 1 kΩ"); d.dot(11.1,7.4); d.cap(11.1,7.4,"0.1 µF",B,L=.95); d.part(11.1,7.4,13.0,"L514",kind="l"); d.t(13.1,7.4,"antenna\npath",ha="left",fs=9.5)
# I2S
d.t(.1,5.25,"F  Audio clocks, close to the CPU",ha="left",fontweight="bold"); d.box(.4,1.5,1.9,3.1,"STM32"); 
for y,n in ((4.1,"MCLK 24.58 MHz"),(3.05,"BCK 3.07 MHz"),(2.0,"WS 48 kHz")):
    d.part(2.3,y,4.2,"47 Ω",B,dy=.3); d.w((4.2,y),(6.0,y)); d.t(4.9,y+.22,n,G,fs=8.5)
d.box(6.0,1.5,1.7,3.1,"PCM1804\nADC\nCS4334\nDAC")
# mixer supply
d.t(8.6,5.25,"G  Mixer supply, pin 16 of IC403",ha="left",fontweight="bold"); d.t(9.0,4.1,"VCC"); d.part(9.4,4.1,11.1,"10 Ω",B); d.dot(11.1,4.1,B); d.cap(11.1,4.1,"0.1 µF\n+ 10 µF",B,L=1.1); d.w((11.1,4.1),(12.6,4.1)); d.box(12.6,3.5,1.9,1.2,"IC403\nmixer")
d.t(.1,.6,"Part numbers from the third-party Rev 1 schematic. Check them on your own board.",G,ha="left",fs=9.5)
d.save("hw_other")
