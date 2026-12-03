"""Paint the textures for the event tapes (1997 camcorder): news and plague events.

Run:  python tools/tapes/make_textures_ev.py [out_dir]
Same rules as make_textures.py / make_textures_tx.py: everything generated, small and crunchy (the tapes are 320x240
through a VHS pass), and every name, sign and channel is made up. All files are prefixed "evs_" so nothing collides with
the symptom / Transmission / 1919 texture sets.
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "art_src/tapes/tex"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1997)
R = random.Random(1997)
FONTS = "C:/Windows/Fonts/"


def font(name, size):
    for n in name.split("|"):
        p = os.path.join(FONTS, n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def noise(w, h, scale=1.0, octaves=3):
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


def save(name, arr):
    if isinstance(arr, np.ndarray):
        mode = "RGBA" if arr.ndim == 3 and arr.shape[2] == 4 else None
        arr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode)
    arr.save(os.path.join(OUT, name))


def grime(img, amt=0.12, scale=1.5):
    a = np.asarray(img.convert("RGB"), np.float32)
    h, w = a.shape[:2]
    a *= (1.0 - amt + amt * noise(w, h, scale, 2))[..., None]
    return a


def ctext(d, w, y, txt, f, fill, x0=0):
    tw = d.textlength(txt, font=f)
    d.text((x0 + (w - tw) / 2, y), txt, font=f, fill=fill)


def biohazard(d, cx, cy, r, col, bg):
    """A simple three-lobed hazard mark (drawn, not traced from any emblem)."""
    for k in range(3):
        a = math.radians(90 + k * 120)
        x, y = cx + math.cos(a) * r * 0.45, cy - math.sin(a) * r * 0.45
        d.ellipse([x - r * 0.5, y - r * 0.5, x + r * 0.5, y + r * 0.5], fill=col)
        x2, y2 = cx + math.cos(a) * r * 0.62, cy - math.sin(a) * r * 0.62
        d.ellipse([x2 - r * 0.32, y2 - r * 0.32, x2 + r * 0.32, y2 + r * 0.32], fill=bg)
    d.ellipse([cx - r * 0.28, cy - r * 0.28, cx + r * 0.28, cy + r * 0.28], fill=bg)
    d.ellipse([cx - r * 0.14, cy - r * 0.14, cx + r * 0.14, cy + r * 0.14], fill=col)


# ============================================================================== 1. ARRIVALS (baggage reclaim, daytime)
def terrazzo(name, size=128):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (176, 170, 158)
    a *= (0.92 + 0.12 * noise(size, size, 1.2, 3))[..., None]
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    for _ in range(900):
        x, y = R.randrange(size), R.randrange(size)
        c = R.choice([(90, 86, 80), (210, 205, 195), (120, 100, 80), (60, 60, 64), (150, 140, 120)])
        s = R.choice([0, 0, 1])
        d.rectangle([x, y, x + s, y + s], fill=c)
    # brass divider strips every metre-ish
    d.line([0, 0, size, 0], fill=(150, 130, 80), width=1)
    d.line([0, 0, 0, size], fill=(150, 130, 80), width=1)
    save(name, img)


def belt(name, w=64, h=64):
    """Rubber slat conveyor (the slats run across the belt; the material scrolls along it)."""
    a = np.zeros((h, w, 3), np.float32)
    a[:] = (34, 34, 36)
    for x in range(0, w, 8):
        a[:, x:x + 1] = (14, 14, 15)
        a[:, x + 1:x + 2] = (58, 58, 60)
    a *= (0.85 + 0.25 * noise(w, h, 2.0, 2))[..., None]
    save(name, a)


def sign_reclaim(name, w=384, h=64):
    img = Image.new("RGB", (w, h), (24, 26, 30))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=(250, 200, 0), width=2)
    # suitcase pictogram
    d.rounded_rectangle([12, 18, 50, 50], radius=4, fill=(250, 200, 0))
    d.rectangle([24, 10, 38, 18], outline=(250, 200, 0), width=3)
    f = font("arialbd.ttf", 30)
    d.text((62, 13), "BAGGAGE RECLAIM", font=f, fill=(250, 200, 0))
    d.polygon([(w - 26, 20), (w - 10, 32), (w - 26, 44)], fill=(250, 200, 0))
    save(name, img)


def sign_belt(name, w=96, h=96):
    img = Image.new("RGB", (w, h), (250, 200, 0))
    d = ImageDraw.Draw(img)
    ctext(d, w, 4, "BELT", font("arialbd.ttf", 24), (20, 20, 20))
    ctext(d, w, 26, "3", font("arialbd.ttf", 64), (20, 20, 20))
    save(name, img)


def arrivals_board(name, w=256, h=192):
    img = Image.new("RGB", (w, h), (6, 10, 40))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 26], fill=(240, 240, 240))
    d.text((8, 2), "ARRIVALS", font=font("arialbd.ttf", 21), fill=(10, 20, 60))
    d.text((176, 4), "13:05", font=font("arialbd.ttf", 18), fill=(10, 20, 60))
    f = font("arialbd.ttf", 15)
    rows = [("NA 214", "OSAKA", "LANDED", 3), ("KR 330", "CAIRO", "LANDED", 3), ("SX 077", "QUITO", "LANDED", 5),
            ("TA 101", "TORONTO", "13:40", 2), ("MV 512", "PERTH", "14:15", 4), ("OL 019", "OSLO", "DELAYED", 1),
            ("BH 220", "DELHI", "14:50", 6)]
    for i, (fl, frm, st, bt) in enumerate(rows):
        y = 32 + i * 22
        if i % 2 == 0:
            d.rectangle([0, y - 2, w, y + 18], fill=(14, 22, 66))
        d.text((6, y), fl, font=f, fill=(255, 255, 255))
        d.text((74, y), frm, font=f, fill=(255, 255, 255))
        col = (120, 255, 140) if st == "LANDED" else ((255, 120, 80) if st == "DELAYED" else (255, 220, 90))
        d.text((164, y), st, font=f, fill=col)
        d.text((238, y), str(bt), font=f, fill=(255, 255, 255))
    save(name, img)


def window_apron_day(name, w=384, h=160):
    """Bright overcast apron through the reclaim hall's glass wall: sky, a tail fin, tugs, the far terminal."""
    a = np.zeros((h, w, 3), np.float32)
    for y in range(h):
        t = y / h
        a[y] = np.array((206, 216, 228)) * (1 - t) + np.array((232, 232, 228)) * t
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    hz = int(h * 0.64)
    d.rectangle([0, hz, w, h], fill=(128, 128, 124))
    d.rectangle([0, hz - 18, w, hz], fill=(170, 172, 176))          # far terminal block
    for x in range(4, w, 14):
        d.rectangle([x, hz - 14, x + 8, hz - 6], fill=(110, 130, 150))
    d.polygon([(250, hz - 2), (262, hz - 60), (286, hz - 60), (300, hz - 2)], fill=(222, 222, 226))   # tail fin
    d.polygon([(262, hz - 58), (286, hz - 58), (282, hz - 40), (266, hz - 40)], fill=(40, 90, 170))
    d.rounded_rectangle([120, hz - 14, 330, hz + 4], radius=8, fill=(225, 226, 230))                 # fuselage
    d.rectangle([60, hz + 10, 84, hz + 22], fill=(230, 190, 30))                                     # baggage tug
    d.rectangle([90, hz + 12, 150, hz + 22], fill=(150, 150, 150))
    for x in range(0, w, 40):
        d.line([x, h - 6, x + 22, h - 6], fill=(240, 220, 120), width=2)
    a = np.asarray(img, np.float32) * (0.95 + 0.08 * noise(w, h, 1.0, 2))[..., None]
    save(name, a)


def poster_tourism(name, w=96, h=136):
    img = Image.new("RGB", (w, h), (30, 120, 170))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 70, w, h], fill=(40, 150, 120))
    d.ellipse([56, 14, 84, 42], fill=(255, 210, 80))
    d.polygon([(0, 80), (30, 40), (52, 72), (70, 50), (96, 82)], fill=(230, 236, 240))
    ctext(d, w, 92, "VISIT", font("arialbd.ttf", 14), (255, 255, 255))
    ctext(d, w, 108, "LAKE SOLVA", font("arialbd.ttf", 14), (255, 240, 120))
    save(name, grime(img, 0.1))


# ============================================================================== 2. THE NEWS (TV bulletin)
def _scan(img, k=0.82):
    a = np.asarray(img, np.float32)
    a[1::2] *= k
    return a


