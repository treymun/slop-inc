"""Sounds and score for the event tapes (1997 camcorder): news and plague events.

Usage:
  python tools/tapes/ev_sounds_modern.py synth                      synthesised one-shots (tones, beeps, clicks)
  python tools/tapes/ev_sounds_modern.py el <key-file> [name ...]   ElevenLabs sound generation (beds + one-shots)
  python tools/tapes/ev_sounds_modern.py music <key-file>           the event tapes' score: assets/tapes/music_bulletin.ogg
  python tools/tapes/ev_sounds_modern.py credits <key-file>         remaining ElevenLabs credits

Writes art_src/tapes/sounds/evs_<name>.wav (mono 32 kHz, like tape_sounds.py). Existing files are skipped (delete one to
regenerate it). The key is read from a file so it never lands in shell history, logs or the repo. Everything said or
shown is made up: no real broadcasters, brands or people.
"""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
import wave
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "art_src", "tapes", "sounds")
SR = 32000
MIC = "recorded on a cheap 1990s camcorder microphone, close and slightly muffled"

# ------------------------------------------------------------------------------------------------ ElevenLabs sounds
SOUNDS = {
    # --- room beds (looped under each tape)
    "evs_bed_reclaim": (f"Airport baggage reclaim hall ambience in the daytime, a conveyor belt rumbling and its slats "
                        f"clacking, suitcases thumping onto the belt, murmuring travellers, a big echoing hall, {MIC}", 10.0),
    "evs_bed_hall": (f"A huge empty airport departures hall late at night, eerie quiet, deep ventilation hum, a distant "
                     f"floor polisher, long echo, {MIC}", 9.0),
    "evs_bed_street": (f"A riot in the street at night heard from an apartment window high above: a crowd shouting "
                       f"angrily in the distance, a car burning with crackling roaring fire, police sirens wailing, "
                       f"glass breaking far away, {MIC}", 12.0),
    "evs_bed_rink": (f"Inside a huge cold indoor ice rink arena: loud steady refrigeration plant hum, buzzing metal halide "
                     f"lights high above, a vast empty echo, no people talking, {MIC}", 8.0),
    "evs_bed_polar": (f"A small radio room in a remote polar research hut: a blizzard howling and gusting against the walls "
                      f"and the window, snow hissing on the glass, a small electric heater ticking, faint radio static, "
                      f"{MIC}", 12.0),
    "evs_bed_city": (f"An abandoned city at dusk heard from a motorway footbridge: cold wind gusting, no traffic at all, a "
                     f"distant car alarm whooping, crows calling, a faint far-off siren, {MIC}", 10.0),
    # --- one-shots placed on cues
    "evs_news_tv": (f"An urgent television news bulletin playing on an old TV in a quiet living room at night: a dramatic "
                    f"synth news sting, then a male newsreader speaking gravely and quickly, the words unclear, heard "
                    f"through the TV speaker, {MIC}", 8.0),
    "evs_flaps": (f"An airport split-flap departure board updating, rapid mechanical clattering of flipping flaps "
                  f"rippling across the board, echoing hall, {MIC}", 3.0),
    "evs_shutter": (f"A metal roller shutter being pulled down with a long rattling clatter and a bang at the bottom, "
                    f"echoing hall, {MIC}", 3.0),
    "evs_suit_breath": (f"Slow heavy breathing inside a sealed positive pressure hazmat suit, the air supply hose hissing "
                        f"steadily, plastic visor muffling the breath, {MIC}", 6.0),
    "evs_centrifuge": (f"A laboratory centrifuge spinning up with a rising electric whine and settling into a steady high "
                       f"hum, {MIC}", 5.0),
    "evs_trolley": (f"A hospital trolley with squeaking rattling wheels pushed quickly past down a corridor, hurried "
                    f"footsteps, {MIC}", 3.5),
    "evs_tannoy": (f"A hospital overhead paging announcement echoing down a corridor, a woman's voice, muffled and "
                   f"unintelligible, urgent, {MIC}", 4.0),
    "evs_phone_ring": (f"An old 1990s office desk telephone ringing over and over with an electronic warble, alone in an "
                       f"empty room, {MIC}", 6.0),
    "evs_bottle_fire": (f"A glass bottle smashing on a road and bursting into flame with a whoosh, crowd yelling nearby, "
                        f"{MIC}", 2.0),
    "evs_zip": (f"A heavy vinyl body bag zipper pulled slowly closed in a large echoing room, {MIC}", 2.0),
    "evs_radio": (f"A shortwave radio: squelch, crackling static, tuning whistles, a faint distorted voice calling and "
                  f"breaking up, {MIC}", 6.0),
    "evs_relief": (f"A tired man exhales a long breath of relief and laughs softly, a colleague claps him on the back and "
                   f"says something quietly, {MIC}", 3.5),
    "evs_vials": (f"Small glass vials clinking together on a metal tray, a plastic syringe cap popped off, {MIC}", 2.0),
    "evs_sheet": (f"A cotton bed sheet slowly drawn up over someone lying in a hospital bed, soft rustle, {MIC}", 2.0),
    "evs_sigh": (f"A man sitting in a chair lets out one long, shaky sigh of relief through his nose and mouth, a quiet "
                 f"church hall around him, {MIC}", 2.5),
    "evs_birds": (f"First birds of dawn heard faintly through a closed kitchen window: a blackbird and a few sparrows, a very "
                  f"quiet empty house, {MIC}", 6.0),
}

