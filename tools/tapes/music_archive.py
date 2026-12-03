"""Score for the real-history tapes (hi_*): one looped track, assets/tapes/music_archive.ogg.

Usage:  python tools/tapes/music_archive.py <path-to-key-file>
Generated with the ElevenLabs music API, then aged and looped with the same chain as tools/tapes/tape_music.py
(wow/flutter + sag, narrowed stereo, AGC, band-limit, saturation, hiss, crackle; silent gaps trimmed; 4 s crossfade
loop). The raw generation is kept in art_src/tapes/music_raw/archive.mp3 (delete it to regenerate).
Home-video nostalgia with an uneasy edge: distinct from music_lullaby (music box) and music_dread (sub drone).
"""

import os
import subprocess
import sys
import wave
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tape_music as TM  # noqa: E402

NAME = "archive"
PROMPT = ("Nostalgic home-video underscore with an uneasy edge: a warm, slightly warped analogue synth pad and a soft "
          "felt piano playing a simple, hopeful major-key melody like the music under a 1990s family camcorder tape, "
          "a memory of better days, gentle tape-stretched chords that sag a little out of tune, a faint music-box "
          "glint, and underneath a low detuned note that never quite resolves, bittersweet and a little haunted, "
          "no drums, no vocals, 72 bpm, loopable")
LENGTH_MS = 48000


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    os.makedirs(TM.RAW, exist_ok=True)
    mp3 = os.path.join(TM.RAW, f"{NAME}.mp3")
    if not os.path.exists(mp3):
        TM.gen(key, PROMPT, LENGTH_MS, mp3)
        print(f"{NAME}: generated", flush=True)
    y = TM.make_loop(TM.age(TM.trim_silence(TM.decode(mp3)), zlib.crc32(NAME.encode())))
    y *= 0.9 / max(1e-6, float(np.abs(y).max()))
    wav = os.path.join(TM.RAW, f"{NAME}_aged.wav")
    pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(TM.SR)
        w.writeframes(pcm.tobytes())
    ogg = os.path.join(TM.OUT, f"music_{NAME}.ogg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", ogg], check=True,
                   stdin=subprocess.DEVNULL)
    print(f"{NAME}: {os.path.getsize(ogg) // 1024} KB, {len(y) / TM.SR:.1f}s loop", flush=True)


if __name__ == "__main__":
    main()
