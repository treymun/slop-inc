"""Generate the trailer score with the ElevenLabs music API (kept out of the game: art_src/trailer/).

Usage:  python tools/trailer/trailer_music.py <path-to-key-file> [variant ...]
Writes art_src/trailer/score_<variant>.mp3 and prints a 0.25 s loudness envelope (to cut shots on the hits).
"""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "art_src", "trailer"))

PROMPTS = {
    "a": ("Ominous cinematic trailer score, 31 seconds, for a dark pandemic strategy game. Opens on a cold low drone "
          "and a lone detuned music box note, a slow muffled heartbeat creeps in, a deep distorted braam hit around 6 "
          "seconds, then tension builds with pulsing low strings, ticking clock percussion and rising dissonant synths, "
          "the heartbeat speeds up, a second huge braam with dark choir around 18 seconds, relentless driving war drums "
          "and screeching strings climb to a final enormous impact around 27 seconds, then a ringing sub-bass tail "
          "fading to silence. No vocals with words.", 31000),
    # v2 trailer (40 s, tools/trailer/trailer2.gd): designed around its cut points
    "v2a": ("Dark cinematic trailer score, exactly 41 seconds, for a pandemic strategy game spanning 1919 to today. "
            "0 to 3 seconds: near silence, analog tape hiss and a lonely detuned music box playing three notes. "
            "At 3 seconds a soft low boom, then a slow muffled heartbeat and a cold sub drone that slowly grows. "
            "At 9.5 seconds a deep distorted braam hit, then a tense pulsing low string ostinato with ticking percussion; "
            "short sharp percussive stabs at 11, 12.6 and 14.2 seconds. At 15.8 seconds a dark choir swell. "
            "At 17 seconds heavy drums enter and the energy climbs, stuttering glitchy percussion from 20 to 22 seconds. "
            "At 22.4 seconds a massive braam with full choir and relentless driving war drums and screeching rising "
            "strings building to a peak at 31 seconds, then a sudden hard cut to silence with only a faint high ringing tone. "
            "At 33 seconds one enormous final impact with a deep sub-bass boom that rings out and fades to silence by 41 seconds. "
            "No vocals with words.", 41000),
    "v2b": ("Ominous modern trailer music, 41 seconds, cold and tense, for a dark strategy game about a plague. "
            "Starts with crackling vinyl and tape hiss and a fragile out-of-tune piano motif for 3 seconds. "
            "A heartbeat pulse and a low drone build from 3 to 9.5 seconds. A huge braam at 9.5 seconds. "
            "Pulsing synth bass and staccato strings drive forward, with three big hits at 11, 12.6 and 14.2 seconds. "
            "Choir rises at 15.8 seconds, drums at 17 seconds, frantic glitch stutters 20 to 22 seconds, "
            "then an enormous braam at 22.4 seconds into a relentless climax of war drums, choir and screaming strings "
            "until 31 seconds. Abrupt silence for two seconds with a thin ringing tone. At 33 seconds a colossal final "
            "impact and sub boom that decays slowly to silence at 41 seconds. No vocals with words.", 41000),
    # v3 trailer (45 s, 6.10 the Revenant: tools/trailer/trailer3.gd): designed around its cut points
    "v3a": ("Dark cinematic horror trailer score, exactly 46 seconds, for a pandemic strategy game where the dead rise. "
            "0 to 3.8 seconds: near silence, analog tape hiss, a lonely detuned music box and a distant low groan. "
            "At 3.8 seconds a soft low boom, then a slow muffled heartbeat and a cold sub drone that slowly grows. "
            "At 7.6 seconds a deep distorted braam hit, then a tense pulsing low string ostinato; "
            "three short sharp percussive stabs at 10.4, 11.2 and 12.0 seconds. "
            "From 12.8 to 16.4 seconds fast ticking clock percussion with a metallic hit every 0.6 seconds. "
            "At 16.4 seconds heavy taiko drums enter with a dark choir and the energy climbs, "
            "stuttering glitchy percussion from 22 to 23 seconds. "
            "At 23 seconds a massive monstrous braam with full choir, guttural growls and relentless driving war drums, "
            "screeching rising strings building to a peak at 35.5 seconds, then a sudden hard cut to silence with only a faint "
            "high ringing tone. At 37.4 seconds one enormous final impact with a deep sub-bass boom that rings out and fades "
            "to silence by 46 seconds. No vocals with words.", 46000),
    "v3b": ("Relentless dark trailer music for a zombie apocalypse strategy game, 46 seconds. "
            "Opens with crackling tape hiss and a fragile out-of-tune piano for 3.8 seconds. "
            "A heartbeat pulse and low drone build from 3.8 to 7.6 seconds. A huge braam at 7.6 seconds. "
            "Pulsing synth bass and staccato strings drive forward with big hits at 10.4, 11.2 and 12.0 seconds. "
            "Ticking percussion with metallic hits from 12.8 to 16.4 seconds. Drums and choir at 16.4 seconds, "
            "frantic glitch stutters 22 to 23 seconds, then an enormous monstrous braam at 23 seconds into a relentless "
            "climax of war drums, choir, distorted growling brass and screaming strings until 35.5 seconds. "
            "Abrupt silence for two seconds with a thin ringing tone. At 37.4 seconds a colossal final impact and sub boom "
            "that decays slowly to silence at 46 seconds. No vocals with words.", 46000),
}


def gen(key, prompt, ms, dest):
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192",
        data=json.dumps({"prompt": prompt, "music_length_ms": ms}).encode(), method="POST",
        headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=400) as r, open(dest, "wb") as f:
            f.write(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}")


def envelope(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "22050", "-"],
                         check=True, capture_output=True, stdin=subprocess.DEVNULL).stdout
    a = np.frombuffer(raw, np.float32)
    blk = 22050 // 4
    n = len(a) // blk
    rms = np.sqrt((a[:n * blk].reshape(n, blk) ** 2).mean(1))
    return rms


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    only = set(sys.argv[2:])
    os.makedirs(OUT, exist_ok=True)
    for name, (prompt, ms) in PROMPTS.items():
        if only and name not in only:
            continue
        dest = os.path.join(OUT, f"score_{name}.mp3")
        if not os.path.exists(dest):
            gen(key, prompt, ms, dest)
        env = envelope(dest)
        print(f"score_{name}: {len(env) / 4:.1f}s")
        line = []
        for i, v in enumerate(env):
            line.append(f"{i / 4:5.2f}:{v:.3f}")
        for k in range(0, len(line), 8):
            print("  " + "  ".join(line[k:k + 8]))


if __name__ == "__main__":
    main()
