"""Paint the textures for the real-history tapes (hi_*): skylines, star maps, an eclipse corona, crowd sheets for the
stadium stands, screens and slides (made-up text only), container sides, temple stone, flags.

Run:  python tools/tapes/make_textures_hist.py [out_dir]
Same rules as make_textures.py: everything generated, small and crunchy (the tapes are 320x240 through a VHS pass).
No logos, no real names: every caption is plain descriptive text. Seeded, so re-running gives the same files.
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

_ARGS = [a for a in sys.argv[1:] if not a.startswith("--only")]
ONLY = next((a.split("=", 1)[1].split(",") for a in sys.argv[1:] if a.startswith("--only=")), None)
OUT = _ARGS[0] if _ARGS else "art_src/tapes/tex"
os.makedirs(OUT, exist_ok=True)
FONTS = "C:/Windows/Fonts/"


def font(name, size):
    for n in name.split("|"):
        p = os.path.join(FONTS, n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def save(name, img):
    if ONLY and name not in ONLY:
        return
    if isinstance(img, np.ndarray):
        mode = "RGBA" if img.ndim == 3 and img.shape[2] == 4 else "RGB"
        img = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), mode)
    img.save(os.path.join(OUT, name))
    print(name, img.size)


def noise(rng, w, h, scale=1.0, octaves=3):
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gw, gh = max(2, int(4 * scale * 2 ** o)), max(2, int(4 * scale * 2 ** o))
        g = rng.random((gh, gw)).astype(np.float32)
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += amp * np.asarray(img, np.float32) / 255.0
        tot += amp
        amp *= 0.5
    return acc / tot


# ---------------------------------------------------------------------------------------------- night city
def windows(name, w=256, h=256, cols=16, rows=24, lit=0.32, seed=1, warm=True):
    """Office-tower facade at night: dark curtain wall, a grid of windows, some lit (warm or cool), floors in bands."""
    rng = random.Random(seed)
    a = np.zeros((h, w, 3), np.float32)
    a[...] = (8, 9, 12)
    cw, rh = w / cols, h / rows
    for r in range(rows):
        band = rng.random() < 0.15
        for c in range(cols):
            on = rng.random() < (lit * (2.2 if band else 1.0))
            if not on:
                col = (16, 18, 24)
            else:
                k = rng.uniform(0.6, 1.0)
                col = (255 * k, 205 * k, 130 * k) if (warm and rng.random() < 0.7) else (190 * k, 215 * k, 255 * k)
            x0, y0 = int(c * cw + 1), int(r * rh + 1)
            a[y0:int(y0 + rh - 2), x0:int(x0 + cw - 2)] = col
    save(name, a)


# ---------------------------------------------------------------------------------------------- star map
def stars(name, w=4096, h=2048, n=9000, seed=3, milky=0.0):
    """Equirectangular star field (most stars faint, a few bright with a soft core), optional milky band."""
    rng = np.random.default_rng(seed)
    a = np.zeros((h, w), np.float32)
    # uniform on the sphere: v = acos(1 - 2u)
    lon = rng.uniform(0, w, n)
    lat = np.arccos(1 - 2 * rng.random(n)) / math.pi * h
    mag = rng.random(n) ** 3.5
    for x, y, m in zip(lon, lat, mag):
        xi, yi = int(x) % w, min(h - 1, int(y))
        b = 0.12 + 0.88 * m
        a[yi, xi] += b
        if m > 0.35:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a[min(h - 1, max(0, yi + dy)), (xi + dx) % w] += b * 0.45
        if m > 0.75:
            for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1), (2, 0), (-2, 0), (0, 2), (0, -2)):
                a[min(h - 1, max(0, yi + dy)), (xi + dx) % w] += b * 0.2
    if milky > 0:
        nz = noise(rng, w, h, 3.0, 5)
        yy = np.linspace(0, 1, h)[:, None]
        xx = np.linspace(0, 1, w)[None, :]
        band = np.exp(-((yy - 0.5 - 0.25 * np.sin(xx * 2 * math.pi + 1.0)) / 0.07) ** 2)
        a += band * nz * milky
    tint = np.stack([a, a * 0.97, a * 1.05], -1)
    save(name, np.clip(tint * 255, 0, 255))


def corona(name, size=512, seed=5):
    """Eclipse corona around a black disk: soft radial glow with long streamers, RGBA (alpha = brightness)."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = size / 2
    dx, dy = (xx - c) / c, (yy - c) / c
    r = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    rd = 0.2   # moon radius in texture units (the disk itself is a separate black object)
    streak = np.zeros_like(r)
    for k in range(26):
        a0 = rng.uniform(-math.pi, math.pi)
        wdt = rng.uniform(0.03, 0.12)
        ln = rng.uniform(0.35, 1.0)
        d = np.angle(np.exp(1j * (ang - a0)))
        streak += np.exp(-(d / wdt) ** 2) * np.exp(-(r - rd) / (0.25 * ln)) * rng.uniform(0.3, 1.0)
    # equatorial wings (solar minimum shape)
    for a0 in (0.15, math.pi + 0.15):
        d = np.angle(np.exp(1j * (ang - a0)))
        streak += np.exp(-(d / 0.35) ** 2) * np.exp(-(r - rd) / 0.45) * 0.8
    glow = np.exp(-(r - rd) / 0.06) * 1.6 + np.exp(-(r - rd) / 0.18) * 0.6
    v = (glow + streak * 0.7) * (r > rd * 0.98)
    v = np.clip(v, 0, 1.5) / 1.5
    rgb = np.stack([v * 255, v * 248, v * 240], -1)
    alpha = np.clip(v * 1.3, 0, 1) * 255
    save(name, np.concatenate([rgb, alpha[..., None]], -1))