# ------------------------------------------------------------------------------------------------ synthesised sounds


def _t(d):
    return np.arange(int(d * SR)) / SR


def _env(n, a=0.005, r=0.02):
    e = np.ones(n)
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e


def syn_ebs():
    """Emergency broadcast attention tone: the classic two-tone 853 + 960 Hz chord, 8 s."""
    t = _t(8.0)
    y = 0.5 * np.sin(2 * np.pi * 853 * t) + 0.5 * np.sin(2 * np.pi * 960 * t)
    return y * _env(len(t), 0.01, 0.05)


def syn_ecg_beep():
    """One bedside monitor beep (a sine pip, 0.12 s)."""
    t = _t(0.14)
    y = np.sin(2 * np.pi * 980 * t) + 0.15 * np.sin(2 * np.pi * 1960 * t)
    return y * _env(len(t), 0.004, 0.03)


def syn_flatline():
    """The flat-line alarm: a continuous tone with the monitor's slight square edge, 9 s (cut off on cue)."""
    t = _t(9.0)
    y = np.sin(2 * np.pi * 980 * t)
    y = np.tanh(2.2 * y) * 0.8
    return y * _env(len(t), 0.004, 0.01)


def syn_click():
    """A plastic rocker switch / transmit key: a short click."""
    t = _t(0.06)
    rng = np.random.default_rng(7)
    y = rng.normal(0, 1, len(t)) * np.exp(-t * 180) + 0.6 * np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 300)
    return y


def syn_tv_hiss():
    """A dead channel: broadband hiss with the line-scan whine, 8 s (loopable bed)."""
    rng = np.random.default_rng(11)
    t = _t(8.0)
    y = rng.normal(0, 0.4, len(t))
    y += 0.05 * np.sin(2 * np.pi * 7800 * t)
    return y


def syn_phone_trill():
    """Fallback desk-phone ring: a 20 Hz warbled trill of two tones, 0.4 s on / 0.2 s off / 0.4 s on / 2 s off."""
    t = _t(6.0)
    on = ((t % 3.0) < 0.4) | (((t % 3.0) > 0.6) & ((t % 3.0) < 1.0))
    sq = np.sign(np.sin(2 * np.pi * 20 * t))
    f = np.where(sq > 0, 1200.0, 960.0)
    ph = np.cumsum(2 * np.pi * f / SR)
    return 0.7 * np.sin(ph) * on


def syn_flatline2():
    """The flat-line tone cut to the time it sounds in THE FIRST before the nurse switches it off (1.8 s)."""
    t = _t(1.8)
    y = np.tanh(2.2 * np.sin(2 * np.pi * 980 * t)) * 0.8
    return y * _env(len(t), 0.004, 0.012)


def syn_ding():
    """A queue-number display chime: two soft bell notes (ding-dong), 1.6 s."""
    t = _t(1.6)
    y = np.zeros_like(t)
    for t0, f in ((0.0, 880.0), (0.38, 698.5)):
        u = np.clip(t - t0, 0, None)
        on = t >= t0
        y += on * (np.sin(2 * np.pi * f * u) + 0.35 * np.sin(2 * np.pi * 2 * f * u) + 0.12 * np.sin(2 * np.pi * 3.01 * f * u)) * np.exp(-u * 3.2)
    return y * _env(len(t), 0.002, 0.05)


def syn_pc_beep():
    """A 90s PC speaker beep as the analysis finishes: two short square pips."""
    t = _t(0.5)
    sq = np.sign(np.sin(2 * np.pi * 1046.5 * t)) * 0.5
    on = (t < 0.12) | ((t > 0.2) & (t < 0.32))
    return sq * on * _env(len(t), 0.002, 0.01)


SYNTH = {"evs_ebs": syn_ebs, "evs_ecg_beep": syn_ecg_beep, "evs_flatline": syn_flatline, "evs_click": syn_click,
         "evs_tv_hiss": syn_tv_hiss, "evs_phone_trill": syn_phone_trill, "evs_flatline2": syn_flatline2, "evs_ding": syn_ding,
         "evs_pc_beep": syn_pc_beep}