def tv_news(name, cw=256, ch=192):
    """Four TV pictures side by side (the set steps through the cells), drawn big and bold so they read on a small
    TV at 320x240: the OUTBREAK newsflash, the anchor over a NEW VIRUS banner, the spreading map, the anchor with
    STAY INDOORS. The disease is never named (players name it)."""
    cells = []

    def fit(d, txt, fname, w, hmax):
        """Largest font size of fname whose text fits in w px and hmax px tall."""
        for sz in range(hmax, 8, -1):
            f = font(fname, sz)
            if d.textlength(txt, font=f) <= w:
                return f
        return font(fname, 9)

    def logo(d, x, y):
        d.rectangle([x, y, x + 46, y + 22], fill=(255, 255, 255))
        d.text((x + 4, y + 2), "VNB", font=font("arialbd.ttf", 18), fill=(160, 10, 14))

    # cell 0: the newsflash sting, one huge word
    img = Image.new("RGB", (cw, ch), (176, 8, 12))
    d = ImageDraw.Draw(img)
    for k in range(0, cw + ch, 24):
        d.line([k, 0, k - ch, ch], fill=(200, 20, 24), width=9)
    d.rectangle([0, 18, cw, 62], fill=(250, 250, 250))
    ctext(d, cw, 21, "NEWSFLASH", fit(d, "NEWSFLASH", "ariblk.ttf|arialbd.ttf", cw - 40, 34), (176, 8, 12))
    f = fit(d, "OUTBREAK", "impact.ttf|ariblk.ttf", cw - 14, 92)
    ctext(d, cw, 74, "OUTBREAK", f, (20, 12, 14))
    ctext(d, cw, 70, "OUTBREAK", f, (255, 255, 255))
    d.rectangle([0, ch - 26, cw, ch], fill=(16, 16, 20))
    d.text((8, ch - 24), "VNB", font=font("arialbd.ttf", 18), fill=(255, 255, 255))
    d.rectangle([cw - 66, ch - 23, cw - 8, ch - 4], fill=(220, 20, 20))
    d.text((cw - 60, ch - 23), "LIVE", font=font("arialbd.ttf", 17), fill=(255, 255, 255))
    cells.append(img)

    def anchor(word, sub, bar=(184, 10, 14), word_col=(255, 255, 255), sub_col=(255, 236, 120)):
        im = Image.new("RGB", (cw, ch), (20, 40, 90))
        dd = ImageDraw.Draw(im)
        for y in range(ch):
            dd.line([0, y, cw, y], fill=(18 + y // 14, 34 + y // 10, 80 + y // 6))
        for x in range(0, cw, 16):                                  # a city wall graphic behind the desk
            hh = 26 + (x * 7) % 36
            dd.rectangle([x, 74 - hh, x + 12, 74], fill=(40, 70, 130))
        dd.polygon([(70, 120), (186, 120), (170, 86), (86, 86)], fill=(40, 40, 52))     # shoulders
        dd.polygon([(116, 86), (140, 86), (128, 108)], fill=(230, 230, 236))
        dd.ellipse([104, 32, 152, 86], fill=(205, 160, 130))                         # head
        dd.chord([100, 26, 156, 70], 180, 360, fill=(60, 38, 26))
        dd.rectangle([115, 54, 120, 58], fill=(40, 26, 20))
        dd.rectangle([136, 54, 141, 58], fill=(40, 26, 20))
        dd.line([120, 72, 136, 72], fill=(150, 80, 70), width=3)
        dd.rectangle([0, 108, cw, 120], fill=(60, 50, 40))          # desk edge
        dd.rectangle([0, 120, cw, ch], fill=bar)                    # the banner: one big word, a small line under it
        dd.rectangle([0, 120, cw, 124], fill=(255, 255, 255))
        ctext(dd, cw, 123, word, fit(dd, word, "impact.ttf|ariblk.ttf", cw - 16, 48), word_col)
        ctext(dd, cw, 172, sub, fit(dd, sub, "arialbd.ttf", cw - 30, 17), sub_col)
        logo(dd, 8, 8)
        dd.rectangle([cw - 66, 9, cw - 8, 29], fill=(220, 20, 20))
        dd.text((cw - 60, 9), "LIVE", font=font("arialbd.ttf", 17), fill=(255, 255, 255))
        return im

    cells.append(anchor("NEW VIRUS", "HOSPITALS ON ALERT"))
    # cell 2: the map, red spreading over it
    img = Image.new("RGB", (cw, ch), (24, 52, 96))
    d = ImageDraw.Draw(img)
    rr = random.Random(7)
    land = [(30, 60), (90, 40), (150, 52), (210, 44), (236, 90), (200, 140), (150, 150), (100, 136), (50, 150), (20, 110)]
    d.polygon(land, fill=(70, 120, 80))
    for k in range(9):
        x, y, r = rr.randint(50, 210), rr.randint(64, 136), rr.randint(8, 22)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(210, 20, 24))
    d.rectangle([0, 0, cw, 40], fill=(184, 10, 14))
    ctext(d, cw, 1, "SPREADING", fit(d, "SPREADING", "impact.ttf|ariblk.ttf", cw - 20, 38), (255, 255, 255))
    d.rectangle([0, ch - 26, cw, ch], fill=(16, 16, 20))
    ctext(d, cw, ch - 24, "CASES IN 14 CITIES", font("arialbd.ttf", 18), (255, 236, 120))
    cells.append(img)
    cells.append(anchor("STAY INDOORS", "MORE AT ELEVEN", bar=(20, 20, 30), word_col=(255, 220, 40)))
    sheet = Image.new("RGB", (cw * len(cells), ch))
    for i, c in enumerate(cells):
        sheet.paste(c, (i * cw, 0))
    save(name, _scan(sheet))


# ============================================================================== 3. CANCELLED (departures hall, night)
FLIGHTS = [("SX 211", "LISBON", "21:40"), ("NA 090", "OSAKA", "21:55"), ("KR 552", "CAIRO", "22:10"),
           ("TA 007", "TORONTO", "22:25"), ("MV 330", "PERTH", "22:40"), ("OL 121", "OSLO", "23:05")]
REMARKS = ["BOARDING", "ON TIME", "DELAYED", "ON TIME", "GATE 9", "ON TIME"]


def flap_rows(name, mode, cw=320, rh=40):
    """Split-flap departure rows (one row per band, top to bottom). mode: 'ok' (normal remarks), 'x' (CANCELLED) or
    'mix' (letters mid-flip)."""
    n = len(FLIGHTS)
    img = Image.new("RGB", (cw, rh * n), (10, 10, 12))
    d = ImageDraw.Draw(img)
    f = font("consolab.ttf|courbd.ttf", 22)
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    for i, (fl, to, tm) in enumerate(FLIGHTS):
        y = i * rh
        # flap cells: a dark tile per character with the split line across
        for k in range(26):
            x = 4 + k * 12
            d.rectangle([x, y + 4, x + 10, y + rh - 5], fill=(28, 28, 30))
        d.line([0, y + rh // 2, cw, y + rh // 2], fill=(4, 4, 5), width=1)
        txt = f"{tm} {to:<8}"
        if mode == "ok":
            rem = REMARKS[i]
        elif mode == "x":
            rem = "CANCELLED"
        else:
            rem = "".join(R.choice(chars) for _ in range(9))
        col_main = (240, 236, 210)
        for k, c in enumerate(txt):
            d.text((4 + k * 12, y + 7), c, font=f, fill=col_main)
        rc = (255, 70, 50) if mode == "x" else ((240, 236, 210) if mode == "ok" else (200, 196, 170))
        if mode == "ok" and rem == "BOARDING":
            rc = (120, 255, 120)
        for k, c in enumerate(rem):
            d.text((4 + (15 + k) * 12, y + 7), c, font=f, fill=rc)
    save(name, img)


def board_header(name, w=320, h=48):
    img = Image.new("RGB", (w, h), (16, 16, 18))
    d = ImageDraw.Draw(img)
    d.text((10, 6), "DEPARTURES", font=font("arialbd.ttf", 32), fill=(250, 200, 0))
    d.text((236, 12), "21:47", font=font("consolab.ttf", 24), fill=(240, 236, 210))
    save(name, img)


def shutter(name, w=64, h=64):
    a = np.zeros((h, w, 3), np.float32)
    a[:] = (150, 152, 150)
    for y in range(0, h, 8):
        a[y:y + 1] = (80, 82, 82)
        a[y + 1:y + 3] = (185, 186, 184)
    a *= (0.85 + 0.2 * noise(w, h, 1.5, 2))[..., None]
    save(name, a)


def note_suspended(name, w=160, h=112):
    img = Image.new("RGB", (w, h), (244, 242, 232))
    d = ImageDraw.Draw(img)
    f = font("Inkfree.ttf|segoepr.ttf", 24)
    ctext(d, w, 6, "ALL FLIGHTS", f, (20, 20, 120))
    ctext(d, w, 38, "SUSPENDED", font("Inkfree.ttf|segoepr.ttf", 28), (190, 20, 20))
    ctext(d, w, 78, "until further notice", font("Inkfree.ttf|segoepr.ttf", 13), (20, 20, 120))
    a = grime(img, 0.12)
    a[:3] *= 0.8
    save(name, a)


def sign_checkin(name, w=192, h=40):
    img = Image.new("RGB", (w, h), (20, 50, 110))
    d = ImageDraw.Draw(img)
    d.text((8, 6), "CHECK-IN  A1-A6", font=font("arialbd.ttf", 22), fill=(255, 255, 255))
    save(name, img)


# ============================================================================== 4. THE LAB (BSL-4 suite through glass)
def gene_screen(name, w=256, h=96):
    """Sequencer read-out: four coloured traces (wide strip, scrolled across the screen) and base calls."""
    img = Image.new("RGB", (w, h), (4, 8, 18))
    d = ImageDraw.Draw(img)
    cols = [(60, 220, 90), (60, 140, 255), (250, 220, 60), (255, 80, 70)]
    base = 70
    pts = {k: [] for k in range(4)}
    for x in range(w):
        for k in range(4):
            v = 0.0
            for c in range(k * 3 + 1, w, 12):
                v += math.exp(-((x - c) / 2.4) ** 2) * (0.5 + 0.5 * math.sin(c * 1.7 + k))
            pts[k].append((x, base - v * 44))
    for k in range(4):
        d.line(pts[k], fill=cols[k], width=1)
    letters = "ACGT"
    f = font("consolab.ttf", 10)
    for c in range(1, w, 12):
        k = int((c - 1) // 3) % 4
        k = (k + c) % 4
        d.text((c - 3, 74), letters[k], font=f, fill=cols[k])
    d.line([0, base + 1, w, base + 1], fill=(40, 60, 80))
    save(name, img)


def gene_frame(name, w=128, h=96):
    """The fixed part of the sequencer screen (header + frame) drawn over the scrolling traces."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 16], fill=(20, 40, 90, 255))
    d.text((4, 2), "SAMPLE 07  RUN 3", font=font("consolab.ttf", 11), fill=(230, 240, 255, 255))
    d.rectangle([0, h - 14, w, h], fill=(20, 40, 90, 255))
    d.text((4, h - 13), "READ 0412 ...", font=font("consolab.ttf", 10), fill=(120, 255, 150, 255))
    d.rectangle([0, 0, w - 1, h - 1], outline=(60, 80, 120, 255))
    save(name, img)


def sign_bsl4(name, w=128, h=128):
    img = Image.new("RGB", (w, h), (250, 210, 20))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, w - 4, h - 4], outline=(20, 20, 20), width=4)
    biohazard(d, w // 2, 44, 30, (20, 20, 20), (250, 210, 20))
    ctext(d, w, 80, "BSL-4", font("arialbd.ttf", 22), (20, 20, 20))
    ctext(d, w, 104, "SUIT ONLY", font("arialbd.ttf", 14), (20, 20, 20))
    save(name, img)


def whiteboard(name, w=192, h=112):
    img = Image.new("RGB", (w, h), (236, 238, 236))
    d = ImageDraw.Draw(img)
    f = font("Inkfree.ttf|segoepr.ttf", 22)
    d.text((10, 4), "STRAIN X  DAY 1", font=f, fill=(20, 40, 150))
    fs = font("Inkfree.ttf|segoepr.ttf", 15)
    for i, t in enumerate(("1 isolate strain", "2 sequence", "3 candidates")):
        d.text((14, 42 + i * 20), t, font=fs, fill=(30, 30, 30))
    cx, cy = 160, 72
    for k in range(10):
        a = k * math.tau / 10
        d.line([cx + math.cos(a) * 16, cy + math.sin(a) * 16, cx + math.cos(a) * 24, cy + math.sin(a) * 24],
               fill=(190, 20, 20), width=2)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], outline=(190, 20, 20), width=2)
    d.text((142, 98), "??", font=fs, fill=(190, 20, 20))
    a = grime(img, 0.08)
    save(name, a)


def glass_smudge(name, size=128):
    a = np.zeros((size, size, 4), np.float32)
    a[..., :3] = 230
    n = noise(size, size, 2.5, 3)
    a[..., 3] = np.clip((n - 0.55) * 300, 0, 40)
    save(name, a)


def suit_tex(name, size=64, rgb=(232, 196, 40)):
    """Positive-pressure suit vinyl: flat colour with soft creases."""
    a = np.zeros((size, size, 3), np.float32)
    a[:] = rgb
    a *= (0.86 + 0.18 * noise(size, size, 2.0, 3))[..., None]
    save(name, a)


# ============================================================================== 5. CORRIDOR C (overwhelmed hospital)
def sign_corridor_c(name, w=256, h=64):
    img = Image.new("RGB", (w, h), (24, 60, 130))
    d = ImageDraw.Draw(img)
    d.text((10, 6), "CORRIDOR C", font=font("arialbd.ttf", 32), fill=(255, 255, 255))
    d.text((12, 42), "WARDS 12-18  >", font=font("arialbd.ttf", 15), fill=(255, 230, 120))
    save(name, img)


def note_overflow(name, w=160, h=112):
    img = Image.new("RGB", (w, h), (246, 244, 236))
    d = ImageDraw.Draw(img)
    ctext(d, w, 6, "OVERFLOW", font("arialbd.ttf", 26), (200, 20, 20))
    ctext(d, w, 40, "NO BEDS", font("Inkfree.ttf|segoepr.ttf", 30), (20, 20, 20))
    ctext(d, w, 80, "wait to be seen", font("Inkfree.ttf|segoepr.ttf", 14), (20, 20, 120))
    a = grime(img, 0.12)
    save(name, a)


def blanket_red(name, size=64):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (150, 40, 36)
    yy = np.arange(size)[:, None]
    a *= (0.88 + 0.1 * np.cos(yy / 3.0))[..., None]
    a *= (0.85 + 0.2 * noise(size, size, 2.0, 2))[..., None]
    save(name, a)


# ============================================================================== 6. RIOT (street at night)
def facade(name, w=256, h=256, lit=0.3, seed=0):
    """Four floors of flats over a ground-floor row of shops: dark brick, sash windows, a few lit."""
    rr = random.Random(seed)
    a = np.zeros((h, w, 3), np.float32)
    a[:] = (70, 48, 40)
    a *= (0.8 + 0.3 * noise(w, h, 3.0, 3))[..., None]
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    for y in range(0, h, 4):
        d.line([0, y, w, y], fill=(58, 40, 34))
    floor_h = 48
    for fl in range(4):
        y0 = 8 + fl * floor_h
        for k in range(6):
            x0 = 10 + k * 41
            r_ = rr.random()
            col = (250, 200, 110) if r_ < lit else ((150, 170, 220) if r_ < lit + 0.07 else (16, 18, 24))
            d.rectangle([x0 - 2, y0 - 2, x0 + 24, y0 + 34], fill=(150, 140, 125))
            d.rectangle([x0, y0, x0 + 22, y0 + 32], fill=col)
            if col[0] > 100:
                d.rectangle([x0 + 2, y0 + 2, x0 + 20, y0 + 6], fill=tuple(int(c * 0.7) for c in col))
            d.line([x0, y0 + 16, x0 + 22, y0 + 16], fill=(120, 110, 100))
            d.line([x0 + 11, y0, x0 + 11, y0 + 32], fill=(120, 110, 100))
    save(name, img)


def shopfront(name, w=256, h=64):
    img = Image.new("RGB", (w, h), (40, 40, 44))
    d = ImageDraw.Draw(img)
    signs = [("TV  VIDEO", (30, 60, 140)), ("CHEMIST", (20, 120, 70)), ("GROCER", (150, 30, 30))]
    for k, (txt, col) in enumerate(signs):
        x0 = k * 86
        d.rectangle([x0 + 2, 0, x0 + 84, 16], fill=col)
        d.text((x0 + 8, 0), txt, font=font("arialbd.ttf", 14), fill=(255, 255, 255))
        # shutters down, sprayed
        for y in range(18, h, 4):
            d.line([x0 + 4, y, x0 + 82, y], fill=(120, 122, 122))
            d.line([x0 + 4, y + 1, x0 + 82, y + 1], fill=(90, 92, 92))
    f = font("Inkfree.ttf|segoepr.ttf", 18)
    d.text((10, 26), "LET US OUT", font=f, fill=(220, 30, 30))
    d.text((180, 34), "WHERE", font=f, fill=(240, 240, 240))
    d.text((176, 46), "IS HELP", font=f, fill=(240, 240, 240))
    save(name, img)


def asphalt(name, size=128):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (48, 48, 50)
    a *= (0.8 + 0.35 * noise(size, size, 3.0, 4))[..., None]
    a += (rng.random((size, size, 1)) - 0.5) * 14
    save(name, a)


def paving(name, size=128):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (100, 98, 92)
    a *= (0.85 + 0.25 * noise(size, size, 2.0, 3))[..., None]
    a[::32, :] *= 0.55
    a[:, ::32] *= 0.55
    save(name, a)


def flame(name, w=64, h=128, seed=0):
    """A tongue of fire (RGBA, additive-looking): white-yellow core fading to orange and transparent edges."""
    rr = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx - w / 2) / (w / 2)
    v = 1.0 - yy / h                       # 0 at the bottom, 1 at the top
    wob = np.interp(yy, np.arange(0, h, 8), rr.uniform(-0.18, 0.18, (h + 7) // 8)[: len(np.arange(0, h, 8))])
    width = 0.95 * (1.0 - v) ** 0.7 + 0.05
    d = np.abs(u - wob * v) / np.maximum(width, 1e-3)
    m = np.clip(1.0 - d, 0, 1) * np.clip(v * 6, 0, 1)
    n = noise(w, h, 2.5, 3)
    m = np.clip(m * (0.7 + 0.6 * n) - 0.1 * v, 0, 1)
    a = np.zeros((h, w, 4), np.float32)
    core = np.clip(m * 1.6 - 0.6, 0, 1)
    a[..., 0] = 255
    a[..., 1] = 110 + 140 * core
    a[..., 2] = 20 + 180 * core ** 2
    a[..., 3] = np.clip(m * 1.4, 0, 1) * 255
    save(name, a)


def smoke(name, size=64):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = np.hypot(xx - size / 2, yy - size / 2) / (size / 2)
    n = noise(size, size, 1.5, 3)
    m = np.clip((1.0 - r) * 1.4 + (n - 0.5) * 0.9, 0, 1)
    a = np.zeros((size, size, 4), np.float32)
    a[..., :3] = 60
    a[..., 3] = m * 200
    save(name, a)


def police_side(name, w=128, h=32):
    img = Image.new("RGB", (w, h), (225, 228, 232))
    d = ImageDraw.Draw(img)
    for x in range(0, w, 16):
        d.rectangle([x, 18, x + 7, 25], fill=(30, 60, 160))
        d.rectangle([x + 8, 18, x + 15, 25], fill=(250, 210, 30))
    d.text((34, 1), "POLICE", font=font("arialbd.ttf", 15), fill=(30, 60, 160))
    save(name, img)


def curtain_dark(name, size=64):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (70, 40, 36)
    xx = np.arange(size)[None, :]
    a *= (0.75 + 0.25 * np.cos(xx / 4.0))[..., None]
    save(name, a)


# ============================================================================== 7. MINISTRY (abandoned government office)
def ebs_card(name, cw=128, ch=96):
    """Two TV cells: colour bars, then the emergency card."""
    bars = Image.new("RGB", (cw, ch))
    d = ImageDraw.Draw(bars)
    cols = [(192, 192, 192), (192, 192, 0), (0, 192, 192), (0, 192, 0), (192, 0, 192), (192, 0, 0), (0, 0, 192)]
    bw = cw / 7
    for i, c in enumerate(cols):
        d.rectangle([int(i * bw), 0, int((i + 1) * bw), int(ch * 0.68)], fill=c)
    low = [(0, 0, 192), (19, 19, 19), (192, 0, 192), (19, 19, 19), (0, 192, 192), (19, 19, 19), (192, 192, 192)]
    for i, c in enumerate(low):
        d.rectangle([int(i * bw), int(ch * 0.68), int((i + 1) * bw), int(ch * 0.76)], fill=c)
    d.rectangle([0, int(ch * 0.76), cw, ch], fill=(16, 16, 16))
    d.rectangle([int(cw * 0.15), int(ch * 0.78), int(cw * 0.4), ch], fill=(235, 235, 235))
    card = Image.new("RGB", (cw, ch), (8, 16, 90))
    d = ImageDraw.Draw(card)
    d.rectangle([0, 0, cw, 22], fill=(200, 16, 16))
    ctext(d, cw, 3, "EMERGENCY", font("arialbd.ttf", 15), (255, 255, 255))
    ctext(d, cw, 28, "STAY IN", font("arialbd.ttf", 20), (255, 255, 255))
    ctext(d, cw, 50, "YOUR HOMES", font("arialbd.ttf", 18), (255, 255, 255))
    ctext(d, cw, 76, "AWAIT INSTRUCTIONS", font("arialbd.ttf", 10), (255, 230, 120))
    sheet = Image.new("RGB", (cw * 2, ch))
    sheet.paste(bars, (0, 0))
    sheet.paste(card, (cw, 0))
    save(name, _scan(sheet, 0.86))


def wallpaper_ministry(name, size=96):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (150, 160, 128)
    xx = np.arange(size)[None, :]
    a *= (0.94 + 0.06 * (np.abs((xx % 24) - 12) < 2))[..., None]
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    for y in range(6, size, 24):
        for x in range(0, size, 24):
            d.polygon([(x + 12, y), (x + 16, y + 6), (x + 12, y + 12), (x + 8, y + 6)], fill=(132, 142, 110))
    save(name, grime(img, 0.12, 1.0))


def ghost_frame(name, w=96, h=128):
    """The pale rectangle where a portrait hung, unfaded wallpaper with a crisp edge (RGBA)."""
    a = np.zeros((h, w, 4), np.float32)
    a[..., 0], a[..., 1], a[..., 2] = 190, 200, 168
    a[..., 3] = 150
    a[:3, :, 3] = a[-3:, :, 3] = 90
    a[:, :3, 3] = a[:, -3:, 3] = 90
    save(name, a)


def crest(name, w=96, h=112):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(8, 8), (88, 8), (88, 60), (48, 104), (8, 60)], fill=(150, 120, 40, 255))
    d.polygon([(14, 14), (82, 14), (82, 58), (48, 96), (14, 58)], fill=(30, 80, 50, 255))
    d.polygon([(48, 24), (56, 46), (78, 46), (60, 58), (66, 80), (48, 66), (30, 80), (36, 58), (18, 46), (40, 46)],
              fill=(230, 210, 120, 255))
    save(name, img)


def flag(name, w=96, h=64):
    img = Image.new("RGB", (w, h), (30, 90, 60))
    d = ImageDraw.Draw(img)
    d.rectangle([0, h // 3, w, 2 * h // 3], fill=(236, 232, 220))
    d.polygon([(10, 22), (14, 30), (22, 30), (16, 35), (18, 43), (10, 38), (2, 43), (4, 35), (-2, 30), (6, 30)],
              fill=(200, 160, 50))
    save(name, img)


def note_closed(name, w=128, h=96):
    img = Image.new("RGB", (w, h), (248, 246, 238))
    d = ImageDraw.Draw(img)
    ctext(d, w, 6, "OFFICE", font("arialbd.ttf", 22), (20, 20, 20))
    ctext(d, w, 34, "CLOSED", font("arialbd.ttf", 26), (200, 20, 20))
    ctext(d, w, 70, "by order", font("timesbd.ttf", 14), (20, 20, 20))
    save(name, grime(img, 0.1))


def doc_scatter(name, w=64, h=84, seed=0):
    rr = random.Random(seed)
    img = Image.new("RGB", (w, h), (238, 236, 226))
    d = ImageDraw.Draw(img)
    d.rectangle([6, 6, w - 6, 14], fill=(30, 30, 30))
    for y in range(20, h - 8, 5):
        d.line([6, y, rr.randint(30, w - 6), y], fill=(90, 90, 90))
    if rr.random() < 0.5:
        d.rectangle([w - 26, h - 22, w - 6, h - 8], outline=(170, 30, 30), width=2)
    save(name, img)


def sign_ministry(name, w=256, h=44):
    img = Image.new("RGB", (w, h), (160, 130, 60))
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, w - 3, h - 3], outline=(90, 70, 30), width=2)
    ctext(d, w, 4, "OFFICE OF CIVIL ORDER", font("timesbd.ttf", 17), (40, 28, 10))
    ctext(d, w, 25, "DEPUTY SECRETARY", font("times.ttf", 13), (40, 28, 10))
    save(name, img)


# ============================================================================== 8. ICE RINK (temporary mortuary)
def ice(name, size=256):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (226, 232, 236)
    a *= (0.95 + 0.06 * noise(size, size, 2.0, 3))[..., None]
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    for _ in range(140):
        x, y = R.randrange(size), R.randrange(size)
        ang = R.uniform(-0.4, 0.4)
        ln = R.randint(10, 60)
        d.line([x, y, x + math.cos(ang) * ln, y + math.sin(ang) * ln], fill=(205, 212, 218))
    save(name, img)


def rink_ads(name, w=512, h=48):
    img = Image.new("RGB", (w, h), (240, 240, 240))
    d = ImageDraw.Draw(img)
    ads = [("FROSTY DAIRY", (30, 80, 170)), ("NORTHGATE MOTORS", (180, 30, 30)), ("SKATE CLUB", (20, 120, 60)),
           ("BAKER & SON", (120, 60, 20)), ("RADIO 97", (160, 20, 120))]
    x = 0
    for txt, col in ads:
        f = font("arialbd.ttf", 22)
        tw = int(d.textlength(txt, font=f)) + 30
        d.rectangle([x, 4, x + tw - 6, h - 8], fill=col)
        d.text((x + 12, 10), txt, font=f, fill=(255, 255, 255))
        x += tw
        if x > w:
            break
    d.rectangle([0, h - 6, w, h], fill=(200, 160, 30))
    save(name, img)


def scoreboard(name, w=192, h=96):
    img = Image.new("RGB", (w, h), (8, 8, 10))
    d = ImageDraw.Draw(img)
    f = font("arialbd.ttf", 14)
    d.text((14, 6), "HOME", font=f, fill=(240, 240, 240))
    d.text((140, 6), "GUEST", font=f, fill=(240, 240, 240))
    led = font("consolab.ttf", 32)
    d.text((20, 26), "0", font=led, fill=(255, 60, 30))
    d.text((150, 26), "0", font=led, fill=(255, 60, 30))
    d.text((64, 18), "00:00", font=font("consolab.ttf", 26), fill=(255, 200, 40))
    d.text((70, 58), "PERIOD 1", font=font("arialbd.ttf", 12), fill=(240, 240, 240))
    d.text((12, 76), "NORTHGATE ICE", font=font("arialbd.ttf", 12), fill=(120, 170, 255))
    save(name, img)


def bodybag(name, w=64, h=160):
    """Top of a body bag: heavy grey vinyl, a zip down the middle, carry handles on the sides."""
    a = np.zeros((h, w, 3), np.float32)
    a[:] = (44, 46, 50)
    a *= (0.8 + 0.3 * noise(w, h, 2.5, 3))[..., None]
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.line([w // 2, 8, w // 2, h - 6], fill=(150, 150, 150), width=2)
    for y in range(8, h - 6, 3):
        d.point((w // 2 - 2, y), fill=(90, 90, 90))
        d.point((w // 2 + 2, y + 1), fill=(90, 90, 90))
    d.rectangle([w // 2 - 3, 8, w // 2 + 3, 16], fill=(200, 200, 200))
    for y in (40, 100):
        d.rectangle([0, y, 5, y + 14], fill=(20, 20, 22))
        d.rectangle([w - 6, y, w - 1, y + 14], fill=(20, 20, 22))
    save(name, img)


def bag_tag(name, w=48, h=32, seed=0):
    rr = random.Random(seed)
    img = Image.new("RGB", (w, h), (246, 246, 240))
    d = ImageDraw.Draw(img)
    d.text((3, 2), f"{rr.randint(100, 999)}", font=font("arialbd.ttf", 16), fill=(20, 20, 20))
    d.line([3, 22, 40, 22], fill=(40, 40, 40))
    save(name, img)


def sign_mortuary(name, w=256, h=72):
    img = Image.new("RGB", (w, h), (250, 250, 248))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=(200, 20, 20), width=4)
    ctext(d, w, 8, "TEMPORARY MORTUARY", font("arialbd.ttf", 19), (200, 20, 20))
    ctext(d, w, 38, "NO PUBLIC ACCESS", font("arialbd.ttf", 20), (20, 20, 20))
    save(name, img)


def seats_tex(name, size=64):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (30, 60, 140)
    a[::8] = (20, 30, 60)
    a *= (0.85 + 0.2 * noise(size, size, 2.0, 2))[..., None]
    save(name, a)


# ============================================================================== 9. VACCINE (vaccination clinic)
def sign_vaccine(name, w=192, h=96):
    img = Image.new("RGB", (w, h), (24, 120, 170))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 30], fill=(255, 255, 255))
    ctext(d, w, 2, "VACCINATION", font("arialbd.ttf", 24), (24, 120, 170))
    ctext(d, w, 36, "THE CURE", font("arialbd.ttf", 22), (255, 255, 255))
    ctext(d, w, 62, "IS HERE", font("arialbd.ttf", 22), (255, 240, 120))
    save(name, img)


def now_serving(name, cw=96, ch=40, nums=(213, 214)):
    cells = []
    for n in nums:
        img = Image.new("RGB", (cw, ch), (10, 6, 6))
        d = ImageDraw.Draw(img)
        d.text((6, 2), "NOW", font=font("arialbd.ttf", 11), fill=(240, 240, 240))
        d.text((6, 16), "No.", font=font("arialbd.ttf", 11), fill=(240, 240, 240))
        d.text((36, 2), f"{n}", font=font("consolab.ttf", 30), fill=(255, 50, 30))
        cells.append(img)
    sheet = Image.new("RGB", (cw * len(cells), ch))
    for i, c in enumerate(cells):
        sheet.paste(c, (i * cw, 0))
    save(name, sheet)


def poster_sleeve(name, w=96, h=128):
    img = Image.new("RGB", (w, h), (250, 248, 240))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 40], fill=(30, 140, 90))
    ctext(d, w, 4, "ROLL UP", font("arialbd.ttf", 16), (255, 255, 255))
    ctext(d, w, 22, "YOUR SLEEVE", font("arialbd.ttf", 12), (255, 255, 255))
    # an arm with a plaster
    d.rounded_rectangle([20, 54, 76, 110], radius=20, fill=(210, 160, 130))
    d.rectangle([40, 70, 58, 80], fill=(240, 220, 170))
    ctext(d, w, 112, "IT'S SAFE", font("arialbd.ttf", 12), (30, 140, 90))
    save(name, grime(img, 0.08))


def vial_cap(name, size=32):
    img = Image.new("RGB", (size, size), (40, 110, 200))
    save(name, img)


# ============================================================================== 10. LAST TAPE (kitchen at dawn)
def calendar_nov(name, w=96, h=136):
    """November 1997 on the kitchen wall, crossed off day by day up to the 19th and then not at all."""
    img = Image.new("RGB", (w, h), (248, 246, 238))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 44], fill=(90, 130, 170))
    d.polygon([(0, 44), (30, 18), (52, 36), (70, 22), (96, 44)], fill=(230, 236, 240))
    ctext(d, w, 46, "NOVEMBER 1997", font("arialbd.ttf", 10), (20, 20, 20))
    cw, ch = 13, 12
    day = 1
    start = 6       # 1 November 1997 was a Saturday
    for k in range(start, start + 30):
        r_, c_ = divmod(k, 7)
        x, y = 2 + c_ * cw, 60 + r_ * ch
        d.text((x + 1, y), str(day), font=font("arial.ttf", 9), fill=(40, 40, 40))
        if day <= 19:
            d.line([x, y + 1, x + 11, y + 10], fill=(200, 20, 20), width=2)
            d.line([x + 11, y + 1, x, y + 10], fill=(200, 20, 20), width=2)
        day += 1
    save(name, grime(img, 0.08))


def window_dawn(name, w=128, h=128):
    """Dawn behind the kitchen net curtain: pale gold low sky, roofs in silhouette, a bare tree."""
    a = np.zeros((h, w, 3), np.float32)
    for y in range(h):
        t = y / h
        a[y] = np.array((120, 140, 190)) * (1 - t) ** 1.2 + np.array((255, 196, 130)) * (1 - (1 - t) ** 1.2)
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    hz = int(h * 0.72)
    pts = [(0, h)]
    x = 0
    while x < w:
        hh = R.randint(8, 22)
        pts += [(x, hz - hh), (x + 10, hz - hh - 8), (x + 22, hz - hh)]
        x += 24
    pts += [(w, h)]
    d.polygon(pts, fill=(40, 34, 46))
    d.line([96, h, 98, 40], fill=(30, 26, 34), width=3)
    for k in range(9):
        y = 46 + k * 7
        d.line([98, y, 98 + R.randint(-24, 24), y - R.randint(6, 18)], fill=(30, 26, 34), width=1)
    save(name, img)


# ============================================================================== 11. THE FIRST (side room, flat line)
def ecg_value(t):
    """One PQRST beat (same shape as the symptom tapes' monitors in make_textures.py)."""
    v = 0.0
    v += 0.12 * math.exp(-((t - 0.18) / 0.03) ** 2)
    v -= 0.10 * math.exp(-((t - 0.30) / 0.008) ** 2)
    v += 1.00 * math.exp(-((t - 0.32) / 0.010) ** 2)
    v -= 0.25 * math.exp(-((t - 0.345) / 0.010) ** 2)
    v += 0.22 * math.exp(-((t - 0.55) / 0.05) ** 2)
    return v


def ecg_end(dirname, frames=240, flat_at=3.4, w=128, h=96):
    """The ward monitor's look (make_textures.ecg_sequence) for a death: slow beats that weaken and stretch apart, a
    last ragged complex, then the flat line with the alarm flashing. Plays once (not cyclic) from frame 1."""
    d = os.path.join(OUT, dirname)
    os.makedirs(d, exist_ok=True)
    fnt = font("consolab.ttf|cour.ttf", 12)
    sweep = 2.6
    samples = []
    phase, t_prev = 0.0, 0.0
    beats = [0.25, 1.35, 2.6]                     # beat onsets (s): the gaps stretch out
    for i in range(frames * 8):
        t = i / 240.0
        v = 0.0
        for k, b in enumerate(beats):
            if b <= t < b + 1.0:
                amp = (1.0, 0.75, 0.45)[k]
                v += ecg_value((t - b) * 0.9 + 0.12) * amp
        bpm = 44 if t < 1.4 else (34 if t < 2.7 else (22 if t < flat_at else 0))
        samples.append((t, v, bpm))
    for fi in range(frames):
        tnow = (fi + 1) / 30.0
        img = Image.new("RGB", (w, h), (2, 10, 6))
        dr = ImageDraw.Draw(img)
        for gx in range(0, w, 16):
            dr.line([gx, 0, gx, h], fill=(6, 30, 16))
        for gy in range(0, h, 16):
            dr.line([0, gy, w, gy], fill=(6, 30, 16))
        pts = []
        for (t, v, bpm) in samples:
            if t > tnow:
                break
            if tnow - t > sweep - 0.12:
                continue
            x = ((t % sweep) / sweep) * w
            pts.append((x, h * 0.62 - v * h * 0.36))
        for a_, b_ in zip(pts, pts[1:]):
            if b_[0] > a_[0]:
                dr.line([a_, b_], fill=(90, 255, 120), width=2)
        cur = samples[min(len(samples) - 1, int(tnow * 240))][2]
        hr = "---" if cur <= 0 else str(int(cur))
        flash = (fi // 10) % 2 == 0
        col = (255, 70, 60) if flash else (90, 255, 120)
        dr.text((w - 44, 3), f"HR{hr:>4}", font=fnt, fill=col)
        dr.text((3, 3), "II", font=fnt, fill=(90, 255, 120))
        dr.text((3, h - 15), "SpO2 " + ("--" if cur <= 0 else "71"), font=fnt, fill=(120, 200, 255))
        if cur <= 0 and flash:
            dr.rectangle([30, 22, 98, 38], fill=(200, 20, 20))
            dr.text((34, 23), "ASYSTOLE", font=fnt, fill=(255, 255, 255))
        img.save(os.path.join(d, f"{fi + 1:04d}.png"))


def chart_obs(name, w=96, h=128):
    img = Image.new("RGB", (w, h), (246, 246, 240))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 16], fill=(40, 90, 160))
    d.text((4, 2), "OBS CHART", font=font("arialbd.ttf", 11), fill=(255, 255, 255))
    for y in range(22, h, 8):
        d.line([4, y, w - 4, y], fill=(190, 200, 210))
    pts = [(6 + k * 8, 40 + (k * k) % 7 + k * 5) for k in range(11)]
    d.line(pts, fill=(200, 20, 20), width=2)
    d.text((6, h - 18), "Bed 4", font=font("Inkfree.ttf|segoepr.ttf", 13), fill=(20, 20, 120))
    save(name, img)


def sign_sideroom(name, w=160, h=48):
    img = Image.new("RGB", (w, h), (250, 250, 248))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=(200, 20, 20), width=3)
    ctext(d, w, 4, "ISOLATION", font("arialbd.ttf", 20), (200, 20, 20))
    ctext(d, w, 27, "SIDE ROOM 4", font("arialbd.ttf", 14), (20, 20, 20))
    save(name, img)


# ============================================================================== 12. LAST STOP (polar station radio room)
def chart_polar(name, w=192, h=144):
    """A made-up polar sea chart: ice shelf, depth lines, a red ring round the station, pins."""
    img = Image.new("RGB", (w, h), (210, 225, 232))
    d = ImageDraw.Draw(img)
    for k in range(9):
        d.arc([-60 + k * 6, 40 + k * 8, 260 - k * 10, 300 - k * 4], 190, 350, fill=(150, 180, 200))
    d.polygon([(0, 0), (w, 0), (w, 30), (150, 44), (110, 36), (70, 52), (30, 40), (0, 50)], fill=(245, 248, 250))
    d.line([(0, 50), (30, 40), (70, 52), (110, 36), (150, 44), (w, 30)], fill=(90, 110, 130), width=2)
    for x in range(0, w, 32):
        d.line([x, 0, x, h], fill=(170, 190, 200))
    for y in range(0, h, 32):
        d.line([0, y, w, y], fill=(170, 190, 200))
    d.ellipse([92, 58, 112, 78], outline=(200, 20, 20), width=3)
    d.text((116, 60), "STN 9", font=font("arialbd.ttf", 12), fill=(200, 20, 20))
    for (x, y) in ((40, 90), (150, 100), (60, 120), (170, 70)):
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(30, 60, 160))
    d.rectangle([0, h - 16, w, h], fill=(240, 236, 220))
    d.text((6, h - 15), "SOUTHERN SHELF  1:500 000", font=font("arial.ttf", 11), fill=(20, 20, 20))
    save(name, grime(img, 0.1))


def radio_panel(name, w=256, h=96):
    """Front of an HF radio transceiver: dials, a lit frequency window, a needle meter, switches."""
    img = Image.new("RGB", (w, h), (70, 74, 70))
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, w - 3, h - 3], outline=(40, 42, 40), width=2)
    d.rectangle([14, 12, 118, 38], fill=(20, 12, 4))
    d.text((20, 13), "8.291", font=font("consolab.ttf", 24), fill=(255, 150, 40))
    d.text((96, 24), "MHz", font=font("arial.ttf", 9), fill=(255, 150, 40))
    d.rectangle([134, 10, 196, 44], fill=(236, 226, 190))
    d.arc([140, 16, 190, 66], 200, 340, fill=(30, 30, 30))
    d.line([165, 41, 178, 20], fill=(200, 20, 20), width=2)
    for k, x in enumerate((30, 72, 114, 156, 210)):
        r = 14 if k in (0, 4) else 10
        d.ellipse([x - r, 64 - r, x + r, 64 + r], fill=(24, 24, 24))
        d.line([x, 64, x + r * 0.7, 64 - r * 0.7], fill=(220, 220, 220), width=2)
        d.text((x - 10, 80), ("VOL", "SQL", "RF", "MODE", "TUNE")[k], font=font("arial.ttf", 9), fill=(220, 220, 210))
    for x in (212, 230):
        d.rectangle([x, 14, x + 10, 26], fill=(30, 30, 30))
    d.ellipse([214, 32, 222, 40], fill=(255, 40, 30))
    save(name, img)