# ---------------------------------------------------------------------------------------------- crowds
def crowd_sheet(name, w=512, h=256, rows=12, seed=7, palette=None, frames=1, density=1.0, phone=0.0, night=False,
                flags=0.0):
    """Stadium stands from a distance: rows of heads and shoulders (shirts from a palette) on dark seats, alpha where
    the stand shows through. frames > 1 = a horizontal strip of variants (people bob, arms go up) for flicker."""
    rng = random.Random(seed)
    pal = palette or [(200, 30, 30), (30, 120, 50), (235, 235, 230), (25, 25, 30), (30, 60, 140), (210, 180, 40)]
    skins = [(200, 150, 110), (150, 100, 70), (95, 62, 40), (225, 180, 150)]
    out = Image.new("RGB", (w * frames, h), (20, 20, 24) if not night else (6, 6, 8))
    rh = h / rows
    people = []
    for r in range(rows):
        y = (r + 0.85) * rh
        x = rng.uniform(0, 3)
        while x < w:
            if rng.random() < density:
                people.append((x, y, rng.choice(pal), rng.choice(skins), rng.random(), rng.random() < phone, rng.random()))
            x += rng.uniform(3.0, 4.6) * (h / rows / 6)
    for fr in range(frames):
        d = ImageDraw.Draw(out)
        for (x, y, shirt, skin, ph, ph_on, arm) in people:
            bob = math.sin(fr * 2.1 + ph * 6.28) * rh * 0.12
            sx = x + fr * w
            sw, shh = rh * 0.42, rh * 0.5
            yy = y + bob
            d.rectangle([sx - sw / 2, yy - shh, sx + sw / 2, yy], fill=shirt)
            hr = rh * 0.16
            d.ellipse([sx - hr, yy - shh - hr * 2.1, sx + hr, yy - shh + hr * 0.1], fill=skin)
            if arm > 0.75 and ((fr + int(ph * 4)) % 3 != 0):
                d.rectangle([sx + sw / 2 - 1, yy - shh - rh * 0.55, sx + sw / 2 + 1, yy - shh], fill=shirt)
            if ph_on:
                d.rectangle([sx + sw / 2, yy - shh - rh * 0.5, sx + sw / 2 + 1.5, yy - shh - rh * 0.3], fill=(255, 255, 255))
            if flags and arm < flags:
                fc = rng.choice([(0, 104, 71), (255, 255, 255), (206, 17, 38)])
                d.rectangle([sx, yy - shh - rh * 0.9, sx + rh * 0.5, yy - shh - rh * 0.55], fill=fc)
    save(name, out)


# ---------------------------------------------------------------------------------------------- screens and slides
def slide_blackhole(name, w=512, h=192):
    """Two cells (cut by a material switch): a title slide, then the first black-hole picture: a blurry orange ring,
    brighter at the bottom, on black, with a plain caption."""
    out = Image.new("RGB", (w, h), (0, 0, 0))
    cw = w // 2
    # cell 1: dark blue title slide
    a = Image.new("RGB", (cw, h), (8, 14, 40))
    d = ImageDraw.Draw(a)
    f1 = font("arialbd.ttf|arial.ttf", 18)
    f2 = font("arial.ttf", 11)
    d.text((cw / 2, 62), "FIRST IMAGE", font=f1, fill=(235, 235, 240), anchor="mm")
    d.text((cw / 2, 86), "OF A BLACK HOLE", font=f1, fill=(235, 235, 240), anchor="mm")
    d.line([(cw * 0.25, 104), (cw * 0.75, 104)], fill=(200, 140, 60), width=2)
    d.text((cw / 2, 122), "A PLANET-SIZED TELESCOPE", font=f2, fill=(170, 180, 210), anchor="mm")
    d.text((cw / 2, 138), "10 APRIL 2019", font=f2, fill=(170, 180, 210), anchor="mm")
    out.paste(a, (0, 0))
    # cell 2: the ring
    yy, xx = np.mgrid[0:h, 0:cw].astype(np.float32)
    cx, cy = cw / 2, h * 0.46
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (h * 0.25)
    ang = np.arctan2(yy - cy, xx - cx)
    ring = np.exp(-((r - 1.0) / 0.28) ** 2)
    bright = 0.55 + 0.45 * np.clip(np.sin(ang + 0.2), 0, 1) ** 1.2 + 0.1 * np.cos(3 * ang)
    v = np.clip(ring * bright, 0, 1)
    img = np.stack([v * 255, v ** 1.6 * 150, v ** 3 * 40], -1)
    ri = Image.fromarray(img.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))
    d2 = ImageDraw.Draw(ri)
    d2.text((cw / 2, h - 16), "M87 - 55 MILLION LIGHT YEARS", font=f2, fill=(200, 200, 210), anchor="mm")
    out.paste(ri, (cw, 0))
    save(name, out)


