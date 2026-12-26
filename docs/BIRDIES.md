# The birdies of the QMX: what they are, who explained them, how to get rid of them

One QMX (60 to 15 m), firmware 1_04_007, 50 Ω dummy load, 25 December 2026. This is the short report, ordered by cause. The full measurement record is `REPORT.md`; hardware changes are ranked in `HARDWARE.md`; the suppressor is described in `SUPPRESSOR.md`.

## In short

- Every strong birdie sits at a frequency that can be **calculated exactly**: f = ±(p·LO − F). LO is the receiver's local oscillator (12 kHz below the dial), p a whole number, F a multiple of a clock inside the radio.
- In a blind test on 68 random dials all 109 peaks above −105 dBFS were within 2.5 Hz of the formula.
- The strongest (−62 dBFS) are harmonics of the 25 MHz reference. They are worst where several of them close in on the LO, for example at dial 14.2977 MHz.
- Remedies, best first: **choose another LO** nearby, **subtract** what remains, then hardware changes.

## Where they are

![Bad dial spots](fig/fig_levels.png)

Each mark is one LO harmonic. Its height is the strongest line it makes when the dial is near that spot. Labels: the worst dials.

![Spectrogram, 20 m](fig/fig_spectrogram_20m.png)

4 kHz of dial in 10 Hz steps. Each birdie moves p times as fast as the dial, so it draws a straight line with slope p. More: [40 m](fig/fig_spectrogram_40m.png), [20 m FT8](fig/fig_spectrogram_ft8.png), [17 m](fig/fig_spectrogram_17m.png), [15 m](fig/fig_spectrogram_15m.png).

| Band | Worst dials, MHz (strongest line, dBFS) |
|---|---|
| 60 m | 5.3691 (−70), 5.2752 (−72), 5.2539 (−75) |
| 40 m | 7.1549 (−67), 7.2847 (−68), 7.0120 (−71), 7.0953 (−72) |
| 30 m | 10.1310 (−68), 10.1082 (−69) |
| 20 m | 14.2977 (−62), 14.1787 (−66), 14.0120, 14.2165, 14.0745 (−70) |
| 17 m | 18.1370 (−64), 18.1154 (−74) |
| 15 m | 21.4406, 21.0646 (−62), 21.2620 (−66), 21.1658 (−67) |

All lines: `data/birdie_levels_<band>.csv`. For one dial: `python src/birdies.py plan <dial>`.

## The formula, and who found it

