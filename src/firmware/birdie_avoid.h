/* Birdie avoidance for the QMX firmware. C99, integers only, no heap, no library calls.
 *
 * The receiver's birdies are at f = +-(p*LO - F), F being a multiple of an internal clock. "How far is p*LO from the
 * nearest multiple of F" needs no division: with w = LO/F in units of 2^-32 cycles, (int32_t)(p*w) is that distance
 * in units of F/2^32, because the 32-bit addition wraps. One addition per LO harmonic.
 *
 * All clocks derive from the TCXO, so its error cancels and nothing has to be calibrated.
 */
#ifndef BIRDIE_AVOID_H
#define BIRDIE_AVOID_H
#include <stdint.h>

typedef struct {
    int32_t dial_hz;    /* wanted zero beat frequency (carrier) */
    int32_t if_hz;      /* nominal dial - LO: 12000 */
    int32_t lo_edge;    /* passband relative to the dial, e.g. USB +150..+3050, LSB -3050..-150, CW 500..900 */
    int32_t hi_edge;
    int32_t max_shift;  /* largest |shift|, e.g. 2000 */
    int32_t step;       /* e.g. 50 */
} ba_request;

typedef struct {
    int32_t shift_hz;   /* LO = dial - if_hz + shift_hz; the digital mixer runs at if_hz - shift_hz */
    uint32_t cost;      /* 0: no birdie expected in the passband */
    uint32_t cost0;     /* the same without a shift */
} ba_result;

/* Cost of one LO: sum of the weights of the birdies between f_lo and f_hi (Hz from the LO; negative = below the LO). */
uint32_t ba_cost(uint32_t lo_hz, int32_t f_lo, int32_t f_hi, uint32_t give_up);

/* Smallest shift without a birdie, else the shift with the least cost. */
ba_result ba_choose_lo(const ba_request *rq);

/* Timer counts for the switching supplies: the value nearest to nominal that keeps the supply harmonics (LO harmonics
 * 1, 3, 5, 7, 9) out of f_lo..f_hi. Returns nominal if there is none within +-max_change. */
uint32_t ba_choose_pwm(uint32_t lo_hz, int32_t f_lo, int32_t f_hi, uint32_t nominal, uint32_t max_change);

#endif