def pitch(name, w=1024, h=680):
    """Football pitch seen from the stands: mown stripes and white lines (105 x 68 m)."""
    a = np.zeros((h, w, 3), np.float32)
    rng = np.random.default_rng(21)
    stripe = ((np.arange(w) // (w // 18)) % 2)[None, :].astype(np.float32)
    g = np.array([52, 118, 44], np.float32)
    a[...] = g * (0.9 + 0.12 * stripe[..., None])
    a *= (0.94 + 0.08 * noise(rng, w, h, 2.0, 3))[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    s = w / 105.0
    L = (230, 235, 228)
    lw = max(2, int(s * 0.18))
    m = int(s * 1.0)
    d.rectangle([m, m, w - m, h - m], outline=L, width=lw)
    d.line([(w / 2, m), (w / 2, h - m)], fill=L, width=lw)
    r = 9.15 * s
    d.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], outline=L, width=lw)
    d.ellipse([w / 2 - 4, h / 2 - 4, w / 2 + 4, h / 2 + 4], fill=L)
    for side in (0, 1):
        x0 = m if side == 0 else w - m
        sg = 1 if side == 0 else -1
        bw, bh = 16.5 * s, 40.3 * s
        xa, xb = sorted([x0, x0 + sg * bw])
        d.rectangle([xa, h / 2 - bh / 2, xb, h / 2 + bh / 2], outline=L, width=lw)
        sw_, sh_ = 5.5 * s, 18.3 * s
        xa, xb = sorted([x0, x0 + sg * sw_])
        d.rectangle([xa, h / 2 - sh_ / 2, xb, h / 2 + sh_ / 2], outline=L, width=lw)
    save(name, img)


def field_show(name, w=1024, h=680, seed=31):
    """Opening-ceremony floor at night: dark floor, a huge glowing ring stage and rows of performers carrying lights."""
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (10, 12, 22))
    d = ImageDraw.Draw(img)
    cx, cy = w / 2, h / 2
    for k, (r, col) in enumerate(((300, (40, 90, 200)), (250, (230, 230, 240)), (200, (200, 40, 60)), (150, (240, 200, 60)),
                                  (100, (230, 230, 240)))):
        d.ellipse([cx - r, cy - r * 0.95, cx + r, cy + r * 0.95], outline=col, width=10)
    for i in range(1400):
        ang = rng.uniform(0, 2 * math.pi)
        rr = rng.choice([275, 225, 175, 125]) + rng.uniform(-8, 8)
        x, y = cx + rr * math.cos(ang), cy + rr * 0.95 * math.sin(ang)
        c = rng.choice([(255, 255, 255), (255, 210, 120), (120, 180, 255), (255, 90, 90)])
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=c)
    for i in range(500):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        if (x - cx) ** 2 + (y - cy) ** 2 > 320 ** 2:
            d.point((x, y), fill=(200, 200, 220))
    save(name, img)


def scoreboard(name, w=512, h=160):
    """Stadium screen: amber LED score line on black (plain abbreviations, no crests or sponsor marks)."""
    img = Image.new("RGB", (w, h), (6, 6, 8))
    d = ImageDraw.Draw(img)
    f1 = font("arialbd.ttf|arial.ttf", 56)
    f2 = font("arialbd.ttf|arial.ttf", 30)
    d.text((w / 2, 58), "MEX  0 - 0  RSA", font=f1, fill=(255, 190, 60), anchor="mm")
    d.text((w / 2, 122), "00:00", font=f2, fill=(240, 240, 240), anchor="mm")
    a = np.asarray(img, np.float32)
    a[::3, :, :] *= 0.55          # LED rows
    a[:, ::3, :] *= 0.7
    save(name, a)


