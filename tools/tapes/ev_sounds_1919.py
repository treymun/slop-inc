"""Sounds for the 1919 event films (evf_*): ElevenLabs period recordings plus a few synthesised ones.

Usage:  python tools/tapes/ev_sounds_1919.py <path-to-key-file> [name ...]     generate missing ElevenLabs sounds
        python tools/tapes/ev_sounds_1919.py --synth [name ...]                 (re)build the synthesised sounds
        python tools/tapes/ev_sounds_1919.py --even name ...                    even + loop raw beds (run once per bed)
Writes art_src/tapes/sounds/<name>.wav (mono 32 kHz), like tape_sounds.py. Existing ElevenLabs files are skipped
(delete one to regenerate it); the synthesised ones are rebuilt every --synth run (numpy, seeded, deterministic).
The key is read from a file so it never lands in shell history or the repo. The film pass (film.py) ages and
band-limits everything, so the prompts ask for plain, close period sound rather than "old recording" effects.

Names starting "evf_bed_" are beds (looped under a whole film). film.py / tape_audio.load() level-match only names that
start with "bed_", so every evf_ sound is peak-normalised on load: the beds here are made even (low crest factor) and
the spec's "bed_db" sets their level.
"""

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "art_src", "tapes", "sounds"))
SR = 32000

# name: (prompt, seconds). Period places and objects, described plainly (no modern sounds, no music beyond the record).
SOUNDS = {
    # --- beds
    "evf_bed_hold": ("Inside the crowded troop deck of an old steamship at sea: the deep steady throb of the engines through the iron hull, "
                     "the hull creaking and groaning as the ship rolls, water sloshing against the plates outside, men murmuring", 7.0),
    "evf_bed_tent": ("Inside an army tent at night: the soft hiss of an oil lamp, wind flapping the canvas now and then, a pocket watch ticking "
                     "on a table, a man coughing far away outside", 7.0),
    "evf_bed_harbour": ("A foggy harbour at dawn: water lapping against a stone quay, a ship's foghorn sounding far away in the fog, a bell buoy "
                        "clanging in the distance, a flag flapping in the wind", 7.0),
    "evf_bed_lab": ("A quiet old laboratory by day: the steady hiss of a gas burner flame, glassware clinking softly, a wall clock ticking, "
                    "a horse and cart passing in the street outside", 7.0),
    "evf_bed_ward": ("A big echoing stone church used as an emergency hospital: many sick men coughing and moaning around the hall, "
                     "slow footsteps on stone flags, whispering, the long echo of the nave", 7.0),
    "evf_bed_riot": ("A riot in an army camp at night: an angry crowd of men shouting and jeering, wooden huts burning with a roar and "
                     "crackle, glass smashing, police whistles blowing in the distance", 7.0),
    "evf_bed_hq": ("An abandoned room in an old chateau: wind moaning through a broken window, a loose shutter knocking, papers "
                   "rustling across the floor, a clock ticking", 7.0),
    "evf_bed_graves": ("Steady rain falling on an open muddy field, wind gusting over the grass, rain pattering on wooden boards and "
                       "puddles", 7.0),
    "evf_bed_street": ("An empty town street at dawn with nobody about: wind blowing down the street, a loose shutter creaking, a "
                       "distant dog barking once, crows cawing far away", 7.0),
    "evf_bed_island": ("A remote rocky island in thick fog: waves breaking on rocks below, wind, seabirds crying far off, the slow "
                       "creak of a wooden jetty", 7.0),
    "evf_bed_camp": ("An army camp in an open field on a fine late summer morning: larks singing high overhead, a light breeze in the "
                     "grass, men talking quietly a little way off, a tent rope creaking", 7.0),
    "evf_bed_night": ("A farmhouse kitchen late at night: embers settling in an open hearth, a clock ticking slowly, crickets outside the "
                      "window, a soft wind in the chimney", 7.0),
    "evf_bed_school": ("A village schoolroom on a quiet morning: a wall clock ticking, a wooden chair creaking, a few men waiting and "
                       "murmuring softly, a sparrow chirping outside the open window", 7.0),
    # --- one-shots
    "evf_telegraph": ("An old telegraph sounder clicking out Morse code on a desk, sharp brass clicks, nobody there", 3.0),
    "evf_phone_ring": ("An old army field telephone ringing with a rattling magneto bell, ringing on and on unanswered", 4.0),
    "evf_bell_toll": ("A single big church bell tolling slowly three times, each stroke ringing out and fading, heard from the street", 7.0),
    "evf_gramophone": ("An old wind-up gramophone playing a scratchy waltz record with a small band, surface crackle and hiss", 6.0),
    "evf_shovel": ("A spade digging into heavy wet earth, the earth thrown onto a pile, a man grunting", 3.0),
    "evf_steamer_horn": ("A steamship's deep horn blowing one long blast out at sea in the fog", 4.0),
    "evf_whistle": ("A police whistle blown hard in long shrill blasts outdoors", 2.0),
    "evf_crowd_roar": ("A crowd of angry soldiers roaring and shouting all at once, outdoors at night", 3.0),
    "evf_pen_scratch": ("A steel dip pen scratching quickly across paper, writing a few words, then a firm stroke underlining", 2.5),
    "evf_glass_clink": ("A glass laboratory flask lifted from a wooden bench, liquid swirling inside it, glass clinking", 2.0),
    "evf_tray_clink": ("A small glass bottle set down in an enamel metal tray with a light clink, then a glass syringe laid down beside it", 2.0),
    "evf_creak": ("A ship's wooden and iron hull groaning and creaking loudly as it rolls in a swell", 2.5),
}