def window_blizzard(name, w=128, h=128):
    a = np.zeros((h, w, 3), np.float32)
    for y in range(h):
        t = y / h
        a[y] = np.array((150, 162, 176)) * (1 - t) + np.array((210, 214, 218)) * t
    a *= (0.92 + 0.12 * noise(w, h, 1.5, 3))[..., None]
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    hz = int(h * 0.7)
    d.polygon([(0, hz + 6), (40, hz - 4), (90, hz + 2), (w, hz - 6), (w, h), (0, h)], fill=(226, 230, 234))
    d.rectangle([84, hz - 30, 90, hz + 2], fill=(110, 110, 112))      # a mast in the murk
    d.line([87, hz - 30, 60, hz], fill=(130, 130, 132))
    d.line([87, hz - 30, 112, hz], fill=(130, 130, 132))
    save(name, img)


def snow_streaks(name, w=128, h=128, seed=4):
    """Driven snow for the station window (RGBA, tiles): short pale streaks slanting with the wind."""
    r = random.Random(seed)
    img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)
    for _ in range(170):
        x, y = r.uniform(0, w), r.uniform(0, h)
        ln = r.uniform(3, 9)
        a_ = int(r.uniform(90, 230))
        for dx in (-w, 0, w):
            for dy in (-h, 0, h):
                d.line([x + dx, y + dy, x + dx + ln * 0.9, y + dy + ln * 0.35], fill=(245, 248, 255, a_), width=1)
    save(name, img)


