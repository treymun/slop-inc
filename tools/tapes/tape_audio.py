"""Mix each tape's soundtrack (room bed + patient one-shots + monitor beeps) and age it like camcorder audio on VHS.

Run:  python tools/tapes/tape_audio.py <tapes.json> <tape_id|all> [--encode]
Needs art_src/tapes/sounds/*.wav (tape_sounds.py), frames/<id>/meta.json (tape_scene.py) and
vhs/<id>/track.json (vhs.py). Writes art_src/tapes/audio/<id>.wav; --encode re-muxes assets/tapes/<id>.ogv.

Cue spec (tapes.json "audio"): {"bed": name, "bed_db": -16, "monitor": "fast"|"slow"|"normal"|"fail",
  "cues": [[sound, frame | "events" | "ev0", db, align("start"|"peak"), pitch_jitter]]}
"""

import json
import math
import os
import subprocess
import sys
import wave
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "art_src", "tapes")
SR = 32000


def load(name):
    p = os.path.join(SRC, "sounds", f"{name}.wav")
    with wave.open(p, "rb") as w:
        n = w.getnframes()
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768.0
        if w.getnchannels() == 2:
            a = a.reshape(-1, 2).mean(1)
    if sr != SR:
        t = np.arange(int(len(a) * SR / sr)) * sr / SR
        a = np.interp(t, np.arange(len(a)), a)
    # level-match the library: beds to a common room-tone RMS, one-shots to a common peak
    if name.startswith("bed_"):
        a = a * min(40.0, 0.05 / (np.sqrt(np.mean(a ** 2)) + 1e-6))
    else:
        a = a * (0.9 / (np.max(np.abs(a)) + 1e-6))
    return a


def trim_lead(a, thr=0.02):
    idx = np.where(np.abs(a) > thr)[0]
    return a[max(0, idx[0] - int(0.01 * SR)):] if len(idx) else a


def db(x):
    return 10 ** (x / 20.0)


def fft_filter(a, lo=None, hi=None, order=2):
    """Zero-phase band-limit via FFT with smooth Butterworth-like magnitude."""
    n = len(a)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    s = np.fft.rfft(a)
    g = np.ones_like(f)
    if hi:
        g *= 1.0 / np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        g *= 1.0 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(s * g, n)


def pitch(a, k):
    if abs(k - 1.0) < 1e-4:
        return a
    t = np.arange(0, len(a) - 1, k)
    return np.interp(t, np.arange(len(a)), a)


def ecg_beats(mode, dur):
    """R-peak times (s) matching make_textures.ecg_sequence, plus flatline start (or None)."""
    beats, phase, t, dt = [], 0.0, 0.0, 1.0 / 2000
    flat = None
    while t < dur:
        if mode == "normal":
            bpm = 74
        elif mode == "slow":
            bpm = 46
        elif mode == "fast":
            bpm = 128 + 10 * math.sin(t * 2.0)
        elif mode == "fail":
            bpm = 80 + 70 * max(0.0, t - 1.0) if t < 3.4 else 0
        else:
            bpm = 0
        if bpm <= 0:
            flat = t if flat is None else flat
        else:
            p0 = phase
            phase += dt * bpm / 60.0
            if math.floor(p0 - 0.32) != math.floor(phase - 0.32):
                beats.append(t)
        t += dt
    return beats, flat


def beep(dur=0.085, freq=960.0):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t / 0.004) * np.exp(-t / (dur * 0.55))
    return (np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2 * t)) * env


