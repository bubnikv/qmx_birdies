"""Collect raw IQ: 1 kHz jittered sweep of each band, then ~3 Hz slow tuning at selected spots."""
import sys, time, numpy as np
from qmx import *
NS = 12288; SETTLE = 0.13
BANDS = {"60m": (5250e3, 5450e3), "40m": (7000e3, 7300e3), "30m": (10100e3, 10150e3),
         "20m": (14000e3, 14350e3), "17m": (18068e3, 18168e3), "15m": (21000e3, 21450e3)}
SLOW = [5369850, 5358000, 7155550, 7074000, 10131700, 10136000, 14074000, 14298400, 18068300, 18100000, 21166500, 21441300]

def run(q, dials, name):
    t0 = time.time(); meta, iq = [], np.empty((len(dials), NS), np.complex64)
    x0 = q.flags
    for i, d in enumerate(dials):
        p = q.tune(int(d)); iq[i] = q.grab(NS, SETTLE); meta.append((int(d), *p))
    np.savez(f"data/work/{name}.npz", meta=np.array(meta, float), iq=iq)
    print(f"{name}: {len(dials)} points {time.time()-t0:.0f}s xruns {q.flags-x0}", flush=True)

if __name__ == "__main__":
    rng = np.random.default_rng(1)
    want = sys.argv[1:]
    with QMX() as q:
        if not want or "sweep" in want:
            for b in ("30m", "20m", "40m", "17m", "60m", "15m"):
                lo, hi = BANDS[b]; d = np.arange(lo, hi + 1, 1000.0)
                run(q, d + rng.integers(-150, 151, len(d)), f"sweep_{b}")
        if not want or "slow" in want:
            for c in SLOW: run(q, c + 3 * np.arange(-25, 26), f"slow_{c}")
    print("DONE", flush=True)
