# Other hardware fixes for QMX birdies: proposals

**Status: untested ideas**, in addition to `CLOCK_FILTER_PROPOSAL.md` (steps A to C), which is untested too. Based on measurements of one QMX and the third-party Rev 1 schematic (G4GIR). Check part numbers and connections on your own board.

## What is left after the clock fix
| Family | Strongest line (dBFS) | Likely entry | Proposal |
|---|---|---|---|
| 25 MHz harmonics | -62 | LO switching edges | A to C first, then G, I |
| I2S master clock harmonics | -80 | not located | F |
| 25 MHz mixed with audio clocks | -88 | at or before the detector; ADC folding ruled out as the main cause | A to C, F |
| Supply switching, 116 kHz multiples | -90 | mixer **input** (one side only) | firmware change, D, E, J |
| 58 kHz timer, 48 kHz word clock | -100 | mixer input | F, or find the source |
| Fixed lines: 1000 / 1500 Hz | about -106 | USB / firmware activity | K |

Supply lines matter more than their level suggests: they stay at fixed radio frequencies, so retuning by a few kHz moves them within the window but does not remove them.

## Best value: change the supply frequency (firmware, no soldering)
The buck converters switch at 168 MHz / 1444. Their harmonics are 116 kHz apart, but the receive window is only 48 kHz wide, so there is always a divider that puts the window between two harmonics (`pwmshift.py`):

| Kept out of the window | Clear today | Clear with a chosen divider | Divider change needed |
|---|---|---|---|
| direct harmonics (p = 1) | 8 to 67 % of centres, by band | 100 % on all bands | at most 7 counts (0.5 %) |
| p = 1, 3, 5 and 7 | 0 to 13 % | 100 %; 98 % on 15m | at most 14 counts (1 %); 15m more |

QRP Labs describes a feature that moves the supply frequency away from the operating frequency. In IQ mode I always measured the same frequency. **Suggested request to QRP Labs:** in IQ mode, choose the divider so that no harmonic falls within 24 kHz of the *LO*, not only of the dial.

## Hardware proposals
![Other filters](fig/hw_other.png)

| | Change | Why | Difficulty |
|---|---|---|---|
| **D** | Replace R510 (10 k) by 2 x 5.1 k with 10 nF from the middle to ground | R510 links the raw +12 V rail, which carries the converters' current pulses, straight to the antenna path. By calculation about 60 dB more rejection at 7 MHz on this path | moderate |
| **E** | 0.1 uF from the junction R516/R517/L514 to ground | The twin network R514/R515/L504 has this capacitor (C513); the schematic shows none here | easy |
| **F** | 47 ohm in series with MCLK, BCK and WS, at the CPU end | slower edges, weaker harmonics on lines that run to two chips | hard: cut tracks; best in a new board |
| **G** | 10 ohm in the supply of mixer IC403 (pin 16), 0.1 uF + 10 uF to ground | supply noise shifts the switching point of the mixer; IC403 now shares 5 V with IC402 and the op-amps | moderate, one pin lifted |
| **H** | C426 and C427 from 10 nF to 22 nF | corner from 169 to 77 kHz, about 7 dB less near 6 MHz, about 0.4 dB loss at 24 kHz. Check that the op-amps stay stable | **not worth doing**: the lines it targets are not folded in the ADC (see `REPORT.md`) |
| **I** | Low-noise 3.3 V regulator for IC204 only | removes low-frequency supply noise that a coil cannot; may also lower the noise near the centre | hard, see warning |
| **J** | At the converters: 0.1 uF ceramic close to Q108 and to the 3.3 V converter's switch; snubber 10 ohm + 470 pF across D106 and D107; grounded, insulated shield between the supply boards and the receiver coils | weakens the source and magnetic pickup by T401 and the filter coils | easy to moderate |
| **K** | Clip-on ferrite on the USB cable, or a USB isolator | 1 kHz lines follow the PC's clock | no soldering |

**Warning for I:** do not feed the TCXO or gate IC202 from the 5 V rail. The CPU makes that rail itself and gets its clock from the TCXO, so the radio might not start. IC204 must also not be left unpowered while its I2C lines are pulled up.

**Not recommended:** resistors in CLK0/CLK1 (slower mixer edges are more sensitive to noise), and spreading the supply frequency (it turns lines into a raised noise floor).

## Find the entry point before soldering
Receive only for all of these; never transmit with a short in place.

1. **Short test first (see 2).** Changing the supply voltage (e.g. 9 V and 12 V, never above what the radio was built for) is optional: the frequency already proves that the 116 kHz lines come from the converters. Expect single supply lines to move up or down by several dB, because the pulse width changes, and the 25 MHz lines to stay. It does not show the entry path.
2. *Done: a short at the antenna connector moved nine supply lines by only -3.5 to +2.3 dB, so they do not enter at the connector. With the connector open all nine moved the opposite way (-4.9 to +4.6 dB). They therefore depend on the impedance at the receiver input, which leans towards injection or pickup there (D, E, J) rather than the mixer supply (G). Not decided.* **Short RX_IN to ground** through 0.1 uF at L503. Supply lines gone: they come in earlier (D, E). Still there: pickup in the transformer or mixer supply (G, J).
3. **Ferrite on the USB cable** and a different PC port: watch the 1000 and 2000 Hz lines.
4. **Backlight off or dimmed:** watch the 58.333 kHz lines, whose source is unknown.
5. **Grounded, insulated copper foil** between the supply boards and the receiver: watch the 116 kHz lines.

`qmx_birdie_check.py` reports the 25 MHz lines and the level of nine supply lines (tests 1, 2 and 5); `compare_checks.py` shows the change between runs. The USB and 58 kHz lines (tests 3 and 4) are not in it yet.

## Suggested order
1. Tests 1 to 5, no permanent change.
2. Clock step B, then C.
3. E and D if test 2 points to the antenna path; G and J otherwise.
4. F and I for a new board revision. H is dropped: the aliasing measurement does not support it.

After any change near the receive switch or synthesizer, check transmit frequency, output and receive/transmit switching into a dummy load.
