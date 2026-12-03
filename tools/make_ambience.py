"""Era soundscape under the map: one quiet looping bed per era plus a few sparse one-shot "accents".

    python tools/make_ambience.py <path-to-elevenlabs-key-file> [--regen] [era ...]

  bed_e1919.wav    distant harbour water and a far-off rail line (ElevenLabs), band-limited like the gramophone
  bed_e2019.wav    a TV newsroom murmur over office air conditioning (ElevenLabs)
  bed_modern.wav   a faint city hum through a window (ElevenLabs)
  accent_e1919_N   faint telegraph sounder bursts (synthesised Morse), AudioManager plays one every 8-22 s
  accent_modern_N  a phone notification ping in another room (synthesised), one every 18-45 s
All in assets/audio/ambience/. Raw generations are cached in art_src/ambience_raw/ (only --regen calls the API
again; two takes per era, the steadier one is used). Beds are slow-levelled, band-limited, crossfade-looped
(correlation-compensated equal-power, 2.5 s) and then filtered circularly so the wrap point is seamless, and
mastered to -30 LUFS integrated; accents to -30/-29 LUFS momentary. AudioManager sets the playback level
(AMBIENCE_TRIM_DB), so these files stay loud enough to edit and audition.
Also writes art_src/audio_preview/ambience_preview.wav: per era, the bed alone (+18 dB so it can be heard),
then under gameplay_tension at the game's default mix (music 0.65, SFX 0.85).
The key is read from the file and only ever sent in the request header.
"""
import json
import os
import sys
import urllib.error
import urllib.request

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_dsp import (SR, decay, decode, fft_filter, integrated_lufs, lowpass, max_loudness, measure,  # noqa: E402
                       pan, peak_db, ramp_in, ramp_out, stereo, svf, t_axis, write_wav)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "assets", "audio", "ambience")
RAW = os.path.join(ROOT, "art_src", "ambience_raw")
PREVIEW = os.path.join(ROOT, "art_src", "audio_preview", "ambience_preview.wav")

BED_LUFS = -30.0
BED_PEAK_DB = -13.0     # crest no more than 17 dB over the bed's loudness
BEDS = {
    "e1919": ("Distant harbour and railway ambience at night in the early 1900s: gentle water lapping against "
              "wooden pilings, faint creaking of moored boats, a far-off steam train slowly rolling over rails, "
              "soft wind. Continuous, calm and quiet, no horns, no whistles, no bells, no voices, no music.",
              dict(hp=80.0, lp=3600.0)),
    # (prompts that ask for "quiet" come back near-silent: ask for a present scene, the game turns it down)
    "e2019": ("Busy television newsroom background: many people talking indistinctly at their desks, steady "
              "air conditioning, keyboards clicking, papers shuffling. Continuous walla, no clear words, "
              "no phones ringing, no music.",
              dict(hp=110.0, lp=6000.0)),
    "modern": ("Faint distant city ambience heard through a closed apartment window at night: soft low traffic "
               "hum, distant cars passing, gentle air. Continuous and calm, no sirens, no horns, no voices, no music.",
               dict(hp=70.0, lp=5000.0)),
}
TAKES = 2
GEN_SECONDS = 20.0
XFADE = 2.5


# ------------------------------------------------------------------ ElevenLabs

def generate(key, text, dur, dest):
    def post(body):
        req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=json.dumps(body).encode(),
                                     method="POST", headers={"xi-api-key": key, "Content-Type": "application/json",
                                                             "Accept": "audio/mpeg"})
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.read()
    body = {"text": text, "duration_seconds": dur, "prompt_influence": 0.5,
            "model_id": "eleven_text_to_sound_v2", "loop": True}
    try:
        data = post(body)
    except urllib.error.HTTPError as e:
        print("  v2/loop request refused (HTTP %d), retrying plain" % e.code)
        for k in ("model_id", "loop"):
            body.pop(k)
        data = post(body)
    with open(dest, "wb") as f:
        f.write(data)


# ------------------------------------------------------------------ bed processing

def steadiness(x):
    """(event peak above median, spread) of the 400 ms loudness: lower = steadier bed."""
    m = []
    w, hop = int(0.4 * SR), int(0.1 * SR)
    xm = (x ** 2).sum(axis=1)
    for i in range(0, len(xm) - w, hop):
        m.append(10 * np.log10(xm[i:i + w].mean() + 1e-20))
    m = np.array(m)
    return float(np.max(m) - np.median(m)), float(np.percentile(m, 95) - np.percentile(m, 10))


