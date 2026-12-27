# Hardware changes against QMX birdies

For builders. What could be changed in the radio, why, with which parts, and what to expect.

**No modification here has been built or tested.** The ranking rests on measurements of one QMX (60 to 15 m, firmware 1_04_007, dummy load), the third-party Rev 1 schematic by G4GIR, and calculation. Our radio is probably Rev 2 or later, because Rev 1 was the 80 to 20 m version. We compared the official schematics of [Rev 2](https://qrp-labs.com/images/qmx/manuals/schematics_rev2.pdf) and [Rev 5](https://qrp-labs.com/images/qmx/manuals/schematics_rev5.pdf): the 25 MHz circuit and the mixer are the same, R510 is not (see D). Boards differ: check every part number and connection on your own board with a meter first.

**If you do only one thing: modification B, then G.** Do them one at a time and measure in between, so that the result shows which way is real. Each needs one lifted pin and two or three parts, and can be undone.

![Where to look](fig/board_map.png)

How to do and report a modification, step by step: [HANDOFF.md](HANDOFF.md). Why the birdies exist at all: [BIRDIES.md](BIRDIES.md).

## Before you solder: what costs nothing

| Change | Effect | How sure |
|---|---|---|
| Software: shift the LO by up to 1 or 2 kHz, subtract what remains | worst birdie −62 → −92 dBFS by the LO; each remaining line 48 to 83 dB lower by subtraction | **measured** |
| Firmware: choose the supply frequency so that no harmonic falls within 24 kHz of the LO | removes the 116 kHz lines that no LO shift can remove; at most 0.5 % change needed | calculated |

Even 10 dB less from a modification would leave the strongest birdie near −72 dBFS. So the software remedies stay useful in any case.

## Which change is meant for which birdie?

![Where the birdies come from](fig/path.png)

| Birdies | Strongest | Example dials, MHz | Likely way in | Changes |
|---|---|---|---|---|
| [25 MHz harmonics](BIRDIES.md#src-25mhz) | −62 dBFS | 14.2977, 21.4406, 7.1549 | [four suspects](BIRDIES.md#6-where-do-they-get-in), none proven | **B, G**, then C |
| [Audio clock lines](BIRDIES.md#src-audio) | −80 | 14.242, 14.057 | not located | F; for the mixtures with 25 MHz also B, C |
| [Audio noise bands](BIRDIES.md#src-audio) | +11 dB of noise | 21.315, 14.242, 21.080 | jitter of the audio clock; its cause is [open](HANDOFF.md#job7) | **L**, then F; if the clock proves noisy: **M** |
| [Supply lines](BIRDIES.md#src-supply) | −90 | 5.2355, 7.0970, 7.2133, 10.1219 | mixer input | firmware; **E**, or J; D on Rev 1 |
| 58.333 kHz lines | −100 | multiples of 58.333 kHz | mixer input; source unknown, not the backlight | find the source first |
| [Mirror image](STRONG_SIGNALS.md#the-mirror-image-measured) of stations | −31 to −48 dB | 24 kHz away | I and Q not equal | [below](#mirror-image) |
| [Fixed tones](BIRDIES.md#src-fixed) at 1000 and 2000 Hz | −106 | any | USB | K |
| Fixed tones at 1500 Hz | about −106 | any | audio blocks of the firmware | none |
| [Noise in the centre](BIRDIES.md#7-the-noise-in-the-centre) | | panadapter only | supply noise in the synthesizer? | I, A |

Supply lines matter more than their level suggests: they stay at a fixed radio frequency, so retuning moves them in the window but does not remove them.

## Ranking

Rank = chance that it works, times what it would improve.

| Rank | Change | Chance | Effort |
|---|---|---|---|
| 1 | **B** filter in the supply of the 25 MHz gate | fair to good | one SOT-23 pin lifted |
| 2 | **G** filter in the mixer supply | fair to good | one pin lifted |
| 3 | **C** resistor in the output of the 25 MHz gate | fair | one SOT-23 pin lifted |
| 4 | **E** filter the bias feed of the antenna path | fair; QRP Labs did it on its newest board | easy |
| 5 | **J** calm the supply converters | fair | easy to moderate |
| 6 | **L** capacitor at the supply pin of the CPU's PLLs | good for the 58 and 116 kHz sidebands of the audio clock, uncertain for its noise | easy: one capacitor |
| 7 | **F** resistor and small capacitor in the audio clock line | fair for the lines and the noise bands | hard: cut a track |
| 8 | **M** own oscillator for the audio converters | good for the noise bands, *if* they are jitter of the clock; nothing for the lines | hard: the same cut, a few parts |
| 9 | **A** damping capacitor | sure to do what is calculated, but small benefit | easy |
| 10 | **I** own regulator for the synthesizer | low to fair | hard; can stop the radio from starting |
| 11 | Low-pass filter before the mixer | low for birdies, which arise inside the radio | moderate |
| 12 | **K** ferrite on the USB cable | fair, small benefit | none |

## The changes one by one

### A, B, C: clean up the 25 MHz reference
**Reasoning.** The gate IC202 passes the 25 MHz on to the synthesizer and to the CPU. At every edge it draws a short spike of current from a supply node that it shares with the synthesizer. The spike can reach the LO outputs and with them the mixer. That fits the observations: levels grow with the LO frequency, and the disturbance rings near 400 MHz. It is not proven, and it is [not the only possible way](BIRDIES.md#6-where-do-they-get-in).

- **B:** 33 Ω in the supply pin of IC202, with 0.1 µF directly at the pin. Stronger variant: ferrite 600 Ω + 10 Ω + 0.1 µF. Calculated: 26 or 47 dB less gate noise at the synthesizer at 400 MHz.
- **C:** 47 Ω, later 100 Ω, in the output of IC202. Slower edges: calculated 7 or 12 dB less at 400 MHz.
- **A:** 22 µF with about 1 Ω series resistance across C201 or C202. The present filter, L201 with two 0.1 µF, resonates near 52 kHz and *amplifies* supply noise at 58 kHz by about 11 dB. This damps it. Suzuki also [names](https://groups.io/g/QRPLabs/message/161609) the placement of the bypass capacitors and L201 as weak points.

Drawings, pin-level view, parts and the calculation: **[CLOCK_FILTER_PROPOSAL.md](CLOCK_FILTER_PROPOSAL.md)**.

### D, E, F, G: other places to filter

![Other filters](fig/hw_other.png)

| | Reasoning | Expected effect | Risk |
|---|---|---|---|
| **D** Replace R510 (10 kΩ) by 2 × 5.1 kΩ with 10 nF, 50 V from the middle to ground | R510 ties the raw +12 V, which carries the converters' current pulses, straight to the antenna path. The supply lines depend on the impedance there, which fits but does not prove this path | about 60 dB more rejection at 7 MHz *on this path* | **only for Rev 1.** From Rev 2 on, R510 is 470 kΩ: 33 dB less gets through, nothing to do. Check receive/transmit switching |
| **E** 0.1 µF from the junction R516/R517/L514 to ground | the similar network R514/R515/L504 has this capacitor (C513); the QMX schematics show none here, up to Rev 5. QRP Labs added it (C530) in the [QMX+2](https://qrp-labs.com/images/qmxp/manuals/schematics5.pdf) | supply lines weaker, if they come this way | low |
| **F** 47 Ω in series with MCLK, at the CPU end; for MCLK better [with 22 pF](#mod-m). Then BCK and WS, at the ADC, which makes them | slower edges on lines that run to two chips. Also [suggested by Ryuji Suzuki, AB1WX](https://groups.io/g/QRPLabs/message/161776) | weaker audio clock lines | tracks must be cut; best in a new board |
| **G** 10 Ω in the supply of the mixer IC403 (pin 16), 0.1 µF + 10 µF to ground | the mixer's switches are driven from this 5 V, unfiltered and shared with IC402 and the op-amps. Noise on it passes into the signal at each switching. That explains more of the observations than a timing error of the LO | 25 MHz birdies weaker, if they come this way | low |

### J: calm the supply converters
0.1 µF ceramic close to Q108 and to the switch of the 3.3 V converter; snubber 10 Ω + 470 pF across D106 and D107; grounded, insulated shield between the supply boards and the receiver coils. This weakens the source and the magnetic pickup in T401 and the filter coils.

**Reports from others** (not checked by us):

| Who | What | Reported effect |
|---|---|---|
| [Ryuji Suzuki, AB1WX](https://groups.io/g/QRPLabs/message/160237) | linear supply with snubbers and filter | noise figure on 10 m from 36 to 27 dB |
| [the same](https://groups.io/g/QRPLabs/message/162794) | shielded coils TDK CLF6045T-331M-H, ferrite sheet | less noise |
| [the same](https://groups.io/g/QRPLabs/message/164223) | back cover on or off | changes birdies and noise |
| [Hans Summers, G0UPL](https://groups.io/g/QRPLabs/message/160856) | linear against switching supply, QMX+ | 2 dB |
| [Wolfgang](https://groups.io/g/QRPLabs/message/159496) | 300 mV of 115 kHz ripple on the 12 V input; sidebands on the *transmitted* signal | about −40 dB against the carrier |

The converters also disturb the 12 V line, so a coil in series with the supply input is worth a try. It helps the transmit signal too.

### I: own regulator for the synthesizer
**IC204 is the synthesizer,** the chip that makes the LO and so decides which frequency you receive. It is an MS5351M, a clone of the Si5351A. Today it shares its 3.3 V supply with the 25 MHz oscillator (TCXO) and the clock gate IC202.

**Aim.** Give IC204 a quiet supply of its own, from a small low-noise 3.3 V regulator. A regulator also removes *slow* supply noise, which the coil L201 lets through. That may lower the noise in the centre. The Elecraft KX2 does it this way.

![Own regulator for the synthesizer](fig/modi_circuit.png)

The regulator needs more than 3.3 V at its input, so it is fed from the 5 V rail. The capacitor values are typical ones: follow the data sheet of your regulator.

**Warning:** do not feed the TCXO or the gate IC202 from the 5 V rail. The CPU makes that rail itself and gets its clock from the TCXO, so the radio might not start.

**Unsolved:** for the same reason IC204 has no supply for a moment at every start, until the 5 V is up. Meanwhile the 25 MHz clock and the pulled-up I2C lines already reach its pins. That can disturb or damage a chip without supply. Whether the MS5351M tolerates it is unknown, so this change is better suited to a new board than to a repair bench.

<a id="mod-l"></a>
### L: capacitor at the supply pin of the CPU's PLLs
**Aim.** Less noise near 21.080, 21.315, 14.242 and 14.058 MHz.

**Reasoning.** The CPU's PLLs, among them the one that makes the audio clock, are fed through pin 22 (VDDA). The QRP Labs schematics of Rev 2 and Rev 5 show L202, 47 µH, and C214, 0.1 µF, in front of it. These two resonate at 1/(2π·√(L·C)) = 73 kHz, so supply noise around that frequency is *amplified*. ST asks for 1 µF in addition to the 0.1 µF ([AN4488](https://www.st.com/resource/en/application_note/an4488-getting-started-with-stm32f4xxxx-mcu-hardware-development-stmicroelectronics.pdf)). 

Two circuits in the radio disturb the audio clock in a regular rhythm: the supply converters at 116.343 kHz and a timer at 58.333 kHz. Each makes the clock's edges come slightly early and late ([measurement](AUDIO_CLOCK_NOISE.md)). Elsewhere in the receiver the 58 kHz lines are clearly the weaker ones, but at the clock they disturb at least as much. This filter could be the reason: it amplifies 58 kHz and weakens 116 kHz.

![Supply filter of the PLLs, today and with modification L](fig/modl_circuit.png)

**Change.** 22 µF ceramic, 6.3 V or more, in series with 1 Ω, across C214. C214 stays. Calculated from the supply to the pin, with 1 Ω assumed for the coil:

| | 58.3 kHz | 73 kHz | 116.3 kHz |
|---|---|---|---|
| Today | +8 dB | +16 | -4 |
| With L | -25 dB | -27 | -31 |

0 dB means that supply noise reaches the PLL unchanged, plus means amplified, minus means weakened:

![What the filter lets through](fig/modl_filter.png)

**Finding the place.** We do not know where C214 sits on the board; the drawing shows how it is connected. Look for it with an ohmmeter, with the radio switched off and unplugged:

![Finding C214](fig/modl_place.png)

**Expected.** *If the disturbance comes through this pin,* the 58.333 kHz lines beside the audio clock fall by about 33 dB and the 116.343 kHz lines by about 27. That is a clear test. **Whether the broad noise falls too is uncertain:** supply noise passing the resonance should leave a hump 73 kHz beside the clock multiple, and we see none. The PLL's own noise would not change.

**Risk.** Low. The pin rises a little later at power-on; if the radio does not start reliably, take the capacitor off again. The board has fine pitch: check for shorts first. Before and after: [job 7](HANDOFF.md#job7).

**L, F and M differ.** L makes the CPU's clock *steadier*. F makes its edges slower, so all its high multiples get weaker, and the noise beside them by the same number of dB. M replaces the clock. F and M need a cut track: [next section](#mod-m).

<a id="mod-m"></a>
### F and M: one cut in the audio clock line
**Aim.** No noise bands near 21.080, 21.315, 14.242 and 14.058 MHz.

**Reasoning.** The ADC IC407 is the *master* of the audio timing: in the schematics of Rev 2 and Rev 5 its pin S/M is grounded, and by its [data sheet](https://www.ti.com/lit/gpn/pcm1804) it then makes all other audio signals itself. The CPU only delivers the raw 24.58 MHz clock (MCLK). So this clock can come from somewhere else. A small crystal oscillator has a jitter of about 1 ps, against about 600 ps that we need to explain the noise.

One cut in the track allows three things to be tried, one after the other:

![Three things to try after one cut](fig/modm_circuit.png)

1. **Bridge the cut** and measure. Nothing should have changed.
2. **F:** 47 Ω and 22 pF. The clock's high multiples get weaker, and the noise beside them.
3. **M:** remove F, leave the cut open, and connect the oscillator (3.3 V, CMOS output).

| | Noise at 21.080 MHz | Noise at 21.315 MHz |
|---|---|---|
| Today, measured | +6 dB | about +10 dB |
| F with 47 Ω alone | +3.6 | +4.7 |
| F with 47 Ω and 22 pF | +1.5 | +1.7 |
| M | none, *if* the noise is jitter | none, *if* the noise is jitter |

*Calculated.* F assumes 25 Ω inside the CPU's output and 20 pF of line and pins, and that the clock line itself is what disturbs the receiver. The clock pulses stay longer than the 11 ns that the ADC needs.

**Try before you cut:** [job 7](HANDOFF.md#job7) shows whether the clock is noisy at all.

**Side effects of M**
- The birdies of the audio clock stay. They move by a few kHz.
- The clock is no longer tied to the 25 MHz reference. The suppressor would have to measure its frequency once instead of calculating it.
- The audio pitch changes by about 2 Hz.
- Not known: whether the firmware accepts it.

**Risk.** Never connect the oscillator while the CPU's output is still connected: the two outputs would work against each other. The pin at the CPU is very fine, so cut the track, do not lift the pin. We do not know where the track runs on the board.

### K: ferrite on the USB cable
Or a USB isolator, or another port. The tones at 1000 and 2000 Hz follow the PC's clock.

<a id="mirror-image"></a>
## Against the mirror image
A strong station leaves a ghost 24 kHz away, because I and Q are not exactly equal and not exactly 90° apart. Measured on this radio: −31 dB (17 m) to −48 dB (15 m).

![Where the mirror image comes from](fig/image_origin.png)

| Rank | Change | Why |
|---|---|---|
| 1 | **Correct I and Q in software,** separately for each audio frequency | no soldering, removes all causes at once. The [manual](https://qrp-labs.com/images/qmx/manuals/operation_1_05_000.pdf) says the firmware has no correction yet and that a later one probably will |
| 2 | **Output divider N divisible by 4** | 13 dB better on 30 m; the firmware's dividers there and on most bands already are |
| 3 | **Equal mixer capacitors C416 to C419:** 1 %, C0G, or picked with a meter | 5 % difference alone limits the image to about −39 dB at 12 kHz. Our data fit about 3 %, but not firmly |
| 4 | **0.1 % resistors** for R413, R414, R416, R417, R420, R421; equal C422 to C425 | 1 % difference in gain limits the image to −46 dB |
| 5 | Check the winding of T401 | only if the image is much worse than here; the manual names it as the usual fault |

2 to 5 are calculated or measured in part; no part has been changed.

## Ideas for a new board
The Elecraft KX2 is a similar receiver with the same synthesizer. Vojtech Bubnik, OK1IAK, [compared the two](https://groups.io/g/QRPLabs/message/166836). From its schematic:

| KX2 | Benefit in the QMX |
|---|---|
| steeper filter before the ADC: by calculation 17 dB more loss at 48 kHz, 25 dB more at 96 kHz, for 4 dB of loss at 12 kHz | no folding of strong stations |
| synthesizer runs at 4 times the LO, two flip-flops make I and Q | mainly for 160 and 80 m, where the synthesizer cannot go low enough within its data sheet. For the image alone it is hardly worth it: software also corrects the errors of the capacitors and the gain |
| own regulator for the synthesizer | see I |
| supply converter locked to a chosen frequency | lines stay where they are harmless |
| input filters with several resonant circuits | broadcast stations stay out, see [STRONG_SIGNALS.md](STRONG_SIGNALS.md) |

On the Rev 1 board the 25 MHz oscillator and its gate lie almost exactly behind the mixer IC403, on the other side. More distance, or solid ground between them, would be worth trying in a new layout.

Also: separate supply filters for VDD and VDDO of the synthesizer, and one common clock for synthesizer and ADC, as [suggested by Anders Helmersson, SM5KAE](https://groups.io/g/QRPLabs/message/152830).

## Not recommended
- **A cleaner external supply, or 9 V instead of 12 V, against the strong birdies:** measured, no change ([test](REPORT.md#backlight-and-supply)).
- **Resistors in CLK0 and CLK1:** slower edges make the mixer more sensitive to noise.
- **Spreading the supply frequency:** turns lines into raised noise.
- **H, larger C426 and C427:** aimed at folding in the ADC, which is not the main path of the birdies.
- **Another synthesizer because of its fractional dividers:** they do not make the birdies ([test](BIRDIES.md#5-what-is-it-not)).

## Safety
- Remove power **and USB** before soldering. Use ESD protection. Lifted pins can break, and changes may affect the warranty.
- First power-up from a supply with current limit.
- The synthesizer also makes the transmit signal. After any change near it, check frequency, output and receive/transmit switching into a dummy load before you use an antenna.
- Never transmit with a short, a test capacitor or a signal generator connected.
