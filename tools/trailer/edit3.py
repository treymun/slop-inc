"""Trailer v3 (45 s, 6.10 "the Revenant"): cuts the recorded plates (tools/trailer/trailer3.gd), the six specimen
renders, the trait tapes and films, kinetic captions, the game's announcer and the score into a 1080p30 H.264 MP4.

Usage:  python tools/trailer/edit3.py [out.mp4]
Needs:  art_src/trailer/v3/<plate>/f########.png + f.wav   (GODOT=<godot> sh tools/trailer/record3.sh <appdata> <plates...>)
        art_src/trailer/score_v3b.mp3                       (python tools/trailer/trailer_music.py <key> v3b)
        assets/art/specimen_*.png, art_src/tapes/vhs|film/<id>/NNNN.png, assets/tapes*/<id>.ogv,
        assets/audio/voice/*.ogg, assets/audio/sfx/*, art_src/trailer/sfx_v2/* (trailer_sfx.py)

The score runs at 120 BPM (a bar every 2 s). Its measured hits: 4.05 boom, 8.05 braam, 12.04 hit, 16.0 drums in,
38.25 hard silence, 40.11 final impact. Every cut sits on its grid. Helpers are shared with edit2.py.
"""

import json
import os
import re
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit2 as E  # noqa: E402  (grade, glow, lens, captions' fonts, audio helpers)

ROOT, SRC = E.ROOT, E.SRC
PLATES = os.path.join(SRC, "v3")
W, H, FPS, SR, HEAD = E.W, E.H, E.FPS, E.SR, E.HEAD
DUR = 45.0
TITLE_AT = 40.11
GREEN = (168, 216, 74)

# ---------------------------------------------------------------------------------------------- timeline
# kinds: "plate" (plate, plate_start_s) · "tape" (vhs|film, id, src_start_s, fps) · "spec" (archetype index) · "vcr" · "black"
SPECS = [  # id, name, codename, tagline, accent (archetypes.json)
    ("bacteria", "BACTERIA", "BACILLUS REX", "TOUGH AND FLEXIBLE", (255, 158, 44)),
    ("virus", "VIRUS", "VIREX-9", "FAST AND UNPREDICTABLE", (255, 59, 92)),
    ("fungus", "FUNGUS", "MYCO-STRATA", "SLOW TO TRAVEL, HARD TO STOP", (57, 217, 138)),
    ("parasite", "PARASITE", "VERMIS-7", "HIDES INSIDE ITS HOSTS", (196, 108, 240)),
    ("prion", "PRION", "FOLD-0", "ALMOST IMPOSSIBLE TO CURE", (143, 168, 255)),
    ("revenant", "REVENANT", "LAZARUS-0", "THE DEAD GET BACK UP", GREEN),
]
SHOTS = [
    (0.00, 0.40, "vcr", None),
    (0.40, 4.05, "tape", ("vhs", "ab_risen", 2.30, 30)),          # cold open: the morgue, a body gets up
    (4.05, 8.05, "plate", ("zero", 0.30)),
    (8.05, 10.00, "plate", ("bloom", 0.0)),
    (10.00, 10.67, "plate", ("e1919", 0.40)),
    (10.67, 11.34, "plate", ("e2019", 0.40)),
    (11.34, 12.04, "plate", ("etoday", 0.40)),
    (12.04, 12.54, "spec", 0),                                    # six pathogens, one a beat
    (12.54, 13.04, "spec", 1),
    (13.04, 13.54, "spec", 2),
    (13.54, 14.04, "spec", 3),
    (14.04, 14.54, "spec", 4),
    (14.54, 16.00, "spec", 5),                                    # ...and the new one holds
    (16.00, 18.00, "plate", ("evolve", 0.35)),
    (18.00, 18.50, "tape", ("vhs", "ab_horde", 4.30, 30)),        # montage: a cut on every beat
    (18.50, 19.00, "tape", ("film", "ab_risen", 4.10, 18)),
    (19.00, 19.50, "tape", ("vhs", "sy_seizures", 3.50, 30)),
    (19.50, 20.00, "tape", ("film", "ab_bite", 2.90, 18)),
    (20.00, 20.50, "tape", ("vhs", "ab_bite", 4.30, 30)),
    (20.50, 21.00, "tape", ("film", "sy_haem_shock", 2.90, 18)),
    (21.00, 21.50, "tape", ("vhs", "tx_rodent", 3.40, 30)),
    (21.50, 22.00, "tape", ("film", "ab_horde", 5.00, 18)),
    (22.00, 26.00, "plate", ("rise", 0.0)),                       # the dead walk
    (26.00, 28.50, "plate", ("horde", 0.3)),
    (28.50, 31.00, "plate", ("cure", 0.4)),
    (31.00, 31.50, "tape", ("vhs", "ab_horde", 5.50, 30)),
    (31.50, 34.00, "plate", ("globe", 0.4)),
    (34.00, 36.00, "plate", ("collapse", 0.6)),
    (36.00, 38.25, "plate", ("lastlight", 0.1)),
    (38.25, TITLE_AT, "black", None),
    (TITLE_AT, DUR, "plate", ("title", 0.0)),
]
HITS = [4.05, 8.05, 12.04, 16.00, 22.00, TITLE_AT]
BIG_HITS = (8.05, 22.00, TITLE_AT)
ZOOMS = {"zero": ((0, 0, 1920, 1080), (192, 103, 1728, 967)),
         "evolve": ((0, 0, 1920, 1080), (40, 40, 1520, 872))}
