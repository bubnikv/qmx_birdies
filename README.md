# QMX birdies

Measurements and a model of the receiver birdies of the QRP Labs QMX, ways to avoid them, and a phase-coherent suppressor in C++.

Start with [docs/BIRDIES.md](docs/BIRDIES.md).

## Documentation: `docs/`

| | |
|---|---|
| [BIRDIES.md](docs/BIRDIES.md) | short report: causes, who explained them, formula, levels, remedies |
| [HARDWARE.md](docs/HARDWARE.md) | hardware measurements and modifications, ranked; none built yet |
| [SUPPRESSOR.md](docs/SUPPRESSOR.md) | the suppressor: algorithm and results |
| [FIRMWARE_PROPOSAL.md](docs/FIRMWARE_PROPOSAL.md) | how the QMX firmware could avoid the birdies itself, with C code in `src/firmware/` |
| [STRONG_SIGNALS.md](docs/STRONG_SIGNALS.md) | draft: what strong stations add in the receiver |
| [CREDITS.md](docs/CREDITS.md) | whose ideas this builds on, with links to the discussions |
| [REPORT.md](docs/REPORT.md) | full measurement record |
| [REPRODUCE.md](docs/REPRODUCE.md) | check another QMX in five minutes |
| [CLOCK_FILTER_PROPOSAL.md](docs/CLOCK_FILTER_PROPOSAL.md), [HW_FIXES_PROPOSAL.md](docs/HW_FIXES_PROPOSAL.md) | drawings and part values behind HARDWARE.md |
| [SDRPP_DESIGN.md](docs/SDRPP_DESIGN.md) | earlier design note, partly superseded |

Figures are in `docs/fig/`.

## Sources: `src/`

- `src/cpp/`: the suppressor in C++17, its tests and a file tool. `build.bat` builds with Visual Studio.
- `src/qmx_birdie_check.py`: stand-alone check for another QMX.
- `src/birdies.py`: predicts birdies for a dial and proposes a cleaner one.
- `src/firmware/`: birdie avoidance for the QMX firmware, in C; tested by `src/firmware_test.py`.
- `src/*.py`: other tools, and the scripts needed to repeat the study.
- `src/experiments/`: the single experiments behind the statements in `REPORT.md`, kept to show how a result was obtained. Most need the recordings, which are not in this repository.

Run everything from the top folder, for example:

```
pip install -r requirements.txt
python src/birdies.py plan 14297700
```

## Data: `data/`

Birdie levels, quiet dial frequencies, reference checks and evidence, described in [data/README.md](data/README.md). The scripts put recordings and intermediate files into `data/work/`, which is not in the repository.

One radio, firmware 1_04_007, dummy load.
