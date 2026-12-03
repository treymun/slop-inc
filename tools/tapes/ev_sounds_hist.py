"""Sounds for the real-history tapes (hi_*, 2019 and today, 1997 camcorder look): ElevenLabs beds for the big
scenes plus numpy-synthesised one-shots (camera shutters, flash whine, firework bursts, crackle, quindar tones ...).

Usage:  python tools/tapes/ev_sounds_hist.py <path-to-key-file> [name ...]     ElevenLabs sounds (skips existing)
        python tools/tapes/ev_sounds_hist.py --synth [name ...]                synthesised sounds (always rewritten)
Writes art_src/tapes/sounds/evh_<name>.wav (mono 32 kHz), the library tape_audio.py mixes from.
The key is read from a file so it never lands in shell history or the repo. Synth output is deterministic (seeded).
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
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "art_src", "tapes", "sounds"))
SR = 32000
MIC = "recorded on a cheap 1990s camcorder microphone, close and slightly muffled"

# --------------------------------------------------------------------------------------------- ElevenLabs
SOUNDS = {
    "evh_press": (f"A crowded press conference hall, journalists murmuring, then a big burst of applause and a storm of "
                  f"camera shutters clicking and flashes firing all at once, {MIC}", 6.0),
    "evh_cathedral": (f"Evening by a river in Paris, a huge crowd watching a cathedral burn, a deep distant roar of fire, "
                      f"French two-tone fire engine sirens, people murmuring and crying, {MIC}", 7.0),
    "evh_gasp": (f"A large crowd outdoors gasps in horror all at once and cries out, then shocked murmuring, {MIC}", 3.0),
    "evh_bushfire": (f"A beach under thick bushfire smoke, strong hot wind gusts buffeting the microphone, a distant roar "
                     f"of fire, small waves, people murmuring anxiously, a child coughing, {MIC}", 7.0),
    "evh_launch": (f"A crowd on a Florida beach cheering and whooping as a rocket lifts off, a deep crackling rocket rumble "
                   f"rolling in from far away across the water, {MIC}", 7.0),
    "evh_control": (f"A large mission control room erupts in cheering, shouting and applause, people jumping and clapping, "
                    f"{MIC}", 5.0),
    "evh_digger": (f"Desert wind blowing over a canal bank, a diesel excavator engine revving and its hydraulics whining, "
                   f"the bucket scraping sand, a ship's horn far away, {MIC}", 7.0),
    "evh_stadium": (f"A huge packed football stadium, tens of thousands of fans roaring and chanting, air horns blaring, "
                    f"drums, {MIC}", 7.0),
    "evh_harbour": (f"Fireworks exploding over a harbour at night, deep booms echoing off the water, crackling, a crowd on "
                    f"the waterfront cheering, oohs and aahs, a ship's horn, {MIC}", 7.0),
    "evh_eclipse": (f"A crowd on a rooftop on a summer evening, cicadas, then people gasp, cheer and applaud in wonder as "
                    f"it suddenly goes dark, a dog barking far away, {MIC}", 7.0),
    "evh_temple": (f"A crowd among huge ancient stone columns in a hot midday wind, people cheering, whistling and "
                   f"applauding in wonder, voices echoing off stone, {MIC}", 6.0),
    "evh_opening": (f"An opening ceremony in a huge stadium at night, a giant crowd roaring, fireworks booming overhead, "
                    f"a big flame igniting with a whoosh, {MIC}", 7.0),
    "evh_hill": (f"A quiet night on a hilltop, crickets chirping, light wind, a small group of people whispering "
                 f"excitedly and gasping softly, {MIC}", 6.0),
}


def credits_left(key, last=None):
    """Credits left on the account (retries when rate-limited; falls back to the last known figure)."""
    import time
    for k in range(5):
        try:
            req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": key})
            d = json.load(urllib.request.urlopen(req, timeout=60))
            return d["character_limit"] - d["character_count"]
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(3 + 4 * k)
    return last


def generate(key, text, dur, dest):
    body = json.dumps({"text": text, "duration_seconds": max(0.5, dur), "prompt_influence": 0.5}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=body, method="POST", headers={
        "xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
            f.write(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}")


def run_elevenlabs(keyfile, only):
    key = open(keyfile, encoding="utf-8").read().strip()
    os.makedirs(OUT, exist_ok=True)
    left = credits_left(key)
    print(f"credits left before: {left}", flush=True)
    for name, (text, dur) in SOUNDS.items():
        if only and name not in only:
            continue
        wav = os.path.join(OUT, f"{name}.wav")
        if os.path.exists(wav):
            continue
        if left < 6000:
            print("account below 6000 credits: stopping", flush=True)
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
        now = credits_left(key, left)
        print(f"{name}: ok ({left - now} credits since the last check, all agents)", flush=True)
        left = now
    print(f"credits left after: {left}", flush=True)


# --------------------------------------------------------------------------------------------- synthesis
def _rng(name):
    return np.random.default_rng(zlib.crc32(name.encode()))


def fft_filter(a, lo=None, hi=None, order=2):
    n = len(a)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    g = np.ones_like(f)
    if hi:
        g *= 1.0 / np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        g *= 1.0 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(np.fft.rfft(a) * g, n)


def env_ad(n, att, dec):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(1e-4, att)) * np.exp(-t / max(1e-4, dec))


def room(a, rng, size=0.25, mix=0.25):
    """A cheap diffuse tail (filtered decaying noise convolved in)."""
    n = int(size * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (size * SR / 5))
    ir = fft_filter(ir, lo=200, hi=5000)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    wet = np.convolve(a, ir)[:len(a) + n]
    out = np.concatenate([a, np.zeros(n)])[:len(wet)] * (1 - mix) + wet * mix
    return out


def shutter(rng, n_clicks=1):
    """A 35 mm SLR shutter: mirror slap + curtain click, a few ms apart."""
    out = np.zeros(int(0.16 * SR))
    pos = 0
    for k in range(n_clicks):
        for (dt, amp, hi) in ((0.0, 1.0, 6500), (0.035 + rng.uniform(-0.005, 0.01), 0.7, 5000), (0.07, 0.35, 3000)):
            s = pos + int(dt * SR)
            m = int(0.012 * SR)
            b = fft_filter(rng.standard_normal(m), lo=900, hi=hi) * env_ad(m, 0.0005, 0.0025) * amp
            out[s:s + m] += b[:len(out) - s]
    return out


def synth_shutters(name):
    """Scattered press-camera shutters with flash-recharge whines (the reveal)."""
    rng = _rng(name)
    dur = 3.5
    out = np.zeros(int(dur * SR))
    t = 0.0
    while t < dur - 0.3:
        s = shutter(rng)
        i = int(t * SR)
        out[i:i + len(s)] += s[:len(out) - i] * rng.uniform(0.3, 1.0)
        if rng.random() < 0.35:
            # flash capacitor whine climbing after the pop
            m = int(rng.uniform(0.4, 0.9) * SR)
            tt = np.arange(m) / SR
            f = 2600 + 3800 * (tt / tt[-1]) ** 0.6
            w = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.05 * np.exp(-tt / 0.5)
            out[i:i + m] += w[:len(out) - i]
        t += rng.exponential(0.12) + 0.03
    return room(out, rng, 0.35, 0.3)


def synth_flash(name):
    """One photo flash: a shutter, the flash pop and the rising recharge whine."""
    rng = _rng(name)
    s = shutter(rng)
    m = int(0.8 * SR)
    tt = np.arange(m) / SR
    f = 2400 + 4200 * (tt / tt[-1]) ** 0.5
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.08 * np.exp(-tt / 0.6)
    out = np.zeros(m)
    out[:len(s)] += s
    out += w
    return out


def synth_boom(name):
    """A firework shell bursting overhead: a hard crack, a low thump and a rolling echo."""
    rng = _rng(name)
    n = int(2.4 * SR)
    t = np.arange(n) / SR
    crack = fft_filter(rng.standard_normal(n), lo=300, hi=6000) * env_ad(n, 0.0008, 0.02)
    f = 90 * np.exp(-t / 0.25) + 45
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.003, 0.22)
    body = fft_filter(rng.standard_normal(n), hi=900) * env_ad(n, 0.004, 0.18) * 2.0
    echo = np.zeros(n)
    for (d, g) in ((0.32, 0.4), (0.61, 0.25), (0.95, 0.14)):
        i = int(d * SR)
        echo[i:] += (body + crack * 0.4)[:n - i] * g
    a = crack * 1.0 + thump * 0.9 + body * 0.6 + fft_filter(echo, hi=1500)
    return np.tanh(a * 1.5)


def synth_crackle(name):
    """Crackling stars after a burst (a 'crossette' / glitter tail): dense random pops thinning out."""
    rng = _rng(name)
    n = int(2.2 * SR)
    out = np.zeros(n)
    t = 0.0
    while t < 2.0:
        i = int(t * SR)
        m = int(0.006 * SR)
        b = fft_filter(rng.standard_normal(m), lo=1500, hi=7000) * env_ad(m, 0.0003, 0.0015) * rng.uniform(0.2, 1.0)
        out[i:i + m] += b
        t += rng.exponential(0.008 + 0.03 * t)
    return room(out, rng, 0.5, 0.35)


def synth_whoosh(name):
    """A gas cauldron lighting: a rising roar of flame."""
    rng = _rng(name)
    n = int(3.0 * SR)
    t = np.arange(n) / SR
    nz = rng.standard_normal(n)
    a = fft_filter(nz, lo=60, hi=900) * np.minimum(1, t / 0.35) * (0.6 + 0.4 * np.exp(-t / 0.8))
    a += fft_filter(nz, lo=1200, hi=4000) * env_ad(n, 0.05, 0.35) * 0.5
    flick = 1 + 0.25 * fft_filter(rng.standard_normal(n), hi=12)
    return a * flick * np.minimum(1, (3.0 - t) / 0.5)


def synth_quindar(name):
    """Two NASA-style quindar beeps (key on 2525 Hz, key off 2475 Hz) with a burst of radio hiss between."""
    rng = _rng(name)
    n = int(1.4 * SR)
    out = np.zeros(n)
    m = int(0.25 * SR)
    tt = np.arange(m) / SR
    tone = lambda f: np.sin(2 * np.pi * f * tt) * np.minimum(1, np.minimum(tt, tt[-1] - tt) / 0.005)
    out[:m] += tone(2525) * 0.5
    hs = fft_filter(rng.standard_normal(int(0.8 * SR)), lo=500, hi=3000) * 0.12
    out[m:m + len(hs)] += hs
    out[n - m:] += tone(2475) * 0.5
    return out


def synth_clunk(name):
    """A slide projector advancing (the black hole picture comes up)."""
    rng = _rng(name)
    n = int(0.6 * SR)
    a = np.zeros(n)
    for (d, g, lo, hi) in ((0.0, 1.0, 150, 2500), (0.12, 0.6, 300, 4000), (0.2, 0.4, 100, 1200)):
        i = int(d * SR)
        m = int(0.05 * SR)
        a[i:i + m] += fft_filter(rng.standard_normal(m), lo=lo, hi=hi) * env_ad(m, 0.001, 0.01) * g
    return a


def synth_spire(name):
    """Timber and lead giving way: a groaning crack, a deep collapse and a rush of sparks."""
    rng = _rng(name)
    n = int(3.0 * SR)
    t = np.arange(n) / SR
    crack = fft_filter(rng.standard_normal(n), lo=200, hi=5000) * env_ad(n, 0.002, 0.05)
    rumble = fft_filter(rng.standard_normal(n), lo=40, hi=400) * np.exp(-((t - 0.6) / 0.6) ** 2) * 1.5
    roar = fft_filter(rng.standard_normal(n), lo=300, hi=3000) * np.exp(-((t - 0.9) / 0.9) ** 2) * 0.5
    a = crack + rumble + roar
    return np.tanh(a * 1.2)


def synth_whistle(name):
    """A referee's pea whistle: a long trilling blast near 3.2 kHz (the pea flutters the pitch), a little room."""
    rng = _rng(name)
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    trill = 1.0 + 0.035 * np.sign(np.sin(2 * np.pi * 26 * t)) + 0.01 * np.sin(2 * np.pi * 7 * t)
    ph = np.cumsum(2 * np.pi * 3150 * trill / SR)
    env = np.clip(t / 0.02, 0, 1) * np.clip((1.0 - t) / 0.08, 0, 1)
    a = (np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.1 * fft_filter(rng.standard_normal(n), lo=2500, hi=5000)) * env
    return room(a, rng, 0.3, 0.3)