def glyph_stone(name, w=512, h=512, seed=41):
    """Temple sandstone with incised registers of pseudo-glyphs (made-up shapes, not a real inscription)."""
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    base = np.array([196, 160, 112], np.float32)
    a = base * (0.82 + 0.3 * noise(nrng, w, h, 3.0, 4))[..., None]
    for k in range(9):          # horizontal block joints
        y = int((k + 1) * h / 9 + rng.uniform(-3, 3))
        a[y:y + 2] *= 0.72
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    dark, lite = (92, 66, 40), (226, 196, 150)
    col_w = w / 6
    for c in range(6):
        x0 = c * col_w
        d.line([(x0 + 2, 0), (x0 + 2, h)], fill=dark, width=2)
        y = rng.uniform(4, 20)
        while y < h - 20:
            cx = x0 + col_w / 2 + rng.uniform(-6, 6)
            kind = rng.randrange(7)
            sz = rng.uniform(9, 16)
            box_ = [cx - sz, y, cx + sz, y + sz * 1.6]
            if kind == 0:
                d.ellipse(box_, outline=dark, width=3)
            elif kind == 1:
                d.line([(cx, y), (cx, y + sz * 1.6)], fill=dark, width=3)
                d.line([(cx - sz, y + sz * 0.5), (cx + sz, y + sz * 0.5)], fill=dark, width=3)
            elif kind == 2:     # bird-ish: body + beak + legs
                d.ellipse([cx - sz * 0.7, y + sz * 0.3, cx + sz * 0.5, y + sz * 1.1], fill=dark)
                d.polygon([(cx + sz * 0.5, y + sz * 0.5), (cx + sz, y + sz * 0.7), (cx + sz * 0.5, y + sz * 0.8)], fill=dark)
                d.line([(cx - sz * 0.1, y + sz * 1.1), (cx - sz * 0.2, y + sz * 1.6)], fill=dark, width=2)
            elif kind == 3:
                d.polygon([(cx - sz, y + sz * 1.6), (cx, y), (cx + sz, y + sz * 1.6)], outline=dark, width=3)
            elif kind == 4:     # zigzag water line
                pts = [(cx - sz + i * sz / 3, y + sz * (0.6 if i % 2 else 1.0)) for i in range(7)]
                d.line(pts, fill=dark, width=3)
            elif kind == 5:
                d.rectangle(box_, outline=dark, width=3)
                d.line([(cx - sz, y + sz * 0.8), (cx + sz, y + sz * 0.8)], fill=dark, width=2)
            else:               # seated figure-ish
                d.ellipse([cx - sz * 0.3, y, cx + sz * 0.3, y + sz * 0.6], fill=dark)
                d.polygon([(cx - sz * 0.5, y + sz * 0.6), (cx + sz * 0.4, y + sz * 0.6), (cx + sz * 0.7, y + sz * 1.6),
                           (cx - sz * 0.6, y + sz * 1.6)], fill=dark)
            d.line([(box_[0], box_[3] + 2), (box_[2], box_[3] + 2)], fill=lite, width=1)
            y += sz * 1.6 + rng.uniform(6, 12)
    save(name, img)


def containers(name, w=512, h=512, cols=4, rows=19, seed=51, end=False):
    """Stacked shipping containers (side or end view): plain painted boxes, corrugated, no owner marks."""
    rng = random.Random(seed)
    pal = [(150, 40, 30), (40, 70, 120), (60, 110, 70), (190, 120, 40), (120, 120, 118), (180, 60, 40), (30, 90, 110),
           (210, 200, 180), (90, 50, 40), (160, 150, 60)]
    if end:
        cols = 20
    img = Image.new("RGB", (w, h), (20, 20, 22))
    d = ImageDraw.Draw(img)
    cw, rh = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            col = rng.choice(pal)
            k = rng.uniform(0.8, 1.1)
            col = tuple(int(x * k) for x in col)
            x0, y0 = c * cw + 1, r * rh + 1
            d.rectangle([x0, y0, x0 + cw - 2, y0 + rh - 2], fill=col)
            step = 3 if not end else 2
            for x in range(int(x0) + 2, int(x0 + cw - 2), step):
                d.line([(x, y0 + 1), (x, y0 + rh - 3)], fill=tuple(int(v * 0.8) for v in col))
            if end:
                d.line([(x0 + cw / 2, y0), (x0 + cw / 2, y0 + rh - 2)], fill=(20, 20, 20))
    save(name, img)


def console_screens(name, w=512, h=128, seed=61):
    """Four mission-control monitors: dark blue, plots and columns of made-up telemetry."""
    rng = random.Random(seed)
    img = Image.new("RGB", (w, h), (4, 6, 10))
    d = ImageDraw.Draw(img)
    f = font("consola.ttf|cour.ttf", 9)
    for k in range(4):
        x0 = k * 128
        d.rectangle([x0 + 3, 3, x0 + 124, 124], fill=(10, 22, 48))
        if k % 2 == 0:
            for j in range(11):
                d.text((x0 + 8, 8 + j * 10), f"{rng.choice(['ALT', 'VEL', 'ATT', 'PWR', 'TMP', 'RNG'])} "
                       f"{rng.uniform(0, 999):6.1f}", font=f, fill=rng.choice([(120, 230, 140), (240, 200, 90)]))
        else:
            pts = []
            v = 90.0
            for x in range(0, 112, 3):
                v = max(16, v - rng.uniform(0, 4))
                pts.append((x0 + 8 + x, v + rng.uniform(-2, 2)))
            d.line([(x0 + 8, 112), (x0 + 120, 112)], fill=(80, 100, 140))
            d.line([(x0 + 8, 16), (x0 + 8, 112)], fill=(80, 100, 140))
            d.line(pts, fill=(240, 120, 80), width=2)
    save(name, img)


