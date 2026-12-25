# QMX birdie handling in SDR++: design proposal

**Partly superseded:** the table-based canceller described here was replaced by the one in `SUPPRESSOR.md`, which needs no table.

Status: proposal only. Nothing in the SDR++ repository has been changed.
Numbers come from one QMX (firmware 1_04_007, 60 to 15m) on a dummy load; see `REPORT.md`.

## What the user gets
1. **Markers**: known birdies shown on the waterfall, labelled by source.
2. **Canceller**: the 25 MHz birdies subtracted from the IQ stream before anything else sees it.
3. **Quiet centre**: the panadapter centre is shifted by up to a set limit (default 2 kHz) to the quietest setting. No fixed grid. Ordinary tuning, so it is the simplest and safest part.
4. **Clean LO**: an optional button for a larger move with exact `PL` registers.

## Needed first: know the real LO
The module assumes `centre = rig - 12000` (`FreqModeSync::qmxRigToIqOffset`). The real LO is up to about 4 Hz lower or 2 Hz higher.
A birdie moves p times the LO error (p up to 100 and more), so prediction needs the PLL registers.

- `CatPoller::pollLoop`: send `PL;` after every queued command that changes frequency, mode or RIT, and with the 1 s poll. Count its reply in `expectedReplies`.
- `QmxCatStatusParser`: parse `PL<freq>|<N>|<a>|<b>|<c>;`; add the registers and a `QmxStatusFlag::Pll` to `QmxStatus`.
- `LO = 25 MHz * (a + b/c) / N`, in double.
- Treat the LO as unknown from sending a tune until its `PL;` reply. Audio lags a retune by 75 to 80 ms, so reset the canceller and pass audio through unchanged for about 130 ms.
- I found no `PL` handling in the checked-out branch or in the other branches I searched (the first 20 refs).

## True sample rate
48007.484 Hz (25e6 * 117 / (17 * 7 * 512)), not 48000. Use it inside the canceller and for marker positions.
Changing `sampleRate` for the whole application is a separate decision: 156 ppm is 1.9 Hz at the 12 kHz dial position.

## Canceller
Place it in `QMXSourceModule::sampleHandler`, between the copy and `stream.swap`; bypass during transmit.

Per comb (p0, q0) with a line in the window, D = p0*LO - q0*25 MHz:

    z(t) = sum_k  P_k e^{jk(th + wt)}  +  conj(M_k e^{jk(th + wt)}),   w = 2 pi D / fs

- P_k, M_k: polynomials in k*D from `data/line_amplitude_phase_<band>.json`, valid only for the matching output divider N.
- th: one phase per comb, estimated from all its lines after each retune.
- Slow correction of each P_k, M_k, limited to 25 % of its table value, frozen when a strong signal appears near the line.
- Skip lines with |D| < 250 Hz and combs below about -105 dBFS.

Cost: one complex oscillator per line. Typically 0 to 2 combs of up to 48 lines at 48 kS/s: negligible on a PC, fine on Android.
Threading: `sampleHandler` runs on the audio thread, `PL;` arrives on the CAT thread. Pass a small immutable struct through a mailbox like `CatStatusMailbox`; no locks on the audio thread.

Measured on recordings (medians): table only 18 to 34 dB depending on band and dial (mostly table interpolation error, not drift); with self-correction 48 to 60 dB.
**Trade-off:** a constant carrier of equal strength exactly on a birdie loses 1 to 6 dB (median by band; occasionally 14 dB) with self-correction, against 0 to 5 dB with the table only. Offer a "gentle" setting without it.

**The table depends on the antenna.** A short instead of 50 ohm changed birdie phases by up to 60 deg and levels by up to 8 dB, and on 17m and 15m phases also change over hours. So: use the table only as a starting point, learn one complex gain per band and side, then self-correct per line. Relearn after a band or antenna change. Self-correction with a changed load has not been tested.

## Quiet centre (shift with a maximum offset)
**Measured with moves of up to 1 kHz, 328 random centres:** of 52 with total birdie power above -90 dBFS, 40 improved by more than 3 dB and none got worse by that much. Of the 276 quieter ones, 26 got worse by more than 3 dB. So shift only when the present centre is predicted to be bad.

- When the user sets a centre, compute the predicted birdie power for every dial within the limit (10 Hz steps, `cost()` in `gridopt.py`) and take the lowest; among settings within 1 dB prefer the smallest shift.
- Shift the displayed centre and keep the user's VFO at the same absolute frequency, so the listened signal does not move.
- Hysteresis: keep the current dial while it is within the limit of the wanted centre and within 3 dB of the best. Retune only when the user stops dragging, because each retune interrupts the audio.
- Do not snap when the rig's own VFO is used to transmit or was turned by hand.
- The birdie levels come from one radio. Birdie frequencies are common to the design, so other radios should benefit, but this is untested.

## Clean LO
- Choose LO = 25 MHz * A/D with D = N*c <= about 940; one exists within about 5.3 kHz. Algorithm: `birdies.py plan`.
- Tune the dial first, then send `PL<N>|<a>|<b>|<c>;`. It must be within 500 Hz of the dial's own LO.
- **Before the next normal tune, send `PL` with the original N again, or change band.** Otherwise the radio stays on LO = VCO/N_old while `PL;` reports the expected value.
- Show the true LO as the centre frequency, so signals stay at their correct frequency.
- Check transmit frequency on air into a dummy load before offering this for transceive use. I never transmitted.
- Offer it only when the planner predicts a gain above 3 dB. In the test 41 of 62 dials improved, 18 were equal, 3 got worse.

## Markers
`f = +-(p*LO - F)`. Families: 25 MHz multiples (both sides), 116.343490 kHz supply multiples (one side, odd p only), I2S master clock, and 25 MHz harmonics mixed with 6.144958 MHz. Send `PL` only when the setting changes: rewriting it repeatedly raises the noise by 8 to 26 dB.
Supply lines stay at a fixed RF frequency, so they suit a fixed marker or notch.

## Calibration
The table is for one radio. Other units need their own: about 80 combs * 18 offsets took 15 minutes with `curves.py` on a dummy load.
Frequencies need no calibration, so markers and clean LO work on any QMX with the same clock plan.

## Suggested order
1. `PL;` parsing with unit tests in `tests/cat_status_tests.cpp`. 2. Markers. 3. Canceller with the table, tested by replaying recordings. 4. Self-correction. 5. Clean LO. The quiet centre can come right after step 1.
