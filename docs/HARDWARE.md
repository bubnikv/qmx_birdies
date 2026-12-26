# QMX birdies: hardware measurements and modifications, most promising first

**No modification here has been built or tested.** The ranking rests on measurements of one QMX (firmware 1_04_007, dummy load), the third-party Rev 1 schematic by G4GIR, and calculation. Check every part number and connection on your own board. Drawings, values and pin-level views for A, B and C: `CLOCK_FILTER_PROPOSAL.md`; for the others: `HW_FIXES_PROPOSAL.md`.

## Before soldering: what costs nothing

| Rank | Change | Expected win | Basis |
|---|---|---|---|
| 1 | Software: choose the LO within 1 to 2 kHz, subtract what remains | worst birdie −62 → −92 dBFS by LO choice; 48 to 83 dB off each remaining line by subtraction | **measured** |
| 2 | Firmware: choose the supply divider so that no harmonic falls within 24 kHz of the *LO* | removes the 116 kHz lines (−90 dBFS) that no LO shift can remove; at most 7 counts (0.5 %) needed | calculated |

## Modifications

Win = chance that it works, times what it would improve.

The third column links to the noise source each change is meant to cure.

| Rank | Modification | Meant to cure (strongest level, example dials) | Why it could work | Chance | Effort |
|---|---|---|---|---|---|
| 1 | **B.** In the supply of the 25 MHz gate IC202: 33 Ω + 0.1 µF (simple), or ferrite 600 Ω + 10 Ω + 0.1 µF (stronger) | [25 MHz harmonics](BIRDIES.md#src-25mhz) (−62 dBFS; 14.2977, 21.4406, 7.1549 MHz) and their mixtures with the [audio clocks](BIRDIES.md#src-audio) (−88) | gate and synthesizer share one supply node; the birdies grow with LO frequency like a timing error on the LO edges | fair to good | one SOT-23 pin lifted |
| 2 | **C.** 47 Ω, later 100 Ω, in the output of IC202 | the same | slower edges: calculated −7 and −12 dB at 400 MHz, where the birdies are strongest | fair | one SOT-23 pin lifted |
| 3 | **E, D.** 0.1 µF from R516/R517/L514 to ground; R510 split into 2 × 5.1 kΩ with 10 nF | [Supply converters](BIRDIES.md#src-supply), 116 kHz lines (−90; 5.2355, 7.0970, 7.2133, 10.1219 MHz) | R510 ties the raw +12 V to the antenna path; these lines depend on the impedance at the receiver input, which fits, but does not prove, this path | fair | E easy, D moderate |
| 4 | **J.** Snubbers 10 Ω + 470 pF at D106 and D107, 0.1 µF close to the converters' switches, insulated shield | [Supply converters](BIRDIES.md#src-supply), the same lines, at the source | weakens the switching edges and the magnetic pickup | fair | easy to moderate |
| 5 | **F.** 47 Ω in series with MCLK (then BCK, WS) at the CPU end | [Audio clocks](BIRDIES.md#src-audio): lines (−80; 14.242, 14.057 MHz) and noise bands (up to +11 dB of noise; 21.315, 14.242, 21.080 MHz) | slower edges. Also [suggested by Ryuji Suzuki, AB1WX](https://groups.io/g/QRPLabs/message/161776) | fair for the lines; open for the noise bands | hard: cut tracks |
| 6 | **G.** 10 Ω + 0.1 µF + 10 µF in the supply of mixer IC403, pin 16 | [25 MHz harmonics](BIRDIES.md#src-25mhz) and [supply converters](BIRDIES.md#src-supply), as far as they enter through the mixer's supply | supply noise moves the mixer's switching point | low to fair | one pin lifted |
| 7 | **A.** 22 µF with about 1 Ω ESR across C201 or C202 | [Supply](BIRDIES.md#src-supply) and 58 kHz sidebands on the 25 MHz lines (weak) | damps a resonance near 52 kHz. Suzuki also names C201, C202 and L201 as weak points | good that it does what is calculated, small benefit | easy |
| 8 | **I.** Low-noise 3.3 V regulator for the synthesizer IC204 only | noise around the LO (centre of the panadapter) | removes slow supply noise from the synthesizer | low to fair; can stop the radio from starting if done wrong | hard |
| 9 | Low-pass filter before the mixer | anything that really enters at the antenna side on an LO harmonic; **not** the 25 MHz family | the mixer also receives at multiples of the LO | low for birdies: they arise inside the radio | moderate |
| 10 | **K.** Ferrite on the USB cable | [Fixed tones](BIRDIES.md#src-fixed) at 1000 and 2000 Hz (−106) | they follow the PC's clock | fair, small effect | none |

Not cured by any of these: the [1500 Hz tones](BIRDIES.md#src-fixed), which come from the firmware's audio blocks.

**If you do only one thing: B.** It tests the main suspicion and is easy to undo. A is the easiest, but should not lower the strong birdies.

**Not recommended**
- Resistors in CLK0/CLK1: slower edges make the mixer more sensitive to noise.
- Spreading the supply frequency: turns lines into raised noise.
- H, larger C426/C427: aimed at ADC folding, which turned out not to be the main path.
- A different synthesizer because of its fractional dividers: they are not where the birdies come from (`REPORT.md`, tests of others' hypotheses).

## Measurements still worth making

The third column says which birdies the measurement is about, with a dial (MHz) where they are easy to see.

| Rank | Measurement | Birdies it checks | Decides | Needs |
|---|---|---|---|---|
| 1 | **Real antenna**, 15 minutes: birdie levels against band noise, suppressor among real signals, phases while the antenna moves | all; first the [25 MHz harmonics](BIRDIES.md#src-25mhz) (14.2977, 21.4406, 7.1549), then the [supply converters](BIRDIES.md#src-supply) (5.2355, 7.0970), whose level depends on the antenna impedance | which birdies matter on the air; whether 10 s averaging suits real use | antenna, someone to swap it |
| 2 | **Another QMX**: `qmx_birdie_check.py`, 5 minutes | all families: [25 MHz harmonics](BIRDIES.md#src-25mhz), [audio clocks](BIRDIES.md#src-audio), [supply converters](BIRDIES.md#src-supply), [fixed tones](BIRDIES.md#src-fixed) | whether frequencies, levels and bad spots hold for all radios | another owner |
| 3 | **RX_IN to ground through 0.1 µF at L503** | [supply converters](BIRDIES.md#src-supply), 116 kHz lines (5.2355, 7.0970, 7.2133, 10.1219) | whether they enter before this point (do E, D) or after (do G, J) | open radio |
| 4 | **Insulated copper foil** between supply boards and receiver | [supply converters](BIRDIES.md#src-supply), the same lines | magnetic pickup or wiring (J) | open radio |
| 5 | **Strong station test**, firmware LO against clean LO | none by itself: the weak copies of a strong station made by the [synthesizer](BIRDIES.md#src-synth) (PA3FWM's sidebands) | what these copies cost in reception | antenna, a strong station or a generator; see the TODO below |
| 6 | **Backlight dimmed** | the 58.333 kHz lines, listed with the [supply converters](BIRDIES.md#src-supply) | their source | nothing |
| 7 | **MCLK jitter**, spectrum analyser with a 1 pF probe on the 13th to 18th harmonic | noise bands of the [audio clocks](BIRDIES.md#src-audio) (21.315, 14.242, 21.080) | their cause, and whether F can help | analyser |
| 8 | **Supply at 9 V and 12 V** | [supply converters](BIRDIES.md#src-supply), 116 kHz lines | confirms the converters only; their frequency already does | adjustable supply |

Receive only for all of these. Never transmit with a short or a filter in place.

### TODO: tests that need a signal generator

Open to anyone with a QMX. Nobody has done them yet. They fill the gaps in [STRONG_SIGNALS.md](STRONG_SIGNALS.md).

**Needed:** a generator with low phase noise (crystal oscillator or good laboratory generator; not an Si5351 board, whose own sidebands would spoil the result), a step attenuator, a 50 ohm cable. About one hour.

**Never transmit with the generator connected.** The QMX would feed 5 W into it. Remove key and microphone, switch VOX off, and close programs that can transmit. Start at -73 dBm and do not exceed -13 dBm.

| # | Test | How | What it decides |
|---|---|---|---|
| 1 | **Mirror image** | carrier 24 kHz below the dial, -53 dBm, on all bands; repeat at the same LO with output divider N = 4k and 4k+2 (`PL`) | true image rejection; whether N divisible by 4 improves it |
| 2 | **Copies beside a strong station** | carrier 5 to 20 kHz from the LO, -33 dBm; look for lines at the distance of a birdie, and at 58.3 and 116.3 kHz | how strongly 25 MHz and the supplies modulate the LO |
| 3 | **Reciprocal mixing** | carrier 2, 5, 10, 20, 50, 100 kHz away, -33 to -13 dBm; noise rise beside it | LO noise in reception; so far only transmit figures exist close to the carrier |
| 4 | **ADC folding** | carrier 24 to 120 kHz from the LO in 1 kHz steps, -33 dBm | true folding beyond 26 kHz, now only known to be below about -66 dB |
| 5 | **Input filter and LO harmonics** | carrier far outside the band, and at 2, 3, 5, 7 times the LO | how much strong stations on other bands matter |

Record the IQ stream, read back `PL;` for every point, and repeat each point with the generator off.

## Measuring a modification

1. Before: warm up 15 minutes, run `python src/qmx_birdie_check.py --out before1.json`, power off and on, warm up, run again to `before2.json`.
2. One modification at a time. Inspect, check for shorts, first power-up from a current-limited supply.
3. After: `--out after.json`, then `python src/compare_checks.py before1.json before2.json after.json`. Only changes clearly larger than before1 against before2 count.

## Safety

- Remove power **and USB** before soldering. Use ESD protection.
- The synthesizer also makes the transmit signal. After any change near it, check frequency, output and receive/transmit switching into a dummy load before using an antenna.
- For I: do not feed the TCXO or IC202 from the 5 V rail, and do not leave IC204 unpowered while its I2C lines are pulled up.
