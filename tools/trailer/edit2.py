"""Trailer v2 (40 s): cuts the recorded plates (tools/trailer/trailer2.gd), the symptom tapes and films, kinetic
captions, the game's announcer and the score into a 1080p30 H.264 MP4.

Usage:  python tools/trailer/edit2.py [out.mp4]
Needs:  art_src/trailer/v2/<plate>/f########.png + f.wav  (sh tools/trailer/record2.sh <appdata> <plates...>)
        art_src/trailer/score_v2a.mp3                      (tools/trailer/trailer_music.py <key> v2a)
        art_src/tapes/vhs|film/<id>/NNNN.png, assets/tapes*/<id>.ogv, assets/audio/voice/*.ogg, assets/audio/sfx/*

Everything is placed on the score's measured hits: 7.31 braam, 14.09 hit, 17.30 drums, 21.06 climax,
31.2 hard silence, 32.71 final impact.
"""

import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "art_src", "trailer")
PLATES = os.path.join(SRC, "v2")
W, H, FPS = 1920, 1080, 30
DUR = 40.0
SR = 48000
HEAD = 8   # trailer2.gd: picture starts at movie frame 8

# ---------------------------------------------------------------------------------------------- timeline
# kind "plate": (plate, plate_start_s); kind "tape": (folder vhs|film, id, src_start_s, fps)
BEAT = 0.4855                     # score tempo (~123.6 BPM), measured from its percussion onsets


def beat(k):
    return round(7.27 + k * BEAT, 3)


SHOTS = [
    (0.00, 0.36, "vcr", None),                                   # VCR blue screen, PLAY
    (0.36, 3.60, "tape", ("vhs", "sy_coughing", 0.25, 30)),
    (3.60, 7.31, "plate", ("zero", 0.55)),
    (7.31, beat(6), "plate", ("bloom", 0.0)),                    # 7.31-10.18
    (beat(6), beat(8), "plate", ("e1919", 0.40)),                # two beats per era
    (beat(8), beat(10), "plate", ("e2019", 0.40)),
    (beat(10), beat(12), "plate", ("etoday", 0.40)),
    (beat(12), 14.09, "plate", ("routes", 0.6)),                 # by sea, by air
    (14.09, 17.30, "plate", ("evolve", 0.0)),
    (17.30, beat(22), "tape", ("vhs", "sy_seizures", 3.50, 30)),  # montage: a cut on every drum beat
    (beat(22), beat(23), "tape", ("film", "tx_rodent", 1.6, 18)),
    (beat(23), beat(24), "tape", ("vhs", "tx_rodent", 3.4, 30)),
    (beat(24), beat(25), "tape", ("film", "sy_haem_shock", 2.9, 18)),
    (beat(25), beat(26), "tape", ("vhs", "ab_hive", 3.0, 30)),
    (beat(26), beat(27), "tape", ("film", "sy_seizures", 3.1, 18)),
    (beat(27), 21.06, "tape", ("vhs", "sy_insanity", 2.2, 30)),
    (21.06, beat(34), "plate", ("globe", 0.5)),                  # 21.06-23.78
    (beat(34), beat(40), "plate", ("cure", 0.5)),                # 23.78-26.69
    (beat(40), beat(45), "plate", ("collapse", 0.3)),            # 26.69-29.12
    (beat(45), 31.20, "plate", ("lastlight", 0.3)),
    (31.20, 32.71, "black", None),
    (32.71, 40.00, "plate", ("title", 0.0)),
]
HITS = [7.31, 14.09, 17.30, 21.06, 32.71]   # flash + chromatic punch + camera kick
# digital push-ins: plate -> (crop rect at the shot's start, crop rect at its end), in 1920x1080 plate pixels
ZOOMS = {"evolve": ((0, 0, 1920, 1080), (0, 30, 1440, 840)),
         "zero": ((0, 0, 1920, 1080), (192, 103, 1728, 967))}