def big_screen(name, w=768, h=192, seed=71):
    """Mission-control wall screen, three cells cut by a material switch: descent telemetry, TOUCHDOWN CONFIRMED, then
    the first grainy black-and-white hazard-camera picture (fisheye ground, a wheel, dust)."""
    out = Image.new("RGB", (w, h), (0, 0, 0))
    cw = w // 3
    # the text cells are drawn at the wall screen's own 8:3 shape and squeezed into their 1:1-ish cell, so on the wall
    # the letters come out in proportion - big and bold enough to read at 320x240 across the room
    DW = int(h * 8 / 3)

    def fit(d, text, name, max_w, max_h, stroke):
        size = max_h
        while size > 8:
            f = font(name, size)
            x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
            if x1 - x0 <= max_w and y1 - y0 <= max_h:
                return f
            size -= 2
        return font(name, 8)

    def cell(bg, lines):
        c = Image.new("RGB", (DW, h), bg)
        d = ImageDraw.Draw(c)
        d.rectangle((0, 0, DW - 1, 9), fill=tuple(min(255, v * 3 + 20) for v in bg))
        for text, cy, mh, col, fname, stroke in lines:
            f = fit(d, text, fname, DW - 40, mh, stroke)
            d.text((DW / 2, cy), text, font=f, fill=col, anchor="mm", stroke_width=stroke, stroke_fill=col)
        return c.resize((cw, h), Image.LANCZOS)
    out.paste(cell((6, 12, 34), [("DESCENT", h * 0.36, int(h * 0.42), (245, 245, 250), "arialbd.ttf|arial.ttf", 3),
                                 ("ALT 20 M   0.75 M/S", h * 0.78, int(h * 0.2), (130, 240, 150), "consolab.ttf|consola.ttf", 1)]),
              (0, 0))
    out.paste(cell((8, 26, 70), [("TOUCHDOWN", h * 0.37, int(h * 0.4), (250, 250, 255), "arialbd.ttf|arial.ttf", 3),
                                 ("CONFIRMED", h * 0.76, int(h * 0.3), (140, 250, 160), "arialbd.ttf|arial.ttf", 2)]),
              (cw, 0))
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:cw].astype(np.float32)
    g = 0.42 + 0.25 * noise(rng, cw, h, 3.0, 4) + 0.18 * (yy / h)
    for _ in range(40):          # rocks with shadows
        rx, ry, rr = rng.uniform(0, cw), rng.uniform(h * 0.35, h), rng.uniform(1.5, 7)
        m = ((xx - rx) ** 2 + ((yy - ry) * 1.6) ** 2) < rr ** 2
        g[m] = 0.62
        ms = ((xx - rx - rr * 0.6) ** 2 + ((yy - ry - rr * 0.5) * 1.6) ** 2) < rr ** 2
        g[ms & ~m] *= 0.5
    sky = yy < h * 0.3
    g = np.where(sky, 0.7 + 0.05 * rng.random(g.shape).astype(np.float32), g)     # hazy sky band
    wheel = ((xx - cw * 0.12) ** 2 + (yy - h * 0.92) ** 2) < (h * 0.3) ** 2
    g[wheel] = 0.15
    r = np.sqrt((xx - cw / 2) ** 2 + (yy - h / 2) ** 2) / (cw * 0.62)
    g *= np.clip(1.25 - r ** 2, 0, 1)                    # fisheye vignette
    g += rng.standard_normal(g.shape).astype(np.float32) * 0.06
    c = Image.fromarray(np.clip(np.stack([g, g, g], -1) * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    out.paste(c, (2 * cw, 0))
    save(name, out)


def backdrop_press(name, w=512, h=256, seed=81):
    """Press-conference backdrop: deep blue with a faint star field and a plain caption."""
    rng = random.Random(seed)
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    a = np.zeros((h, w, 3), np.float32)
    a[..., 0], a[..., 1], a[..., 2] = 8 + 10 * yy, 14 + 14 * yy, 40 + 30 * yy
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    for _ in range(260):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        v = rng.randint(90, 200)
        d.point((x, y), fill=(v, v, v + 20))
    f1 = font("arialbd.ttf|arial.ttf", 22)
    d.text((w / 2, h - 34), "PRESS BRIEFING", font=f1, fill=(220, 225, 240), anchor="mm")
    save(name, img)


# ---------------------------------------------------------------------------------------------- temple stone (v2)
def _sandstone(nrng, w, h, base=(214, 178, 128), var=0.07):
    """Smooth warm sandstone: broad soft mottling and a fine even grain (no streaks)."""
    a = np.array(base, np.float32) * (1.0 - var + 2 * var * noise(nrng, w, h, 1.2, 3))[..., None]
    a *= (0.97 + 0.06 * nrng.random((h, w)).astype(np.float32))[..., None]
    return a


def _glyph(d, rng, cx, y, sz, col, lite=None):
    """One made-up pseudo-glyph (sz = height in px) centred at cx, top at y; incised outline + a light lower lip."""
    k = rng.randrange(10)
    w2 = sz * 0.45
    lw = max(2, int(sz * 0.09))
    if k == 0:
        d.ellipse([cx - w2, y + sz * 0.15, cx + w2, y + sz * 0.85], outline=col, width=lw)
    elif k == 1:      # ankh-ish cross with a loop
        d.ellipse([cx - w2 * 0.45, y, cx + w2 * 0.45, y + sz * 0.35], outline=col, width=lw)
        d.line([(cx, y + sz * 0.35), (cx, y + sz)], fill=col, width=lw)
        d.line([(cx - w2, y + sz * 0.45), (cx + w2, y + sz * 0.45)], fill=col, width=lw)
    elif k == 2:      # bird
        d.ellipse([cx - w2 * 0.8, y + sz * 0.3, cx + w2 * 0.5, y + sz * 0.75], fill=col)
        d.ellipse([cx + w2 * 0.2, y + sz * 0.12, cx + w2 * 0.65, y + sz * 0.4], fill=col)
        d.line([(cx - w2 * 0.1, y + sz * 0.75), (cx - w2 * 0.2, y + sz)], fill=col, width=lw)
        d.line([(cx + w2 * 0.15, y + sz * 0.75), (cx + w2 * 0.2, y + sz)], fill=col, width=lw)
    elif k == 3:
        d.polygon([(cx - w2, y + sz), (cx, y + sz * 0.1), (cx + w2, y + sz)], outline=col, width=lw)
    elif k == 4:      # water zigzag
        pts = [(cx - w2 + i * w2 / 3, y + sz * (0.45 if i % 2 else 0.6)) for i in range(7)]
        d.line(pts, fill=col, width=lw)
    elif k == 5:      # house / block
        d.rectangle([cx - w2, y + sz * 0.3, cx + w2, y + sz], outline=col, width=lw)
    elif k == 6:      # seated figure
        d.ellipse([cx - w2 * 0.3, y, cx + w2 * 0.3, y + sz * 0.3], fill=col)
        d.polygon([(cx - w2 * 0.35, y + sz * 0.3), (cx + w2 * 0.3, y + sz * 0.3), (cx + w2 * 0.35, y + sz * 0.65),
                   (cx + w2 * 0.8, y + sz * 0.68), (cx + w2 * 0.8, y + sz), (cx - w2 * 0.5, y + sz)], fill=col)
    elif k == 7:      # reed leaf
        d.polygon([(cx - w2 * 0.2, y + sz), (cx, y), (cx + w2 * 0.35, y + sz * 0.4), (cx + w2 * 0.15, y + sz)], fill=col)
    elif k == 8:      # eye
        d.ellipse([cx - w2, y + sz * 0.3, cx + w2, y + sz * 0.62], outline=col, width=lw)
        d.ellipse([cx - w2 * 0.25, y + sz * 0.34, cx + w2 * 0.25, y + sz * 0.58], fill=col)
        d.line([(cx - w2 * 0.3, y + sz * 0.62), (cx - w2 * 0.6, y + sz * 0.9)], fill=col, width=lw)
    else:             # sun disc with a dot
        d.ellipse([cx - w2 * 0.7, y + sz * 0.2, cx + w2 * 0.7, y + sz * 0.8], outline=col, width=lw)
        d.ellipse([cx - w2 * 0.15, y + sz * 0.42, cx + w2 * 0.15, y + sz * 0.58], fill=col)
    if lite:
        d.line([(cx - w2, y + sz + lw), (cx + w2, y + sz + lw)], fill=lite, width=1)


def _rect(d, xy, **kw):
    x0, y0, x1, y1 = xy
    d.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], **kw)