STUTTER = (21.50, 22.00)
COUNTER = {"bloom", "rise", "horde", "cure", "collapse", "lastlight"}
CAPTIONS = [
    (4.50, 7.80, "IT STARTS WITH ONE", "modern"),
    (8.30, 9.90, "SPREAD IT", "modern"),
    (10.05, 10.64, "1919", "e1919"),
    (10.72, 11.31, "2019", "e2019"),
    (11.39, 12.00, "TODAY", "modern"),
    (16.15, 17.92, "EVOLVE IT", "rev"),
    (22.35, 25.85, "NOW THE DEAD WALK", "rev"),
    (26.15, 28.40, "THEY CROSS OCEANS", "rev"),
    (28.70, 30.92, "THE CURE WON'T STOP THEM", "rev"),
    (31.65, 33.90, "NATIONS FALL", "modern"),
    (36.15, 38.15, "END IT.", "modern"),
    (38.40, 40.00, "THERE IS NO ONE LEFT.", "quiet"),
]
VO = [  # time, line, gain
    (8.40, "first_international", 1.9),
    (28.65, "cure_released", 2.0),
    (31.70, "global_anarchy", 2.1),
    (38.35, "victory", 1.6),
]
DESIGN = os.path.join(SRC, "sfx_v2")
DESIGN_SFX = [  # time, file, gain, align
    (0.0, "tape_eject.mp3", 0.45, "start"),
    (4.07, "heartbeat.mp3", 1.0, "start"),
    (8.05, "whoosh_hit.mp3", 0.55, "peak"),
    (12.04, "whoosh_hit.mp3", 0.32, "peak"),
    (16.00, "whoosh_hit.mp3", 0.30, "peak"),
    (22.00, "riser.mp3", 0.22, "end"),
    (22.00, "whoosh_hit.mp3", 0.62, "peak"),
    (TITLE_AT, "sub_drop.mp3", 0.38, "start"),
    (TITLE_AT, "whoosh_hit.mp3", 0.70, "peak"),
]
SFX = [  # time, file, gain (the game's own sounds)
    (10.00, "notice_1919.wav", 0.50),
    (10.67, "notice_2019.wav", 0.50),
    (11.34, "notice_modern.wav", 0.50),
    (14.54, "ability_revenant.wav", 0.55),
    (22.05, "ability_revenant.wav", 0.75),
    (23.40, "horde_moan.wav", 0.55),
    (26.10, "ghost_ship.wav", 0.55),
    (34.10, "nation_fallen.wav", 0.35),
    (38.90, "horde_moan.wav", 0.22),     # something still moving out there in the silence
]


