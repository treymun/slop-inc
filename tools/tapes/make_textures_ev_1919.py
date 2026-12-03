"""Paint the textures for the 1919 event films (troopship hold, field laboratory, harbour checkpoint, serum laboratory,
church hospital, demobilisation camp, abandoned headquarters, war graves, inoculation, the last trench).

Run:  python tools/tapes/make_textures_ev_1919.py [out_dir]
Writes evf_*.png into art_src/tapes/tex (the prefix keeps them apart from the 1997 event tapes). Same rules as
make_textures_1919.py: everything generated, small and crunchy, every name and sign made up or period-generic.
Seeded, so a re-run gives the same pixels.
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "art_src", "tapes", "tex")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1918)
random.seed(1918)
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
        acc += amp * np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255.0
        tot += amp
        amp *= 0.5
    return acc / tot


def tnoise(w, h, scale=1.0, octaves=3):
    """Seamless noise: each octave is a tiled random grid resampled from the middle of a 2x2 tile."""
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        g = max(2, int(4 * scale * 2 ** o))
        grid = rng.random((g, g)).astype(np.float32)
        big = np.tile(grid, (2, 2))
        img = Image.fromarray((big * 255).astype(np.uint8)).resize((w * 2, h * 2), Image.BICUBIC)
        acc += amp * np.asarray(img, np.float32)[h // 2:h // 2 + h, w // 2:w // 2 + w] / 255.0
        tot += amp
        amp *= 0.5
    return acc / tot


def save(name, arr, mode=None):
    if isinstance(arr, np.ndarray):
        arr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode) if mode else Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    arr.save(os.path.join(OUT, name))


def fill(w, h, rgb, n=None, amt=0.25):
    a = np.zeros((h, w, 3), np.float32)
    a[...] = np.array(rgb, np.float32)
    if n is not None:
        a *= (1.0 + (n[..., None] - 0.5) * 2.0 * amt)
    return a


def centred(d, w, y, text, f, fill_, jitter=0):
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2 + (random.randint(-jitter, jitter) if jitter else 0), y), text, font=f, fill=fill_)


# ---------------------------------------------------------------------------------------- 1 troopship hold
def hull():
    """Riveted iron plating painted cream (troop decks were painted pale), seams, rivet rows, rust weeping from the
    rivets and condensation streaks. Tiles every 1.2 m: two plate strakes high, one butt seam."""
    s = 128
    a = fill(s, s, (196, 188, 166), tnoise(s, s, 1.5, 4), 0.12)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for y in (0, 64):
        d.line([(0, y + 1), (s, y + 1)], fill=(120, 112, 96), width=2)          # strake seam (lap)
        d.line([(0, y + 3), (s, y + 3)], fill=(222, 216, 198), width=1)          # the lit edge of the lap
    d.line([(90, 0), (90, 64)], fill=(126, 118, 100), width=2)                  # butt seams, staggered
    d.line([(26, 64), (26, s)], fill=(126, 118, 100), width=2)
    for y in (6, 58, 70, 122):
        for x in range(4, s, 8):
            d.ellipse([x - 1, y - 1, x + 2, y + 2], fill=(150, 140, 118))
            d.point((x, y - 1), fill=(228, 222, 204))
    a = np.asarray(img, np.float32)
    # rust weeping down from the rivet lines and condensation runs
    for _ in range(14):
        x = random.randint(0, s - 1)
        y0 = random.choice((7, 59, 71, 123)) % s
        ln = random.randint(10, 46)
        for k in range(ln):
            yy = (y0 + k) % s
            fade = (1 - k / ln) * random.uniform(0.25, 0.5)
            a[yy, x] = a[yy, x] * (1 - fade) + np.array((112, 66, 36)) * fade
            if random.random() < 0.5:
                a[yy, (x + 1) % s] = a[yy, (x + 1) % s] * (1 - fade * 0.5) + np.array((112, 66, 36)) * fade * 0.5
    damp = np.clip((tnoise(s, s, 1.0, 3) - 0.62) * 3.0, 0, 1)
    a *= (1.0 - 0.22 * damp)[..., None]
    save("evf_hull.png", a)


def deck():
    """Ship's deck planking running fore and aft, black caulking, scuffed by boots."""
    s = 128
    a = fill(s, s, (126, 104, 76), tnoise(s, s, 2.5, 4), 0.25)
    for x in range(0, s, 16):
        a[:, x:x + 1] = (40, 32, 24)
        off = random.randint(0, s)
        a[off % s, x:x + 16] *= 0.6                                              # plank butt
    grain = np.sin(np.arange(s)[None, :] * 1.7 + tnoise(s, s, 4, 2) * 9.0)
    a *= (0.92 + 0.08 * grain)[..., None]
    save("evf_deck.png", a)


def stencil_deck():
    w, h = 256, 96
    a = fill(w, h, (196, 188, 166), noise(w, h, 2, 3), 0.1)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    centred(d, w, 8, "TROOP DECK C", font("STENCIL.TTF|impact.ttf", 33), (34, 30, 26))
    centred(d, w, 54, "120 MEN", font("STENCIL.TTF|impact.ttf", 30), (34, 30, 26))
    arr = np.asarray(img, np.float32)
    arr *= (0.86 + 0.2 * noise(w, h, 5, 2))[..., None]                            # paint worn through
    save("evf_stencil_deck.png", arr)


