"""Synthesises assets/audio/sfx/gramophone_crackle.wav: an 8-second loop of shellac-record surface noise
(soft filtered hiss, a slow once-per-turn thump, sparse pops and crackles). Played under the music in 1919.
Run:  python tools/eras/make_crackle.py
"""
import os
import wave

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "audio", "sfx", "gramophone_crackle.wav")
SR = 22050
DUR = 8.0


def main() -> None:
    rng = np.random.default_rng(1919)
    n = int(SR * DUR)
    t = np.arange(n) / SR
    # Hiss: white noise through a gentle band-pass (one-pole high and low pass)
    w = rng.normal(0.0, 1.0, n)
    lp = np.zeros(n)
    a = 0.35
    for i in range(1, n):
        lp[i] = lp[i - 1] + a * (w[i] - lp[i - 1])
    hp = lp - np.convolve(lp, np.ones(64) / 64.0, mode="same")
    hiss = hp * 0.035
    # Rumble: a soft thump once per turn of a 78 rpm record (0.77 s)
    turn = 60.0 / 78.0
    phase = (t % turn) / turn
    thump = np.exp(-phase * 40.0) * np.sin(2 * np.pi * 38.0 * t) * 0.05
    # Crackle: sparse clicks with fast decay, a few louder pops
    crack = np.zeros(n)
    for _ in range(int(DUR * 55)):
        pos = rng.integers(0, n - 200)
        amp = rng.uniform(0.05, 0.22) * (3.0 if rng.random() < 0.06 else 1.0)
        ln = rng.integers(20, 120)
        env = np.exp(-np.arange(ln) / rng.uniform(3.0, 18.0))
        crack[pos:pos + ln] += amp * env * rng.choice([-1.0, 1.0]) * rng.normal(1.0, 0.3, ln)
    sig = hiss + thump + crack
    # Seamless loop: crossfade the last 0.2 s into the start
    xf = int(0.2 * SR)
    ramp = np.linspace(0.0, 1.0, xf)
    sig[:xf] = sig[:xf] * ramp + sig[-xf:] * (1.0 - ramp)
    sig = sig[:-xf]
    sig = np.clip(sig / max(1e-6, np.max(np.abs(sig))) * 0.8, -1.0, 1.0)
    pcm = (sig * 32767).astype(np.int16)
    with wave.open(OUT, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(pcm.tobytes())
    print("wrote", OUT, len(pcm) / SR, "s")


if __name__ == "__main__":
    main()
