"""Synthesises the per-era notice sounds (played when a notice card appears):
  notice_1919.wav    a telegraph sounder clicking out a short burst
  notice_2019.wav    a cable-news whoosh with a soft low hit
  notice_modern.wav  a two-tone phone notification ping
Run:  python tools/eras/make_notice_sounds.py
"""
import os
import wave

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SR = 44100


def save(name, sig, peak=0.4):
    # peaks set per sound so all three land near -23 LUFS (the clicks are peaky, the ping is dense)
    sig = np.clip(sig / max(1e-6, np.max(np.abs(sig))) * peak, -1, 1)
    pcm = (sig * 32767).astype(np.int16)
    with wave.open(os.path.join(ROOT, "assets/audio/sfx", name), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(pcm.tobytes())


def telegraph():
    rng = np.random.default_rng(7)
    out = np.zeros(int(SR * 0.62))
    t = 0.02
    # a sounder: each key-down and key-up is a sharp wooden click (down louder than up)
    for dur in (0.05, 0.05, 0.13, 0.05, 0.13, 0.05):
        for amp, at in ((1.0, t), (0.55, t + dur)):
            i = int(at * SR)
            n = int(0.018 * SR)
            k = np.arange(n) / SR
            click = (rng.normal(0, 1, n) * np.exp(-k * 420) + np.sin(2 * np.pi * 1850 * k) * np.exp(-k * 260) * 0.8) * amp
            out[i:i + n] += click[:len(out) - i]
        t += dur + 0.045
    return out


def whoosh():
    rng = np.random.default_rng(3)
    n = int(SR * 0.5)
    k = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    # sweep a simple one-pole low-pass up then down for the whoosh
    cut = 0.02 + 0.25 * np.sin(np.pi * np.clip(k / 0.45, 0, 1)) ** 2
    y = np.zeros(n)
    for i in range(1, n):
        y[i] = y[i - 1] + cut[i] * (noise[i] - y[i - 1])
    env = np.sin(np.pi * np.clip(k / 0.45, 0, 1)) ** 1.5
    hit = np.sin(2 * np.pi * 110 * k) * np.exp(-np.maximum(0, k - 0.18) * 9) * (k > 0.18)
    return y * env * 0.8 + hit * 0.5


def ping():
    n = int(SR * 0.55)
    k = np.arange(n) / SR
    a = np.sin(2 * np.pi * 1318.5 * k) * np.exp(-k * 9) * (k < 0.5)
    k2 = np.maximum(0, k - 0.11)
    b = np.sin(2 * np.pi * 1760.0 * k2) * np.exp(-k2 * 7) * (k >= 0.11)
    soft = 1.0 - np.exp(-k * 400)
    return (a * 0.8 + b) * soft


if __name__ == "__main__":
    save("notice_1919.wav", telegraph(), 0.80)
    save("notice_2019.wav", whoosh(), 0.36)
    save("notice_modern.wav", ping(), 0.22)
    print("notice sounds written")