def mix_tape(tid, spec):
    meta = json.load(open(os.path.join(SRC, "frames", tid, "meta.json"), encoding="utf-8"))
    trk = json.load(open(os.path.join(SRC, "vhs", tid, "track.json"), encoding="utf-8"))
    fps = meta.get("fps", 30)
    n_frames = meta["frames"]
    dur = n_frames / fps
    N = int(dur * SR)
    au = spec.get("audio", {})
    v = spec.get("vhs", {})
    rng = np.random.default_rng(zlib.crc32(tid.encode()) + 7)
    out = np.zeros(N, np.float32)

    # room bed, looped from a random offset
    if au.get("bed"):
        b = load(au["bed"])
        off = int(rng.integers(0, max(1, len(b) // 3)))
        reps = np.concatenate([b[off:], b, b, b])[:N]
        out += reps * db(au.get("bed_db", -14))

    # patient one-shots
    events = meta.get("events", [])
    for cue in au.get("cues", []):
        name, when, gdb = cue[0], cue[1], cue[2]
        align = cue[3] if len(cue) > 3 else "start"
        jit = cue[4] if len(cue) > 4 else 0.0
        frames = events if when == "events" else ([events[int(when[2:])]] if isinstance(when, str) and when.startswith("ev")
                                                 and events else [when])
        for i, fr in enumerate(frames):
            nm = name
            if "|" in name:  # alternate variants
                opts = name.split("|")
                nm = opts[i % len(opts)]
            a = trim_lead(load(nm))
            a = pitch(a, 1.0 + jit * float(rng.uniform(-1, 1)))
            start = int(fr / fps * SR)
            if align == "peak":
                env = np.convolve(np.abs(a), np.ones(400) / 400, mode="same")
                start -= int(np.argmax(env))
            s0, s1 = max(0, start), min(N, start + len(a))
            if s1 > s0:
                out[s0:s1] += a[s0 - start:s1 - start] * db(gdb)

    # heart monitor (synced to the ECG image sequence in the set)
    mon = au.get("monitor")
    if mon:
        beats, flat = ecg_beats(mon, dur)
        bp = beep() * db(au.get("monitor_db", -20))
        for t in beats:
            s = int(t * SR)
            e = min(N, s + len(bp))
            out[s:e] += bp[:e - s]
        if flat is not None:
            s = int(flat * SR)
            t = np.arange(N - s) / SR
            out[s:] += np.sin(2 * np.pi * 960 * t) * db(au.get("monitor_db", -20)) * 0.7

    # ---- camcorder + VHS chain
    t = np.arange(N) / SR
    hiss = fft_filter(rng.standard_normal(N).astype(np.float32), lo=400, hi=9000) * db(-38)
    hum = (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t) + 0.3 * np.sin(2 * np.pi * 180 * t)) * db(-50)
    motor = fft_filter(rng.standard_normal(N).astype(np.float32), lo=2400, hi=3200) * db(-54)
    sig = out
    # AGC: camcorder mics pump the room tone up between sounds
    win = int(0.08 * SR)
    rms = np.sqrt(np.convolve(sig ** 2, np.ones(win) / win, mode="same") + 1e-8)
    gain = np.clip(0.12 / rms, 0.35, 2.2)
    gain = np.convolve(gain, np.ones(win * 3) / (win * 3), mode="same")
    sig = sig * gain
    sig = np.tanh(sig * 1.6) / 1.6
    sig = fft_filter(sig, lo=110, hi=7200, order=2)
    sig = sig + hiss + hum + motor
    # wow & flutter
    dev = 0.0025 * np.sin(2 * np.pi * 0.55 * t + rng.uniform(0, 6)) + 0.0009 * np.sin(2 * np.pi * 6.3 * t)
    src_t = np.clip(np.cumsum(1.0 + dev) - 1.0, 0, N - 1)
    sig = np.interp(src_t, np.arange(N), sig)
    # tracking dropouts follow the picture
    tr = np.array(trk["tracking"], np.float32)
    tr_s = np.interp(t * fps, np.arange(len(tr)), tr)
    drop = np.clip((tr_s - 0.45) * 2.0, 0, 1)
    crackle = (rng.random(N) < 0.002 * drop) * rng.uniform(-0.5, 0.5, N)
    buzz = np.sign(np.sin(2 * np.pi * 59.94 * t)) * 0.04 * drop
    sig = sig * (1 - 0.65 * drop) + crackle + buzz + fft_filter(rng.standard_normal(N), lo=300, hi=6000) * 0.08 * drop
    for (rf, rd, amp) in trk.get("rolls", []):
        s, e = int(rf / fps * SR), min(N, int((rf + rd) / fps * SR))
        seg = np.arange(e - s) / SR
        sig[s:e] = sig[s:e] * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 30 * seg))) + 0.06 * np.sign(np.sin(2 * np.pi * 120 * seg))
    # scripted endings
    sl = v.get("signal_loss")
    if sl:
        s = int(sl / fps * SR)
        k = np.clip((t[s:] - t[s]) / (dur * 0.12), 0, 1)
        sig[s:] = sig[s:] * (1 - k) + fft_filter(rng.standard_normal(N - s), lo=200, hi=8000) * 0.18 * k
        blue = int((sl + (n_frames - sl) * 0.7) / fps * SR)
        sig[blue:] *= 0.0
    g = v.get("grab")
    if g:
        s = int(g / fps * SR)
        k = np.clip((t[s:] - t[s]) / 0.6, 0, 1)
        sig[s:] = sig[s:] * (1 - 0.8 * k) + fft_filter(rng.standard_normal(N - s), lo=150, hi=7000) * 0.14 * k
    if v.get("end_glitch"):
        s = int((n_frames - 9) / fps * SR)
        sig[s:] = sig[s:] * 0.3 + fft_filter(rng.standard_normal(N - s), lo=200, hi=7000) * 0.2
    for (cf, _jump) in v.get("cuts", []):
        s = int(cf / fps * SR)
        e = min(N, s + int(0.12 * SR))
        sig[s:e] = fft_filter(rng.standard_normal(e - s), lo=200, hi=7000) * 0.2
    if v.get("mode") == "coma":
        seg_len = n_frames // 4
        for k in range(1, 4):
            s = int(k * seg_len / fps * SR)
            e = min(N, s + int(0.14 * SR))
            sig[s:e] = fft_filter(rng.standard_normal(e - s), lo=200, hi=7000) * 0.22
    # loop seam
    fade = int(0.05 * SR)
    sig[:fade] *= np.linspace(0, 1, fade)
    sig[-fade:] *= np.linspace(1, 0, fade)
    pk = np.max(np.abs(sig)) + 1e-6
    sig = sig / pk * db(-3)
    if au.get("trim_db"):  # optional output trim for tapes with no transients to set the peak (ev_* tapes)
        sig = sig * db(au["trim_db"])
    os.makedirs(os.path.join(SRC, "audio"), exist_ok=True)
    p = os.path.join(SRC, "audio", f"{tid}.wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(sig, -1, 1) * 32767).astype(np.int16).tobytes())
    print(f"{tid}: audio {dur:.1f}s", flush=True)


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    ids = list(spec["tapes"].keys()) if sys.argv[2] == "all" else sys.argv[2].split(",")
    for tid in ids:
        if not os.path.exists(os.path.join(SRC, "vhs", tid, "track.json")):
            print(f"{tid}: no VHS pass yet, skipped")
            continue
        mix_tape(tid, spec["tapes"][tid])
        if "--encode" in sys.argv:
            sys.path.insert(0, HERE)
            import vhs
            vhs.encode(tid)


if __name__ == "__main__":
    main()
