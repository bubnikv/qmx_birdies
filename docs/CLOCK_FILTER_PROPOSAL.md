# Cleaner clock supply for the QMX: proposal

Building instructions for modifications A, B and C of [HARDWARE.md](HARDWARE.md). How to measure and report: [job 2](HANDOFF.md#job2).

**Status: untested idea.** Nothing has been built. It is based on birdie measurements of one QMX, a third-party schematic (G4GIR, QMX Rev 1, version 1b) and a calculation. The 25 MHz circuit is the same in the official [Rev 5](https://qrp-labs.com/images/qmx/manuals/schematics_rev5.pdf) schematic. Your board may still differ: check every connection with a meter first.

## Why
The strongest birdies are harmonics of the 25 MHz clock, mostly near 375 to 450 MHz. How they reach the mixer is [not proven](BIRDIES.md#6-where-do-they-get-in). The schematic offers a plausible way in:

![Present circuit](fig/clock_now.png)

1. **Shared supply.** The gate IC202 switches at 25 MHz and draws a current spike at each edge. It hangs on the same node as both synthesizer supply pins. VDDO feeds the LO output drivers, so noise there can reach the mixer with the LO.
2. **Capacitors do little at 400 MHz.** Above roughly 20 MHz a 0.1 uF capacitor acts as a small inductor. Another capacitor alone will not separate the two chips; it takes something in series.
3. **Fast 3.3 V edges on the clock line.** One gate drives the synthesizer and the CPU, without a series resistor. The genuine Si5351A allows at most 1.3 V on XA. I found no datasheet for the MS5351M clone, so its limit is unknown.
4. **The present filter resonates.** L201 (47 uH) with 2 x 0.1 uF peaks near 52 kHz, by up to about 24 dB if the coil has 1 ohm. It amplifies the 58 kHz timer frequency by about 11 dB and lowers the 116 kHz supply PWM by only 12 dB.

## Proposal
![Proposed circuit](fig/clock_proposed.png)

| Step | Parts | Purpose | Difficulty |
|---|---|---|---|
| **A** | C1: 22 uF, 10 V tantalum, ESR about 1 ohm, across C201 or C202 | stop the resonance, lower supply noise | easy, no pin lifted |
| **B** | C2: 0.1 uF X7R directly between IC202 pins 5 and 3, and in series with the supply either **B1**: one 33 ohm resistor, or **B2**: ferrite 600 ohm at 100 MHz, 0603 (e.g. BLM18AG601SN1) + 10 ohm | keep the gate's current spikes off the synthesizer supply | one SOT-23 pin lifted |
| **C** | R2: 47 ohm, later 100 ohm, in the gate output | slow the clock edges, weaken their UHF harmonics | one SOT-23 pin lifted |

- **Two variants of step B.** B1, drawn in the pictures, is one part and cannot resonate. B2 filters more by calculation, but coupling through ground may limit both to about the same result. Start with B1; try B2 if B1 helps.

| Between supply and IC202 pin 5, with C2 at the pin | Gate noise at the synthesizer at 400 MHz, calculated | Remark |
|---|---|---|
| 22 ohm | 23 dB lower | 66 mV lost |
| **B1:** 33 ohm | 26 dB lower | 100 mV lost |
| **B2:** ferrite 600 ohm at 100 MHz + 10 ohm | 47 dB lower | two parts, 30 mV lost; the 10 ohm damps the resonance |
| Ferrite 600 ohm alone | 47 dB lower | resonates with C2, 19 dB high. A ferrite with about 10 ohm DC resistance would not, but ordinary ones have far less |
| Ferrite, 0.1 uF to ground, 10 ohm | about 60 dB lower | four parts; more than the wiring around it can deliver |

- **C1 needs its ESR.** With a ceramic capacitor, put 1 ohm in series. Observe the tantalum's polarity.
- **R2 stays within the CPU's limits.** With an assumed 20 pF load, 100 ohm gives edges of about 5.5 ns; the STM32 allows 10 ns.

Pin-level view for steps B and C:

![IC202 modification](fig/ic202_mod.png)

## What the calculation predicts
![Calculated response](fig/filter_response.png)

| Path | Change |
|---|---|
| Supply noise at 58 kHz (step A) | +11 dB becomes -25 dB |
| Supply noise at 116 kHz (step A) | -12 dB becomes -31 dB |
| Gate current noise at 400 MHz (step B) | 26 dB lower with B1, 47 dB with B2 |
| Clock edge content at 400 MHz (step C) | 7 dB lower with 47 ohm, 12 dB with 100 ohm |

**These are not birdie predictions.** Part parasitics are assumed (0.8 nH per capacitor, 2 nH wiring, 1 ohm coil, 20 pF load). Coupling through ground, inside the chips and through the air is left out and will limit the result. If the shared supply is not the main path, step B will change little.

## Order of work
1. Measure the unchanged radio **twice**, switching it off and on in between and warming up 15 minutes each time:
   `python src/qmx_birdie_check.py --out before1.json`, then `--out before2.json`
2. Do **one** step, inspect it under magnification, check for shorts and measure VDD on both sides of the new parts.
3. Power up from a current-limited supply. Check that it starts, USB connects and it receives on all bands.
4. Warm up and measure: `--out stepB.json`, then
   `python src/compare_checks.py before1.json before2.json stepB.json`
5. Suggested order: **B, C (47 ohm), C (100 ohm), A.** B tests the main suspicion first.

| Result | Meaning |
|---|---|
| B lowers the birdies clearly more than the before1/before2 scatter | shared supply confirmed as a main path |
| B does little, C helps | the clock line itself is the path |
| Neither helps | the supply of the mixer (try G), ground, or inside the synthesizer |
| Noise near the centre rises after C | edges too slow; go back to 47 ohm or remove R2 |

Step A should not lower the 25 MHz birdies. Look for smaller 58 and 116 kHz sidebands instead.

## If B and C are not enough
- **Separate VDD and VDDO of IC204.** A bead and a 0.1 uF capacitor for each pin. It means lifting 0.5 mm pitch pins or cutting tracks, so it is better suited to a new board revision. Both must still power up together.
- **Lower the XA drive.** 680 ohm in series and 330 ohm to ground give about 1.1 V from 3.3 V, only in the branch to IC204; the CPU needs the full level. Follow with 10 nF in series. The clone must be shown to lock with this on all bands.
- **Filter the mixer supply.** IC403 shares the 5 V rail with IC402 and both op-amps. Lift pin 16, feed it through 10 ohm, and add 0.1 uF plus 10 uF to ground. This is modification G in [HARDWARE.md](HARDWARE.md). It ranks next to B: try it early, but not at the same time.

I would not start with series resistors in CLK0 and CLK1: slower LO edges make the mixer more sensitive to noise.

## Expected limits
- **Supply lines** at fixed radio frequencies (e.g. 7.097 MHz) enter at the mixer input. These changes should not remove them.
- **I2S clock birdies** have their own path.
- Even 10 dB lower birdies leave the strongest near -72 dBFS, so shifting the centre and the software canceller stay useful. The suppressor adapts to the change by itself.

## Safety
- Remove power **and USB** before soldering. Use ESD protection. Lifting pins can break them, and changes may affect the warranty.
- The synthesizer also generates the transmit signal. After any change, check frequency and output into a dummy load before using an antenna.
- Every step can be undone by soldering the pin back.

## Files and sources
`clockfilter.py` (calculation), `clockfig.py` (drawings), `compare_checks.py` (before/after), `REPORT.md` (measurements). QMX Rev 1 schematic, G4GIR, 17 February 2025; Si5351A/B/C data sheet; STM32F446 data sheet; [BLM18AG601SN1 listing](https://www.digikey.com.br/en/products/detail/murata-electronics/BLM18AG601SN1D/584225).