def write_wav(path, y):
    y = np.asarray(y, np.float64)
    y = y / max(1e-6, float(np.abs(y).max())) * 0.9
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())


# ------------------------------------------------------------------------------------------------ ElevenLabs helpers
def _key(path):
    return open(path, encoding="utf-8").read().strip()


def credits(key, tries=4):
    import time
    for i in range(tries):
        try:
            req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": key})
            d = json.load(urllib.request.urlopen(req, timeout=30))
            return d["character_count"], d["character_limit"]
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
            time.sleep(6 * (i + 1))      # the account is shared: back off when it is busy


def generate(key, text, dur, dest):
    body = json.dumps({"text": text, "duration_seconds": max(0.5, dur), "prompt_influence": 0.5}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=body, method="POST", headers={
        "xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
            f.write(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}")


STOP_BELOW = 6000      # leave the shared account at least this many credits


def run_el(key, only):
    used0, lim = credits(key)
    print(f"credits remaining before: {lim - used0}", flush=True)
    for name, (text, dur) in SOUNDS.items():
        if only and name not in only:
            continue
        wav = os.path.join(OUT, f"{name}.wav")
        if os.path.exists(wav):
            continue
        try:
            used, lim = credits(key, tries=2)
        except urllib.error.HTTPError:
            pass        # the shared account's status endpoint is rate-limited: go on with the last reading
        if lim - used < STOP_BELOW:
            print("account below the floor: stopping", flush=True)
            break
        mp3 = os.path.join(OUT, f"{name}.mp3")
        try:
            generate(key, text, dur, mp3)
        except Exception as e:
            print(f"{name}: FAILED {e}", flush=True)
            continue
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", str(SR), wav], check=True,
                       stdin=subprocess.DEVNULL)
        os.remove(mp3)
        print(f"{name}: ok", flush=True)
    try:
        used1, lim = credits(key)
        print(f"credits remaining after: {lim - used1} (account total moved {used1 - used0}; other agents share it)",
              flush=True)
    except urllib.error.HTTPError:
        print("credits: status endpoint busy", flush=True)


# ------------------------------------------------------------------------------------------------ score
MUSIC = ("bulletin", "Cold emergency broadcast underscore for found footage of a spreading plague in 1997: low analog synth "
         "drones that slowly swell and fade, a slow steady pulse like a distant warning beacon, a far-off sustained test "
         "tone that wavers in and out, sparse filtered electronic textures, the mood of a public information film played "
         "at night while the city empties, ominous and numb, no drums, no melody hooks, no vocals, very slow, loopable",
         52000)


def run_music(key):
    import tape_music as TM
    name, prompt, ms = MUSIC
    os.makedirs(TM.RAW, exist_ok=True)
    mp3 = os.path.join(TM.RAW, f"{name}.mp3")
    if not os.path.exists(mp3):
        used0, lim = credits(key)
        print(f"credits remaining before: {lim - used0}", flush=True)
        TM.gen(key, prompt, ms, mp3)
        used1, lim = credits(key)
        print(f"{name}: generated ({used1 - used0} credits, {lim - used1} remaining)", flush=True)
    # same ageing chain and seamless loop as the lullaby / dread tracks
    y = TM.make_loop(TM.age(TM.trim_silence(TM.decode(mp3)), zlib.crc32(name.encode())))
    y *= 0.9 / max(1e-6, float(np.abs(y).max()))
    y *= 10 ** (-1.2 / 20)       # sit at the lullaby / dread loudness (about -12.6 LUFS)
    wav = os.path.join(TM.RAW, f"{name}_aged.wav")
    pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(TM.SR)
        w.writeframes(pcm.tobytes())
    ogg = os.path.join(TM.OUT, f"music_{name}.ogg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", ogg], check=True,
                   stdin=subprocess.DEVNULL)
    print(f"{name}: {os.path.getsize(ogg) // 1024} KB, {len(y) / TM.SR:.1f}s loop", flush=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "synth"
    if cmd == "synth":
        for name, fn in SYNTH.items():
            path = os.path.join(OUT, f"{name}.wav")
            if not os.path.exists(path):
                write_wav(path, fn())
                print(f"{name}: synthesised", flush=True)
    elif cmd == "el":
        run_el(_key(sys.argv[2]), set(sys.argv[3:]))
    elif cmd == "music":
        sys.path.insert(0, HERE)
        run_music(_key(sys.argv[2]))
    elif cmd == "credits":
        used, lim = credits(_key(sys.argv[2]))
        print(f"credits remaining: {lim - used}")
    print("DONE")


if __name__ == "__main__":
    main()
