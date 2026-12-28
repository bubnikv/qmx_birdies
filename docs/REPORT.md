# QMX receiver birdies: the full record

Measurements of 25 and 26 December 2026. This is the reference for every number. If you are new here, start with [BIRDIES.md](BIRDIES.md).

One QMX (60 to 15m), firmware 1_04_007, 50 ohm dummy load, IQ mode. Receive only. No antenna, no signal generator, no modification of the radio. To repeat the main results on another radio see `REPRODUCE.md`.

**Contents**

- [Summary](#summary)
- [Clocks (25 MHz TCXO)](#clocks-25-mhz-tcxo)
- [Birdie families](#birdie-families)
- [All oscillators, PLLs and dividers](#all-oscillators-plls-and-dividers)
- [Can the synthesizer's own VCO make birdies?](#can-the-synthesizers-own-vco-make-birdies)
- [Retuning grid: avoid birdies with moves of at most 1 kHz](#retuning-grid-avoid-birdies-with-moves-of-at-most-1-khz)
- [Worst dial positions (MHz, 25 MHz family, maximum level)](#worst-dial-positions-mhz-25-mhz-family-maximum-level)
- [Where they enter](#where-they-enter)
- [Folding (aliasing) in the ADC](#folding-aliasing-in-the-adc)
- [Bus activity](#bus-activity)
- [Higher bands](#higher-bands)
- [Amplitude and phase model](#amplitude-and-phase-model)
- [Blind exam of the prediction](#blind-exam-of-the-prediction)
- [The antenna side changes the birdies: short against 50 ohm](#the-antenna-side-changes-the-birdies-short-against-50-ohm)
- [Avoiding birdies: clean LO](#avoiding-birdies-clean-lo)
- [Data quality](#data-quality)
- [What others found](#what-others-found)
- [Tests of others' hypotheses (25 December 2026, dummy load)](#tests-of-others-hypotheses-25-december-2026-dummy-load)
- [Measurements of 26 December 2026](#measurements-of-26-december-2026)
- [Hypotheses and verdicts](#hypotheses-and-verdicts)
- [Limits](#limits)
- [Corrections to earlier statements](#corrections-to-earlier-statements)
- [Files](#files)
- [Sources](#sources)

## Summary
- Nearly all visible birdies follow `f = +-(p*LO - F)`, where F is built from a few internal clocks. The tuning speed is exactly the integer p.
- The strongest (up to -62 dBFS) are 25 MHz multiples. Amplitude and phase are repeatable, so they can be subtracted, or avoided by choosing the LO.
- Supply lines (116.343490 kHz multiples) sit at fixed RF frequencies; they cannot be avoided by LO choice, only moved within the window or notched.
- Moving the panadapter centre by at most 1 kHz avoids most of the 25 MHz birdie power (see *Retuning grid*).

## Clocks (25 MHz TCXO)
| Clock | Value | Basis |
|---|---|---|
| Sample rate | 48007.484 Hz (+156 ppm) | measured to 0.005 ppm; ratio given in the QDX manual |
| I2S master / ADC modulator | 24.579832 / 6.144958 MHz | same ratio |
| Supply PWM | 116343.490 Hz = 168 MHz / 1444 | measured |
| Timer | 58333.333 Hz = 168 MHz / 2880 | measured; purpose unknown |
| USB frame | 1000 Hz on the PC's clock | measured 999.988, predicted 999.990 |

## Birdie families
| Family | F | Level | Sides |
|---|---|---|---|
| T | q*25 MHz | up to -62 dBFS | both, phase-locked, unequal |
| A | i*25 MHz + j*6.145 MHz, j whole | about -103 average at j=1 | both |
| M | n*24.58 MHz | up to -80 | mixed |
| S | k*116.343 kHz | -91 (40/60m) to about -117 | one; flips between p=1,5,9 and p=3,7,11 |
| U, L | k*58.333 kHz, k*fs | weak | one |
| B | fixed: 1500.23 Hz and multiples (firmware blocks), 1000/2000 Hz (USB), 13850.42 Hz (215th supply harmonic minus 25 MHz) | -106 to -124 | both |

## All oscillators, PLLs and dividers
Blind search (`blind.py`, `identify3.py`): 2,900 one-second recordings were stacked for every LO harmonic p = 1 to 60, without assuming any clock except that the 25 MHz (T) and 25 MHz x 6.145 MHz (A) lines were masked first. Of 975 strong sources 945 (97 %) match a clock below; a randomly shifted source matches in 0.03 % of cases. Most of the other 30 are further sidebands (25 MHz harmonics +-1500.23 Hz, MCLK harmonics +-42 MHz and +-525 kHz); about ten remain unassigned.

| Chip | Oscillator or divider | Frequency | Birdies found |
|---|---|---|---|
| TCXO + 74AHC1G00 | reference | 25 MHz | strongest family, harmonics seen to p of about 300 |
| MS5351M | PLL A VCO = N x LO | 557 to 920 MHz | none of its own (next section) |
| MS5351M | PLL B VCO | not readable by CAT | none identified; see limits |
| MS5351M | output dividers N | LO | N only changes which side is stronger |
| STM32 main PLL | VCO 336 MHz (only common multiple of 168 and 48 MHz in its 100-432 MHz range) | 336 MHz | yes, weak; same frequency as 2 x 168 |
| STM32 main PLL | CPU 168, USB 48 and 12 MHz | | 168: yes; 48, 36, 12: weak, 36 and 48 with +-1 kHz USB sidebands |
| STM32 audio PLL | reference 25 MHz / 17 | 1.470588 MHz | yes, as sidebands of MCLK harmonics (13) |
| STM32 audio PLL | VCO 172.0588 MHz = 7 x MCLK | | yes, not separable from MCLK's 7th harmonic |
| I2S | MCLK 24.579832, BCK 3.072479, LRCK 0.048007 MHz | | yes: 71 harmonics, 68 mixtures with 25 MHz, 16 LRCK lines |
| PCM1804 ADC, CS4334 DAC | modulators 128 fs | 6.144958 MHz | yes; both chips use the same frequency, so they cannot be told apart |
| STM32 timer | supply PWM, 168 MHz / 1444 | 116.343490 kHz | yes: 696 harmonics, plus 39 sidebands on 25 MHz and MCLK |
| STM32 timer | 168 MHz / 2880, purpose unknown | 58.333 kHz | yes: 19 harmonics, 18 sidebands; its multiples fall exactly on 7.000, 14.000 and 21.000 MHz |
| Firmware | audio blocks of 32 samples; supply regulation | 1500.23 Hz; about 30 Hz | yes, fixed lines and sidebands |
| PC | USB frames | 1 kHz on the PC's clock | yes |
| STM32 internal RC (16 MHz, 32 kHz), LCD controller, EEPROM | free-running | | none found |

- **Supply x 25 MHz beats** make fixed lines at m x 2770.083 Hz (= PWM/42), independent of the LO: 13850.42 (m = 5, about -123 dBFS); m = 2, 3, 7 and 8 are 10 to 15 dB weaker. This solves the previously unidentified 13850.42 Hz line.
- **Free-running oscillators** drift and would not stack, so unexplained lines were also followed from recording to recording (up to 40 Hz change per step, p up to 21; `drifttracks.py`). No drifting line on any band.

## Can the synthesizer's own VCO make birdies?
The VCO runs at N x LO. Its specified range is 600 to 900 MHz; the firmware also goes outside it.

| Band | N | VCO (MHz) | |
|---|---|---|---|
| 60m | 126 | 662-687 | in range |
| 40m | 126 | 882-920 | above range for LO > 7.143 MHz |
| 30m | 84 | 848-853 | in range |
| 20m | 64 | 896-918 | above range for LO > 14.063 MHz |
| 17m | 32 | 578-581 | below range |
| 15m | 28 / 26 | 588-600 / 557 | below range |

- Yes, an LO harmonic can mix it down: the N-th one. But N x LO *is* the VCO frequency, so the product is exactly 0 Hz at every setting. It adds to DC, not to the birdies.
- A 25 MHz sideband on the VCO lands at (p - N) x LO - q x 25 MHz: again a line of the T family. Frequency alone cannot tell such lines from direct 25 MHz pickup.
- **Test:** same LO, different N, so only the VCO moved (17m: 578 to 867 MHz in 9 steps; 20m: 600 to 914 in 9; 40m: 614 to 900 in 7). The strongest birdie stayed within 2 dB on 17m, 3 dB on 20m and 1 dB on 40m, and the noise near the centre within about 5 dB without a trend. On 17m the stronger side swaps between N = 4k and 4k + 2. So the VCO frequency, in or out of range, is not what sets the birdies.

## Retuning grid: avoid birdies with moves of at most 1 kHz
For each wanted panadapter centre the grid holds a dial within 1 kHz whose predicted birdie power is within 1 dB of the best available there. Ordinary tuning only, no `PL` command. Files `data/quiet_dials_<band>.csv`; `python src/gridopt.py pick 14285000` gives the dial for one centre.

| Band | Dials | Median spacing | As tuned: median / 90 % / worst | With grid: median / 90 % / worst |
|---|---|---|---|---|
| 60m | 113 | 1970 Hz | -100 / -80 / -65 | -119 / -91 / -78 |
| 40m | 187 | 1980 Hz | -100 / -84 / -62 | -109 / -91 / -74 |
| 30m | 39 | 1545 Hz | -97 / -84 / -66 | -101 / -95 / -94 |
| 20m | 243 | 1645 Hz | -104 / -87 / -59 | -109 / -104 / -76 |
| 17m | 73 | 1660 Hz | -95 / -88 / -62 | -108 / -94 / -90 |
| 15m | 335 | 1537 Hz | -100 / -91 / -57 | -105 / -98 / -69 |

**Predicted** total birdie power in +-22 kHz, dBFS. The strongest line dominates the total, so minimising the total also minimises the maximum. Lines within 300 Hz of the centre are not counted.

**Check of the prediction** on the slow sweep, whose recordings were not used to build it: rank correlation of predicted and measured power 0.74 to 0.91; the best-predicted 10 % of dials measured -104 to -111 dBFS (median by band), the worst-predicted 10 % -72 to -81.

**Measured on the radio** (`grid_live.py`): every grid dial, plus 328 random centres before and after moving to their grid dial. Total birdie power, dBFS:

| Band | Centres | Median before / after | Worst before / after | Better / worse by > 3 dB |
|---|---|---|---|---|
| 60m | 37 | -102 / -109 | -74 / -92 | 18 / 4 |
| 40m | 62 | -100 / -105 | -72 / -75 | 25 / 4 |
| 30m | 13 | -102 / -102 | -67 / -94 | 3 / 0 |
| 20m | 81 | -105 / -107 | -76 / -77 | 32 / 6 |
| 17m | 24 | -96 / -102 | -73 / -85 | 11 / 0 |
| 15m | 111 | -102 / -105 | -61 / -71 | 53 / 12 |

At the 52 centres above -90 dBFS the median fell from -81 to -102; 40 improved by more than 3 dB, 0 got worse by more than 3 dB, and 10 stayed above -90. Of the 276 quieter centres, 26 got worse by more than 3 dB (one by 18 dB), so move only when the present spot is bad. Not solved within 1 kHz: near 7.144, 14.284-14.287, 21.249, 21.427-21.430 MHz (panadapter centre).

**Stand-alone check, first live run:** 120 of 120 predicted 25 MHz lines seen, 3 of 360 at control positions; supply frequency confirmed. Same radio, so this tests the script, not other radios.

- Some wide combs (low p, e.g. around 21.43 MHz) cannot be escaped within 1 kHz; there the canceller is needed.
- Supply lines at fixed RF frequencies stay: 5.2355, 5.3518, 7.0970, 7.2133 MHz (-91 to -94 dBFS) and 10.1219 MHz (-101).

## Worst dial positions (MHz, 25 MHz family, maximum level)
- 60m: 5.3691 (-70), 5.2752 (-72), 5.2539 (-75), 5.3061 (-76), 5.3999 (-77)
- 40m: 7.1549 (-67), 7.2847 (-68), 7.0120 (-71), 7.0953 (-72), 7.2090 (-75)
- 30m: 10.1310 (-68), 10.1082 (-69), 10.1360 (-86)
- 20m: 14.2977 (-62), 14.1787 (-66), 14.0120 (-70), 14.2165 (-70), 14.0745 (-70)
- 17m: 18.1370 (-64), 18.1154 (-74), 18.0889 (-77), 18.1572 (-80)
- 15m: 21.4406 (-62), 21.0646 (-62), 21.2620 (-66), 21.1658 (-67), 21.3355 (-70)

At these dials the comb closes on the LO; it is spread out when tuned a little away. Full list: `data/birdie_levels_<band>.csv`.

## Where they enter
- **S: detector input.** One side is 20 to 36 dB stronger. Schematic candidates: R515/R517 from the switched 5 V; R510 from the raw supply only on Rev 1 (470 kΩ from Rev 2 on).
- **T: most likely the mixer at its switching moments.** Both sides, phase-locked, and even LO harmonics as strong as odd ones. The MS5351M shares its supply node with the 25 MHz gate. A four-edge model shows the expected pattern but predicts unseen lines poorly (-4 to -7 dB), so this is support, not proof.
- **Detector even harmonics:** 2nd harmonic visible only on average, 10 to 37 dB below the fundamental response depending on band.

## Folding (aliasing) in the ADC
![Fall-off past the band edge, and shape of the lines near 6.145 MHz](fig/aliasing.png)

1,619 five-second recordings over 2.5 hours, PLL registers read before and after each, no errors. The strongest birdies served as signal generators.

| Offset from the centre | Folds back at |
|---|---|
| 24.4 / 25.2 / 25.6 kHz | about -12 / -30 / -46 dB |
| 26 to 73 kHz | not visible, below about -66 dB |
| 96 kHz +- 22 kHz (twice the sample rate) | **-65 dB**, a real weak spot between filter stages |
| 118 to 216 kHz, and +-24 kHz around 192, 384, 768 kHz, 1.5 and 3.1 MHz | not visible, below about -67 dB, apart from five isolated weak hits, three of them on fixed 2 and 3 kHz lines |

- These figures are analogue and digital filters together. They cannot be split into analogue, CIC and FIR parts: nearly all points lie below the measurement limit.
- **The birdies near multiples of 6.145 MHz (family A) are not ADC folding, at least not mainly.** Around each multiple they fall off on both sides, median 4 to 5 dB at 20 kHz, much as ordinary 25 MHz lines do around zero (2.5 dB). A 6 MHz signal folding in the ADC would be flat across those 48 kHz. The droop is analogue, not digital: the noise floor falls only 0.2 to 0.5 dB at 20 kHz (20m, 15m, 40/60m).
- So these lines are already at audio frequency before the preamp filter. The audio clock most likely mixes with the 25 MHz harmonics at or before the detector. Measured on four source/multiple pairs, both sides; a small folded part cannot be excluded.
- Supply lines, which enter at the detector input, gave nothing 6.15 MHz away (two lines, one-minute averages, below about -133 dBFS). Their own level there was not measured, so this is only supporting evidence.
- Preamp: gain about 10 falling to 1 (a 20 dB shelf), then a 169 kHz pole. The in-band droop fits an extra pole near 23 kHz, presumably the detector capacitors; by calculation the three together give about 100 dB at 6 MHz.

## Bus activity
Three bands, clean LO, 5 repeats each, 20 commands per second:
- **CAT queries (USB traffic): no effect** on the noise, within 0.3 dB.
- **Rewriting the same PLL registers: strong effect.** Noise 100 to 320 Hz from the centre rises 10 to 26 dB, at 2 to 20 kHz 8 to 19 dB, with clicks. The test cannot tell I2C pickup from the synthesizer being disturbed. Software should send `PL` only when the setting changes.

## Higher bands
- For the same 25 MHz harmonic, birdie level rises 19.5 +- 1.5 dB per decade of LO frequency (245 line pairs), as a fixed portion per switching of the mixer, or a fixed timing error, would give: +11 dB from 60 to 15m. Harmonics near 375-450 MHz are the strongest on most bands (cause unknown). The number per window does not rise.
- DC noise rises 25 to 29 dB per decade; worst on 17m. Integer and ordinary fractional PLL settings are equal; *nearly* integer settings are much worse, because a comb piles up at the LO.

## Amplitude and phase model
Frequencies come only from the PLL registers. Each comb has fixed complex amplitudes and one unknown time phase.
With random phases instead of the table's, subtraction gains only 1.4 dB, so the phases matter.

| Band | Table, slow sweep pass 1 | Pass 2 (~30 min later) | Self-corrected, pass 1 / 2 | Cases |
|---|---|---|---|---|
| 60m | -32 | -29 | -49 / -57 | 16 / 11 |
| 40m | -32 | -28 | -48 / -56 | 16 / 20 |
| 30m | -33 | -27 | -50 / -52 | 4 / 4 |
| 20m | -32 | -29 | -60 / -50 | 21 / 23 |
| 17m | -27 | -18 | -49 / -51 | 6 / 6 |
| 15m | -34 | -31 | -51 / -54 | 30 / 36 |

Median residual in dB. The two passes used dials 500 Hz apart, so their difference is **not** evidence of drift. At identical PLL registers the combs change by only -39 to -48 dB after 4 min and -42 to -52 dB after 8 min, i.e. no growth with time (`drift.py`). Curve dwells left out of the fit show similar errors within one session (17m: -21 dB), so table interpolation is the likely main error. Over 2.6 hours three reference lines, revisited 17 times at identical registers, kept their level within 0.16 dB in total, with no trend.

**Correction, change over 4.5 hours** (14:15-14:30 against 18:55, same registers, same dummy load, removed and refitted in between): birdie phases relative to each other moved by a median of 1.3 to 1.6 deg on 60 to 20m, but 4.5 deg on 15m and 11 deg on 17m (one line in ten: 20 and 38 deg). An old table then cancels only to about -27 dB on 60 to 20m, -20 on 15m and -16 on 17m. So there is a slow change on the high bands; at 400 MHz 10 deg is only 70 ps of delay. Warm-up is the likely cause: the cold start of 26 December shows the same pattern, strongest on 17m.

## Blind exam of the prediction
`exam.py`: 68 random dials on six bands; 276 predicted lines with levels saved (SHA-256 begins 4f8e6cf3514370a1) before the radio was tuned. Dummy load, same radio as the tables. Exact LO from the PLL registers.

- **Frequencies:** all 109 measured peaks above -105 dBFS lie within 2.5 Hz of a formula frequency (chance 1 %). Of 114 lines predicted above -105 dBFS and clear of others, 112 were seen; at control positions 4 of 106.
- **Levels, simple table:** measured minus predicted -3 dB median (the table holds the maximum seen), 25 MHz lines 10 to 90 %: -12 to +6 dB.
- **Levels, amplitude model, 25 MHz lines above -95 dBFS:** -0.4 dB median, 10 to 90 %: -1.0 to +0.1 dB. Only 15 lines, on 60, 40 and 15m.
- **Total power per dial:** rank correlation 0.89 over all dials; by band 0.94, 0.90, 0.90, 0.51 (20m), 0.90, 0.78. Dials predicted empty really hold weak lines, -99 to -111 dBFS in total.
- **Worst miss:** LO 14.272124 MHz, 18th harmonic of the audio master clock with LO harmonic 31: -93 dBFS, predicted -108.

## The antenna side changes the birdies: short against 50 ohm
Calibration short at the antenna connector, 148 identical PLL settings, then the dummy load again (`phasecmp.py`, `loadrule.py`). One unknown time phase per recording is fitted out, so phases are relative between birdies of one comb.

| Band | Level change, median (10 to 90 %) | Phase change, median / 90 % | Between a birdie and its mirror, median / 90 % | Common gain, birdie side |
|---|---|---|---|---|
| 60m | +4.0 dB (+0.6 to +8.2) | 12 / 28 deg | 19 / 48 deg | 1.90 at -18 deg |
| 40m | -1.8 (-5.5 to +1.4) | 25 / 51 | 45 / 85 | 0.74 at +24 |
| 30m | +1.8 (+0.4 to +2.8) | 7 / 20 | 14 / 23 | 1.28 at -6 |
| 20m | -0.4 (-4.0 to +2.9) | 26 / 60 | 50 / 93 | 0.89 at +27 |
| 17m | +0.6 (0 to +1.2) | 4 / 10 | 6 / 9 | 1.06 at -3 |
| 15m | +2.2 (+0.4 to +3.5) | 5 / 16 | 7 / 23 | 1.36 at -4 |

- Immediate repeats with the short scatter by 0.2 to 1.2 deg (median).
- One complex gain per band and side, fitted on half the combs, improves the mismatch on the other half from -4...-21 dB to -10...-26 dB. The rest differs from line to line.
- Nine supply lines moved by -3.5 to +2.3 dB and returned within 0.5 dB with the dummy load. They do not enter at the connector. On 40m they rose 2 dB while the 25 MHz lines' common gain fell about 2.6 dB, so the two families enter differently.

**Open connector** (same settings, `supplyrec.py`, `reflect.py`). If the antenna side matters through reflection, an open should act opposite to a short.

| Band | 25 MHz common gain, short / open | Supply lines, short / open (dB against 50 ohm) |
|---|---|---|
| 60m | 1.90 / 0.70 | 5.2355: -3.1 / +1.8; 5.3518: +1.0 / -1.1 |
| 40m | 0.74 / 1.93 | 7.0970: +2.0 / -4.5; 7.2133: +2.4 / -4.9 |
| 30m | 1.28 / 0.49 | 10.1219: -0.8 / +0.6 |
| 20m | 0.89 / 0.96 | none measured |
| 17m | 1.06 / 1.01 | 18.0332: -3.2 / +3.0; 18.1496: -1.6 / +2.3 |
| 15m | 1.36 / 0.84 | 21.2909: -1.4 / +4.5; 21.4072: -1.9 / +4.6 |

- Opposite signs for all 9 supply lines and for the 25 MHz family on the four bands with a clear effect. 20m and 17m show little common gain change.
- On 40m, 30m and 15m, whatever raises the 25 MHz family lowers the supply lines (60m: one supply line of two). That fits a shared node at the receiver input: low impedance there raises the mixer's own disturbances and shorts out noise injected from a high-impedance source such as R510. This is an interpretation, not a proof.
- The strict model (lossless line, one complex number per LO) explains the open only partly: left over -5 to -8 dB, against -1 to -4 dB with lines shuffled, and the number is not consistent on 60m. So the simple reflection picture is right in direction but incomplete.
- With the open, 40m lines rose by up to about 11 dB (one in ten more).

## Avoiding birdies: clean LO
62 dials: worst birdie -62 -> -92 dBFS, median strongest -103 -> -110; 41 improved, 18 equal, 3 worse. Use `python src/birdies.py plan <dial>`.

**Firmware trap:** after `PL` with another output divider N, normal tuning in the same band keeps that N. The LO is then VCO/N_old while `PL;` reports the expected value. Restore N or change band.

## Data quality
- Registers read back after every setting. In the original sweeps nearly every dwell with usable lines confirms the LO at RF; a wrong-LO control almost never does.
- Discarded: the firmware-LO half of the first clean-LO validation (stale divider), re-recorded; two mis-tuned M spots.
- No audio dropouts in any campaign.

## What others found
**qmx-panadapter (Steffen Lav, OZ1LAV; M5Stack Tab5), read from source and history, 25 December 2026.** No formula, but independent measurements on another QMX:

| Their observation | This formula |
|---|---|
| 14.074 MHz: comb with teeth every 8015.6 Hz (= bin 171 of a 46.875 Hz FFT), plus mirror and 2nd harmonic | p = 16, q = 9: 8010.8 Hz with my radio's registers at that dial, i.e. the same bin; p = 32: 16021.6 Hz |
| offsets move 16.0 and 23.0 times as fast as the dial | integer p. 16 is this comb; p = 23 has a comb at dial 14.1424 MHz (where they saw 23 is not stated) |
| bad windows 1 to 3 kHz wide, a few kHz apart from quiet ones | combs closing on the LO |
| 38.6 dB over the noise floor with the antenna socket open, 22.7 dB with an antenna: band noise hides the weaker ones | not measured here |

Their suppressor (`main/dsp/spur_map.c`) nudges the dial by 25, now 30 Hz, finds bins that vanish and return, then subtracts their power or interpolates across them. It cleans the display only, not the audio. History: added in v1.8.2 (13 Aug 2026), taken out of the menu in v1.8.9 (it had no effect when zoomed), repaired in v1.23.0 (30 Oct 2026; since v1.21.0 the nudge had been rounded and the dial crept upwards). In the current source (6e5ee34, 23 Dec 2026) it is off by default, its menu control is deliberately not built, and it still acts only on the unzoomed spectrum.

**QRP Labs group (groups.io), read 25 December 2026.**

*The same law was published before this work.* Anders Helmersson, SM5KAE, 8 August 2025 (message 151026): n x crystal - d x VFO; on 2 September 2025 (152830) also the ADC clock as source and the clean-LO method with code. Zhenxing Han, N6HAN, 25 January 2026, thread "Formula for fitting/predicting birdies" (message 161605): f = |Fx - n*LO|, n an integer, fitted on 40, 20 and 15m, with the proposal to use a nearby clean LO and shift digitally. Anders Helmersson (162233) used 13 x 25 MHz - 11 x LO on 10m. The sources Fx, left partly unexplained there, identified with the clocks of this report:

| N6HAN's Fx (Hz), n | Identified as | Difference |
|---|---|---|
| 875000134, 124 | 35 x 25 MHz (not the synthesizer's VCO, as suggested there) | 134 Hz |
| 400000020, 19 | 16 x 25 MHz | 20 Hz |
| 98319332, 7 | 4 x MCLK (24.579832 MHz) | 4 Hz |
| 190493720, 27 | 31 x 6.144958 MHz | 23 Hz |
| 147362661, 7 | 6 x MCLK - 116.3435 kHz (supply sideband) | 13 Hz |

All five differences are 0.04 to 0.15 ppm, i.e. LO rounding.

*Birdies reported by other owners* (`others.py`): 18 reports by 8 people (N6HAN, KC7XE, VA2WLM, G0FCU, YO3GFH, G0KLH, KK7ER, K8DDV) and one 10m recording by Helmersson, counted among the 18. 15 fit a strong line (25 MHz family up to p = 130, MCLK, supply up to p = 5) within 250 Hz of the reported or expected tone; random dials nearby: 3 %. One of the 15 (14060.08) needs KC7XE's own stated 650 Hz CW offset. Not explained by these strong lines: 7059.54, 7061.0 and 18115.0 kHz (see the next section). Example: KC7XE, 14074.100 USB, tone 915 Hz moving 320 Hz per 10 Hz step; formula p = 32, 800 to 928 Hz.

*Other points.* Ryuji Suzuki, AB1WX, attributes the raised noise near 3524, 7037, 14055, 21087 and 28110 kHz to the I2S clock and its data, received on an LO harmonic; MCLK x k/7 + 12 kHz gives 3523, 7035, 14058, 21080 and 28103. Suzuki also names C201/C202 placement and L201 as weak points. Hans Summers: the code that moves the supply frequency was not enabled (5 February 2024); supply and 5351 birdie avoidance are on the to-do list (21 September 2026). One user reported 116.345 kHz measured on the supply boards (seen only in a search excerpt).

## Tests of others' hypotheses (25 December 2026, dummy load)
`hyp.py` (recording), `hypan.py`, `interp256.py`, `noisefit.py`, `noiseshape.py`, `sides.py` (analysis). No dropouts, PLL registers read back.

- **Fractional dividers of the synthesizer as birdie source (AB1WX and others): not supported.** This clears the dividers only: 25 MHz may still enter in the output stage of the chip. 17 LOs, each with 7 to 10 output dividers N at the same LO. A fractional-divider spur should peak where the LO harmonic p equals N. Median excess there 0.5 dB; the larger values (up to 5 dB) are shared by other N. Levels follow whether N is 4k or 4k+2 instead. N6HAN's line (p = 124) is 7 dB *weaker* at the firmware's N = 126 than at most others.
- **AB1WX's table for LO 21.060000 MHz:** seven settings with the identical LO. None of the predicted combs (0.95 to 6.7 kHz) shows; teeth are level with positions beside them (about -134 dBFS), apart from weak lines at +-20 kHz (-117 at strongest). The strongest birdie is -100 dBFS in all seven.
- **Weak lines that may be synthesizer spurs:** at fractions 1/4 to 1/16, about -110 to -135 dBFS. Very high 25 MHz harmonics are not excluded.
- **PA3FWM's phase interpolator (1/256 VCO period): confirmed, also in the PLL feedback divider.** A strong birdie at LO harmonic p served as test signal. Predicted sidebands, without any fitted parameter, against measurement in dBFS: -131/-131,-132; -120/-122,-119; -130/-129,-129; -125/-126 (other side not seen); -118/-123,-117; -127/-126; not seen where predicted -127 (measured -136); one below the noise. On the LO that is -80 to -88 dBc: irrelevant without signals, but it puts sidebands around strong stations.
- **Clean fractions remove these sidebands** (`cleantest2.py`, 20 and 15m): predicted -114 to -117 dBFS, measured -113 to -118 with a leftover fraction, not visible (noise about -144) with b/c = k/256 at the same LO within 1.1 Hz. Birdies and noise floor unchanged at 16 settings (`cleangrid.py`). With the LO leakage as the only carrier the test is too weak: predicted level below the noise.
- **`PL` range:** fw 1_04_007 ignores `PL` beyond about 500 Hz from the dial's LO (`plprobe2.py`).
- **Noise bands:** noise rises where p x LO = k x MCLK. This explains 94 % of the noise-floor variation over six bands (clocks 0.3 to 1 % off: at most 28 %; 25, 24, 21, 28 MHz: 0.1 %). Strongest USB dials: 21.315 (k/p = 13/15, +8 to +11 dB), 14.242 (11/19, +6), 21.080 (6/7, +6), 14.058 (4/7, +4), 7.241 MHz (5/17, +4).
- **Cause of the noise bands:** half width grows from 32 kHz (k = 4) to about 90 to 110 kHz (k = 11 to 18), the same for k = 13 on two bands. That speaks against data noise of fixed width. Clock jitter did not seem to fit either, because the noise relative to the carrier does not grow steadily with k. A better test on 27 December [found jitter after all](#noise-bands-the-clock-itself). Volume zero changes nothing (0.00 +- 0.09 dB).
- **Both sides equally strong (OK1IAK):** 25 MHz lines differ by 3.3 dB median, MCLK lines by 10, supply lines by 32.
- **Odd against even LO harmonics:** 25 MHz lines at p = 21 to 60 are about 10 dB *stronger* for even p in these sweeps (62 lines); no difference below p = 20.
- **Unexplained reports:** at 7059.54 a -93 dBFS line of p = 149 (beyond the earlier search limit) passes; it moves 149 Hz per Hz of LO, so a few Hz of LO rounding decide whether it is audible. 18115.0 (650 Hz offset): p = 772, -115 dBFS, too weak to be sure it is the reported one. 7061.0: not found on this radio.
- **Clicks (G0UPL: only a divider change needs a reset):** a `PL` command with the same N gives a click of about 0.3 ms, -36 to -49 dBFS; with another N, 4 to 9 dB stronger and longer. Tested with `PL`, not with the firmware's own tuning.
- **Power cycle and warm-up:** phases return within 2.4 deg (20m, 15m) and 14 deg (17m); 17m stays about 10 deg off. Warm-up changes 1, 3 and 6 deg in 50 minutes. Off time unknown.

## Measurements of 26 December 2026
Dummy load, registers read back before and after each recording. The tables in `data/` were made from the recordings by `src/experiments/export.py`; the figures by `src/figures.py`.

### Which divider and VCO frequency?
`vcoscan.py`, `data/vco_scan.csv`: 1,072 settings on six bands, no recording rejected. Same dial with the firmware's divider and with others; total power of all lines more than 2.5 kHz from the LO.

![VCO scan](fig/vco_scan.png)

| Band | Firmware: N, VCO | Best others | Change of total power (median) |
|---|---|---|---|
| 60, 40, 30, 20 m | 126, 126, 84, 64 | none | -0.5 to +0.6 dB; on 20 m up to +2.7 dB worse below 600 MHz |
| 17 m | 32, 579 MHz | 46 / 48 / 50 | -1.5 / -0.9 / -1.8 dB |
| 15 m | 28 and 26, 557 to 600 MHz | 38 / 40 / 42 | -1.4 / -0.7 / -1.2 dB |

- Lines from harmonics above 2.2 GHz drop by 20 dB or more on 17 and 15 m when the VCO runs above about 700 MHz. The strongest line and the noise floor (-136 dBFS/Hz) do not change.
- **Same LO, many dividers** (`scopes.py`, `data/divider_test.csv`, figure in [BIRDIES.md](BIRDIES.md#5-what-is-it-not)): total power at LO 7.1429, 14.2858 and 21.4286 MHz varies by 1 to 2 dB. Exceptions at a VCO of 557 MHz with N = 78 (40 m, +14 dB) and N = 26 (15 m, +7 dB). The firmware uses N = 26 at the top of 15 m.

### The disturbance in slow motion
`scopes.py`, 340 recordings, none rejected, `data/slow_motion.csv`. If p·LO is D = 250 Hz away from a multiple of 25 MHz, each LO edge comes a little later in the 25 MHz cycle. I and Q then repeat with D and draw the disturbance against time, as in a sampling oscilloscope.

![Slow motion](fig/slow_motion.png)

- It rings with about 2.4 ns on 40 m. Its spectrum reaches from 75 to 750 MHz with a mild peak at 375 to 450 MHz.
- With another divider the waveform depends only on whether N is divisible by 4. Otherwise one part of it is shifted by half a VCO period; this description leaves a remainder of -32 to -42 dB.
- **This does not show where 25 MHz enters.** The output stage of the synthesizer, the LO lines and the mixer remain possible.

### Mirror image
`quadtest.py long`, `data/image_test.csv`: 144 settings, supply lines as test signals, 12 s each.

![Mirror image](fig/image_test.png)

| Line | N divisible by 4 | other even N | Difference at the same offset |
|---|---|---|---|
| 5.2355 MHz | -38.5 dB | -39.7 | no clear difference |
| 7.2133 MHz | -37.3 | -36.1 | no clear difference |
| 10.1219 MHz | -38.7 | -25.6 | 7 to 20 dB worse at all 8 offsets |

A shift by half a VCO period would give -31 to -34 dB on 30 m, so it does not explain -25.6 alone. The radio's own image sweep gives -39.5, -39.8, -37.0, -34.1, -31.1 and -47.8 dB from 60 to 15 m (`data/image_sweep.csv`), close to the values above. The test signals come from inside the radio; the rejection for antenna signals may differ. Other owners measured [36 to 51 dB](https://groups.io/g/QRPLabs/message/174887) (QMX 60 to 15 m) and [32 to 82 dB](https://groups.io/g/QRPLabs/message/161468) (QMX+).

### Noise in the centre
`centre.py`, `data/centre_noise.csv`: 130 settings, 10 s each. Noise power within 3 kHz of the LO, single lines excluded, median in dBFS:

| | 60 m | 40 m | 30 m | 20 m | 17 m | 15 m |
|---|---|---|---|---|---|---|
| PLL and divider whole numbers | -91.0 | -91.1 | -91.5 | -87.9 | -83.6 | -84.8 |
| same LO, PLL fractional | -93.4 | -91.0 | -92.7 | -87.2 | -82.0 | -84.5 |
| 1.7 Hz beside a whole-number setting | -92.9 | -91.3 | -91.2 | -85.8 | -80.6 | -82.1 |

Half of the power lies within about 165 to 230 Hz. Whole numbers bring no consistent gain. 1.7 Hz beside them the birdies pile up at the LO: *with* the lines the power there is 18 to 24 dB higher.

### Cold start and stability
`coldstart.py`, `data/warmup_and_stability.csv`: the radio had been off for 8 hours at 21 °C. Recorded from 1.7 to 14 minutes after power-on and again from 2.5 to 4.2 hours (25 rounds, one every 4 minutes).

![Warm-up](fig/warmup.png)

- **Levels** are 0.3 to 0.5 dB off after two minutes and within 0.2 to 0.4 dB after 14 minutes.
- **Phases** (relative within a comb) are 3 to 6 degrees off on 40, 20 and 15 m, but 35 degrees on 17 m, and still 17 degrees after 14 minutes.
- **When warm,** little moves in 1.6 hours: nine lines in ten keep their level within 0.03 to 0.09 dB. Phases change by 0.3 to 1 degree (median); nine in ten stay within 0.6 degrees on 40 and 20 m, 2 on 15 m and 4 on 17 m.
- For the suppressor this is harmless, since it follows within seconds. A stored table would not survive a warm-up.

### Folding: do overlapping lines matter?
Lines folded from beyond 24 kHz were calculated from the measured fall-off. The strongest is at or below -125 dBFS, and where one falls onto a real line it changes that by less than 1 dB in most cases. Folding does not explain level variations.

### Noise bands: two more tests
Disturbances on both sides of a multiple of MCLK were not related as pure clock jitter would require, so we ruled jitter out. **That was wrong,** see the next section. The noise does not follow the audio data either. A clue from Roelof Bakker, PA0RDT, who [sees this noise at the antenna socket](https://groups.io/g/QRPLabs/message/161338), about 24 kHz below the dial.

<a id="noise-bands-the-clock-itself"></a>
### Noise bands: the clock itself (27 December 2026)
Explained step by step, with pictures: **[AUDIO_CLOCK_NOISE.md](AUDIO_CLOCK_NOISE.md)**. Here are the record and the numbers.

**Result.** The noise bands are mostly jitter of the audio clock. The oscillator of the CPU's audio PLL, or its supply, is the likely source.

**Recordings.** `experiments/clock_noise.py` and `experiments/clock_lines.py`, 172 recordings, dummy load, no dropouts, synthesizer registers read back and unchanged. Pictures: `jitterfig.py`.

**Clock path.** 25 MHz / 17 · 117 / 7, given by [Hans Summers](https://groups.io/g/QRPLabs/message/161858). All dividers are whole numbers.

**Main test, same side** (`data/clock_noise_relation.csv`). Part of the extra noise beside the 6th multiple that is common with the 18th: 59 % at 2 to 5 kHz, 64 % at 5 to 8 kHz, 77 % at 8 to 11 kHz, 81 % at 11 to 14 kHz, 83 % at 14 to 17.5 kHz, 89 % at 17.5 to 21 kHz, 95 % at 21 to 25 kHz.

**Second test, mirrored** (`data/clock_noise_relation.csv`). Timing noise makes the noise above and below *one* multiple mirror images with opposite sign; noise in strength gives the same sign. A mixture cancels, so this test shows timing *minus* strength and always reads too low: 4 % at 2 to 5 kHz, rising to 33 % at 17.5 to 21 kHz. We first relied on it and wrongly ruled jitter out. Both tests together suggest timing noise for about half of the extra noise close to the multiple and three quarters further out.

**Checks.** At a place shifted by 700 Hz the relation is below 0.01, against 0.41 to 0.50 at the right place. Simulated 40 % jitter reads as about 27 % mirrored, 38 % with the 18th multiple and 57 % with the 12th; so the 18th is the one to trust.

**All dials** (`data/clock_noise_bands.csv`, `clock_noise.py bands`). Meeting points p·LO = k·MCLK with p up to 62 and k up to 20. Per band one floor; one width, h·k^0.7 with h of 8 to 19 kHz; one fall-off of the hill noise towards the window's edges, 1/(1+(f/e)²) with e of 15 to 30 kHz; and one dip width, 15 kHz on 60, 20 and 15 m, 11 kHz on 40 and 17 m. Per meeting point four numbers that may not be negative: height with and without the dip, for each of the two received sides. Fitted to pass 0 of `longsweep.py`, tested on pass 1. The test uses the median over the window, which ignores single lines. Points with single lines are left out of the fit.

*Correction, 28 December 2026:* the first version had no fall-off and a fixed dip width of 8 kHz. Error on pass 1 across the window at the hills, without / with fall-off: 15 m 0.80 / 0.38 dB, 17 m 1.31 / 0.77, 40 m 1.26 / 1.15, 20 m 0.71 / 0.66, 60 m 0.91 / 0.94. On 17 m the median over the window is now explained less well, 79 % instead of 86 %. The meeting points do not depend on this.

**Dip** (`data/clock_noise_dip.csv`, `clock_noise.py dip`). Extra noise within 1.5 kHz of the clock multiple against its maximum near 13 to 30 kHz, two passes, corrected for the fall-off: 6th 70 / 78 %, 11th 30 / 31 %, 13th 39 / 41 %; 4th no dip. The part common to the 6th and 18th multiple is smallest close in, as it must be if the loop removes jitter there and something else remains.

**Small dial steps, 28 December 2026** (`data/clock_noise_dense.csv`, `qmx_noise_check.py`, `experiments/dense_dial.py`). 486 recordings of 1 s in two passes, dummy load, no dropouts, synthesizer registers equal before and after each. Compared with the calculation fitted to the sweep of 27 December, within 3.5 kHz of the centres: mean difference +0.46 dB at 21.315, +0.28 at 14.242, +0.08 at 21.080, -0.45 at 14.058; scatter 0.24 to 0.43 dB. Place of the dip in the heard strip, fitted, pass 0 / 1: 21.315 +0.79 / +0.77 kHz (expected +0.91), depth 3.4 / 3.5 dB; 14.242 +0.63 / +0.63 (+0.72), 3.0 / 3.4 dB; 21.080 +2.19 / +2.40 (+1.96), 1.1 / 1.6 dB. At 14.058 none at +1.96; lowest at -0.8 kHz, about 1 dB. 21 x LO = 12 x MCLK has the same meeting point, and its mirrored dip belongs at -0.65 kHz. 

**Lopsided noise, 28 December 2026** (`data/clock_noise_lopsided.csv`, `experiments/lopsided.py`). This explains why the two sharp dips lie 0.1 kHz lower than calculated. The clock line is in place: 28 recordings of 3 s at the 6th multiple, error below 0.2 Hz, the step of the search; at the 13th and 11th multiple 89 of 89 lines that stood out were within 60 Hz, about one bin. The lowest noise lies 1.7 kHz (13th) and 1.55 kHz (11th) below the multiple, the same in 18 slices of the window from -20 to +20 kHz. Lopsidedness, (above - below) / (above + below), 3 to 15 kHz from the multiple: about 0.13 at the 13th and 0.12 at the 11th, or 1.1 dB, in both passes and both halves of the window; sweep of 27 December 0.11 and 0.12; simulated symmetrical noise 0.00. It vanishes towards the line and is largest near 6 to 8 kHz. Weak or unclear at the 4th and 6th multiple, where both received copies overlap. If timing and strength errors come from one source, 0.13 needs strength noise of at least 0.4 % of the timing noise. The 58.333 kHz lines are stronger above the 6th, 11th, 12th, 13th and 18th multiple, by 1.6 to 5.1 dB, but not at the 4th; the 116.343 kHz lines have no common sign.

**Shape** (`data/clock_noise_shape.csv`). Outside the PLL's loop bandwidth, noise of its oscillator falls with the square of the distance. From 100 to 600 kHz the 6th and the 13th multiple fit one figure: -79 to -83 dBc/Hz at 1 MHz from 172 MHz.

**Size.** The noise needs roughly 600 ps of jitter. ST states 90 ps for this clock under its own conditions, from which we estimate 200 to 510 ps here. The gap is open. ST recommends 2 MHz at the *PLL input* to limit jitter and allows 1 to 2 MHz. This input is inside the CPU: it is the 25 MHz after the first divider, where the comparator works. The QMX divides by 17 and gets 1.47 MHz. Exactly 2 MHz is not possible from 25 MHz; dividing by 13 gives 1.92 MHz.

**Lines** (`data/clock_lines.csv`), each looked for at two dials, away from other birdies. Growth: 1 = pure timing error, 0 = pure strength error, fitted over the 6th, 11th, 13th and 18th multiple.

| Line beside the clock multiples | Clearly seen | Growth | Timing shift, peak |
|---|---|---|---|
| 1.4706 MHz, comparator | 9 of 10 places | 1.24 | 11 to 37 ps |
| 116.343 kHz, supply converters | 11 of 12 | 1.35 | 9 to 28 ps, without the 4th |
| 58.333 kHz, timer | 9 of 12 | 1.15 | 21 to 37 ps |

**Not explained.** Beside the 4th multiple (dial 14.058) the mirrored relation has a phase of about 130 degrees; neither pure timing nor pure strength noise gives that. The supply lines there are more than ten times too strong. The upper 1.4706 MHz line is 6 to 10 dB stronger than the lower one.

**CAT load in numbers:** -0.012 +- 0.019 dB at 21.0816 MHz, -0.001 +- 0.016 dB at 21.140. Other kinds of load were not tested.

### Strength rule of Anders Helmersson, SM5KAE
[The rule](https://groups.io/g/QRPLabs/message/161760): for LO = 25 MHz·q/p the strength falls as 1/p and 1/q, odd denominators 6 dB stronger. Fit to our 250 irreducible fractions: for p above 60 the level follows p^-0.86·q^-0.96 with a scatter of 5 dB, close to the rule. For p up to 60 the maximum near 400 MHz hides it. Even p are 3 to 7 dB *stronger* here, the opposite of that result.

### How often is a birdie audible?
`audible.py`: 1,200 random dials per band, firmware LO, passband 300 to 2700 Hz, highest level ever seen for each line. Share of dials with a line above the given level:

| | 60 m | 40 m | 30 m | 20 m | 17 m | 15 m |
|---|---|---|---|---|---|---|
| -100 dBFS | 8.0 % | 7.5 | 5.1 | 3.7 | 7.2 | 4.8 |
| -90 | 3.4 | 3.4 | 1.6 | 1.9 | 1.1 | 1.7 |
| -80 | 1.2 | 1.4 | 1.4 | 1.4 | 0.8 | 0.9 |

### Backlight and supply
`experiments/states.py`, `data/supply_and_backlight.csv`: 20 settings of 8 s in each state, in this order: 12 V switching supply (twice), backlight off, 9 V from a USB power bank (two lithium cells in series and a USB PD trigger), 12 V again. 15 minutes of warm-up after each change of supply. Also the full check on 9 V and on 12 V afterwards (`data/check_supply_9v.json`, `data/check_supply_12v.json`).

![Supply and backlight](fig/supply_and_backlight.png)

Prediction, written before the test: the 25 MHz birdies stay the same within 1 dB; the supply lines keep their frequencies, but change their levels, some up and some down. **Both came true.**

| Lines | Backlight off | 9 V instead of 12 V | Back on 12 V |
|---|---|---|---|
| 25 MHz family, 120 lines of the full check | not run | median 0.0 dB, each within 0.7 dB | median 0.0 dB |
| 25 MHz family, 6 lines | within 0.2 dB | within 0.2 dB | within 0.2 dB |
| Supply 5.3518 MHz | -0.6 dB | -4.9 | +0.1 |
| Supply 6.9806 | +0.1 | -1.3 | 0.0 |
| Supply 10.1219 | -3.4 | -5.9 | -0.1 |
| Supply 14.0776 | +3.0 | -1.4 | +0.1 |
| Supply 18.1496 (weak) | +0.7 | +2.0 | -1.3 |
| Fixed tone 13850.42 Hz | -0.4 | -12 | 0.0 |
| 58.333 kHz multiples, 12 lines | within 1 dB | within 1.1 dB | within 1 dB, one +4.8 |

- **The strong birdies do not depend on the supply voltage or on the supply's cleanliness.** This does not clear the *internal* 3.3 V supply shared by gate and synthesizer: it is regulated and hardly sees the difference.
- **The supply lines come from the radio's own converters:** same frequencies on both supplies. Another load or input voltage changes the pulse width, and with it the strength of each harmonic. So 9 V is no cure: on 15 m two lines got 2 to 3 dB stronger.
- **The tone at 13850.42 Hz belongs to the converters,** as its frequency already said.
- **The backlight is not the source of the 58.333 kHz lines.** The source stays unknown. The jump at 21.000 MHz in the last recording is a single event without explanation.
- The power bank added no line above -118 dBFS at these settings.

## Hypotheses and verdicts

| Hypothesis | From | Test | Verdict |
|---|---|---|---|
| Birdies follow f = ±(p·LO - F) | Anders Helmersson, SM5KAE; Zhenxing Han, N6HAN | blind exam, 68 dials | **confirmed** |
| Fractional dividers of the synthesizer make the birdies | Ryuji Suzuki, AB1WX, and others | same LO with many dividers | **not supported** |
| Interpolator steps of 1/256 VCO period make sidebands | Pieter-Tjerk de Boer, PA3FWM | birdie as test carrier | **confirmed**, also in the PLL; only matters with strong stations |
| ADC folding multiplies the birdies | Vojtech Bubnik, OK1IAK | shape across the window, 1,619 recordings | **not the main path**; weak spot near 96 kHz is real |
| Supply lines come from the converters | many | exact frequency, one side only | **confirmed** |
| Supply lines enter at the antenna socket | | short and open | **refuted** |
| Raised noise belongs to the audio clock | Reiner, DL8LRZ; Roelof Bakker, PA0RDT; AB1WX | noise floor on six bands | **confirmed** |
| The audio clock's jitter makes the noise bands | OK1IAK; this project | same noise beside the 6th and 18th multiple; noise at every dial | **mostly confirmed**; the PLL's oscillator or its supply is likely, the output stage is not the main source |
| Mixtures of 25 MHz and the audio clock make noise bands too | OK1IAK | left-over noise at 69 such places | **refuted**: lines only |
| The 58.333 kHz line is half the supply frequency | Tony, AC9QY | exact frequencies | **not supported**: the supply runs at 116.343 kHz, not 116.667. Two timers with one source, the CPU clock |
| Whole-number PLL lowers the centre noise | OK1IAK | 130 settings | **not confirmed** |
| VCO just above 600 MHz is a good choice | question by Hans Summers, G0UPL | 1,072 settings | slightly worse than 700 to 900 MHz |
| Level grows like a timing error of the LO | this project | slope 19 dB per decade | slope fits, but a timing error needs a carrier: about 450 ps of wobble even with -40 dBm of LO leakage. **Unlikely alone** |
| A fixed portion enters at each switching of the mixer | this project | same slope; both sides and even multiples; level depends on the antenna side (short / open) | **fits**, not proven |
| 25 MHz enters through the shared supply of gate and synthesizer | this project, from the schematic | needs modification B | **open** |
| A cleaner or lower supply voltage weakens the strong birdies | this project's question | 12 V, 9 V power bank, 12 V | **refuted**; only supply lines change |
| The backlight makes the 58.333 kHz lines | this project | backlight off | **refuted** |
| USB traffic makes birdies | | 20 queries per second | **no effect**, also with 1,000 per second on the noise bands; rewriting the PLL registers raises the noise |

## Limits
One radio, one firmware, dummy load. The effect of the divider on the mirror image was not measurable on 20, 17 and 15m. Birdie amplitude and phase depend on the antenna impedance; no real antenna was measured. The synthesizer's second PLL cannot be read by CAT: a fixed frequency would have shown in the blind search, a drifting one at p above 21 would not. USB 12/48 MHz not separable from the 168 MHz CPU clock. The schematic is a third-party redraw of Rev 1.

## Corrections to earlier statements
- Family A was described as folding at the ADC modulator. Its shape says otherwise; see *Folding*.
- Folding at fs was first tested on five bands, not six.
- The output divider does affect birdies: on 15m the weaker side changed by up to 14 dB between N=28 and N=26.
- The preamp is a shelf, not a 72 kHz low-pass.
- An earlier claim that the table drifts within 30 minutes (warm-up) was not supported; see the model section.
- We first credited N6HAN for the formula. Anders Helmersson, SM5KAE, published it five months earlier.
- "The synthesizer is not a cause" was too strong. Its dividers are not; the chip's output stage remains a possible entry point for 25 MHz.
- We reported that birdies settle within 4 to 6 minutes after power-on. That holds for the levels to about 0.4 dB; on 17m the phases need much longer.
- We ruled out clock jitter as cause of the noise bands. The test we used cancels when noise in timing and in amplitude are mixed. A second test shows that jitter is the larger part.
- The predicted order "odd denominators stronger" was not found; see the strength rule.

## Files
Scripts are in `src/`; those of single experiments in `src/experiments/`.

`qmx.py` radio access; `model.py`, `residual.py` frequencies; `phasors.py` amplitude and phase; `adapt.py` table-based canceller (replaced by `src/cpp`, see `SUPPRESSOR.md`); `birdies.py` predictor and planner; `gridopt.py` retuning grid; `blind.py`, `identify3.py`, `drifttracks.py`, `vcotest.py` clock census; `qmx_birdie_check.py` stand-alone check for other radios; `curves.py`, `longsweep.py`, `alias_rec.py` recorders. `figures.py` and `experiments/export.py` make the figures and tables of 26 December; `audible.py` counts audible birdies; `strongfig.py` calculates the input filters.

## Sources
Ideas, group messages and who they came from: [CREDITS.md](CREDITS.md).

[QMX page](https://qrp-labs.com/qmx.html), [CAT manual](https://qrp-labs.com/images/qmx/manuals/cat_1_04_004.pdf), [operating manual](https://qrp-labs.com/images/qmx/manuals/operation_1_04_004.pdf), [QDX manual](https://qrp-labs.com/images/qdx/manual_1_12.pdf), [PCM1804](https://www.ti.com/lit/ds/symlink/pcm1804.pdf), [Si5351 spurs, LA3PNA](https://la3pna.com/2016/12/31/si5351-spurius-preformance/), [qmx-panadapter](https://github.com/SteffenLav/qmx-panadapter)
