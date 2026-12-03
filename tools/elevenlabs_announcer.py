"""Generate the announcer voice lines with ElevenLabs text-to-speech.

Usage:  python tools/elevenlabs_announcer.py <path-to-key-file> <scratch_dir>
Writes assets/audio/voice/<line>.ogg. Voice: "Daniel" (steady British broadcaster, ElevenLabs premade).
"""

import json
import os
import subprocess
import sys
import urllib.request

VOICE_ID = "onwK4e9ZLuTAKqWW03F9"
LINES = {
    "discovered": "Health agencies have confirmed a new disease. The world is now watching.",
    "first_international": "Cases have now been confirmed in a second country.",
    "research_started": "Laboratories have begun work on a cure.",
    "cure_50": "The cure is halfway complete.",
    "cure_90": "The cure is almost ready.",
    "cure_released": "The cure has been released.",
    "global_anarchy": "Governments are collapsing around the world.",
    "victory": "There is no one left.",
    "defeat_cure": "The disease has been eradicated.",
    "defeat_burnout": "The outbreak has burned itself out.",
}
OUT = "assets/audio/voice"


def tts(key, text, dest):
    body = json.dumps({
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {"stability": 0.62, "similarity_boost": 0.8, "style": 0.15, "use_speaker_boost": True},
    }).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_128",
                                 data=body, method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    raw = os.path.join(sys.argv[2], "voice_raw")
    os.chdir(os.path.join(os.path.dirname(__file__), ".."))
    os.makedirs(raw, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for name, text in LINES.items():
        mp3 = os.path.join(raw, f"{name}.mp3")
        tts(key, text, mp3)
        # Light "broadcast" treatment: band-limit, gentle compression, normalise
        af = ("highpass=f=110,lowpass=f=9000,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
              "loudnorm=I=-17:TP=-1.5")
        dst = os.path.join(OUT, f"{name}.ogg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", af, "-ar", "44100", "-ac", "1",
                        "-c:a", "libvorbis", "-q:a", "5", dst], check=True)
        print(f"{name}: ok", flush=True)
    print("VOICE DONE")


if __name__ == "__main__":
    main()
