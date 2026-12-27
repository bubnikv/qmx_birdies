# Phase-coherent birdie suppressor for the QMX

Code: `src/cpp/BirdieSuppressor.h`, `src/cpp/BirdieSuppressor.cpp`, `src/cpp/PllSetting.h` (C++17, no dependencies). Tests: `src/cpp/tests.cpp`. File tool: `src/cpp/run_file.cpp`. Build: `src/cpp/build.bat`.

## In short
1. The frequency of every birdie can be **calculated**. Only its strength and phase are unknown.
2. The suppressor learns these two within a quarter of a second, builds an exact copy and subtracts it.
3. Birdies become 48 to 83 dB weaker. Stations and noise beside them stay as they are.
4. It cannot remove noise bands, and it weakens a steady carrier that sits *exactly* on a birdie.

*Tested with a dummy load only, not yet with an antenna.*

## How it works, step by step

**1. Make a copy and subtract it.** A birdie is a steady tone. Whoever knows its frequency, strength and phase can build the same tone and take it away.

![Subtracting a birdie](fig/sup_idea.png)

- **Frequency:** calculated from the synthesizer registers, never searched for or tracked. All clocks of the radio come from one 25 MHz TCXO, so this is exact.
- **Strength and phase:** learned anew after every tuning step. They depend on the radio, the band and the antenna. No table measured on a particular radio is needed.

**2. Why not a notch filter?** A notch cuts out everything near the birdie. The subtraction takes away one tone only:

![Notch filter and subtraction](fig/sup_notch.png)

**3. How fast does it learn?** This is a recording from the radio, without and with the suppressor:

![The first second](fig/sup_start.png)

In a receiver program it first waits another 0.2 s, because the audio lags behind the tuning. The stripe in the middle is noise around the LO. It is not a birdie and remains.

**4. Can it damage a station?** Only one with a steady carrier that stays within a few hundredths of a hertz of a birdie. Then nothing distinguishes the two:

![A carrier beside a birdie](fig/sup_near.png)

