"""Paint the textures for the 1919-1922 real-history newsreel films (hi_* in tapes_hist_1919.json).

Run:  python tools/tapes/make_textures_hist_1919.py [out_dir]
Same rules as make_textures_1919.py: everything generated, small and crunchy (the films are 320x240 through an old-film
pass). Every name, sign and headline is made up or a period-generic slogan. All files start with "h19_".
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "art_src/tapes/tex"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1920)
random.seed(1920)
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


def tile_noise(w, h, scale=2.0, octaves=3):
    n = noise(w, h, scale, octaves)
    a = n * 0.5 + np.roll(n, w // 2, 1) * 0.25 + np.roll(n, h // 2, 0) * 0.25
    return (a - a.min()) / (a.max() - a.min() + 1e-6)


def save(name, arr):
    if isinstance(arr, np.ndarray):
        arr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    arr.save(os.path.join(OUT, name))


def shade(rgb, n, amt):
    return np.array(rgb, np.float32)[None, None, :] * (1.0 + (n[..., None] - 0.5) * 2.0 * amt)


def centred(d, text, f, cx, y, fill):
    tw = d.textlength(text, font=f)
    d.text((cx - tw / 2, y), text, font=f, fill=fill)


# ------------------------------------------------------------------ streets
def ashlar(name, rgb=(196, 186, 164), size=256, rows=6, cols=3, joint=(120, 112, 98)):
    """Dressed stone blocks (Portland stone in Whitehall, brownstone in an American street)."""
    n = tile_noise(size, size, 3.0, 4)
    a = shade(rgb, n, 0.12)
    soot = tile_noise(size, size, 1.0, 3)
    a *= (0.82 + 0.18 * soot)[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    rh = size // rows
    for r in range(rows + 1):
        d.line([(0, r * rh), (size, r * rh)], fill=joint, width=2)
        off = (size // cols // 2) if r % 2 else 0
        for c in range(cols + 1):
            x = (c * size // cols + off) % size
            d.line([(x, r * rh), (x, r * rh + rh)], fill=joint, width=2)
    save(name, img.filter(ImageFilter.SMOOTH))


def brick(name, size=128):
    n = tile_noise(size, size, 4.0, 3)
    a = np.zeros((size, size, 3), np.float32)
    bh, bw = 8, 22
    for y in range(size):
        row = y // bh
        for x in range(size):
            xx = (x + (bw // 2 if row % 2 else 0)) % size
            joint = (y % bh == 0) or (xx % bw == 0)
            if joint:
                a[y, x] = (122, 116, 104)
            else:
                k = ((row * 7 + xx // bw * 13) % 5) / 5.0
                a[y, x] = (118 + 30 * k, 62 + 14 * k, 46 + 8 * k)
    a *= (0.8 + 0.4 * n)[..., None]
    save(name, a)


def setts(name, size=128):
    """Granite setts in a city street, worn and dirty."""
    n = tile_noise(size, size, 6.0, 3)
    a = np.zeros((size, size, 3), np.float32)
    bh, bw = 12, 18
    for y in range(size):
        row = y // bh
        for x in range(size):
            xx = (x + (bw // 2 if row % 2 else 0)) % size
            e = min(y % bh, bh - 1 - y % bh, xx % bw, bw - 1 - xx % bw)
            k = ((row * 11 + xx // bw * 5) % 7) / 7.0
            v = 70 + 30 * k if e > 1 else 34
            a[y, x] = (v, v * 0.98, v * 0.94)
    a *= (0.75 + 0.5 * n)[..., None]
    save(name, a)


def flagstones(name, size=128):
    n = tile_noise(size, size, 3.0, 3)
    a = shade((150, 146, 136), n, 0.15)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for k in range(0, size + 1, size // 2):
        d.line([(0, k), (size, k)], fill=(84, 80, 72), width=2)
        d.line([(k, 0), (k, size)], fill=(84, 80, 72), width=2)
    save(name, img)


def sash_window(name, w=64, h=112, lit=False):
    """A Georgian sash window: stone surround, white glazing bars, dark panes (a curtain behind)."""
    img = Image.new("RGB", (w, h), (190, 182, 162))
    d = ImageDraw.Draw(img)
    d.rectangle([6, 8, w - 7, h - 10], fill=(232, 228, 214))
    gx0, gy0, gx1, gy1 = 10, 12, w - 11, h - 14
    pane = (64, 62, 58) if not lit else (220, 200, 150)
    d.rectangle([gx0, gy0, gx1, gy1], fill=pane)
    for k in range(1, 3):
        x = gx0 + (gx1 - gx0) * k // 3
        d.line([(x, gy0), (x, gy1)], fill=(236, 232, 220), width=2)
    for k in range(1, 4):
        y = gy0 + (gy1 - gy0) * k // 4
        d.line([(gx0, y), (gx1, y)], fill=(236, 232, 220), width=2 if k != 2 else 3)
    # a reflection of the sky in the upper panes
    d.polygon([(gx0 + 2, gy0 + 2), (gx0 + 14, gy0 + 2), (gx0 + 2, gy0 + 20)], fill=(110, 110, 108))
    d.rectangle([2, h - 10, w - 3, h - 4], fill=(205, 198, 180))   # sill
    save(name, img)


def union_flag(name, w=128, h=64):
    """The Union Flag (period-correct national flag, plain geometry)."""
    img = Image.new("RGB", (w, h), (30, 40, 110))
    d = ImageDraw.Draw(img)
    white, red = (240, 240, 236), (190, 30, 40)
    d.line([(0, 0), (w, h)], fill=white, width=13)
    d.line([(0, h), (w, 0)], fill=white, width=13)
    d.line([(0, 0), (w, h)], fill=red, width=4)
    d.line([(0, h), (w, 0)], fill=red, width=4)
    d.rectangle([w / 2 - 11, 0, w / 2 + 11, h], fill=white)
    d.rectangle([0, h / 2 - 11, w, h / 2 + 11], fill=white)
    d.rectangle([w / 2 - 6, 0, w / 2 + 6, h], fill=red)
    d.rectangle([0, h / 2 - 6, w, h / 2 + 6], fill=red)
    save(name, img)


def us_flag48(name, w=152, h=80):
    img = Image.new("RGB", (w, h), (240, 240, 236))
    d = ImageDraw.Draw(img)
    sh = h / 13
    for k in range(0, 13, 2):
        d.rectangle([0, k * sh, w, (k + 1) * sh - 1], fill=(180, 30, 40))
    cw, ch = int(w * 0.4), int(sh * 7)
    d.rectangle([0, 0, cw, ch], fill=(30, 40, 105))
    for r in range(6):
        for c in range(8):
            x, y = 4 + c * (cw - 8) / 7, 4 + r * (ch - 8) / 5
            d.ellipse([x - 1.3, y - 1.3, x + 1.3, y + 1.3], fill=(240, 240, 236))
    save(name, img)


def bunting(name, w=256, h=32):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cols = [(236, 232, 220, 255), (170, 34, 40, 255), (40, 52, 120, 255)]
    d.line([(0, 2), (w, 2)], fill=(60, 50, 40, 255), width=2)
    pw = w // 10
    for k in range(10):
        x = k * pw
        d.polygon([(x + 1, 2), (x + pw - 2, 2), (x + pw / 2, h - 2)], fill=cols[k % 3])
    save(name, img)


def banner(name, lines, w=256, h=72, bg=(236, 230, 214), fg=(26, 22, 20), size=30, border=True):
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle([3, 3, w - 4, h - 4], outline=fg, width=3)
    f = font("timesbd.ttf|georgiab.ttf|arialbd.ttf", size)
    while size > 8 and max(d.textlength(ln, font=f) for ln in lines) > w - 18:
        size -= 1
        f = font("timesbd.ttf|georgiab.ttf|arialbd.ttf", size)
    y = (h - len(lines) * (size + 4)) / 2
    for ln in lines:
        centred(d, ln, f, w / 2, y, fg)
        y += size + 4
    # cloth: soft vertical folds
    n = np.asarray(img, np.float32)
    xx = np.arange(w, dtype=np.float32)
    fold = 1.0 + 0.10 * np.sin(xx / w * math.tau * 3.5)[None, :, None]
    save(name, n * fold * (0.92 + 0.08 * tile_noise(w, h, 4.0, 2))[..., None])


def sign(name, lines, w=192, h=48, bg=(30, 26, 22), fg=(226, 214, 180), size=22, face="timesbd.ttf|arialbd.ttf"):
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, w - 3, h - 3], outline=fg, width=2)
    f = font(face, size)
    while size > 8 and max(d.textlength(ln, font=f) for ln in lines) > w - 12:
        size -= 1
        f = font(face, size)
    y = (h - len(lines) * (size + 2)) / 2 - 2
    for ln in lines:
        centred(d, ln, f, w / 2, y, fg)
        y += size + 2
    save(name, img)


def staves(name, size=128):
    """Oak barrel staves running vertically, a darker stain where the liquor soaked through."""
    n = tile_noise(size, size, 3.0, 3)
    a = np.zeros((size, size, 3), np.float32)
    sw = 16
    for x in range(size):
        k = ((x // sw) * 7 % 5) / 5.0
        grain = 0.08 * math.sin(x * 1.7)
        a[:, x] = (112 + 22 * k, 78 + 14 * k, 46 + 8 * k)
        a[:, x] *= 1.0 + grain
        if x % sw == 0:
            a[:, x] = (40, 30, 20)
    a *= (0.78 + 0.4 * n)[..., None]
    save(name, a)


# ------------------------------------------------------------------ the bog
def peat(name, size=128):
    n = tile_noise(size, size, 4.0, 4)
    m = tile_noise(size, size, 1.5, 3)
    a = shade((58, 48, 34), n, 0.35)
    grass = shade((96, 92, 58), tile_noise(size, size, 8.0, 2), 0.3)
    k = np.clip((m - 0.45) * 3.0, 0, 1)[..., None]
    a = a * (1 - k) + grass * k
    # little bright stalks
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for _ in range(260):
        x, y = random.randint(0, size - 1), random.randint(0, size - 1)
        d.line([(x, y), (x + random.randint(-2, 2), y - random.randint(2, 6))], fill=(130, 124, 82), width=1)
    save(name, img)


def tuft(name, w=64, h=64, rgb=(104, 98, 62)):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for _ in range(70):
        x0 = w / 2 + random.gauss(0, w * 0.13)
        ht = random.uniform(0.35, 0.95) * h
        lean = random.uniform(-14, 14)
        v = random.uniform(0.6, 1.25)
        c = tuple(int(min(255, ch * v)) for ch in rgb) + (255,)
        d.line([(x0, h - 1), (x0 + lean, h - ht)], fill=c, width=random.choice((1, 1, 2)))
    save(name, img)


def linen(name, size=128):
    """Doped aircraft linen: pale, with rib tapes every few inches and a few oil streaks."""
    n = tile_noise(size, size, 5.0, 2)
    a = shade((206, 196, 168), n, 0.06)
    for x in range(0, size, 16):
        a[:, x:x + 2] *= 0.86
    streak = tile_noise(size, size, 1.0, 3)
    a *= (0.88 + 0.12 * streak)[..., None]
    save(name, a)


def hills(name, w=512, h=128):
    """A low line of far hills (Connemara) as a cut-out, with a smudge of haze."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(0, h)]
    for x in range(0, w + 8, 8):
        y = h * (0.55 - 0.22 * math.sin(x / w * 5.3 + 0.7) - 0.12 * math.sin(x / w * 13.1) - 0.05 * math.sin(x / w * 31))
        pts.append((x, y))
    pts.append((w, h))
    d.polygon(pts, fill=(128, 128, 124, 255))
    save(name, img)