def sign_station(name, w=192, h=48):
    img = Image.new("RGB", (w, h), (200, 60, 30))
    d = ImageDraw.Draw(img)
    ctext(d, w, 3, "KESTREL STATION 9", font("arialbd.ttf", 18), (255, 255, 255))
    ctext(d, w, 26, "RADIO ROOM", font("arialbd.ttf", 14), (255, 236, 200))
    save(name, img)


def radio_log(name, w=96, h=128):
    img = Image.new("RGB", (w, h), (240, 236, 222))
    d = ImageDraw.Draw(img)
    d.text((4, 2), "RADIO LOG", font=font("arialbd.ttf", 11), fill=(20, 20, 20))
    f = font("Inkfree.ttf|segoepr.ttf", 11)
    lines = ["0600 no reply", "1200 no reply", "1800 no reply", "0600 no reply", "1200 ...", "1800 fever 39",
             "0600 cough"]
    for i, t in enumerate(lines):
        d.text((4, 18 + i * 14), t, font=f, fill=(20, 20, 120) if i < 5 else (170, 20, 20))
    save(name, grime(img, 0.1))


def parka(name, size=64):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (210, 80, 30)
    yy = np.arange(size)[:, None]
    a *= (0.85 + 0.12 * (np.abs((yy % 16) - 8) / 8.0))[..., None]
    a *= (0.88 + 0.16 * noise(size, size, 2.0, 2))[..., None]
    save(name, a)


