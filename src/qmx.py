"""QMX access: CAT on a USB CDC port, raw IQ over WDM-KS (no Windows mixer), 48k/24 bit.

Receive only: this module never sends a transmit command (TX/TQ1/KD/KY/TA).
Baseband: left=I, right=Q; the LO is 12 kHz below the dial in DIGI/USB.
"""
import os, threading, time
import numpy as np, serial, sounddevice as sd

FS = 48000

class QMX:
    def __init__(self, port="COM6"):
        self.s = serial.Serial(port, 115200, timeout=0.5)
        self.s.reset_input_buffer()
        self.saved = {k: self.ask(k) for k in ("FA", "FB", "FR", "MD", "Q9")}
        self.vfo = "FB" if self.saved["FR"] == "FR1" else "FA"
        if self.saved["Q9"] != "Q91":
            self.cmd("Q91")
        self.buf, self.n, self.flags = [], 0, 0
        self.dirty, self.normal, self.log = False, None, None; self.digi = self.saved["MD"] == "MD6"
        self.lock = threading.Condition()
        dev = next(i for i, d in enumerate(sd.query_devices())
                   if "QMX" in d["name"] and d["max_input_channels"] >= 2
                   and "WDM-KS" in sd.query_hostapis(d["hostapi"])["name"])
        self.st = sd.RawInputStream(device=dev, samplerate=FS, channels=2, dtype="int24",
                                    blocksize=0, latency="high", callback=self._cb)
        self.st.start()

    def _cb(self, data, frames, t, status):
        with self.lock:
            if status: self.flags += 1
            self.buf.append(bytes(data)); self.n += frames
            self.lock.notify_all()

    def cmd(self, c):
        self.s.write((c + ";").encode())

    def ask(self, c):
        self.s.reset_input_buffer(); self.cmd(c)
        return self.s.read_until(b";").decode(errors="replace").rstrip(";")

    def tune(self, hz):
        """Set the dial, wait for the readback, return (LO Hz exact, N, a, b, c)."""
        self._undo_pl()
        self.cmd(f"{self.vfo}{int(hz):011d}")
        for _ in range(20):
            if self.ask(self.vfo) == f"{self.vfo}{int(hz):011d}": break
            time.sleep(0.01)
        else: raise RuntimeError(f"dial did not reach {hz}")
        r = self.pll(); err = r[0] - (int(hz) - 12000)
        self._log("tune", hz, r, err)
        # firmware LO = dial - 12 kHz, single-precision rounding: within a few Hz
        if self.digi and abs(err) > 6: raise RuntimeError(f"firmware LO off by {err:.1f} Hz at {hz}: {r}")
        self.normal = r[1:]
        return r

    def set_pl(self, N, a, b, c):
        """Override the receive PLL until the next tune(). Returns (LO, N, a, b, c) read back."""
        self.s.reset_input_buffer(); self.dirty = True
        self.cmd(f"PL{N}|{a}|{b}|{c}"); time.sleep(.02)
        r = self.pll(); want = 25e6 * (a + b / c) / N
        self._log("PL", f"{N}|{a}|{b}|{c}", r, r[0] - want)
        if r[1] != N or abs(r[0] - want) > .01: raise RuntimeError(f"PL not accepted: asked {N}|{a}|{b}|{c}, radio has {r}")
        return r

    def _log(self, what, asked, r, err):
        """data/pll_settings_log.csv: every setting asked for and what the radio reported back"""
        if self.log is None:
            os.makedirs("data/work", exist_ok=True); fn = "data/pll_settings_log.csv"; new = not os.path.exists(fn); self.log = open(fn, "a", buffering=1)
            if new: self.log.write("time_s,command,request,LO_Hz,N,a,b,c,error_Hz\n")
        self.log.write(f"{time.time():.3f},{what},{asked},{r[0]:.4f},{r[1]},{r[2]},{r[3]},{r[4]},{err:.4f}\n")

    def rf_check(self, harmonic, clock=168e6 / 1444, n=24000):
        """PL; is firmware bookkeeping. Confirm the real LO: a known SMPS harmonic must sit at harmonic*clock-LO.
        Returns dB of the line over its surroundings (about 0 if the LO is not where PL; says)."""
        lo = self.pll()[0]; z = self.grab(n, .2); f = harmonic * clock - lo; t = np.arange(n) / 48007.4837; w = np.hanning(n)
        a = [abs(np.sum(z * w * np.exp(-2j * np.pi * (f + d) * t))) for d in (0, -61, 47, 83, -97, 131)]
        return 20 * np.log10(a[0] / np.median(a[1:]))

    def _undo_pl(self):
        """fw 1_04_007: a normal tune within the band does not rewrite the output divider, so after PL
        with another N the real LO is VCO/N_old while PL; reports the expected one. Put N back first."""
        if self.dirty:
            self.cmd("PL%d|%d|%d|%d" % self.normal); time.sleep(.02)
            if self.pll()[1] != self.normal[0]: raise RuntimeError("could not restore the PLL divider")
            self.dirty = False

    def pll(self):
        r = self.ask("PL")
        f, N, a, b, c = (int(x) for x in r[2:].split("|"))
        return 25e6 * (a + b / c) / N, N, a, b, c

    def grab(self, n, settle=0.15):
        """n fresh IQ samples, discarding `settle` seconds first."""
        with self.lock:
            self.buf, self.n = [], 0
            need = n + int(settle * FS)
            if not self.lock.wait_for(lambda: self.n >= need, timeout=need / FS + 3):
                raise RuntimeError("audio stalled")
            raw = b"".join(self.buf)
        a = np.frombuffer(raw, np.uint8).reshape(-1, 3)[: need * 2].astype(np.int32)
        v = ((a[:, 0] | a[:, 1] << 8 | a[:, 2] << 16) ^ 0x800000) - 0x800000
        z = (v[0::2] + 1j * v[1::2]).astype(np.complex64) / 8388608
        return z[-n:]

    def close(self):
        try:
            self.st.stop(); self.st.close()
        finally:
            self._undo_pl()
            for k in ("FA", "FB"): self.cmd(self.saved[k])
            if self.saved["Q9"] != "Q91": self.cmd(self.saved["Q9"])
            time.sleep(0.1); self.s.close()

    def __enter__(self): return self
    def __exit__(self, *a): self.close()

def spectrum(z, nfft=None):
    """Power spectrum in dBFS for a tone (Blackman-Harris), averaged over 50% overlap."""
    nfft = nfft or len(z)
    n = np.arange(nfft)
    w = sum(c * np.cos(2 * np.pi * k * n / nfft) for k, c in enumerate((.35875, -.48829, .14128, -.01168)))
    seg = [z[i:i + nfft] * w for i in range(0, len(z) - nfft + 1, nfft // 2)]
    P = np.mean([np.abs(np.fft.fft(s)) ** 2 for s in seg], 0) / w.sum() ** 2
    return np.fft.fftshift(np.fft.fftfreq(nfft, 1 / FS)), 10 * np.log10(np.fft.fftshift(P) + 1e-20)