def synth_fwhistle(name):
    """A celebratory two-finger whistle from someone in the room: a sharp rising-then-falling tone near 2.8 kHz,
    breathy, twice."""
    rng = _rng(name)
    n = int(1.3 * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for t0, dur, f0, f1 in ((0.0, 0.42, 2350.0, 3050.0), (0.55, 0.7, 2500.0, 3150.0)):
        m = (t >= t0) & (t < t0 + dur)
        u = np.clip((t - t0) / dur, 0, 1)
        f = f0 + (f1 - f0) * np.sin(np.pi * np.minimum(u * 1.4, 1.0) * 0.5) - 350.0 * np.clip(u - 0.75, 0, 1) * 4
        ph = np.cumsum(2 * np.pi * f / SR)
        env = np.clip((t - t0) / 0.03, 0, 1) * np.clip((t0 + dur - t) / 0.06, 0, 1) * m
        out += (np.sin(ph) + 0.12 * np.sin(2 * ph)) * env
    out += 0.08 * fft_filter(rng.standard_normal(n), lo=2000, hi=4500) * (np.abs(out) > 0.05)
    return room(out, rng, 0.35, 0.25)


def synth_crickets(name):
    """A summer night on a hill: field crickets chirping in pulses (4.4-4.9 kHz) at a few distances, soft wind."""
    rng = _rng(name)
    n = int(7.0 * SR)
    t = np.arange(n) / SR
    out = fft_filter(rng.standard_normal(n), lo=80, hi=700) * 0.05 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * t))
    for k in range(7):
        f0 = rng.uniform(4300, 4950)
        rate = rng.uniform(2.2, 3.4)          # chirps per second
        ph0 = rng.uniform(0, 1)
        g = rng.uniform(0.08, 0.3)
        chirp_on = ((t * rate + ph0) % 1.0) < 0.18
        pulse = (np.sin(2 * np.pi * 32 * t) > 0) & chirp_on
        env = np.convolve(pulse.astype(np.float64), np.ones(60) / 60, mode="same")
        out += np.sin(2 * np.pi * f0 * t + rng.uniform(0, 6)) * env * g
    return out