def pinup_ship(name, w=96, h=72):
    """A photo of the supply ship pinned by the radio (it is not coming)."""
    img = Image.new("RGB", (w, h), (120, 150, 180))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 44, w, h], fill=(40, 70, 100))
    d.polygon([(14, 44), (82, 44), (76, 54), (20, 54)], fill=(190, 40, 30))
    d.rectangle([40, 30, 62, 44], fill=(236, 236, 236))
    d.rectangle([52, 20, 56, 30], fill=(40, 40, 40))
    d.rectangle([0, 0, w - 1, h - 1], outline=(250, 250, 250), width=3)
    save(name, img)


# ============================================================================== 13. TRIAL B (results come in)
def trial_chart(dirname, frames=210, w=128, h=96, start=40, end=150):
    """The trial results plotted live on a CRT: the TRIAL B line climbs away from PLACEBO while the counter ticks up.
    One frame per video frame (plays once)."""
    d = os.path.join(OUT, dirname)
    os.makedirs(d, exist_ok=True)
    f_s = font("consolab.ttf|cour.ttf", 10)
    f_b = font("consolab.ttf|cour.ttf", 16)
    pl = [0.10, 0.12, 0.11, 0.13, 0.12, 0.14, 0.13, 0.12, 0.14, 0.13, 0.14]
    tb = [0.10, 0.14, 0.20, 0.27, 0.36, 0.44, 0.52, 0.60, 0.68, 0.74, 0.79]
    x0, x1, y0, y1 = 18, w - 6, 20, h - 18
    for fi in range(frames):
        u = min(1.0, max(0.0, (fi - start) / (end - start)))
        img = Image.new("RGB", (w, h), (4, 10, 24))
        dr = ImageDraw.Draw(img)
        dr.rectangle([0, 0, w, 13], fill=(20, 50, 110))
        dr.text((3, 1), "TRIAL B  WEEK 6", font=f_s, fill=(230, 240, 255))
        for k in range(5):
            y = y1 - (y1 - y0) * k / 4
            dr.line([x0, y, x1, y], fill=(20, 40, 70))
            dr.text((1, y - 5), f"{k * 25}", font=font("consolab.ttf", 8), fill=(120, 140, 170))
        dr.line([x0, y0, x0, y1], fill=(120, 140, 170))
        dr.line([x0, y1, x1, y1], fill=(120, 140, 170))
        n = 1 + u * (len(tb) - 1)
        for series, col in ((pl, (150, 150, 160)), (tb, (90, 255, 120))):
            pts = []
            for k in range(len(series)):
                if k > n:
                    break
                v = series[k]
                if k + 1 > n and k > 0:
                    a = n - (k - 1)
                    v = series[k - 1] + (series[k] - series[k - 1]) * a
                    xk = x0 + (x1 - x0) * (k - 1 + a) / (len(series) - 1)
                else:
                    xk = x0 + (x1 - x0) * k / (len(series) - 1)
                pts.append((xk, y1 - (y1 - y0) * v))
            if len(pts) > 1:
                dr.line(pts, fill=col, width=2)
        cur = int(round(100 * (tb[0] + (tb[-1] - tb[0]) * u ** 1.1)))
        dr.text((x0 + 4, y0 + 2), f"RESPONSE {cur:>2}%", font=f_s, fill=(90, 255, 120))
        dr.text((x0 + 4, y0 + 13), "PLACEBO  13%", font=f_s, fill=(150, 150, 160))
        if fi >= end and (fi // 12) % 2 == 0:
            dr.rectangle([40, h - 16, w - 8, h - 2], fill=(20, 120, 50))
            dr.text((44, h - 16), "SIGNIFICANT", font=f_s, fill=(255, 255, 255))
        img.save(os.path.join(d, f"{fi + 1:04d}.png"))


def rack_label(name, w=128, h=32):
    img = Image.new("RGB", (w, h), (250, 250, 246))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 30, h], fill=(30, 140, 90))
    d.text((4, 4), "B", font=font("arialbd.ttf", 22), fill=(255, 255, 255))
    d.text((36, 4), "TRIAL B", font=font("arialbd.ttf", 18), fill=(20, 20, 20))
    save(name, img)


