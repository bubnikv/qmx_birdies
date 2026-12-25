# QMX birdies

Measurements and a model of the receiver birdies of the QRP Labs QMX, ways to avoid them, and a phase-coherent suppressor in C++.

Start with [BIRDIES.md](BIRDIES.md).

| | |
|---|---|
| [BIRDIES.md](BIRDIES.md) | short report: causes, who explained them, formula, levels, remedies |
| [HARDWARE.md](HARDWARE.md) | hardware measurements and modifications, ranked; none built yet |
| [SUPPRESSOR.md](SUPPRESSOR.md), [cpp](cpp) | the suppressor: description, C++ code, tests |
| [REPORT.md](REPORT.md) | full measurement record |
| [REPRODUCE.md](REPRODUCE.md), `qmx_birdie_check.py` | check another QMX in five minutes |

One radio, firmware 1_04_007, dummy load. The raw IQ recordings (2.7 GB) are not in this repository, so scripts that evaluate `data/*.npz` need new recordings. The Python scripts are experiments, kept as they were run.