def synth_room(name):
    """Mission-control room tone: air handling, a low equipment hum, keyboard ticks and a soft murmur of voices."""
    rng = _rng(name)
    n = int(7.0 * SR)
    t = np.arange(n) / SR
    out = fft_filter(rng.standard_normal(n), lo=60, hi=900) * 0.25
    out += (np.sin(2 * np.pi * 120 * t) * 0.03 + np.sin(2 * np.pi * 240 * t) * 0.015)
    mur = fft_filter(rng.standard_normal(n), lo=250, hi=1600)
    mur *= 0.12 * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 0.7 * t + np.sin(2 * np.pi * 0.23 * t) * 3)))
    out += mur
    for _ in range(40):
        i = int(rng.uniform(0, n - 400))
        m = 300
        out[i:i + m] += fft_filter(rng.standard_normal(m), lo=2000, hi=6000) * env_ad(m, 0.0005, 0.004) * 0.12
    return out


def synth_wind(name):
    """Hot gusty wind buffeting a camcorder microphone (low rumble that swells and drops)."""
    rng = _rng(name)
    n = int(7.0 * SR)
    t = np.arange(n) / SR
    g = 0.5 + 0.5 * np.clip(np.sin(2 * np.pi * 0.21 * t + 1.0) + 0.6 * np.sin(2 * np.pi * 0.57 * t), -1, 1)
    out = fft_filter(rng.standard_normal(n), lo=30, hi=400) * g * 0.8
    out += fft_filter(rng.standard_normal(n), lo=600, hi=3000) * g * 0.08
    return out


