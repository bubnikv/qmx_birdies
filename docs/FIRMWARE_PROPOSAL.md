# Proposal: let the QMX firmware avoid its own birdies

For the author of the QMX firmware. Reference code in C, integers only: [`src/firmware/birdie_avoid.c`](../src/firmware/birdie_avoid.c). Nothing here needs a hardware change.

The idea is not ours alone: Anders Helmersson, SM5KAE, [published the method with code](https://groups.io/g/QRPLabs/message/152830) on 2 September 2025. Zhenxing Han, N6HAN, [proposed it independently](https://groups.io/g/QRPLabs/message/161605) in January 2026, and Vojtech Bubnik, OK1IAK, [a complex mixer behind the ADC](https://groups.io/g/QRPLabs/message/165981). Hans Summers has [birdie avoidance on the to-do list](https://groups.io/g/QRPLabs/message/179853). See [CREDITS.md](CREDITS.md).

## In short

1. The birdies follow a formula, so the firmware can calculate whether one will fall into the audio passband **before** it tunes.
2. If so, move the LO by a small amount (50 Hz steps, 1 kHz was always enough) and move the digital mixer back by the same amount. The dial, the audio pitch and CAT stay the same.
3. If a harmonic of the switching supply falls into the passband, change the PWM timer period by one or two counts of 1444.

The normal receiver needs only about 3 kHz free of birdies, not the 48 kHz of IQ mode. That makes the problem easy.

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

After the LO is fixed, search the timer period nearest to 1444 counts whose harmonics miss the passband for p = 1, 3, 5, 7 and 9. One count moves the supply by 80 Hz and a harmonic at 7 MHz by about 5 kHz, so a small change is enough: in 24,000 calculated cases 76 % needed none, 24 % one or two counts and 0.1 % 3 to 13. One case (near 14.007 MHz) would need 22. The duty cycle must be scaled with the period; at 1 count the error is 0.07 %.

This is the feature described for the QMX already, extended to the higher LO harmonics. If the shift of step 2 is used as well, calculate from the *LO*, not only from the dial.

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
- **Noise bands**, where p·LO meets a harmonic of the I2S clock (strongest near 21.315 MHz, +8 to +11 dB): too wide for a small shift. PLLI2S M/N/R = 25/172/7 instead of 17/117/7 gives 47991 Hz instead of 48007 Hz and moves the 13th harmonic by 109 kHz. Whether that is enough, and whether USB audio tolerates it, is untested.

## What was assumed

- The internal structure of the firmware is not known to me. That the digital mixer can take an offset, and that the two 116 kHz converters share one timer, are assumptions.
- One radio, one firmware version, dummy load. Bands 60 to 15 m were measured. The formula also fits one published 10 m recording; other bands are untested.
- The shift was tested by tuning the unmodified radio, not with changed firmware. The supply change could not be tested, because CAT offers no access to it.

## Trying the code

`src/firmware/build.bat` builds it for the PC. `python src/firmware_test.py check` compares it with a floating-point calculation, `stats` counts how often a shift is needed, `live` compares both LOs on a radio (receive only).
