"""Generate Clade Zero's sound effects with the ElevenLabs sound-generation API.

Usage:  python tools/elevenlabs_sfx.py <path-to-key-file> <scratch_dir> [name ...]
Writes normalised 44.1 kHz WAVs into assets/audio/sfx/ (same filenames the game already loads).
Originals are copied to <scratch_dir>/sfx_backup/ before being replaced. Requires ffmpeg on PATH.
"""

import json
import os
import shutil
import subprocess
import sys
import urllib.request

SFX = {
    "ui_click": ("Very short, dry, tactile click of a heavy mechanical switch, crisp, no reverb", 0.5),
    "ui_open": ("Quick soft airy whoosh of a metal panel sliding open, subtle low hum, clean interface sound", 0.7),
    "ui_close": ("Short muted reverse whoosh ending in a soft dull thud, panel closing", 0.6),
    "collect_mp": ("Bright wet organic bubble pop followed by a tiny glassy chime, satisfying pickup sound", 0.8),
    "pop_dna": ("Single satisfying juicy organic bubble pop, round and wet, with a short bright sparkle on top, game pickup, no music", 0.6),
    "pop_cure": ("Single crisp glassy pop of a vial bursting, clean cold bright chime with a tiny icy shimmer tail, game pickup", 0.7),
    "dna_tick": ("Tiny soft warm digital blip, short rising tone, coin counter tick, very subtle", 0.5),
    "ability_bacteria": ("Deep resonant low hum that swells, with a pulsing wet cellular throb, protective shield powering up", 1.6),
    "ability_virus": ("Glitchy warbling synth burst with crackling static and a rising detuned whine, genetic code scrambling", 1.4),
    "ability_fungus": ("Soft heavy puff of a giant spore pod bursting, airy dusty whoosh dispersing outward", 1.4),
    "ability_parasite": ("Slithering wet organic squirm with a faint whispering hiss, creepy puppet control", 1.5),
    "ability_prion": ("Slow cold crystalline creak and twisting glassy groan, something folding in on itself, eerie stillness", 1.8),
    "ability_revenant": ("Graves bursting open: dirt and stone cracking, then a swelling chorus of deep guttural undead groans rising together, horror", 2.2),
    "horde_moan": ("A distant crowd of zombies moaning and groaning, slow shuffling feet on gravel, low and ominous, horror ambience", 2.4),
    "ghost_ship": ("An old ship's hull creaking in fog with a single low mournful foghorn and faint groans below deck, horror", 2.6),
    "nation_fallen": ("Distant low rumble with a single deep mournful bell toll fading into wind, a nation collapsing", 2.8),
    "evolve_purchase": ("Deep wet organic squelch of cells splitting, with a rising shimmering synth tone, genetic mutation", 1.6),
    "mutation_shift": ("Unsettling slimy cellular morphing sound with a detuned wobbling synth warble", 1.4),
    "arrival_ping": ("Distant deep sonar ping with a soft low pulse, ominous notification of a new outbreak", 1.2),
    "alert_alarm": ("Two short pulses of a low ominous emergency klaxon echoing in a large concrete facility", 2.0),
    "victory_stinger": ("Dark ominous orchestral swell with low brass and a wordless deep choir, rising to a heavy unresolved final chord", 5.5),
    "defeat_stinger": ("Somber descending synth drone with distant strings, ending with a single slowing heartbeat that fades to silence", 5.5),
}

OUT = "assets/audio/sfx"
# These are now synthesised by tools/make_ui_sounds.py (softer, mid-focused): never regenerate them here.
SYNTHESISED = {"ui_click", "ui_open", "ui_close", "pop_dna", "pop_cure", "dna_tick", "collect_mp", "evolve_purchase"}
SFX = {k: v for k, v in SFX.items() if k not in SYNTHESISED}


def generate(key, text, dur, dest_mp3):
    body = json.dumps({"text": text, "duration_seconds": dur, "prompt_influence": 0.45}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=body, method="POST", headers={
        "xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg",
    })
    with urllib.request.urlopen(req, timeout=120) as r, open(dest_mp3, "wb") as f:
        f.write(r.read())


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    scratch = sys.argv[2]
    only = set(sys.argv[3:])
    os.chdir(os.path.join(os.path.dirname(__file__), ".."))
    raw = os.path.join(scratch, "sfx_raw")
    bak = os.path.join(scratch, "sfx_backup")
    os.makedirs(raw, exist_ok=True)
    os.makedirs(bak, exist_ok=True)
    for name, (text, dur) in SFX.items():
        if only and name not in only:
            continue
        src = os.path.join(OUT, f"{name}.wav")
        if os.path.exists(src) and not os.path.exists(os.path.join(bak, f"{name}.wav")):
            shutil.copy2(src, os.path.join(bak, f"{name}.wav"))
        mp3 = os.path.join(raw, f"{name}.mp3")
        generate(key, text, dur, mp3)
        # Trim leading silence, gentle fade-out, loudness-normalise (UI quieter than stingers)
        target = -18 if name.startswith("ui_") else (-16 if "stinger" in name else -17)
        af = (f"silenceremove=start_periods=1:start_threshold=-50dB,"
              f"areverse,silenceremove=start_periods=1:start_threshold=-55dB,areverse,"
              f"loudnorm=I={target}:TP=-1.5:LRA=11,afade=t=out:st={max(0.05, dur - 0.25):.2f}:d=0.25")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", af,
                        "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", src], check=True)
        print(f"{name}: ok ({os.path.getsize(src) // 1024} KB)", flush=True)
    print("SFX DONE")


if __name__ == "__main__":
    main()
