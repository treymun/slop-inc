"""Synthesises Slop Inc's interface and pickup sounds, designed for comfort (numpy only, see tools/audio_dsp.py).

    python tools/make_ui_sounds.py            # writes assets/audio/sfx/*.wav + art_src/audio_preview/ui_sounds_preview.wav
    python tools/make_ui_sounds.py --measure  # also prints the measurement table

Rules every sound follows (the old ElevenLabs clicks/pops peaked near 0 dBFS with most of their power above 2-6 kHz):
  * short (clicks and pops 40-150 ms; open/close swells ~250 ms) and they end on true silence
  * a rounded 2-5 ms raised-cosine attack, never a zero-attack spike
  * power mostly 300 Hz-2 kHz; 4th-order low-pass at 3-4 kHz, high-pass under ~150-220 Hz (no rumble, nothing piercing)
  * peaks -10 to -14 dBFS (dna_tick lower: it repeats quickly), levels matched on 100 ms K-weighted loudness

Sounds (AudioManager.play_sfx looks for "<name>_<era>" first, so e.g. ui_click_e1919 replaces ui_click in 1919;
the plain name is the modern sound and the fallback):
  ui_click          modern: soft rounded tap, a warm damped "tock" with a felt touch
  ui_click_e1919    muted wooden typewriter key: key-down thock + softer key-up, faint brass ring
  ui_click_e2019    soft broadcast-console blip (G5 sine over a G4 body)
  ui_open/_close    modern: airy band-passed swell rising (open) / falling (close) with a soft fifth glide
  ui_*_e1919        a card or wooden drawer sliding, ending on a soft wooden stop
  ui_*_e2019        a short TV-graphic swoosh with a soft major-third two-note bloop up / down
  pop_dna           soft rounded bubble "bloop" rising ~0.9 octave
  pop_cure          cooler cousin: a soft glassy tink (C6 with inharmonic partials, low-passed) over a small bloop
  dna_tick          barely-there 40 ms blip (callers pitch it up per mote; low-passed so 1.6x stays soft)
  collect_mp        reward: a bloop then a soft two-note bell (G5 -> D6)
  evolve_purchase   the ElevenLabs squelch kept, tamed: rounded onset (it started at -4 dBFS on sample 1),
                    gentle low-pass, shortened tail, -8 dB (source: art_src/audio_bak/evolve_purchase_el.wav)
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_dsp import (SR, HEADER, decay, fmt_row, highpass, lowpass, max_loudness, measure, peak_db,  # noqa: E402
                       phase, ramp_in, ramp_out, read_wav, stereo, svf, t_axis, write_wav)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "assets", "audio", "sfx")
PREVIEW = os.path.join(ROOT, "art_src", "audio_preview", "ui_sounds_preview.wav")
EVOLVE_SRC = os.path.join(ROOT, "art_src", "audio_bak", "evolve_purchase_el.wav")

rng = np.random.default_rng(1919)


def noise(n, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    return r.normal(0.0, 1.0, n)


def finish(x, lp=3800.0, hp=150.0, fade_ms=10.0, attack_ms=3.0, lp_order=4):
    """Band-limit, round the attack, fade to silence."""
    x = highpass(x, hp, 2)
    x = lowpass(x, lp, lp_order)
    n = len(x)
    return x * ramp_in(n, attack_ms) * ramp_out(n, fade_ms)


# ------------------------------------------------------------------ clicks

def click_modern():
    t = t_axis(0.075)
    f = 470.0 + 110.0 * np.exp(-t / 0.012)                 # 580 -> 470 Hz: a tiny downward "tock" glide
    body = np.sin(phase(f)) * decay(t, 0.020)
    knock = np.sin(phase(f * 2.37)) * decay(t, 0.007) * 0.26   # inharmonic, like a small solid body
    touch = svf(noise(len(t), 11), 1700.0, 1.4, "bp") * decay(t, 0.0025) * 0.55   # felt contact
    return finish(body + knock + touch, lp=3300.0, hp=140.0, attack_ms=3.0, fade_ms=12.0)


def _key_strike(t, t0, amp, fs, seed):
    """One muted typewriter key event: a soft thock plus short wooden modes, a faint brass ring."""
    tt = t - t0
    on = (tt >= 0).astype(float)
    exc = noise(len(t), seed) * decay(t, 0.0022, t0) * ramp_in(len(t), 2.0, delay_ms=t0 * 1000.0)
    wood = svf(exc, 880.0 * fs, 8.0, "bp") + 0.6 * svf(exc, 1700.0 * fs, 10.0, "bp")
    thock = np.sin(2 * np.pi * 330.0 * fs * np.maximum(tt, 0)) * decay(t, 0.012, t0) * 0.32
    brass = np.sin(2 * np.pi * 2280.0 * fs * np.maximum(tt, 0)) * decay(t, 0.030, t0) * 0.035
    return amp * on * (wood * 3.0 + thock + brass)


def click_1919():
    t = t_axis(0.10)
    x = _key_strike(t, 0.0, 1.0, 1.0, 21) + _key_strike(t, 0.030, 0.42, 1.10, 22)
    return finish(x, lp=3400.0, hp=170.0, attack_ms=2.5, fade_ms=14.0)


def click_2019():
    t = t_axis(0.065)
    f = 784.0 * (1.0 + 0.012 * np.exp(-t / 0.01))
    env = np.where(t < 0.018, 1.0, np.exp(-(t - 0.018) / 0.012))
    x = (np.sin(phase(f)) + 0.32 * np.sin(phase(f * 0.5)) + 0.05 * np.sin(phase(f * 3.0))) * env
    return finish(x, lp=3000.0, hp=160.0, attack_ms=3.5, fade_ms=12.0)


# ------------------------------------------------------------------ open / close swells

def _swell(open_, dur=0.26, peak_at=0.70, f_lo=380.0, f_hi=1650.0, q=1.3, tone=(330.0, 494.0), tone_amp=0.22, seed=5):
    t = t_axis(dur)
    n = len(t)
    u = t / dur
    if open_:
        env = np.where(u < peak_at, np.sin(0.5 * np.pi * np.clip(u / peak_at, 0, 1)) ** 2,
                       np.cos(0.5 * np.pi * np.clip((u - peak_at) / (1.0 - peak_at), 0, 1)) ** 1.5)
        fc = f_lo * (f_hi / f_lo) ** np.clip(u / peak_at, 0, 1)
        tf = tone[0] * (tone[1] / tone[0]) ** np.clip(u / peak_at, 0, 1)
    else:
        pk = 1.0 - peak_at
        env = np.where(u < pk, np.sin(0.5 * np.pi * np.clip(u / pk, 0, 1)) ** 2,
                       np.cos(0.5 * np.pi * np.clip((u - pk) / (1.0 - pk), 0, 1)) ** 1.5)
        fc = f_hi * (f_lo / f_hi) ** np.clip(u, 0, 1)
        tf = tone[1] * (tone[0] / tone[1]) ** np.clip(u, 0, 1)
    out = []
    for ch in range(2):     # two noise seeds, partly shared: a little width, still mono-safe
        nz = 0.7 * noise(n, seed) + 0.3 * noise(n, seed + 100 + ch)
        air = svf(nz, fc, q, "bp")
        x = air * env + np.sin(phase(tf)) * env * tone_amp
        out.append(finish(x, lp=3800.0, hp=220.0, attack_ms=4.0, fade_ms=20.0))
    return np.stack(out, axis=1)


def open_modern():
    return _swell(True)


def close_modern():
    return _swell(False, dur=0.24)


def _wood_stop(t, t0, amp, seed):
    tt = t - t0
    exc = noise(len(t), seed) * decay(t, 0.002, t0) * ramp_in(len(t), 2.0, delay_ms=t0 * 1000.0)
    x = svf(exc, 620.0, 7.0, "bp") * 1.3 + np.sin(2 * np.pi * 190.0 * np.maximum(tt, 0)) * decay(t, 0.014, t0) * 0.6
    return amp * x * (tt >= 0)


def _slide_1919(open_, seed):
    dur = 0.24
    t = t_axis(dur)
    n = len(t)
    u = t / dur
    slide_end = 0.78
    env = np.sin(np.pi * np.clip(u / slide_end, 0, 1)) ** 1.2 * (u < slide_end)
    grain = lowpass(noise(n, seed + 7), 140.0, 2)
    fibre = 0.78 + 0.22 * grain / (np.std(grain) * 2.0)    # a gentle paper / wood-grain flutter, never gated
    fc = (900.0 + 500.0 * u) if open_ else (1400.0 - 500.0 * u)
    out = []
    for ch in range(2):
        nz = 0.75 * noise(n, seed) + 0.25 * noise(n, seed + 50 + ch)
        x = svf(nz, fc, 0.9, "bp") * env * np.clip(fibre, 0, 1) * 0.8
        x = x + _wood_stop(t, slide_end * dur - 0.006, 0.55 if open_ else 0.75, seed + 3)
        out.append(finish(x, lp=3300.0, hp=200.0, attack_ms=5.0, fade_ms=16.0))
    return np.stack(out, axis=1)


def open_1919():
    return _slide_1919(True, 31)


def close_1919():
    return _slide_1919(False, 41)


def _graphic_2019(open_):
    dur = 0.22
    t = t_axis(dur)
    sw = _swell(open_, dur=dur, peak_at=0.55, f_lo=500.0, f_hi=1500.0, q=1.6, tone=(392.0, 392.0), tone_amp=0.0, seed=61)
    notes = (523.25, 659.25) if open_ else (659.25, 523.25)
    tone = np.zeros(len(t))
    for i, f in enumerate(notes):
        t0 = 0.03 + 0.065 * i
        tt = np.maximum(t - t0, 0)
        tone += (np.sin(2 * np.pi * f * tt) + 0.18 * np.sin(4 * np.pi * f * tt)) * decay(t, 0.045, t0) * \
            ramp_in(len(t), 3.0, delay_ms=t0 * 1000.0) * (0.85 if i == 0 else 1.0)
    tone = finish(tone, lp=3200.0, hp=200.0, attack_ms=3.0, fade_ms=18.0)
    return sw * 0.75 + stereo(tone) * 0.55


def open_2019():
    return _graphic_2019(True)


def close_2019():
    return _graphic_2019(False)


# ------------------------------------------------------------------ pickups

def _bloop(t, f0=300.0, f1=560.0, rise=0.028, tau=0.035, t0=0.0):
    tt = np.maximum(t - t0, 0.0)
    f = f0 * (f1 / f0) ** (1.0 - np.exp(-tt / rise))
    ph = phase(np.where(t >= t0, f, 0.0))
    return (np.sin(ph) + 0.16 * np.sin(2 * ph)) * decay(t, tau, t0) * ramp_in(len(t), 4.0, delay_ms=t0 * 1000.0)


def pop_dna():
    t = t_axis(0.12)
    x = _bloop(t)
    wet = svf(noise(len(t), 71), 900.0, 2.0, "bp") * decay(t, 0.004) * 0.10
    return finish(x + wet, lp=3000.0, hp=150.0, attack_ms=4.0, fade_ms=18.0)


def pop_cure():
    t = t_axis(0.15)
    f0 = 1046.5 * (1.0 + 0.008 * (1.0 - np.exp(-t / 0.02)))
    glass = (np.sin(phase(f0)) * decay(t, 0.050)
             + 0.20 * np.sin(phase(f0 * 2.76)) * decay(t, 0.018)
             + 0.05 * np.sin(phase(f0 * 5.40)) * decay(t, 0.008))
    body = 0.30 * np.sin(phase(np.full(len(t), 523.25))) * decay(t, 0.030)
    bl = 0.45 * _bloop(t, 260.0, 430.0, 0.022, 0.025)
    return finish(glass + body + bl, lp=3600.0, hp=200.0, attack_ms=3.0, fade_ms=20.0)


def dna_tick():
    t = t_axis(0.042)
    f = 600.0 + 40.0 * (1.0 - np.exp(-t / 0.01))
    x = (np.sin(phase(f)) + 0.08 * np.sin(phase(2 * f))) * decay(t, 0.009)
    return finish(x, lp=2400.0, hp=200.0, attack_ms=2.0, fade_ms=8.0)


def collect_mp():
    t = t_axis(0.30)
    x = 0.75 * _bloop(t, 320.0, 560.0, 0.025, 0.030)
    for t0, f, a in ((0.045, 783.99, 0.75), (0.105, 1174.66, 0.85)):
        tt = np.maximum(t - t0, 0)
        bell = (np.sin(2 * np.pi * f * tt) + 0.22 * np.sin(2 * np.pi * 2.0 * f * tt) * decay(t, 0.03, t0)
                + 0.05 * np.sin(2 * np.pi * 3.0 * f * tt) * decay(t, 0.015, t0))
        x = x + a * bell * decay(t, 0.075, t0) * ramp_in(len(t), 3.0, delay_ms=t0 * 1000.0)
    return finish(x, lp=3800.0, hp=180.0, attack_ms=3.0, fade_ms=30.0)


def evolve_purchase():
    if not os.path.exists(EVOLVE_SRC):
        return None
    x, sr = read_wav(EVOLVE_SRC)
    assert sr == SR
    x = x[: int(0.95 * SR)]
    n = len(x)
    y = np.stack([lowpass(highpass(x[:, c], 60.0, 2), 4500.0, 2) for c in range(x.shape[1])], axis=1)
    y *= (ramp_in(n, 4.0) * ramp_out(n, 260.0))[:, None]
    return y


# ------------------------------------------------------------------ levels

# Matched on loudest-100 ms K-weighted loudness (clicks and swells equal, pickups ~1-2 dB more present, the tick
# well under), then held inside the peak window. Dense swells therefore peak a little lower than spiky clicks.
SOUNDS = {
    # name: (builder, target L100, peak floor, peak ceiling)
    "ui_click": (click_modern, -23.0, -16.0, -10.0),
    "ui_click_e1919": (click_1919, -23.0, -16.0, -10.0),
    "ui_click_e2019": (click_2019, -23.0, -16.0, -10.0),
    "ui_open": (open_modern, -23.0, -16.0, -10.0),
    "ui_close": (close_modern, -23.0, -16.0, -10.0),
    "ui_open_e1919": (open_1919, -23.0, -16.0, -10.0),
    "ui_close_e1919": (close_1919, -23.0, -16.0, -10.0),
    "ui_open_e2019": (open_2019, -23.0, -16.0, -10.0),
    "ui_close_e2019": (close_2019, -23.0, -16.0, -10.0),
    "pop_dna": (pop_dna, -22.0, -16.0, -10.0),
    "pop_cure": (pop_cure, -22.0, -16.0, -10.0),
    "dna_tick": (dna_tick, -31.0, -22.0, -16.0),
    "collect_mp": (collect_mp, -21.0, -16.0, -10.0),
    "evolve_purchase": (evolve_purchase, -20.5, -16.0, -10.0),
}


def level(x, target, floor_db, ceil_db):
    x = stereo(x)
    g = target - max_loudness(x, 0.1)
    pk = peak_db(x) + g
    if pk > ceil_db:
        g -= pk - ceil_db
    elif pk < floor_db:
        g += floor_db - pk
    return x * 10 ** (g / 20.0)


def resample(x, ratio):
    """Pitch by playback rate (as Godot's pitch_scale does)."""
    x = stereo(x)
    n = int(len(x) / ratio)
    src = np.arange(n) * ratio
    return np.stack([np.interp(src, np.arange(len(x)), x[:, c]) for c in range(2)], axis=1)


def build_preview(made):
    """Every new sound in sequence (with a few in-game situations) for the owner to audition."""
    clips, log = [], []
    pos = [0.0]

    def add(x, label, gap=0.45):
        clips.append((int(pos[0] * SR), stereo(x)))
        log.append("%6.2f s  %s" % (pos[0], label))
        pos[0] += len(x) / SR + gap

    def rest(s):
        pos[0] += s

    rest(0.3)
    for era, tag in (("", "modern"), ("_e2019", "2019"), ("_e1919", "1919")):
        for i in range(3):
            add(made["ui_click" + era], "ui_click%s (%s) #%d" % (era, tag, i + 1), 0.32)
        add(made["ui_open" + era], "ui_open%s (%s)" % (era, tag), 0.7)
        add(made["ui_close" + era], "ui_close%s (%s)" % (era, tag), 1.1)
    for p in (1.0, 0.95, 1.06):
        add(resample(made["pop_dna"], p), "pop_dna (pitch %.2f)" % p, 0.4)
    rest(0.4)
    for p in (1.0, 0.97):
        add(resample(made["pop_cure"], p), "pop_cure (pitch %.2f)" % p, 0.45)
    rest(0.4)
    # one bubble collected: the pop, then its motes ticking into the counter at rising pitch
    start = pos[0]
    add(made["pop_dna"], "one DNA bubble: pop + 8 dna_tick motes (pitch 1.00 -> 1.42)", 0.0)
    for i in range(8):
        clips.append((int((start + 0.30 + 0.06 * i) * SR), resample(made["dna_tick"], 1.0 + 0.06 * i)))
    pos[0] = start + 1.3
    # Grab All, as AudioManager plays it: pops together, ticks every 45 ms, stacked copies turned down
    start = pos[0]
    add(made["pop_dna"], "Grab All: pop_dna + pop_cure, then 24 ticks every 45 ms (AudioManager stacking gain)", 0.0)
    clips.append((int(start * SR), made["pop_cure"]))
    recent = []
    for i in range(24):
        tm = start + 0.28 + 0.045 * i
        recent = [r for r in recent if tm - r <= 0.35] + [tm]
        g = -min(9.0, max(0, len(recent) - 2) * 1.5)
        clips.append((int(tm * SR), resample(made["dna_tick"], min(1.6, 1.0 + 0.06 * (i % 8))) * 10 ** (g / 20)))
    pos[0] = start + 1.9
    add(made["collect_mp"], "collect_mp (milestone / result-screen star)", 0.6)
    add(made["evolve_purchase"], "evolve_purchase (tamed)", 0.5)
    total = int((pos[0] + 0.3) * SR)
    mix = np.zeros((total, 2))
    for at, x in clips:
        e = min(total, at + len(x))
        mix[at:e] += x[: e - at]
    return mix, log


def main():
    show = "--measure" in sys.argv
    made = {}
    for name, (fn, target, lo, hi) in SOUNDS.items():
        x = fn()
        if x is None:
            print("skipped %s (no source)" % name)
            continue
        made[name] = level(x, target, lo, hi)
        write_wav(os.path.join(OUT, name + ".wav"), made[name])
    mix, log = build_preview(made)
    write_wav(PREVIEW, mix)
    with open(PREVIEW.replace(".wav", ".txt"), "w", encoding="utf-8") as f:
        f.write("ui_sounds_preview.wav - what plays when (tools/make_ui_sounds.py)\n\n" + "\n".join(log) + "\n")
    print("wrote %d sounds + %s (%.1f s)" % (len(made), os.path.relpath(PREVIEW, ROOT), len(mix) / SR))
    if show:
        print(HEADER)
        for name, x in made.items():
            print(fmt_row(name + ".wav", measure(x)))


if __name__ == "__main__":
    main()
