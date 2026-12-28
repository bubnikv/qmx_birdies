# The noise of the audio clock

Why the QMX is noisier near 21.080, 21.315, 14.242, 14.058 and 28.103 MHz. Measured on one QMX (60 to 15 m, firmware 1_04_007) with a dummy load, 27 December 2026. New to the topic? [BIRDIES.md](BIRDIES.md) explains the receiver and its other birdies, and has a [glossary](BIRDIES.md#glossary).

**In short.** On some dials, such as 21.080 MHz, the QMX is noisier than on others. The noise comes mostly from the clock that drives the audio converters: its ticks are not perfectly regular. This is called *jitter*. The PLL inside the CPU that makes this clock, or its supply, is the most likely reason.

The steps below build on each other. Numbers for specialists are in [REPORT.md](REPORT.md#noise-bands-the-clock-itself).

## Step 1: where is the noise?
The receiver mixes the antenna signal with its local oscillator (LO), which runs 12 kHz below the dial. The mixer also responds near multiples of the LO: twice, three times … seven times its frequency.

A second clock runs in the radio, the *audio clock* (MCLK). It drives the chips that turn sound into numbers and back, at 24.58 MHz. It too has multiples. **Where a multiple of the LO meets a multiple of the audio clock, the receiver hears the audio clock.**

At dial 21.080 MHz the 7th multiple of the LO meets the 6th multiple of the clock:

![Where the noise is](fig/jitter_meeting.png)

The lower picture shows the average over the whole 48 kHz that the receiver sees. In the SSB passband alone, dial 21.074 MHz has about 4 dB of extra noise.

A perfect clock would give one single tone there. Instead there is a wide hill of noise, 6 dB high: four times the usual noise power. So the question is: *why does a clock make noise?*

## Step 2: what is jitter?
A clock is a signal that switches on and off regularly. In a real clock each switching moment, or *edge*, comes a tiny bit early or late, at random. That is jitter.

![What jitter is](fig/jitter_what.png)

On a spectrum display a perfect clock is one sharp line. With jitter, the line stands on a hill of noise. This is the hill the receiver hears.

## Step 3: why does such a small error matter?
We estimate the timing error at about 0.6 ns, less than a billionth of a second. One cycle of the clock takes 40.7 ns, so the error is only 1.5 % of a cycle. But the multiples are faster. For the 6th multiple the same 0.6 ns is 9 % of a cycle, for the 18th 27 %:

![The same delay disturbs a high multiple more](fig/jitter_multiples.png)

**So jitter disturbs all multiples at the same moment, and the higher ones more.** This is the fingerprint we looked for.

## Step 4: how did we test it?
At one dial near 21.080 MHz the receiver hears two multiples of the clock at once: the 6th (through 7 × LO) and the 18th (through 21 × LO). They land at different audio frequencies, so they can be told apart. We recorded both and compared their noise from moment to moment.

- **If the clock jitters,** the noise beside both must rise and fall together.
- **If each noise has a cause of its own,** there is no relation.

![The test](fig/jitter_together.png)

**What the percentages mean.** First we take only the *extra* noise, above that of a quiet dial. The percentage is the part of its power that moves together with the noise beside the other multiple, as jitter requires.

| Distance from the clock multiple | Part of the extra noise that is common | In words |
|---|---|---|
| 2 to 5 kHz | 59 % | more than half |
| 5 to 8 kHz | 64 % | |
| 8 to 11 kHz | 77 % | three quarters |
| 11 to 14 kHz | 81 % | |
| 14 to 17.5 kHz | 83 % | |
| 17.5 to 21 kHz | 89 % | |
| 21 to 25 kHz | 95 % | nearly all |

*Example:* 59 % means that of 100 parts of extra noise, 59 follow the common rhythm and 41 do not.

*Can the test fool us?* We fed it with computer-made noise. Without jitter it showed 0 to 1 %. With 40 % jitter it showed about 38 %. So it works, and the values are good to roughly 10 percentage points.

**Result: most of the noise comes from the audio clock's jitter.** The rest, mainly close to the multiple, seems to come from small changes in the clock's *strength*. We cannot explain that part.

## Step 5: does this explain the noise on all dials?
If the explanation is right, the noise hills must stand exactly where multiples of the LO and of the clock meet, and nowhere else. The *places* follow from the clock frequencies alone. Only the height, the width and the shape of the hills had to be taken from measurements. We took them from one pass through the bands. The dots are a second pass, half an hour later and at other dials, which the calculation had never seen:

![Expected and measured noise at every dial](fig/jitter_bands.png)

| Band | Part of the ups and downs explained | The same with a wrong clock, 0.6 % too low / 0.5 % too high |
|---|---|---|
| 60 m | 89 % | 39 / 26 % |
| 40 m | 88 % | 4 / 60 % |
| 20 m | 98 % | 1 / 18 % |
| 17 m | 79 % | 0 / 19 % |
| 15 m | 95 % | 0 / 0 % |

100 % would mean that the calculation follows every rise and fall of the noise. On 30 m there is no hill, so nothing to explain. The wrong clock is a cross-check: a calculation that can be bent to fit anything would do well there too.

**A closer look at four hills.** Each picture shows what the receiver sees at 100 neighbouring dials. One row is one dial; from left to right are the 48 kHz around the LO. Darker means more noise. Left is the measurement, right the calculation with the sources:

![What the receiver sees around four meeting points](fig/jitter_maps.png)

- **Wide blue bands:** the noise hills of the audio clock. The orange marks show the path of the clock multiple itself.
- **Single dark dots, left:** birdies. They move so fast with the dial that each row shows them at another place. Right, the strongest are drawn as black lines. *Solid:* multiples of the 25 MHz reference. *Dashed:* mixtures of 25 MHz with the clock.
- **Dotted diagonals:** the supply converters. They sit at a fixed radio frequency, like a station.
- **A pale stripe** runs through three of the four hills. Step 6 explains it.

**Do mixtures of 25 MHz and the clock make noise bands too?** No. They make lines only. At 65 places where such a mixture should be received, the noise is within 0.25 dB of the calculation without it, on average 0.01 dB above. The 25 MHz reference alone (black triangles) makes no noise hill either.

*Not explained:* a small rise of about 0.6 dB near 18.14 MHz, and hills up to 1.8 dB higher than calculated at 7.241 MHz and 1.4 dB at 14.058.

## Step 6: what makes the clock jitter?
The CPU makes the audio clock from the radio's 25 MHz reference, with a circuit called a *PLL*. An oscillator inside the CPU runs freely at about 172 MHz. A comparator checks it against the reference 1.47 million times per second and corrects it. Between two checks the oscillator is on its own and can wander a little.

![How the CPU makes the audio clock](fig/jitter_path.png)

There are three suspects: the oscillator itself (1), its supply (2) and the output stage (3).

**The pale stripe is a clue.** Right beside the clock multiple the noise is *weaker* than 20 kHz away:

![Less noise right beside the clock line](fig/jitter_dip.png)

**Where do you hear it?** Not at the centre of the hill. The gap belongs to the clock line, and this line moves through the waterfall many times faster than the dial. In the headphones you hear only a strip 12 to 15 kHz above the LO. The next picture shows three dials near 21.315 MHz, where the line moves 15 times as fast as the dial:

![Where you hear the gap](fig/jitter_dial.png)

1. Dial at the meeting point: the clock line and its gap are near the centre of the waterfall. You listen beside them, and hear much noise.
2. Dial 0.9 kHz higher: the clock line has moved 13 kHz, into the strip that you hear. The noise is about 2 dB weaker.
3. Dial 2 kHz higher: the clock line has left the waterfall. You hear much noise again.

So by ear, one hill seems to have two tops. At 21.080 and 28.103 MHz the line moves only 7 times as fast, and the gap is expected about 2 kHz above the centre.

**How is the blue curve calculated?** For every point of the waterfall, take its distance *v* from the clock line and multiply three factors:

| Factor | Formula | Meaning |
|---|---|---|
| Hill | 1 / (1 + (v/h)²) | the noise is strongest near the line |
| Gap | v² / (v² + w²) | the PLL has corrected the noise close to the line; one part of the noise has no gap |
| Edge | 1 / (1 + (f/e)²) | the receiver weakens this noise towards the edges of the waterfall; f is the distance from the LO |

Then add the normal noise floor. The *place* comes from the clocks alone. The height, the widths *h*, *w* and *e*, and the part without a gap are fitted to one pass of measurements, and the dots are from the other. Here *w* is about 15 kHz.

**Why is there a gap?** This is what a PLL does. Slow wandering of the oscillator is noticed by the comparator and corrected. Slow wandering is the noise *close* to the clock line, so there it gets weaker. Fast wandering is over before the correction comes, so further away the noise stays.

The comparator can only correct what happens inside its loop: in the oscillator, whatever the reason, including a restless supply. An error added later, in the output stage, would not be corrected and would leave no stripe. **So the oscillator or its supply is the likely source, and the output stage is not the main one.** Oscillator and supply still look the same from outside.

*A caution:* the 4th multiple, near dial 14.058 MHz, shows no stripe along its own path. The faint one in the picture seems to belong to the 12th multiple, which is received at the same dial. We do not know why the 4th has none.

## Step 7: can other parts of the radio disturb the clock?
Yes. We looked beside the clock's multiples for three known frequencies and found all of them: the comparator's 1.47 MHz, the supply converters at 116.3 kHz, and a timer in the CPU at 58.3 kHz.

![Known disturbances beside the clock](fig/jitter_lines.png)

Each dot is one line found, above or below the multiple; most multiples therefore have two. *Higher* means stronger compared with the clock multiple beside it.

The points scatter, but they climb towards higher multiples, roughly along the orange line. By step 3, this is the sign of a *timing* error. If only the clock's strength changed, they would follow the flat dashed line.

These disturbances shift the clock by only 0.01 to 0.04 ns, against about 0.6 ns for the noise. **So they are not the noise.** But they show that other circuits can reach the clock, which is why [better filtering of its supply](HARDWARE.md#mod-l) is worth a try.

## What does not matter
| We changed | Noise changed by |
|---|---|
| CPU load: about 1,000 CAT queries per second | 0.01 dB, less than we can measure |
| 9 V battery supply instead of 12 V; backlight off (at 14.062 MHz) | at most 0.2 dB |
| Warm-up over 96 minutes (at 21.315 MHz) | at most 0.4 dB |

## What next?
Other PLL settings in the firmware, a look at the clock with a second receiver, or one capacitor at the PLL's supply could find the guilty part: [job 7](HANDOFF.md#job7).

| To … | Read |
|---|---|
| test it on your radio, also with a tinySA | [HANDOFF.md, job 7](HANDOFF.md#job7) |
| change the hardware | HARDWARE.md: [L](HARDWARE.md#mod-l), a capacitor; [F and M](HARDWARE.md#mod-m), slower edges or an own oscillator |
| change the firmware | [FIRMWARE_PROPOSAL.md, audio PLL](FIRMWARE_PROPOSAL.md#audio-pll) |
| check the numbers | [REPORT.md](REPORT.md#noise-bands-the-clock-itself) |
