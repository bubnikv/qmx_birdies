# Plan: birdie suppressor and band noise

**Status: planned on 26 December 2026, not started.** Waiting for a radio with an antenna. How the suppressor works today: [SUPPRESSOR.md](SUPPRESSOR.md).

**Answer:** keep subtracting invisible birdies, as long as they are proven to be there. The suppressor already checks that. What needs work is how it behaves when a strong station covers a birdie.

## Findings (calculated or simulated, no antenna yet)
- **Today's limit:** a line is subtracted only if it exceeds 4 sigma of its own measuring error. After about 13 s that is 2 dB above the noise in 1 Hz; after 1 s it is about 13 dB.
- **Visible or audible:** only from roughly 20 dB above the noise in 1 Hz (SDRIAK's default waterfall resolves about 20 Hz; the ear is similar).
- **Real band noise hides many birdies.** On 40m about 3.4 per dial are visible with the dummy load, about 3.2 at a quiet rural site and 0.8 in a residential area. On 15m: 5.6, 5.6 and 2.2.
- **Subtracting invisible ones costs almost nothing:** about 0.1 Hz of noise per line. A higher limit would not protect real carriers either, because a strong carrier exceeds any limit.
- **The gain is small too:** nothing for speech, a few dB at most in a 50 Hz CW filter, more for a zoomed waterfall and very slow digital modes.
- **The real weakness:** speech 40 dB above the noise misleads the tuning. In a simulation of one line, birdies came back in the speech pauses, and a false tone about 19 dB above the noise in 1 Hz appeared where there was no birdie. It fades within some tens of seconds.

## Changes
1. **Reproduce first:** feed the real C++ code with recorded birdies plus added noise and speech. If the weakness does not show there, stop here.
2. **Learn only when it is quiet:** for each line, track the quiet noise level around it, and slow the tuning in proportion when the present noise is higher.
3. **Honest error per line:** carry the measuring error along with each amplitude, and compare the amplitude with that instead of the momentary noise. A known birdie then stays subtracted under speech.
4. **Fade instead of switch:** bring a line in and out smoothly around the limit, so nothing clicks or flickers.
5. **Keep the limit at 4 sigma.** No "visible only" option.
6. **Show it in SDRIAK's menu:** lines listed, proven, and strong enough to be visible.

## Tests
7. Cases: no birdie, weak and strong birdie; quiet, rural and residential noise; speech with pauses, CW, FT8, a carrier 0.1 and 1 Hz away, retuning during speech.
8. Pass if: no false tone above the noise in 1 Hz; in speech pauses, proven visible birdies stay below the visible limit; the existing tests and the 90 s recordings are no worse; CPU stays below 1 % of a core.
9. **With your antenna, receive only:** about 20 minutes on 40, 20 and 15m, suppressor off and on. This also gives the true band noise.

## Files
- `src/cpp/BirdieSuppressor.h` and `.cpp`, `tests.cpp`, `docs/SUPPRESSOR.md`; the same class, its tests and the menu in SDRIAK's `qmx_source`.

## Open
- Steps 1 to 8 need no antenna, but the benefit on a real band stays unproven until step 9.
- Is step 6 wanted?
- The numbers of birdies per dial use the highest level ever measured for each line and assumed band noise (ITU-R P.372), so they are estimates.