def _figure(d, x, yb, h, col, lite, facing=1, seated=False, crown=True):
    """A made-up carved figure in Egyptian-relief manner (profile head, frontal shoulders, kilt), feet at yb."""
    s = facing
    hd = h * 0.12
    if seated:
        top = yb - h * 0.72
        d.ellipse([x - hd * 0.5, top, x + hd * 0.5, top + hd], fill=col)                      # head
        d.polygon([(x - h * 0.13, top + hd * 1.05), (x + h * 0.13, top + hd * 1.05), (x + h * 0.08, top + h * 0.42),
                   (x - h * 0.08, top + h * 0.42)], fill=col)                                  # torso
        _rect(d, [x - h * 0.1 - s * h * 0.02, top + h * 0.42, x + s * h * 0.2, top + h * 0.5], fill=col)   # lap
        _rect(d, [x + s * h * 0.12, top + h * 0.5, x + s * h * 0.19, yb], fill=col)     # shins
        _rect(d, [x - h * 0.18, top + h * 0.5, x - h * 0.13, yb], fill=col)              # chair leg
        _rect(d, [x - h * 0.2, top + h * 0.2, x - h * 0.15, top + h * 0.5], fill=col)    # chair back
        if crown:
            d.polygon([(x - hd * 0.3, top), (x + hd * 0.3, top), (x + hd * 0.15, top - hd * 1.3), (x - hd * 0.15, top - hd * 1.3)],
                      fill=col)
            d.ellipse([x - hd * 0.25, top - hd * 1.6, x + hd * 0.25, top - hd * 1.1], fill=col)
        d.line([(x + s * h * 0.06, top + h * 0.2), (x + s * h * 0.22, top + h * 0.3)], fill=col, width=max(2, int(h * 0.035)))
    else:
        top = yb - h
        d.ellipse([x - hd * 0.5, top, x + hd * 0.5, top + hd], fill=col)
        d.polygon([(x - h * 0.15, top + hd * 1.1), (x + h * 0.15, top + hd * 1.1), (x + h * 0.06, top + h * 0.5),
                   (x - h * 0.06, top + h * 0.5)], fill=col)                                    # torso, broad shoulders
        d.polygon([(x - h * 0.09, top + h * 0.48), (x + h * 0.11, top + h * 0.48), (x + h * 0.14, top + h * 0.66),
                   (x - h * 0.1, top + h * 0.66)], fill=col)                                    # kilt
        lw = max(2, int(h * 0.04))
        d.line([(x - h * 0.03, top + h * 0.66), (x - s * h * 0.07, yb)], fill=col, width=lw)  # back leg
        d.line([(x + h * 0.03, top + h * 0.66), (x + s * h * 0.12, yb)], fill=col, width=lw)  # striding leg
        d.line([(x + s * h * 0.12, top + h * 0.2), (x + s * h * 0.3, top + h * 0.3)], fill=col, width=lw)   # offering arm
        d.ellipse([x + s * h * 0.27, top + h * 0.22, x + s * h * 0.37, top + h * 0.34], fill=col)        # the jar
        d.line([(x - s * h * 0.12, top + h * 0.2), (x - s * h * 0.14, top + h * 0.48)], fill=col, width=lw)
        if crown:
            d.polygon([(x - hd * 0.45, top + hd * 0.2), (x + hd * 0.45, top + hd * 0.2), (x + hd * 0.25, top - hd * 1.0),
                       (x - hd * 0.25, top - hd * 1.0)], fill=col)
    # light lip along the lower right edges (sunk relief catching the light)
    d.line([(x - h * 0.15, yb + 2), (x + h * 0.3, yb + 2)], fill=lite, width=1)