def porthole():
    """What a porthole sees: bright sky, a hard horizon, a grey sea with whitecaps. Tall, so the material can slide the
    horizon up and down as the ship rolls."""
    w, h = 64, 256
    a = np.zeros((h, w, 3), np.float32)
    t = np.linspace(0, 1, h)[:, None]
    sky = np.array((250, 250, 246), np.float32) * (1 - 0.12 * t)[..., None] * np.ones((1, w, 1))
    sea = np.array((96, 102, 104), np.float32) * (0.9 + 0.2 * noise(w, h, 3, 3))[..., None]
    caps = (noise(w, h, 8, 2) > 0.7)[..., None] * 60
    hor = h // 2
    a[:hor] = sky[:hor]
    a[hor:] = (sea + caps)[hor:]
    a[hor - 1:hor + 1] = (200, 202, 198)
    save("evf_porthole.png", a)


# ---------------------------------------------------------------------------------------- 2 field laboratory
def ledger():
    """The medical officer's case book: ruled foolscap, red margin, his notes in ink. The last line is written on in
    the film (the geometry draws the underline)."""
    w, h = 320, 240
    a = fill(w, h, (226, 218, 192), noise(w, h, 2, 3), 0.08)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for y in range(28, h, 26):
        d.line([(0, y), (w, y)], fill=(150, 160, 178), width=1)
    d.line([(40, 0), (40, h)], fill=(170, 70, 60), width=2)
    hand = font("LHANDW.TTF|Inkfree.ttf|BRADHITC.TTF", 19)
    ink = (34, 30, 48)
    d.text((46, 4), "Ward 4.  31 cases", font=hand, fill=ink)
    d.text((46, 30), "since Tuesday.", font=hand, fill=ink)
    d.text((46, 56), "Lungs filling, lips", font=hand, fill=ink)
    d.text((46, 82), "and ears blue.", font=hand, fill=ink)
    d.text((46, 108), "Dead within 2 days.", font=hand, fill=ink)
    big = font("LHANDW.TTF|Inkfree.ttf|BRADHITC.TTF", 30)
    d.text((44, 146), "NOT INFLUENZA", font=big, fill=(20, 18, 34))
    arr = np.asarray(img, np.float32)
    arr *= (0.92 + 0.1 * noise(w, h, 1, 2))[..., None]
    save("evf_ledger.png", arr)


def case_chart():
    """A temperature chart pinned to the tent pole: a ruled grid and a line that climbs off the top."""
    w, h = 96, 128
    a = fill(w, h, (222, 214, 190), noise(w, h, 2, 2), 0.08)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.text((8, 4), "TEMP.", font=font("timesbd.ttf|arialbd.ttf", 16), fill=(30, 26, 22))
    for x in range(8, w - 6, 10):
        d.line([(x, 26), (x, h - 8)], fill=(170, 160, 140))
    for y in range(26, h - 6, 10):
        d.line([(8, y), (w - 8, y)], fill=(170, 160, 140))
    pts = [(8, 100), (18, 96), (28, 84), (38, 88), (48, 64), (58, 56), (68, 40), (78, 30), (88, 26)]
    d.line(pts, fill=(30, 24, 30), width=3)
    save("evf_casechart.png", np.asarray(img, np.float32))