STUTTER = (20.38, 21.06)                     # glitchy frame repeats under the score's stutter
COUNTER = {"bloom", "routes", "evolve", "globe", "collapse", "lastlight"}   # not on "IT STARTS WITH ONE"   # live figures in the top bar
CAPTIONS = [
    # start, end, text, style
    (4.30, 7.05, "IT STARTS WITH ONE", "modern"),
    (7.55, 10.05, "SPREAD IT", "modern"),
    (beat(6) + 0.05, beat(8) - 0.04, "1919", "e1919"),
    (beat(8) + 0.05, beat(10) - 0.04, "2019", "e2019"),
    (beat(10) + 0.05, beat(12) - 0.04, "TODAY", "modern"),
    (14.35, 17.15, "EVOLVE IT", "modern"),
    (21.30, beat(34) - 0.08, "NOWHERE IS SAFE", "modern"),
    (beat(34) + 0.22, beat(40) - 0.10, "THEY WILL FIGHT BACK", "modern"),
    (beat(40) + 0.22, beat(45) - 0.08, "NATIONS FALL", "modern"),
    (beat(45) + 0.15, 31.15, "END IT.", "modern"),
    (31.30, 32.66, "THERE IS NO ONE LEFT.", "quiet"),
]
ERA_SUB = {"1919": "AFTER THE GREAT WAR", "2019": "BEFORE THE PANDEMIC", "TODAY": "YEARS AFTER THE LAST ONE"}
VO = [  # time, line, gain (the lines are -17 LUFS; the score is ducked under them)
    (7.75, "first_international", 1.9),
    (beat(34) + 0.22, "research_started", 2.1),
    (beat(40) + 0.20, "global_anarchy", 2.1),
    (31.28, "victory", 1.6),
]
DESIGN = os.path.join(SRC, "sfx_v2")   # tools/trailer/trailer_sfx.py
# time, file, gain, align ("start" | "peak" puts the loudest moment on the time | "end")
DESIGN_SFX = [
    (0.0, "tape_eject.mp3", 0.45, "start"),       # the tape goes in
    (3.62, "heartbeat.mp3", 1.1, "start"),
    (17.30, "whoosh_hit.mp3", 0.30, "peak"),
    (7.31, "whoosh_hit.mp3", 0.55, "peak"),
    (14.09, "whoosh_hit.mp3", 0.35, "peak"),
    (21.06, "riser.mp3", 0.22, "end"),
    (32.71, "sub_drop.mp3", 0.38, "start"),
    (32.71, "whoosh_hit.mp3", 0.7, "peak"),
]
SFX = [  # time, file, gain
    (beat(6), "notice_1919.wav", 0.55),
    (beat(8), "notice_2019.wav", 0.55),
    (beat(10), "notice_modern.wav", 0.55),
    (beat(41), "nation_fallen.wav", 0.35),
]

FONTS = os.path.join(ROOT, "assets", "fonts")


def font(style, size):
    if style == "e1919":
        return ImageFont.truetype(os.path.join(FONTS, "OldStandard-Bold.ttf"), size)
    if style == "e2019":
        f = ImageFont.truetype(os.path.join(FONTS, "Oswald-Variable.ttf"), size)
        f.set_variation_by_axes([650])
        return f
    f = ImageFont.truetype(os.path.join(FONTS, "Inter-Variable.ttf"), size)
    try:
        f.set_variation_by_axes([32, 800])
    except Exception:
        f.set_variation_by_axes([800])
    return f


def mono(size):
    return ImageFont.truetype(os.path.join(FONTS, "IBMPlexMono-Medium.ttf"), size)


# ---------------------------------------------------------------------------------------------- picture
_cache = {}


def load_rgb(path):
    if path in _cache:
        return _cache[path]
    a = np.asarray(Image.open(path).convert("RGB"), np.float32) / 255.0
    if len(_cache) > 6:
        _cache.pop(next(iter(_cache)))
    _cache[path] = a
    return a


def plate_frame(name, t_in):
    d = os.path.join(PLATES, name)
    idx = HEAD + int(round(t_in * FPS))
    last = len([f for f in os.listdir(d) if f.endswith(".png")]) - 1
    idx = max(HEAD, min(idx, last))
    return load_rgb(os.path.join(d, "f%08d.png" % idx))


