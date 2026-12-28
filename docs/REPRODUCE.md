# Repeat the QMX birdie measurements

Two ways: **A** a five-minute check with one script, **B** the full study with Claude Code. Single open jobs, including hardware changes: [HANDOFF.md](HANDOFF.md). Only the noise bands, with a double click and no typing of commands: [NOISE_CHECK.md](NOISE_CHECK.md).

## Before you start
- QRP Labs QMX or QMX+ with firmware that answers the CAT command `PL;` (tested: 1_04_007). Other versions may use other dividers; the script reads them from the radio.
- A 50 ohm dummy load on the antenna socket. With an antenna, stations will be mistaken for birdies.
- USB cable, a computer with Python 3.10 or newer. Tested on Windows 11 only.
- Close every program that uses the radio (SDR++, WSJT-X, terminals). Let the radio warm up for 15 minutes.
- Everything is receive only. Keep the dummy load connected anyway.

## A. Quick check
Only `qmx_birdie_check.py` is needed.

    pip install numpy pyserial sounddevice
    python src/qmx_birdie_check.py --simulate         # must say CONFIRMED
    python src/qmx_birdie_check.py --simulate-null    # must say NOT CONFIRMED
    python src/qmx_birdie_check.py                    # the radio, about 5 minutes

If the port is not found: `--port COM6` (Windows) or `--port /dev/ttyACM0` (Linux). For a low-band radio: `--bands 80m,60m,40m,30m,20m`.

| Result line | Confirms | Reference radio |
|---|---|---|
| 1. 25 MHz law | birdies sit at p*LO - q*25 MHz; control positions stay empty | 120 of 120 seen, 3 of 360 controls (live, 6 bands) |
| 2. sample rate | true rate is not 48000 | 48007.48 Hz |
| 3. supply PWM | supply harmonics, on one side only | 168 MHz / 1444; 51 of 74 seen, 7 of 74 on the wrong side |
| 4. small retuning | moves of up to 1 kHz lower the birdie power | 28 dB median at the bad spots |

Please report `qmx_birdie_result.json` and the radio's version as an [issue](https://github.com/bubnikv/qmx_birdies/issues/new/choose). It holds no serial number, call sign or computer name. "NOT CONFIRMED" is as useful as "CONFIRMED".

## B. Full study with Claude Code
Copy `src/`, `docs/REPRODUCE.md` and `requirements.txt` to an empty folder, without `data/`, so your results stay independent. Start `claude` there and give it these prompts one at a time. Wait for each to finish.

**1. Safety and set-up**
> A QRP Labs QMX is connected by USB, with a 50 ohm dummy load on its antenna socket. Read docs/REPRODUCE.md and src/qmx.py. Run the scripts from the top folder. Work receive only: never send TX, TQ1, KD, KY or TA. Set the right COM port in src/qmx.py. Install requirements.txt. Record FA, FB, FR, MD, Q9 and VN now and restore them at the end of every run. Then run src/qmx_birdie_check.py, first both simulations, then the radio.

**2. Check the setting before the data**
> For ten dials per band, tune, read PL; back and compare 25 MHz*(a+b/c)/N with dial minus 12 kHz. Report N per band and the largest difference. Update NDIV in birdies.py if N differs. Then test the divider trap: send PL with another N, tune normally, and use a supply harmonic (qmx.rf_check) to see whether the real LO matches PL;.

**3. Band sweeps** (about 15 minutes)
> Run collect.py, then residual.py and catalog.py for every band. Report which share of the peaks the model explains, and the chance coverage.

**4. Slow sweep** (about 1 hour)
> Run longsweep.py detached so that it survives this session. Do not open the serial port meanwhile. Afterwards confirm zero register mismatches and zero audio dropouts, and discard anything else.

**5. Blind clock search**
> Run blind.py for each band, then identify3.py. List the sources that match no clock. Do not add a clock to the list unless the shifted-frequency control stays below 1 %.

**6. Amplitude and phase** (about 20 minutes of recording)
> Run curves.py, then "phasors.py build" with all bands, then longtest.py and adapt.py. Report the subtraction depth on recordings that were not used for the fit.

**7. Retuning grid**
> Run gridopt.py grid, then gridopt.py check, for every band, then grid_live.py. Compare the measured birdie power at grid dials with random centres.

**8. Report**
> Write a report with my radio's version and firmware. Compare every number with REPORT.md, list disagreements first, and separate what was measured from what was inferred.

### Rules that prevented wrong results
- One program at a time on the radio.
- Read the PLL registers after every setting; drop data whose LO is uncertain.
- Discard at least 130 ms of audio after a retune.
- On Windows use the WDM-KS sound device; other paths may resample.
- After a `PL` command with another output divider N, a normal tune within the band keeps the old N, and `PL;` then reports a wrong LO. Set N back explicitly (`qmx.py` does) and read it back.
- Firmware 1_04_007 silently ignores `PL` when it would move the LO more than about 500 Hz from the dial's own LO. Tune the dial next to the target first.
- Programs that stream IQ may leave the radio in IQ mode off when they stop (SDRIAK's libqmx sends `Q90;`). Check `Q9` before and after, and restore the state the radio had.
- Every hit rate needs a control at shifted frequencies.
- Test a model only on recordings it was not fitted to.

### What may differ on another radio
Birdie frequencies should agree if firmware and clocks are the same. Amplitudes and phases will differ, so phases and amplitudes measured here cannot be reused. The present suppressor learns them by itself.