def temple_column(name, w=1024, h=1280, seed=91):
    """Wrap for a papyrus column shaft (u = once round, v = 15 m up): sandstone drums, a foot of papyrus leaves, a
    register of carved offering scenes, then horizontal bands of made-up glyphs and cartouches, binding bands at the
    neck. Faint traces of old paint."""
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    a = _sandstone(nrng, w, h)
    ppm = h / 15.0                       # pixels per metre (vertical)
    Y = lambda z: int(h - z * ppm)
    z = 0.0
    while z < 15:                        # drum joints, faint
        z += rng.uniform(1.6, 2.3)
        yy = Y(z)
        if 0 < yy < h - 2:
            a[yy:yy + 2] *= 0.86
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    dark, lite = (104, 74, 46, 255), (238, 214, 172, 200)
    blue, red = (70, 105, 125, 38), (160, 70, 45, 34)

    def band(z0, z1, lw=3):
        for zz in (z0, z1):
            d.line([(0, Y(zz)), (w, Y(zz))], fill=dark, width=lw)
            d.line([(0, Y(zz) + lw), (w, Y(zz) + lw)], fill=lite, width=1)
    # foot: tall papyrus leaves
    n = 16
    for i in range(n):
        x0 = i * w / n
        pts = [(x0 + 4, Y(0.15)), (x0 + w / n / 2, Y(1.45)), (x0 + w / n - 4, Y(0.15))]
        d.polygon(pts, outline=dark, width=3)
        d.line([(x0 + w / n / 2, Y(0.2)), (x0 + w / n / 2, Y(1.3))], fill=dark, width=2)
        if i % 2:
            d.polygon(pts, fill=(80, 110, 90, 45))
    band(1.55, 1.7)
    # register of offering scenes (4 round), z 1.8 .. 4.6
    for p in range(4):
        cx = (p + 0.5) * w / 4
        pw = w / 4
        _figure(d, cx - pw * 0.27, Y(1.95), 2.2 * ppm, dark, lite, facing=1, crown=True)
        _figure(d, cx + pw * 0.27, Y(1.95), 2.5 * ppm, dark, lite, facing=-1, seated=True, crown=True)
        # an offering table between them
        d.rectangle([cx - 10, Y(1.95) - 0.9 * ppm, cx + 10, Y(1.95)], fill=dark)
        d.ellipse([cx - 22, Y(1.95) - 1.1 * ppm, cx + 22, Y(1.95) - 0.85 * ppm], fill=dark)
        # columns of glyphs between the scenes
        gx = p * w / 4
        for k in range(4):
            _glyph(d, rng, gx + (12 if p else 18), Y(4.4) + k * 0.62 * ppm, 0.5 * ppm, dark, lite)
        if rng.random() < 0.6:
            d.rectangle([cx - pw * 0.42, Y(4.5), cx + pw * 0.42, Y(1.95)], fill=blue if p % 2 else red)
    band(4.65, 4.8)
    # horizontal glyph bands z 4.9 .. 12.6 (a shade lighter than the scenes, so the shaft still reads as smooth stone)
    dark = (134, 100, 66, 255)
    z = 4.95
    row = 0
    while z + 0.85 < 12.6:
        x = rng.uniform(4, 30)
        while x < w - 30:
            if rng.random() < 0.08:          # a cartouche (rounded frame with glyphs, invented)
                cw = 3 * 0.55 * ppm
                d.rounded_rectangle([x, Y(z + 0.8), x + cw, Y(z + 0.06)], radius=int(0.3 * ppm), outline=dark, width=4)
                for q in range(3):
                    _glyph(d, rng, x + 0.3 * ppm + q * 0.5 * ppm, Y(z + 0.72), 0.55 * ppm, dark)
                x += cw + 18
            else:
                _glyph(d, rng, x + 0.3 * ppm, Y(z + 0.76), 0.6 * ppm, dark, lite)
                x += 0.62 * ppm + rng.uniform(0, 10)
        if row % 3 == 1:
            d.rectangle([0, Y(z + 0.84), w, Y(z + 0.02)], fill=blue)
        d.line([(0, Y(z + 0.88)), (w, Y(z + 0.88))], fill=dark, width=2)
        d.line([(0, Y(z + 0.88) + 2), (w, Y(z + 0.88) + 2)], fill=lite, width=1)
        z += 0.95
        row += 1
    band(12.7, 12.85)
    # a frieze of vertical stems under the binding bands
    for i in range(48):
        x = (i + 0.5) * w / 48
        d.line([(x, Y(12.9)), (x, Y(13.5))], fill=dark, width=3)
    for k in range(5):                                   # binding bands at the neck
        z0 = 13.6 + k * 0.24
        d.rectangle([0, Y(z0 + 0.16), w, Y(z0)], fill=(150, 112, 72, 120) if k % 2 == 0 else (90, 110, 120, 70))
        d.line([(0, Y(z0 + 0.16)), (w, Y(z0 + 0.16))], fill=dark, width=2)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    save(name, img)


