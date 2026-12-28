# Data

Results from one QMX, firmware 1_04_007, 50 Ω dummy load unless the name says otherwise. Bands: 60, 40, 30, 20, 17, 15 m. LO = dial − 12 kHz. Levels in dBFS: 0 dBFS is the largest signal the audio input can carry.

## `birdie_levels_<band>.csv`: all birdies found

The main result. One row per birdie family member, strongest first. Use it to see which dial frequencies are bad and why. `src/birdies.py` and the chart `docs/fig/fig_levels.png` read it.

| Column | Meaning |
|---|---|
| `family` | cause: **T** 25 MHz reference, **M** audio master clock, **A** 25 MHz mixed with the audio modulator clock, **S** supply converter, **U** 58.333 kHz timer, **L** audio sample clock |
| `p` | LO harmonic; the birdie moves p Hz per Hz of tuning |
| `i`, `j` | multiples of the clocks: T = i·25 MHz; A = i·25 MHz + j·6.144958 MHz; M = j·24.579832 MHz; S = j·116.34349 kHz; U = j·58.333 kHz; L = j·48.007 kHz |
| `LO_zero_MHz` | LO at which it falls on the centre; add 0.012 for the dial. Around this point it is inside the received window |
| `hits`, `lines` | seen in this many of so many places where it was predicted and clear of others |
| `max_dBFS`, `median_dBFS` | strongest and typical level |

*Example:* `T,28,16,0,14.285714,…,-61.7`: 28 × LO meets 16 × 25 MHz at dial 14.297714 MHz, up to −61.7 dBFS.

## `quiet_dials_<band>.csv`: where to put the panadapter

For any centre in the band there is a row within 1 kHz whose predicted birdie power is within 1 dB of the best available there. Made by `src/gridopt.py`; `python src/gridopt.py pick 14285000` looks one up.

| Column | Meaning |
|---|---|
| `centre_Hz`, `dial_Hz` | panadapter centre (LO) and the dial to set |
| `pred_total_dBFS`, `pred_strongest_dBFS` | predicted power of all birdies in the window, and of the strongest |

## `check_*.json`, `supply_lines_*.json`: reference for other radios and modifications

Results of `src/qmx_birdie_check.py`, with a dummy load and with the antenna connector shorted. Compare your own run, or before and after a modification:
`python src/compare_checks.py data/check_dummy_load.json mine.json`

In each band: `lines` = [LO harmonic, audio frequency Hz, level at +f, level at −f]; `supply` = [harmonic of 116.343 kHz, MHz, dBFS, dB above noise]; `tested`/`seen` = predicted birdies looked for and found, `control_*` the same at positions where none should be. The `supply_lines_*` files hold only the supply lines, for an open connector and a dummy load.

## `blind_test_predictions.json`: evidence

Birdies predicted for 68 random dials before the radio was tuned there. SHA-256 begins `4f8e6cf3514370a1`. `table` = [level, audio frequency, family, p, i, j]. Result in `docs/REPORT.md`, *Blind exam*.

## `pll_settings_log.csv`: evidence

Every synthesizer setting sent to the radio during the measurements and what it reported back. `command` is `tune` (dial frequency) or `PL` (registers). LO = 25 MHz·(a + b/c)/N. `src/qmx.py` appends to it.

## `line_amplitude_phase_<band>.json`: this radio only

Amplitude and phase of the 25 MHz birdies, as polynomials over the audio frequency divided by 20 kHz. Research data: they depend on the radio and the antenna. The suppressor does not need them.

## Tables of 26 December 2026
Made by `src/experiments/export.py` from recordings; figures by `src/figures.py`. LO in Hz, levels in dBFS, N = output divider of the synthesizer.