def poster_trial(name, w=96, h=128):
    img = Image.new("RGB", (w, h), (250, 248, 240))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 34], fill=(30, 140, 90))
    ctext(d, w, 2, "PHASE II", font("arialbd.ttf", 15), (255, 255, 255))
    ctext(d, w, 18, "TRIAL UNIT", font("arialbd.ttf", 12), (255, 255, 255))
    for k in range(6):
        d.rectangle([10, 44 + k * 13, 10 + 12 + k * 12, 52 + k * 13], fill=(30, 140, 90))
    ctext(d, w, 110, "VOLUNTEERS", font("arialbd.ttf", 11), (20, 20, 20))
    save(name, grime(img, 0.08))


def whiteboard_trial(name, w=192, h=112):
    img = Image.new("RGB", (w, h), (236, 238, 236))
    d = ImageDraw.Draw(img)
    f = font("Inkfree.ttf|segoepr.ttf", 24)
    d.text((10, 4), "TRIAL B", font=f, fill=(20, 110, 60))
    fs = font("Inkfree.ttf|segoepr.ttf", 15)
    d.text((14, 40), "A  no change", font=fs, fill=(30, 30, 30))
    d.text((14, 60), "B  responding!", font=fs, fill=(20, 40, 150))
    d.text((14, 80), "C  stopped", font=fs, fill=(30, 30, 30))
    d.line([120, 66, 180, 66], fill=(190, 20, 20), width=2)
    d.polygon([(180, 60), (188, 66), (180, 72)], fill=(190, 20, 20))
    save(name, grime(img, 0.08))


