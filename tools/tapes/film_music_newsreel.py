"""The score for the 1919-1922 real-history newsreels (hi_* in tapes_hist_1919.json): a silent-film newsreel piano,
generated with the ElevenLabs music API and aged like the other 1919 film scores (film_music.gramophone: narrow band,
mono, hiss, crackle, a once-per-turn wow), then made to loop.

Usage:  python tools/tapes/film_music_newsreel.py <path-to-key-file>
Writes assets/tapes_1919/music_newsreel.ogg (index.json "music": "newsreel"). The raw generation is kept in
art_src/tapes/music_raw/newsreel.mp3 (delete it to regenerate). The existing trench scores are not touched.
"""

import os
import subprocess
import sys
import wave
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_music as FM  # noqa: E402
import tape_music as TM  # noqa: E402

NAME = "newsreel"
PROMPT = ("Silent film newsreel accompaniment from about 1920, played on a solo upright theatre piano in a picture house: "
          "stately and a little hopeful, a dignified processional melody in a major key over a steady walking left hand, "
          "parlour-piano voicing of the period, gentle swells, moderate tempo around 88 bpm, no other instruments, "
          "no drums, no vocals, seamless and loopable")
LENGTH_MS = 52000


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    os.makedirs(TM.RAW, exist_ok=True)
    os.makedirs(FM.OUT, exist_ok=True)
    mp3 = os.path.join(TM.RAW, f"{NAME}.mp3")
    if not os.path.exists(mp3):
        TM.gen(key, PROMPT, LENGTH_MS, mp3)
        print(f"{NAME}: generated", flush=True)
    y = TM.make_loop(FM.gramophone(TM.trim_silence(TM.decode(mp3)), zlib.crc32(NAME.encode())))
    y *= 0.9 / max(1e-6, float(np.abs(y).max()))
    wav = os.path.join(TM.RAW, f"{NAME}_aged.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(TM.SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    ogg = os.path.join(FM.OUT, f"music_{NAME}.ogg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", ogg], check=True,
                   stdin=subprocess.DEVNULL)
    print(f"{NAME}: {os.path.getsize(ogg) // 1024} KB, {len(y) / TM.SR:.1f}s loop", flush=True)


if __name__ == "__main__":
    main()
