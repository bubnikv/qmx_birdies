# The birdies of the QMX: what they are, where they come from, what helps

Birdies are tones that the receiver makes by itself. This document explains those of the QRP Labs QMX step by step, from what you hear to what you can do about it. No special knowledge is needed; unusual words are in the [glossary](#glossary).

**Basis:** one QMX (60 to 15 m), firmware 1_04_007, a 50 Ω dummy load instead of an antenna, 25 and 26 December 2026. Receive only. Every number, and how it was obtained: [REPORT.md](REPORT.md).

## In short

1. **Birdies are predictable.** Each one sits at f = ±(p·LO − F): p is a whole number, LO the receiver's oscillator (12 kHz below the dial), F a multiple of a clock inside the radio. In a blind test all 109 peaks were within 2.5 Hz of the formula.
2. **The strongest come from the 25 MHz reference,** about as strong as an S9 signal (−62 dBFS, [roughly −74 dBm](#levels)). The audio clocks and the switching supplies make weaker ones.
3. **Most dials are clean.** With the dummy load, a tone above −100 dBFS falls into the SSB passband on about 4 to 8 % of the dials, one above −90 dBFS on 1 to 3 %. A panadapter shows more, because it sees 48 kHz at once.
4. **Two remedies in software work well:** shift the LO by up to 1 or 2 kHz, and subtract what remains. Both were measured on the radio.
5. **Hardware changes are proposed but not built.** The path by which 25 MHz gets in is not proven. [HANDOFF.md](HANDOFF.md) lists the jobs that would settle it.

**How sure are we?** Each chapter ends with one of these words: **measured** (on the radio), **calculated**, **assumed**, **open**.

## 1. What do we hear and see?

**Answer:** steady tones that move when you tune, but many times faster than a real station, and often in the opposite direction.

![Two dials, before and after](fig/examples.png)

The left column shows the receiver as the firmware tunes it. Two dials serve as examples in the whole document:

| Example | What you hear in USB | What the panadapter shows |
|---|---|---|
| **A: 14.0741 MHz,** 100 Hz above the FT8 frequency | a tone near 830 Hz | a few lines, equally spaced and mirrored |
| **B: 14.2982 MHz,** beside one of the worst spots | a tone near 1580 Hz, about S9 | a dense row of lines |

Tune example A up by 10 Hz and its tone moves by 320 Hz. Stan Dye, KC7XE, reported this tone from another radio: 915 Hz at dial 14.0741 MHz, moving 320 Hz for 10 Hz of tuning ([sources](CREDITS.md#birdie-reports-used-for-checking)).

The next picture shows 4 kHz of dial from bottom to top, in steps of 10 Hz, and the received tones from left to right. Every birdie draws a straight line. A station would be almost vertical here; the birdies are strongly tilted, and all of them meet at one dial, 14.2977 MHz. The labels are explained in the next chapter. Where a line crosses the orange dial line and moves on to its right, you hear it in USB.

![Spectrogram, 20 m](fig/fig_spectrogram_20m.png)

More: [40 m](fig/fig_spectrogram_40m.png), [20 m FT8](fig/fig_spectrogram_ft8.png), [17 m](fig/fig_spectrogram_17m.png), [15 m](fig/fig_spectrogram_15m.png).

*How sure:* **measured.**

## 2. Why do they move faster than the dial?

**Answer:** because the receiver also listens at multiples of its oscillator. If you tune by 10 Hz, the 32nd multiple moves by 320 Hz.

![How a birdie is born](fig/birth.png)

**Reasoning.** The QMX mixer is a switch, opened and closed by the LO. A switch does not only respond at the LO frequency, but also at 2, 3, 4 … times that frequency. Inside the radio there are clocks with their own multiples. When a multiple of the LO comes close to a multiple of a clock, the difference is a tone that you can hear.

**Formula:**

    f = ±(p·LO − F)        f    distance of the tone from the LO, in Hz
                           p    1, 2, 3 …: which multiple of the LO
                           F    a multiple of an internal clock, e.g. 4 × 25 MHz

The sign ± means that most birdies appear twice, once on each side of the LO. For USB, the tone you hear is f − 12 000 Hz, because the LO is 12 kHz below the dial.

**Example A, by hand.** The CAT command `PL;` returns the settings of the synthesizer. They give the exact LO:

    PL; returns          N = 64, a = 35, b = 645425, c = 646088
    LO  = 25 MHz·(a + b/c)/N = 14.062099150 MHz
    32 × LO = 449.9871728 MHz,   18 × 25 MHz = 450 MHz
    f = 32·LO − 450 MHz = −12827.2 Hz, and its mirror at +12827.2 Hz
    tone in USB = 12827.2 − 12000 = 827.2 Hz       measured: 827.2 Hz, −79 dBFS

The other one of the pair, at −12827.2 Hz, is stronger (−70 dBFS), but you do not hear it in USB.

**Example B.** 28 × LO lies close to 16 × 25 MHz = 400 MHz:

    PL; returns          N = 64, a = 36, b = 420787, c = 734781
    LO  = 14.286199200 MHz
    f = 28·LO − 400 MHz = +13577.6 Hz
    tone in USB = 13577.6 − 12000 = 1577.6 Hz      measured: 1577.6 Hz, −63 dBFS

Try it without a radio: `python src/explain.py data/samples/bad_firmware.wav` lists the tones of this recording with their formulas.

The dial alone is not accurate enough for this: the firmware's LO differs from "dial − 12 kHz" by up to a few Hz, and the formula multiplies that error by p. For any dial: `python src/birdies.py predict 14298200`.

**Why whole rows of lines?** If 7 × LO is close to 4 × 25 MHz, then 14 × LO is close to 8 × 25 MHz, at twice the distance, and so on. The row becomes narrower as you approach the dial where all of them meet. These dials are the bad spots of chapter 4.

**Who found it.** Anders Helmersson, SM5KAE, [published the formula](https://groups.io/g/QRPLabs/message/151026) in August 2025. Zhenxing Han, N6HAN, [found it independently](https://groups.io/g/QRPLabs/message/161605) in January 2026. Ryuji Suzuki, AB1WX, [explained the reception on LO multiples](https://groups.io/g/QRPLabs/message/161776). All credits: [CREDITS.md](CREDITS.md).

**Test.** 276 lines were predicted for 68 random dials and the list was sealed with a checksum *before* the radio was tuned. All 109 peaks above −105 dBFS lay within 2.5 Hz of the formula. By chance it would have been 1 %.

*How sure:* **measured.**

## 3. Which clocks are responsible?

**Answer:** three main sources (the 25 MHz reference, the audio clocks and the switching supplies) and a weak timer. All are derived from one 25 MHz crystal oscillator. Only the USB tones follow the PC.

![Where the birdies come from](fig/path.png)

| Clock | Frequency | Made by |
|---|---|---|
| Reference | 25 MHz | TCXO |
| Audio master clock (MCLK) | 24.579832 MHz = 25·117/119 | PLL in the CPU |
| ADC and DAC modulator | 6.144958 MHz = MCLK/4 | from MCLK |
| Supply switching | 116.343490 kHz = 168 MHz/1444 | timer in the CPU |
| Timer, purpose unknown (not the backlight) | 58.333 kHz = 168 MHz/2880 | timer in the CPU |

**How they were identified.** 2,900 recordings were searched for lines without assuming any clock, except that the two known 25 MHz families were removed first. Of 975 strong sources 97 % matched one of these clocks. Random frequencies matched in 0.03 % of the cases. The synthesizer's own oscillator, the CPU's internal RC oscillators and the display left no trace of their own.

<a id="which"></a>

### Which birdie is this?

Tune slowly and watch the panadapter. Each source moves in its own way:

![Four kinds of birdies](fig/which.png)

In these pictures the dial runs from bottom to top. The dark stripe in the middle is the noise around the LO ([chapter 7](#7-the-noise-in-the-centre)).

| Picture | What you see when you tune | Source | What helps |
|---|---|---|---|
| **A** | lines on both sides of the LO that run many times faster than the dial | [25 MHz](#src-25mhz) | other LO, suppressor |
| **B** | one line that behaves like a station: it always has the same radio frequency | [supply](#src-supply) | suppressor; the LO does not help |
| **C** | no line, but the noise rises, over some 10 to 20 kHz of dial | [audio clock](#src-audio) | other LO; the suppressor does not help |
| **D** | weak lines that stand still in the panadapter, here 1.5 kHz beside the LO | [fixed tones](#src-fixed) | nothing needed: too weak, and not in the audio passband |

The scattered dots in B and D are 25 MHz birdies too. They run so fast that they jump at every step of 1 kHz. The audio clock also makes lines; they look like those in A.

**One side or both?** If you cannot tune, look for a partner at the same distance on the other side of the LO:

![One side or both](fig/sides.png)

A line with a partner is made in the mixer itself, or enters there while it switches. A line without one came in through the mixer *input*, as a station does. The receiver can tell the two sides apart only for signals from the input.

<a id="src-25mhz"></a>

### 3.1 Harmonics of 25 MHz: up to −62 dBFS
- **Signature:** picture A. The two sides are 3 dB apart in the median; the line moves p times as fast as the dial.
- **Where:** everywhere; strongest at the bad spots of chapter 4.
- **Remedies:** other LO; suppressor; hardware modifications B and C.

<a id="src-audio"></a>

### 3.2 Audio clocks: lines up to −80 dBFS, and noise bands
- **Lines** where p·LO meets a multiple of MCLK, strongest near 14.242 and 14.057 MHz. Weaker ones (up to −88) where 25 MHz mixes with the 6.145 MHz modulator clock.
- **Noise bands:** near the same meeting points the *noise* rises over 30 to 110 kHz: at 21.315 MHz by 8 to 11 dB, 14.242 (+6), 21.080 (+6), 14.058 (+4), 7.241 (+4). This explains 94 % of the changes of the noise floor. Reiner, DL8LRZ, and Roelof Bakker, PA0RDT, reported it; Suzuki tied it to the audio clock. On 10 m, which our radio lacks, Anders Helmersson, SM5KAE, [measured](https://groups.io/g/QRPLabs/message/161842) about +10 dB near 28.104 MHz in CW; the formula gives 28.1039.
- **Where the noise comes from:** mostly from *jitter* of the audio clock, small random errors in the timing of its edges. The noise beside the 6th multiple of MCLK and the noise beside its 18th rise and fall together, as only a common cause can make them. The share is about 60 % close to the multiple and 80 to 95 % from 11 to 25 kHz beside it. The oscillator of the CPU's audio PLL, or its supply, is the **likely** source: right beside the clock line the noise is weaker, as if the PLL corrected it. Mixtures of 25 MHz with the clock make lines, but no noise. A smaller part behaves like a change of strength and is not explained. **[Step-by-step explanation](AUDIO_CLOCK_NOISE.md)**, [tests that would decide it](HANDOFF.md#job7).
- **Remedies:** other LO; the suppressor removes the lines, not the noise; other settings of the audio PLL ([untested](FIRMWARE_PROPOSAL.md#audio-pll)); hardware modifications L, F and [M](HARDWARE.md#mod-m).

Where the noise is expected (orange) and what was measured (blue):

![Expected and measured noise at every dial](fig/jitter_bands.png)

<a id="src-supply"></a>

### 3.3 Switching supplies: about −90 dBFS
- **Signature:** picture B, at fixed radio frequencies: 5.2355, 5.3518, 7.0970, 7.2133, 10.1219 MHz and more.
- **Does another power supply help?** No. On 9 V from a power bank instead of 12 V, the lines keep their frequencies, and single ones change by −8 to +3 dB. They come from the radio's own converters.
- **Remedies:** the LO does not help. A change of the supply frequency by at most 0.5 % would move them out of the window. QRP Labs designed the supply for that; Hans Summers wrote in February 2024 that the code [was not enabled yet](https://groups.io/g/QRPLabs/message/117583), and that avoidance is [on the to-do list](https://groups.io/g/QRPLabs/message/179853). Suppressor; hardware modifications E, J (D only on Rev 1 boards).

<a id="src-fixed"></a>

### 3.4 Fixed tones: −106 dBFS and below
1000 and 2000 Hz from the LO (USB frames, on the PC's clock), 1500 Hz and multiples (audio blocks of the firmware), 13850 Hz (supply against 25 MHz). They do not move with the dial and are weak.

*How sure:* the clocks are **measured**. That lines at 24.58 and 6.145 MHz enter at the mixer is **assumed**.

## 4. Where are the bad spots, and why are the high bands worse?

**Answer:** near simple fractions of 25 MHz. On the higher bands the same disturbance is stronger, because the mixer switches more often.

![Bad dial spots](fig/fig_levels.png)

Each mark is one LO multiple; its height is the strongest line it makes near that dial.

| Band | Worst dials, MHz (strongest line, dBFS) |
|---|---|
| 60 m | 5.3691 (−70), 5.2752 (−72), 5.2539 (−75) |
| 40 m | 7.1549 (−67), 7.2847 (−68), 7.0120 (−71), 7.0953 (−72) |
| 30 m | 10.1310 (−68), 10.1082 (−69) |
| 20 m | 14.2977 (−62), 14.1787 (−66), 14.0120, 14.2165, 14.0745 (−70) |
| 17 m | 18.1370 (−64), 18.1154 (−74) |
| 15 m | 21.4406, 21.0646 (−62), 21.2620 (−66), 21.1658 (−67) |

**Example:** dial 14.2977 MHz has LO = 14.2857 MHz = 25 MHz·4/7. So every 7th multiple of the LO meets a multiple of 25 MHz.

**A bad spot is not one dial for every operator.** At the exact spot the rows collapse onto the LO, 12 kHz away from the audio passband, and you may hear nothing. In a panadapter they spoil the centre. In USB the strong 28th multiple becomes audible about 440 to 530 Hz *beside* the spot, on both sides. That is why example B is 14.2982 and not 14.2977 MHz.

**Why stronger on the high bands?** Compare the same 25 MHz harmonic on different bands:

![Levels rise with frequency](fig/rise.png)

Suppose every switching of the mixer lets a tiny, equal portion of the disturbance through. At ten times the LO there are ten times as many portions per second: 20 dB more. We measured 19 dB. From 60 to 15 m that makes about 11 dB. The number of birdies per window does not rise.

A fixed error in the *timing* of the LO edges would give the same slope. But a timing error alone makes no tone; it needs a signal to act on, and with a dummy load there is none. Even if −40 dBm of the LO leaked into the mixer input, the edges would have to wobble by about 450 ps to make the strongest birdie. So timing alone is unlikely.

**The disturbance itself can be seen.** Close to a bad spot, each LO edge arrives a little later within the 25 MHz cycle than the one before. The receiver then works like a sampling oscilloscope and draws the disturbance in slow motion:

![Slow motion](fig/slow_motion.png)

It rings with a period of about 2.4 ns on 40 m, which is about 400 MHz. That fits the right half of the picture above, where harmonics around 375 to 450 MHz are the strongest on most bands. What resonates there is **open**.

**Another view of the same law.** Helmersson [found](https://groups.io/g/QRPLabs/message/161760) that the strength falls as 1/p and 1/q for LO = 25 MHz·q/p. Our levels fall as p to the power −0.86 and q to −0.96 for p above 60, which is close; below that the 400 MHz peak hides the rule. They also saw odd denominators 6 dB stronger. We see the opposite, even p about 3 dB stronger. The reason is open.

*How sure:* the levels and the slope are **measured**. The explanation by portions per switching is **assumed**; it fits the slope.

## 5. What is it *not*?

Five explanations were tested because they are plausible and were discussed in the group.

### 5.1 Not the fractional dividers of the synthesizer
**Test:** produce the *same* LO with many different divider settings. If the dividers made the birdies, these would change.

![Divider test](fig/divider.png)

They hardly do: 1 to 2 dB, a little less with an output divider N divisible by 4. The exception is an internal oscillator far below its specified 600 MHz: at 557 MHz the birdies are 7 to 14 dB stronger with some dividers. The firmware uses 557 MHz at the top of 15 m, see [FIRMWARE_PROPOSAL.md](FIRMWARE_PROPOSAL.md#output-divider).

**What this does not show:** 25 MHz could still enter *inside* the synthesizer chip, in its output stage. Only its dividers are cleared.

<a id="src-synth"></a>
**Weak sidebands of the dividers do exist.** Pieter-Tjerk de Boer, PA3FWM, [found](https://www.pa3fwm.nl/technotes/tn42b-si5351-analysis.html) that the chip moves its edges in steps of 1/256 of the oscillator period. We confirmed this in the QMX: 77 to 90 dB below the LO. They make weak copies of *strong stations*, not birdies. [STRONG_SIGNALS.md](STRONG_SIGNALS.md) explains when they matter.

### 5.2 Not mainly folding in the ADC
Vojtech Bubnik, OK1IAK, owner of this radio, [suspected](https://groups.io/g/QRPLabs/message/161656) that signals far above 24 kHz fold back in the audio converter (aliasing).

**Test:** a signal that folds near 6.145 MHz has already passed the preamplifier. It would have the same strength across the whole 48 kHz window. A signal that is at audio frequency *before* the preamplifier gets weaker towards the edges.

![Folding test](fig/aliasing.png)

The suspicious lines get weaker towards the edges like all others, so they are not folded, at least not mainly. The comparison with the Elecraft KX2, which has a much steeper filter there, was still useful: a real weak spot exists around 96 kHz, 65 dB down. It matters for strong stations only.

### 5.3 Not a signal from the antenna socket
With the socket shorted, and with it open, the birdies stay. Their levels change by up to about 8 dB, typically in *opposite* directions for short and open. So the antenna's impedance matters, but nothing comes in there.

### 5.4 Not the USB traffic
Twenty CAT queries per second changed nothing. *Rewriting* the synthesizer registers does raise the noise by 8 to 26 dB, so software should send `PL` only when something changes.

### 5.5 Not the power supply or the backlight
On 9 V from a power bank instead of a 12 V switching supply, 120 birdies of the 25 MHz family changed by 0.0 dB in the median. Switching the backlight off changed nothing on them either.

![Supply and backlight](fig/supply_and_backlight.png)

Grey area: normal scatter of weak lines. Only the lines of the radio's own converters react (middle). Details: [REPORT.md](REPORT.md#backlight-and-supply).

*How sure:* **measured.**

## 6. Where do they get in?

| Source | Entry point | Evidence | How sure |
|---|---|---|---|
| Supplies | mixer input | one side only; depends on what is connected to the socket | **measured**; by wire or magnetically: **open** |
| 25 MHz | the mixer, at the moments it switches | both sides about equal, even multiples as strong as odd ones: a signal at the mixer input would be one-sided and favour odd multiples; grows with frequency; changes when the antenna socket is shorted or opened | **assumed**; how it gets there: **open** |
| Audio clocks | mixer or synthesizer | shape across the window | **open** |

![Four suspects](fig/entry.png)

**How much is needed?** The strongest birdie (−62 dBFS) is about 90 fC per LO cycle at the mixer. If 1 to 2 pF couple the mixer's supply into the signal, 50 to 100 mV of noise near 400 MHz on that supply would do. This is an estimate; nobody has measured the supply.

**Tests that would decide it:** modification B (supply of the 25 MHz gate), C (25 MHz line) and G (supply of the mixer), *one at a time*. See [job 2](HANDOFF.md#job2).

## 7. The noise in the centre

**Answer:** the hump of noise around the LO is louder on the higher bands. A whole-number PLL setting does not lower it.

![Noise in the centre](fig/centre_noise.png)

- Half of its power lies within about 165 to 230 Hz of the LO. In normal reception it is 12 kHz away and does no harm. In a panadapter it sits in the middle.
- Whole-number and fractional settings of the *same* LO differ by −1.6 to +2.4 dB, without a pattern.
- **Settings a few Hz beside a whole-number setting** are the ones to avoid: there a dense row of birdies piles up at the LO. The [impression](https://groups.io/g/QRPLabs/message/170950) that whole-number settings are quieter probably comes from leaving such a spot.

*How sure:* **measured,** 130 settings.

## 8. What helps today?

| Remedy | Result | Limits |
|---|---|---|
| **Shift the LO** by up to 1 kHz and undo the shift in software | at 52 bad spots the total birdie power fell from −81 to −102 dBFS (median); none got worse by more than 3 dB | does not move supply lines; near 7.144, 14.285, 21.249 and 21.429 MHz (panadapter centre) 2 to 4 kHz are needed |
| **Subtract the birdies** ([SUPPRESSOR.md](SUPPRESSOR.md)) | each line 48 to 83 dB lower within seconds, down to the noise | not for noise bands; not yet tried with an antenna; a steady carrier within about 0.02 Hz of a birdie is weakened too |
| **By hand:** tune 20 to 50 Hz away and use RIT | often enough, because birdies move p times as fast ([KC7XE](https://groups.io/g/QRPLabs/message/183176)) | trial and error |
| **Hardware** ([HARDWARE.md](HARDWARE.md)) | not built | |

**The better LO at 62 dials,** moved by at most 5 kHz. Orange: the firmware's LO. Blue: the better one. Large gains at the bad spots, little change elsewhere, a few dials slightly worse:

![Better LO at 62 dials](fig/clean_lo.png)

In the picture of chapter 1, the middle column shows the better LO and the right column the suppressor.

**Example A:** the LO 401 Hz higher (`PL48|27|0|1;`, exactly 14.0625 MHz) removes the tone. The strongest line left in the passband is at −116 dBFS instead of −79. With the suppressor at the old LO it is at −125 dBFS.

**Example B:** the LO 485 Hz lower (`PL56|32|0|1;`, 14.285714 MHz) puts the radio exactly on the bad spot, where all lines of the row fall onto the LO, 12 kHz away from the passband. Strongest line left: −122 dBFS instead of −63. With the suppressor at the old LO: −125 dBFS. A low hump of noise stays where the strong birdie was; only its steady tone can be subtracted.

The two remedies complement each other. The LO choice handles noise bands and dense rows, which cannot be subtracted. The suppressor handles supply lines and wide rows, which cannot be avoided.

**A menu setting to try?** *PLL Denom. max.* limits the fraction in the synthesizer; the [manual](https://qrp-labs.com/images/qmx/manuals/operation_1_05_000.pdf) offers it as an experiment against birdies. We did not test it. Our tests suggest little gain: whole-number and fractional settings of the same LO are equally good. What counts is where the LO lands, and a small limit only shifts it by chance.

**Which program?** The clean LO: `python src/birdies.py plan <dial>` prints the `PL` command. The suppressor: C++ code in `src/cpp/`, and in the QMX module of SDRIAK on the branch `qmx-birdie-suppressor`. For the firmware itself: [FIRMWARE_PROPOSAL.md](FIRMWARE_PROPOSAL.md).

## 9. What we do not know

1. **By which path 25 MHz gets in.** Decides which hardware change is worth making.
2. **What makes the audio clock jitter,** and with it the noise bands: most likely the oscillator of the CPU's audio PLL, or its supply.
3. **How much matters on the air.** Band noise hides many birdies: by calculation about 3 lines per 40 m window stay visible at a quiet rural site, about 1 in a residential area. An antenna also changes levels and phases.
4. **Whether other QMX behave the same.** The bad dials follow from the clocks and should be the same for every radio with this frequency plan. The levels may differ.
5. **Strong stations:** mirror image, copies beside a station, overload. Estimates in [STRONG_SIGNALS.md](STRONG_SIGNALS.md).

You can help with each of them: [HANDOFF.md](HANDOFF.md).

<a id="levels"></a>
## Levels: dBFS, dBm and S-units
0 dBFS is the largest signal the audio input can carry. With the dummy load our noise is −136 dBFS in 1 Hz. Sherwood measured the noise of another QMX as −123 dBm in 300 Hz at 14.2 MHz, which is −148 dBm in 1 Hz. So **0 dBFS is roughly −12 dBm**. This is an estimate for 20 m from two different radios, good to several dB.

| dBFS | dBm, roughly | S-meter |
|---|---|---|
| −62 | −74 | S9 |
| −80 | −92 | S6 |
| −90 | −102 | S4 |
| −100 | −112 | S2 to S3 |
| −102 | −114 | the radio's own noise in 2.4 kHz |

<a id="glossary"></a>
## Glossary

| Word | Meaning |
|---|---|
| **ADC** | converts the audio signal to numbers, 48,007 times per second in the QMX |
| **Aliasing, folding** | a signal above half the sampling rate appears at a wrong, lower frequency |
| **CAT** | commands over USB, e.g. `PL;` to read the synthesizer |
| **Comb, row** | several birdies at equal distances |
| **dBFS** | level relative to the largest possible digital value |
| **dBm** | power relative to 1 mW; S9 is −73 dBm |
| **Harmonic, multiple** | 2, 3, 4 … times a frequency |
| **I, Q** | the two outputs of the mixer; together they tell signals above the LO from those below |
| **Image** | weak mirror copy of a signal on the other side of the LO |
| **Jitter** | small random errors in the timing of a clock's edges; they spread noise around every multiple of the clock |
| **LO** | local oscillator: the frequency at which the mixer switches, 12 kHz below the dial |
| **MCLK** | master clock of the audio converters |
| **N** | divider at the synthesizer's output: LO = VCO/N |
| **p** | which multiple of the LO makes the birdie; also how many times faster than the dial it moves |
| **Panadapter** | display of the whole 48 kHz around the LO |
| **PLL** | circuit that multiplies the 25 MHz reference to the VCO frequency |
| **TCXO** | temperature-compensated crystal oscillator, here 25 MHz |
| **VCO** | the synthesizer's internal oscillator, 557 to 920 MHz in the QMX |