At 0.1 Hz distance the loss is only 0.1 dB. Speech and Morse code are not steady tones, but a *strong* station on top of a birdie can mislead the learning; see [what it cannot do](#what-it-cannot-do).

The rest of this document is for programmers.

## Input

- IQ samples, I = left, Q = right, as they come from USB. True rate 25 MHz·117/(17·28·128) = 48007.484 Hz.
- `PL;` over CAT gives N, a, b, c. The exact LO is 25 MHz·(a + b/c)/N. The dial minus 12 kHz is not good enough: the firmware rounds by up to about 4 Hz, and the error is multiplied by the LO harmonic.

## Which frequencies

For each LO harmonic p and clock F, d = p·LO − round(p·LO/F)·F. If 250 Hz < |d| < 23 kHz, there are lines at +d and −d.

| Clock F | p | Origin |
|---|---|---|
| 25 MHz | 1…160 | TCXO harmonics |
| 24.579832 MHz | 1…40 | I2S master clock of the audio converters |
| 116.3435 kHz | 1, 3, 5, 7, 9, 11 | switching supply; enters at the mixer input, which responds to odd LO harmonics |

Lines closer than 1.5 Hz to one already listed are left out. DC is tracked as an extra line so that it does not disturb the others, but it is not subtracted. A typical dial has about 7 to 25 lines, at most 160.

## Tuning

1. **Settle.** After a retune, 0.2 s pass unchanged: the audio lags the CAT answer by about 0.13 s.
2. **Acquire, 0.256 s.** Samples still pass unchanged. All lines are fitted together by Hann-weighted least squares, so that lines a few Hz apart do not disturb each other. The remainder gives the noise.
3. **Track.** For every block of 1024 samples (21 ms) and every line:
   - e = input − sum of all lines; c = mean of e·exp(−j2πft);
   - a ← a + g·c, with g = block length · max(2/t, 1/T), t = time since the start.

   This is an average since the start that favours recent samples, until the averaging time T takes over. A plain average (1/t) was tried first: when some audio from before the retune got into step 2, suppression stayed at 25–40 dB for seconds. With 2/t such an error fades as 1/t².
4. **Protection.** One step is limited to 4 sigma of the noise plus half the present amplitude, so a strong signal passing over a line cannot throw it off.
5. **Gate.** A line is subtracted only while its amplitude exceeds 4 sigma of its own estimation error (2.8 sigma to keep it). A birdie that is not there costs nothing.

## The averaging time T

It decides what happens to a real carrier that sits on a birdie. Measured by adding a carrier to recordings:

| Carrier's distance from the birdie | T = 10 s | T = 30 s |
|---|---|---|
| exactly on it | loses 29–34 dB | loses 8–9 dB (within the 90 s test) |
| 0.01 Hz | −5.6 dB | −1.5 dB |
| 0.1 Hz | −0.1 dB | none |
| 1 Hz | none | none |

A carrier staying exactly on a birdie for much longer than T is removed whatever T is: nothing distinguishes the two. The default is 10 s.

## Results

Dummy load, live radio recordings of 90 s, worst comb of each band, T = 10 s. "Residual" is the power of the birdies after suppression against before.

| Band | first second | 3–6 s | 60–85 s | CPU, one core |
|---|---|---|---|---|
| 40 m | −75 dB | −77 dB | −66 dB | 0.18 % |
| 20 m | −78 dB | −73 dB | −65 dB | 0.18 % |
| 15 m | −80 dB | −83 dB | −75 dB | 0.30 % |

These residuals are at the level of the noise. The longest call normally takes 0.1 to 0.5 ms (the least-squares fit), against 10.7 ms of audio in a 512-sample block. With the 1/t average C++ matched the Python reference within 2.5 dB (15 m first second: C++ 23 dB better, its gate opens in time); the table is with 2/t.

Right after a band change the birdies are already stable: 40 m within 0.1 dB and 0.3° after 0.1 s; 20 m creeps by 0.5 dB and 1.5° over about 4 s, which limits suppression there to 44–49 dB in the first seconds.

**Speed.** The two inner loops work on 16 samples at a time, four floats per instruction, with SSE2 on x86 and NEON on ARM; other CPUs use plain C++ (define `QMX_SUPPRESSOR_NO_SIMD` to force it). The rotations of each line are prepared once per retune, so a block needs only one sine and cosine per line and loop. That is 4 to 5 times faster than the first version, with the same output (difference −185 dBFS). AVX2 would gain only another 20 %. NEON is compiled for 32 and 64 bit ARM but has not been run.

## Using it in a program

What a receiver program needs around the suppressor. This is how the QMX module of [SDRIAK](https://github.com/bubnikv/sdriak/tree/qmx-birdie-suppressor/source_modules/qmx_source) does it:

- **Ask `PL;` after every change** of frequency, mode or RIT, and regularly in between. Until the answer arrives the LO is unknown: pass the audio unchanged.
- **Send `PL` only when the setting changes.** Rewriting it all the time raises the noise by 8 to 26 dB.
- **Off while transmitting.**
- **Threads:** the audio thread does the work; the CAT thread hands over the registers through a mailbox, so the audio never waits.

**Shifting the LO as well** (not built into SDRIAK yet):

- Move only when the present LO is predicted to be bad. In 328 tests, 40 of 52 bad centres improved by more than 3 dB and none got worse by that much; of 276 good ones, 26 got worse.
- **Which LO:** calculate the birdie power for every dial within the limit, in 10 Hz steps (`cost()` in `src/gridopt.py`). Take the lowest; among those within 1 dB of it, the smallest shift.
- **When to stay:** keep the present LO while it is within the limit and within 3 dB of the best one. Otherwise the radio would jump back and forth.
- Keep the station at the same displayed frequency, and do not retune while the user drags the dial: each retune interrupts the audio.
- Do not shift when the radio's own VFO is used to transmit or was turned by hand.
- Offer a larger move to a clean LO (`birdies.py plan`) only if it is predicted to gain more than 3 dB: of 62 dials 41 improved, 18 stayed equal, 3 got worse.
- `PL` is accepted only within about 500 Hz of the dial's own LO. Tune the dial first.
- **Trap:** after `PL` with another output divider N, normal tuning in the same band keeps that N, and the radio sits on a wrong LO while `PL;` reports the expected one. Send `PL` with the original N first, or change band.
- Check the transmit frequency into a dummy load before offering this for transceive use. We never transmitted.
- Supply lines stay at fixed radio frequencies, so a fixed marker on the waterfall suits them.

**Earlier version.** A first canceller used a table of amplitudes measured on one radio. It reached 18 to 34 dB from the table alone and 48 to 60 dB with self-correction. The table depended on the antenna and the individual radio, so it was replaced by the present one.

## What it cannot do

- **Noise bands**, where a multiple of the LO meets a multiple of the audio clock: shift the LO instead.
- **Dense combs near the LO** (lines a few Hz apart): shift the LO.
- **Unlisted lines.** Weak lines of other origin remain, mostly below −110 dBFS.
- **Strong stations on top of a birdie** can mislead the tuning, according to a simulation. Remedy planned: [SUPPRESSOR_PLAN.md](SUPPRESSOR_PLAN.md).
- **Real antenna: not measured yet.** All results are with a dummy load.