def tape_frame(folder, tid, t_in, fps):
    d = os.path.join(ROOT, "art_src", "tapes", folder, tid)
    files = sorted(f for f in os.listdir(d) if f.endswith(".png"))
    i = max(0, min(len(files) - 1, int(t_in * fps)))
    img = Image.open(os.path.join(d, files[i])).convert("RGB").resize((1440, 1080), Image.LANCZOS)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    a = np.asarray(img, np.float32) / 255.0
    # pillarboxed 4:3 tape on black, a soft CRT vignette and faint scanlines
    out = np.zeros((H, W, 3), np.float32)
    yy, xx = np.mgrid[0:1080, 0:1440]
    vig = 1.0 - 0.38 * (((xx - 720) / 720.0) ** 2 + ((yy - 540) / 540.0) ** 2)
    scan = 0.94 + 0.06 * (yy % 3 == 0)
    out[:, 240:1680] = a * np.clip(vig, 0.45, 1.0)[..., None] * scan[..., None]
    return out


def grade(a, t):
    # gentle S-curve, then split-toning: cool teal in the shadows, warm in the highlights (keeps reds hot)
    a = np.clip(a, 0, 1)
    a = a * a * (3 - 2 * a) * 0.35 + a * 0.65
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    sh = np.clip(1.0 - lum * 2.2, 0, 1)[..., None]
    hi = np.clip((lum - 0.55) * 2.2, 0, 1)[..., None]
    a = a + sh * np.array([-0.010, 0.006, 0.016], np.float32) + hi * np.array([0.020, 0.008, -0.014], np.float32)
    return a