def plate_frame(name, t_in):
    d = os.path.join(PLATES, name)
    idx = HEAD + int(round(t_in * FPS))
    last = len([f for f in os.listdir(d) if f.endswith(".png")]) - 1
    idx = max(HEAD, min(idx, last))
    return E.load_rgb(os.path.join(d, "f%08d.png" % idx))


_stats_cache = {}


def plate_stats(name, t_in):
    if name not in _stats_cache:
        pth = os.path.join(PLATES, name, "stats.json")
        _stats_cache[name] = json.load(open(pth, encoding="utf-8")) if os.path.exists(pth) else []
    st = _stats_cache[name]
    if not st:
        return {}
    return st[max(0, min(len(st) - 1, int(round(t_in * FPS))))]


def counter_layer(st):
    """The live figures in the top letterbox bar; once the dead walk they are counted on their own, in green."""
    img = Image.new("RGBA", (W, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = E.mono(19)
    x = 70
    sep = ("   ·   ", (120, 116, 110))
    parts = [("DAY %d" % int(st.get("day", 0)), (225, 220, 210)), sep]
    risen = float(st.get("risen", 0))
    if risen >= 1e5:
        parts += [(E.short(risen) + " WALKING DEAD", GREEN), sep]
        if float(st.get("inf", 0)) >= 1e5:
            parts += [(E.short(st.get("inf", 0)) + " INFECTED", (238, 86, 70)), sep]
    else:
        parts += [(E.short(st.get("inf", 0)) + " INFECTED", (238, 86, 70)), sep]
    parts += [(E.short(st.get("dead", 0)) + " DEAD", (190, 196, 204))]
    for txt, col in parts:
        d.text((x, 31), txt, font=f, fill=col + (235,), anchor="ls")
        x += d.textlength(txt, font=f)
    dt = str(st.get("date", "")).split("  ·  ")[0]
    if dt:
        tw = d.textlength(dt, font=f)
        d.text((W - 70 - tw, 31), dt, font=f, fill=(160, 156, 150, 220), anchor="ls")
    d.ellipse((46, 18, 58, 30), fill=(232, 52, 44, 255))
    return np.asarray(img, np.float32) / 255.0


# ---------------------------------------------------------------------------------------------- specimen cards
_SPEC = {}


def _spec_img(aid):
    if aid not in _SPEC:
        im = Image.open(os.path.join(ROOT, "assets", "art", "specimen_%s.png" % aid)).convert("RGB")
        _SPEC[aid] = im.resize((1080, 1080), Image.LANCZOS)
    return _SPEC[aid]


def spec_frame(i, lt, dur):
    """One pathogen card: its specimen render pushing in on black, its name typed in its own colour."""
    aid, name, code, tag, col = SPECS[i]
    last = i == len(SPECS) - 1
    out = Image.new("RGB", (W, H), (0, 0, 0))
    # the render, right of centre, pushing in (and drifting) through the card; the last one pushes harder
    u = lt / dur
    s = 1.0 + (0.16 if last else 0.07) * u
    src = _spec_img(aid)
    sz = int(1080 * s)
    im = src.resize((sz, sz), Image.BILINEAR)
    cx = 1260 - int(30 * u) if i % 2 == 0 else 1220 + int(30 * u)
    if last:
        cx = 1400 - int(40 * u)
    out.paste(im, (cx - sz // 2, H // 2 - sz // 2))
    a = np.asarray(out, np.float32) / 255.0
    # its accent as a soft back-light behind it and a wash over the left, where the name sits
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - cx) / 620.0) ** 2 + ((yy - H / 2) / 520.0) ** 2)).astype(np.float32)
    c = np.array(col, np.float32) / 255.0
    a = a + glow[..., None] * c * 0.10
    a = a * (0.55 + 0.45 * np.clip((xx - 300) / 700.0, 0, 1))[..., None]   # darker under the words
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # index, name, codename + tagline
    k = min(1.0, lt / 0.12)
    fi = E.mono(22)
    d.text((150, 300), "%02d / 06" % (i + 1), font=fi, fill=(200, 196, 188, int(200 * k)), anchor="ls")
    d.text((150 + d.textlength("%02d / 06   " % (i + 1), font=fi), 300), "CHOOSE YOUR PLAGUE", font=fi,
           fill=(130, 126, 120, int(200 * k)), anchor="ls")
    fn = E.font("modern", 150 if not last else 168)
    x = 146
    y = 520
    for j, ch in enumerate(name):
        kk = min(1.0, max(0.0, (lt - 0.012 * j) / 0.14))
        kk = 1 - (1 - kk) ** 3
        d.text((x + 3, y + 4 + (1 - kk) * 26), ch, font=fn, fill=(0, 0, 0, int(140 * kk)), anchor="ls")
        d.text((x, y + (1 - kk) * 26), ch, font=fn, fill=col + (int(255 * kk),), anchor="ls")
        x += d.textlength(ch, font=fn) + 10
    sw = min(1.0, max(0.0, (lt - 0.05) / 0.25))
    d.rectangle([150, y + 26, 150 + (x - 160) * (1 - (1 - sw) ** 3), y + 31], fill=col + (255,))
    fs = E.mono(26)
    k2 = min(1.0, max(0.0, (lt - 0.08) / 0.15))
    d.text((152, y + 86), code, font=fs, fill=(225, 220, 210, int(230 * k2)), anchor="ls")
    d.text((152, y + 128), tag, font=fs, fill=(150, 146, 140, int(230 * k2)), anchor="ls")
    if last:
        # NEW: a badge, and the card catches like a bad signal now and then
        k3 = min(1.0, max(0.0, (lt - 0.35) / 0.2))
        if k3 > 0:
            fb = E.mono(24)
            bw = d.textlength("NEW IN 6.10", font=fb) + 28
            d.rectangle([150, 332, 150 + bw, 370], fill=col + (int(255 * k3),))
            d.text((164, 361), "NEW IN 6.10", font=fb, fill=(10, 12, 6, int(255 * k3)), anchor="ls")
    arr = np.asarray(img.convert("RGB"), np.float32) / 255.0
    if last and (0.62 < lt < 0.70 or 1.12 < lt < 1.17):
        arr = E.chroma(arr, 14)
        arr[:, :, 1] *= 1.25
    return arr