# ------------------------------------------------------------------ the Hall of Mirrors
def parquet(name, size=128):
    """Versailles parquet: big squares crossed by a diagonal lattice of strips."""
    n = tile_noise(size, size, 4.0, 2)
    a = shade((150, 104, 62), n, 0.14)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    c = (96, 64, 36)
    d.rectangle([0, 0, size - 1, size - 1], outline=c, width=3)
    d.line([(0, 0), (size, size)], fill=c, width=2)
    d.line([(0, size), (size, 0)], fill=c, width=2)
    for k in (size // 4, 3 * size // 4):
        d.line([(k, 0), (k, size)], fill=(118, 80, 46), width=1)
        d.line([(0, k), (size, k)], fill=(118, 80, 46), width=1)
    save(name, img)


def mirror_mask(name, w=128, h=256, cols=3, rows=7):
    """Where the Hall's arched mirrors are glass (white) and where the gilt glazing bars run (black)."""
    img = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(img)
    for c in range(1, cols):
        x = w * c / cols
        d.line([(x, 0), (x, h)], fill=0, width=5)
    for r in range(1, rows):
        y = h * r / rows
        d.line([(0, y), (w, y)], fill=0, width=5)
    d.rectangle([0, 0, w - 1, h - 1], outline=0, width=7)
    img = img.filter(ImageFilter.GaussianBlur(0.7))
    save(name, img)


def mirror_glass(name, size=128):
    """Old silvered glass: mostly clear, a little foxing and darkening at the edges of each pane."""
    n = tile_noise(size, size, 6.0, 3)
    a = 200 + 40 * n
    spots = (rng.random((size, size)) < 0.004).astype(np.float32)
    spots = np.asarray(Image.fromarray((spots * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), np.float32)
    a = a - spots * 1.5
    save(name, np.repeat(a[..., None], 3, 2))


def marble(name, rgb=(132, 52, 44), size=128):
    """Red marble (the Hall's pilasters): warm field, pale wandering veins."""
    n = tile_noise(size, size, 2.0, 5)
    v = np.abs(np.sin((n * 9.0 + np.linspace(0, 6, size)[None, :]) * 2.0))
    vein = np.clip(1.0 - v * 6.0, 0, 1)
    a = shade(rgb, tile_noise(size, size, 5.0, 2), 0.18)
    a = a * (1 - vein[..., None] * 0.6) + np.array((220, 204, 190))[None, None, :] * vein[..., None] * 0.6
    save(name, a)


def gilt(name, size=64):
    n = tile_noise(size, size, 6.0, 3)
    a = shade((200, 160, 76), n, 0.35)
    save(name, a)


def vault(name, w=256, h=128):
    """The painted vault: gilt frames round dark canvases full of cloudy figures."""
    a = shade((196, 158, 84), tile_noise(w, h, 6.0, 2), 0.25)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for (x0, y0, x1, y1) in ((8, 10, 120, 118), (136, 10, 248, 60), (136, 68, 248, 118)):
        inner = noise(x1 - x0, y1 - y0, 2.0, 3)
        sky = shade((110, 104, 92), inner, 0.45)
        figs = (noise(x1 - x0, y1 - y0, 5.0, 2) > 0.62)[..., None]
        sky = np.where(figs, sky * 1.45, sky)
        img.paste(Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8)), (x0, y0))
        d.rectangle([x0 - 3, y0 - 3, x1 + 2, y1 + 2], outline=(232, 196, 110), width=3)
    save(name, img)


