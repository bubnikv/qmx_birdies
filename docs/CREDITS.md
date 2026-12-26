# Credits and sources

Much of what this project measures was first noticed, explained or suggested by others, mostly in the [QRP Labs group](https://groups.io/g/QRPLabs). Each message linked here was opened and checked on 26 or 27 December 2026. If someone is missing or credited wrongly, please open an issue.

## Ideas and explanations

Oldest first. The date is that of the message.

| Date | Who | Contribution | Where | What we found |
|---|---|---|---|---|
| 19 May 2023 | Hans Summers, G0UPL | designed the supply so that its frequency can move away from the receive frequency | quoted in [message](https://groups.io/g/QRPLabs/message/178847); [5 Feb 2024](https://groups.io/g/QRPLabs/message/117583): not enabled yet | our firmware proposal calculates which frequency to choose |
| 22 Jul 2025 | Gabriel, LW2DVL | a birdie scanner for the QMX | [message](https://groups.io/g/QRPLabs/message/149838), [program](https://github.com/gvelo/qmx-birdie-scanner) | independent tool, not used here |
| 8 Aug 2025 | Anders Helmersson, SM5KAE | **the birdie formula**: n x crystal - d x VFO, and that the IF has to move to avoid them | [message](https://groups.io/g/QRPLabs/message/151026) | confirmed; it is the basis of our model |
| 2 Sep 2025 | Anders Helmersson, SM5KAE | **the clean-LO method**, with code: VFO on a simple fraction of 25 MHz, IF corrected; also names the ADC clock as second source, and suggests one common clock for VFO and ADC | [message](https://groups.io/g/QRPLabs/message/152830) | works; our strongest software remedy beside the suppressor. Common clock not tried |
| 9 Jan 2026 | Reiner, DL8LRZ | raised noise near 3524, 7034, 14055, 21087 and 28110 kHz | [message](https://groups.io/g/QRPLabs/message/160464) | confirmed where our radio can receive |
| 20 Jan 2026 | Roelof Bakker, PA0RDT | confirms this noise, sees it also at the antenna socket, below the receive frequency | [message](https://groups.io/g/QRPLabs/message/161338) | not measured by us; a clue to how it arises. Open [job 7](HANDOFF.md#job7). His question on 26 December 2026 about 21.074 MHz led to the [jitter measurements](REPORT.md#noise-bands-the-clock-itself) |
| 22 Jan 2026 | Anders Helmersson, SM5KAE | maps of the I/Q spectrum against the dial; traces lines to the 25 MHz crystal and noise bands to the audio clock | [message](https://groups.io/g/QRPLabs/message/161423) | confirmed |
| 25 Jan 2026 | Zhenxing Han, N6HAN | finds the formula independently, with worked examples, and proposes a nearby clean LO with a digital shift | [message](https://groups.io/g/QRPLabs/message/161605) | confirmed; most sources left open there are identified |
| 26 Jan 2026 | Vojtech Bubnik, OK1IAK | aliasing in the ADC as cause of the many birdies; asks for an adjustable supply frequency | [message](https://groups.io/g/QRPLabs/message/161656) | aliasing is not the main path; a weak spot near twice the sampling rate does exist (-65 dB) |
| 27 Jan 2026 | Ryuji Suzuki, AB1WX | explains the raised noise by the audio clock (MCLK) and its data on an LO harmonic; suggests small series resistors in the clock and data lines | [message](https://groups.io/g/QRPLabs/message/161776) | clock relation confirmed; the noise is mostly jitter of that clock; resistors not tried |
| 27 Jan 2026 | Anders Helmersson, SM5KAE | scan of about 10000 fractions: strength falls as 1/numerator and 1/denominator, odd ones about 6 dB stronger | [message](https://groups.io/g/QRPLabs/message/161760) | the fall with 1/p and 1/q is confirmed for p above 60; below, a maximum near 400 MHz hides it. Odd ones stronger: not seen, here even p are stronger |
| 28 Jan 2026 | Anders Helmersson, SM5KAE | measures the noise band on 10 m, about +10 dB near 28.104 MHz in CW, and derives MCLK = 25 MHz x 117/119 | [message](https://groups.io/g/QRPLabs/message/161842) | our formula gives 28.1039 MHz; our radio has no 10 m |
| 28 Jan 2026 | Hans Summers, G0UPL | publishes the clock plan and the output dividers, and asks whether a VCO near 600 MHz is a good choice | [message](https://groups.io/g/QRPLabs/message/161858) | clock plan confirmed. VCO near 600 MHz is slightly worse than 700 to 900 MHz; [details](FIRMWARE_PROPOSAL.md#output-divider) |
| 29 Jan 2026 | Ryuji Suzuki, AB1WX | synthesizer spurs from the PLL fraction, and how to choose settings that avoid them | [message](https://groups.io/g/QRPLabs/message/161902) | not seen as a main source of birdies |
| 29 Jan 2026 | Ryuji Suzuki, AB1WX | asks for a command to read and set the synthesizer values, which became `PL` | [message](https://groups.io/g/QRPLabs/message/161954) | used in all our divider tests |
| 1 Feb 2026 | Anders Helmersson, SM5KAE | tones at multiples of 1000 and 750 Hz from USB and I2S | [message](https://groups.io/g/QRPLabs/message/162233) | fixed tones confirmed |
| 7 Feb 2026 | Ryuji Suzuki, AB1WX | compare spurs between different PLL settings with the same LO | [message](https://groups.io/g/QRPLabs/message/162855) | done; this gave the divider and VCO results |
| 7 Feb 2026 | Hans Summers, G0UPL | designed the QMX; added the `PL` command, without which none of the divider tests would be possible | [message](https://groups.io/g/QRPLabs/message/162815) |  |
| 7 Feb 2026 | Ryuji Suzuki, AB1WX | shielded supply inductors, ferrite sheet and snubbers lower the noise; the back cover changes birdies and noise | [message](https://groups.io/g/QRPLabs/message/162794), [message](https://groups.io/g/QRPLabs/message/164223), [linear supply](https://groups.io/g/QRPLabs/message/160237) | not tried; listed in [HARDWARE.md](HARDWARE.md#j-calm-the-supply-converters) |
| by 15 Mar 2026 | Pieter-Tjerk de Boer, PA3FWM | the Si5351 moves its edges in steps of 1/256 VCO period, which makes sidebands | [technical note 42a](https://www.pa3fwm.nl/technotes/tn42a-si5351-programming.html), [42b](https://www.pa3fwm.nl/technotes/tn42b-si5351-analysis.html) | confirmed, also in the PLL's feedback divider |
| 19 Mar 2026 | Vojtech Bubnik, OK1IAK | make up a small LO shift with a complex mixer behind the ADC | [message](https://groups.io/g/QRPLabs/message/165981) | this is how it can be done in the firmware |
| 30 Mar 2026 | Vojtech Bubnik, OK1IAK | comparison of the Elecraft KX2 and QMX circuits: steeper filter before the ADC, LO phases from a divider by four, probably better input filters | [message](https://groups.io/g/QRPLabs/message/166836) | our calculation agrees on the filter |
| 2 Jun 2026 | Vojtech Bubnik, OK1IAK | full integer PLL seemed to lower the noise in the centre | [message](https://groups.io/g/QRPLabs/message/170950) | not confirmed in 130 settings: integer and ordinary fractional settings are alike; *almost* integer ones pile up birdies at the centre |
| 10 Sep 2026 | Vojtech Bubnik, OK1IAK | let SDRIAK tune the QMX to clean steps, receive beside 12 kHz and transmit in split mode | [message](https://groups.io/g/QRPLabs/message/178921) | the plan for the SDRIAK version of the clean-LO method |
| 21 Sep 2026 | Hans Summers, G0UPL | a click comes from the synthesizer reset after a divider change, not from the PLL | [message](https://groups.io/g/QRPLabs/message/179791) | consistent with our measurement |
| 21 Sep 2026 | Hans Summers, G0UPL | avoidance of supply and synthesizer birdies is on the to-do list | [message](https://groups.io/g/QRPLabs/message/179853) | our firmware proposal is meant as help for this |
| 17 Oct 2026 | Dan, KE9ELM | simulation of the QMX+ low-pass and input filters, also together in receive | [group files](https://groups.io/g/QRPLabs/files/LPF_Thoughts_doc_17Oct2026.pdf), [message](https://groups.io/g/QRPLabs/message/180854) | its part values are the basis of our filter estimate |
| 22 Sep and 20 Nov 2026 | Stan Dye, KC7XE | birdies move many times faster than the dial; 20 to 30 Hz of RIT removes most of them | [September](https://groups.io/g/QRPLabs/message/179906), [November](https://groups.io/g/QRPLabs/message/183176) | explained by the formula |
| 26 Dec 2026 | Tony, AC9QY | suspects that the 58.333 kHz line is half the supply frequency | [message](https://groups.io/g/QRPLabs/message/185195) | the supply runs at 116.343 kHz, so it is not; both come from the CPU clock and both disturb the audio clock |

The technical notes of PA3FWM are listed under the day they were mentioned in the [group](https://groups.io/g/QRPLabs/message/165590); their own date was not checked.

## Birdie reports used for checking

N6HAN, KC7XE, VA2WLM, G0FCU, YO3GFH, G0KLH, KK7ER, K8DDV and Anders Helmersson. Main discussions: [formula for predicting birdies](https://groups.io/g/QRPLabs/topic/117452319), [the case for fixing the birdies](https://groups.io/g/QRPLabs/topic/121174038), [birdie on 7030.02 and 7030.47](https://groups.io/g/QRPLabs/topic/birdie_on_7030_02_and_7030_47/104176197), [persistent loud birdie](https://groups.io/g/QRPLabs/topic/qmx_persistent_loud_birdie/111063932), [constant tone](https://groups.io/g/QRPLabs/topic/constant_tone_on_some/107216082).

## Measurements by others that we use

| Who | What | Where |
|---|---|---|
| Roelof Bakker, PA0RDT | sensitivity and noise figure of a QMX+ on ten bands; effect of bypassing the input filters | [message](https://groups.io/g/QRPLabs/message/162042) |
| Roelof Bakker, PA0RDT | mirror image rejection of a QMX+ | [message](https://groups.io/g/QRPLabs/message/161468) |
| ik3swb | mirror image rejection of a QMX 60 to 15 m | [message](https://groups.io/g/QRPLabs/message/174887) |
| Wolfgang | ripple of the converters on the 12 V input, sidebands in transmit | [message](https://groups.io/g/QRPLabs/message/159496) |
| Hans Summers, G0UPL | linear against switching supply | [message](https://groups.io/g/QRPLabs/message/160856) |

## Schematics, manuals and measurements

- QMX Rev 1 searchable schematic, compiled by G4GIR, 17 February 2025, and the layout behind the board picture
- QRP Labs schematics: QMX [Rev 2](https://qrp-labs.com/images/qmx/manuals/schematics_rev2.pdf), [Rev 5](https://qrp-labs.com/images/qmx/manuals/schematics_rev5.pdf), [QMX+2](https://qrp-labs.com/images/qmxp/manuals/schematics5.pdf)
- QRP Labs: [QMX page](https://qrp-labs.com/qmx.html), [CAT manual](https://qrp-labs.com/images/qmx/manuals/cat_1_04_004.pdf), [operating manual](https://qrp-labs.com/images/qmx/manuals/operation_1_04_004.pdf)
- Elecraft KX2 schematics: [Elecraft](https://ftp.elecraft.com/KX2/Manuals%20Downloads/E740324%20KX2%20Schematic%20Files%20RevA.pdf), [the copy we read](http://www.radiomanual.info/schemi/Vari/Elecraft_KX-2_sch_2017.pdf)
- [Sherwood Engineering, QMX test, January 2025](https://ok1if.hamqth.com/QMX/QRP-Labs-QMX-1cSherwood.pdf)
- [PCM1804 data sheet](https://www.ti.com/lit/ds/symlink/pcm1804.pdf), [Si5351 spurs by LA3PNA](https://la3pna.com/2016/12/31/si5351-spurius-preformance/), [qmx-panadapter by SteffenLav](https://github.com/SteffenLav/qmx-panadapter)
