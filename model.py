"""Clock-based birdie model for the QMX: every line is  f = +-(p*LO - F), F built from TCXO-locked clocks."""
import numpy as np
REF=25e6
FMOD=REF/17*117/28            # 6.144958 MHz PCM1804 modulator clock (SCKI/4)
FS=FMOD/128                   # 48007.484 Hz true sample rate
PWM=168e6/1444                # 116343.490 Hz SMPS
TIM=168e6/2880                # 58333.333 Hz timer
def wrap(f): return (f+FS/2)%FS-FS/2
N=8192; _n=np.arange(12288)
_w=sum(c*np.cos(2*np.pi*k*_n/12288) for k,c in enumerate((.35875,-.48829,.14128,-.01168))); _w/=_w.sum()
def amp(z,f):
    """dBFS of a tone at f (Hz, or array), full 12288-sample dwell"""
    f=np.atleast_1d(f); E=np.exp(-2j*np.pi*np.outer(f/FS,_n)); return 20*np.log10(abs(E@(z*_w))+1e-12)