| File | One row is | Used for |
|---|---|---|
| `vco_scan.csv` | one dial with one divider: total power, strongest line, number of lines, power by harmonic range, noise | [which divider?](../docs/FIRMWARE_PROPOSAL.md#output-divider) |
| `divider_test.csv` | the same LO made with another divider | [not the dividers](../docs/BIRDIES.md#5-what-is-it-not) |
| `image_test.csv` | one supply line and its mirror image | [mirror image](../docs/STRONG_SIGNALS.md#the-mirror-image-measured) |
| `image_sweep.csv` | one pass of the radio's built-in image sweep on one band, read from its screen | [mirror image](../docs/STRONG_SIGNALS.md#the-mirror-image-measured) |
| `centre_noise.csv` | noise density at 3 Hz to 1 kHz from the LO, power within 3 kHz. `setting`: `int` whole-number PLL, `frac` same LO with a fractional PLL, `off` 300 Hz beside, `near` 1.7 Hz beside, `typ` ordinary dials | [noise in the centre](../docs/BIRDIES.md#7-the-noise-in-the-centre) |
| `slow_motion.csv` | I and Q against the time between LO edge and 25 MHz edge | [the disturbance itself](../docs/BIRDIES.md#4-where-are-the-bad-spots-and-why-are-the-high-bands-worse) |
| `warmup_and_stability.csv` | one comb in one recording, compared with the last one | [warm-up](../docs/REPORT.md#cold-start-and-stability) |
| `supply_and_backlight.csv` | one line in five states: 12 V twice, backlight off, 9 V power bank, 12 V again | [backlight and supply](../docs/REPORT.md#backlight-and-supply) |

## Noise of the audio clock, 27 December 2026
Explained in [AUDIO_CLOCK_NOISE.md](../docs/AUDIO_CLOCK_NOISE.md), discussed in [REPORT.md](../docs/REPORT.md#noise-bands-the-clock-itself). `harmonic` = which multiple of 24.579832 MHz.

| File | One row is | Columns that need a word |
|---|---|---|
| `clock_noise_relation.csv` | one test at one distance from the clock multiple, made by `clock_noise.py eval` | `test`: `mirrored` = both sides of one multiple, `with harmonic 18` = same side of two multiples. `relation_real`, `relation_imag`: 0 = independent, 1 = identical. `share_of_extra_noise`: part explained by jitter, 1 = all. `control_relation`: the same at a wrong place, should be near 0 |
| `clock_noise_shape.csv` | extra noise at one distance from the clock multiple, made by `clock_noise.py shape` | `VCO_noise_…`: noise of the PLL's oscillator, at 172 MHz, that would explain this row |
| `clock_noise_bands.csv` | one dial | `measured_dB`, `expected_dB`: noise above a quiet dial, median over the window. `pass` 0 was used to fit the calculation, 1 is the test |
| `clock_noise_dip.csv` | extra noise at one distance from a clock multiple, close in, corrected for the receiver's fall-off towards the window's edges | 1 = as strong as the noise of a quiet dial; two independent passes |
| `clock_noise_dense.csv` | one dial near the centre of a noise hill, 28 December 2026, made by `dense_dial.py` | `from_centre_kHz`: distance from the calculated centre. `measured_dB`: noise in the strip heard in USB, above the quiet floor of the band. `expected_dB`: calculation fitted to the recordings of 27 December |
| `clock_noise_lopsided.csv` | noise at one distance above (+) or below (-) a clock multiple, 28 December 2026, made by `lopsided.py` | `extra_noise`: 1 = as strong as the noise of a quiet dial, receiver's fall-off removed. `half_of_window`: received above or below the LO |
| `clock_lines.csv` | one weak line beside a clock multiple, measured at two dials, made by `clock_lines.py eval` | `clearly_seen`: at both dials more than 11 dB over the noise and within 0.35 Hz. `timing_shift_ps_peak`: only valid if the line is a pure timing error |

`check_supply_9v.json` and `check_supply_12v.json` are the results of `src/qmx_birdie_check.py` on the two supplies.

## `samples/`: recordings to try without a radio
24 bit WAV, left = I, right = Q, true rate 48007.484 Hz (the header says 48000), dummy load. `index.csv` holds the dial and the synthesizer registers. Explain one with `python src/explain.py data/samples/<file>`.

## `work/`: not in the repository

Raw IQ recordings (2.7 GB), intermediate arrays and printed output, written by the scripts. Scripts that evaluate recordings need new ones.
