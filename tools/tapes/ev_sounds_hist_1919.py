"""Sounds for the 1919-1922 real-history newsreel films (hi_* in tapes_hist_1919.json): the ElevenLabs sound-generation
API for the hard ones, plus a few cut or synthesised from those (--derive).

Usage:  python tools/tapes/ev_sounds_hist_1919.py <path-to-key-file> [name ...]     generate the missing ones
        python tools/tapes/ev_sounds_hist_1919.py --derive                          synthesise the derived ones
            (evh19_stave_crack, evh19_tune_sweep, evh19_guns_salute, evh19_klaxon, evh19_bed_street, evh19_bed_parlour,
             evh19_bed_tomb)
Writes art_src/tapes/sounds/evh19_<name>.wav (mono 32 kHz). Existing files are skipped (delete one to regenerate it).
The key is read from a file so it never lands in shell history or the repo. film.py ages everything afterwards like an
early optical soundtrack, so the prompts describe the scene, not the recording.
"""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "art_src", "tapes", "sounds"))
SR = 32000

# (the cannon salute, klaxon and the street / parlour / tomb beds are synthesised in derive() instead, to keep the
# ElevenLabs spend inside the budget)
SOUNDS = {
    # --- hi_transatlantic: nose-down in the bog near Clifden, June 1919
    "evh19_bed_bog": ("A wide open peat bog in the west of Ireland on a grey misty morning, a strong cold wind gusting across "
                      "the heather and grass, a curlew calling far away, nothing else, outdoors", 6.0),
    "evh19_engine_die": ("A big old 1919 twelve-cylinder aeroplane engine misfiring, sputtering and coughing as it dies, then "
                         "a wooden propeller clicking round slowly to a stop, outdoors", 5.0),
    "evh19_shouts_bog": ("Several excited countrymen shouting to each other and running across a wet bog towards something, "
                         "splashing squelching footsteps, outdoors, a little distant", 5.0),
    # --- hi_versailles: the Hall of Mirrors, 28 June 1919
    "evh19_hall_murmur": ("A hushed, crowded palace hall with a very high ceiling, many men in formal dress murmuring quietly, "
                          "chairs creaking, a dry cough, polished shoes on a parquet floor, long echo", 7.0),
    "evh19_pen_sign": ("A steel dip pen dipped in an inkwell, then scratching a long signature onto thick paper on a wooden "
                       "table, close, in a quiet room", 3.0),
    # --- hi_peace_day: the victory parade, 19 July 1919
    "evh19_parade_cheer": ("A huge crowd lining a city street roaring and cheering hurrah for a victory parade, whistles, "
                           "clapping, hats thrown, outdoors, 1919", 7.0),
    "evh19_parade_band": ("A military brass band playing a brisk quick march in the street, cornets, trombones, tubas and a "
                          "bass drum, soldiers' boots marching in step on the road, outdoors, 1919", 8.0),
    # --- hi_prohibition: agents empty the barrels into the drain, January 1920
    "evh19_axe_barrel": ("A heavy axe smashing into a full wooden whiskey barrel, staves cracking and splintering, liquid "
                         "bursting out and splashing on the pavement, outdoors", 2.5),
    "evh19_liquor_drain": ("Liquor gushing out of a broken wooden barrel and pouring into a street storm drain, glugging, "
                           "splashing and gurgling down the grate, outdoors", 5.0),
    # --- hi_suffrage: women win the vote, August 1920
    "evh19_suffrage_march": ("A parade of women marching down a city street singing a hymn together, a big drum keeping time, "
                             "onlookers cheering and clapping, outdoors, 1920", 7.0),
    # --- hi_wireless: the first broadcast of election returns, November 1920
    "evh19_wireless": ("An early 1920 wireless receiver being tuned: crackling static, whistling squeals rising and falling, "
                       "then a faint distant man's voice reading out numbers through a horn loudspeaker", 6.0),
    # --- hi_tutankhamun: the sealed doorway, November 1922
}


