# Hardware changes against QMX birdies

For builders. What could be changed in the radio, why, with which parts, and what to expect.

**No modification here has been built or tested.** The ranking rests on measurements of one QMX (60 to 15 m, firmware 1_04_007, dummy load), the third-party Rev 1 schematic by G4GIR, and calculation. Boards differ: check every part number and connection on your own board with a meter first.

**If you do only one thing: modification B.** It tests the main suspicion, needs one lifted pin and two parts, and can be undone.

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
| [25 MHz harmonics](BIRDIES.md#src-25mhz) | −62 dBFS | 14.2977, 21.4406, 7.1549 | supply shared by the 25 MHz gate and the synthesizer | **B, C**, then G |
| [Audio clock lines](BIRDIES.md#src-audio) | −80 | 14.242, 14.057 | not located | F; for the mixtures with 25 MHz also B, C |
| [Audio noise bands](BIRDIES.md#src-audio) | +11 dB of noise | 21.315, 14.242, 21.080 | not known | F, uncertain |
| [Supply lines](BIRDIES.md#src-supply) | −90 | 5.2355, 7.0970, 7.2133, 10.1219 | mixer input | firmware; **E, D**, or J |
| 58.333 kHz lines | −100 | multiples of 58.333 kHz | mixer input; source unknown, not the backlight | find the source first |
| [Fixed tones](BIRDIES.md#src-fixed) at 1000 and 2000 Hz | −106 | any | USB | K |
| Fixed tones at 1500 Hz | about −106 | any | audio blocks of the firmware | none |
| [Noise in the centre](BIRDIES.md#7-the-noise-in-the-centre) | | panadapter only | supply noise in the synthesizer? | I, A |

Supply lines matter more than their level suggests: they stay at a fixed radio frequency, so retuning moves them in the window but does not remove them.

## Ranking

Rank = chance that it works, times what it would improve.

| Rank | Change | Chance | Effort |
|---|---|---|---|
| 1 | **B** filter in the supply of the 25 MHz gate | fair to good | one SOT-23 pin lifted |
| 2 | **C** resistor in the output of the 25 MHz gate | fair | one SOT-23 pin lifted |
| 3 | **E, D** filter the two bias feeds of the antenna path | fair | E easy, D moderate |
| 4 | **J** calm the supply converters | fair | easy to moderate |
| 5 | **F** resistors in the audio clock lines | fair for the lines, open for the noise | hard: cut tracks |
| 6 | **G** filter in the mixer supply | low to fair | one pin lifted |
| 7 | **A** damping capacitor | sure to do what is calculated, but small benefit | easy |
| 8 | **I** own regulator for the synthesizer | low to fair | hard; can stop the radio from starting |
| 9 | Low-pass filter before the mixer | low for birdies, which arise inside the radio | moderate |
| 10 | **K** ferrite on the USB cable | fair, small benefit | none |

## The changes one by one

### A, B, C: clean up the 25 MHz reference
**Reasoning.** The gate IC202 passes the 25 MHz on to the synthesizer and to the CPU. At every edge it draws a short spike of current from a supply node that it shares with the synthesizer. The spike can shift the edges of the LO. That fits the observations: levels grow with the LO frequency, and the disturbance rings near 400 MHz. It is not proven.

- **B:** 33 Ω in the supply pin of IC202, with 0.1 µF directly at the pin. Stronger variant: ferrite 600 Ω + 10 Ω + 0.1 µF. Calculated: 26 or 47 dB less gate noise at the synthesizer at 400 MHz.
- **C:** 47 Ω, later 100 Ω, in the output of IC202. Slower edges: calculated 7 or 12 dB less at 400 MHz.
- **A:** 22 µF with about 1 Ω series resistance across C201 or C202. The present filter, L201 with two 0.1 µF, resonates near 52 kHz and *amplifies* supply noise at 58 kHz by about 11 dB. This damps it. Suzuki also [names](https://groups.io/g/QRPLabs/message/161609) the placement of the bypass capacitors and L201 as weak points.

Drawings, pin-level view, parts and the calculation: **[CLOCK_FILTER_PROPOSAL.md](CLOCK_FILTER_PROPOSAL.md)**.

### D, E, F, G: other places to filter

![Other filters](fig/hw_other.png)

| | Reasoning | Expected effect | Risk |
|---|---|---|---|
| **D** Replace R510 (10 kΩ) by 2 × 5.1 kΩ with 10 nF, 50 V from the middle to ground | R510 ties the raw +12 V, which carries the converters' current pulses, straight to the antenna path. The supply lines depend on the impedance there, which fits but does not prove this path | about 60 dB more rejection at 7 MHz *on this path* | check receive/transmit switching |
| **E** 0.1 µF from the junction R516/R517/L514 to ground | the similar network R514/R515/L504 has this capacitor (C513); the schematic shows none here | supply lines weaker, if they come this way | low |
| **F** 47 Ω in series with MCLK, then BCK and WS, at the CPU end | slower edges on lines that run to two chips. Also [suggested by Ryuji Suzuki, AB1WX](https://groups.io/g/QRPLabs/message/161776) | weaker audio clock lines | tracks must be cut; best in a new board |
| **G** 10 Ω in the supply of the mixer IC403 (pin 16), 0.1 µF + 10 µF to ground | noise there moves the point at which the mixer switches. IC403 shares 5 V with IC402 and the op-amps | less of whatever enters through this supply | low |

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
A low-noise 3.3 V regulator for IC204 only. It removes slow supply noise that a coil cannot, and may lower the noise in the centre. The Elecraft KX2 does it this way.

**Warning:** do not feed the TCXO or the gate IC202 from the 5 V rail. The CPU makes that rail itself and gets its clock from the TCXO, so the radio might not start. IC204 must not be left unpowered while its I2C lines are pulled up.

### K: ferrite on the USB cable
Or a USB isolator, or another port. The tones at 1000 and 2000 Hz follow the PC's clock.

## Ideas for a new board
The Elecraft KX2 is a similar receiver with the same synthesizer. Vojtech Bubnik, OK1IAK, [compared the two](https://groups.io/g/QRPLabs/message/166836). From its schematic:

| KX2 | Benefit in the QMX |
|---|---|
| steeper filter before the ADC: by calculation 17 dB more loss at 48 kHz, 25 dB more at 96 kHz, for 4 dB of loss at 12 kHz | no folding of strong stations |
| synthesizer runs at 4 times the LO, a flip-flop makes I and Q | better mirror image rejection |
| own regulator for the synthesizer | see I |
| supply converter locked to a chosen frequency | lines stay where they are harmless |
| input filters with several resonant circuits | broadcast stations stay out, see [STRONG_SIGNALS.md](STRONG_SIGNALS.md) |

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