def arched_window(name, w=96, h=224):
    """A tall arched window seen from inside against a bright afternoon: white panes, dark glazing bars."""
    img = Image.new("RGB", (w, h), (40, 34, 26))
    d = ImageDraw.Draw(img)
    r = w // 2 - 4
    d.rectangle([4, r + 4, w - 5, h - 5], fill=(250, 246, 236))
    d.pieslice([4, 4, w - 5, 2 * r + 4], 180, 360, fill=(250, 246, 236))
    bar = (60, 50, 38)
    for k in range(1, 3):
        x = 4 + (w - 8) * k / 3
        d.line([(x, 10), (x, h - 5)], fill=bar, width=3)
    for y in range(r + 4, h - 5, 22):
        d.line([(4, y), (w - 5, y)], fill=bar, width=3)
    save(name, img)


def treaty(name, w=96, h=128):
    img = Image.new("RGB", (w, h), (236, 228, 206))
    d = ImageDraw.Draw(img)
    centred(d, "TRAITE", font("timesbd.ttf|arialbd.ttf", 12), w / 2, 6, (40, 34, 28))
    for y in range(26, h - 26, 6):
        d.line([(10, y), (w - 10 - random.randint(0, 14), y)], fill=(120, 110, 96), width=1)
    d.line([(w - 50, h - 16), (w - 12, h - 18)], fill=(30, 26, 22), width=2)
    save(name, img)