def generate(key, text, dur, dest):
    body = json.dumps({"text": text, "duration_seconds": max(0.5, dur), "prompt_influence": 0.5}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=body, method="POST", headers={
        "xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
            f.write(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}")


def remaining(key):
    """Credits left on the account (None if the endpoint is busy: it rate-limits while other jobs run)."""
    import time
    for k in range(4):
        try:
            req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": key})
            d = json.load(urllib.request.urlopen(req, timeout=60))
            return int(d.get("character_limit", 0)) - int(d.get("character_count", 0))
        except urllib.error.HTTPError:
            time.sleep(3 + 4 * k)
    return None


# rough cost per generated second (sound effects with a set duration), for this script's own tally
CREDITS_PER_S = 40


# ------------------------------------------------------------------------------------------------ derived sounds
def load(name):
    with wave.open(os.path.join(OUT, f"{name}.wav"), "rb") as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        sr = w.getframerate()
    if sr != SR:
        t = np.arange(int(len(a) * SR / sr)) * sr / SR
        a = np.interp(t, np.arange(len(a)), a)
    return a


def save(name, a):
    a = np.asarray(a, np.float32)
    a = a * (0.9 / max(1e-6, float(np.abs(a).max())))
    with wave.open(os.path.join(OUT, f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    print(f"{name}: derived ({len(a) / SR:.2f}s)", flush=True)


def lp(a, hz):
    f = np.fft.rfftfreq(len(a), 1.0 / SR)
    return np.fft.irfft(np.fft.rfft(a) / np.sqrt(1 + (f / hz) ** 4), len(a))


def hp(a, hz):
    f = np.fft.rfftfreq(len(a), 1.0 / SR)
    return np.fft.irfft(np.fft.rfft(a) / np.sqrt(1 + (hz / np.maximum(f, 1e-3)) ** 4), len(a))


def reverb(a, secs=1.2, hz=900, wet=0.5, seed=0):
    """A cheap room: convolve with exponentially decaying low-passed noise."""
    rng = np.random.default_rng(seed)
    n = int(secs * SR)
    ir = lp(rng.standard_normal(n), hz) * np.exp(-np.arange(n) / SR * 5.0 / secs)
    ir /= np.abs(ir).sum() ** 0.5 * 8
    y = np.fft.irfft(np.fft.rfft(a, len(a) + n) * np.fft.rfft(ir, len(a) + n), len(a) + n)[:len(a)]
    return a * (1 - wet) + y * wet * (np.abs(a).max() / max(1e-6, np.abs(y).max()))


def loopable(a, xf=0.5):
    """Fold the tail over the head so the bed loops without a seam."""
    n = int(xf * SR)
    out = a[:-n].copy()
    ramp = np.linspace(0, 1, n)
    out[:n] = a[:n] * ramp + a[-n:] * (1 - ramp)
    return out


def derive_beds(rng):
    # three distant cannon of a salute, heard indoors through tall windows
    n = int(4.2 * SR)
    a = np.zeros(n)
    for t0 in (0.15, 1.45, 2.75):
        i = int(t0 * SR)
        m = int(1.2 * SR)
        t = np.arange(m) / SR
        boom = lp(rng.standard_normal(m), 160) * np.exp(-t / 0.28) * 3 + np.sin(2 * np.pi * 42 * t) * np.exp(-t / 0.35) * 0.8
        a[i:i + m] += boom[:n - i]
    save("evh19_guns_salute", lp(reverb(a, 1.6, 500, 0.55, 1), 700))
    # an old motor klaxon: ah-ooga, twice
    n = int(2.0 * SR)
    a = np.zeros(n)
    for t0 in (0.05, 0.95):
        m = int(0.78 * SR)
        t = np.arange(m) / SR
        f = np.where(t < 0.26, 190 + 260 * (t / 0.26) ** 0.7, 450 - 120 * np.clip((t - 0.42) / 0.1, 0, 1))
        ph = np.cumsum(f) / SR
        saw = 2 * (ph % 1.0) - 1
        env = np.clip(t / 0.02, 0, 1) * np.clip((0.78 - t) / 0.06, 0, 1) * (1 + 0.35 * np.sin(2 * np.pi * 72 * t))
        i = int(t0 * SR)
        a[i:i + m] += np.tanh(saw * 2.5) * env
    save("evh19_klaxon", reverb(lp(hp(a, 350), 2600), 0.6, 1500, 0.25, 2))
    # a cold street: the watchers' murmur, wind along the houses, a horse and cart clopping by, a motor idling
    mur = load("evh19_hall_murmur")[:int(6.6 * SR)]
    mur = lp(hp(mur, 220), 2800) * 0.8
    n = len(mur)
    t = np.arange(n) / SR
    wind = lp(rng.standard_normal(n), 380) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * t + 1.0)) * 1.4
    clops = np.zeros(n)
    k = 0
    for tt in np.arange(0.4, 5.6, 0.27):
        i = int((tt + (0.06 if k % 2 else 0.0)) * SR)
        m = int(0.07 * SR)
        tk = np.arange(m) / SR
        c = sum(np.sin(2 * np.pi * f * tk) for f in (620, 910, 1500)) * np.exp(-tk * 70)
        clops[i:i + m] += c[:n - i] * (0.25 + 0.75 * np.sin(np.pi * tt / 6.0) ** 2)
        k += 1
    motor = lp(np.sign(np.sin(2 * np.pi * 26 * t + 0.3 * np.sin(2 * np.pi * 3.1 * t))), 240) * 0.25
    save("evh19_bed_street", loopable(mur + wind * 0.5 + reverb(clops, 0.5, 2000, 0.3, 3) * 0.35 + motor))
    # a parlour at night: the mantel clock, the coal fire, the room
    n = int(6.5 * SR)
    t = np.arange(n) / SR
    a = lp(rng.standard_normal(n), 180) * 0.25 + lp(rng.standard_normal(n), 2500) * 0.02
    for k, tt in enumerate(np.arange(0.1, 6.5, 0.5)):
        i = int(tt * SR)
        m = int(0.04 * SR)
        tk = np.arange(m) / SR
        a[i:i + m] += (np.sin(2 * np.pi * (2300 if k % 2 else 1850) * tk) * np.exp(-tk * 160) * 0.7)[:n - i]
    pops = (rng.random(n) < 0.0009) * rng.uniform(-1, 1, n)
    a += reverb(hp(pops, 800), 0.25, 3000, 0.4, 4) * 1.2
    save("evh19_bed_parlour", loopable(reverb(a, 0.5, 2500, 0.2, 5)))
    # deep in the rock: a dead hush, a candle fluttering, someone breathing, a trickle of sand
    n = int(6.5 * SR)
    t = np.arange(n) / SR
    a = lp(rng.standard_normal(n), 70) * 0.6
    a += lp(rng.standard_normal(n), 160) * (0.3 + 0.3 * np.abs(np.sin(2 * np.pi * 1.7 * t))) * 0.4
    breath = hp(lp(rng.standard_normal(n), 1400), 300) * np.clip(np.sin(2 * np.pi * t / 3.2), 0, 1) ** 2 * 0.35
    sand = hp(rng.standard_normal(n), 2000) * (rng.random(n) < 0.08) * np.exp(-((t - 3.8) / 0.7) ** 2) * 0.5
    save("evh19_bed_tomb", loopable(reverb(a + breath + sand, 0.9, 1200, 0.35, 6)))


def derive():
    rng = np.random.default_rng(1919)
    derive_beds(np.random.default_rng(1920))
    # a single wooden stave crack (the axe's second blow lands on a staved-in barrel): a damped knock + splinter noise
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    knock = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((190, 28), (410, 40), (870, 60), (1500, 90)))
    splinter = hp(rng.standard_normal(n), 900) * np.exp(-t * 14) * (rng.random(n) < 0.25)
    save("evh19_stave_crack", knock * 0.6 + splinter * 0.9)
    # a tuning sweep for the wireless (heterodyne whistle gliding down to zero beat, over crackle)
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    f0 = 2600 * np.exp(-t * 2.6) + 40
    ph = 2 * np.pi * np.cumsum(f0) / SR
    whistle = np.sin(ph) * (0.35 + 0.65 * np.clip(1 - t / 1.6, 0, 1))
    crackle = lp(rng.standard_normal(n), 3500) * 0.25 + (rng.random(n) < 0.004) * rng.uniform(-1, 1, n)
    save("evh19_tune_sweep", whistle * 0.5 + crackle * 0.5)


def main():
    if "--derive" in sys.argv:
        derive()
        return
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    only = set(sys.argv[2:])
    os.makedirs(OUT, exist_ok=True)
    left0 = remaining(key)
    print(f"credits remaining before: {left0}", flush=True)
    spent = 0
    for name, (text, dur) in SOUNDS.items():
        if only and name not in only:
            continue
        wav = os.path.join(OUT, f"{name}.wav")
        if os.path.exists(wav):
            continue
        left = remaining(key)
        if left is not None and left < 6000:
            print("account below 6000 credits: stopping", flush=True)
            break
        spent += int(dur * CREDITS_PER_S)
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
    left1 = remaining(key)
    print(f"credits remaining after: {left1}; this run ~{spent} (account-wide change "
          f"{(left0 - left1) if (left0 is not None and left1 is not None) else '?'}, other jobs included)", flush=True)


if __name__ == "__main__":
    main()