def slow_level(x, win=1.5, amount=0.6, limit_db=6.0):
    """Ride the gain slowly towards the median so no swell or passing event stands out."""
    e = (x ** 2).sum(axis=1)
    w = int(win * SR / 2)
    for _ in range(2):   # two centred moving averages: a triangle window `win` wide
        c = np.cumsum(np.concatenate([np.zeros(1), np.pad(e, (w // 2, w - w // 2), mode="edge")]))
        e = (c[w:] - c[:-w])[: len(x)] / w
    env = np.sqrt(e + 1e-12)
    ref = np.median(env)
    g_db = np.clip(-20 * np.log10(env / ref) * amount, -limit_db, limit_db)
    return x * (10 ** (g_db / 20.0))[:, None]


def crossfade_loop(x, xf=XFADE):
    """-> loop of len(x) - xf seconds whose end runs straight into its start. The tail past the loop point is
    faded out over the head; gains keep power constant for the measured correlation of the two parts."""
    X = int(xf * SR)
    L = len(x) - X
    head, tail = x[:X], x[L:L + X]
    r = float(np.clip(np.sum(head * tail) / np.sqrt(np.sum(head ** 2) * np.sum(tail ** 2) + 1e-20), -0.4, 1.0))
    u = (np.arange(X) + 0.5) / X
    a, b = np.sin(0.5 * np.pi * u), np.cos(0.5 * np.pi * u)
    norm = 1.0 / np.sqrt(a * a + b * b + 2.0 * r * a * b)
    out = x[:L].copy()
    out[:X] = (head * a[:, None] + tail * b[:, None]) * norm[:, None]
    return out, r


def seam_report(loop):
    """Compare the wrap point with the rest of the loop: 50 ms RMS step and sample jump."""
    two = np.concatenate([loop, loop])
    L = len(loop)
    w = int(0.05 * SR)
    c = np.cumsum(np.concatenate([np.zeros(1), (two ** 2).sum(axis=1)]))
    rms = np.sqrt(np.maximum((c[w:] - c[:-w]) / w, 0.0))
    steps = np.abs(20 * np.log10((rms[w:] + 1e-12) / (rms[:-w] + 1e-12)))
    at_seam = float(steps[L - w])
    d = np.abs(np.diff(two, axis=0)).max(axis=1)
    return at_seam, float(np.percentile(steps, 95)), float(d[L - 1]), float(np.percentile(d, 99))


def normalize(x, target):
    return x * 10 ** ((target - integrated_lufs(x)) / 20.0)


def limit_loop(x, ceiling_db, block_ms=2.5, spread=3):
    """Circular look-ahead peak limiter: no creak or rail knock in a bed may stick out as a click. Gain is worked
    out per 2.5 ms block, widened +-`spread` blocks (look-ahead and hold), smoothed and interpolated per sample."""
    thr = 10 ** (ceiling_db / 20.0)
    B = int(SR * block_ms / 1000.0)
    n = len(x)
    nb = n // B + 1
    env = np.abs(x).max(axis=1)
    env = np.concatenate([env, env[: nb * B - n]])
    g = np.minimum(1.0, thr / np.maximum(env.reshape(nb, B).max(axis=1), 1e-12))
    g = np.min([np.roll(g, k) for k in range(-spread, spread + 1)], axis=0)
    for _ in range(2):      # reaches +-2 blocks, inside the +-3 widening, so every peak block keeps its gain
        g = (np.roll(g, 1) + g + np.roll(g, -1)) / 3.0
    centres = (np.arange(nb) + 0.5) * B
    gs = np.interp(np.arange(n), np.concatenate([[centres[-1] - nb * B], centres, [centres[0] + nb * B]]),
                   np.concatenate([[g[-1]], g, [g[0]]]))
    return x * gs[:, None]


def build_bed(era, cfg):
    takes = []
    for i in range(TAKES):
        p = os.path.join(RAW, "%s_%d.mp3" % (era, i + 1))
        if os.path.exists(p):
            x = decode(p)
            x = x[int(0.25 * SR): len(x) - int(0.25 * SR)]
            ev, spread = steadiness(x)
            takes.append((ev + 0.5 * spread, i + 1, x, ev, spread))
            print("  %s take %d: %.1f s, loudest moment +%.1f dB over median, spread %.1f dB" % (
                era, i + 1, len(x) / SR, ev, spread))
    if not takes:
        return None
    takes.sort(key=lambda t: t[0])
    _, pick, x, _, _ = takes[0]
    x = slow_level(x)
    x -= x.mean(axis=0)
    loop, r = crossfade_loop(x)
    loop = fft_filter(loop, hp=cfg["hp"], lp=cfg["lp"], order=2)
    for _ in range(3):      # limiting takes a little loudness away: re-level and limit again
        loop = limit_loop(normalize(loop, BED_LUFS), BED_PEAK_DB)
    loop = normalize(loop, BED_LUFS)
    s_seam, s95, j_seam, j99 = seam_report(loop)
    print("  %s: take %d, loop %.2f s, xfade corr %.2f, seam step %.2f dB (95th pct elsewhere %.2f), "
          "seam jump %.4f (99th pct %.4f), %.1f LUFS, peak %.1f dBFS, centroid %.0f Hz" % (
              era, pick, len(loop) / SR, r, s_seam, s95, j_seam, j99, integrated_lufs(loop), peak_db(loop),
              measure(loop)["centroid"]))
    return loop


# ------------------------------------------------------------------ accents

def room(x, rt=0.32, wet=0.35, seed=3):
    """Put a dry sound in another room: a short decaying-noise reverb, a little darker."""
    rng = np.random.default_rng(seed)
    n = int(rt * SR)
    t = np.arange(n) / SR
    ir = np.stack([rng.normal(0, 1, n), rng.normal(0, 1, n)], axis=1) * np.exp(-t * 6.9 / rt)[:, None]
    ir = fft_filter(ir, lp=2200.0, order=2)
    ir /= np.sqrt((ir ** 2).sum(axis=0))
    x = stereo(x)
    m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(ir, m, axis=0), m, axis=0)
    dry = np.concatenate([x, np.zeros((n, 2))])
    return dry * (1.0 - wet) + y * wet


MORSE = {"A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....", "I": "..",
         "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
         "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--.."}


def _sounder_click(n, at, amp, seed, hi):
    """A telegraph sounder's armature hitting its stop: short wooden-metal knock (down = deeper 'clack')."""
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    exc = rng.normal(0, 1, n) * decay(t, 0.0025, at) * ramp_in(n, 1.5, delay_ms=at * 1000.0)
    f1, f2 = (1150.0, 2350.0) if hi else (900.0, 1900.0)
    return amp * (svf(exc, f1, 9.0, "bp") * 2.0 + svf(exc, f2, 12.0, "bp") * 0.8)


def telegraph(words, unit, seed):
    """Morse on a sounder: key-down clack at each element start, lighter key-up click at its end."""
    events = []
    t = 0.05
    for wi, w in enumerate(words):
        for ci, ch in enumerate(w):
            for el in MORSE[ch]:
                ln = unit if el == "." else 3 * unit
                events.append((t, 1.0, False))
                events.append((t + ln, 0.6, True))
                t += ln + unit
            t += 2 * unit
        t += 4 * unit
    n = int((t + 0.1) * SR)
    x = np.zeros(n)
    for k, (at, a, hi) in enumerate(events):
        x += _sounder_click(n, at, a * (0.9 + 0.2 * np.random.default_rng(seed + k).random()), seed + k, hi)
    x = lowpass(x, 2600.0, 4)
    x *= ramp_in(n, 3.0) * ramp_out(n, 40.0)
    return x


def ping(notes, seed):
    """A soft phone notification heard from another room."""
    dur = notes[-1][0] + 0.5
    t = t_axis(dur)
    x = np.zeros(len(t))
    for at, f, a in notes:
        tt = np.maximum(t - at, 0.0)
        tone = np.sin(2 * np.pi * f * tt) + 0.12 * np.sin(4 * np.pi * f * tt) * decay(t, 0.05, at)
        x += a * tone * decay(t, 0.16, at) * ramp_in(len(t), 4.0, delay_ms=at * 1000.0)
    x = lowpass(x, 2800.0, 4)
    x *= ramp_out(len(x), 60.0)
    return x


def accents():
    out = {}
    tg = [(["CQ"], 0.075, 0.0), (["STOP", "NR"], 0.065, 0.25), (["SS", "OK"], 0.07, -0.3), (["GA", "DE"], 0.08, 0.15)]
    for i, (words, unit, p) in enumerate(tg):
        x = room(pan(telegraph(words, unit, 100 + 10 * i), p), rt=0.35, wet=0.40, seed=i)
        out["accent_e1919_%d" % (i + 1)] = (x, -30.0)
    pings = [([(0.0, 880.0, 0.8), (0.11, 1174.66, 1.0)], 0.35),
             ([(0.0, 1046.5, 1.0)], -0.45),
             ([(0.0, 783.99, 0.7), (0.08, 987.77, 0.8), (0.16, 1174.66, 1.0)], 0.2),
             ([(0.0, 1174.66, 0.9), (0.13, 880.0, 0.8)], -0.2)]
    for i, (notes, p) in enumerate(pings):
        x = room(pan(ping(notes, i), p), rt=0.45, wet=0.45, seed=10 + i)
        out["accent_modern_%d" % (i + 1)] = (x, -29.0)
    for k, (x, target) in list(out.items()):
        x = x * 10 ** ((target - max_loudness(x, 0.4)) / 20.0)
        x *= ramp_out(len(x), 30.0)[:, None]
        out[k] = x
    return out


# ------------------------------------------------------------------ preview

def preview(beds, acc):
    music_path = os.path.join(ROOT, "assets", "audio", "music", "gameplay_tension.ogg")
    music = decode(music_path)
    # Default mix: music player = master*music, ambience = master*sfx + AMBIENCE_TRIM_DB (AudioManager)
    trim = read_trim()
    g_music = 20 * np.log10(0.85 * 0.65)
    g_amb = 20 * np.log10(0.85 * 0.85) + trim
    parts, log = [], []
    for era in ("e1919", "e2019", "modern"):
        if era not in beds:
            continue
        bed = beds[era]
        a = [v for k, v in acc.items() if k.startswith("accent_%s_" % era)]
        solo = np.tile(bed, (2, 1))[: int(7 * SR)].copy()
        if a:
            solo[int(2.5 * SR): int(2.5 * SR) + len(a[0])] += a[0][: len(solo) - int(2.5 * SR)]
        solo *= 10 ** (18.0 / 20.0)
        solo *= np.minimum(1.0, np.minimum(np.arange(len(solo)), np.arange(len(solo))[::-1]) / (0.3 * SR))[:, None]
        mix_len = int(11 * SR)
        m = music[int(20 * SR): int(20 * SR) + mix_len].copy()
        if era == "e1919":   # roughly what the gramophone bus does to the score (band-pass + makeup)
            m = fft_filter(m, hp=380.0, lp=3200.0, order=2) * 10 ** ((2.5 + 14.4) / 20.0)
        under = np.tile(bed, (3, 1))[int(3 * SR): int(3 * SR) + mix_len].copy()
        if a:
            k = a[min(1, len(a) - 1)]
            under[int(5 * SR): int(5 * SR) + len(k)] += k[: mix_len - int(5 * SR)]
        mix = m * 10 ** (g_music / 20) + under * 10 ** (g_amb / 20)
        mix *= np.minimum(1.0, np.minimum(np.arange(mix_len), np.arange(mix_len)[::-1]) / (0.5 * SR))[:, None]
        at = sum(len(p) for p in parts) / SR
        log.append("%6.1f s  %s bed alone, +18 dB so it can be heard%s" % (at, era, " (an accent at +2.5 s)" if a else ""))
        log.append("%6.1f s  %s bed under gameplay_tension at the game's default mix%s" % (
            at + (len(solo) + int(0.6 * SR)) / SR, era, " (an accent at +5 s)" if a else ""))
        parts += [solo, np.zeros((int(0.6 * SR), 2)), mix, np.zeros((int(1.2 * SR), 2))]
        print("  preview %s: music %.1f LUFS, bed %.1f LUFS in the default mix (%.1f dB under)" % (
            era, integrated_lufs(m * 10 ** (g_music / 20)), integrated_lufs(bed * 10 ** (g_amb / 20)),
            integrated_lufs(m * 10 ** (g_music / 20)) - integrated_lufs(bed * 10 ** (g_amb / 20))))
    write_wav(PREVIEW, np.concatenate(parts))
    with open(PREVIEW.replace(".wav", ".txt"), "w", encoding="utf-8") as f:
        f.write("ambience_preview.wav - what plays when (tools/make_ambience.py)\n\n" + "\n".join(log) + "\n")


def read_trim():
    """AMBIENCE_TRIM_DB from AudioManager.gd, so the preview mixes exactly as the game does."""
    src = open(os.path.join(ROOT, "src", "audio", "AudioManager.gd"), encoding="utf-8").read()
    for line in src.splitlines():
        if line.startswith("const AMBIENCE_TRIM_DB"):
            return float(line.split("=")[1].split("#")[0].strip())
    return -13.0


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    regen = "--regen" in sys.argv
    if not args:
        print(__doc__)
        sys.exit(1)
    key_file, only = args[0], set(args[1:])
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    key = None
    beds = {}
    for era, (text, cfg) in BEDS.items():
        if only and era not in only:
            continue
        for i in range(TAKES):
            p = os.path.join(RAW, "%s_%d.mp3" % (era, i + 1))
            if regen or not os.path.exists(p):
                if key is None:
                    key = open(key_file, encoding="utf-8").read().strip()
                print("  generating %s take %d" % (era, i + 1), flush=True)
                generate(key, text, GEN_SECONDS, p)
        bed = build_bed(era, cfg)
        if bed is not None:
            beds[era] = bed
            write_wav(os.path.join(OUT, "bed_%s.wav" % era), bed)
    acc = accents()
    for k, x in acc.items():
        write_wav(os.path.join(OUT, k + ".wav"), x)
        print("  %s: %.2f s, %.1f LUFS momentary, peak %.1f dBFS" % (k, len(x) / SR, max_loudness(x, 0.4), peak_db(x)))
    preview(beds, acc)
    print("AMBIENCE DONE")


if __name__ == "__main__":
    main()
