# QMX birdies

The [QRP Labs QMX](https://qrp-labs.com/qmx.html) is a small HF transceiver. Like most receivers it hears some tones that it makes itself: **birdies**. This project measured them, found out where they come from, and shows how to avoid or remove them.

![Two dials, before and after](docs/fig/examples.png)

*Two dials with a dummy load. Left: as the radio tunes. Middle: a better oscillator frequency close by. Right: birdies subtracted by software.*

## Results in five sentences

1. **Every strong birdie can be calculated:** f = ±(p·LO − F), where LO is the receiver's oscillator, p a whole number and F a multiple of an internal clock. All 109 peaks of a blind test fitted within 2.5 Hz.
2. **The strongest come from the 25 MHz reference** (about S9), weaker ones from the audio clocks and the switching supplies.
3. **Moving the oscillator by up to 1 or 2 kHz** avoids most of them; **subtracting** removes 48 to 83 dB of what remains.
4. **The radio's firmware could do this itself,** for less than about 1 % of its CPU by our estimate.
5. **Hardware changes are proposed, but none is built.** The first one to try needs two parts.

One radio (60 to 15 m, firmware 1_04_007), dummy load, 25 to 28 December 2026. No antenna yet.

## What do you want to do?

| You are … | Read |
|---|---|
| **curious** what these tones are | [docs/BIRDIES.md](docs/BIRDIES.md): explained from top to bottom, with examples |
| **an operator** hit by a birdie | [What helps today](docs/BIRDIES.md#8-what-helps-today) |
| **a QMX owner** with five minutes | [Check your radio](docs/HANDOFF.md#job1) and tell us the result |
| **a QMX owner** with 40 minutes and a dummy load | [Measure the noise of your radio](docs/NOISE_CHECK.md): one double click, no commands. Wanted most: radios with 10 m |
| **a builder** | [docs/HARDWARE.md](docs/HARDWARE.md): what to change and why; [docs/HANDOFF.md](docs/HANDOFF.md): how to test it |
| **a firmware author** | [docs/FIRMWARE_PROPOSAL.md](docs/FIRMWARE_PROPOSAL.md), with C code |
| **a programmer** of receiver software | [docs/SUPPRESSOR.md](docs/SUPPRESSOR.md), with C++ code; built into [SDRIAK](https://github.com/bubnikv/sdriak/tree/qmx-birdie-suppressor) |
| **sceptical** | [docs/REPORT.md](docs/REPORT.md): every measurement, test and correction; [docs/REPRODUCE.md](docs/REPRODUCE.md): repeat it |

**We hand this over.** This round of tests is finished. The open jobs, from five minutes to an evening, are in **[docs/HANDOFF.md](docs/HANDOFF.md)**.

## Try it

    pip install -r requirements.txt
    python src/birdies.py predict 14298200                  # birdies at this dial
    python src/birdies.py plan 14298200                     # a better LO close by
    python src/explain.py data/samples/bad_firmware.wav     # explain a recording, no radio needed

## All documents

| | |
|---|---|
| [BIRDIES.md](docs/BIRDIES.md) | the explanation, with glossary |
| [AUDIO_CLOCK_NOISE.md](docs/AUDIO_CLOCK_NOISE.md) | why the noise rises on some dials, step by step |
| [NOISE_CHECK.md](docs/NOISE_CHECK.md) | measure this noise on your radio, every click described |
| [HANDOFF.md](docs/HANDOFF.md) | open jobs, step by step |
| [HARDWARE.md](docs/HARDWARE.md) | all proposed modifications, ranked |
| [CLOCK_FILTER_PROPOSAL.md](docs/CLOCK_FILTER_PROPOSAL.md) | building instructions for the first of them |
| [FIRMWARE_PROPOSAL.md](docs/FIRMWARE_PROPOSAL.md) | how the firmware could avoid birdies |
| [SUPPRESSOR.md](docs/SUPPRESSOR.md), [SUPPRESSOR_PLAN.md](docs/SUPPRESSOR_PLAN.md) | subtracting birdies in software, and what is planned |
| [STRONG_SIGNALS.md](docs/STRONG_SIGNALS.md) | what strong stations may stir up: estimates |
| [REPORT.md](docs/REPORT.md) | the full record |
| [REPRODUCE.md](docs/REPRODUCE.md) | repeat the study |
| [CREDITS.md](docs/CREDITS.md) | whose ideas this builds on |
| [data/README.md](data/README.md) | tables and sample recordings |

## Programs

- `src/cpp/`: the suppressor in C++17, its tests and a file tool. `build.bat` builds with Visual Studio.
- `src/firmware/`: birdie avoidance for the QMX firmware, in C, tested by `src/firmware_test.py`.
- `src/qmx_birdie_check.py`: stand-alone check for another QMX. `src/compare_checks.py` compares before and after.
- `src/qmx_noise_check.py`: measures the noise of the audio clock on any QMX; `src/START_NOISE_CHECK.bat` starts it.
- `src/birdies.py`: predicts birdies and proposes a better LO. `src/explain.py` explains a recording.
- `src/*.py`: other tools, figures, and the scripts of the study.
- `src/experiments/`: the single experiments behind REPORT.md. Most need the full recordings, which are not in this repository.

Run everything from the top folder. **All scripts only receive; none transmits.**

## Licence

Programs: [MIT](LICENSE). Documents, pictures and data: [CC BY 4.0](LICENSE-docs.md). Hardware proposals come without any warranty: you change your radio at your own risk.
