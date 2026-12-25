# The birdies of the QMX: what they are, who explained them, how to get rid of them

One QMX (60 to 15 m), firmware 1_04_007, 50 Ω dummy load, 25 December 2026. This is the short report, ordered by cause. The full measurement record is `REPORT.md`; hardware changes are ranked in `HARDWARE.md`; the suppressor is described in `SUPPRESSOR.md`.

## In short

- Every strong birdie sits at a frequency that can be **calculated exactly**: f = ±(p·LO − F). LO is the receiver's local oscillator (12 kHz below the dial), p a whole number, F a multiple of a clock inside the radio.
- In a blind test on 68 random dials all 109 peaks above −105 dBFS were within 2.5 Hz of the formula.
- The strongest (−62 dBFS) are harmonics of the 25 MHz reference. They are worst where several of them close in on the LO, for example at dial 14.2977 MHz.
- Remedies, best first: **choose another LO** nearby, **subtract** what remains, then hardware changes.

## Where they are

![Bad dial spots](fig_levels.png)

Each mark is one LO harmonic. Its height is the strongest line it makes when the dial is near that spot. Labels: the worst dials.

![Spectrogram, 20 m](fig_spectrogram_20m.png)

4 kHz of dial in 10 Hz steps. Each birdie moves p times as fast as the dial, so it draws a straight line with slope p. More: [40 m](fig_spectrogram_40m.png), [20 m FT8](fig_spectrogram_ft8.png), [17 m](fig_spectrogram_17m.png), [15 m](fig_spectrogram_15m.png).

| Band | Worst dials, MHz (strongest line, dBFS) |
|---|---|
| 60 m | 5.3691 (−70), 5.2752 (−72), 5.2539 (−75) |
| 40 m | 7.1549 (−67), 7.2847 (−68), 7.0120 (−71), 7.0953 (−72) |
| 30 m | 10.1310 (−68), 10.1082 (−69) |
| 20 m | 14.2977 (−62), 14.1787 (−66), 14.0120, 14.2165, 14.0745 (−70) |
| 17 m | 18.1370 (−64), 18.1154 (−74) |
| 15 m | 21.4406, 21.0646 (−62), 21.2620 (−66), 21.1658 (−67) |

All lines: `data/levels_<band>.csv`. For one dial: `python birdies.py plan <dial>`.

## The formula, and who found it

Zhenxing Han, N6HAN, published f = |Fx − n·LO| on [25 January 2026](https://groups.io/g/QRPLabs/message/161605), fitted on 40, 20 and 15 m, together with the idea of using a nearby clean LO and shifting digitally. Anders Helmersson used the same law for 10 m and proposed clean LOs with small denominators. This work found it independently, then identified the sources: all five of N6HAN's Fx match a clock below within 0.15 ppm.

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

### 1. Harmonics of 25 MHz: up to −62 dBFS
- **How:** the detector is a switch driven by the LO, so it also receives at multiples of the LO. A harmonic of the reference near p·LO becomes an audio tone. Seen up to p of about 300.
- **Entry, most likely:** the LO switching edges, disturbed through the supply that the synthesizer shares with the 25 MHz gate. Levels grow with frequency as a fixed timing error would. Not proven.
- **Who:** reception on LO harmonics was named by several people on the group, among them Ryuji Suzuki, AB1WX, who also sorted the causes.
- **Remedy:** other LO; suppressor; hardware B and C.

### 2. Audio clocks: lines up to −80 dBFS, and noise bands
- **Lines** where p·LO meets a multiple of MCLK (strongest near 14.242 and 14.057 MHz), and weaker ones where 25 MHz mixes with the 6.145 MHz modulator clock (up to −88).
- **Noise bands:** near the same meeting points the noise rises over 30 to 110 kHz each side: 21.315 MHz (+8 to +11 dB), 14.242 (+6), 21.080 (+6), 14.058 (+4), 7.241 (+4), USB dial. This explains 94 % of the changes of the noise floor. AB1WX first tied such bands to the I2S clock. Clock jitter fits better than data noise, but is not proven.
- **ADC folding** was suspected (also by the owner of this radio). It is **not** the main path: these lines fall off beside the centre as only a signal before the preamp filter can.
- **Remedy:** other LO for both; suppressor for the lines only; hardware F.

### 3. Supply converters: about −90 dBFS
- **How:** harmonics of 116.343 kHz arrive at the detector *input* like a radio signal, so they appear on one side only and stay at fixed radio frequencies: 5.2355, 5.3518, 7.0970, 7.2133, 10.1219 MHz and more.
- **Who:** QRP Labs designed the frequency to be movable; Hans Summers wrote that this code was not enabled, and that avoidance is on the to-do list.
- **Remedy:** a small change of the divider in the firmware would clear the window on all bands. Suppressor; hardware E, D, J. Another LO does not help.

### 4. Fixed tones: −106 dBFS and below
1000 and 2000 Hz (USB frames), 1500 Hz and multiples (firmware audio blocks), 13850 Hz (supply beating with 25 MHz). They do not move with the dial. Weak; ferrite on the USB cable for the first.

### 5. The synthesizer's fractional dividers: not a cause of the birdies
- **Hypothesis** (AB1WX and others): spurs of the Si5351 dividers. **Test:** 17 LOs, each made with 7 to 10 different dividers. No birdie followed the divider. The output divider is always an even integer in the QMX, so it adds no fractional spurs.
- **PA3FWM's sidebands do exist.** Pieter-Tjerk de Boer [found](https://www.pa3fwm.nl/technotes/tn42b-si5351-analysis.html) that the chip moves its edges in steps of 1/256 VCO period. In the QMX this happens in the PLL's feedback divider, also with an integer output divider. They are 77 to 90 dB below the LO. Without strong stations they are irrelevant; next section.

## Is it worth skipping PLL settings because of PA3FWM's sidebands?

*Measurement in progress; result to follow.* By calculation: the sidebands vanish when b/c is a multiple of 1/256, which needs an LO shift of at most 0.4 kHz (40 m) to 1.7 kHz (15 m).

## How well the remedies work

| Remedy | Result | Cost |
|---|---|---|
| Other LO, shifted by at most 1 kHz, shift undone in software | at 52 bad spots the total birdie power fell from −81 to −102 dBFS (median) | a few wide combs remain (near 7.144, 14.285, 21.249, 21.429 MHz panadapter centre): 2 to 4 kHz needed there |
| Suppressor | each line 48 to 83 dB lower within seconds, i.e. down to the noise; 40 to 45 dB in the worst case right after a band change | under 1 % of one CPU core; steady carriers within about 0.02 Hz of a birdie are reduced too |
| Hardware | not built | `HARDWARE.md` |

The two software remedies complement each other: the LO choice handles noise bands and dense combs, which cannot be subtracted; the suppressor handles supply lines and wide combs, which cannot be avoided.

## Limits
One radio, one firmware version, dummy load only. On the air, band noise will hide many of the weaker lines, and the antenna changes levels (by up to about 8 dB) and phases. Bad spots follow from the clocks and should be the same on every QMX with this frequency plan; levels may differ.