# ============================================================================== 14. THE CITY (empty motorway at dusk)
def _dusk_sky(w, h):
    """The dusk gradient shared by the skyline and the side skies: violet overhead to orange on the horizon."""
    a = np.zeros((h, w, 3), np.float32)
    for y in range(h):
        t = y / h
        a[y] = np.array((70, 70, 110)) * (1 - t) ** 1.5 + np.array((250, 150, 80)) * (1 - (1 - t) ** 1.5)
    return a


def skyline_dusk(name, w=2048, h=768):
    """A made-up city skyline far off against a dusk sky. Mapped onto a 1100 x 410 m backdrop 410 m from the camera,
    so ~13.5 px is one degree: towers stay low on the horizon (2-5 degrees) like a city some miles away, in two hazy
    layers, a handful of windows still lit. Below the base line it is dark ground."""
    a = _dusk_sky(w, h)
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    rr = random.Random(41)
    base = int(h * (1 - 0.137))          # ground level at the backdrop (z ~ 1 m)
    cx = w // 2

    def layer(col, lit, hmin, hmax, wmin, wmax, gap, spread, p_lit):
        x = 0
        while x < w:
            bw = rr.randint(wmin, wmax)
            k = max(0.0, 1.0 - abs(x + bw / 2 - cx) / spread)       # taller toward the centre of town
            bh = int(hmin + (hmax - hmin) * (k ** 1.6) * rr.uniform(0.45, 1.0))
            if rr.random() < 0.18:
                bh = int(bh * 0.5)
            top = base - bh
            d.rectangle([x, top, x + bw, h], fill=col)
            if bh > 30 and rr.random() < 0.3:                       # a stepped crown on some towers
                d.rectangle([x + bw // 3, top - rr.randint(4, 9), x + bw - bw // 3, top], fill=col)
            for wy in range(top + 3, base - 3, 4):
                for wx in range(x + 2, x + bw - 2, 4):
                    if rr.random() < p_lit:
                        d.rectangle([wx, wy, wx + 1, wy + 1], fill=lit)       # 2x2 so they survive the distance
            x += bw + rr.randint(0, gap)

    layer((92, 74, 92), (240, 200, 140), 6, 46, 10, 30, 3, 700, 0.05)       # the far layer, washed out by haze
    layer((40, 33, 46), (255, 214, 130), 3, 62, 8, 26, 12, 520, 0.09)      # the nearer towers, a few windows still lit
    # one needle tower and a pair of chimneys at the edge of town
    d.polygon([(cx + 140, base - 92), (cx + 142, base - 104), (cx + 144, base - 92), (cx + 146, base - 40),
               (cx + 138, base - 40)], fill=(40, 33, 46))
    d.rectangle([cx + 137, base - 42, cx + 147, base], fill=(40, 33, 46))
    for dx in (-560, -540):
        d.rectangle([cx + dx, base - 38, cx + dx + 4, base], fill=(52, 42, 56))
    d.rectangle([0, base, w, h], fill=(30, 27, 30))                     # dark ground under the base line
    save(name, img)


def sky_dusk(name, w=64, h=768):
    """The same dusk gradient with no city, for the sky to either side of the motorway; dark ground below the same
    base line as the skyline, so the two meet."""
    a = _dusk_sky(w, h)
    a[int(h * (1 - 0.137)):] = (30, 27, 30)
    save(name, Image.fromarray(a.astype(np.uint8)))


def road_lanes(name, w=128, h=128):
    a = np.zeros((h, w, 3), np.float32)
    a[:] = (58, 58, 60)
    a *= (0.82 + 0.3 * noise(w, h, 3.0, 4))[..., None]
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    for x in (0, w // 2):
        for y in range(0, h, 32):
            d.rectangle([x, y, x + 2, y + 16], fill=(210, 210, 200))
    save(name, img)


def gantry_sign(name, w=256, h=96):
    img = Image.new("RGB", (w, h), (20, 100, 60))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, w - 4, h - 4], outline=(240, 240, 240), width=2)
    d.text((14, 8), "CITY CENTRE", font=font("arialbd.ttf", 24), fill=(255, 255, 255))
    d.text((14, 40), "NORTHGATE  9", font=font("arialbd.ttf", 20), fill=(255, 255, 255))
    d.polygon([(220, 24), (236, 44), (226, 44), (226, 70), (214, 70), (214, 44), (204, 44)], fill=(255, 255, 255))
    d.text((14, 68), "M7", font=font("arialbd.ttf", 18), fill=(250, 210, 30))
    save(name, img)


def billboard(name, w=256, h=128):
    img = Image.new("RGB", (w, h), (240, 230, 200))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 60], fill=(40, 120, 190))
    d.ellipse([170, 8, 230, 68], fill=(255, 220, 90))
    d.text((12, 10), "SOLVA", font=font("arialbd.ttf", 34), fill=(255, 255, 255))
    d.text((12, 66), "HOLIDAYS 97", font=font("arialbd.ttf", 26), fill=(40, 120, 190))
    # torn off panel and a sprayed word over the rest
    d.polygon([(150, 70), (256, 50), (256, 128), (120, 128)], fill=(90, 86, 80))
    d.text((20, 96), "GOODBYE", font=font("Inkfree.ttf|segoepr.ttf", 26), fill=(200, 20, 20))
    save(name, img)