# synthesised (numpy): sounds that must sync to keyed animation or that synthesis does well
SYNTH = ("evf_key_click", "evf_wind_down", "evf_ticks")


# ------------------------------------------------------------------ ElevenLabs
def generate(key, text, dur, dest):
    body = json.dumps({"text": text, "duration_seconds": max(0.5, dur), "prompt_influence": 0.5}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=body, method="POST", headers={
        "xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    for k in range(5):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
                cost = r.headers.get("character-cost") or r.headers.get("x-character-count")
            with open(dest, "wb") as f:
                f.write(data)
            return int(cost) if cost and str(cost).isdigit() else None
        except urllib.error.HTTPError as e:
            if e.code == 429 and k < 4:
                time.sleep(5 + 5 * k)
                continue
            raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}")


def remaining(key, tries=6):
    req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": key})
    for k in range(tries):
        try:
            d = json.loads(urllib.request.urlopen(req, timeout=60).read())
            return d.get("character_limit", 0) - d.get("character_count", 0)
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == tries - 1:
                raise
            time.sleep(3 + 4 * k)       # the account is shared: back off when rate-limited


def run_elevenlabs(keyfile, only, floor=6000):
    key = open(keyfile, encoding="utf-8").read().strip()
    os.makedirs(OUT, exist_ok=True)
    start = remaining(key)
    print(f"credits remaining at start: {start}", flush=True)
    for name, (text, dur) in SOUNDS.items():
        if only and name not in only:
            continue
        wav = os.path.join(OUT, f"{name}.wav")
        if os.path.exists(wav):
            continue
        if remaining(key) < floor:
            print("account below the floor: stopping", flush=True)
            break
        time.sleep(1.0)
        mp3 = os.path.join(OUT, f"{name}.mp3")
        try:
            cost = generate(key, text, dur, mp3)
        except Exception as e:
            print(f"{name}: FAILED {e}", flush=True)
            continue
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", str(SR), wav], check=True,
                       stdin=subprocess.DEVNULL)
        os.remove(mp3)
        if name.startswith("evf_bed_"):
            write(name, even_bed(read(name)))
        print(f"{name}: ok ({dur:.1f}s, cost header {cost})", flush=True)
    end = remaining(key)
    print(f"credits remaining at end: {end} (used {start - end})", flush=True)


