# QMX birdies: hardware measurements and modifications, most promising first

**No modification here has been built or tested.** The ranking rests on measurements of one QMX (firmware 1_04_007, dummy load), the third-party Rev 1 schematic by G4GIR, and calculation. Check every part number and connection on your own board. Drawings, values and pin-level views for A, B and C: `CLOCK_FILTER_PROPOSAL.md`; for the others: `HW_FIXES_PROPOSAL.md`.

## Before soldering: what costs nothing

| Rank | Change | Expected win | Basis |
|---|---|---|---|
| 1 | Software: choose the LO within 1 to 2 kHz, subtract what remains | worst birdie −62 → −92 dBFS by LO choice; 48 to 83 dB off each remaining line by subtraction | **measured** |
| 2 | Firmware: choose the supply divider so that no harmonic falls within 24 kHz of the *LO* | removes the 116 kHz lines (−90 dBFS) that no LO shift can remove; at most 7 counts (0.5 %) needed | calculated |

## Modifications

Win = chance that it works, times what it would improve.

| Rank | Modification | Aims at | Chance | Effort |
|---|---|---|---|---|
| 1 | **B.** Ferrite 600 Ω + 10 Ω + 0.1 µF in the supply of the 25 MHz gate IC202 | 25 MHz harmonics, the strongest family (−62 dBFS) | fair to good: gate and synthesizer share one supply node, and the birdies grow with LO frequency like a timing error on the LO edges | one SOT-23 pin lifted |
| 2 | **C.** 47 Ω, later 100 Ω, in the output of IC202 | same; calculated −7 and −12 dB at 400 MHz, where the birdies are strongest | fair | one SOT-23 pin lifted |
| 3 | **E, D.** 0.1 µF from R516/R517/L514 to ground; R510 split into 2 × 5.1 kΩ with 10 nF | 116 kHz supply lines; R510 ties the raw +12 V to the antenna path | fair: these lines depend on the impedance at the receiver input, which fits, but does not prove, this path | E easy, D moderate |
| 4 | **J.** Snubbers 10 Ω + 470 pF at D106 and D107, 0.1 µF close to the converters' switches, insulated shield | same lines, at the source | fair | easy to moderate |
| 5 | **F.** 47 Ω in series with MCLK (then BCK, WS) at the CPU end | audio clock birdies (−80 dBFS) and the noise bands (up to +11 dB of noise near 21.315 MHz). Also suggested by Ryuji Suzuki, AB1WX | fair for the birdies; open for the noise bands, whose cause is not proven | hard: cut tracks |
| 6 | **G.** 10 Ω + 0.1 µF + 10 µF in the supply of mixer IC403, pin 16 | supply noise on the mixer's switching point | low to fair | one pin lifted |
| 7 | **A.** 22 µF with about 1 Ω ESR across C201 or C202 | resonance near 52 kHz; 58 and 116 kHz sidebands. Suzuki also names C201, C202 and L201 as weak points | good that it does what is calculated, but these sidebands are weak | easy |
| 8 | **I.** Low-noise 3.3 V regulator for the synthesizer IC204 only | noise near the LO | low to fair; can stop the radio from starting if done wrong | hard |
| 9 | Low-pass filter before the mixer | reception on LO harmonics | low for birdies: they arise inside the radio | moderate |
| 10 | **K.** Ferrite on the USB cable | 1 kHz lines, about −106 dBFS | fair, small effect | none |

**If you do only one thing: B.** It tests the main suspicion and is easy to undo. A is the easiest, but should not lower the strong birdies.

**Not recommended**
- Resistors in CLK0/CLK1: slower edges make the mixer more sensitive to noise.
- Spreading the supply frequency: turns lines into raised noise.
- H, larger C426/C427: aimed at ADC folding, which turned out not to be the main path.
- A different synthesizer because of its fractional dividers: they are not where the birdies come from (`REPORT.md`, tests of others' hypotheses).

## Measurements still worth making

| Rank | Measurement | Decides | Needs |
|---|---|---|---|
| 1 | **Real antenna**, 15 minutes: birdie levels against band noise, suppressor among real signals, phases while the antenna moves | which birdies matter on the air; whether 10 s averaging suits real use | antenna, someone to swap it |
| 2 | **Another QMX**: `qmx_birdie_check.py`, 5 minutes | whether frequencies, levels and bad spots hold for all radios | another owner |
| 3 | **RX_IN to ground through 0.1 µF at L503** | supply lines: enter before this point (do E, D) or after (do G, J) | open radio |
| 4 | **Insulated copper foil** between supply boards and receiver | magnetic pickup or wiring (J) | open radio |
| 5 | **Strong station test**, firmware LO against clean LO | what PA3FWM's sidebands cost in reception | antenna, a strong station or a generator |
| 6 | **Backlight dimmed** | source of the 58.333 kHz lines | nothing |
| 7 | **MCLK jitter**, spectrum analyser with a 1 pF probe on the 13th to 18th harmonic | cause of the noise bands, whether F can help | analyser |
| 8 | **Supply at 9 V and 12 V** | confirms converters only; frequency already does | adjustable supply |

Receive only for all of these. Never transmit with a short or a filter in place.

## Measuring a modification

1. Before: warm up 15 minutes, run `python src/qmx_birdie_check.py --out before1.json`, power off and on, warm up, run again to `before2.json`.
2. One modification at a time. Inspect, check for shorts, first power-up from a current-limited supply.
3. After: `--out after.json`, then `python src/compare_checks.py before1.json before2.json after.json`. Only changes clearly larger than before1 against before2 count.

## Safety

- Remove power **and USB** before soldering. Use ESD protection.
- The synthesizer also makes the transmit signal. After any change near it, check frequency, output and receive/transmit switching into a dummy load before using an antenna.
- For I: do not feed the TCXO or IC202 from the 5 V rail, and do not leave IC204 unpowered while its I2C lines are pulled up.