def sign_motel(name, w=128, h=64):
    img = Image.new("RGB", (w, h), (12, 10, 14))
    d = ImageDraw.Draw(img)
    d.text((10, 4), "MOTEL", font=font("arialbd.ttf", 30), fill=(255, 70, 120))
    d.text((20, 40), "VACANCY", font=font("arialbd.ttf", 16), fill=(120, 230, 255))
    save(name, img)


def concrete_hwy(name, size=128):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (128, 126, 120)
    a *= (0.8 + 0.3 * noise(size, size, 2.0, 4))[..., None]
    a[::40] *= 0.7
    save(name, a)


def sheet_png(names, path):
    ims = [Image.open(os.path.join(OUT, n)).convert("RGB") for n in names]
    W = 6
    cell = 160
    rows = (len(ims) + W - 1) // W
    s = Image.new("RGB", (W * cell, rows * cell), (60, 0, 60))
    for i, im in enumerate(ims):
        im.thumbnail((cell - 4, cell - 4))
        s.paste(im, ((i % W) * cell + 2, (i // W) * cell + 2))
    s.save(path)


def main():
    made = []

    def m(fn, name, *a, **k):
        fn(name, *a, **k)
        made.append(name)

    m(terrazzo, "evs_terrazzo.png")
    m(belt, "evs_belt.png")
    m(sign_reclaim, "evs_sign_reclaim.png")
    m(sign_belt, "evs_sign_belt.png")
    m(arrivals_board, "evs_arrivals.png")
    m(window_apron_day, "evs_apron_day.png")
    m(poster_tourism, "evs_poster_lake.png")
    m(tv_news, "evs_tv_news.png")
    m(flap_rows, "evs_flaps_ok.png", "ok")
    m(flap_rows, "evs_flaps_x.png", "x")
    m(flap_rows, "evs_flaps_mix.png", "mix")
    m(board_header, "evs_board_head.png")
    m(shutter, "evs_shutter.png")
    m(note_suspended, "evs_note_suspended.png")
    m(sign_checkin, "evs_sign_checkin.png")
    m(gene_screen, "evs_gene_trace.png")
    m(gene_frame, "evs_gene_frame.png")
    m(sign_bsl4, "evs_sign_bsl4.png")
    m(whiteboard, "evs_whiteboard.png")
    m(glass_smudge, "evs_glass_smudge.png")
    m(suit_tex, "evs_suit_yellow.png", rgb=(232, 196, 40))
    m(suit_tex, "evs_suit_blue.png", rgb=(70, 120, 200))
    m(sign_corridor_c, "evs_sign_corridor_c.png")
    m(note_overflow, "evs_note_overflow.png")
    m(blanket_red, "evs_blanket_red.png")
    m(facade, "evs_facade_a.png", lit=0.28, seed=1)
    m(facade, "evs_facade_b.png", lit=0.12, seed=2)
    m(shopfront, "evs_shopfront.png")
    m(asphalt, "evs_asphalt.png")
    m(paving, "evs_paving.png")
    m(flame, "evs_flame_a.png", seed=3)
    m(flame, "evs_flame_b.png", seed=8)
    m(smoke, "evs_smoke.png")
    m(police_side, "evs_police_side.png")
    m(curtain_dark, "evs_curtain_dark.png")
    m(ebs_card, "evs_ebs.png")
    m(wallpaper_ministry, "evs_wallpaper_min.png")
    m(ghost_frame, "evs_ghost_frame.png")
    m(crest, "evs_crest.png")
    m(flag, "evs_flag.png")
    m(note_closed, "evs_note_closed.png")
    for k in range(3):
        m(doc_scatter, f"evs_doc{k}.png", seed=k)
    m(sign_ministry, "evs_sign_ministry.png")
    m(ice, "evs_ice.png")
    m(rink_ads, "evs_rink_ads.png")
    m(scoreboard, "evs_scoreboard.png")
    m(bodybag, "evs_bodybag.png")
    for k in range(4):
        m(bag_tag, f"evs_tag{k}.png", seed=k)
    m(sign_mortuary, "evs_sign_mortuary.png")
    m(seats_tex, "evs_seats.png")
    m(sign_vaccine, "evs_sign_vaccine.png")
    m(now_serving, "evs_now_serving.png")
    m(poster_sleeve, "evs_poster_sleeve.png")
    m(vial_cap, "evs_vial_cap.png")
    m(calendar_nov, "evs_calendar_nov.png")
    m(window_dawn, "evs_window_dawn.png")
    ecg_end("evs_ecg_end")
    m(chart_obs, "evs_chart_obs.png")
    m(sign_sideroom, "evs_sign_sideroom.png")
    m(chart_polar, "evs_chart_polar.png")
    m(radio_panel, "evs_radio_panel.png")
    m(window_blizzard, "evs_window_blizzard.png")
    m(sign_station, "evs_sign_station.png")
    m(snow_streaks, "evs_snow.png")
    m(radio_log, "evs_radio_log.png")
    m(parka, "evs_parka.png")
    m(pinup_ship, "evs_pinup_ship.png")
    trial_chart("evs_trial_chart")
    m(rack_label, "evs_rack_label.png")
    m(poster_trial, "evs_poster_trial.png")
    m(whiteboard_trial, "evs_whiteboard_trial.png")
    m(skyline_dusk, "evs_skyline_dusk.png")
    m(sky_dusk, "evs_sky_dusk.png")
    m(road_lanes, "evs_road_lanes.png")
    m(gantry_sign, "evs_gantry.png")
    m(billboard, "evs_billboard.png")
    m(sign_motel, "evs_sign_motel.png")
    m(concrete_hwy, "evs_concrete_hwy.png")
    made += ["evs_ecg_end/0090.png", "evs_ecg_end/0140.png", "evs_trial_chart/0100.png", "evs_trial_chart/0170.png"]
    if "--sheet" in sys.argv:
        sheet_png(made, os.path.join(os.path.dirname(OUT.rstrip("/\\")), "ev_tex_sheet.png"))
    print("event textures ->", OUT, len(made))


if __name__ == "__main__":
    main()
