# Proposal: let the QMX firmware avoid its own birdies

For the author of the QMX firmware. Reference code in C, integers only: [`src/firmware/birdie_avoid.c`](../src/firmware/birdie_avoid.c). Nothing here needs a hardware change.

The idea is not ours alone: Anders Helmersson, SM5KAE, [published the method with code](https://groups.io/g/QRPLabs/message/152830) on 2 September 2025. Zhenxing Han, N6HAN, [proposed it independently](https://groups.io/g/QRPLabs/message/161605) in January 2026, and Vojtech Bubnik, OK1IAK, [a complex mixer behind the ADC](https://groups.io/g/QRPLabs/message/165981). Hans Summers has [birdie avoidance on the to-do list](https://groups.io/g/QRPLabs/message/179853). See [CREDITS.md](CREDITS.md).

## In short

*Four steps, in order of benefit: 1 and 2 shift the LO, 3 moves the supply frequency, 4 changes the output divider on 17 and 15 m.*

1. The birdies follow a formula, so the firmware can calculate whether one will fall into the audio passband **before** it tunes.
2. If so, move the LO by a small amount (50 Hz steps, 1 kHz was always enough) and move the digital mixer back by the same amount. The dial, the audio pitch and CAT stay the same.
3. If a harmonic of the switching supply falls into the passband, change the PWM timer period by one or two counts of 1444.
4. On 17 and 15 m use the output dividers 48 and 40. A small gain, see [step 4](#output-divider).

The normal receiver needs only about 3 kHz free of birdies, not the 48 kHz of IQ mode. That makes the problem easy.

### The trick in pictures

![The LO shift in three steps](fig/fw_shift.png)

1. Example: dial 14.0741 MHz. The 32nd multiple of the LO meets 450 MHz, and a birdie is heard at 828 Hz.
2. The LO moves up by 401 Hz. The birdie moves 32 times as far, almost 13 kHz, and leaves the passband. A station moves by only 401 Hz.
3. The digital mixer shifts by 401 Hz less. The station is back at its old pitch, but the birdie is not there. The strongest line that remains is 36 dB weaker.

**Does it work everywhere?** Every dial below was measured with both settings. Where only a blue dot is visible, the LO stayed where it was: either it was clean already, or a supply line is left, which only step 3 can remove.

![120 dials before and after](fig/fw_live.png)

**Measured on the radio** (dummy load, unmodified firmware; the shift was made by tuning the dial). Strongest line in the passband 150 to 3050 Hz above the dial:

| Dials | LO as the firmware sets it: median / worst | LO chosen by the algorithm: median / worst |
|---|---|---|
| 48 where the formula expects a birdie | −87 / −67 dBFS | **−122 / −97 dBFS** |
| 72 at random | −120 / −72 dBFS | −122 / −98 dBFS |

−122 dBFS is the noise in this test. The noise floor did not change. Of the 48 dials 44 improved by more than 3 dB and none got worse; of the 24 random ones that needed a shift, 12 improved and one got worse. The strongest remaining lines (−97 to −100 dBFS) are supply harmonics, which only step 3 can remove.

## The formula

A birdie appears at f = ±(p·LO − F), p = 1, 2, 3…, where F is a multiple of an internal clock. Measured on one QMX, firmware 1_04_007; all 109 peaks of a blind test fitted within 2.5 Hz ([BIRDIES.md](BIRDIES.md)). The law was first published on the QRP Labs group by [Anders Helmersson, SM5KAE](https://groups.io/g/QRPLabs/message/151026), in August 2025, and found independently by [N6HAN](https://groups.io/g/QRPLabs/message/161605) in January 2026.

| Source | F | LO harmonics p worth checking | Level |
|---|---|---|---|
| TCXO | i · 25 MHz | 1 to 300 | up to −62 dBFS |
| I2S master clock | k · 25 MHz · 117/119 | 1 to 60 | up to −80 |
| TCXO with ADC modulator clock | i · 25 MHz ± j · 25 MHz · 117/476, j = 1 to 8 | 1 to 100 | up to −88 |
| Supply PWM | m · 168 MHz / 1444 | 1, 3, 5, 7, 9 | up to −90 |

Every clock comes from the 25 MHz TCXO. Its error therefore cancels, and no calibration or table per radio is needed.

## Step 1: is this LO clean?

Take w = LO / 25 MHz as a 32-bit fraction (2³² = one cycle). Then p·w, computed with ordinary wrapping 32-bit additions, **is** the distance of p·LO from the nearest multiple of 25 MHz, as a signed number. One addition and one comparison per harmonic:

```c
uint32_t w = ((uint64_t)(lo % 25000000) << 32) / 25000000;
for (p = 1, x = w; p <= 300; p++, x += w)
    if (inside((int32_t)x) || inside(-(int32_t)x))   /* passband, in the same units */
        cost += weight(p);
```

The other families differ only in the start value or a constant offset.

## Step 2: choose the LO

Try shifts 0, +50, −50, +100, −100 … Hz and take the first LO without a birdie; if there is none, the one with the least cost.

`LO = dial − 12000 + shift`, digital mixer at `12000 − shift`.

- **The digital mixer.** If the 12 kHz conversion uses the fs/4 shortcut (multiplying by 1, j, −1, −j), it needs a real oscillator when shift ≠ 0. On 32-sample blocks: one complex rotation per sample, plus one renormalisation per block. Keep its phase running when the frequency changes.
- **Timing.** Change the mixer when the first samples with the new LO arrive, i.e. later than the I2C write by the delay of the ADC's digital filter.
- **Avoid needless jumps.** While the operator turns the knob, keep the present shift as long as it is clean, and choose a new one only when it is not. A register write costs a click of about 0.3 ms either way.
- **Passband.** Use the real filter edges: 150 to 3050 Hz in SSB and digital modes, a few hundred Hz around the sidetone in CW. The narrower it is, the smaller the shift.
- **RIT, split, CW offset** need no special handling if the choice is made from the final receive frequency.
- **Transmit** is not affected: calculate only for receive.

## Step 3: choose the supply frequency

The supply lines stay where they are when the LO moves. But their own frequency can be changed, and a high harmonic moves far:

![One count is enough](fig/fw_supply.png)

After the LO is fixed, search the timer period nearest to 1444 counts whose harmonics miss the passband for p = 1, 3, 5, 7 and 9. One count moves the supply by 80 Hz and a harmonic at 7 MHz by about 5 kHz, so a small change is enough: in 24,000 calculated cases 76 % needed none, 24 % one or two counts and 0.1 % 3 to 13. One case (near 14.007 MHz) would need 22. The duty cycle must be scaled with the period; at 1 count the error is 0.07 %.

How often is the 48 kHz window of IQ mode free of supply harmonics? Calculated by `src/pwmshift.py`:

| Kept out of the window | Free today | Free with a chosen period | Change needed |
|---|---|---|---|
| direct harmonics (p = 1) | 8 to 67 % of centres, by band | 100 % on all bands | at most 7 counts (0.5 %) |
| p = 1, 3, 5 and 7 | 0 to 13 % | 100 %; 98 % on 15 m | at most 14 counts (1 %); 15 m more |

This is the feature [described for the QMX](https://qrp-labs.com/qmx.html) already ("Dynamic Noise Relocation"), extended to the higher LO harmonics. In our recordings with firmware 1_04_007 the supply frequency never moved. If the shift of step 2 is used as well, calculate from the *LO*, not only from the dial.

<a id="output-divider"></a>
## Step 4: which output divider?

Hans Summers [asked](https://groups.io/g/QRPLabs/message/161858) whether it is good to run the synthesizer's internal oscillator (VCO) just above 600 MHz, and published the rule of the firmware: fixed output dividers N on the lower bands, above 20 m the next even N that keeps the VCO below 600 MHz. We measured it: 1,072 settings, dummy load, total power of all birdies in the 48 kHz window.

![Which VCO frequency is best](fig/vco_scan.png)

**Answer: just below 600 MHz is the least favourable place, but the difference is small.**

| Band | N today | VCO today | Suggested N | VCO then | Birdie power | Lines per window |
|---|---|---|---|---|---|---|
| 60, 40 m | 126 | 662 to 920 MHz | keep | | | |
| 30 m | 84 | 850 MHz | keep: divisible by 4, see below | | | |
| 20 m | 64 | 896 to 918 MHz | keep | | | |
| 17 m | 32 | 579 MHz | **48** | 869 MHz | -0.9 dB | 30 → 23 |
| 15 m | 28, at the top 26 | 557 to 600 MHz | **40** | 840 to 858 MHz | -0.7 dB | 27 → 23 |

- **What improves** are the many weak lines from very high harmonics (above 2.2 GHz): 20 dB or more lower. The strongest birdie and the noise floor stay the same.
- **Avoid N = 26 on 15 m.** The VCO then runs at 557 MHz, below the 600 MHz of the data sheet. Near dial 21.44 MHz the birdies were 7 dB stronger than with N = 28.
- **Why N divisible by 4?** N = 46 or 38 has slightly less birdie power (another 0.6 dB). But on 30 m the mirror image was 13 dB stronger with N not divisible by 4 (-26 against -39 dB, 48 settings, at all eight offsets tested). On 60 and 40 m there was no clear difference; On 20 to 15 m only the firmware's own dividers were tested, with the radio's image sweep: -34, -31 and -48 dB. So divisible by 4 is the safe choice.
- **I/Q correction** in the firmware would help more than any divider: the mirror image is the strongest unwanted effect of strong stations ([table](STRONG_SIGNALS.md#the-mirror-image-measured)).

![Mirror image](fig/image_test.png)

- **Whole-number PLL settings** do not lower the noise in the centre ([measurement](BIRDIES.md#7-the-noise-in-the-centre)). Only settings a few Hz *beside* a whole-number one are bad.

This step brings less than steps 1 to 3. Do it last.

## Cost on the STM32F446 (168 MHz, Cortex-M4F)

**Estimates, not measured on the QMX:**

| Part | Cost |
|---|---|
| Check of one LO | about 20,000 cycles, 0.1 ms; most of it is the mixture family, which can be cut to j = 1 |
| Whole choice | usually 1 to 7 checks, below 1 ms; at 1 kHz shift 41 checks, about 5 ms |
| Supply choice | a few µs |
| Digital mixer at 48 kHz | about 1 % of the CPU |
| Memory | no tables, below 1 kB of code and 100 bytes of stack |

It runs once per frequency change, in the main loop, before the synthesizer is written. No floating point is used, so it can also run in an interrupt.

## IQ mode

The PC expects the LO at dial − 12 kHz, so the firmware should not shift it unasked. Two small additions would let PC software do the work:

- **Allow `PL` a wider range.** Firmware 1_04_007 ignores it when the LO would move more than about 500 Hz from the dial's own LO (400 Hz accepted, 580 Hz not). ±4 kHz would be enough.
- **Choose the supply period for the whole ±24 kHz window.** At most 7 counts are needed for p = 1.

## Worth a try later

- **Calculate the synthesizer fraction in integers.** The LO is off by up to a few Hz today, which looks like single-precision rounding. Multiplied by p = 150 that moves weak birdies by several hundred Hz. The reference code allows only ±0.5 Hz, so it needs the *real* LO.
- **Synthesizer sidebands** ([PA3FWM](https://www.pa3fwm.nl/technotes/tn42b-si5351-analysis.html)): if 256·b/c lies within 0.02 of a whole number but is not one, round b/c to that k/256. This moves the LO by at most 70 Hz on 15 m; correct it in the digital mixer.
<a id="audio-pll"></a>
- **Noise bands**, where p·LO meets a harmonic of the I2S clock (strongest near 21.315 MHz, +8 to +11 dB): too wide for a small shift of the LO. Another setting of the audio PLL moves them. Calculated, untested; it is also open whether USB audio tolerates the changed rate:

| PLLI2S M / N / R | Sample rate against today | Noise band at 21.315 MHz moves by |
|---|---|---|
| 17 / 117 / 7 (today) | | |
| 25 / 172 / 7 | -342 ppm | -7.3 kHz |
| 16 / 110 / 7 | -1068 ppm | about -23 kHz |
| 19 / 112 / 6 | -749 ppm | about -16 kHz |
| 25 / 123 / 5 | +821 ppm | about +18 kHz |

The band is about 100 kHz / p wide on each side, so on 15 m (p = 15) a move of 7 kHz is about one half width.

- **A quieter audio clock.** The noise bands are mostly [jitter of MCLK](AUDIO_CLOCK_NOISE.md), and the audio PLL is the likely source. Three settings to try, one at a time. All are calculated and **untested**; whether they help is the question:

| Setting | PLL input | PLL oscillator | MCLK against today |
|---|---|---|---|
| today: 17 / 117 / 7 | 1.471 MHz | 172 MHz | |
| 17 / 234 / 7, then MCO2 divided by 2 | 1.471 MHz | 344 MHz | the same |
| 13 / 179 / 7, then MCO2 divided by 2 | 1.923 MHz | 344 MHz | +329 ppm |
| output speed of the MCLK pin *medium* | | | the same |

The three numbers are the dividers and the multiplier M / N / R: MCLK = 25 MHz / M · N / R. *PLL input* means 25 MHz / M, a point inside the CPU where the PLL compares its oscillator with the reference. ST allows 1 to 2 MHz there and recommends 2 MHz to limit jitter. In the second and third row the I2S clock from the same PLL doubles as well, so its own divider must be doubled too. That MCLK leaves the CPU at PC9 through MCO2 is concluded from the pin and from the ratio of 512 to the sample rate. *Test:* noise at dial 21.080 against 21.140 MHz with a dummy load, today +6 dB.

- **Three test switches would find the cause.** Hidden CAT commands or a test version would be enough; no owner would need to solder. Each compares the noise at 21.080 and 21.140 MHz:

| Switch | If the noise hill disappears |
|---|---|
| **1. MCO2 = HSE:** send the 25 MHz reference straight to the converters | the audio PLL makes the noise |
| **2. Other PLL settings,** table above | that setting is the remedy |
| **3. Stay on the linear 3.3 V regulator** for some seconds instead of the 3.3 V switching converter. It heats up, so only briefly | the switching supply makes the clock restless |

Switch 1 is simple because the ADC is the master of the audio timing (its pin S/M is grounded): it makes BCK and WS itself, and the CPU only listens. The sample rate becomes 25 MHz / 512 = 48,828 Hz. That is wrong for normal use, USB audio may drop samples, and the pitch is 1.7 % off, but it is good enough to measure noise. If the noise disappears, an [own oscillator](HARDWARE.md#mod-m) or a resampler would be a lasting remedy.

## What was assumed

- The internal structure of the firmware is not known to me. That the digital mixer can take an offset, and that the two 116 kHz converters share one timer, are assumptions.
- One radio, one firmware version, dummy load. Bands 60 to 15 m were measured. The formula also fits one published 10 m recording and the [noise band](https://groups.io/g/QRPLabs/message/161842) that Anders Helmersson, SM5KAE, found near 28.104 MHz in CW; other bands are untested.
- The levels and dividers were measured with IQ mode on.
- The shift was tested by tuning the unmodified radio, not with changed firmware. The supply change could not be tested, because CAT offers no access to it.

## Trying the code

`src/firmware/build.bat` builds it for the PC. `python src/firmware_test.py check` compares it with a floating-point calculation, `stats` counts how often a shift is needed, `live` compares both LOs on a radio (receive only).