Zhenxing Han, N6HAN, published f = |Fx − n·LO| on [25 January 2026](https://groups.io/g/QRPLabs/message/161605), fitted on 40, 20 and 15 m, together with the idea of using a nearby clean LO and shifting digitally. Anders Helmersson [used the same law for 10 m](https://groups.io/g/QRPLabs/message/162233) and [proposed clean LOs with small denominators](https://groups.io/g/QRPLabs/message/162243). All credits: [CREDITS.md](CREDITS.md). This work found it independently, then identified the sources: all five of N6HAN's Fx match a clock below within 0.15 ppm.

| Clock | Frequency | From |
|---|---|---|
| Reference | 25 MHz | TCXO |
| Audio master clock (MCLK) | 24.579832 MHz = 25·117/119 | STM32 audio PLL |
| ADC and DAC modulator | 6.144958 MHz = MCLK/4 | |
| Supply switching | 116.343490 kHz = 168 MHz/1444 | STM32 timer |
| Timer, purpose unknown | 58.333 kHz = 168 MHz/2880 | STM32 timer |

The exact LO is 25 MHz·(a + b/c)/N, with the registers read by the CAT command `PL;`. To calculate a birdie, take p·LO, subtract the nearest multiple of the clock; the rest is the audio frequency, and usually also its mirror image.

*Example:* dial 14.2977 MHz, LO 14.2857 MHz, p = 7: 7·14.2857 = 99.9999 MHz, 100 Hz from 4·25 MHz.

## Cause by cause

<a id="src-25mhz"></a>

### 1. Harmonics of 25 MHz: up to −62 dBFS
- **How:** the detector is a switch driven by the LO, so it also receives at multiples of the LO. A harmonic of the reference near p·LO becomes an audio tone. Seen up to p of about 300.
- **Entry, most likely:** the LO switching edges, disturbed through the supply that the synthesizer shares with the 25 MHz gate. Levels grow with frequency as a fixed timing error would. Not proven.
- **Who:** Anders Helmersson, SM5KAE, [published the formula](https://groups.io/g/QRPLabs/message/151026) in August 2025 and [named the crystal and the ADC clock](https://groups.io/g/QRPLabs/message/152830) as sources; Ryuji Suzuki, AB1WX, [explained reception on LO harmonics](https://groups.io/g/QRPLabs/message/161776) and sorted the causes.
- **Remedy:** other LO; suppressor; hardware B and C.

<a id="src-audio"></a>

### 2. Audio clocks: lines up to −80 dBFS, and noise bands
- **Lines** where p·LO meets a multiple of MCLK (strongest near 14.242 and 14.057 MHz), and weaker ones where 25 MHz mixes with the 6.145 MHz modulator clock (up to −88).
- **Noise bands:** near the same meeting points the noise rises over 30 to 110 kHz each side: 21.315 MHz (+8 to +11 dB), 14.242 (+6), 21.080 (+6), 14.058 (+4), 7.241 (+4), USB dial. This explains 94 % of the changes of the noise floor. Reported by Reiner and Roelof Bakker, PA0RDT; AB1WX [tied them to the audio clock and its data](https://groups.io/g/QRPLabs/message/161776). How the noise arises is open.
- **ADC folding** was suspected, among others by Vojtech Bubnik, OK1IAK, owner of this radio (quoted [here](https://groups.io/g/QRPLabs/message/161673)); a [comparison with the Elecraft KX2](https://groups.io/g/QRPLabs/message/166836) followed. It is **not** the main path: these lines fall off beside the centre as only a signal before the preamp filter can.
- **Remedy:** other LO for both; suppressor for the lines only; hardware F.

<a id="src-supply"></a>

### 3. Supply converters: about −90 dBFS
- **How:** harmonics of 116.343 kHz arrive at the detector *input* like a radio signal, so they appear on one side only and stay at fixed radio frequencies: 5.2355, 5.3518, 7.0970, 7.2133, 10.1219 MHz and more.
- **Who:** QRP Labs designed the frequency to be movable; Hans Summers wrote in February 2024 that this code [was not enabled yet](https://groups.io/g/QRPLabs/message/117583), and that [avoidance is on the to-do list](https://groups.io/g/QRPLabs/message/179853).
- **Remedy:** a small change of the divider in the firmware would clear the window on all bands. Suppressor; hardware E, D, J. Another LO does not help.

<a id="src-fixed"></a>

### 4. Fixed tones: −106 dBFS and below
1000 and 2000 Hz (USB frames), 1500 Hz and multiples (firmware audio blocks), 13850 Hz (supply beating with 25 MHz). They do not move with the dial. Weak; ferrite on the USB cable for the first.

<a id="src-synth"></a>

### 5. The synthesizer's fractional dividers: not a cause of the birdies
- **Hypothesis** ([AB1WX](https://groups.io/g/QRPLabs/message/161902) and others): spurs of the Si5351 dividers. **Test:** 17 LOs, each made with 7 to 10 different dividers. No birdie followed the divider. The output divider is always an even integer in the QMX, so it adds no fractional spurs.
- **PA3FWM's sidebands do exist.** Pieter-Tjerk de Boer [found](https://www.pa3fwm.nl/technotes/tn42b-si5351-analysis.html) that the chip moves its edges in steps of 1/256 VCO period. In the QMX this happens in the PLL's feedback divider, also with an integer output divider. They are 77 to 90 dB below the LO. Without strong stations they are irrelevant; next section.

## Is it worth skipping PLL settings because of PA3FWM's sidebands?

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

## How well the remedies work

| Remedy | Result | Cost |
|---|---|---|
| Other LO, shifted by at most 1 kHz, shift undone in software | at 52 bad spots the total birdie power fell from −81 to −102 dBFS (median) | a few wide combs remain (near 7.144, 14.285, 21.249, 21.429 MHz panadapter centre): 2 to 4 kHz needed there |
| Suppressor | each line 48 to 83 dB lower within seconds, i.e. down to the noise; 40 to 45 dB in the worst case right after a band change | under 1 % of one CPU core; steady carriers within about 0.02 Hz of a birdie are reduced too |
| Hardware | not built | `HARDWARE.md` |

The two software remedies complement each other: the LO choice handles noise bands and dense combs, which cannot be subtracted; the suppressor handles supply lines and wide combs, which cannot be avoided.

## Limits
One radio, one firmware version, dummy load only. On the air, band noise will hide many of the weaker lines, and the antenna changes levels (by up to about 8 dB) and phases. Bad spots follow from the clocks and should be the same on every QMX with this frequency plan; levels may differ.
