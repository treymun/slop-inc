"""Trailer-only sound design (ElevenLabs sound generation), kept out of the game: art_src/trailer/sfx_v2/.

Usage:  python tools/trailer/trailer_sfx.py <path-to-key-file> [name ...]
"""
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "art_src", "trailer", "sfx_v2"))
SFX = {
    "heartbeat": ("Slow deep muffled human heartbeat heard from inside the body, very low, ominous, no music", 4.0),
    "whoosh_hit": ("Massive cinematic trailer impact: a fast deep whoosh into a huge low boom with a metallic hit, no music", 2.0),
    "riser": ("Rising tense cinematic riser with reversed cymbal and swelling distorted strings, building to a cut, no music", 3.6),
    "tape_eject": ("VHS tape being ejected from an old video recorder, mechanical clunk and whir", 1.2),
    "sub_drop": ("Deep sub bass drop, a long low rumble that falls in pitch, trailer sound design", 2.5),
}


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    only = set(sys.argv[2:])
    os.makedirs(OUT, exist_ok=True)
    for name, (text, dur) in SFX.items():
        if only and name not in only:
            continue
        dest = os.path.join(OUT, name + ".mp3")
        if os.path.exists(dest):
            continue
        body = json.dumps({"text": text, "duration_seconds": dur, "prompt_influence": 0.5}).encode()
        req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=body, method="POST",
                                     headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
        with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
            f.write(r.read())
        print("wrote", dest)


if __name__ == "__main__":
    main()
