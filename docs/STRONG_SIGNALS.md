# Strong signals on the antenna: what they stir up in the QMX

**Status: draft.** All our measurements used a 50 ohm dummy load, so they show only what the radio makes by itself. This document estimates what strong stations add. Part 2 is not written yet.

**In short:** within the band, the mirror image is by far the largest effect. Noise and weak sidebands of the LO follow 40 dB or more below it.

## Part 1: strong stations in the same band

The input filter does not help here: every station of the band reaches the mixer.

| Effect | Where the strong station has to be | Strength relative to the station | Source |
|---|---|---|---|
| **Mirror image** | 24 kHz below the dial | **-34 to -44 dB** on 40 m | measured on weak supply lines, long test pending |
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
| Mirror image | **-77 to -67 dBm** | **-57 to -47 dBm** |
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

The open points need a signal generator: see the [TODO list](HARDWARE.md#todo-tests-that-need-a-signal-generator).

### Remedies
1. **Image:** software can correct the amplitude and phase error between I and Q; SDR programs commonly do. If the long test confirms it, output dividers N divisible by 4 may help as well.
2. **LO sidebands:** nudge the LO by a few Hz to a clean PLL setting, see `BIRDIES.md`.
3. **LO noise:** only better hardware helps. An attenuator does not: it weakens the station and the wanted signal alike.
4. **ADC folding:** a steeper filter before the ADC. Vojtech Bubnik, OK1IAK, [pointed out](https://groups.io/g/QRPLabs/message/166836) the much steeper filter of the Elecraft KX2; it calculates to 17 dB more loss at 48 kHz and 25 dB more at 96 kHz than the QMX.

## Part 2: strong stations outside the band
To be written: LO harmonics, the 25 MHz sidebands of the LO, folding near the ADC's 6.145 MHz modulator clock, and how much the input filter and the transmit low-pass filter hold back.

## Sources
- [Sherwood Engineering, QMX test, January 2025](https://ok1if.hamqth.com/QMX/QRP-Labs-QMX-1cSherwood.pdf)
- [Elecraft KX2 schematics](http://www.radiomanual.info/schemi/Vari/Elecraft_KX-2_sch_2017.pdf)
- ITU-R P.372, radio noise: man-made noise medians, from memory, to be checked
- `REPORT.md` for our folding and sideband measurements; [CREDITS.md](CREDITS.md) for ideas and sources