# ---------------------------------------------------------------------------------------------- captions
def caption_layer(text, style, lt, dur):
    """edit2's kinetic captions; "rev" captions get a green stroke instead of the red one."""
    st = "modern" if style == "rev" else style
    arr, gl = E.caption_layer(text, st, lt, dur)
    if style == "rev" and text not in E.ERA_SUB:
        # recolour the swept stroke: its pixels are the saturated red ones
        r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
        m = (r > 0.8) & (g < 0.35) & (b < 0.3)
        arr[..., 0][m] = GREEN[0] / 255.0
        arr[..., 1][m] = GREEN[1] / 255.0
        arr[..., 2][m] = GREEN[2] / 255.0
    return arr, gl


_WORLD = None


def world_backdrop(lt):
    """The dead world behind the title: the last frame of the lights-out shot, dark, soft, slowly pushing in."""
    global _WORLD
    if _WORLD is None:
        d = os.path.join(PLATES, "lastlight")
        files = sorted(f for f in os.listdir(d) if f.endswith(".png"))
        _WORLD = Image.open(os.path.join(d, files[-1])).convert("RGB").filter(ImageFilter.GaussianBlur(2.5))
    s = 1.0 + 0.05 * min(1.0, lt / (DUR - TITLE_AT))
    cx, cy = W / 2, H / 2
    im = _WORLD.transform((W, H), Image.AFFINE, (1 / s, 0, cx - cx / s, 0, 1 / s, cy - cy / s), Image.BILINEAR)
    return np.asarray(im, np.float32) / 255.0 * 0.32


