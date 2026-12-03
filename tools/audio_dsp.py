"""Small numpy-only DSP kit shared by tools/make_ui_sounds.py and tools/make_ambience.py (no scipy needed).

Also a measuring tool, the numbers used to judge UI sounds (duration, sample peak, power-weighted spectral
centroid of the mono mix, share of power above 2 kHz and 6 kHz, short loudness):
    python tools/audio_dsp.py measure assets/audio/sfx/ui_click.wav [more.wav ...]
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np

SR = 44100


# ---------------------------------------------------------------- file io

def read_wav(path):
    """-> (float array (n, ch) in -1..1, sample rate)"""
    with wave.open(path, "rb") as w:
        n, ch, sr, sw = w.getnframes(), w.getnchannels(), w.getframerate(), w.getsampwidth()
        raw = w.readframes(n)
    if sw == 2:
        d = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        i = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        i = np.where(i >= 1 << 23, i - (1 << 24), i)
        d = i.astype(np.float64) / float(1 << 23)
    elif sw == 4:
        d = np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0
    else:
        raise ValueError("unsupported sample width %d" % sw)
    return d.reshape(-1, ch), sr


def decode(path, sr=SR, ch=2):
    """Any file ffmpeg reads -> float array (n, ch)."""
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-acodec", "pcm_f32le",
                          "-ar", str(sr), "-ac", str(ch), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(out, dtype=np.float32).astype(np.float64).reshape(-1, ch)


def stereo(x):
    x = np.asarray(x, dtype=np.float64)
    return np.stack([x, x], axis=1) if x.ndim == 1 else x


def write_wav(path, x, sr=SR):
    """float (n,) or (n, 2) -> 16-bit stereo PCM WAV (silence stays digital zero)."""
    x = stereo(x)
    pcm = np.clip(np.round(x * 32767.0), -32768, 32767).astype("<i2")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(pcm.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- filters

def svf(x, fc, q=0.7071, mode="lp", sr=SR):
    """Topology-preserving state-variable filter (Zavalishin). fc may be a per-sample array (sweeps)."""
    x = np.asarray(x, dtype=np.float64)
    n = len(x)
    fc = np.broadcast_to(np.asarray(fc, dtype=np.float64), (n,))
    g = np.tan(np.pi * np.clip(fc, 5.0, sr * 0.45) / sr)
    k = 1.0 / q
    a1 = 1.0 / (1.0 + g * (g + k))
    a2 = g * a1
    a3 = g * a2
    xs, A1, A2, A3 = x.tolist(), a1.tolist(), a2.tolist(), a3.tolist()
    lp, bp = [0.0] * n, [0.0] * n
    ic1 = ic2 = 0.0
    for i in range(n):
        v3 = xs[i] - ic2
        v1 = A1[i] * ic1 + A2[i] * v3
        v2 = ic2 + A2[i] * ic1 + A3[i] * v3
        ic1 = 2.0 * v1 - ic1
        ic2 = 2.0 * v2 - ic2
        lp[i] = v2
        bp[i] = v1
    lp, bp = np.array(lp), np.array(bp)
    if mode == "lp":
        return lp
    if mode == "bp":       # unity gain at the centre
        return bp * k
    if mode == "hp":
        return x - k * bp - lp
    raise ValueError(mode)


BUTTER_Q = {1: [], 2: [0.7071], 4: [0.5412, 1.3066], 6: [0.5176, 0.7071, 1.9319]}


def lowpass(x, fc, order=4):
    for q in BUTTER_Q[order]:
        x = svf(x, fc, q, "lp")
    return x


def highpass(x, fc, order=2):
    for q in BUTTER_Q[order]:
        x = svf(x, fc, q, "hp")
    return x


def fft_filter(x, hp=None, lp=None, order=2, sr=SR):
    """Zero-phase Butterworth-magnitude filtering in the frequency domain. Circular, which is exactly what a loop
    wants: filtering a whole loop this way leaves its wrap point seamless."""
    x = np.asarray(x, dtype=np.float64)
    n = x.shape[0]
    f = np.fft.rfftfreq(n, 1.0 / sr)
    h = np.ones_like(f)
    if lp:
        h *= 1.0 / np.sqrt(1.0 + (f / lp) ** (2 * order))
    if hp:
        with np.errstate(divide="ignore"):
            h *= 1.0 / np.sqrt(1.0 + (hp / np.maximum(f, 1e-3)) ** (2 * order))
    X = np.fft.rfft(x, axis=0)
    return np.fft.irfft(X * (h[:, None] if x.ndim == 2 else h), n=n, axis=0)


# ---------------------------------------------------------------- building blocks

def t_axis(dur, sr=SR):
    return np.arange(int(round(dur * sr))) / sr


def phase(freq, sr=SR):
    """Running phase for a (possibly gliding) frequency array."""
    return 2.0 * np.pi * np.cumsum(np.asarray(freq, dtype=np.float64)) / sr


def ramp_in(n, ms, sr=SR, delay_ms=0.0):
    """Raised-cosine onset (no zero-attack spike)."""
    t = np.arange(n) / sr * 1000.0 - delay_ms
    r = np.clip(t / max(ms, 1e-6), 0.0, 1.0)
    return 0.5 - 0.5 * np.cos(np.pi * r)


def ramp_out(n, ms, sr=SR):
    """Raised-cosine fade over the last `ms` so the file ends on true silence."""
    m = min(n, int(ms * sr / 1000.0))
    e = np.ones(n)
    if m > 0:
        e[n - m:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(1, m + 1) / m)
    return e


def decay(t, tau, start=0.0):
    return np.where(t >= start, np.exp(-np.maximum(0.0, t - start) / tau), 0.0)


def pan(x, p):
    """Constant-power pan, p in -1..1."""
    a = (p + 1.0) * np.pi / 4.0
    return np.stack([x * np.cos(a), x * np.sin(a)], axis=1)


def db(v):
    return 20.0 * math.log10(max(float(v), 1e-12))


def peak_db(x):
    return db(np.max(np.abs(x)))


# ---------------------------------------------------------------- loudness (ITU-R BS.1770 K-weighting)

def _biquad_mag(b, a, f, sr):
    z = np.exp(-1j * 2.0 * np.pi * f / sr)
    return np.abs((b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z))


def _k_mag(f, sr):
    # stage 1: high shelf (+4 dB above ~1.5 kHz), stage 2: high-pass at 38 Hz (pyloudnorm's parameters)
    A = 10 ** (4.0 / 40.0)
    w0 = 2 * np.pi * 1500.0 / sr
    al = np.sin(w0) / (2 * (1 / np.sqrt(2)))
    c = np.cos(w0)
    b = [A * ((A + 1) + (A - 1) * c + 2 * np.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c),
         A * ((A + 1) + (A - 1) * c - 2 * np.sqrt(A) * al)]
    a = [(A + 1) - (A - 1) * c + 2 * np.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * c),
         (A + 1) - (A - 1) * c - 2 * np.sqrt(A) * al]
    h1 = _biquad_mag(b, a, f, sr)
    w0 = 2 * np.pi * 38.0 / sr
    al = np.sin(w0) / (2 * 0.5)
    c = np.cos(w0)
    b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
    a = [1 + al, -2 * c, 1 - al]
    return h1 * _biquad_mag(b, a, f, sr)


def k_weight(x, sr=SR):
    x = stereo(x)
    pad = int(0.5 * sr)
    xp = np.concatenate([x, np.zeros((pad, x.shape[1]))])
    f = np.fft.rfftfreq(xp.shape[0], 1.0 / sr)
    y = np.fft.irfft(np.fft.rfft(xp, axis=0) * _k_mag(f, sr)[:, None], n=xp.shape[0], axis=0)
    return y


def max_loudness(x, win_s=0.1, sr=SR):
    """Loudest K-weighted window (LUFS-style units, channels summed). 0.4 s = EBU 'momentary'."""
    y = k_weight(x, sr)
    w = int(win_s * sr)
    if y.shape[0] < w:
        y = np.concatenate([y, np.zeros((w - y.shape[0], y.shape[1]))])
    e = np.cumsum(np.concatenate([np.zeros((1, y.shape[1])), y * y]), axis=0)
    ms = (e[w:] - e[:-w]) / w
    return -0.691 + 10.0 * math.log10(max(float(np.max(ms.sum(axis=1))), 1e-20))


def integrated_lufs(x, sr=SR):
    y = k_weight(x, sr)[: stereo(x).shape[0]]
    w, hop = int(0.4 * sr), int(0.1 * sr)
    blocks = np.array([(y[i:i + w] ** 2).mean(axis=0).sum() for i in range(0, max(1, y.shape[0] - w + 1), hop)])
    lk = -0.691 + 10 * np.log10(np.maximum(blocks, 1e-20))
    g = blocks[lk > -70.0]
    if g.size == 0:
        return -70.0
    rel = -0.691 + 10 * np.log10(g.mean()) - 10.0
    g2 = blocks[(lk > -70.0) & (lk > rel)]
    return -0.691 + 10 * np.log10(g2.mean())


# ---------------------------------------------------------------- measuring

def measure(x, sr=SR):
    x = stereo(x)
    m = x.mean(axis=1)
    P = np.abs(np.fft.rfft(m)) ** 2
    f = np.fft.rfftfreq(len(m), 1.0 / sr)
    tot = max(P.sum(), 1e-30)
    return {
        "dur": len(m) / sr,
        "peak": peak_db(x),
        "centroid": float((f * P).sum() / tot),
        "above2k": float(P[f > 2000].sum() / tot),
        "above6k": float(P[f > 6000].sum() / tot),
        "loud100": max_loudness(x, 0.1, sr),
        "attack_ms": 1000.0 * float(np.argmax(np.abs(x).max(axis=1))) / sr,
    }


def fmt_row(name, r):
    return "%-24s %6.3f s  %6.1f dBFS  %6.0f Hz  %4.0f%%  %4.0f%%  %6.1f  %5.1f" % (
        name, r["dur"], r["peak"], r["centroid"], 100 * r["above2k"], 100 * r["above6k"], r["loud100"], r["attack_ms"])


# L100ms: loudest 100 ms, K-weighted (LUFS-style). t_peak: ms from the start to the loudest sample.
HEADER = "%-24s %8s  %11s  %9s  %5s  %5s  %6s  %6s" % ("file", "dur", "peak", "centroid", ">2k", ">6k", "L100ms", "t_peak")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] != "measure":
        print(__doc__)
        sys.exit(1)
    print(HEADER)
    for p in sys.argv[2:]:
        x, sr = read_wav(p)
        print(fmt_row(os.path.basename(p), measure(x, sr)))