def papyrus_capital(name, w=1024, h=256, seed=92):
    """Wrap for the open-papyrus capital (u = round, v = up the bell): a ring of sepal triangles at the neck, the
    flower's stems fanning up to a scalloped rim, faint green and red paint."""
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    a = _sandstone(nrng, w, h, base=(212, 176, 128))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    dark, lite = (104, 74, 46, 255), (238, 214, 172, 200)
    n = 16
    for i in range(n):           # sepals at the bottom
        x0 = i * w / n
        pts = [(x0 + 2, h - 2), (x0 + w / n / 2, int(h * 0.45)), (x0 + w / n - 2, h - 2)]
        d.polygon(pts, fill=(90, 120, 95, 60) if i % 2 else (165, 80, 55, 50), outline=dark, width=3)
    for i in range(64):          # stems fanning up
        x = (i + 0.5) * w / 64
        d.line([(x, int(h * 0.45)), (x, 6)], fill=dark, width=2)
        d.line([(x + 2, int(h * 0.45)), (x + 2, 6)], fill=lite, width=1)
    for i in range(32):          # small flower heads at the rim
        x = (i + 0.5) * w / 32
        d.polygon([(x - 12, 18), (x, 2), (x + 12, 18)], outline=dark, width=2)
    d.line([(0, 2), (w, 2)], fill=dark, width=3)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    save(name, img)


def temple_band(name, w=1024, h=256, seed=93):
    """Architrave / wall face, 8 m x 2 m per tile: sandstone blocks (vertical joints), a fillet top and bottom and one
    long band of made-up glyphs between."""
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    a = _sandstone(nrng, w, h, base=(208, 172, 124))
    for x in (0, w // 2):        # block joints (two blocks per tile)
        a[:, x:x + 2] *= 0.8
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    dark, lite = (104, 74, 46, 255), (238, 214, 172, 200)
    for yy in (int(h * 0.12), int(h * 0.88)):
        d.line([(0, yy), (w, yy)], fill=dark, width=3)
        d.line([(0, yy + 3), (w, yy + 3)], fill=lite, width=1)
    x = 10
    sz = h * 0.5
    while x < w - sz * 0.6:
        _glyph(d, rng, x + sz * 0.5, int(h * 0.24), sz, dark, lite)
        x += sz * 0.95 + rng.uniform(0, 8)
    img = img.filter(ImageFilter.GaussianBlur(0.5))
    save(name, img)


def draft_marks(name, w=128, h=1024):
    """Ship's draft marks for the stem, RGBA: white metre numbers (2M .. 22M) with tick bars on a clear ground,
    bottom of the image = keel."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font("arialbd.ttf|arial.ttf", 30)
    ppm = h / 24.0
    for m in range(2, 23, 2):
        y = h - m * ppm
        d.text((8, y - 30), f"{m}M", fill=(240, 240, 236, 255), font=f)
        for k in range(1, 5):
            yy = y + k * ppm * 0.4
            d.rectangle([10, yy - 3, 34, yy + 3], fill=(240, 240, 236, 255))
    save(name, img)


# ---------------------------------------------------------------------------------------------- run
if __name__ == "__main__":
    windows("hi_windows.png", seed=1)
    windows("hi_windows2.png", seed=2, lit=0.22, cols=12, rows=30, warm=False)
    stars("hi_stars.png", seed=3)
    stars("hi_stars_milky.png", seed=4, n=14000, milky=0.25)
    corona("hi_corona.png")
    slide_blackhole("hi_slide_bh.png")
    crowd_sheet("hi_crowd_mex.png", frames=4, seed=11, palette=[(0, 110, 60), (0, 90, 50), (235, 235, 232), (200, 30, 40),
                                                                (20, 20, 24), (0, 120, 70), (250, 250, 250)], flags=0.12)
    pitch("hi_pitch.png")
    scoreboard("hi_score.png")
    glyph_stone("hi_glyphs.png")
    containers("hi_cont_side.png")
    containers("hi_cont_end.png", seed=52, end=True)
    console_screens("hi_console.png")
    big_screen("hi_mc_big.png")
    backdrop_press("hi_backdrop.png")
    field_show("hi_field_show.png")
    crowd_sheet("hi_crowd_night.png", frames=4, seed=12, night=True, phone=0.18,
                palette=[(60, 60, 70), (90, 30, 30), (30, 40, 80), (120, 120, 125), (40, 40, 44), (140, 110, 40)])
    temple_column("hi_col_band.png")
    papyrus_capital("hi_cap_papyrus.png")
    temple_band("hi_arch_band.png")
    draft_marks("hi_draft.png")
