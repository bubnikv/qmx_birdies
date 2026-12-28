# Hand-off: open jobs, for anyone with a QMX

This round of measurements ended on 26 December 2026. It used one radio, a dummy load and no soldering iron. The jobs below need other radios, a workshop, an antenna or instruments. Each stands alone: pick one, no need to read everything.

| Job | You need | Time | It answers |
|---|---|---|---|
| [1. Check your QMX](#job1) | dummy load, PC | 5 min | does the formula hold for all radios? |
| [2. Clean up the 25 MHz gate](#job2) | soldering iron, 2 parts | an evening | **how do the strongest birdies get in?** |
| [3. Find the way in of the supply lines](#job3) | open radio, 1 capacitor, copper foil | 1 h | which filter is worth building? |
| [4. Filter the supply lines](#job4) | soldering iron | an evening | do they go away? |
| [5. Listen with an antenna](#job5) | antenna | 1 h | which birdies matter on the air? |
| [6. Signal generator](#job6) | clean generator, attenuator | 1 h | how strong are image, copies and folding? |
| [7. Audio clock noise](#job7) | tinySA or SDR and a small loop; or a soldering iron; or the firmware source | 1 to 2 h | what makes the audio clock noisy? |
| [8. Small things](#job8) | ferrite, other USB port | 10 min | source of the weak fixed tones |
| [9. Firmware](#job9) | the firmware source | | avoid birdies in the radio itself |
| [10. Suppressor](#job10) | C++ | | make it ready for strong stations |

**Most useful:** job 1 from many people, and job 2 from one careful person.

## Rules for all jobs
- **Receive only.** The scripts never transmit. Do not transmit with a short, a test capacitor or a generator connected.
- **Dummy load on the antenna socket**, unless the job says otherwise. Otherwise stations are mistaken for birdies.
- **Warm up 15 minutes.** After eight hours off, levels are within 0.5 dB at once, but phases still move for longer.
- Close all other programs that use the radio.
- **At your own risk:** we have built none of the modifications.
- **One change at a time,** and always measure before *and* after.

### Install
Windows, Python 3.10 or newer. Linux should work but was not tried.

    git clone https://github.com/bubnikv/qmx_birdies
    cd qmx_birdies
    pip install -r requirements.txt

### Report
Open an [issue on GitHub](https://github.com/bubnikv/qmx_birdies/issues/new/choose) and choose "Measurement". Attach the result files. They hold no serial number, call sign or computer name. **A result that contradicts us is as valuable as one that agrees.**

---

<a id="job1"></a>
## 1. Check your QMX
**Aim.** All conclusions rest on one radio. Do the same birdies appear in yours?

**Steps**

    python src/qmx_birdie_check.py --simulate        # must say CONFIRMED
    python src/qmx_birdie_check.py --simulate-null   # must say NOT CONFIRMED
    python src/qmx_birdie_check.py --out mine.json   # the radio, about 5 minutes

Port not found: add `--port COM6` or `--port /dev/ttyACM0`. For other bands: `--bands 80m,60m,40m,30m,20m`.

**Expected**

| Line | Our radio |
|---|---|
| 25 MHz law | 120 of 120 predicted birdies seen, 3 of 360 at control positions |
| sample rate | 48007.48 Hz |
| supply | 168 MHz / 1444 |
| small retuning | 28 dB better at the bad spots (median) |

| Outcome | Meaning |
|---|---|
| Confirmed, similar levels | the bad dials can be listed once for all radios |
| Confirmed, other levels | formula good; levels depend on the individual radio |
| Not confirmed | another firmware or clock plan: very interesting, please report |

**Especially wanted:** QMX+, radios for 160, 80, 12, 10 and 6 m, other firmware versions, other board revisions.

<a id="job2"></a>
## 2. Clean up the 25 MHz gate and the mixer supply (modifications B, G and C)
**Aim.** Find out [which of four ways](BIRDIES.md#6-where-do-they-get-in) the strongest birdies take.

![Where to look](fig/board_map.png)

**Parts.** 33 Ω resistor and 0.1 µF X7R capacitor, size 0603. For G: 10 Ω, 0.1 µF, 10 µF. For C: 47 Ω and 100 Ω. Fine tip, magnifier, current-limited supply.

**Steps**
1. Read [CLOCK_FILTER_PROPOSAL.md](CLOCK_FILTER_PROPOSAL.md). It has the drawings. Check the connections on your board.
2. Measure twice, with a power cycle and 15 minutes of warm-up in between:
   `python src/qmx_birdie_check.py --out before1.json`, then `--out before2.json`.
3. Remove power **and USB**. Build B. Inspect, check for shorts.
4. First power-up with current limit. Does it start, connect, receive on all bands?
5. Warm up, then `--out stepB.json` and
   `python src/compare_checks.py before1.json before2.json stepB.json`
6. Undo B. Build G ([drawing](HARDWARE.md#d-e-f-g-other-places-to-filter)) and measure again: `--out stepG.json`.
7. If you like, continue with C (47 Ω), then C (100 Ω), measuring each time.

**What the outcome means.** Only changes clearly larger than *before1* against *before2* count. On our radio that scatter is a few tenths of a dB.

| Outcome | Meaning | Next |
|---|---|---|
| B lowers the 25 MHz birdies by several dB or more | the shared supply is the path | try the stronger variant of B; tell QRP Labs |
| G lowers them | the supply of the mixer is the path | keep G; add B and see if both together do more |
| Only C helps | the clock line itself is the path | 100 Ω |
| None helps | coupling through ground, inside the chip or through the board | undo; a matter for a new board |
| The noise near the centre rises after C | edges too slow | back to 47 Ω or remove |

**Risk.** A lifted SOT-23 pin can break. The synthesizer also makes the transmit signal: check it into a dummy load before you transmit.

<a id="job3"></a>
## 3. Find the way in of the supply lines
**Aim.** The 116 kHz lines enter at the mixer input. Do they come by wire from the front, or magnetically?

**Steps.** Run `qmx_birdie_check.py` in each state and compare with `compare_checks.py`. Look at the block "supply".
1. Radio open, unchanged.
2. RX_IN connected to ground through 0.1 µF at L503. **Do not transmit.**
3. Capacitor removed; insulated copper foil, connected to ground, between the supply boards and the receiver.
4. Unchanged again, to see the scatter.

| Outcome | Meaning | Next |
|---|---|---|
| Step 2 removes the lines | they come from before this point | E; D on Rev 1 |
| Step 2 does not, step 3 weakens them | magnetic pickup | J |
| Neither | supply of the mixer | G |

**Known so far.** A short at the antenna *socket* changed nine lines by only −3.5 to +2.3 dB, and an open socket moved them the other way. So they do not enter at the socket, but depend on the impedance there.

<a id="job4"></a>
## 4. Filter the supply lines (E, D or J)
Choose by the result of job 3. Values and drawings: [HARDWARE.md](HARDWARE.md#d-e-f-g-other-places-to-filter). Measure as in job 2. The lines to watch are at 5.2355, 5.3518, 7.0970, 7.2133 and 10.1219 MHz.

<a id="job5"></a>
## 5. Listen with an antenna
**Aim.** On the air, band noise hides many birdies and the antenna changes the rest. Which ones matter?

**Steps**
1. Warm up with the dummy load. Run `qmx_birdie_check.py --out dummy.json`.
2. Tune to the bad spots, e.g. 14.2982 and 7.1549 MHz, and to the FT8 frequencies. Record 60 s of IQ each, with the dummy load and with the antenna.
3. Note the time, the antenna and the S-meter.
4. If you use SDRIAK with the suppressor (branch `qmx-birdie-suppressor`): switch it off and on, and listen in the pauses of a strong SSB station on top of a birdie.

**Expected,** by calculation: at a quiet rural site most lines remain visible, in a residential area about one of three on 40 m.

**Questions:** Is any station damaged by the suppressor? Does it bring birdies back in speech pauses? A simulation says it may, see [SUPPRESSOR_PLAN.md](SUPPRESSOR_PLAN.md).

<a id="job6"></a>
## 6. Signal generator
**Aim.** All estimates in [STRONG_SIGNALS.md](STRONG_SIGNALS.md) need a strong, clean signal to be checked.

**You need** a generator with low phase noise (crystal oscillator or good laboratory generator; *not* an Si5351 board, whose own sidebands would spoil the result), a step attenuator, a 50 Ω cable.

**Never transmit with the generator connected.** The QMX would feed 5 W into it. Remove key and microphone, switch VOX off, close programs that can transmit. Start at −73 dBm and do not exceed −13 dBm.

| | Test | How | What it decides |
|---|---|---|---|
| a | **Mirror image** | the radio's own sweep gives it for the firmware's divider (below). With the generator: carrier 24 kHz below the dial, −53 dBm, all bands; repeat at the same LO with output divider N divisible by 4 and not (`PL`) | true rejection; whether the divider matters on 20, 17 and 15 m as it does on 30 m |
| b | **Copies beside a strong station** | carrier 5 to 20 kHz from the LO, −33 dBm; look at the distance of a birdie, and at 58.3 and 116.3 kHz | how strongly 25 MHz and the supplies modulate the LO |
| c | **Noise of the LO** | carrier 2, 5, 10, 20, 50, 100 kHz away, −33 to −13 dBm; noise beside it | reciprocal mixing in reception |
| d | **Folding in the ADC** | carrier 24 to 120 kHz from the LO in 1 kHz steps, −33 dBm | true folding; so far only "below about −66 dB" |
| e | **Input filter and LO multiples** | carrier far outside the band, and at 2, 3, 5, 7 times the LO | how much strong stations on other bands matter |

**Without a generator** you can measure the mirror image of your radio with its built-in one: dummy load, terminal program, *Hardware tests → Image sweep*, + and − for the band. Ours: [table](STRONG_SIGNALS.md#the-mirror-image-measured). Stay out of *SWR sweep*, *LPF sweep*, *PA mod. test* and *SSB Calibration*: they transmit or drive the transmitter. The CAT command `C2` alone did not give a usable tone in our two attempts.

Record the IQ stream, read `PL;` at every point, repeat each point with the generator off.

<a id="job7"></a>
## 7. Audio clock noise
**Aim.** Near 21.315, 14.242 and 21.080 MHz the noise rises by up to 11 dB. It appears where p·LO meets a multiple of MCLK. On 10 m the place is 28.103 MHz in USB. Our measurements say that it is mostly jitter of the audio clock, most likely from the PLL's oscillator or its supply. **What makes the clock jitter?**

**Easiest contribution, no tools:** run the [noise check](NOISE_CHECK.md) on your radio, best on one with 10 m. One double click, about 20 minutes plus warm-up.

**Known.** It explains 94 % of the changes of our noise floor. Volume zero, CAT traffic, supply voltage and backlight change nothing. The supply converters and the 58.333 kHz timer do shift the clock's timing a little ([measurement](AUDIO_CLOCK_NOISE.md)). Roelof Bakker, PA0RDT, [sees this noise at the antenna socket](https://groups.io/g/QRPLabs/message/161338), about 24 kHz below the dial.

Several tests, each on its own; A needs no change in the radio. All numbers are predictions, not measurements.

**A. Look at the clock itself.** Put a small loop close to the MCLK track at the CPU (pin PC9, pin 66) without touching it, and compare the audio clock with the 25 MHz reference. *If the audio clock jitters as we think,* its line stands on a hill of noise, and the reference does not. This shows *whether* the clock is noisy, not *why*.

| Instrument | Look at | Clean reference | Expected top of the hill |
|---|---|---|---|
| receiver with a spectrum display, for example a PERSEUS | 24.580 MHz | 25.000 MHz | 46 to 48 dB below the line, in 300 Hz |
| HF transceiver with a spectrum scope, or an RTL-SDR stick | 24.580 MHz | 25.000 MHz, *in the same picture* | about 38 dB below the line, in 2.4 kHz |
| [tinySA](https://tinysa.org/wiki/pmwiki.php?n=Main.Specification), the basic model is enough | **147.479 MHz**, 6 times the clock | 150.000 MHz, 6 times 25 | about 20 dB below the line, in 3 kHz |

The hill falls to half its power at 50 to 60 kHz from the line. The 6th multiple is easier, because there the hill stands about 15 dB higher.

*With the tinySA, step by step:*
1. Dummy load on the QMX, receive on 21.080 MHz. **Never transmit while the loop is near:** the tinySA can be damaged.
2. Make a loop of 5 to 10 mm from insulated wire at the end of a thin coaxial cable. Connect it to the *low* input, and check that the tinySA is set to input, not to generator.
3. Set the centre to 147.479 MHz, span 500 kHz, resolution bandwidth 3 kHz, averaging on.
4. Move the loop until the line is as strong as possible. It should be above about -80 dBm, or the hill stays hidden in the tinySA's own noise. Fix the loop there.
5. Save the picture. Note the line, and the noise at 20, 50, 100 and 200 kHz beside it. Leave out the first 15 kHz: there the 3 kHz filter itself is still visible.
6. *Do not move the loop.* Do the same at 150.000 MHz.
7. Extra: the same at 168.000 MHz, the CPU clock, which a second PLL in the same chip makes.

*What the screen should look like* (simulated; your levels will differ, compare the shapes):

![Expected tinySA screens](fig/tinysa.png)

| You see | It means |
|---|---|
| hill at 147.479, none at 150 | the audio clock is noisy, now seen at its source |
| no hill at 147.479, although the line is strong enough | our explanation is wrong |
| the same hill at both | it comes from the instrument or the setup; the test decides nothing |
| 150 too weak to compare | check the tinySA with another clean signal of the same strength |
| a hill at 168 as well | a common cause, such as the supply, becomes more likely |
| 168 clean | the audio PLL or its output stage becomes more likely |

By its [data](https://tinysa.org/wiki/pmwiki.php?n=TinySA4.Comparison) the noise of the tinySA itself is far enough below the expected hill: about -83 dBc/Hz at 10 kHz and -98 at 100 kHz, against -55 for the hill. Those figures hold for 30 MHz; step 6 checks them at this frequency. A nanoVNA cannot do this test: it measures parts, not noise.

*With an oscilloscope of 100 MHz or more:* probe on MCLK with a short ground lead, trigger on an edge, then look at the edges 10 µs *later*. By calculation they are smeared over about 5 ns, an eighth of a cycle. Do the same with the 25 MHz clock: it should stay sharp. If both are smeared, the oscilloscope's own time base is the limit.

*With the QMX itself:* after any change compare two things in the panadapter, the clock line and the noise hill beside it.

| After the change | It means |
|---|---|
| only the hill is lower | the clock has less jitter |
| hill and line are lower by the same amount | less of the clock gets into the receiver |

The radio's own test menu does not help here: it checks filters, image, ADC and supplies, not the clock.

**B. Other PLL settings, or no PLL at all** (firmware): [three test switches](FIRMWARE_PROPOSAL.md#audio-pll).

**C. Slower edge on the MCLK pin** (firmware): set the output speed of the pin to *medium*. If the noise changes, the output stage takes part.

**D. Better filtering of the PLL's supply** (builder): one capacitor, [modification L](HARDWARE.md#mod-l). Measure the noise at 21.080 and at 21.140 MHz before and after. Ryuji Suzuki, AB1WX, [improved the filtering](https://groups.io/g/QRPLabs/message/160237) of the CPU and ADC supplies and [no longer hears these noises](https://groups.io/g/QRPLabs/message/161776), but there is no measurement before and after.

**E. Where does the clock get in?** Use a tinySA or nanoVNA as a *generator* at 147.486 MHz, with a small loop of insulated wire. Set the QMX to 21.080 MHz with the dummy load, and look for a line about 7 kHz beside that of the clock. Move the loop over the board. Where the line is strongest, the receiver is most sensitive. The same at about 400 MHz could show where the [25 MHz birdies](BIRDIES.md#6-where-do-they-get-in) get in. **Never transmit with the loop near:** it can damage the instrument.

**F. Is the PLL sensitive to its supply?** From a PC sound card feed a weak tone of 20 kHz through 1 kΩ and 1 µF in series to the CPU's VDDA, at C214. Start with a few millivolts. New lines 20 kHz beside the clock line show how strongly the supply shifts the clock.

**G. Is the DAC the way in?** (builder) Lift pin 4 (MCLK) of the DAC IC401, an eight-pin chip, and connect the *pin* to ground, not the pad. The headphones stay silent, USB audio should still work. If hill and line both fall, the DAC or its unfiltered 5 V supply, shared with the mixer, is a way in.

**H. One cut in the clock line,** then a slower edge or an own oscillator: [modifications F and M](HARDWARE.md#mod-m).

`python src/experiments/clock_noise.py rec`, then `eval`, repeats our measurement on your radio in about five minutes, and `clock_lines.py` the lines beside the clock. The addresses in `src/qmx.py` must fit your PC. *Run them in a copy of the folder:* they overwrite the tables.

<a id="job8"></a>
## 8. Small things
- **Ferrite on the USB cable,** another port, a laptop on battery: do the tones 1000 and 2000 Hz from the LO change? Very weak (−106 dBFS): record 30 s or more.
- **What runs at 58.333 kHz (168 MHz/2880)?** The backlight is not the source ([test](REPORT.md#backlight-and-supply)). It is not half the supply frequency either: that is 116.343 kHz, and half of it 58.172. It also shifts the timing of the audio clock by 21 to 37 ps. Somebody who knows the firmware may simply know.

<a id="job9"></a>
## 9. Firmware
For Hans Summers and QRP Labs: [FIRMWARE_PROPOSAL.md](FIRMWARE_PROPOSAL.md), with tested C code. In order of benefit:
1. choose the supply frequency so that its harmonics miss the passband;
2. shift the LO by up to 1 kHz when a birdie would be audible;
3. a wider range for the `PL` command, so that PC software can do the same;
4. other output dividers on 17 and 15 m (small gain).

<a id="job10"></a>
## 10. Suppressor
[SUPPRESSOR_PLAN.md](SUPPRESSOR_PLAN.md): make it learn only while no strong station covers a birdie. Steps 1 to 8 need no radio. Also open: ARM is compiled but was never run; no build other than Visual Studio was tried for the stand-alone version.

---

## What is where
| | |
|---|---|
| [BIRDIES.md](BIRDIES.md) | the explanation from top to bottom |
| [AUDIO_CLOCK_NOISE.md](AUDIO_CLOCK_NOISE.md) | why the noise rises on some dials |
| [REPORT.md](REPORT.md) | every measurement, every test, every correction |
| [REPRODUCE.md](REPRODUCE.md) | repeat the full study |
| [../data/README.md](../data/README.md) | tables and sample recordings |
