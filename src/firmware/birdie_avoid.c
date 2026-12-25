#include "birdie_avoid.h"

#define REF_HZ      25000000u   /* TCXO */
#define MCLK_NUM    117u        /* I2S master clock = 25 MHz * 117 / 119 */
#define MCLK_DEN    119u
#define TIMER_HZ    168000000u  /* clock of the PWM timer */
#define P_REF       300u        /* LO harmonics that still give audible birdies, by family */
#define P_MCLK      60u
#define P_MIX       100u        /* 25 MHz mixed with j * (MCLK / 4) */
#define J_MIX       8u
#define P_SUPPLY    9u          /* odd only */
#define GUARD_HZ    40          /* rounding of the LO, times p, is added to this */

/* a * 2^32 / b for a < b */
static uint32_t frac32(uint32_t a, uint32_t b) { return (uint32_t)(((uint64_t)a << 32) / b); }

/* Weight of a 25 MHz line by LO harmonic, roughly its measured level: 8 = strong ... 2 = weak */
static uint32_t weight(uint32_t p) { return p <= 60 ? 8 : p <= 130 ? 5 : 2; }

/* Is +d or -d inside centre +- half? All in units of clock / 2^32. */
static int hit(int32_t d, int32_t centre, uint32_t half)
{
    return (uint32_t)(d - centre) + half <= 2u * half || (uint32_t)(-d - centre) + half <= 2u * half;
}

typedef struct { int32_t centre; uint32_t half; uint32_t per_hz; } window;

static window make_window(int32_t f_lo, int32_t f_hi, uint32_t clock_num, uint32_t clock_den)
{
    /* 2^32 / clock is 171.8 for 25 MHz: keep 8 more bits */
    window w;
    int64_t k = (int64_t)(((uint64_t)clock_den << 40) / clock_num);
    w.centre = (int32_t)(((f_lo + f_hi) / 2 * k) >> 8);
    w.half = (uint32_t)((((f_hi - f_lo) / 2 + GUARD_HZ) * k) >> 8);
    w.per_hz = (uint32_t)(k >> 8) + 1u;
    return w;
}

uint32_t ba_cost(uint32_t lo_hz, int32_t f_lo, int32_t f_hi, uint32_t give_up)
{
    uint32_t cost = 0, p, j, x;
    window v = make_window(f_lo, f_hi, REF_HZ, 1);
    const uint32_t w = frac32(lo_hz % REF_HZ, REF_HZ);

    /* 25 MHz harmonics. The LO is taken as known to 1 Hz: the window grows by p / 2 Hz. */
    for (p = 1, x = w; p <= P_REF; ++p, x += w) {
        if (hit((int32_t)x, v.centre, v.half + p * v.per_hz / 2)) { cost += weight(p); if (cost >= give_up) return cost; }
    }
    /* 25 MHz mixed with the audio modulator clock: a fixed offset j * 25 MHz * 117 / 476 */
    {
        const uint32_t m = frac32(MCLK_NUM, 4u * MCLK_DEN);
        for (p = 1, x = w; p <= P_MIX; ++p, x += w) {
            uint32_t jm = m;
            for (j = 1; j <= J_MIX; ++j, jm += m) {
                if (hit((int32_t)(x - jm), v.centre, v.half) || hit((int32_t)(x + jm), v.centre, v.half)) cost += 1;
            }
            if (cost >= give_up) return cost;
        }
    }
    /* I2S master clock harmonics */
    {
        const uint32_t num = REF_HZ / 1000u * MCLK_NUM;                 /* MCLK = num * 1000 / 119 Hz */
        const uint64_t r = ((uint64_t)lo_hz * MCLK_DEN) % ((uint64_t)num * 1000u);
        const uint32_t wm = (uint32_t)((r << 32) / ((uint64_t)num * 1000u));
        v = make_window(f_lo, f_hi, REF_HZ / MCLK_DEN * MCLK_NUM, 1);
        for (p = 1, x = wm; p <= P_MCLK; ++p, x += wm) {
            if (hit((int32_t)x, v.centre, v.half + p * v.per_hz / 2)) { cost += 5; if (cost >= give_up) return cost; }
        }
    }
    return cost;
}

ba_result ba_choose_lo(const ba_request *rq)
{
    ba_result best;
    int32_t s;
    best.shift_hz = 0;
    best.cost = best.cost0 = 0xffffffffu;
    for (s = 0; s <= rq->max_shift; s += rq->step) {
        int sign;
        for (sign = 1; sign >= -1; sign -= 2) {
            const int32_t t = s * sign, c = rq->if_hz - t;              /* the dial seen from the LO */
            const uint32_t cost = ba_cost((uint32_t)(rq->dial_hz - c), c + rq->lo_edge, c + rq->hi_edge, best.cost);
            if (s == 0) best.cost0 = cost;
            if (cost < best.cost) { best.cost = cost; best.shift_hz = t; }
            if (best.cost == 0) return best;
            if (s == 0) break;
        }
    }
    return best;
}

uint32_t ba_choose_pwm(uint32_t lo_hz, int32_t f_lo, int32_t f_hi, uint32_t nominal, uint32_t max_change)
{
    uint32_t k;
    for (k = 0; k <= 2u * max_change; ++k) {
        const uint32_t n = (k & 1u) ? nominal + (k + 1u) / 2u : nominal - k / 2u;   /* 0, +1, -1, +2, -2 ... */
        const uint32_t w = (uint32_t)(((((uint64_t)lo_hz * n) % TIMER_HZ) << 32) / TIMER_HZ);
        const window v = make_window(f_lo, f_hi, TIMER_HZ, n);
        uint32_t p, x;
        for (p = 1, x = w; p <= P_SUPPLY; p += 2u, x += 2u * w) {
            if (hit((int32_t)x, v.centre, v.half)) break;
        }
        if (p > P_SUPPLY) return n;
    }
    return nominal;
}