# ------------------------------------------------------------------ the parlour
def wallpaper(name, size=128):
    """Edwardian damask: a pale ground with darker stylised flowers in a half-drop."""
    a = shade((170, 150, 116), tile_noise(size, size, 4.0, 2), 0.08)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    c = (120, 96, 70)
    for (cx, cy) in ((32, 32), (96, 96), (96, -32), (32, 160), (-32, 96), (160, 96), (96, 224)):
        for k in range(6):
            ang = k * math.pi / 3
            d.ellipse([cx + 10 * math.cos(ang) - 6, cy + 14 * math.sin(ang) - 8, cx + 10 * math.cos(ang) + 6,
                       cy + 14 * math.sin(ang) + 8], fill=c)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(150, 126, 92))
    for x in range(0, size, 64):
        d.line([(x + 63, 0), (x + 63, size)], fill=(150, 128, 96), width=1)
    save(name, img)


def rug(name, size=128):
    img = Image.new("RGB", (size, size), (110, 30, 30))
    d = ImageDraw.Draw(img)
    d.rectangle([6, 6, size - 7, size - 7], outline=(200, 170, 110), width=5)
    d.rectangle([16, 16, size - 17, size - 17], outline=(40, 40, 70), width=4)
    cx = size / 2
    d.polygon([(cx, 26), (size - 26, cx), (cx, size - 26), (26, cx)], fill=(60, 56, 96))
    d.polygon([(cx, 40), (size - 40, cx), (cx, size - 40), (40, cx)], fill=(190, 160, 100))
    n = tile_noise(size, size, 8.0, 2)
    save(name, np.asarray(img, np.float32) * (0.85 + 0.3 * n)[..., None])


