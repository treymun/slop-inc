"""Sound effects for the end-of-game news broadcast (src/ui/NewsBroadcast.gd), from ElevenLabs sound generation.

Usage:  python tools/broadcast/broadcast_sounds.py <path-to-elevenlabs-key-file>
Writes assets/audio/sfx/news_sting.ogg, news_paper.ogg, news_static.ogg (mono, loudness-matched).
"""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "assets", "audio", "sfx"))
TMP = os.path.abspath(os.path.join(HERE, "..", "..", "art_src", "broadcast"))

SOUNDS = {
    # name: (prompt, seconds, loudness LUFS)
    "news_sting": ("Dramatic television breaking news intro sting, urgent orchestral hits with ticking synth pulse and a deep boom at the end, serious and ominous", 4.5, -16.0),
    "news_paper": ("A newspaper spinning fast through the air with a whoosh then slapping down hard on a wooden table, paper rustle", 1.6, -18.0),
    "news_static": ("Old analog television losing signal, loud harsh white noise static burst then a high pitched tone cutting out", 3.0, -20.0),
}


def generate(key, text, dur, dest):
    body = json.dumps({"text": text, "duration_seconds": max(0.5, dur), "prompt_influence": 0.55}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=body, method="POST", headers={
        "xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
            f.write(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}")


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    os.makedirs(TMP, exist_ok=True)
    for name, (text, dur, lufs) in SOUNDS.items():
        raw = os.path.join(TMP, name + ".mp3")
        if not os.path.exists(raw):
            generate(key, text, dur, raw)
        dest = os.path.join(OUT, name + ".ogg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-ac", "1", "-ar", "44100",
                        "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11,afade=t=out:st={dur - 0.15}:d=0.15",
                        "-c:a", "libvorbis", "-q:a", "5", dest], check=True, stdin=subprocess.DEVNULL)
        print(name, os.path.getsize(dest) // 1024, "KB")


if __name__ == "__main__":
    main()
