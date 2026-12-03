"""The 1919 films' own score: generated with the ElevenLabs music API, then aged like a worn 78 rpm gramophone record
(narrow band, mono, surface hiss and crackle, a once-per-turn wow) and made to loop.

Usage:  python tools/tapes/film_music.py <path-to-key-file> [name ...]
Writes assets/tapes_1919/music_<name>.ogg. Raw generations are kept in art_src/tapes/music_raw/ (regenerate by deleting).
"""

import os
import subprocess
import sys
import wave
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tape_music as TM  # noqa: E402

ROOT = TM.ROOT
RAW = TM.RAW
OUT = os.path.join(ROOT, "assets", "tapes_1919")
SR = TM.SR

TRACKS = {
    # films 1-15
    "trench_lament": ("Mournful First World War era lament played on a slightly out-of-tune upright piano and a lone violin, "
                      "slow, sparse and grieving, like a song heard on a scratchy wind-up gramophone in a dugout, long pauses, "
                      "no drums, no singing, 54 bpm, loopable", 72000),
    # films 16-30
    "trench_dread": ("Dread-filled underscore for a First World War trench horror film: a low droning harmonium, a slow funeral "
                     "drum heard far away like distant guns, a lone bugle call bent out of tune and dying away, scraping bowed "
                     "strings, dissonant and suffocating, no singing, very slow, loopable", 72000),
}


def gramophone(x, seed):
    rng = np.random.default_rng(seed)
    n = x.shape[0]
    t = np.arange(n) / SR
    rate = 1.0 + 0.0035 * np.sin(2 * np.pi * (78.0 / 60.0) * t) + 0.0012 * np.sin(2 * np.pi * 0.21 * t)
    src = np.clip(np.cumsum(rate) - rate[0], 0, n - 1)
    y = np.stack([np.interp(src, np.arange(n), x[:, c]) for c in range(2)], -1)
    y = np.repeat(y.mean(1, keepdims=True), 2, 1)              # acoustic records are mono
    y = TM.fft_filter(y, lo=220, hi=3800, order=3)                # horn and needle band
    y = np.tanh(y * 2.2) / 2.2
    win = int(1.5 * SR)
    env = np.sqrt(np.convolve((y[:, 0] ** 2), np.ones(win) / win, mode="same") + 1e-9)
    y = y * np.clip(0.15 / env, 0.6, 6.0)[:, None]
    hiss = TM.fft_filter(rng.standard_normal((n, 1)).astype(np.float32), lo=800, hi=7000) * 0.016
    crackle = (rng.random((n, 1)) < 0.0012) * rng.uniform(-0.35, 0.35, (n, 1))
    thump = (0.012 * np.exp(-((t * 78.0 / 60.0) % 1.0) * 30.0) * np.sin(2 * np.pi * 40 * t))[:, None]
    return (y + hiss + crackle + thump).astype(np.float32)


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
            TM.gen(key, prompt, ms, mp3)
            print(f"{name}: generated", flush=True)
        y = TM.make_loop(gramophone(TM.trim_silence(TM.decode(mp3)), zlib.crc32(name.encode())))
        y *= 0.9 / max(1e-6, float(np.abs(y).max()))
        wav = os.path.join(RAW, f"{name}_aged.wav")
        with wave.open(wav, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
        ogg = os.path.join(OUT, f"music_{name}.ogg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", ogg], check=True,
                       stdin=subprocess.DEVNULL)
        print(f"{name}: {os.path.getsize(ogg) // 1024} KB, {len(y) / SR:.1f}s loop", flush=True)


if __name__ == "__main__":
    main()