# ------------------------------------------------------------------ synthesis
def write(name, a):
    a = np.asarray(a, np.float32)
    a = a / (np.max(np.abs(a)) + 1e-9) * 0.89
    with wave.open(os.path.join(OUT, f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    print(f"{name}: synth {len(a) / SR:.2f}s", flush=True)


def read(name):
    with wave.open(os.path.join(OUT, f"{name}.wav"), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0


def boxcar(a, n):
    """Centred moving average (cumulative sum: fast for long windows)."""
    c = np.concatenate([[0.0], np.cumsum(np.pad(a.astype(np.float64), (n // 2, n - n // 2), mode="edge"))])
    return (c[n:n + len(a)] - c[:len(a)]) / n


def even_bed(a, win=0.4, max_gain=4.0, xfade=0.5):
    """Make a generated bed sit evenly under a film: a slow gain ride toward a constant RMS (at most +12 dB, so a
    true pause stays a pause), then the tail crossfaded into the head so it loops without a seam (film.mix repeats it).
    Loaded evf_ sounds are peak-normalised, so an even bed gives a predictable level for the spec's bed_db."""
    n = int(win * SR)
    env = np.sqrt(boxcar(a ** 2, n) + 1e-9)
    target = np.sqrt(np.mean(a ** 2))
    g = boxcar(np.clip(target / env, 1.0 / max_gain, max_gain), n)
    a = a * g
    x = int(xfade * SR)
    u = np.linspace(0.0, 1.0, x)
    head = a[:x] * np.sqrt(u) + a[-x:] * np.sqrt(1.0 - u)
    return np.concatenate([head, a[x:-x]])


def bandpass(a, lo, hi, order=2):
    n = len(a)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    g = np.ones_like(f)
    if hi:
        g *= 1.0 / np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        g *= 1.0 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(np.fft.rfft(a) * g, n)


def click(rng, f0=2600.0, body=760.0, dur=0.05, amp=1.0):
    """A brass armature hitting its stop: a bright damped ring over a dull wooden body thump."""
    t = np.arange(int(dur * SR)) / SR
    ring = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.006) + 0.5 * np.sin(2 * np.pi * f0 * 1.63 * t) * np.exp(-t / 0.004)
    thump = np.sin(2 * np.pi * body * t) * np.exp(-t / 0.012)
    tick = rng.standard_normal(len(t)) * np.exp(-t / 0.0015)
    return (0.55 * ring + 0.6 * thump + 0.4 * tick) * amp


def synth_key_click():
    """One down-up stroke of a telegraph sounder (the click and the clack), for cues on the keyed lever."""
    rng = np.random.default_rng(31)
    a = np.zeros(int(0.16 * SR), np.float32)
    c1 = click(rng, 2400, 700, 0.06, 1.0)
    c2 = click(rng, 3100, 900, 0.05, 0.7)
    a[:len(c1)] += c1
    o = int(0.075 * SR)
    a[o:o + len(c2)] += c2
    return a


def synth_ticks():
    """A pocket watch / clock ticking for 8 s (a quiet layer)."""
    rng = np.random.default_rng(7)
    a = np.zeros(8 * SR, np.float32)
    for k in range(int(8 / 0.2)):
        c = click(rng, 4200 if k % 2 else 3600, 1200, 0.02, 0.6 if k % 2 else 0.8)
        o = int(k * 0.2 * SR)
        a[o:o + len(c)] += c[:len(a) - o]
    return a


def synth_rat_skitter():
    """A rat scurrying over wet duckboards (claw ticks in quick strides, a soft patter of feet under them), then a
    short squeak when it stops."""
    rng = np.random.default_rng(64)
    dur, run = 1.9, 1.35
    a = np.zeros(int(dur * SR), np.float32)
    t0 = 0.0
    while t0 < run:
        k = t0 / run
        amp = min(1.0, k * 6.0) * (1.0 - 0.55 * max(0.0, k - 0.7) / 0.3)     # quick start, slowing at the end
        for j in range(int(rng.integers(2, 4))):                              # two or three claws a stride
            o = int((t0 + j * rng.uniform(0.012, 0.022)) * SR)
            c = click(rng, rng.uniform(2800, 4200), rng.uniform(900, 1400), 0.018, amp * rng.uniform(0.5, 1.0))
            a[o:o + len(c)] += c[:len(a) - o]
        n = int(0.03 * SR)
        o = int(t0 * SR)
        thud = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.006 * SR)) * 0.35 * amp
        a[o:o + n] += thud[:len(a) - o]
        t0 += 1.0 / rng.uniform(10.0, 14.0) * (1.0 + 0.5 * max(0.0, k - 0.7) / 0.3)
    # the squeak: a short rising chirp with a flutter
    o = int(1.55 * SR)
    t = np.arange(int(0.11 * SR)) / SR
    f = 3300 + 1100 * (t / t[-1]) + 160 * np.sin(2 * np.pi * 38 * t)
    sq = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 1.5 * 0.45
    a[o:o + len(sq)] += sq[:len(a) - o]
    return bandpass(a, 900, 7000)


def wind_down(src, out_name, total=None, hold=0.45, stop_frac=0.98):
    """A gramophone running down: play `src` normally for `hold` of the length, then the turntable slows (speed falls
    to zero, pitch with it), then the needle's run-out tick in the end groove."""
    p = os.path.join(OUT, f"{src}.wav")
    with wave.open(p, "rb") as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
    n = len(a) if total is None else int(total * SR)
    t = np.arange(n) / n
    speed = np.clip(1.0 - np.clip((t - hold) / (stop_frac - hold), 0.0, 1.0) ** 1.6, 0.0, 1.0)
    pos = np.cumsum(speed)
    pos = np.clip(pos, 0, len(a) - 2)
    out = np.interp(pos, np.arange(len(a)), a)
    out *= np.clip(speed * 1.6, 0, 1) ** 0.6          # the horn loses the low speeds
    rng = np.random.default_rng(5)
    stop = int(stop_frac * n)
    for k in range(4):
        o = stop - int(0.35 * SR) + int(k * 0.55 * SR)
        if 0 <= o < n:
            c = click(rng, 1800, 500, 0.03, 0.25)
            out[o:o + len(c)] += c[:n - o]
    return out


def run_synth(only):
    os.makedirs(OUT, exist_ok=True)
    if not only or "evf_key_click" in only:
        write("evf_key_click", synth_key_click())
    if not only or "evf_ticks" in only:
        write("evf_ticks", synth_ticks())
    if not only or "evf_rat_skitter" in only:
        write("evf_rat_skitter", synth_rat_skitter())
    if (not only or "evf_wind_down" in only) and os.path.exists(os.path.join(OUT, "evf_gramophone.wav")):
        write("evf_wind_down", wind_down("evf_gramophone", "evf_wind_down", total=6.0, hold=0.38))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--even":
        # one-off: even + loop beds generated before even_bed existed (raw ElevenLabs conversions)
        for name in sys.argv[2:]:
            write(name, even_bed(read(name)))
        return
    if len(sys.argv) > 1 and sys.argv[1] == "--synth":
        run_synth(set(sys.argv[2:]))
        return
    run_elevenlabs(sys.argv[1], set(sys.argv[2:]))
    print("SOUNDS DONE")


if __name__ == "__main__":
    main()
