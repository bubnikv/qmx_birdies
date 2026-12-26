# Strong signals on the antenna: what they stir up in the QMX

**Status: estimates.** All our measurements used a 50 ohm dummy load, so they show only what the radio makes by itself. This document estimates what strong stations add. Part 2 is a calculation only.

**In short:** within the band, the mirror image is by far the largest effect. Noise and weak sidebands of the LO follow 40 dB or more below it. Outside the band, the input filters let neighbouring broadcast bands through; several strong stations together are the likely trouble, not the internal clocks.

## Part 1: strong stations in the same band

The input filter does not help here: every station of the band reaches the mixer.

| Effect | Where the strong station has to be | Strength relative to the station | Source |
|---|---|---|---|
| **Mirror image** | 24 kHz below the dial | **-31 dB** (17 m) to **-48 dB** (15 m), see [below](#the-mirror-image-measured); on 30 m 13 dB worse if N is not divisible by 4 | measured with the radio's own generator and with weak supply lines. Other owners: [36 to 51 dB](https://groups.io/g/QRPLabs/message/174887) on a 60-15 m QMX, [32 to 82 dB](https://groups.io/g/QRPLabs/message/161468) on a QMX+ |
| ADC folding | about 36 to 33 kHz below the LO (45 to 48 kHz below the dial) | not visible, below about -66 dB | measured with birdies |
| ADC folding, weak spot | about 74 to 118 kHz from the LO | -65 dB at worst | measured with birdies |
| Sidebands of the LO (PA3FWM's interpolator steps) | depends on the PLL setting; about 4 % of dials have one within 500 kHz | -77 dB (15 m) to -90 dB (40 m) | measured |
| Noise of the LO (reciprocal mixing), 25 to 100 kHz away | anywhere | about -134 dB per Hz, or -101 dB in 2.4 kHz | Sherwood, blocking test: 110 dB in about 283 Hz |
| Noise of the LO, 2 / 5 / 10 kHz away | close by | about -118 / -124 / -129 dB per Hz | Sherwood, *transmit* noise, which also contains amplitude noise and spurs. Only a rough guide for reception |
| Copies of the station beside it, made by the 25 MHz and supply disturbances of the LO | at the distance of a birdie or supply line | unknown | needs a strong clean signal |

### What that means in dBm

Speech bandwidth 2.4 kHz. S9+40 dB is -33 dBm, S9+60 dB is -13 dBm.

| Effect | Station S9+40 dB | Station S9+60 dB |
|---|---|---|
| Mirror image (-31 to -48 dB) | **-64 to -81 dBm** | **-44 to -61 dBm** |
| ADC folding | below -99 dBm | below -79 dBm |
| Sidebands of the LO | -123 to -110 dBm | -103 to -90 dBm |
| Noise of the LO, 5 kHz away | -123 dBm | -103 dBm |
| Noise of the LO, 25 to 100 kHz away | -134 dBm | -114 dBm |

For comparison, typical band noise in 2.4 kHz (ITU-R P.372, man-made noise only; residential / quiet rural):

| 60 m | 40 m | 30 m | 20 m | 17 m | 15 m |
|---|---|---|---|---|---|
| -88 / -107 | -91 / -111 | -96 / -115 | -100 / -120 | -103 / -123 | -104 / -125 dBm |

- **Image:** far above band noise on every band. S9+40 dB leaves a ghost of about S9, 24 kHz away.
- **LO noise and folding:** S9+40 dB matters at most at quiet places. S9+60 dB can matter on the higher bands.
- The receiver's own noise is about -114 dBm in 2.4 kHz (Sherwood: -123 dBm in 300 Hz at 14.2 MHz).

The open points need a signal generator: see [job 6](HANDOFF.md#job6).

### Remedies
1. **Image:** software can correct the amplitude and phase error between I and Q; SDR programs commonly do. On 30 m an output divider N divisible by 4 gives 13 dB more rejection; the firmware's 84 already is.
2. **LO sidebands:** nudge the LO by a few Hz to a clean PLL setting, see the next section.
3. **LO noise:** only better hardware helps. An attenuator does not: it weakens the station and the wanted signal alike.
4. **ADC folding:** a steeper filter before the ADC. Vojtech Bubnik, OK1IAK, [pointed out](https://groups.io/g/QRPLabs/message/166836) the much steeper filter of the Elecraft KX2; it calculates to 17 dB more loss at 48 kHz and 25 dB more at 96 kHz than the QMX.

### The mirror image, measured
![Where the mirror image comes from](fig/image_origin.png)

**With the radio's own image sweep** (built-in generator, dummy load, firmware's own dividers, `data/image_sweep.csv`):

| 60 m | 40 m | 30 m | 20 m | 17 m | 15 m |
|---|---|---|---|---|---|
| -39.5 dB | -39.8 | -37.0 | -34.1 | -31.1 | -47.8 |

Two or three passes per band agree within 0.3 dB, except one pass on 17 m (-33.4). The sweep covers a few kHz around one frequency per band. It does not simply get worse with frequency, so a fixed delay between I and Q is not the whole reason.

**With supply lines as test signals.** The supply lines enter at the mixer input like a station, so they can serve as test signals. 144 settings, no signal generator:

![Mirror image](fig/image_test.png)

On 60 and 40 m about 37 to 39 dB. On 30 m the output divider N of the synthesizer matters: 39 dB if N is divisible by 4, which the firmware's 84 is, but only 26 dB otherwise. Half a period of the internal oscillator would explain 31 to 34 dB, so the explanation is incomplete.

<a id="pa3fwm"></a>
### Is it worth skipping PLL settings because of PA3FWM's sidebands?

**Yes, but only a few settings, and the gain is small.** Measured on the radio (`cleantest2.py`, `cleangrid.py`), dummy load, a strong birdie inside the passband standing in for a station:

| | Sidebands beside a −61 to −63 dBFS carrier |
|---|---|
| Calculated | −114 to −117 dBFS |
| Setting with a leftover fraction | −113 to −118 dBFS |
| Clean setting (b/c = k/256), LO within 1.1 Hz of the other | not visible, noise about −144 dBFS |

Tested on 20 m (14.285 MHz) and 15 m (21.052 MHz), each with sidebands at 4.3 and 6.1 kHz.

- **When they matter:** the sideband lies 256·N times as far from the LO as the LO is from the nearest clean setting. So it comes close only when the setting is *almost* clean, and then a tiny shift cures it:

| Sideband kept out of | 40 m | 20 m | 15 m | Share of dials concerned |
|---|---|---|---|---|
| ±48 kHz | 1.5 Hz | 2.9 Hz | 6.7 Hz | about 0.4 % |
| ±500 kHz | 16 Hz | 31 Hz | 70 Hz | about 4 % |

- **What it costs:** nothing measurable. At 16 settings the total power of the lines above −122 dBFS changed by −0.3 to +0.6 dB, the noise floor by less than 0.1 dB.
- **What it brings:** the copies of a strong station are 77 (15 m) to 90 dB (40 m) weaker than the station. S9+40 dB gives about −110 dBm on 15 m and −123 dBm on 40 m, the latter normally below band noise. Not tried with an antenna.
- **It does not reduce the birdies.** For those the LO has to move by up to 1 or 2 kHz.
- **Firmware limit:** `PL` is ignored if it moves the LO more than about 500 Hz from the dial's own LO (400 Hz accepted, 580 Hz refused; 30, 40, 15 m). The small shifts above fit; larger ones need a dial change first.

**Recommendation:** when `PL;` shows a sideband within ±500 kHz, send the nearest clean setting and correct the few Hz in software. Leave all other settings alone.

## Part 2: strong stations outside the band

**Everything in this part is calculated. Nothing here has been measured with an antenna or a signal generator.**

### What the input filters hold back
A received signal passes the transmit low-pass filter backwards, then one coil and capacitor in series. That second filter is very broad.

![Input filters](fig/strong_filters.png)

Loss relative to the dial, dB. The two numbers are for a detector resistance of 50 and 250 ohm.

| Station at | dial 7.1 MHz | dial 14.1 MHz | dial 21.1 MHz |
|---|---|---|---|
| 1 MHz (medium wave) | 18 / 9 | 22 / 14 | 26 / 17 |
| 6 MHz (49 m broadcast) | 0 | 7 / 2 | 11 / 4 |
| 9.6 MHz (31 m) | 3 / 0 | 2 / 0 | 7 / 2 |
| 11.8 MHz (25 m) | 10 / 9 | 0 | 5 / 1 |
| 15.4 MHz (19 m) | 40 / 35 | 1 | 2 / 0 |
| 17.7 MHz (16 m) | 54 / 48 | 3 / 1 | 1 / 0 |
| 21.6 MHz (13 m) | 84 / 76 | 4 | in the band |
| 98 MHz (FM radio) | over 100 | 92 / 83 | 80 / 71 |

- **Above the cut-off** the low-pass filter works well on paper.
- **Below it** there is almost nothing: on 20 m the 25, 19 and 16 m broadcast bands arrive at nearly full strength.
- In a real radio the loss at VHF ends earlier. Ryuji Suzuki, AB1WX, [heard an FM transmitter](https://groups.io/g/QRPLabs/message/162264) that came in through the earphone cord, past all filters.

Basis: the 20 m filter values that Dan, KE9ELM, published for the QMX+. The filters of the other bands are *assumed* to be the same filter scaled in frequency. The 60-15 m radio has other parts, so expect errors of several dB, more on the steep slope.

### What reaches the dial
Assumed: one broadcast station of -20 dBm at the antenna socket, strong but possible in the evening on a full-size antenna.

![What is left](fig/strong_levels.png)

| Way in | Example | Filter | Receiver | Left on the dial | How sure |
|---|---|---|---|---|---|
| Mirror image, for comparison | station in the band | 0 | -37 dB | **-57 dBm** | measured on weak lines |
| 2nd harmonic of the LO | 40 m hears 20 m | -30 dB | -12 dB | **about -62 dBm** | pessimistic guess: a balanced detector should be much better |
| 3rd harmonic of the LO | 7.17 MHz hears 21.474 MHz | -82 dB | -10 dB | -112 dBm | theory |
| 5th harmonic of the LO | 21.1 MHz hears 105.44 MHz | -77 dB | -14 dB | -111 dBm | theory, without leakage past the filter |
| 25 MHz sideband of the LO | 7.14 MHz hears 17.87 MHz | -52 dB | below -65 dB | below -134 dBm | limit from Sherwood's jitter of 9.2 ps |
| ADC clock, 6.145 MHz | 18.1 MHz hears 11.94 MHz; 21.4 MHz hears 15.24 MHz | -1 to -3 dB | -80 dB | -102 dBm | guess |

**Two or more strong stations** are probably worse than any single one. Sherwood's dynamic range of 85 dB gives an intercept point near +4 dBm. Two stations of -20 dBm that pass the filters then leave products of about **-69 dBm** (S9+4) at 2·f1 - f2. The products of 25 and 19 m stations can fall into 20 m this way only for suitable pairs, but a full broadcast band has many pairs. On 40 m the 41 m broadcast band lies next door. The estimate assumes that the intercept point is the same for stations far away from the dial.

### What this means
1. **The internal clocks are not the main danger with strong signals.** The 25 MHz sidebands of the LO disappear far below the band noise.
2. **The likely troubles are ordinary ones:** the mirror image, several strong stations together, and perhaps the 2nd harmonic.
3. **An attenuator helps against several strong stations:** 10 dB less signal gives 30 dB weaker products. It does not help against image, harmonics and ADC clock.
4. **A narrow input filter** in front of the radio helps against everything outside the band, but not against the image.
5. Roelof Bakker, PA0RDT, [bypassed all input filters](https://groups.io/g/QRPLabs/message/162042) of a QMX+ and noticed no overload on a 2 x 16 m antenna. So these estimates may be pessimistic.

### Measurements that would settle it
With a signal generator and 50 ohm: the filter curve, a tone at 2 and 3 times the LO, at LO ± 6.145 MHz and at 25 MHz - LO. Without one: an evening on a real antenna, with and without attenuator. See [job 5 and 6](HANDOFF.md#job5).

## Sources
- `src/strongfig.py`: the calculation and the figures of Part 2
- Dan, KE9ELM: *Thoughts on the QMX Lowpass Filters*, 17 October 2026, [group files](https://groups.io/g/QRPLabs/files/LPF_Thoughts_doc_17Oct2026.pdf)
- [Sherwood Engineering, QMX test, January 2025](https://ok1if.hamqth.com/QMX/QRP-Labs-QMX-1cSherwood.pdf)
- [Elecraft KX2 schematics](http://www.radiomanual.info/schemi/Vari/Elecraft_KX-2_sch_2017.pdf)
- ITU-R P.372, radio noise: man-made noise medians. Residential values checked in [NTIA report 11-478](https://its.ntia.gov/publications/download/11-478.pdf); quiet rural values checked in [P.372-18](https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.372-18-202609-I!!PDF-E.pdf), September 2026
- `REPORT.md` for our folding and sideband measurements; [CREDITS.md](CREDITS.md) for ideas and sources