def wireless_panel(name, w=128, h=64):
    """The black ebonite front panel of a 1920 valve receiver: three big dials with scales, two knobs, terminals."""
    img = Image.new("RGB", (w, h), (24, 22, 20))
    d = ImageDraw.Draw(img)
    for k, x in enumerate((24, 64, 104)):
        d.ellipse([x - 15, 14, x + 15, 44], fill=(200, 190, 170))
        d.ellipse([x - 9, 20, x + 9, 38], fill=(40, 36, 32))
        for a in range(0, 180, 18):
            ang = math.radians(180 + a)
            d.line([(x + 13 * math.cos(ang), 29 + 13 * math.sin(ang)), (x + 15 * math.cos(ang), 29 + 15 * math.sin(ang))],
                   fill=(30, 28, 24), width=1)
    for x in (12, 44, 84, 116):
        d.ellipse([x - 3, 52, x + 3, 58], fill=(170, 140, 80))
    save(name, img)


def newspaper(name, w=128, h=160):
    img = Image.new("RGB", (w, h), (226, 220, 200))
    d = ImageDraw.Draw(img)
    centred(d, "THE EVENING CLARION", font("timesbd.ttf|arialbd.ttf", 11), w / 2, 4, (30, 26, 22))
    d.line([(6, 19), (w - 6, 19)], fill=(30, 26, 22), width=1)
    centred(d, "ELECTION", font("impact.ttf|arialbd.ttf", 22), w / 2, 22, (20, 18, 16))
    centred(d, "RETURNS BY WIRELESS", font("arialbd.ttf", 10), w / 2, 50, (30, 26, 22))
    for col in range(3):
        x0 = 6 + col * (w - 12) / 3
        for y in range(68, h - 6, 4):
            d.line([(x0 + 2, y), (x0 + (w - 12) / 3 - 4, y)], fill=(130, 124, 110), width=1)
    save(name, img)