# ---------------------------------------------------------------------------------------- 3 harbour checkpoint
def sign_quarantine():
    w, h = 256, 176
    a = fill(w, h, (226, 222, 210), noise(w, h, 3, 3), 0.1)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle([4, 4, w - 5, h - 5], outline=(28, 24, 22), width=5)
    centred(d, w, 12, "QUARANTINE", font("impact.ttf|arialbd.ttf", 48), (24, 20, 18))
    centred(d, w, 76, "NO ADMITTANCE", font("impact.ttf|arialbd.ttf", 32), (24, 20, 18))
    centred(d, w, 122, "BY ORDER", font("timesbd.ttf|arialbd.ttf", 34), (24, 20, 18))
    arr = np.asarray(img, np.float32)
    # rain streaks and rust from the bolts
    for _ in range(40):
        x = random.randint(6, w - 6)
        y0 = random.randint(6, h // 2)
        arr[y0:y0 + random.randint(10, 60), x] *= 0.86
    for bx in (16, w - 16):
        arr[14:40, bx - 1:bx + 2] = arr[14:40, bx - 1:bx + 2] * 0.6 + np.array((110, 60, 30)) * 0.4
    save("evf_sign_quarantine.png", arr)


def harbour():
    """The harbour in the mist behind the checkpoint: a steamer with two funnels and masts, a crane, warehouse roofs
    (RGBA silhouettes; the mist does the rest)."""
    w, h = 512, 160
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = 136
    c1 = (70, 72, 74, 255)
    # warehouses
    for x0, x1, top in ((0, 120, 100), (130, 210, 108), (420, 512, 96)):
        d.polygon([(x0, base), (x0, top), ((x0 + x1) // 2, top - 16), (x1, top), (x1, base)], fill=c1)
    # the steamer
    d.polygon([(200, base), (214, 112), (400, 112), (408, base)], fill=c1)
    d.rectangle([250, 98, 360, 112], fill=c1)
    for fx in (276, 322):
        d.rectangle([fx, 62, fx + 14, 100], fill=c1)
        d.rectangle([fx - 1, 60, fx + 15, 66], fill=(50, 52, 54, 255))
    for mx in (232, 384):
        d.line([(mx, 112), (mx, 30)], fill=c1, width=3)
        d.line([(mx - 14, 46), (mx + 14, 46)], fill=c1, width=2)
    d.line([(232, 32), (384, 32)], fill=c1, width=1)
    # a crane
    d.line([(150, base), (150, 40)], fill=c1, width=5)
    d.line([(150, 44), (196, 70)], fill=c1, width=3)
    d.line([(196, 70), (196, 96)], fill=c1, width=1)
    d.rectangle([0, base, w, h], fill=c1)
    img.save(os.path.join(OUT, "evf_harbour.png"))


def cobbles():
    s = 128
    a = fill(s, s, (92, 88, 82), tnoise(s, s, 2, 3), 0.2)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for row in range(8):
        y = row * 16
        off = 8 if row % 2 else 0
        for col in range(9):
            x = col * 16 - off
            c = random.randint(78, 120)
            d.rounded_rectangle([x + 1, y + 1, x + 15, y + 15], radius=4, fill=(c, c - 3, c - 8), outline=(40, 38, 34))
    a = np.asarray(img, np.float32)
    wet = np.clip((tnoise(s, s, 1, 3) - 0.55) * 4, 0, 1)
    a = a * (1 - 0.35 * wet[..., None])
    save("evf_cobbles.png", a)


# ---------------------------------------------------------------------------------------- 4 serum laboratory
def lab_tiles():
    s = 128
    a = fill(s, s, (214, 212, 202), tnoise(s, s, 2, 3), 0.06)
    for k in range(0, s, 16):
        a[k:k + 1, :] = (120, 116, 106)
        a[:, k:k + 1] = (120, 116, 106)
    grime = np.clip((tnoise(s, s, 1.2, 3) - 0.5) * 2, 0, 1)
    a *= (1 - 0.2 * grime)[..., None]
    save("evf_tiles.png", a)


def lab_window():
    """A tall laboratory window: small panes in glazing bars, a pale sky and the roofs and a chimney across the street."""
    w, h = 128, 256
    a = np.zeros((h, w, 3), np.float32)
    t = np.linspace(0, 1, h)[:, None, None]
    a[...] = np.array((246, 246, 240), np.float32) * (1 - 0.1 * t)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    roof = 176
    d.polygon([(0, h), (0, roof), (40, roof - 18), (80, roof), (128, roof - 8), (128, h)], fill=(150, 148, 142))
    d.rectangle([92, roof - 46, 102, roof], fill=(140, 138, 132))
    for x in range(0, w + 1, 32):
        d.rectangle([x - 3, 0, x + 3, h], fill=(70, 62, 52))
    for y in range(0, h + 1, 42):
        d.rectangle([0, y - 3, w, y + 3], fill=(70, 62, 52))
    save("evf_lab_window.png", np.asarray(img, np.float32))


def chalkboard():
    w, h = 256, 160
    a = fill(w, h, (40, 44, 40), noise(w, h, 2, 3), 0.25)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    chalk = (236, 236, 226)
    # drawn twice, a pixel apart: thick chalk strokes that survive 320 x 240
    for dx, dy in ((0, 0), (1, 0), (0, 1)):
        d.text((12 + dx, 6 + dy), "SERUM No. 9", font=font("impact.ttf|arialbd.ttf", 40), fill=chalk)
        d.text((12 + dx, 58 + dy), "B. INFLUENZAE ?", font=font("BRADHITC.TTF|Inkfree.ttf", 28), fill=chalk)
    # a few drawn bacilli and a dish
    for k in range(7):
        x, y = 176 + random.randint(-30, 50), 106 + random.randint(-14, 30)
        d.line([(x, y), (x + 10, y + random.randint(-4, 4))], fill=chalk, width=3)
    d.ellipse([20, 104, 90, 150], outline=chalk, width=2)
    arr = np.asarray(img, np.float32)
    smudge = noise(w, h, 3, 2)
    arr = arr * 0.85 + np.array((120, 122, 116)) * 0.15 * smudge[..., None]
    save("evf_chalkboard.png", arr)


# ---------------------------------------------------------------------------------------- 5 church hospital
def stone():
    s = 128
    a = fill(s, s, (168, 160, 144), tnoise(s, s, 2, 4), 0.16)
    for row in range(4):
        y = row * 32
        a[y:y + 2, :] = (96, 90, 80)
        off = 32 if row % 2 else 0
        for x in range(off, s + 64, 64):
            a[y:y + 32, x % s:(x % s) + 2] = (96, 90, 80)
    soot = np.clip((tnoise(s, s, 1, 3) - 0.45) * 2.0, 0, 1)
    a *= (1 - 0.18 * soot)[..., None]
    save("evf_stone.png", a)


def flags():
    s = 128
    a = fill(s, s, (138, 132, 120), tnoise(s, s, 2, 3), 0.18)
    for k in range(0, s, 64):
        a[k:k + 2, :] = (70, 66, 60)
    for row in range(2):
        off = 32 if row else 0
        for x in range(off, s + 64, 64):
            a[row * 64:row * 64 + 64, x % s:(x % s) + 2] = (70, 66, 60)
    save("evf_flags.png", a)


def lancet():
    """Leaded lights of a tall pointed window: pale quarries in diamond leading, a few darker panes (RGBA so the
    pointed head can be cut out)."""
    w, h = 64, 192
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # pointed arch outline
    pts = [(2, h - 1), (2, 60)]
    for k in range(11):
        a = math.pi * k / 10
        pts.append((w / 2 - (w / 2 - 2) * math.cos(a), 60 - 56 * math.sin(a) ** 0.8))
    pts += [(w - 3, 60), (w - 3, h - 1)]
    d.polygon(pts, fill=(236, 236, 228, 255))
    q = np.asarray(img, np.float32)
    a = q.copy()
    yy, xx = np.mgrid[0:h, 0:w]
    lead = (((xx + yy) % 14) < 2) | (((xx - yy) % 14) < 2)
    shade = 0.8 + 0.25 * noise(w, h, 4, 2)
    a[..., :3] *= shade[..., None]
    a[lead & (q[..., 3] > 0), :3] = (60, 58, 54)
    a[(np.abs(xx - w / 2) < 1.5) & (q[..., 3] > 0), :3] = (50, 48, 44)           # mullion
    save("evf_lancet.png", a, "RGBA")


def hymn_board():
    w, h = 96, 160
    a = fill(w, h, (70, 46, 28), noise(w, h, 3, 3), 0.25)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, w - 4, h - 4], outline=(110, 80, 50), width=4)
    f = font("timesbd.ttf|georgiab.ttf", 32)
    for k, n in enumerate(("165", "372", "23")):
        centred(d, w, 14 + k * 46, n, f, (228, 222, 204))
    save("evf_hymn.png", np.asarray(img, np.float32))


# ---------------------------------------------------------------------------------------- 6 demobilisation camp
def weatherboard():
    s = 128
    a = fill(s, s, (74, 62, 50), tnoise(s, s, 2.5, 3), 0.22)
    for y in range(0, s, 16):
        a[y:y + 2, :] *= 0.45
        a[y + 2:y + 4, :] *= 1.15
    save("evf_weatherboard.png", a)


def camp_signs():
    w, h = 192, 64
    a = fill(w, h, (196, 188, 168), noise(w, h, 2, 3), 0.1)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    centred(d, w, 6, "CANTEEN", font("impact.ttf|arialbd.ttf", 44), (30, 26, 22))
    save("evf_sign_canteen.png", np.asarray(img, np.float32))
    # chalked on a hut wall (RGBA overlay)
    w, h = 256, 96
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((8, 2), "WHEN DO", font=font("BRADHITC.TTF|Inkfree.ttf", 40), fill=(226, 222, 210, 255))
    d.text((30, 46), "WE SAIL?", font=font("BRADHITC.TTF|Inkfree.ttf", 40), fill=(226, 222, 210, 255))
    arr = np.asarray(img, np.float32)
    arr[..., 3] *= (0.6 + 0.4 * noise(w, h, 6, 2))
    save("evf_chalk_sail.png", arr, "RGBA")


# ---------------------------------------------------------------------------------------- 7 abandoned headquarters
def wallpaper():
    """Faded French damask in a requisitioned chateau, damp-stained near the floor."""
    s = 128
    a = fill(s, s, (150, 138, 112), tnoise(s, s, 2, 3), 0.1)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for cx in (32, 96):
        for cy in (32, 96):
            ox = 32 if cy == 96 else 0
            x = (cx + ox) % s
            for dx in (-s, 0, s):
                d.ellipse([x + dx - 10, cy - 16, x + dx + 10, cy + 16], outline=(118, 106, 82), width=3)
                d.line([(x + dx, cy - 22), (x + dx, cy + 22)], fill=(118, 106, 82), width=2)
                d.ellipse([x + dx - 4, cy - 4, x + dx + 4, cy + 4], fill=(124, 112, 88))
    for x in range(0, s, 32):
        d.line([(x + 16, 0), (x + 16, s)], fill=(138, 126, 100), width=1)
    save("evf_wallpaper.png", np.asarray(img, np.float32))


def wall_map():
    """The staff map: a made-up coast and rivers, the front drawn in heavy pencil, squared grid, a title block."""
    w, h = 256, 192
    a = fill(w, h, (214, 204, 172), noise(w, h, 2, 3), 0.1)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # sea on the left
    pts = [(0, 0), (60, 0)]
    y = 0
    x = 60
    while y < h:
        y += 12
        x += random.randint(-10, 10)
        pts.append((x, y))
    pts += [(0, h)]
    d.polygon(pts, fill=(168, 176, 172))
    for gx in range(0, w, 32):
        d.line([(gx, 0), (gx, h)], fill=(170, 160, 130))
    for gy in range(0, h, 32):
        d.line([(0, gy), (w, gy)], fill=(170, 160, 130))
    # rivers
    for x0 in (90, 170):
        p, yy, xx = [], 0, x0
        while yy < h:
            p.append((xx, yy))
            yy += 10
            xx += random.randint(-8, 8)
        d.line(p, fill=(96, 110, 130), width=2)
    # towns
    for _ in range(9):
        tx, ty = random.randint(80, w - 20), random.randint(10, h - 30)
        d.rectangle([tx, ty, tx + 5, ty + 5], fill=(60, 50, 40))
    # the front line: a heavy zig-zag, then a second line far back (the retreat)
    for col, x0, wd in (((40, 30, 30), 140, 4), ((40, 30, 30), 110, 2)):
        p, yy = [], 0
        while yy <= h:
            p.append((x0 + random.randint(-12, 12), yy))
            yy += 16
        d.line(p, fill=col, width=wd)
    d.rectangle([w - 92, h - 34, w - 6, h - 6], fill=(226, 218, 190), outline=(40, 34, 28), width=2)
    d.text((w - 86, h - 30), "SECTOR MAP", font=font("timesbd.ttf|arialbd.ttf", 12), fill=(30, 26, 20))
    d.text((w - 86, h - 17), "SHEET 12", font=font("times.ttf|arial.ttf", 11), fill=(30, 26, 20))
    save("evf_wallmap.png", np.asarray(img, np.float32) * (0.88 + 0.16 * noise(w, h, 1, 2))[..., None])


def papers():
    """A typed signal form, a telegram and a page of orders, for the strewn desk and floor."""
    w, h = 96, 128
    for name, title in (("evf_paper_signal.png", "SIGNAL"), ("evf_paper_orders.png", "ORDERS")):
        a = fill(w, h, (226, 220, 200), noise(w, h, 2, 2), 0.1)
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        d.text((8, 6), title, font=font("courbd.ttf|arialbd.ttf", 16), fill=(30, 26, 22))
        d.line([(8, 26), (w - 8, 26)], fill=(60, 50, 40))
        y = 32
        while y < h - 10:
            ln = random.randint(30, w - 20)
            d.line([(8, y), (8 + ln, y)], fill=(70, 64, 58), width=2)
            y += 8
        save(name, np.asarray(img, np.float32))
    # Morse inker tape: a paper ribbon of dots and dashes
    w, h = 256, 16
    a = fill(w, h, (222, 214, 190), noise(w, h, 3, 2), 0.08)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    x = 4
    while x < w - 10:
        ln = random.choice((3, 3, 10))
        d.rectangle([x, 6, x + ln, 9], fill=(40, 40, 60))
        x += ln + random.choice((4, 4, 10))
    save("evf_tape.png", np.asarray(img, np.float32))


# ---------------------------------------------------------------------------------------- 8 war graves
def cross_wood():
    s = 64
    a = fill(s, s, (214, 208, 192), tnoise(s, s, 3, 3), 0.1)
    grain = np.sin(np.arange(s)[:, None] * 0.9 + tnoise(s, s, 3, 2) * 6)
    a *= (0.93 + 0.07 * grain)[..., None]
    save("evf_cross.png", a)


def coffin_wood():
    s = 128
    a = fill(s, s, (166, 134, 92), tnoise(s, s, 2, 3), 0.2)
    for y in range(0, s, 32):
        a[y:y + 1, :] = (70, 54, 36)
    grain = np.sin(np.arange(s)[:, None] * 1.3 + tnoise(s, s, 3, 2) * 8)
    a *= (0.9 + 0.1 * grain)[..., None]
    save("evf_coffin.png", a)


def poplars():
    """A line of poplars and a hedge across the far side of the field (RGBA; the rain mist greys it)."""
    w, h = 512, 192
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = 170
    c = (64, 66, 60, 255)
    pts = [(0, h), (0, base)] + [(x, base - 6 + int(4 * math.sin(x * 0.07)) + random.randint(-2, 2)) for x in range(0, w + 8, 8)] + [(w, h)]
    d.polygon(pts, fill=c)
    x = 10
    while x < w:
        th = random.randint(80, 150)
        wd = random.randint(9, 14)
        d.polygon([(x - wd, base - 4), (x - wd * 0.7, base - th * 0.6), (x, base - th), (x + wd * 0.7, base - th * 0.6), (x + wd, base - 4)], fill=c)
        x += random.randint(22, 40)
    d.rectangle([380, base - 34, 440, base], fill=c)                           # a barn
    d.polygon([(376, base - 34), (410, base - 54), (444, base - 34)], fill=c)
    img.save(os.path.join(OUT, "evf_poplars.png"))


# ---------------------------------------------------------------------------------------- 9 inoculation
def sign_inoculation():
    w, h = 256, 96
    a = fill(w, h, (204, 198, 182), noise(w, h, 2, 3), 0.1)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    centred(d, w, 4, "INOCULATION", font("impact.ttf|arialbd.ttf", 44), (30, 26, 22))
    centred(d, w, 56, "FALL IN HERE", font("timesbd.ttf|arialbd.ttf", 28), (30, 26, 22))
    save("evf_sign_inoculation.png", np.asarray(img, np.float32) * (0.88 + 0.16 * noise(w, h, 4, 2))[..., None])


# ---------------------------------------------------------------------------------------- 10 the last trench
def sky_dawn():
    w, h = 512, 256
    yy = np.linspace(0, 1, h)[:, None, None]
    top, bottom = np.array((96, 100, 112), np.float32), np.array((226, 206, 178), np.float32)
    a = np.repeat(top * (1 - yy) + bottom * yy ** 0.8, w, 1)
    c = noise(w, h, 1.0, 5)
    streak = np.clip((noise(w, h, 2.0, 3) - 0.5) * 3, 0, 1) * (yy[..., 0] > 0.3) * (yy[..., 0] < 0.8)
    a = a * (1 - 0.25 * streak[..., None]) + (c[..., None] - 0.5) * 18
    band = np.exp(-((np.linspace(0, 1, h) - 0.9) / 0.08) ** 2)[:, None, None]
    a += band * np.array((40, 30, 12), np.float32)
    save("evf_sky_dawn.png", a)


def record():
    """A shellac record seen from above: grooves, a pale paper label."""
    s = 128
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    r = np.hypot(xx - s / 2 + 0.5, yy - s / 2 + 0.5) / (s / 2)
    a = np.zeros((s, s, 3), np.float32)
    a[...] = 22
    a += (np.sin(r * 160) * 6)[..., None]
    lab = r < 0.34
    a[lab] = (196, 184, 150)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    centred(d, s, s // 2 - 14, "WALTZ", font("timesbd.ttf|arialbd.ttf", 12), (40, 30, 20))
    d.ellipse([s / 2 - 2, s / 2 - 2, s / 2 + 2, s / 2 + 2], fill=(10, 10, 10))
    d.line([(s / 2 - 14, s / 2 + 8), (s / 2 + 14, s / 2 + 8)], fill=(60, 44, 30), width=1)
    save("evf_record.png", np.asarray(img, np.float32))


def envelope():
    w, h = 96, 64
    a = fill(w, h, (214, 204, 176), noise(w, h, 2, 2), 0.12)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle([w - 22, 4, w - 6, 22], fill=(150, 70, 60))
    hand = font("LHANDW.TTF|Inkfree.ttf", 10)
    d.text((14, 26), "Mrs. A. Wren", font=hand, fill=(40, 36, 60))
    d.text((14, 38), "12 Mill Lane", font=hand, fill=(40, 36, 60))
    d.line([(0, 0), (w // 2, h // 2 - 6), (w, 0)], fill=(170, 160, 136))
    save("evf_envelope.png", np.asarray(img, np.float32))


def letter():
    """A letter home lying open in the mud: a few lines of pencil, the rest smudged (names made up)."""
    w, h = 96, 128
    a = fill(w, h, (218, 210, 184), noise(w, h, 2, 2), 0.12)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    hand = font("LHANDW.TTF|Inkfree.ttf", 10)
    ink = (60, 56, 64)
    d.text((6, 6), "My dear Nell,", font=hand, fill=ink)
    for i, ln in enumerate(["They say we are", "home by spring.", "Kiss the boy", "for me.", "", "Your loving", "   Tom"]):
        d.text((8, 22 + i * 13), ln, font=hand, fill=ink)
    arr = np.asarray(img, np.float32)
    mud = np.clip((noise(w, h, 3, 3) - 0.55) * 4, 0, 1)
    arr = arr * (1 - 0.6 * mud[..., None]) + np.array((70, 58, 44)) * 0.6 * mud[..., None]
    save("evf_letter.png", arr)


def sky_summer():
    """A fair late-summer sky: pale at the horizon, small fair-weather clouds."""
    w, h = 512, 256
    yy = np.linspace(0, 1, h)[:, None, None]
    top, bottom = np.array((150, 170, 196), np.float32), np.array((226, 228, 222), np.float32)
    a = np.repeat(top * (1 - yy) + bottom * yy ** 0.7, w, 1)
    c = noise(w, h, 2.0, 5)
    cloud = np.clip((c - 0.56) * 5.0, 0, 1) * (yy[..., 0] < 0.75)
    a = a * (1 - cloud[..., None]) + np.array((244, 242, 236), np.float32) * cloud[..., None]
    save("evf_sky_summer.png", a)


# ---------------------------------------------------------------------------------------- 11 the first death
def calendar():
    """A shop calendar on the farmhouse wall, the month torn to November (made-up merchant)."""
    w, h = 96, 128
    a = fill(w, h, (222, 212, 186), noise(w, h, 2, 2), 0.1)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle([4, 4, w - 5, 40], fill=(120, 50, 40))
    centred(d, w, 8, "NOVEMBRE", font("timesbd.ttf|arialbd.ttf", 15), (232, 222, 196))
    centred(d, w, 24, "1918", font("timesbd.ttf|arialbd.ttf", 14), (232, 222, 196))
    f = font("arial.ttf", 9)
    for r in range(5):
        for c in range(7):
            n = r * 7 + c - 4
            if 1 <= n <= 30:
                d.text((8 + c * 12, 48 + r * 14), str(n), font=f, fill=(40, 34, 30))
    d.text((8, 116), "Moulin Bastide", font=font("ariali.ttf|arial.ttf", 9), fill=(80, 60, 50))
    save("evf_calendar.png", np.asarray(img, np.float32))


# ---------------------------------------------------------------------------------------- 12 last port (lighthouse)
def logbook():
    """The keeper's log open on the lamp-room table: ruled columns, his last entries."""
    w, h = 256, 192
    a = fill(w, h, (224, 216, 190), noise(w, h, 2, 3), 0.08)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for y in range(30, h, 22):
        d.line([(0, y), (w, y)], fill=(150, 160, 178), width=1)
    for x in (52, 150):
        d.line([(x, 0), (x, h)], fill=(170, 70, 60), width=1)
    d.text((6, 6), "TIME", font=font("timesbd.ttf|arialbd.ttf", 14), fill=(40, 34, 30))
    d.text((60, 6), "REMARKS", font=font("timesbd.ttf|arialbd.ttf", 14), fill=(40, 34, 30))
    hand = font("LHANDW.TTF|Inkfree.ttf|BRADHITC.TTF", 15)
    ink = (34, 30, 48)
    rows = [("2.10", "Fog. Lamp lit"), ("3.40", "Fever again"), ("4.15", "Steamer sighted"), ("", "no signal")]
    for i, (t, r) in enumerate(rows):
        d.text((8, 34 + i * 22), t, font=hand, fill=ink)
        d.text((58, 34 + i * 22), r, font=hand, fill=ink)
    save("evf_logbook.png", np.asarray(img, np.float32) * (0.92 + 0.1 * noise(w, h, 1, 2))[..., None])


def sea_fog():
    """The view out of the lamp room: grey sea under fog, a darker band of swell toward the horizon."""
    w, h = 512, 192
    yy = np.linspace(0, 1, h)[:, None, None]
    a = np.repeat(np.array((196, 198, 196), np.float32) * (1 - yy * 0.35), w, 1)
    swell = noise(w, h, 3.0, 4)
    sea = np.repeat(yy[..., 0] > 0.55, w, 1)
    a[sea] = a[sea] * (0.78 + 0.18 * swell[sea][..., None])
    save("evf_sea_fog.png", a)


# ---------------------------------------------------------------------------------------- 13 volunteers (schoolroom)
def chalk_school():
    """The schoolroom blackboard turned over to the trial: a title and a tally of volunteers."""
    w, h = 320, 160
    a = fill(w, h, (38, 42, 38), noise(w, h, 2, 3), 0.25)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    chalk = (236, 236, 226)
    for dx, dy in ((0, 0), (1, 0), (0, 1)):
        d.text((14 + dx, 6 + dy), "VOLUNTEERS", font=font("impact.ttf|arialbd.ttf", 46), fill=chalk)
        d.text((16 + dx, 64 + dy), "Serum - 2nd trial", font=font("BRADHITC.TTF|Inkfree.ttf", 26), fill=chalk)
    # a tally: five-bar gates
    x = 20
    for g in range(5):
        for k in range(4):
            d.line([(x + k * 7, 112), (x + k * 7, 146)], fill=chalk, width=3)
        d.line([(x - 4, 140), (x + 26, 116)], fill=chalk, width=3)
        x += 42
    arr = np.asarray(img, np.float32)
    arr = arr * 0.85 + np.array((120, 122, 116)) * 0.15 * noise(w, h, 3, 2)[..., None]
    save("evf_chalk_school.png", arr)


def ledger_trial():
    """The trial register: names, temperatures, a column of ticks (names made up)."""
    w, h = 320, 240
    a = fill(w, h, (226, 218, 192), noise(w, h, 2, 3), 0.08)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for y in range(32, h, 26):
        d.line([(0, y), (w, y)], fill=(150, 160, 178), width=1)
    for x in (150, 230):
        d.line([(x, 0), (x, h)], fill=(170, 70, 60), width=2)
    hd = font("timesbd.ttf|arialbd.ttf", 18)
    d.text((8, 6), "NAME", font=hd, fill=(40, 34, 30))
    d.text((156, 6), "TEMP.", font=hd, fill=(40, 34, 30))
    hand = font("LHANDW.TTF|Inkfree.ttf|BRADHITC.TTF", 19)
    ink = (34, 30, 48)
    rows = [("Pte. Abel", "98.6"), ("Pte. Coombe", "99.0"), ("Cpl. Dene", "98.4"), ("Pte. Ewart", "98.8"), ("Pte. Fry", "98.6"),
            ("Pte. Gale", "98.6"), ("L/Cpl. Hart", "")]
    for i, (nm, t) in enumerate(rows):
        y = 36 + i * 26
        d.text((8, y), nm, font=hand, fill=ink)
        d.text((158, y), t, font=hand, fill=ink)
        if t:
            d.line([(250, y + 14), (258, y + 22), (276, y + 2)], fill=ink, width=3)
    save("evf_ledger_trial.png", np.asarray(img, np.float32) * (0.92 + 0.1 * noise(w, h, 1, 2))[..., None])


# ---------------------------------------------------------------------------------------- 14 empty streets
def _poster(name, w, h, lines, bg=(214, 206, 182), tear=0.0, seed=0):
    rr = random.Random(seed)
    a = fill(w, h, bg, noise(w, h, 2, 3), 0.12)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, w - 4, h - 4], outline=(30, 26, 22, 255), width=3)
    for (y, text, fname, size) in lines:
        centred(d, w, y, text, font(fname, size), (26, 22, 20, 255))
    arr = np.asarray(img, np.float32).copy()
    arr[..., :3] *= (0.85 + 0.2 * noise(w, h, 3, 3))[..., None]
    if tear:
        # a peeled-off corner and ragged lower edge (alpha 0 shows the brick behind)
        yy, xx = np.mgrid[0:h, 0:w]
        rag = (noise(w, h, 5, 2) - 0.5) * 30
        corner = (xx + yy * 0.9 + rag) > (w + h * 0.9) * (1 - tear)
        edge = yy > h - 6 - (noise(w, h, 6, 2)[0] * 16)[None, :]
        arr[corner | edge, 3] = 0
        for _ in range(6):
            x = rr.randint(4, w - 20)
            arr[h - rr.randint(14, 40):, x:x + rr.randint(6, 18), 3] = 0
    save(name, arr, "RGBA")


def street_posters():
    _poster("evf_poster_notice.png", 192, 256, [(10, "NOTICE", "impact.ttf|arialbd.ttf", 46), (66, "INFLUENZA", "timesbd.ttf|arialbd.ttf", 30),
                                                (110, "ALL SCHOOLS", "timesbd.ttf|arialbd.ttf", 22), (136, "CHURCHES AND", "timesbd.ttf|arialbd.ttf", 21),
                                                (162, "PICTURE HOUSES", "timesbd.ttf|arialbd.ttf", 19), (188, "CLOSED", "impact.ttf|arialbd.ttf", 34),
                                                (226, "BY ORDER", "times.ttf|arial.ttf", 16)], tear=0.1, seed=3)
    _poster("evf_poster_cover.png", 160, 224, [(14, "COVER", "impact.ttf|arialbd.ttf", 44), (64, "YOUR", "impact.ttf|arialbd.ttf", 44),
                                               (114, "COUGH", "impact.ttf|arialbd.ttf", 44), (176, "and save lives", "timesi.ttf|times.ttf", 18)],
            bg=(206, 196, 168), tear=0.16, seed=5)
    _poster("evf_poster_dance.png", 160, 208, [(12, "GRAND", "timesbd.ttf|arialbd.ttf", 30), (50, "VICTORY", "impact.ttf|arialbd.ttf", 32),
                                               (94, "DANCE", "impact.ttf|arialbd.ttf", 36), (148, "Assembly Rooms", "timesi.ttf|times.ttf", 18),
                                               (172, "POSTPONED", "impact.ttf|arialbd.ttf", 24)], bg=(196, 188, 170), tear=0.24, seed=7)


def shop_signs():
    for name, text, w in (("evf_shop_baker.png", "HOLLIS  BAKER", 384), ("evf_shop_draper.png", "ASHBY  DRAPER", 384)):
        h = 64
        a = fill(w, h, (40, 44, 38), noise(w, h, 3, 3), 0.18)
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        centred(d, w, 6, text, font("timesbd.ttf|arialbd.ttf", 44), (212, 196, 150))
        arr = np.asarray(img, np.float32) * (0.85 + 0.2 * noise(w, h, 4, 2))[..., None]
        save(name, arr)
    w, h = 128, 64
    a = fill(w, h, (222, 214, 192), noise(w, h, 2, 2), 0.08)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    centred(d, w, 6, "CLOSED", font("impact.ttf|arialbd.ttf", 36), (30, 26, 22))
    centred(d, w, 44, "until further notice", font("times.ttf|arial.ttf", 13), (30, 26, 22))
    save("evf_closed.png", np.asarray(img, np.float32))


# ---------------------------------------------------------------------------------------- 12 lighthouse lens (polish pass)
def fresnel():
    """One panel of a lighthouse's Fresnel lens: the bullseye and its concentric prism rings, a glint along each ring's
    edge, the lamp's glow at the middle (RGBA: the glass half clear), a brass edge."""
    w, h = 128, 176
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    r = np.hypot((xx - cx) / (w / 2), (yy - cy) / (w / 2))
    ph = (r * 7) % 1.0
    facet = ph ** 1.6
    glint = np.exp(-((1 - ph) / 0.09) ** 2)
    core = np.exp(-(r / 0.16) ** 2)
    lum = (0.22 + 0.35 * facet + 0.75 * glint + 0.9 * core) * (0.85 + 0.3 * noise(w, h, 2.0, 2))
    rgb = np.stack([lum * 235, lum * 228, lum * 205], -1) * np.array((0.86, 0.95, 0.93), np.float32)
    alpha = np.clip(0.38 + 0.45 * glint + 0.25 * facet + 0.5 * core, 0, 1) * 255
    edge = (xx < 3) | (xx > w - 4) | (yy < 3) | (yy > h - 4)
    rgb[edge] = (120, 92, 46)
    alpha[edge] = 255
    save("evf_fresnel.png", np.concatenate([np.clip(rgb, 0, 255), alpha[..., None]], -1), "RGBA")


def prism_band():
    """The lens's domes of prism rings above and below the drum: horizontal glass rings, each brightening to a glint
    at its edge, brass seams at the panel joins (four across the texture)."""
    w, h = 128, 96
    ph = (np.linspace(0, 1, h)[:, None] * 6) % 1.0
    gl = np.exp(-((1 - ph) / 0.08) ** 2)
    lum = np.repeat(0.25 + 0.4 * ph ** 1.5 + 0.8 * gl, w, 1) * (0.85 + 0.3 * noise(w, h, 2.0, 2))
    rgb = np.stack([lum * 230, lum * 226, lum * 205], -1) * np.array((0.86, 0.95, 0.93), np.float32)
    alpha = np.repeat(np.clip(0.35 + 0.5 * gl + 0.2 * ph, 0, 1), w, 1) * 255
    seams = (np.arange(w) % 32) < 2
    rgb[:, seams] = (110, 85, 42)
    alpha[:, seams] = 255
    save("evf_prism.png", np.concatenate([np.clip(rgb, 0, 255), alpha[..., None]], -1), "RGBA")


def main():
    hull()
    deck()
    stencil_deck()
    porthole()
    ledger()
    case_chart()
    sign_quarantine()
    harbour()
    cobbles()
    lab_tiles()
    lab_window()
    chalkboard()
    stone()
    flags()
    lancet()
    hymn_board()
    weatherboard()
    camp_signs()
    wallpaper()
    wall_map()
    papers()
    cross_wood()
    coffin_wood()
    poplars()
    sign_inoculation()
    sky_dawn()
    record()
    envelope()
    letter()
    sky_summer()
    calendar()
    logbook()
    sea_fog()
    chalk_school()
    ledger_trial()
    street_posters()
    shop_signs()
    fresnel()
    prism_band()
    print("1919 event textures done ->", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