def synth_drums(name):
    """Supporters' bass drums in the stands: a big bombo and a snare-ish tom beating a chant rhythm (~126 bpm),
    roomy and distant."""
    rng = _rng(name)
    n = int(7.0 * SR)
    out = np.zeros(n)
    beat = 60.0 / 126
    pattern = [0, 1, 2, 2.5, 3]               # boom - boom - boom-boom - boom
    for bar in range(4):
        for p_ in pattern:
            t0 = (bar * 4 + p_) * beat * 0.5 + rng.uniform(-0.01, 0.01)
            i = int(t0 * SR)
            m = int(0.35 * SR)
            if i + m >= n:
                continue
            tt = np.arange(m) / SR
            f = 150 * np.exp(-tt * 9) + 70
            hit = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 11)
            hit += fft_filter(rng.standard_normal(m), lo=900, hi=4000) * np.exp(-tt * 60) * 0.5
            out[i:i + m] += hit * rng.uniform(0.8, 1.0)
    return room(out, rng, 0.45, 0.35)


def synth_bump(name):
    """Camcorder handling noise: a sharp tick of the casing against a ring or strap (sub-millisecond) and a soft thump
    as the hand shifts its grip (used where the person filming gets jostled)."""
    rng = _rng(name)
    n = int(0.5 * SR)
    a = np.zeros(n)
    i = int(0.01 * SR)
    a[i] = 1.0
    a[i + 1] = -0.7
    a[i + 2] = 0.3
    m = int(0.12 * SR)
    tt = np.arange(m) / SR
    a[i:i + m] += np.sin(2 * np.pi * 140 * tt) * np.exp(-tt * 40) * 0.12
    return a