def picture(name, w=96, h=72):
    """A framed landscape over the mantelpiece: soft hills, a lake, a heavy gilt frame."""
    a = np.zeros((h, w, 3), np.float32)
    yy = np.linspace(0, 1, h)[:, None]
    a[:] = (np.array((150, 150, 140)) * (1 - yy[..., None]) + np.array((70, 76, 60)) * yy[..., None])
    a *= (0.85 + 0.3 * noise(w, h, 3.0, 3))[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.polygon([(0, 46), (30, 30), (60, 40), (96, 28), (96, 52), (0, 56)], fill=(84, 90, 72))
    d.rectangle([0, 0, w - 1, h - 1], outline=(176, 140, 70), width=6)
    save(name, img)


# ------------------------------------------------------------------ the tomb (stretch)
def limestone(name, size=128):
    n = tile_noise(size, size, 3.0, 4)
    a = shade((190, 172, 138), n, 0.2)
    chips = (rng.random((size, size)) < 0.01)
    a[chips] *= 0.7
    save(name, a)


def plaster_seal(name, w=128, h=160):
    """The plastered blocking of the doorway, stamped all over with oval seal impressions."""
    a = shade((176, 160, 128), tile_noise(w, h, 4.0, 3), 0.16)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for r in range(8):
        for c in range(5):
            x = 12 + c * 25 + (12 if r % 2 else 0) + random.randint(-3, 3)
            y = 12 + r * 19 + random.randint(-3, 3)
            if x > w - 8:
                continue
            d.ellipse([x - 8, y - 6, x + 8, y + 6], outline=(120, 104, 80), width=2)
            d.line([(x - 4, y), (x + 4, y)], fill=(130, 114, 88), width=1)
    save(name, img)


def gold_leaf(name, size=64):
    n = tile_noise(size, size, 5.0, 3)
    a = shade((224, 176, 70), n, 0.3)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for y in range(4, size, 12):
        d.line([(0, y), (size, y)], fill=(150, 104, 34), width=2)
        for x in range(0, size, 8):
            d.rectangle([x + 2, y + 3, x + 5, y + 8], outline=(160, 112, 40))
    save(name, img)


def planks(name, size=128, boards=8, rgb=(150, 98, 54)):
    """A polished board floor: narrow oak strips with staggered butt joints and a little grain (reads as an interior
    floor at a glancing angle, where the big parquet squares read as paving)."""
    a = np.zeros((size, size, 3), np.float32)
    bw = size // boards
    for b in range(boards):
        tone = 1.0 + rng.uniform(-0.12, 0.12)
        grain = noise(bw, size, 1.0, 3)
        streak = np.sin(np.linspace(0, rng.uniform(20, 40), size))[:, None] * 0.04
        col = np.array(rgb, np.float32)[None, None, :] * tone * (0.92 + 0.16 * grain[..., None] + streak[..., None])
        a[:, b * bw:(b + 1) * bw] = col
        a[:, b * bw] *= 0.62
        for j in range(2):
            y = int((rng.uniform(0, 0.5) + 0.5 * j + 0.13 * b) * size) % size
            a[y, b * bw:(b + 1) * bw] *= 0.6
    save(name, a)


def rough_plaster(name, size=256, rgb=(170, 152, 120), amt=0.22):
    """Rough plain plaster / dressed limestone: broad blotches and trowel streaks, no repeating motif. Big (256 px) and
    meant to be tiled large (3 m or more), so no pattern shows."""
    def periodic(beta):
        # 1/f^beta noise from a random spectrum: seamless when tiled
        fy = np.fft.fftfreq(size)[:, None]
        fx = np.fft.fftfreq(size)[None, :]
        f = np.sqrt(fx * fx + fy * fy)
        f[0, 0] = 1.0
        spec = (rng.standard_normal((size, size)) + 1j * rng.standard_normal((size, size))) / f ** beta
        spec[0, 0] = 0
        n = np.real(np.fft.ifft2(spec))
        return ((n - n.min()) / (n.max() - n.min())).astype(np.float32)
    n1 = periodic(1.6)
    n2 = periodic(1.0)
    a = shade(rgb, n1 * 0.7 + n2 * 0.3, amt)
    sweep = np.sin((np.arange(size)[None, :] * (2 * math.pi * 5 / size) + n1 * 14.0)) * 0.035
    a = a * (1.0 + sweep[..., None])
    pits = (rng.random((size, size)) < 0.006)
    a[pits] *= 0.72
    save(name, a)


def main():
    ashlar("h19_portland.png")
    ashlar("h19_brownstone.png", rgb=(132, 100, 80), rows=8, cols=2, joint=(82, 64, 52))
    brick("h19_brick.png")
    setts("h19_setts.png")
    flagstones("h19_flagstones.png")
    sash_window("h19_sash.png")
    union_flag("h19_union_flag.png")
    us_flag48("h19_us_flag48.png")
    bunting("h19_bunting.png")
    banner("h19_banner_votes.png", ["VOTES FOR WOMEN"], w=320, h=72, size=34)
    banner("h19_banner_peace.png", ["PEACE  -  HONOUR TO OUR HEROES"], w=384, h=56, size=26, bg=(30, 32, 70), fg=(236, 230, 214))
    banner("h19_placard_won.png", ["WE HAVE", "WON"], w=96, h=80, size=24)
    sign("h19_sign_saloon.png", ["THE CLOVER BAR"], w=224, h=44, size=24)
    sign("h19_sign_wines.png", ["WINES . LIQUORS . CIGARS"], w=256, h=32, size=16)
    sign("h19_sign_bank.png", ["CITIZENS TRUST CO."], w=224, h=36, size=18, bg=(200, 190, 166), fg=(36, 30, 24))
    staves("h19_staves.png")
    peat("h19_peat.png")
    tuft("h19_tuft.png")
    tuft("h19_tuft_dark.png", rgb=(60, 56, 38))
    linen("h19_linen.png")
    hills("h19_hills.png")
    parquet("h19_parquet.png")
    mirror_mask("h19_mirror_mask.png")
    mirror_glass("h19_mirror_glass.png")
    marble("h19_marble_red.png")
    marble("h19_marble_green.png", rgb=(56, 80, 62))
    gilt("h19_gilt.png")
    vault("h19_vault.png")
    arched_window("h19_arch_window.png")
    treaty("h19_treaty.png")
    wallpaper("h19_wallpaper.png")
    rug("h19_rug.png")
    wireless_panel("h19_wireless_panel.png")
    newspaper("h19_newspaper.png")
    picture("h19_picture.png")
    limestone("h19_limestone.png")
    plaster_seal("h19_plaster_seal.png")
    gold_leaf("h19_gold_leaf.png")
    # revision 2 (appended so the textures above come out the same)
    planks("h19_planks.png")
    rough_plaster("h19_tomb_plaster.png")
    rough_plaster("h19_tomb_rock.png", rgb=(150, 130, 100), amt=0.3)
    print("hist 1919 textures ->", OUT)


if __name__ == "__main__":
    main()