# ---------------------------------------------------------------------------------------------- audio
def mix():
    n = int(DUR * SR)
    out = np.zeros((n, 2), np.float32)
    score = E.decode(os.path.join(SRC, "score_v3b.mp3"))[:n]
    t = np.arange(len(score)) / SR
    duck = np.ones(len(score), np.float32)
    for (vt, _line, _g) in VO:
        w = np.clip(np.minimum((t - (vt - 0.15)) / 0.15, ((vt + 2.6 + 0.25) - t) / 0.25), 0, 1)
        duck = np.minimum(duck, 1 - 0.58 * w)
    duck = np.minimum(duck, 1 - 0.45 * np.clip((3.9 - t) / 0.3, 0, 1))      # the cold open: the tape leads
    lift = 1.0 + 0.6 * np.clip((t - (TITLE_AT - 0.08)) / 0.05, 0, 1)        # the title lands hardest
    out[:len(score)] += score * (duck * lift)[:, None] * 0.92

    for (a, b, kind, p) in SHOTS:
        if kind != "tape":
            continue
        folder, tid, src0, _fps = p
        ogv = os.path.join(ROOT, "assets", "tapes" if folder == "vhs" else "tapes_1919", tid + ".ogv")
        if os.path.exists(ogv):
            clip = E.decode(ogv, src0, b - a)
            place(out, E.fades(clip, 0.01, 0.04), a, 1.05 if a < 1.0 else 0.55)
    st = os.path.join(ROOT, "assets", "audio", "sfx", "news_static.ogg")
    if os.path.exists(st):
        burst = E.decode(st, 0.0, 0.25)
        burst = burst * np.linspace(1, 0, len(burst), dtype=np.float32)[:, None]
        for (a, b, kind, p) in SHOTS:
            if kind == "tape" and a > 1.0:
                place(out, burst, a - 0.01, 0.28)
        place(out, burst, 4.03, 0.35)
    for (a, b, kind, p) in SHOTS:
        if kind != "plate":
            continue
        name, st0 = p
        wav = os.path.join(PLATES, name, "f.wav")
        if os.path.exists(wav):
            clip = E.decode(wav, HEAD / FPS + st0, b - a)
            place(out, E.fades(clip, 0.03, 0.06), a, 0.55 if name == "evolve" else 0.16)
    for (vt, line, g) in VO:
        v = E.decode(os.path.join(ROOT, "assets", "audio", "voice", line + ".ogg"))
        v = E.broadcast_eq(v) * 1.25
        if line == "victory":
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
            place(out, E.decode(p), st_t, g)
    for (st_t, fn, g, align) in DESIGN_SFX:
        p = os.path.join(DESIGN, fn)
        if not os.path.exists(p):
            continue
        clip = E.decode(p)
        if fn == "heartbeat.mp3":
            clip = E.fades(clip[:int(3.95 * SR)], 0.3, 0.25)
        t0 = st_t
        if align == "peak":
            env = np.convolve(np.abs(clip).mean(1), np.ones(480) / 480, mode="same")
            t0 = st_t - int(np.argmax(env)) / SR
        elif align == "end":
            t0 = st_t - len(clip) / SR
        place(out, clip, t0, g)
    wh = os.path.join(DESIGN, "whoosh_hit.mp3")
    if os.path.exists(wh):
        c = E.decode(wh)
        env = np.convolve(np.abs(c).mean(1), np.ones(480) / 480, mode="same")
        pk = int(np.argmax(env))
        tail = c[pk:pk + int(1.2 * SR)][::-1].copy()[-int(0.65 * SR):]
        tail *= np.linspace(0, 1, len(tail), dtype=np.float32)[:, None] ** 2
        place(out, tail, TITLE_AT - 0.01 - len(tail) / SR, 0.45)
    tt = np.arange(n) / SR
    out *= np.clip((DUR - 0.05 - tt) / 0.5, 0, 1)[:, None]
    pk = float(np.abs(out).max())
    if pk > 0:
        out *= 0.708 / pk
    path = os.path.join(SRC, "mix_v3.wav")
    pcm = (np.clip(out, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


def place(buf, clip, t, gain):
    E.place(buf, clip, t, gain)


# ---------------------------------------------------------------------------------------------- render
def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]


_shake_rng = np.random.default_rng(3)
_SHAKE = {}


def shake_at(t):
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
            amp = 15.0 if h in BIG_HITS else 8.0
            dx += jx * amp * k
            dy += jy * amp * k * 0.7
            sc = max(sc, 1.0 + (0.03 if h in BIG_HITS else 0.018) * k)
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
            bg = world_backdrop(lt)
            img = 1 - (1 - img) * (1 - bg)
        if name in COUNTER:
            stats = plate_stats(name, st0 + lt)
    elif kind == "tape":
        folder, tid, src0, fps = p
        tl = lt
        if STUTTER[0] <= t < STUTTER[1]:
            tl = (int(lt * FPS / 3) * 3) / FPS
        img = E.tape_frame(folder, tid, src0 + tl, fps)
    elif kind == "spec":
        img = spec_frame(p, lt, b - a)
    elif kind == "vcr":
        img = E.vcr_frame(lt)
    else:
        img = np.zeros((H, W, 3), np.float32)
    if kind == "plate":
        img = E.grade(img, t)
        img = E.glow(img, 0.42 if p[0] != "title" else 0.55)
        img = E.vignette(img)
    elif kind == "spec":
        img = E.glow(img, 0.30)
    for h in HITS:
        dt = t - h
        if 0 <= dt < 0.25:
            k = 1 - dt / 0.25
            img = E.chroma(img, int(round((12 if h in BIG_HITS else 7) * k)))
            img = img + ((0.26 if h in BIG_HITS else 0.14) * k * k)
    # a two-frame flash between the pathogen cards
    if kind == "spec" and lt < 2.0 / FPS and p > 0:
        img = img * 0.4 + 0.5
    # the dead walk: the first frames of the zombie act flash sick green
    if kind == "plate" and p[0] == "rise" and lt < 0.3:
        img = img + np.array([0.10, 0.22, 0.02], np.float32) * (1 - lt / 0.3) ** 2
    if kind == "tape" and lt < 0.07 and a > 1.0:
        img = E.static_burst(img, 0.55 * (1 - lt / 0.07), fi)
    if kind == "tape" and a < 1.0 and lt < 0.10:
        img = E.static_burst(img, 0.7 * (1 - lt / 0.10), fi)
    if kind == "plate" and lt < 0.06 and a in (4.05,):
        img = E.static_burst(img, 0.5 * (1 - lt / 0.06), fi)
    for (c0, c1, text, style) in CAPTIONS:
        if c0 <= t < c1:
            layer, gl = caption_layer(text, style, t - c0, c1 - c0)
            img = img + gl[..., :3] * gl[..., 3:4] * 0.35
            img = E.over(img, layer)
    img = E.grain(img, 0.016 if kind not in ("tape", "vcr") else 0.0)
    u8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    (sx, sy), ss = shake_at(t)
    u8 = E.lens(u8, (sx, sy), ss, 0.0016 if kind == "plate" else 0.0).copy()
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
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = args[0] if args else os.path.join(SRC, "SlopInc_Trailer_v3.mp4")
    if "--stills" in sys.argv:
        # review: a frame every half second into art_src/trailer/review3/
        rd = os.path.join(SRC, "review3")
        os.makedirs(rd, exist_ok=True)
        for k in range(int(DUR * 2)):
            Image.fromarray(frame(int((k * 0.5 + 0.25) * FPS))).resize((640, 360)).save(os.path.join(rd, "s%03d.png" % k))
        print("stills in", rd)
        return
    wav = mix()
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
        if fi % 150 == 0:
            print(f"frame {fi}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    print("wrote", out)


if __name__ == "__main__":
    main()
