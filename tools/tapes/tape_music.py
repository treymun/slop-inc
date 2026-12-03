"""The symptom tapes' own score: generated with the ElevenLabs music API, then aged like a worn VHS soundtrack
(heavy wow and flutter, slow pitch sag, band-limit, saturation, hiss, crackle) and made to loop seamlessly.

Usage:  python tools/tapes/tape_music.py <path-to-key-file> [name ...]
Writes assets/tapes/music_<name>.ogg. Raw generations are kept in art_src/tapes/music_raw/ (regenerate by deleting).
Deliberately unlike the game's soundtrack (dark ambient synth, tense electronics, cinematic percussion): this is
a haunted home-video sound - a detuned music box, warped piano, tape-stretched choir.
"""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RAW = os.path.join(ROOT, "art_src", "tapes", "music_raw")
OUT = os.path.join(ROOT, "assets", "tapes")
SR = 44100
CROSS = 4.0

TRACKS = {
    # tapes 1-15 (milder symptoms)
    "lullaby": ("Deeply unsettling found-footage horror underscore: a slow detuned music box lullaby that keeps "
                "slightly falling out of tune, a warped felt piano answering in a minor key, a soft low drone underneath, "
                "faint tape-stretched choir pads, long silences between phrases, intimate and wrong like an old home "
                "video, no drums, no vocals with words, 58 bpm, loopable", 72000),
    # tapes 16-30 (lethal symptoms)
    "dread": ("Super ominous found-footage horror underscore: a deep sub-bass drone that slowly swells, a muffled heartbeat "
              "thud, a music box melody slowed down and pitched low until it groans, scraping bowed metal, distant "
              "reversed choir breaths, dissonant clusters that never resolve, suffocating and dreadful, no drums, no vocals "
              "with words, very slow, loopable", 72000),
}


def gen(key, prompt, ms, dest):
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128",
        data=json.dumps({"prompt": prompt, "music_length_ms": ms}).encode(), method="POST",
        headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=400) as r, open(dest, "wb") as f:
            f.write(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}")


def decode(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def fft_filter(a, lo=None, hi=None, order=2):
    n = a.shape[0]
    f = np.fft.rfftfreq(n, 1.0 / SR)
    g = np.ones_like(f)
    if hi:
        g *= 1.0 / np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        g *= 1.0 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    out = np.empty_like(a)
    for c in range(a.shape[1]):
        out[:, c] = np.fft.irfft(np.fft.rfft(a[:, c]) * g, n)
    return out


def age(x, seed):
    """Worn-tape treatment: wow/flutter + pitch sag, narrowed stereo, band-limit, saturation, hiss, crackle."""
    rng = np.random.default_rng(seed)
    n = x.shape[0]
    t = np.arange(n) / SR
    # wow (slow), flutter (fast) and an occasional deeper sag, like a stretched tape
    sag = np.zeros(n)
    for _ in range(4):
        c = rng.uniform(5, t[-1] - 5)
        sag += -0.012 * np.exp(-((t - c) / rng.uniform(0.6, 1.4)) ** 2)
    rate = 1.0 + 0.0045 * np.sin(2 * np.pi * 0.37 * t + 1.0) + 0.0012 * np.sin(2 * np.pi * 5.7 * t) + sag
    src = np.clip(np.cumsum(rate) - rate[0], 0, n - 1)
    y = np.stack([np.interp(src, np.arange(n), x[:, c]) for c in range(2)], -1)
    mid = y.mean(1, keepdims=True)
    y = mid + (y - mid) * 0.45
    # slow "camcorder AGC" so quiet passages never fall silent (hovers are short)
    win = int(1.5 * SR)

    def movavg(v, w):
        c = np.cumsum(np.concatenate([np.full(w // 2, v[0]), v, np.full(w - w // 2, v[-1])]))
        return (c[w:] - c[:-w])[:len(v)] / w

    env = np.sqrt(movavg((y ** 2).mean(1), win) + 1e-9)
    gain = movavg(np.clip(0.16 / env, 0.6, 7.0), win)[:, None]
    y = y * gain
    y = fft_filter(y, lo=70, hi=6500, order=2)
    y = np.tanh(y * 1.8) / 1.8
    hiss = fft_filter(rng.standard_normal((n, 2)).astype(np.float32), lo=500, hi=9000) * 0.010
    crackle = (rng.random((n, 1)) < 0.00025) * rng.uniform(-0.25, 0.25, (n, 1))
    return (y + hiss + crackle).astype(np.float32)


def trim_silence(x, thr=0.012, keep=0.7, min_gap=2.0):
    """Cut long near-silent gaps down to a short pause (crossfaded), so every moment of the loop has sound."""
    blk = int(0.1 * SR)
    nb = x.shape[0] // blk
    rms = np.sqrt((x[:nb * blk] ** 2).mean(1).reshape(nb, blk).mean(1))
    quiet = rms < thr
    out, i, cut = [], 0, 0
    fade = int(0.08 * SR)
    pos = 0
    while i < nb:
        if quiet[i]:
            j = i
            while j < nb and quiet[j]:
                j += 1
            if (j - i) * 0.1 >= min_gap:
                a0 = i * blk + int(keep * SR / 2)
                b0 = j * blk - int(keep * SR / 2)
                out.append(x[pos:a0])
                pos = b0
                cut += b0 - a0
            i = j
        else:
            i += 1
    out.append(x[pos:])
    y = out[0]
    for seg in out[1:]:
        if len(y) > fade and len(seg) > fade:
            t = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
            y = np.concatenate([y[:-fade], y[-fade:] * (1 - t) + seg[:fade] * t, seg[fade:]])
        else:
            y = np.concatenate([y, seg])
    if cut:
        print(f"  trimmed {cut / SR:.1f}s of silence")
    return y


def make_loop(x):
    n = int(CROSS * SR)
    tt = np.linspace(0.0, 1.0, n, dtype=np.float32)[:, None]
    loop = x[n:].copy()
    loop[-n:] = x[-n:] * np.cos(tt * np.pi / 2) ** 2 + x[:n] * np.sin(tt * np.pi / 2) ** 2
    return loop


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    only = set(sys.argv[2:])
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for name, (prompt, ms) in TRACKS.items():
        if only and name not in only:
            continue
        mp3 = os.path.join(RAW, f"{name}.mp3")
        if not os.path.exists(mp3):
            gen(key, prompt, ms, mp3)
            print(f"{name}: generated", flush=True)
        y = make_loop(age(trim_silence(decode(mp3)), zlib.crc32(name.encode())))
        y *= 0.9 / max(1e-6, float(np.abs(y).max()))
        wav = os.path.join(RAW, f"{name}_aged.wav")
        pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
        import wave
        with wave.open(wav, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
        ogg = os.path.join(OUT, f"music_{name}.ogg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", ogg], check=True,
                       stdin=subprocess.DEVNULL)
        print(f"{name}: {os.path.getsize(ogg) // 1024} KB, {len(y) / SR:.1f}s loop", flush=True)


if __name__ == "__main__":
    main()
