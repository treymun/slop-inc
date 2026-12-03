"""Paint the textures for the 1919 trench films (trench line, dugout, aid post, no man's land).

Run:  python tools/tapes/make_textures_1919.py [out_dir]
Same rules as make_textures.py: everything generated, small and crunchy (the films are 320x240 through an old-film
pass). All signs and names are made up; no protected emblems (the aid post is marked with plain text).
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "art_src/tapes/tex"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1919)
random.seed(1919)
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
    """Seamless noise: blend the field with its rolled copies."""
    n = noise(w, h, scale, octaves)
    a = n * 0.5 + np.roll(n, w // 2, 1) * 0.25 + np.roll(n, h // 2, 0) * 0.25
    return (a - a.min()) / (a.max() - a.min() + 1e-6)


def save(name, arr, mode=None):
    if isinstance(arr, np.ndarray):
        arr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode) if mode else Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    arr.save(os.path.join(OUT, name))


def shade(rgb, n, amt):
    base = np.array(rgb, np.float32)[None, None, :]
    return base * (1.0 + (n[..., None] - 0.5) * 2.0 * amt)


# ---------------------------------------------------------------------------------------- ground and walls
def mud(name, size=128):
    n = tile_noise(size, size, 2.0, 4)
    a = shade((78, 62, 44), n, 0.35)
    wet = tile_noise(size, size, 1.0, 2)
    pud = np.clip((wet - 0.62) * 6.0, 0, 1)[..., None]
    a = a * (1 - pud) + np.array([46, 44, 40], np.float32) * pud + pud * 22 * tile_noise(size, size, 6, 1)[..., None]
    a += (rng.random((size, size, 1)) - 0.5) * 22
    # boot prints / ruts
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for _ in range(9):
        x, y = random.randint(0, size), random.randint(0, size)
        d.ellipse([x, y, x + random.randint(6, 12), y + random.randint(12, 20)], fill=(52, 40, 30))
    save(name, img.filter(ImageFilter.SMOOTH))


def earth_wall(name, size=128):
    n = tile_noise(size, size, 2.5, 4)
    a = shade((96, 78, 56), n, 0.30)
    strata = (np.sin(np.linspace(0, 14, size))[:, None] * 0.5 + 0.5) * 12
    a += strata[..., None] * np.array([1, 0.8, 0.6])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for _ in range(26):  # stones
        x, y, r = random.randint(0, size), random.randint(0, size), random.randint(1, 4)
        c = random.randint(90, 140)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(c, c - 8, c - 18))
    for _ in range(5):  # roots
        x, y = random.randint(0, size), random.randint(0, size)
        pts = [(x, y)]
        for k in range(6):
            x += random.randint(-6, 6)
            y += random.randint(2, 7)
            pts.append((x, y))
        d.line(pts, fill=(58, 42, 28), width=1)
    save(name, img)


def sandbag(name, size=128):
    """Courses of sandbags, staggered, burlap weave, dark seams between bags."""
    a = np.zeros((size, size, 3), np.float32)
    weave = (np.sin(np.arange(size)[:, None] * 1.9) * np.sin(np.arange(size)[None, :] * 1.7)) * 6
    rows = 4
    bh = size // rows
    for r in range(rows):
        off = (bh if r % 2 else 0)
        for c in range(-1, 3):
            x0 = c * (size // 2) + off // 1
            for y in range(r * bh, (r + 1) * bh):
                for x in range(x0, x0 + size // 2):
                    xx = x % size
                    u = (x - x0) / (size / 2)
                    v = (y - r * bh) / bh
                    edge = min(u, 1 - u) * 2.2
                    edgev = min(v, 1 - v) * 3.0
                    puff = math.sqrt(max(0.0, min(1.0, edge))) * math.sqrt(max(0.0, min(1.0, edgev)))
                    base = 118 + 46 * puff
                    a[y, xx] = (base, base * 0.86, base * 0.62)
    a += weave[..., None]
    n = tile_noise(size, size, 3.0, 3)
    a *= (0.8 + 0.4 * n)[..., None]
    mudn = np.clip((tile_noise(size, size, 1.2, 2) - 0.5) * 2.0, 0, 1)[..., None]
    a = a * (1 - mudn * 0.6) + np.array([70, 55, 40]) * mudn * 0.6
    save(name, a)


def revetment(name, size=128):
    """Vertical rough planks with dark gaps, nails and a cross batten, wet."""
    a = np.zeros((size, size, 3), np.float32)
    x = 0
    while x < size:
        w = random.randint(12, 20)
        tone = random.uniform(0.75, 1.15)
        grain = noise(w, size, 1.0, 3) if w > 0 else None
        for xx in range(x, min(size, x + w)):
            col = np.array([96, 74, 50], np.float32) * tone
            a[:, xx] = col * (0.75 + 0.5 * grain[:, min(w - 1, xx - x)][:, None])
        a[:, min(size - 1, x + w - 1)] = (26, 20, 14)
        x += w
    a[int(size * 0.32):int(size * 0.32) + 8] = a[int(size * 0.32):int(size * 0.32) + 8] * 0.7 + 20
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for _ in range(14):
        px, py = random.randint(0, size - 2), random.choice([int(size * 0.32) + 4, random.randint(0, size)])
        d.point((px, py), fill=(30, 30, 32))
    wet = np.asarray(img, np.float32) * (0.8 + 0.25 * tile_noise(size, size, 1.0, 2))[..., None]
    save(name, wet)


def wicker(name, size=128):
    """Woven hurdle revetment."""
    a = np.zeros((size, size, 3), np.float32)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    band = np.sin(yy / size * math.pi * 16)
    over = np.sign(np.sin(xx / size * math.pi * 8)) * np.sign(np.sin(yy / size * math.pi * 8 + 0.5))
    v = 0.55 + 0.35 * np.abs(band) * (0.6 + 0.4 * over)
    a[...] = np.array([112, 88, 58])[None, None, :] * v[..., None]
    for x in range(0, size, size // 8):  # stakes
        a[:, x:x + 3] = (60, 46, 30)
    save(name, a * (0.85 + 0.3 * tile_noise(size, size, 2, 2))[..., None])


def corrugated(name, size=128):
    xx = np.arange(size, dtype=np.float32)
    ridge = 0.5 + 0.5 * np.sin(xx / size * math.pi * 2 * 10)
    base = np.array([96, 92, 86], np.float32)
    a = base[None, None, :] * (0.65 + 0.5 * ridge)[None, :, None] * np.ones((size, 1, 1))
    rust = np.clip((tile_noise(size, size, 1.5, 3) - 0.45) * 2.5, 0, 1)[..., None]
    a = a * (1 - rust) + np.array([118, 62, 30]) * rust * (0.7 + 0.5 * ridge)[None, :, None]
    save(name, a)


def duckboard(name, size=128):
    """Slatted walkway: cross slats with mud showing in the gaps."""
    a = np.zeros((size, size, 3), np.float32)
    mudc = np.array([54, 42, 30], np.float32)
    a[...] = mudc
    y = 0
    while y < size:
        h = 11
        tone = random.uniform(0.8, 1.15)
        g = noise(size, h, 2.0, 2)
        a[y:y + h] = np.array([104, 82, 56], np.float32) * tone * (0.75 + 0.5 * g[..., None])
        y += h + 5
    a[:, size // 2 - 3:size // 2 + 3] *= 0.85
    a *= (0.8 + 0.35 * tile_noise(size, size, 1.2, 2))[..., None]
    save(name, a)


def timber(name, size=128):
    n = noise(size, size, 1.0, 4)
    grain = np.sin(np.linspace(0, 40, size))[None, :] * 0.08 + n * 0.5
    a = np.array([72, 54, 36], np.float32)[None, None, :] * (0.7 + grain[..., None])
    save(name, a)


def canvas(name, size=128, rgb=(150, 136, 98)):
    yy, xx = np.mgrid[0:size, 0:size]
    weave = ((xx % 3 == 0) | (yy % 3 == 0)).astype(np.float32) * -10
    n = tile_noise(size, size, 1.5, 3)
    a = shade(rgb, n, 0.18) + weave[..., None]
    stain = np.clip((tile_noise(size, size, 0.8, 2) - 0.6) * 3, 0, 1)[..., None]
    a = a * (1 - stain * 0.35) + np.array([80, 60, 40]) * stain * 0.35
    save(name, a)


def blanket(name, size=128):
    n = tile_noise(size, size, 4.0, 3)
    a = shade((92, 90, 86), n, 0.2)
    a[int(size * 0.18):int(size * 0.26)] *= 0.55
    a[int(size * 0.74):int(size * 0.82)] *= 0.55
    a += (rng.random((size, size, 1)) - 0.5) * 16
    save(name, a)


# ---------------------------------------------------------------------------------------- props and signs
def crate_saa(name):
    w, h = 128, 64
    a = np.zeros((h, w, 3), np.float32)
    for y0 in range(0, h, 16):
        tone = random.uniform(0.85, 1.1)
        a[y0:y0 + 15] = np.array([132, 108, 70]) * tone * (0.8 + 0.4 * noise(w, 15, 2, 2)[..., None])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    f = font("impact.ttf|arialbd.ttf", 20)
    d.text((14, 20), "S.A.A.  .303", font=f, fill=(34, 28, 20))
    d.line([(100, 46), (106, 34), (112, 46)], fill=(34, 28, 20), width=3)   # broad arrow
    d.line([(106, 34), (106, 52)], fill=(34, 28, 20), width=3)
    save(name, img)


def board(name, text_lines, w=128, h=64, bg=(116, 92, 62), fg=(238, 232, 214), size=18):
    a = np.zeros((h, w, 3), np.float32)
    a[...] = np.array(bg) * (0.8 + 0.4 * noise(w, h, 2, 3)[..., None])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    f = font("impact.ttf|arialbd.ttf", size)
    y = (h - len(text_lines) * (size + 2)) // 2
    for ln in text_lines:
        tw = d.textlength(ln, font=f)
        d.text(((w - tw) / 2 + random.randint(-2, 2), y), ln, font=f, fill=fg)
        y += size + 2
    # brush streaks: the paint is uneven
    arr = np.asarray(img, np.float32)
    arr *= (0.85 + 0.25 * noise(w, h, 4, 2))[..., None]
    save(name, arr)


def trench_map(name):
    w, h = 128, 96
    img = Image.new("RGB", (w, h), (214, 202, 168))
    d = ImageDraw.Draw(img)
    for x in range(0, w, 16):
        d.line([(x, 0), (x, h)], fill=(180, 168, 140))
    for y in range(0, h, 16):
        d.line([(0, y), (w, y)], fill=(180, 168, 140))
    for col, yb in (((40, 60, 150), 30), ((170, 30, 30), 62)):
        pts, x = [], 0
        while x < w:
            pts.append((x, yb + random.randint(-4, 4)))
            x += 6
        for k in range(len(pts) - 1):
            a, b = pts[k], pts[k + 1]
            if k % 2:
                d.line([a, (a[0], b[1]), b], fill=col, width=2)
            else:
                d.line([a, b], fill=col, width=2)
    d.text((4, 82), "SHEET 57c  1:10000", fill=(60, 50, 40))
    save(name, np.asarray(img, np.float32) * (0.85 + 0.25 * noise(w, h, 1, 2)[..., None]))


def photo_sweetheart(name):
    w, h = 64, 80
    img = Image.new("RGB", (w, h), (226, 214, 186))
    d = ImageDraw.Draw(img)
    d.rectangle([5, 5, w - 6, h - 16], fill=(120, 100, 76))
    d.ellipse([22, 16, 42, 40], fill=(196, 172, 140))
    d.rectangle([16, 38, 48, h - 16], fill=(86, 70, 54))
    d.text((8, h - 13), "Yours ever", fill=(70, 56, 40))
    save(name, np.asarray(img.filter(ImageFilter.SMOOTH_MORE)))


def letter(name):
    w, h = 96, 128
    img = Image.new("RGB", (w, h), (226, 218, 196))
    d = ImageDraw.Draw(img)
    for y in range(12, h - 8, 7):
        x = 8
        while x < w - 10:
            ln = random.randint(4, 14)
            d.line([(x, y + random.randint(-1, 1)), (x + ln, y + random.randint(-1, 1))], fill=(52, 48, 70), width=1)
            x += ln + random.randint(2, 5)
    save(name, np.asarray(img, np.float32) * (0.9 + 0.15 * noise(w, h, 1, 2)[..., None]))


def sky(name, top, bottom, clouds=0.5, band=None, w=512, h=256):
    yy = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top, np.float32) * (1 - yy) + np.array(bottom, np.float32) * yy
    a = np.repeat(a, w, 1)
    c = noise(w, h, 1.2, 5)
    c2 = noise(w, h, 3.0, 3)
    cl = np.clip((c * 0.7 + c2 * 0.3 - 0.45) * 2.2, 0, 1)[..., None] * clouds
    a = a * (1 - cl * 0.5) + cl * np.array(top, np.float32) * 0.6
    if band is not None:
        by, col, wdt = band
        g = np.exp(-((np.linspace(0, 1, h) - by) / wdt) ** 2)[:, None, None]
        a = a + g * np.array(col, np.float32) * (0.6 + 0.4 * c[..., None])
    save(name, a)


def horizon(name, w=512, h=128, night=False):
    """Ruined horizon silhouette: shell-shattered tree stumps, wire pickets, a broken farm wall (RGBA)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = int(h * 0.72)
    col = (18, 16, 14, 255) if night else (42, 36, 30, 255)
    pts = [(0, h)]
    for x in range(0, w + 8, 8):
        pts.append((x, base + int(6 * math.sin(x * 0.03)) + random.randint(-3, 3)))
    pts.append((w, h))
    d.polygon(pts, fill=col)
    for _ in range(9):   # stumps
        x = random.randint(0, w)
        th = random.randint(18, 62)
        d.polygon([(x - 3, base), (x - 1, base - th), (x + 2, base - th + 6), (x + 4, base)], fill=col)
        if random.random() < 0.6:
            d.line([(x, base - th // 2), (x + random.randint(-14, 14), base - th // 2 - random.randint(4, 14))], fill=col, width=2)
    for x in range(10, w, 23):  # wire pickets
        d.line([(x, base), (x, base - 12)], fill=col, width=1)
    d.line([(0, base - 9), (w, base - 7)], fill=col, width=1)
    d.rectangle([w * 0.62, base - 26, w * 0.7, base], fill=col)  # broken wall
    d.polygon([(w * 0.62, base - 26), (w * 0.66, base - 34), (w * 0.7, base - 22)], fill=col)
    img.save(os.path.join(OUT, name))


def barbed(name, w=256, h=64):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k in range(4):
        y0 = 10 + k * 13
        pts = []
        for x in range(0, w + 6, 6):
            pts.append((x, y0 + 4 * math.sin(x * 0.07 + k) + random.randint(-1, 1)))
        d.line(pts, fill=(40, 38, 36, 255), width=2)
        for x in range(4, w, 14):
            yy = y0 + 4 * math.sin(x * 0.07 + k)
            d.line([(x - 3, yy - 3), (x + 3, yy + 3)], fill=(40, 38, 36, 255), width=1)
            d.line([(x - 3, yy + 3), (x + 3, yy - 3)], fill=(40, 38, 36, 255), width=1)
    img.save(os.path.join(OUT, name))


def notice(name, title, lines, w=128, h=160):
    """A typed, damp, pinned order sheet."""
    a = np.zeros((h, w, 3), np.float32)
    a[...] = np.array((214, 204, 176)) * (0.82 + 0.3 * noise(w, h, 3, 3)[..., None])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    ft = font("courbd.ttf|arialbd.ttf", 13)
    fb = font("cour.ttf|arial.ttf", 9)
    tw = d.textlength(title, font=ft)
    d.text(((w - tw) / 2, 8), title, font=ft, fill=(40, 34, 28))
    d.line((12, 26, w - 12, 26), fill=(60, 50, 40), width=1)
    y = 32
    for ln in lines:
        d.text((10, y), ln, font=fb, fill=(52, 44, 36))
        y += 12
    arr = np.asarray(img, np.float32)
    # water stain and a rusty drawing pin
    yy, xx = np.mgrid[0:h, 0:w]
    stain = np.exp(-(((xx - w * 0.7) / (w * 0.35)) ** 2 + ((yy - h * 0.8) / (h * 0.3)) ** 2))
    arr *= (1.0 - 0.25 * stain)[..., None]
    arr[4:8, w // 2 - 2:w // 2 + 2] = (90, 50, 30)
    save(name, arr)


def jar_label(name, w=64, h=64):
    """A stoneware rum jar's shoulder: buff glaze over brown, the stencilled initials (made-up issue mark)."""
    a = np.zeros((h, w, 3), np.float32)
    n = noise(w, h, 2, 3)
    top = np.array((190, 170, 128))
    bot = np.array((96, 62, 36))
    t = (np.arange(h) / h)[:, None, None]
    a[...] = top * (1 - (t > 0.45)) + bot * (t > 0.45)
    a *= (0.85 + 0.3 * n[..., None])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    f = font("timesbd.ttf|arialbd.ttf", 15)
    d.text((10, 8), "S.R.D.", font=f, fill=(44, 30, 20))
    save(name, img)


def tin_label(name, w=64, h=32):
    a = np.zeros((h, w, 3), np.float32)
    a[...] = np.array((120, 104, 70)) * (0.8 + 0.4 * noise(w, h, 3, 2)[..., None])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    f = font("arialbd.ttf", 9)
    d.text((5, 5), "MEAT & VEG", font=f, fill=(230, 220, 190))
    d.text((5, 17), "RATION 1LB", font=f, fill=(230, 220, 190))
    save(name, img)


def decal_mud(name, size=128):
    """Mud splashes thrown up the walls by boots and shells (RGBA)."""
    a = np.zeros((size, size, 4), np.float32)
    rr = np.random.default_rng(31)
    yy, xx = np.mgrid[0:size, 0:size]
    for _ in range(26):
        cx, cy = rr.uniform(0, size), rr.uniform(size * 0.35, size)
        r = rr.uniform(2, 11)
        blob = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)))
        a[..., 3] = np.maximum(a[..., 3], blob)
    a[..., 0] = 52
    a[..., 1] = 40
    a[..., 2] = 28
    a[..., 3] = np.clip((a[..., 3] - 0.35) * 3.0, 0, 1) * 220
    save(name, a, "RGBA")


def dressing_stained(name, size=64):
    """A used field dressing: off-white gauze with brown-red stains."""
    a = np.zeros((size, size, 3), np.float32)
    a[...] = np.array((214, 206, 188)) * (0.85 + 0.25 * noise(size, size, 6, 2)[..., None])
    st = noise(size, size, 2, 3)
    m = np.clip((st - 0.55) * 4.0, 0, 1)
    a = a * (1 - m[..., None]) + np.array((96, 30, 22)) * m[..., None]
    save(name, a)


def main():
    mud("mud.png")
    earth_wall("earth_wall.png")
    sandbag("sandbag.png")
    revetment("revetment.png")
    wicker("wicker.png")
    corrugated("corrugated.png")
    duckboard("duckboard.png")
    timber("timber.png")
    canvas("canvas.png")
    canvas("canvas_stretcher.png", rgb=(160, 150, 120))
    blanket("blanket_army.png")
    crate_saa("crate_saa.png")
    board("sign_sniper.png", ["KEEP LOW", "SNIPER"], size=18)
    board("sign_aidpost.png", ["R.A.P.", "AID POST"], bg=(196, 190, 176), fg=(40, 34, 28), size=17)
    board("sign_gas.png", ["GAS ALERT", "MASKS ON"], bg=(150, 40, 30), fg=(240, 230, 210), size=16)
    board("sign_alley.png", ["SLOP ALLEY"], size=20)
    board("sign_latrine.png", ["LATRINE", "-->"], size=18)
    trench_map("map_trench.png")
    photo_sweetheart("photo_sweetheart.png")
    letter("letter.png")
    sky("sky_overcast.png", (122, 124, 126), (176, 172, 164), clouds=0.8)
    sky("sky_dusk.png", (70, 70, 84), (196, 150, 104), clouds=0.6, band=(0.85, (70, 40, 10), 0.12))
    sky("sky_night.png", (10, 12, 18), (30, 32, 40), clouds=0.4)
    horizon("horizon.png")
    horizon("horizon_night.png", night=True)
    barbed("barbed.png")
    # detail pass (generated last so the earlier textures keep their noise)
    notice("notice_orders.png", "STANDING ORDERS", ["1. Rifles clean", "2. Feet inspected", "   daily", "3. Gas helmets", "   worn at alert", "4. No lights on", "   the fire step", "5. Report sick", "   to the R.A.P."])
    jar_label("label_srd.png")
    tin_label("label_tin.png")
    decal_mud("decal_mud.png")
    dressing_stained("dressing_stained.png")
    transmission_films()
    print("1919 textures done")


# ---------------------------------------------------------------------------------------- v6.1 Transmission / Abilities films
# own generator, run after everything above, so the earlier textures keep their exact pixels
def transmission_films():
    r2 = np.random.default_rng(6119)

    def n2(w, h, scale=1.0, octaves=3):
        acc = np.zeros((h, w), np.float32)
        amp, tot = 1.0, 0.0
        for o in range(octaves):
            gw, gh = max(2, int(4 * scale * 2 ** o)), max(2, int(4 * scale * 2 ** o))
            g = r2.random((gh, gw)).astype(np.float32)
            acc += amp * np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255.0
            tot += amp
            amp *= 0.5
        return acc / tot

    def load(name):
        return np.asarray(Image.open(os.path.join(OUT, name)).convert("RGB"), np.float32)

    def frosted(src, dst, amt=0.75, top_bias=0.0):
        """Snow lying on an existing surface: white drifts where the noise is high, the texture showing through."""
        a = load(src)
        h, w = a.shape[:2]
        n = n2(w, h, 1.5, 4)
        cover = np.clip((n - (1.0 - amt)) * 3.0 + top_bias * (1 - np.arange(h)[:, None] / h), 0, 1)[..., None]
        snow = np.array((222, 226, 232), np.float32) * (0.9 + 0.12 * n2(w, h, 6, 2))[..., None]
        save(dst, a * (1 - cover) + snow * cover)

    frosted("mud.png", "snow_ground.png", 0.95)
    frosted("sandbag.png", "sandbag_snow.png", 0.7, 0.4)
    frosted("earth_wall.png", "earth_snow.png", 0.55, 0.3)
    frosted("duckboard.png", "duckboard_snow.png", 0.6)
    frosted("revetment.png", "revetment_frost.png", 0.35)

    def sandy(src, dst, tint=(1.45, 1.3, 1.02), lift=40):
        a = load(src)
        g = a.mean(-1, keepdims=True)
        save(dst, (g * 0.6 + a * 0.4) * np.array(tint, np.float32) + lift)

    size = 128
    n = n2(size, size, 2.0, 4)
    ripples = 0.5 + 0.5 * np.sin(np.arange(size)[:, None] * 0.45 + n * 6.0)
    a = np.array((206, 184, 138), np.float32) * (0.85 + 0.12 * n + 0.06 * ripples)[..., None]
    a += (r2.random((size, size, 1)) - 0.5) * 16
    save("sand.png", a)
    sandy("earth_wall.png", "sand_wall.png")
    sandy("sandbag.png", "sandbag_dry.png", (1.35, 1.25, 1.02), 52)
    sandy("revetment.png", "revetment_dry.png", (1.3, 1.18, 0.98), 36)
    sky("sky_hot.png", (214, 210, 196), (244, 238, 222), clouds=0.15)

    # desert horizon: low dunes, a few date palms, a mud-brick wall (RGBA)
    w, h = 512, 128
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    base = int(h * 0.78)
    col = (150, 128, 96, 255)
    pts = [(0, h)] + [(x, base + int(5 * math.sin(x * 0.011) + 3 * math.sin(x * 0.05))) for x in range(0, w + 8, 8)] + [(w, h)]
    d.polygon(pts, fill=col)
    pc = (70, 62, 48, 255)
    for x in (60, 140, 152, 330, 420):
        th = int(r2.integers(30, 52))
        d.line([(x, base), (x + 3, base - th)], fill=pc, width=3)
        for k in range(6):
            ang = -2.6 + k * 0.45
            d.line([(x + 3, base - th), (x + 3 + int(16 * math.cos(ang)), base - th + int(9 + 8 * math.sin(ang)))], fill=pc, width=2)
    d.rectangle([250, base - 14, 300, base], fill=(132, 110, 82, 255))
    img.save(os.path.join(OUT, "horizon_desert.png"))

    board("board_water.png", ["UNFIT FOR", "DRINKING"], w=128, h=64, bg=(200, 190, 170), fg=(40, 30, 24), size=18)
    board("board_loft.png", ["PIGEON", "LOFT"], w=128, h=64, size=20)

    # quinine bottle label: cream paper, black type
    img = Image.new("RGB", (96, 64), (226, 216, 190))
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, 93, 61], outline=(30, 26, 20), width=2)
    d.text((8, 6), "QUININE", font=font("timesbd.ttf|arialbd.ttf", 20), fill=(20, 16, 12))
    d.text((10, 34), "SULPH. GR.V", font=font("times.ttf|arial.ttf", 13), fill=(30, 26, 20))
    save("label_quinine.png", np.asarray(img, np.float32) * (0.88 + 0.12 * n2(96, 64, 2, 2))[..., None])

    # the serum-trials board in the field laboratory: every trial crossed out
    img = Image.new("RGB", (128, 112), (216, 208, 188))
    d = ImageDraw.Draw(img)
    d.text((8, 4), "SERUM TRIALS", font=font("timesbd.ttf|arialbd.ttf", 14), fill=(24, 20, 16))
    f = font("times.ttf|arial.ttf", 13)
    for k in range(5):
        y = 26 + k * 16
        d.text((10, y), f"No. {k + 3}", font=f, fill=(30, 26, 20))
        d.line([(60, y + 2), (78, y + 14)], fill=(20, 16, 12), width=3)
        d.line([(78, y + 2), (60, y + 14)], fill=(20, 16, 12), width=3)
        d.text((86, y), "NIL", font=f, fill=(30, 26, 20))
    save("chart_serum.png", np.asarray(img, np.float32) * (0.85 + 0.15 * n2(128, 112, 2, 2))[..., None])

    # fungus on damp timber: pale furry blooms with dark centres (RGBA), for the mouldy dugout
    size = 128
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    rr = np.hypot(xx - size / 2, yy - size / 2) / (size / 2)
    nn = n2(size, size, 1.8, 4)
    core = np.clip((nn * 1.2 - rr * 0.85 + 0.1) * 3.0, 0, 1)
    a = np.zeros((size, size, 4), np.float32)
    a[..., 0] = 200 - 150 * core
    a[..., 1] = 204 - 150 * core
    a[..., 2] = 186 - 150 * core
    a[..., 3] = np.clip(core * 1.4 + (nn - 0.5), 0, 1) * (rr < 1.0) * 255
    save("fungus_timber.png", a, "RGBA")

    # a grey-back flannel shirt with its stitched seam - the seam the lice live in, run along the candle flame
    w, h = 128, 96
    a = np.zeros((h, w, 3), np.float32)
    a[:] = np.array((122, 116, 104), np.float32) * (0.85 + 0.25 * n2(w, h, 4, 3))[..., None]
    yy, xx = np.mgrid[0:h, 0:w]
    a *= (0.94 + 0.06 * ((xx + yy) % 4 < 2))[..., None]          # twill
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 6, w, 14], fill=(96, 90, 80))                 # the folded seam along the top edge
    for x in range(2, w, 6):
        d.line([(x, 9), (x + 3, 11)], fill=(150, 142, 126))      # stitches
    save("shirt_seam.png", np.asarray(img, np.float32))

    # trench earth without the polka dots: the old wall's round pale stones repeated every 1.2 m like a printed pattern.
    # Tileable noise, soft strata, small dark irregular clods and roots, nothing round and pale.
    size = 128
    def tn(scale, octaves):
        acc = np.zeros((size, size), np.float32)
        amp, tot = 1.0, 0.0
        for o in range(octaves):
            g = int(4 * scale * 2 ** o)
            grid = r2.random((g, g)).astype(np.float32)
            big = np.tile(grid, (2, 2))
            img = Image.fromarray((big * 255).astype(np.uint8)).resize((size * 2, size * 2), Image.BICUBIC)
            a = np.asarray(img, np.float32)[size // 2:size // 2 + size, size // 2:size // 2 + size] / 255.0
            acc += amp * a
            tot += amp
            amp *= 0.5
        return acc / tot
    n = tn(1.0, 4)
    a = np.array((92, 75, 54), np.float32)[None, None, :] * (0.78 + 0.42 * n[..., None])
    yy = np.arange(size)[:, None]
    a *= (0.95 + 0.07 * np.sin(yy / size * 2 * np.pi * 3 + n * 2.0))[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    rr = random.Random(5)
    for _ in range(40):          # clods: small, dark, irregular
        x, y = rr.randint(0, size), rr.randint(0, size)
        pts = [(x + rr.randint(-3, 3), y + rr.randint(-2, 2)) for _ in range(5)]
        c = rr.randint(48, 66)
        d.polygon(pts, fill=(c, c - 8, c - 16))
    for _ in range(4):           # roots
        x, y = rr.randint(0, size), rr.randint(0, size)
        pts = [(x, y)]
        for k in range(6):
            x += rr.randint(-5, 5)
            y += rr.randint(2, 6)
            pts.append((x, y))
        d.line(pts, fill=(44, 34, 24), width=1)
    save("earth_wall2.png", np.asarray(img.filter(ImageFilter.SMOOTH), np.float32))
    # the snow and sand walls were made from the dotted earth: remake them from the clean one
    frosted("earth_wall2.png", "earth_snow2.png", 0.55, 0.3)
    sandy("earth_wall2.png", "sand_wall2.png")


main()