def synth_horn(name):
    """A fan's compressed-air horn blasting right beside the camcorder: a two-note brassy blare that overloads the mic."""
    rng = _rng(name)
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    a = np.zeros(n)
    for f0, g in ((372.0, 1.0), (468.0, 0.8)):
        ph = 2 * np.pi * f0 * t * (1 + 0.003 * np.sin(2 * np.pi * 5 * t))
        saw = sum(np.sin(k * ph) / k for k in range(1, 14))
        a += saw * g
    env = np.clip(t / 0.03, 0, 1) * np.clip((1.25 - t) / 0.1, 0, 1)
    a = np.tanh(a * env * 1.5)
    a = fft_filter(a, lo=250, hi=5000)
    return room(a, rng, 0.35, 0.25)


SYNTH = {
    "evh_shutters": synth_shutters,
    "evh_flash": synth_flash,
    "evh_boom": synth_boom,
    "evh_boom2": synth_boom,
    "evh_crackle": synth_crackle,
    "evh_whoosh": synth_whoosh,
    "evh_quindar": synth_quindar,
    "evh_clunk": synth_clunk,
    "evh_spire": synth_spire,
    "evh_whistle": synth_whistle,
    "evh_fwhistle": synth_fwhistle,
    "evh_crickets": synth_crickets,
    "evh_room": synth_room,
    "evh_wind": synth_wind,
    "evh_drums": synth_drums,
    "evh_bump": synth_bump,
    "evh_horn": synth_horn,
}


def write(name, a):
    a = np.asarray(a, np.float64)
    a = a / (np.max(np.abs(a)) + 1e-9) * 0.9
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    print(f"{name}: synth {len(a) / SR:.2f}s", flush=True)


def run_synth(only):
    for name, fn in SYNTH.items():
        if only and name not in only:
            continue
        write(name, fn(name))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--synth":
        run_synth(set(sys.argv[2:]))
    else:
        run_elevenlabs(sys.argv[1], set(sys.argv[2:]))
    print("SOUNDS DONE")


if __name__ == "__main__":
    main()
