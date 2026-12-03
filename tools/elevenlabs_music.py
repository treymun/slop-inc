"""Generate Clade Zero's three music loops with the ElevenLabs music API and make them loop seamlessly.

Usage:  python tools/elevenlabs_music.py <path-to-key-file> <scratch_dir> [name ...]
Writes assets/audio/music/<name>.ogg (Vorbis q6). Originals are backed up to <scratch_dir>/music_backup/.
Seamless loop: the last CROSS seconds are crossfaded into the opening, and the opening is dropped,
so the end flows straight back into the start.
"""

import json
import os
import shutil
import subprocess
import sys
import urllib.request

import numpy as np

TRACKS = {
    "menu_ambient": ("Dark ambient instrumental for a strategy game main menu: slow evolving low synth drones, distant "
                     "metallic textures, a sparse melancholic piano motif, sub-bass swells, cold and ominous, no drums, "
                     "no vocals, seamless loop feel", 75000),
    "gameplay_tension": ("Tense minimal electronic underscore for a global outbreak strategy game: steady muted pulse at "
                         "90 bpm, ticking clock-like percussion, low analog bass ostinato, airy pads that slowly build "
                         "unease, restrained and hypnotic, no vocals, loopable", 90000),
    "endgame_crisis": ("Urgent dark cinematic instrumental for the final stage of a pandemic strategy game: driving low "
                       "taiko and synth percussion, pulsing staccato strings, distorted bass drones, rising dissonant "
                       "brass stabs, relentless and apocalyptic, no vocals, loopable", 80000),
}
OUT = "assets/audio/music"
SR = 44100
CROSS = 4.0


def gen(key, prompt, ms, dest):
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128",
        data=json.dumps({"prompt": prompt, "music_length_ms": ms}).encode(), method="POST",
        headers={"xi-api-key": key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
        f.write(r.read())


def decode(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def make_loop(x):
    n = int(CROSS * SR)
    t = np.linspace(0.0, 1.0, n, dtype=np.float32)[:, None]
    fade_in = np.sin(t * np.pi / 2) ** 2  # equal-power crossfade
    fade_out = np.cos(t * np.pi / 2) ** 2
    loop = x[n:].copy()
    loop[-n:] = x[-n:] * fade_out + x[:n] * fade_in
    return loop


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    scratch = sys.argv[2]
    only = set(sys.argv[3:])
    os.chdir(os.path.join(os.path.dirname(__file__), ".."))
    raw_dir = os.path.join(scratch, "music_raw")
    bak = os.path.join(scratch, "music_backup")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(bak, exist_ok=True)
    for name, (prompt, ms) in TRACKS.items():
        if only and name not in only:
            continue
        mp3 = os.path.join(raw_dir, f"{name}.mp3")
        if not os.path.exists(mp3):
            gen(key, prompt, ms, mp3)
        dst = os.path.join(OUT, f"{name}.ogg")
        if os.path.exists(dst) and not os.path.exists(os.path.join(bak, f"{name}.ogg")):
            shutil.copy2(dst, os.path.join(bak, f"{name}.ogg"))
        loop = make_loop(decode(mp3))
        peak = float(np.abs(loop).max())
        if peak > 0.97:
            loop *= 0.97 / peak
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-",
                        "-af", "loudnorm=I=-20:TP=-2:LRA=14", "-ar", str(SR),
                        "-c:a", "libvorbis", "-q:a", "6", dst], input=loop.astype(np.float32).tobytes(), check=True)
        print(f"{name}: {len(loop) / SR:.1f}s loop -> {dst} ({os.path.getsize(dst) // 1024} KB)", flush=True)
    print("MUSIC DONE")


if __name__ == "__main__":
    main()
