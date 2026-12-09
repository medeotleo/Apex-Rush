import numpy as np
from scipy import signal

def biquad_peak(f0, gain_db, q, sr):
    A = 10 ** (gain_db / 40); w0 = 2 * np.pi * f0 / sr; al = np.sin(w0) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w0), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w0), 1 - al / A]
    return np.array(b) / a[0], np.array(a) / a[0]

def compress(x, sr, thr_db=-26, ratio=5.0, att=0.004, rel=0.09, makeup_db=8):
    thr = 10 ** (thr_db / 20); ca = np.exp(-1 / (att * sr)); cr = np.exp(-1 / (rel * sr))
    env = np.zeros_like(x); e = 0.0; ax = np.abs(x)
    for i in range(len(x)):
        v = ax[i]; e = ca * e + (1 - ca) * v if v > e else cr * e + (1 - cr) * v; env[i] = e
    g = np.ones_like(x); m = env > thr
    g[m] = (env[m] / thr) ** (1 / ratio - 1)
    return x * g * 10 ** (makeup_db / 20)

def mulaw(x, bits=9, mu=255.0):
    y = np.sign(x) * np.log1p(mu * np.abs(x)) / np.log1p(mu)
    q = 2 ** (bits - 1); y = np.round(y * q) / q
    return np.sign(y) * ((1 + mu) ** np.abs(y) - 1) / mu

def radio_voice(x, sr, heavy=1.0, seed=1, noise=True, norm=True):
    rng = np.random.default_rng(seed)
    if norm: x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    sos = signal.butter(2, 330, 'highpass', fs=sr, output='sos'); x = signal.sosfilt(sos, x)
    sos = signal.butter(4, 3300, 'lowpass', fs=sr, output='sos'); x = signal.sosfilt(sos, x)
    for f0, g, q in ((1700, 4.5, 0.9), (900, 2.0, 1.0), (2700, 2.0, 1.2)):
        b, a = biquad_peak(f0, g, q, sr); x = signal.lfilter(b, a, x)
    x = compress(x, sr, makeup_db=7)
    x = np.tanh(x * (1.8 + 1.6 * heavy)) / np.tanh(1.8 + 1.6 * heavy)             # saturazione morbida
    # degrado da codec digitale: 8 kHz + quantizzazione mu-law
    y = signal.resample_poly(x, 8000, sr); y = mulaw(np.clip(y, -1, 1), bits=10 - int(2 * heavy)); x = signal.resample_poly(y, sr, 8000)
    x = x[: len(x)]
    # soffio di canale sotto la voce + qualche crepitio
    n = rng.standard_normal(len(x)); sos = signal.butter(2, [700, 3200], 'bandpass', fs=sr, output='sos'); n = signal.sosfilt(sos, n)
    n = n / np.max(np.abs(n)) * 0.035 * (0.6 + 0.8 * heavy)
    cr = np.zeros(len(x)); idx = rng.integers(0, len(x), int(len(x) / sr * 2.2 * heavy + 1)); cr[idx] = rng.uniform(-1, 1, len(idx)) * 0.12
    cr = signal.sosfilt(signal.butter(2, [900, 3400], 'bandpass', fs=sr, output='sos'), cr)
    if not noise: return x
    x = x + n + cr
    return x / (np.max(np.abs(x)) + 1e-9) * 0.85

def squelch_tail(sr, dur=0.16, seed=7):
    rng = np.random.default_rng(seed); t = np.arange(int(dur * sr)) / sr
    n = rng.standard_normal(len(t)); n = signal.sosfilt(signal.butter(2, [900, 3600], 'bandpass', fs=sr, output='sos'), n)
    n = n / np.max(np.abs(n)) * 0.22 * np.exp(-t / 0.05)
    return n