def glow(a, strength=0.42):
    """Cheap filmic bloom: the brightest parts, blurred at two radii on a quarter-size copy, added back."""
    bright = np.clip((a - 0.62) * 1.8, 0, 1)
    small = Image.fromarray((bright * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    b1 = np.asarray(small.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR), np.float32) / 255.0
    b2 = np.asarray(small.filter(ImageFilter.GaussianBlur(12)).resize((W, H), Image.BILINEAR), np.float32) / 255.0
    return a + (b1 * 0.55 + b2 * 0.45) * strength


def lens(img_u8, shake_xy, shake_s, fringe):
    """Camera kick (offset + slight push) and radial colour fringing, done as resamples of the 8-bit frame."""
    im = Image.fromarray(img_u8)
    dx, dy = shake_xy
    s = shake_s
    if dx or dy or s != 1.0:
        # inverse affine: source = (dest - centre) / s + centre - offset
        cx, cy = W / 2, H / 2
        im = im.transform((W, H), Image.AFFINE, (1 / s, 0, cx - cx / s - dx, 0, 1 / s, cy - cy / s - dy), Image.BILINEAR)
    if fringe > 0:
        r, g, b = im.split()
        k = 1.0 + fringe
        r = r.transform((W, H), Image.AFFINE, (1 / k, 0, W / 2 * (1 - 1 / k), 0, 1 / k, H / 2 * (1 - 1 / k)), Image.BILINEAR)
        b = b.transform((W, H), Image.AFFINE, (k, 0, W / 2 * (1 - k), 0, k, H / 2 * (1 - k)), Image.BILINEAR)
        im = Image.merge("RGB", (r, g, b))
    return np.asarray(im)


_stats_cache = {}


def plate_stats(name, t_in):
    if name not in _stats_cache:
        import json
        pth = os.path.join(PLATES, name, "stats.json")
        _stats_cache[name] = json.load(open(pth, encoding="utf-8")) if os.path.exists(pth) else []
    st = _stats_cache[name]
    if not st:
        return {}
    return st[max(0, min(len(st) - 1, int(round(t_in * FPS))))]


def short(v):
    v = float(v)
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if v >= div:
            return ("%.2f" % (v / div)).rstrip("0").rstrip(".") + suf if v < div * 100 else "%d%s" % (v / div, suf)
    return "%d" % v


def counter_layer(st):
    """The live figures, typed into the top letterbox bar like a broadcast slate."""
    img = Image.new("RGBA", (W, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = mono(19)
    x = 70
    parts = [("DAY %d" % int(st.get("day", 0)), (225, 220, 210)), ("   ·   ", (120, 116, 110)),
             (short(st.get("inf", 0)) + " INFECTED", (238, 86, 70)), ("   ·   ", (120, 116, 110)),
             (short(st.get("dead", 0)) + " DEAD", (190, 196, 204))]
    for txt, col in parts:
        d.text((x, 31), txt, font=f, fill=col + (235,), anchor="ls")
        x += d.textlength(txt, font=f)
    dt = str(st.get("date", "")).split("  ·  ")[0]
    if dt:
        tw = d.textlength(dt, font=f)
        d.text((W - 70 - tw, 31), dt, font=f, fill=(160, 156, 150, 220), anchor="ls")
    # a small red rec dot before the figures
    d.ellipse((46, 18, 58, 30), fill=(232, 52, 44, 255))
    return np.asarray(img, np.float32) / 255.0


def vcr_frame(lt):
    """VCR blue screen with the PLAY legend, inside the 4:3 tape window."""
    out = np.zeros((H, W, 3), np.float32)
    out[:, 240:1680] = np.array([0.04, 0.08, 0.62], np.float32)
    im = Image.fromarray((out * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    f = mono(56)
    d.text((330, 170), "PLAY", font=f, fill=(236, 236, 240))
    tx = 330 + d.textlength("PLAY ", font=f)
    d.polygon([(tx, 186), (tx, 228), (tx + 34, 207)], fill=(236, 236, 240))
    return np.asarray(im, np.float32) / 255.0


_WORLD = None


def world_backdrop(lt):
    """The dead world behind the title: the last frame of the lights-out shot, dark, soft, slowly pushing in."""
    global _WORLD
    if _WORLD is None:
        d = os.path.join(PLATES, "lastlight")
        files = sorted(f for f in os.listdir(d) if f.endswith(".png"))
        im = Image.open(os.path.join(d, files[-1])).convert("RGB").filter(ImageFilter.GaussianBlur(2.5))
        _WORLD = im
    s = 1.0 + 0.05 * min(1.0, lt / 7.3)
    cx, cy = W / 2, H / 2
    im = _WORLD.transform((W, H), Image.AFFINE, (1 / s, 0, cx - cx / s, 0, 1 / s, cy - cy / s), Image.BILINEAR)
    return np.asarray(im, np.float32) / 255.0 * 0.30


_VIG = None


def vignette(a):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        v = 1.0 - 0.32 * (((xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((yy - H / 2) / (H / 2)) ** 2)
        _VIG = np.clip(v, 0.5, 1.0)[..., None].astype(np.float32)
    return a * _VIG


def chroma(a, px):
    if px <= 0:
        return a
    out = a.copy()
    out[:, px:, 0] = a[:, :-px, 0]
    out[:, :-px, 2] = a[:, px:, 2]
    return out


_rng = np.random.default_rng(7)


def grain(a, amt):
    n = _rng.standard_normal((H // 2, W // 2, 1)).astype(np.float32)
    n = np.repeat(np.repeat(n, 2, 0), 2, 1)
    return a + n * amt


def static_burst(a, amt, seed):
    r = np.random.default_rng(seed)
    n = r.random((H // 3, W // 3, 1)).astype(np.float32)
    n = np.repeat(np.repeat(n, 3, 0), 3, 1)[:H, :W]
    bands = (r.random((H // 9 + 1, 1, 1)) > 0.8).astype(np.float32)
    bands = np.repeat(bands, 9, 0)[:H]
    s = np.clip(n * 0.9 + bands * 0.4, 0, 1)
    return a * (1 - amt) + s * amt


# ---------------------------------------------------------------------------------------------- captions
def caption_layer(text, style, lt, dur):
    """RGBA overlay for one caption at local time lt (s) of dur."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    big_year = text in ERA_SUB
    if style == "quiet":
        # the announcer's line in the silence, as a plain subtitle
        f = mono(30)
        k = min(1.0, max(0.0, lt / 0.3)) * (1.0 - min(1.0, max(0.0, (lt - (dur - 0.25)) / 0.25)))
        tw = d.textlength(text, font=f) + 6 * len(text)
        xq = (W - tw) / 2
        for c in text:
            d.text((xq, H * 0.53), c, font=f, fill=(215, 210, 200, int(220 * k)), anchor="ls")
            xq += d.textlength(c, font=f) + 6
        arr = np.asarray(img, np.float32) / 255.0
        return arr, np.zeros_like(arr)
    size = 190 if big_year else 92
    f = font(style, size)
    track = 0.04 if big_year else 0.10
    # letter-by-letter: each letter rises 18 px and fades in, staggered
    letters = list(text)
    widths = [d.textlength(c, font=f) for c in letters]
    gap = size * track
    total = sum(widths) + gap * (len(letters) - 1)
    # the years sit in the left third so the outbreak they introduce stays visible; the rest centre low
    x0 = 150 if big_year else (W - total) / 2
    y0 = H * (0.40 if big_year else 0.66)
    # a soft dark scrim behind the words keeps them readable over bright city lights
    fade_in = min(1.0, lt / 0.25)
    fo = 1.0 - min(1.0, max(0.0, (lt - (dur - 0.22)) / 0.22))
    scrim = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(scrim)
    pad_x, pad_top, pad_bot = (90, size * 0.95, size * 0.75) if big_year else (120, size * 0.95, size * 0.55)
    sd.ellipse((x0 - pad_x, y0 - pad_top, x0 + total + pad_x, y0 + pad_bot), fill=int((150 if big_year else 105) * fade_in * fo))
    scrim = scrim.filter(ImageFilter.GaussianBlur(48))
    img.putalpha(scrim)
    d = ImageDraw.Draw(img)
    fade_out = 1.0 - min(1.0, max(0.0, (lt - (dur - 0.22)) / 0.22))
    col_main = (238, 233, 222) if style != "e1919" else (232, 214, 172)
    x = x0
    for i, c in enumerate(letters):
        k = min(1.0, max(0.0, (lt - 0.03 * i) / 0.28))
        k = 1 - (1 - k) ** 3
        a = int(255 * k * fade_out)
        dy = (1 - k) * 22
        if c != " ":
            # soft shadow for legibility over bright map areas
            d.text((x + 3, y0 + dy + 4), c, font=f, fill=(0, 0, 0, int(a * 0.55)), anchor="ls")
            d.text((x, y0 + dy), c, font=f, fill=col_main + (a,), anchor="ls")
        x += widths[i] + gap
    # a red stroke sweeps in under the words
    sweep = min(1.0, max(0.0, (lt - 0.15) / 0.45))
    sweep = 1 - (1 - sweep) ** 3
    red = (232, 62, 52) if style != "e1919" else (196, 120, 64)
    lw = 6 if big_year else 4
    ly = y0 + (34 if big_year else 22)
    if sweep > 0:
        d.rectangle([x0, ly, x0 + total * sweep, ly + lw], fill=red + (int(255 * fade_out),))
    if big_year:
        sf = mono(26)
        sub = ERA_SUB[text]
        k2 = min(1.0, max(0.0, (lt - 0.12) / 0.25))
        xs = x0 + 4
        for c in sub:
            d.text((xs, ly + 58), c, font=sf, fill=(225, 220, 210, int(230 * k2 * fade_out)), anchor="ls")
            xs += d.textlength(c, font=sf) + 4
    blur = img.filter(ImageFilter.GaussianBlur(14))
    glow = np.asarray(blur, np.float32) / 255.0
    arr = np.asarray(img, np.float32) / 255.0
    return arr, glow


def over(base, layer):
    a = layer[..., 3:4]
    return base * (1 - a) + layer[..., :3] * a


# ---------------------------------------------------------------------------------------------- audio
def decode(path, start=0.0, dur=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(start), "-i", path]
    if dur:
        cmd += ["-t", str(dur)]
    cmd += ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def place(buf, clip, t, gain):
    s = int(t * SR)
    s0, s1 = max(0, s), min(len(buf), s + len(clip))
    if s1 > s0:
        buf[s0:s1] += clip[s0 - s:s1 - s] * gain


def fades(clip, fin=0.02, fout=0.05):
    n = len(clip)
    a, b = int(fin * SR), int(fout * SR)
    g = np.ones(n, np.float32)
    if a:
        g[:a] = np.linspace(0, 1, a)
    if b:
        g[-b:] = np.minimum(g[-b:], np.linspace(1, 0, b))
    return clip * g[:, None]


def broadcast_eq(clip):
    # simple one-pole high-pass ~180 Hz and low-pass ~7 kHz: a TV news read
    out = clip.copy()
    a_hp = np.exp(-2 * np.pi * 180 / SR)
    a_lp = np.exp(-2 * np.pi * 7000 / SR)
    for ch in range(2):
        x = out[:, ch]
        y = np.empty_like(x)
        prev_x = prev_y = 0.0
        for i in range(len(x)):
            prev_y = a_hp * (prev_y + x[i] - prev_x)
            prev_x = x[i]
            y[i] = prev_y
        z = np.empty_like(y)
        acc = 0.0
        for i in range(len(y)):
            acc = (1 - a_lp) * y[i] + a_lp * acc
            z[i] = acc
        out[:, ch] = z
    return out


def mix():
    n = int(DUR * SR)
    out = np.zeros((n, 2), np.float32)
    score = decode(os.path.join(SRC, "score_v2a.mp3"))[:n]
    t = np.arange(len(score)) / SR
    duck = np.ones(len(score), np.float32)
    for (vt, line, _g) in VO:
        vd = 2.6
        w = np.clip(np.minimum((t - (vt - 0.15)) / 0.15, ((vt + vd + 0.25) - t) / 0.25), 0, 1)
        duck = np.minimum(duck, 1 - 0.62 * w)
    # the cold open: score sits under the tape's own sound
    w0 = np.clip((3.5 - t) / 0.3, 0, 1)
    duck = np.minimum(duck, 1 - 0.55 * w0)
    # the score's last impact is quieter than its climax: lift it so the title lands hardest
    lift = 1.0 + 0.7 * np.clip((t - 32.62) / 0.05, 0, 1)
    out[:len(score)] += score * (duck * lift)[:, None] * 0.92

    # tape sound: cold open, then each montage clip
    for (a, b, kind, p) in SHOTS:
        if kind != "tape":
            continue
        folder, tid, src0, _fps = p
        ogv = os.path.join(ROOT, "assets", "tapes" if folder == "vhs" else "tapes_1919", tid + ".ogv")
        if os.path.exists(ogv):
            clip = decode(ogv, src0, b - a)
            place(out, fades(clip, 0.01, 0.04), a, 1.0 if a < 1.0 else 0.55)
    # static bursts on the montage cuts
    st = os.path.join(ROOT, "assets", "audio", "sfx", "news_static.ogg")
    if os.path.exists(st):
        burst = decode(st, 0.0, 0.25)
        burst = burst * np.linspace(1, 0, len(burst), dtype=np.float32)[:, None]
        for (a, b, kind, p) in SHOTS:
            if kind == "tape" and a > 1.0:
                place(out, burst, a - 0.01, 0.30)
        place(out, burst, 3.58, 0.35)
    # the game's own sound in the plates, low (bubbles, notices, tape monitor in the evolve plate)
    for (a, b, kind, p) in SHOTS:
        if kind != "plate":
            continue
        name, st0 = p
        wav = os.path.join(PLATES, name, "f.wav")
        if os.path.exists(wav):
            clip = decode(wav, HEAD / FPS + st0, b - a)
            place(out, fades(clip, 0.03, 0.06), a, 0.55 if name == "evolve" else 0.18)
    for (vt, line, g) in VO:
        v = decode(os.path.join(ROOT, "assets", "audio", "voice", line + ".ogg"))
        v = broadcast_eq(v) * 1.25
        if line == "victory":
            # alone in the silence: a long dark room tail on the last line
            ir_n = int(1.6 * SR)
            r = np.random.default_rng(11)
            ir = r.standard_normal((ir_n, 2)).astype(np.float32) * np.exp(-np.arange(ir_n) / (0.42 * SR))[:, None]
            ir[:int(0.02 * SR)] = 0
            ir /= np.abs(ir).sum(0) ** 0.5 * 14
            wet = np.stack([np.convolve(v[:, c], ir[:, c])[:len(v) + ir_n] for c in range(2)], 1)
            dry = np.zeros_like(wet)
            dry[:len(v)] = v
            v = dry + wet * 0.55
        place(out, v, vt, g)
    for (st_t, fn, g) in SFX:
        p = os.path.join(ROOT, "assets", "audio", "sfx", fn)
        if os.path.exists(p):
            place(out, decode(p), st_t, g)
    for (st_t, fn, g, align) in DESIGN_SFX:
        p = os.path.join(DESIGN, fn)
        if not os.path.exists(p):
            continue
        clip = decode(p)
        if fn == "heartbeat.mp3":
            clip = clip[:int(3.65 * SR)]
            clip = fades(clip, 0.3, 0.25)
        t0 = st_t
        if align == "peak":
            env = np.convolve(np.abs(clip).mean(1), np.ones(480) / 480, mode="same")
            t0 = st_t - int(np.argmax(env)) / SR
        elif align == "end":
            t0 = st_t - len(clip) / SR
        place(out, clip, t0, g)
    # a reversed swell sucks the air in for the last half second before the title impact
    wh = os.path.join(DESIGN, "whoosh_hit.mp3")
    if os.path.exists(wh):
        c = decode(wh)
        env = np.convolve(np.abs(c).mean(1), np.ones(480) / 480, mode="same")
        pk = int(np.argmax(env))
        tail = c[pk:pk + int(1.2 * SR)][::-1].copy()
        tail = tail[-int(0.65 * SR):]
        tail *= np.linspace(0, 1, len(tail), dtype=np.float32)[:, None] ** 2
        place(out, tail, 32.70 - len(tail) / SR, 0.45)
    # tail: silence from 39.6
    tt = np.arange(n) / SR
    out *= np.clip((DUR - 0.05 - tt) / 0.4, 0, 1)[:, None]
    # headroom for the loudness pass: peak to -3 dBFS
    pk = float(np.abs(out).max())
    if pk > 0:
        out *= 0.708 / pk
    wav = os.path.join(SRC, "mix_v2.wav")
    pcm = (np.clip(out, -1, 1) * 32767).astype("<i2")
    import wave
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return wav


# ---------------------------------------------------------------------------------------------- render
def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]


_shake_rng = np.random.default_rng(3)
_SHAKE = {}


def shake_at(t):
    """Camera kick on the big hits: a few frames of decaying jitter and a 2.5% push that relaxes."""
    dx = dy = 0.0
    sc = 1.0
    for h in HITS:
        dt = t - h
        if 0 <= dt < 0.45:
            k = (1 - dt / 0.45) ** 2
            key = (h, int(dt * FPS))
            if key not in _SHAKE:
                _SHAKE[key] = (_shake_rng.uniform(-1, 1), _shake_rng.uniform(-1, 1))
            jx, jy = _SHAKE[key]
            amp = 14.0 if h in (7.31, 32.71) else 9.0
            dx += jx * amp * k
            dy += jy * amp * k * 0.7
            sc = max(sc, 1.0 + 0.025 * k)
    return (dx, dy), sc


def frame(fi):
    t = fi / FPS
    a, b, kind, p = shot_at(t)
    lt = t - a
    stats = None
    if kind == "plate":
        name, st0 = p
        img = plate_frame(name, st0 + lt)
        if name in ZOOMS:
            r0, r1 = ZOOMS[name]
            u = min(1.0, lt / (b - a))
            u = u * u * (3 - 2 * u)
            box = tuple(r0[i] + (r1[i] - r0[i]) * u for i in range(4))
            im = Image.fromarray((img * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS, box=box)
            img = np.asarray(im, np.float32) / 255.0
        if name == "title":
            # the logo over the dead world: screen-blend the darkened last frame of the lights-out shot behind it
            bg = world_backdrop(lt)
            img = 1 - (1 - img) * (1 - bg)
        if name in COUNTER:
            stats = plate_stats(name, st0 + lt)
    elif kind == "tape":
        folder, tid, src0, fps = p
        tl = lt
        if STUTTER[0] <= t < STUTTER[1]:
            # the picture catches: hold a frame for 3, jump, hold again
            tl = a + (int((t - a) * FPS / 3) * 3) / FPS - a
        img = tape_frame(folder, tid, src0 + tl, fps)
    elif kind == "vcr":
        img = vcr_frame(lt)
    else:
        img = np.zeros((H, W, 3), np.float32)
    if kind == "plate":
        img = grade(img, t)
        img = glow(img, 0.42 if p[0] != "title" else 0.55)
        img = vignette(img)
    # hit punch: flash + chromatic split
    for h in HITS:
        dt = t - h
        if 0 <= dt < 0.25:
            k = 1 - dt / 0.25
            img = chroma(img, int(round(9 * k)))
            img = img + (0.22 * k * k)
    # cut flicker into each tape clip, out of the VCR screen, and into the first map shot
    if kind == "tape" and lt < 0.07 and a > 1.0:
        img = static_burst(img, 0.55 * (1 - lt / 0.07), fi)
    if kind == "tape" and a < 1.0 and lt < 0.10:
        img = static_burst(img, 0.7 * (1 - lt / 0.10), fi)
    if kind == "plate" and lt < 0.06 and a in (3.60,):
        img = static_burst(img, 0.5 * (1 - lt / 0.06), fi)
    # captions
    for (c0, c1, text, style) in CAPTIONS:
        if c0 <= t < c1:
            layer, gl = caption_layer(text, style, t - c0, c1 - c0)
            img = img + gl[..., :3] * gl[..., 3:4] * 0.35
            img = over(img, layer)
    img = grain(img, 0.016 if kind not in ("tape", "vcr") else 0.0)
    u8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    # lens: camera kick and a hint of radial colour fringing on the map and title shots
    (sx, sy), ss = shake_at(t)
    u8 = lens(u8, (sx, sy), ss, 0.0016 if kind == "plate" else 0.0)
    # cinematic bars (2.1:1), the live figures typed into the top one, a soft fade into the end
    u8 = u8.copy()
    bar = 48
    u8[:bar] = 0
    u8[H - bar:] = 0
    if stats:
        k = min(1.0, lt / 0.25) * min(1.0, (b - t) / 0.12)
        lay = counter_layer(stats)
        al = lay[..., 3:4] * k
        u8[:bar] = (u8[:bar] * (1 - al) + lay[..., :3] * 255 * al).astype(np.uint8)
    return u8


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SRC, "SlopInc_Trailer_v2.mp4")
    wav = mix()
    # static gain to -14 LUFS (streaming level) plus a true-peak-safe limiter; no dynamic loudness riding,
    # so the quiet open stays quiet and the final impact stays the biggest moment
    import re
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    integ = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", meas)[-1])
    gain_db = -14.0 - integ
    print(f"mix {integ:.1f} LUFS -> gain {gain_db:+.1f} dB")
    n = int(DUR * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-movflags", "+faststart",
           "-af", f"volume={gain_db:.2f}dB,alimiter=limit=0.891:attack=2:release=60:level=disabled",
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(n):
        p.stdin.write(frame(fi).tobytes())
        if fi % 120 == 0:
            print(f"frame {fi}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    print("wrote", out)


if __name__ == "__main__":
    main()
