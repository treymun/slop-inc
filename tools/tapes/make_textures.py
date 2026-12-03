"""Paint the small, crunchy textures used by the found-footage symptom tape sets.

Run:  python tools/tapes/make_textures.py <out_dir>
Everything is generated (no downloads). Textures are deliberately low-res: the tapes are rendered at
320x240 and pushed through a VHS pass, so 64-256 px with nearest filtering gives the late-90s look.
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
random.seed(1997)
FONTS = "C:/Windows/Fonts/"


def font(name, size):
    for n in name.split("|"):
        p = os.path.join(FONTS, n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def noise(w, h, scale=1.0, octaves=3):
    """Cheap value noise in 0..1 (tileable: built from wrapped random grids)."""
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


def grain(w, h, amt):
    return (rng.random((h, w)) - 0.5) * amt


def save(name, arr):
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr).save(os.path.join(OUT, name))


def solid(w, h, rgb):
    return np.ones((h, w, 3), np.float32) * np.array(rgb, np.float32)


def shade(base, n, amt):
    return base * (1.0 + (n[..., None] - 0.5) * amt)


# ---------------------------------------------------------------- floors
def linoleum(name, rgb, speck, seam=64, size=128):
    a = solid(size, size, rgb)
    a = shade(a, noise(size, size, 2), 0.18)
    sp = rng.random((size, size)) < speck
    a[sp] = a[sp] * np.array([0.55, 0.55, 0.55]) + 30
    sp2 = rng.random((size, size)) < speck * 0.6
    a[sp2] = a[sp2] * 1.25
    if seam:
        a[::seam, :] *= 0.78
        a[:, ::seam] *= 0.78
    save(name, a)


linoleum("lino_ward.png", (158, 168, 150), 0.08)
linoleum("lino_corridor.png", (170, 160, 140), 0.06)
linoleum("lino_waiting.png", (120, 132, 150), 0.07)

# Kitchen chequerboard
s = 128
a = np.zeros((s, s, 3), np.float32)
yy, xx = np.mgrid[0:s, 0:s]
chk = ((xx // 32 + yy // 32) % 2).astype(bool)
a[chk] = (226, 214, 186)
a[~chk] = (150, 52, 42)
a = shade(a, noise(s, s, 2), 0.25)
a[::32, :] *= 0.7
a[:, ::32] *= 0.7
save("lino_check.png", a)

# Carpets
c = solid(128, 128, (112, 78, 50))
c = shade(c, noise(128, 128, 3, 4), 0.35) + grain(128, 128, 40)[..., None]
save("carpet_brown.png", c)
c = solid(128, 128, (82, 92, 108))
c = shade(c, noise(128, 128, 4, 3), 0.25) + grain(128, 128, 30)[..., None]
yy, xx = np.mgrid[0:128, 0:128]
c[((xx + yy) % 16) < 2] *= 0.85
c[::64, :] *= 0.75
c[:, ::64] *= 0.75
save("carpet_office.png", c)
c = solid(128, 128, (150, 120, 118))
c = shade(c, noise(128, 128, 3, 4), 0.3) + grain(128, 128, 36)[..., None]
save("carpet_rose.png", c)

# ---------------------------------------------------------------- walls
def paint(name, rgb, dirt=0.12, size=128):
    a = solid(size, size, rgb)
    a = shade(a, noise(size, size, 1.5, 4), dirt) + grain(size, size, 10)[..., None]
    save(name, a)


paint("wall_ward.png", (206, 218, 200))
paint("wall_ward_low.png", (120, 156, 128), 0.16)
paint("wall_corridor.png", (214, 206, 186))
paint("wall_office.png", (196, 192, 182))
paint("wall_isolation.png", (220, 222, 220), 0.08)
paint("plaster_kitchen.png", (230, 214, 170))

# Acoustic ceiling tile
s = 128
a = solid(s, s, (214, 210, 198))
a = shade(a, noise(s, s, 3), 0.1)
holes = rng.random((s, s)) < 0.05
a[holes] *= 0.62
a[::64, :] = (150, 146, 136)
a[:, ::64] = (150, 146, 136)
# water stain
st = noise(s, s, 1.2, 2)
a[st > 0.72] *= np.array([0.86, 0.78, 0.62])
save("ceiling_tile.png", a)


def tiles(name, rgb, grout, n, size=128, var=0.08):
    a = solid(size, size, rgb)
    step = size // n
    for ty in range(n):
        for tx in range(n):
            k = 1.0 + (rng.random() - 0.5) * var
            a[ty * step:(ty + 1) * step, tx * step:(tx + 1) * step] *= k
    a = shade(a, noise(size, size, 2), 0.08)
    yy, xx = np.mgrid[0:size, 0:size]
    m = ((yy % step) < 2) | ((xx % step) < 2)
    a[m] = grout
    d = noise(size, size, 1.5, 3)
    a[m & (d > 0.6)] *= 0.7
    save(name, a)


tiles("tile_white.png", (226, 228, 224), (150, 150, 140), 4)
tiles("tile_mint.png", (152, 196, 178), (210, 212, 200), 4, var=0.14)
tiles("tile_small.png", (196, 200, 206), (110, 110, 110), 8, var=0.2)
tiles("tile_morgue.png", (196, 206, 200), (96, 104, 100), 4, var=0.1)

# Wallpapers
s = 128
a = solid(s, s, (214, 196, 160))
yy, xx = np.mgrid[0:s, 0:s]
a[(xx % 16) < 2] *= 0.86
a[((xx + 8) % 16 == 0)] *= 0.93
for y in range(8, s, 32):
    for x in range(4, s, 16):
        yo = y + (16 if (x // 16) % 2 else 0)
        a[yo % s:(yo % s) + 3, x + 2:x + 5] = (150, 96, 80)
a = shade(a, noise(s, s, 1.5), 0.14)
save("wallpaper_stripe.png", a)

img = Image.new("RGB", (128, 128), (178, 140, 138))
d = ImageDraw.Draw(img)
for y in range(0, 128, 32):
    for x in range(0, 128, 32):
        ox = x + (16 if (y // 32) % 2 else 0)
        for k in range(5):
            ang = k * 2 * math.pi / 5
            px, py = ox + 8 + 4 * math.cos(ang), y + 8 + 4 * math.sin(ang)
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(214, 206, 196))
        d.ellipse([ox + 6, y + 6, ox + 10, y + 10], fill=(196, 150, 70))
        d.line([ox + 8, y + 12, ox + 12, y + 24], fill=(110, 130, 96), width=2)
a = np.asarray(img, np.float32)
a = shade(a, noise(128, 128, 1.5), 0.16)
save("wallpaper_floral.png", a)

# Wood: straight veneer grain (stretched noise), boards every 32 px
s = 128
yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
g = noise(s, 8, 6, 3)                                    # thin horizontal strip of noise ...
g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((s, s), Image.BICUBIC), np.float32) / 255.0
streak = np.asarray(Image.fromarray((rng.random((s, 4)) * 255).astype(np.uint8)).resize((s, s), Image.BILINEAR),
                    np.float32) / 255.0                  # ... plus fine vertical-ish streaks
grain_v = np.clip(0.55 * g + 0.45 * streak.T, 0, 1)
grain_v = 0.5 + (grain_v - 0.5) * 0.9 + np.sin(xx * 0.9 + g * 6) * 0.06
a = np.stack([112 + 46 * grain_v, 74 + 30 * grain_v, 44 + 16 * grain_v], -1)
a[:, ::32] *= 0.72
save("wood.png", shade(a, noise(s, s, 3), 0.08))
a = np.stack([176 + 34 * grain_v, 140 + 26 * grain_v, 98 + 18 * grain_v], -1)
a[:, ::32] *= 0.82
save("wood_light.png", shade(a, noise(s, s, 3), 0.06))

# Fabrics
f = solid(64, 64, (104, 116, 136))
f = shade(f, noise(64, 64, 6), 0.2) + grain(64, 64, 26)[..., None]
save("fabric_cubicle.png", f)
s = 64
yy, xx = np.mgrid[0:s, 0:s]
f = solid(s, s, (120, 84, 60))
f[(xx % 16) < 3] = (150, 110, 70)
f[(yy % 16) < 3] = (96, 64, 44)
f[((xx % 16) < 3) & ((yy % 16) < 3)] = (170, 140, 90)
f = shade(f, noise(s, s, 6), 0.2) + grain(s, s, 20)[..., None]
save("fabric_sofa.png", f)
s = 128
img = Image.new("RGB", (s, s), (70, 90, 140))
d = ImageDraw.Draw(img)
for y in range(0, s, 32):
    for x in range(0, s, 32):
        d.polygon([(x + 16, y + 2), (x + 30, y + 16), (x + 16, y + 30), (x + 2, y + 16)], fill=(200, 120, 80))
        d.polygon([(x + 16, y + 9), (x + 23, y + 16), (x + 16, y + 23), (x + 9, y + 16)], fill=(230, 200, 120))
a = shade(np.asarray(img, np.float32), noise(s, s, 2), 0.2)
save("duvet.png", a)
c = solid(64, 64, (150, 188, 180))
yy, xx = np.mgrid[0:64, 0:64]
c[((xx // 8 + yy // 8) % 2) == 0] *= 0.9
save("curtain_ward.png", shade(c, noise(64, 64, 3), 0.1))
c = solid(64, 64, (130, 60, 54))
c[(xx % 8) < 2] *= 0.8
save("curtain_home.png", shade(c, noise(64, 64, 3), 0.15))
save("blanket_hosp.png", shade(solid(64, 64, (222, 226, 230)), noise(64, 64, 3), 0.1) + grain(64, 64, 8)[..., None])
save("sheet_morgue.png", shade(solid(64, 64, (226, 230, 232)), noise(64, 64, 2), 0.12))

# Steel
st = solid(64, 64, (170, 176, 180))
st = shade(st, noise(64, 4, 8)[None, ...].repeat(16, 0).reshape(64, 64) if False else noise(64, 64, 8), 0.12)
for y in range(64):
    st[y] *= 0.95 + 0.05 * math.sin(y * 1.7)
save("steel.png", st)

# Plastic sheeting (isolation)
p = solid(64, 64, (220, 232, 236))
p = shade(p, noise(64, 64, 2), 0.2)
save("plastic.png", p)


# ---------------------------------------------------------------- signs / posters
def poster(name, w, h, bg, lines, fg=(20, 20, 20), border=None, fnt="arialbd.ttf"):
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    y = 4
    for text, size, col in lines:
        f = font(fnt, size)
        tw = d.textlength(text, font=f)
        d.text(((w - tw) / 2, y), text, font=f, fill=col or fg)
        y += size + 3
    if border:
        d.rectangle([0, 0, w - 1, h - 1], outline=border, width=3)
    a = np.asarray(img, np.float32)
    a = shade(a, noise(w, h, 1.5), 0.15)
    save(name, a)


poster("sign_exit.png", 64, 32, (20, 120, 50), [("EXIT", 22, (240, 255, 240))])
poster("sign_ward.png", 128, 48, (24, 60, 120), [("WARD 4", 20, (240, 240, 240)), ("ISOLATION  >", 12, (220, 220, 180))])
poster("sign_radiology.png", 128, 32, (240, 240, 232), [("<  RADIOLOGY", 16, (30, 50, 110))])
poster("poster_wash.png", 96, 128, (236, 232, 212), [("WASH", 26, (160, 30, 30)), ("YOUR", 26, (160, 30, 30)),
                                                  ("HANDS", 26, (160, 30, 30)), ("it saves lives", 10, (40, 40, 40))],
       border=(160, 30, 30))
poster("poster_flu.png", 96, 128, (250, 220, 70), [("FLU", 34, (20, 20, 20)), ("SEASON", 18, (20, 20, 20)),
                                                 ("get your", 12, (20, 20, 20)), ("shot today", 12, (20, 20, 20)),
                                                 ("ASK STAFF", 12, (180, 30, 30))], border=(20, 20, 20))
poster("poster_nosmoke.png", 96, 96, (240, 240, 240), [("NO", 30, (190, 20, 20)), ("SMOKING", 18, (20, 20, 20))],
       border=(190, 20, 20))
poster("sign_bio.png", 128, 96, (250, 210, 40), [("ISOLATION", 20, (20, 20, 20)), ("AUTHORIZED", 12, (20, 20, 20)),
                                                ("PERSONNEL ONLY", 12, (20, 20, 20)), ("masks required", 11, (150, 20, 20))],
       border=(20, 20, 20))
poster("sign_restroom.png", 64, 64, (40, 70, 140), [("WC", 26, (240, 240, 240)), ("RESTROOM", 9, (240, 240, 240))])
poster("sign_morgue.png", 128, 32, (210, 214, 214), [("B2  -  PATHOLOGY", 14, (30, 30, 30))])
poster("memo.png", 64, 80, (240, 238, 226), [("MEMO", 12, (20, 20, 20)), ("all staff", 8, (60, 60, 60)),
                                            ("report any", 8, (60, 60, 60)), ("unusual", 8, (60, 60, 60)),
                                            ("illness", 8, (60, 60, 60)), ("to HR", 8, (60, 60, 60))])

# Calendar March 1997
img = Image.new("RGB", (96, 128), (244, 240, 230))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 95, 52], fill=(70, 120, 160))
d.polygon([(0, 52), (40, 22), (70, 40), (95, 18), (95, 52)], fill=(60, 110, 70))
d.text((20, 56), "MARCH 1997", font=font("arialbd.ttf", 11), fill=(150, 20, 20))
for i in range(31):
    cx, cy = 6 + (i + 6) % 7 * 12, 74 + (i + 6) // 7 * 10
    d.text((cx, cy), str(i + 1), font=font("arial.ttf", 7), fill=(30, 30, 30))
    if i + 1 in (14,):
        d.ellipse([cx - 2, cy - 1, cx + 10, cy + 9], outline=(200, 20, 20))
save("calendar.png", np.asarray(img, np.float32))

# Clock face
img = Image.new("RGB", (64, 64), (236, 236, 230))
d = ImageDraw.Draw(img)
d.ellipse([1, 1, 62, 62], outline=(20, 20, 20), width=3)
for k in range(12):
    a_ = k * math.pi / 6
    d.line([32 + 24 * math.sin(a_), 32 - 24 * math.cos(a_), 32 + 28 * math.sin(a_), 32 - 28 * math.cos(a_)],
           fill=(20, 20, 20), width=2)
d.line([32, 32, 32 + 14 * math.sin(4.1), 32 - 14 * math.cos(4.1)], fill=(10, 10, 10), width=3)
d.line([32, 32, 32 + 22 * math.sin(0.8), 32 - 22 * math.cos(0.8)], fill=(10, 10, 10), width=2)
save("clock.png", np.asarray(img, np.float32))

# Vending machine front
img = Image.new("RGB", (96, 192), (180, 20, 24))
d = ImageDraw.Draw(img)
d.rectangle([8, 30, 70, 160], fill=(30, 30, 34))
cols = [(220, 30, 30), (30, 90, 200), (240, 200, 40), (40, 160, 70), (230, 120, 30), (200, 200, 210)]
for r in range(6):
    for k in range(4):
        c = cols[(r + k * 2) % 6]
        d.rectangle([12 + k * 14, 36 + r * 20, 22 + k * 14, 50 + r * 20], fill=c)
d.text((10, 6), "COLD DRINKS", font=font("arialbd.ttf", 12), fill=(255, 255, 255))
d.rectangle([74, 40, 90, 120], fill=(60, 60, 66))
d.rectangle([10, 168, 68, 184], fill=(20, 20, 20))
save("vending.png", np.asarray(img, np.float32))

# Corkboard
img = Image.new("RGB", (128, 96), (176, 132, 84))
d = ImageDraw.Draw(img)
for k in range(9):
    x, y = random.randint(2, 100), random.randint(2, 70)
    c = random.choice([(240, 240, 230), (250, 240, 140), (200, 230, 250), (250, 200, 210)])
    d.rectangle([x, y, x + 24, y + 22], fill=c)
    for l in range(4):
        d.line([x + 3, y + 5 + l * 4, x + 20, y + 5 + l * 4], fill=(90, 90, 90))
    d.ellipse([x + 10, y - 1, x + 14, y + 3], fill=(200, 30, 30))
a = np.asarray(img, np.float32)
a = shade(a, noise(128, 96, 4), 0.2)
save("corkboard.png", a)

# Windows
w, h = 128, 128
sky = np.zeros((h, w, 3), np.float32)
for y in range(h):
    t = y / h
    sky[y] = (226 + 20 * t, 236 + 10 * t, 244)
n = noise(w, h, 2, 3)
trees = (np.arange(h)[:, None] > (h * 0.55 + (n[0][None, :] - 0.5) * 50))
sky[trees] = np.array([90, 104, 88]) * (0.7 + n[trees][:, None] * 0.6)
save("window_day.png", sky)
nt = np.zeros((h, w, 3), np.float32)
for y in range(h):
    t = y / h
    nt[y] = (10 + 22 * t, 14 + 26 * t, 36 + 40 * t)
for k in range(28):
    x, y = random.randint(0, w - 4), random.randint(int(h * 0.55), h - 4)
    nt[y:y + 3, x:x + 2] = (250, 220, 140)
save("window_night.png", nt)

# Painting + framed photo
img = Image.new("RGB", (96, 64), (120, 150, 190))
d = ImageDraw.Draw(img)
d.polygon([(0, 40), (30, 18), (52, 34), (74, 14), (96, 36), (96, 64), (0, 64)], fill=(70, 100, 80))
d.rectangle([0, 50, 96, 64], fill=(90, 120, 60))
d.ellipse([70, 6, 84, 20], fill=(250, 230, 170))
save("painting.png", shade(np.asarray(img, np.float32), noise(96, 64, 3), 0.25))
img = Image.new("RGB", (48, 64), (200, 190, 170))
d = ImageDraw.Draw(img)
for k, x in enumerate((6, 20, 32)):
    d.ellipse([x, 14, x + 10, 24], fill=(220, 180, 150))
    d.rectangle([x - 1, 24, x + 11, 52], fill=[(160, 50, 50), (50, 80, 150), (230, 200, 80)][k])
save("photo.png", shade(np.asarray(img, np.float32), noise(48, 64, 3), 0.2))

# Scrawled wall (insanity)
s = 256
a = solid(s, s, (214, 206, 186))
a = shade(a, noise(s, s, 1.5, 4), 0.14)
img = Image.fromarray(a.astype(np.uint8))
d = ImageDraw.Draw(img)
hand = "Inkfree.ttf|segoepr.ttf|segoesc.ttf|comic.ttf"
phrases = [("IT'S IN THE", 30, (20, 18, 30), (16, 12), -4), ("WATER", 46, (130, 10, 10), (40, 44), 3),
           ("THEY KNOW", 22, (20, 18, 30), (120, 110), -8), ("don't sleep", 20, (30, 30, 60), (12, 150), 6),
           ("DON'T SLEEP", 18, (20, 18, 30), (130, 196), -3), ("slop", 26, (90, 10, 10), (30, 205), 10)]
for text, size, col, (x, y), ang in phrases:
    layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.text((x, y), text, font=font(hand, size), fill=col + (235,))
    layer = layer.rotate(ang, center=(x + 40, y + 10), resample=Image.BICUBIC)
    img.paste(layer, (0, 0), layer)
d = ImageDraw.Draw(img)
for g in range(5):
    x0 = 170 + g * 14
    for t in range(4):
        d.line([x0 + t * 3, 20, x0 + t * 3 + 1, 44], fill=(30, 30, 40), width=2)
    d.line([x0 - 2, 40, x0 + 13, 24], fill=(30, 30, 40), width=2)
for k in range(6):
    x, y = random.randint(150, 240), random.randint(60, 100)
    d.line([x, y, x + random.randint(-30, 30), y + random.randint(10, 40)], fill=(40, 30, 30), width=1)
save("wall_scrawl.png", np.asarray(img, np.float32))

# Blood / sick decals (RGBA, used on floors)
def splat(name, rgb, size=128, lumps=14, seed=0):
    r = np.random.default_rng(seed)
    img = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(img)
    c = size / 2
    d.ellipse([c - size * 0.26, c - size * 0.2, c + size * 0.26, c + size * 0.22], fill=255)
    for k in range(lumps):
        ang = r.random() * 6.283
        dist = size * (0.15 + r.random() * 0.28)
        rad = size * (0.03 + r.random() * 0.09)
        x, y = c + math.cos(ang) * dist, c + math.sin(ang) * dist
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=255)
    m = img.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 110 else 0)
    n = noise(size, size, 3)
    col = np.ones((size, size, 3), np.float32) * np.array(rgb, np.float32)
    col *= (0.75 + n[..., None] * 0.5)
    rgba = np.concatenate([col, np.asarray(m, np.float32)[..., None]], -1)
    Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, name))


splat("decal_blood.png", (96, 8, 10), seed=3)
splat("decal_blood2.png", (110, 12, 12), seed=8, lumps=22)
splat("decal_sick.png", (150, 140, 60), seed=5)


# ---------------------------------------------------------------- skin overlays (masks, greyscale)
def blotch(name, size, density, rmin, rmax, seed, soft=1.5):
    r = np.random.default_rng(seed)
    img = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(img)
    for k in range(int(density)):
        x, y = r.random() * size, r.random() * size
        rad = rmin + r.random() * (rmax - rmin)
        v = int(150 + r.random() * 105)
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                d.ellipse([x + ox - rad, y + oy - rad, x + ox + rad, y + oy + rad], fill=v)
    img = img.filter(ImageFilter.GaussianBlur(soft))
    img.save(os.path.join(OUT, name))


blotch("mask_rash.png", 256, 900, 1.5, 4.5, 11)
blotch("mask_lesion.png", 256, 140, 3, 9, 12, soft=1.0)
blotch("mask_necro.png", 256, 60, 10, 34, 13, soft=4)
# Veins: random walk lines
img = Image.new("L", (256, 256), 0)
d = ImageDraw.Draw(img)
r = np.random.default_rng(14)
for k in range(70):
    x, y = r.random() * 256, r.random() * 256
    ang = r.random() * 6.283
    w_ = 2
    for step in range(30):
        nx, ny = x + math.cos(ang) * 4, y + math.sin(ang) * 4
        d.line([x, y, nx, ny], fill=220, width=w_)
        x, y = nx % 256, ny % 256
        ang += (r.random() - 0.5) * 0.9
img.filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(OUT, "mask_veins.png"))
# ---------------------------------------------------------------- ECG monitor image sequences (30 fps, 180 frames)
def ecg_value(t):
    """One PQRST beat shape for phase t in 0..1."""
    v = 0.0
    v += 0.12 * math.exp(-((t - 0.18) / 0.03) ** 2)       # P
    v -= 0.10 * math.exp(-((t - 0.30) / 0.008) ** 2)      # Q
    v += 1.00 * math.exp(-((t - 0.32) / 0.010) ** 2)      # R
    v -= 0.25 * math.exp(-((t - 0.345) / 0.010) ** 2)    # S
    v += 0.22 * math.exp(-((t - 0.55) / 0.05) ** 2)       # T
    return v


def ecg_sequence(mode, frames=180, w=128, h=96):
    d = os.path.join(OUT, f"ecg_{mode}")
    os.makedirs(d, exist_ok=True)
    fnt = font("consolab.ttf|cour.ttf", 12)
    sweep = 2.6                      # seconds per sweep across the screen
    hist = {}
    r = random.Random(hash(mode) & 0xffff)
    phase, t_prev = 0.0, 0.0
    samples = []                     # (time, value, bpm)
    for i in range(frames * 8):
        t = i / (30.0 * 8)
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
        if bpm > 0:
            phase += (t - t_prev) * bpm / 60.0
            v = ecg_value(phase % 1.0)
            if mode == "fail" and t > 2.4:
                v = v * 0.6 + 0.35 * math.sin(t * 37.0) * r.random()
        else:
            v = 0.0
        samples.append((t, v, bpm))
        t_prev = t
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
            y = h * 0.62 - v * h * 0.36
            pts.append((x, y))
        for a_, b_ in zip(pts, pts[1:]):
            if b_[0] > a_[0]:
                dr.line([a_, b_], fill=(90, 255, 120), width=2)
        cur = samples[min(len(samples) - 1, int(tnow * 240))][2]
        hr = "---" if cur <= 0 else str(int(cur))
        col = (255, 70, 60) if (cur <= 0 or cur > 120 or cur < 50) and (fi // 10) % 2 == 0 else (90, 255, 120)
        dr.text((w - 44, 3), f"HR{hr:>4}", font=fnt, fill=col)
        dr.text((3, 3), "II", font=fnt, fill=(90, 255, 120))
        dr.text((3, h - 15), "SpO2 " + ("--" if cur <= 0 else str(97 if mode == "normal" else 88)), font=fnt,
                fill=(120, 200, 255))
        img.save(os.path.join(d, f"{fi + 1:04d}.png"))


for mode in ("normal", "slow", "fast", "fail", "flat"):
    ecg_sequence(mode)


# ================================================================ set dressing (dress_modern.py), added last so every
# texture above keeps its noise. Made-up text only: no real brands, logos or protected emblems.
def _img(name, img, dirt=0.12, sc=2):
    a = np.asarray(img.convert("RGB"), np.float32)
    if dirt:
        a = shade(a, noise(a.shape[1], a.shape[0], sc), dirt)
    save(name, a)


def _rgba(name, img):
    img.save(os.path.join(OUT, name))


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
       "8": "abcdefg", "9": "abcfgd", "-": "g", " ": ""}


def seven_seg(d, x, y, text, h, col, dim=None, th=2):
    """Draw LED digits: h = digit height in px, ':' takes a narrow cell."""
    w = h // 2
    for ch in text:
        if ch == ":":
            d.rectangle([x + 1, y + h // 3 - 1, x + 2, y + h // 3], fill=col)
            d.rectangle([x + 1, y + 2 * h // 3 - 1, x + 2, y + 2 * h // 3], fill=col)
            x += 5
            continue
        segs = {"a": [x + 1, y, x + w - 1, y + th - 1], "b": [x + w - th + 1, y + 1, x + w, y + h // 2 - 1],
                "c": [x + w - th + 1, y + h // 2 + 1, x + w, y + h - 1], "d": [x + 1, y + h - th + 1, x + w - 1, y + h],
                "e": [x, y + h // 2 + 1, x + th - 1, y + h - 1], "f": [x, y + 1, x + th - 1, y + h // 2 - 1],
                "g": [x + 1, y + h // 2 - th // 2, x + w - 1, y + h // 2 + (th - 1) // 2]}
        for k, r_ in segs.items():
            on = k in SEG.get(ch, "")
            if on or dim:
                d.rectangle(r_, fill=col if on else dim)
        x += w + 3


# LED displays (emissive): bedside alarm clock, VCR clock, ticket "now serving" board
img = Image.new("RGB", (64, 32), (14, 4, 4))
seven_seg(ImageDraw.Draw(img), 6, 6, "3:47", 20, (255, 40, 30), dim=(40, 8, 8), th=3)
_img("led_clock.png", img, 0)
img = Image.new("RGB", (64, 32), (14, 4, 4))
seven_seg(ImageDraw.Draw(img), 6, 6, "2:09", 20, (255, 40, 30), dim=(40, 8, 8), th=3)
_img("led_clock2.png", img, 0)
img = Image.new("RGB", (96, 24), (10, 12, 10))
d = ImageDraw.Draw(img)
seven_seg(d, 30, 4, "12:00", 14, (90, 255, 140), dim=(10, 30, 16))
d.text((4, 7), "PLAY", font=font("arial.ttf", 8), fill=(70, 200, 110))
_img("vcr_led.png", img, 0)
img = Image.new("RGB", (128, 48), (16, 14, 14))
d = ImageDraw.Draw(img)
d.text((6, 4), "NOW SERVING", font=font("arialbd.ttf", 11), fill=(230, 230, 220))
seven_seg(d, 30, 20, "047", 22, (255, 50, 30), dim=(45, 10, 8), th=3)
_img("ticket_display.png", img, 0)

# Newspaper (fictional local daily), magazines, a paperback stack, VHS labels
img = Image.new("RGB", (96, 128), (214, 210, 196))
d = ImageDraw.Draw(img)
d.text((8, 2), "THE LANTERN", font=font("georgiab.ttf|arialbd.ttf", 11), fill=(20, 20, 20))
d.line([4, 15, 92, 15], fill=(30, 30, 30))
d.text((5, 18), "MYSTERY", font=font("arialbd.ttf", 15), fill=(15, 15, 15))
d.text((5, 34), "BUG: WARDS ON ALERT", font=font("ARIALNB.TTF|arialbd.ttf", 9), fill=(15, 15, 15))
d.rectangle([5, 47, 50, 82], fill=(120, 118, 110))
for k in range(16):
    x0 = 54 if k < 8 else 5
    y0 = 48 + (k % 8) * 5 if k < 8 else 86 + (k - 8) * 5
    d.line([x0, y0, x0 + (38 if k < 8 else 86), y0], fill=(90, 90, 86))
_img("newspaper.png", img, 0.1)
covers = [((200, 40, 60), "CHATTER", (250, 240, 90)), ((40, 120, 190), "GLOW", (255, 255, 255)),
          ((240, 200, 60), "HOME DAYS", (40, 30, 30)), ((30, 30, 36), "TV LISTINGS", (250, 90, 60))]
img = Image.new("RGB", (128, 80), (0, 0, 0))
d = ImageDraw.Draw(img)
for k, (bg, title, fg) in enumerate(covers):
    x = k * 32
    d.rectangle([x, 0, x + 31, 79], fill=bg)
    d.text((x + 2, 2), title[:7], font=font("ARIALNB.TTF|arialbd.ttf", 9), fill=fg)
    d.ellipse([x + 6, 22, x + 26, 42], fill=(220, 180, 150))
    d.rectangle([x + 4, 42, x + 28, 70], fill=tuple(int(c * 0.6) for c in bg))
    for l in range(3):
        d.line([x + 3, 72 + l * 2, x + 20, 72 + l * 2], fill=fg)
_img("magazines.png", img, 0.1)
img = Image.new("RGB", (128, 32), (0, 0, 0))
d = ImageDraw.Draw(img)
x = 0
r_ = random.Random(1997)
while x < 128:
    w_ = r_.randint(5, 11)
    c = r_.choice([(130, 30, 30), (30, 60, 110), (40, 90, 50), (200, 170, 90), (60, 40, 30), (180, 180, 170),
                   (90, 30, 80), (210, 120, 40)])
    d.rectangle([x, r_.randint(0, 6), x + w_ - 1, 31], fill=c)
    d.line([x + 1, 8, x + w_ - 2, 8], fill=(220, 200, 120))
    d.line([x + 1, 26, x + w_ - 2, 26], fill=(220, 200, 120))
    x += w_
_img("books.png", img, 0.12)
img = Image.new("RGB", (64, 16), (24, 24, 26))
d = ImageDraw.Draw(img)
d.rectangle([4, 3, 60, 12], fill=(236, 232, 220))
d.text((7, 3), "XMAS 96", font=font("Inkfree.ttf|comic.ttf", 8), fill=(30, 30, 120))
_img("vhs_label.png", img, 0)

# Office: a desktop on the CRT (generic, no OS logo), a night-time screen, ring binder spines, keyboard keys
img = Image.new("RGB", (64, 48), (0, 112, 120))
d = ImageDraw.Draw(img)
for k in range(4):
    d.rectangle([3, 3 + k * 10, 9, 9 + k * 10], fill=(230, 230, 210))
d.rectangle([16, 6, 60, 38], fill=(192, 192, 192))
d.rectangle([16, 6, 60, 10], fill=(0, 0, 128))
d.rectangle([18, 12, 58, 36], fill=(255, 255, 255))
for k in range(1, 6):
    d.line([18, 12 + k * 4, 58, 12 + k * 4], fill=(170, 170, 170))
for k in range(1, 4):
    d.line([18 + k * 10, 12, 18 + k * 10, 36], fill=(170, 170, 170))
d.rectangle([0, 43, 63, 47], fill=(192, 192, 192))
d.rectangle([1, 44, 9, 46], fill=(160, 160, 160))
_img("crt_desktop.png", img, 0)
img = Image.new("RGB", (64, 48), (0, 0, 0))
d = ImageDraw.Draw(img)
for k, t in enumerate(["C:\\>", "C:\\>run", "bad cmd", "C:\\>", "WATER", "C:\\>_"]):
    d.text((2, 1 + k * 7), t, font=font("consola.ttf|cour.ttf", 7), fill=(170, 170, 170))
_img("crt_night.png", img, 0)
img = Image.new("RGB", (128, 40), (0, 0, 0))
d = ImageDraw.Draw(img)
labels = ["1996", "Q1 97", "ACCTS", "STAFF", "SALES", "MISC", "Q4 96", "H&S"]
cols = [(30, 60, 120), (150, 30, 30), (30, 100, 60), (40, 40, 44), (200, 170, 40), (30, 60, 120), (110, 40, 110),
        (40, 40, 44)]
for k in range(8):
    x = k * 16
    d.rectangle([x, 0, x + 15, 39], fill=cols[k])
    d.rectangle([x + 3, 6, x + 12, 22], fill=(236, 234, 222))
    d.text((x + 3, 8), labels[k][:3], font=font("arial.ttf", 6), fill=(20, 20, 20))
    d.ellipse([x + 5, 28, x + 10, 33], fill=(20, 20, 20))
_img("binders.png", img, 0.12)
img = Image.new("RGB", (96, 32), (150, 146, 128))
d = ImageDraw.Draw(img)
for row in range(5):
    for k in range(15):
        x0 = 2 + k * 6 + (row % 2) * 2
        if x0 > 90:
            continue
        d.rectangle([x0, 2 + row * 6, x0 + 4, 6 + row * 6], fill=(206, 202, 186))
d.rectangle([20, 31 - 1, 70, 31], fill=(206, 202, 186))
_img("keyboard.png", img, 0.05)
img = Image.new("RGB", (64, 32), (200, 196, 180))
d = ImageDraw.Draw(img)
for k in range(2):
    d.rectangle([6, 4 + k * 9, 46, 10 + k * 9], fill=(40, 40, 40))
    d.rectangle([8, 6 + k * 9, 30, 8 + k * 9], fill=(20, 20, 20))
d.ellipse([52, 24, 56, 28], fill=(80, 255, 80))
_img("pc_front.png", img, 0.08)

# Hospital paperwork, notices and signs
img = Image.new("RGB", (64, 96), (240, 240, 232))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 63, 14], fill=(60, 90, 150))
d.text((4, 2), "OBS CHART", font=font("arialbd.ttf", 9), fill=(255, 255, 255))
for k in range(9):
    d.line([4, 20 + k * 8, 60, 20 + k * 8], fill=(150, 170, 200))
for k in range(8):
    d.line([4 + k * 7, 20, 4 + k * 7, 84], fill=(190, 200, 220))
pts = [(4 + k * 7, 60 - int(14 * math.sin(k * 0.9)) - k * 3) for k in range(9)]
d.line(pts, fill=(200, 30, 30), width=1)
_img("chart_clip.png", img, 0.08)
poster("notice_visiting.png", 96, 112, (30, 70, 140), [("VISITING", 16, (255, 255, 255)), ("HOURS", 16, (255, 255, 255)),
                                                       ("2pm - 4pm", 12, (250, 230, 120)), ("6pm - 8pm", 12, (250, 230, 120)),
                                                       ("2 visitors", 10, (230, 230, 230)), ("per bed", 10, (230, 230, 230))])
poster("notice_fire.png", 96, 112, (20, 60, 150), [("FIRE", 18, (255, 255, 255)), ("ACTION", 16, (255, 255, 255)),
                                                   ("raise the", 10, (255, 255, 255)), ("alarm", 10, (255, 255, 255)),
                                                   ("leave by the", 10, (255, 255, 255)), ("nearest exit", 10, (255, 255, 255)),
                                                   ("do not use lifts", 9, (255, 230, 120))])
poster("poster_bp.png", 96, 128, (240, 244, 248), [("KNOW", 18, (30, 60, 130)), ("YOUR", 18, (30, 60, 130)),
                                                   ("NUMBERS", 16, (190, 30, 40)), ("blood pressure", 9, (40, 40, 40)),
                                                   ("checks at the", 9, (40, 40, 40)), ("front desk", 9, (40, 40, 40))],
       border=(30, 60, 130))
poster("poster_ticket.png", 96, 64, (250, 250, 245), [("PLEASE", 14, (20, 20, 20)), ("TAKE A", 14, (20, 20, 20)),
                                                     ("NUMBER", 14, (190, 30, 30))], border=(190, 30, 30))
poster("sign_handgel.png", 64, 64, (240, 244, 248), [("CLEAN", 12, (20, 90, 60)), ("YOUR", 12, (20, 90, 60)),
                                                    ("HANDS", 12, (20, 90, 60)), ("here", 9, (60, 60, 60))],
       border=(20, 90, 60))
poster("sign_nilmouth.png", 64, 40, (250, 250, 250), [("NIL BY", 13, (190, 20, 20)), ("MOUTH", 13, (190, 20, 20))],
       border=(190, 20, 20))
poster("sign_staff.png", 96, 32, (230, 230, 226), [("STAFF ONLY", 14, (30, 30, 30))])
poster("sign_sluice.png", 96, 32, (230, 230, 226), [("SLUICE", 14, (30, 30, 30))])
poster("sign_linen.png", 96, 32, (230, 230, 226), [("LINEN", 14, (30, 30, 30))])
poster("sign_wards.png", 192, 40, (30, 70, 140), [("WARDS 1 - 6  >", 15, (255, 255, 255)),
                                                 ("<  MAIN EXIT   X-RAY  >", 10, (250, 230, 120))])
poster("sign_callpoint.png", 48, 48, (200, 30, 30), [("FIRE", 11, (255, 255, 255)), ("PUSH", 9, (255, 255, 255)),
                                                    ("HERE", 9, (255, 255, 255))])
poster("sign_extinguisher.png", 48, 64, (200, 30, 30), [("FIRE", 12, (255, 255, 255)), ("POINT", 10, (255, 255, 255))])
poster("sign_wetfloor.png", 64, 96, (250, 210, 30), [("CAUTION", 13, (20, 20, 20)), ("", 30, None),
                                                    ("WET", 14, (20, 20, 20)), ("FLOOR", 14, (20, 20, 20))])
img = Image.open(os.path.join(OUT, "sign_wetfloor.png"))
d = ImageDraw.Draw(img)
d.ellipse([26, 22, 34, 30], fill=(20, 20, 20))
d.line([30, 30, 24, 44], fill=(20, 20, 20), width=3)
d.line([24, 44, 34, 50], fill=(20, 20, 20), width=3)
d.line([24, 44, 16, 50], fill=(20, 20, 20), width=3)
d.line([27, 36, 38, 32], fill=(20, 20, 20), width=3)
d.line([10, 52, 50, 52], fill=(20, 20, 20), width=2)
img.save(os.path.join(OUT, "sign_wetfloor.png"))
poster("label_gloves.png", 64, 32, (240, 240, 250), [("GLOVES", 12, (30, 60, 140)), ("100  medium", 8, (40, 40, 40))])
poster("label_waste.png", 64, 32, (250, 210, 30), [("CLINICAL", 10, (20, 20, 20)), ("WASTE", 10, (20, 20, 20))])
img = Image.new("RGB", (128, 80), (238, 240, 238))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 127, 79], outline=(150, 150, 150), width=3)
hand = "Inkfree.ttf|comic.ttf"
rows = [("BED 1  R. HALE", (20, 40, 140)), ("BED 2  M. OKAFOR", (20, 40, 140)), ("BED 3  ---", (20, 40, 140)),
        ("BED 4  J. PRUITT  NBM", (190, 30, 30)), ("NIC: SUE", (20, 110, 50))]
for k, (t, c) in enumerate(rows):
    d.text((6, 6 + k * 14), t, font=font(hand, 10), fill=c)
_img("whiteboard.png", img, 0.06)
img = Image.new("RGB", (96, 32), (230, 232, 230))
d = ImageDraw.Draw(img)
for k, (lab, c) in enumerate([("O2", (240, 240, 240)), ("AIR", (40, 40, 40)), ("VAC", (250, 210, 30))]):
    x = 6 + k * 30
    d.ellipse([x, 6, x + 20, 26], fill=(150, 150, 150))
    d.ellipse([x + 3, 9, x + 17, 23], fill=c)
    d.text((x + 3, 0), lab, font=font("arialbd.ttf", 6), fill=(20, 20, 20))
_img("gas_panel.png", img, 0.05)

# Home: family photos, a child's drawing, tea towel, cereal box, tissue box, net curtain, dusk window
img = Image.new("RGB", (48, 64), (130, 160, 190))
d = ImageDraw.Draw(img)
d.rectangle([0, 40, 48, 64], fill=(90, 130, 70))
for k, (x, hgt, c) in enumerate([(6, 22, (180, 40, 40)), (18, 26, (40, 60, 120)), (31, 16, (230, 200, 60))]):
    d.ellipse([x, 52 - hgt - 8, x + 8, 52 - hgt], fill=(225, 185, 150))
    d.rectangle([x - 1, 52 - hgt, x + 9, 56], fill=c)
_img("photo_family.png", img, 0.2)
img = Image.new("RGB", (48, 64), (214, 206, 190))
d = ImageDraw.Draw(img)
d.ellipse([10, 14, 20, 24], fill=(225, 185, 150))
d.polygon([(8, 62), (15, 24), (24, 62)], fill=(250, 250, 248))
d.ellipse([27, 12, 37, 22], fill=(220, 180, 140))
d.rectangle([25, 22, 39, 62], fill=(30, 30, 36))
img = img.convert("L").convert("RGB")
a = np.asarray(img, np.float32) * np.array([1.0, 0.92, 0.78])
save("photo_wedding.png", shade(a, noise(48, 64, 3), 0.2))
img = Image.new("RGB", (64, 48), (250, 250, 246))
d = ImageDraw.Draw(img)
d.ellipse([46, 3, 60, 17], fill=(250, 200, 30))
d.rectangle([10, 22, 34, 42], outline=(200, 40, 40), width=2)
d.polygon([(8, 23), (22, 10), (36, 23)], outline=(40, 60, 200))
d.line([0, 44, 64, 44], fill=(40, 160, 60), width=2)
d.ellipse([42, 28, 50, 36], fill=(225, 185, 150))
d.line([46, 36, 46, 44], fill=(120, 40, 160), width=2)
d.text((4, 1), "MUM", font=font("comic.ttf", 9), fill=(200, 40, 200))
_img("kid_drawing.png", img, 0.05)
s = 64
a = solid(s, s, (236, 232, 220))
yy, xx = np.mgrid[0:s, 0:s]
a[(xx % 16) < 3] = (40, 90, 160)
a[(yy % 32) < 4] = (190, 50, 50)
save("tea_towel.png", shade(a, noise(s, s, 3), 0.15))
img = Image.new("RGB", (48, 64), (230, 150, 40))
d = ImageDraw.Draw(img)
d.text((3, 3), "OAT", font=font("arialbd.ttf", 14), fill=(120, 30, 20))
d.text((3, 18), "HOOPS", font=font("arialbd.ttf", 11), fill=(120, 30, 20))
d.ellipse([12, 34, 38, 58], fill=(250, 250, 240))
d.ellipse([16, 40, 34, 54], fill=(200, 140, 60))
_img("cereal_box.png", img, 0.1)
img = Image.new("RGB", (64, 32), (230, 220, 236))
d = ImageDraw.Draw(img)
for k in range(10):
    x, y = (k * 23) % 64, (k * 13) % 32
    d.ellipse([x, y, x + 6, y + 6], fill=(170, 120, 190))
d.ellipse([24, 10, 40, 20], fill=(250, 250, 250))
_img("tissue_box.png", img, 0.05)
img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
for y in range(0, 64, 8):
    for x in range(0, 64, 8):
        d.ellipse([x + 1, y + 1, x + 7, y + 7], outline=(245, 245, 240, 200))
for x in range(0, 64, 4):
    d.line([x, 0, x, 63], fill=(245, 245, 240, 90))
d.rectangle([0, 56, 63, 63], fill=(245, 245, 240, 150))
_rgba("net_curtain.png", img)
w, h = 128, 128
dk = np.zeros((h, w, 3), np.float32)
for y in range(h):
    t = y / h
    dk[y] = (40 + 120 * t, 50 + 70 * t, 90 + 10 * t)
n = noise(w, h, 2, 3)
trees = (np.arange(h)[:, None] > (h * 0.58 + (n[0][None, :] - 0.5) * 46))
dk[trees] = np.array([22, 24, 30]) * (0.8 + n[trees][:, None] * 0.4)
for k in range(9):
    x, y = random.randint(0, w - 6), random.randint(int(h * 0.7), h - 6)
    dk[y:y + 4, x:x + 3] = (250, 210, 130)
save("window_dusk.png", dk)
a = solid(64, 64, (226, 232, 230))
a = shade(a, noise(64, 64, 4, 3), 0.25)
yy, xx = np.mgrid[0:64, 0:64]
a[((xx + yy) % 6) < 1] *= 0.93
save("window_frosted.png", a)

# Grime: low-wall scuffs (trolleys, shoes, mops), damp stains, a wire-glass door pane, a vent grille
s = 128
n1 = noise(s, s // 2, 3, 4)
alpha = np.clip((n1 - 0.45) * 2.4, 0, 1)
fade = np.linspace(0.25, 1.0, s // 2)[:, None]
alpha = alpha * fade
r = np.random.default_rng(4)
for k in range(10):
    x, y = r.integers(0, s - 20), r.integers(s // 4, s // 2 - 4)
    alpha[y:y + 2, x:x + r.integers(6, 26)] = 0.85
rgba = np.zeros((s // 2, s, 4), np.float32)
rgba[..., :3] = (58, 50, 40)
rgba[..., 3] = alpha * 160
Image.fromarray(rgba.astype(np.uint8), "RGBA").save(os.path.join(OUT, "grime.png"))
s = 128
n1 = noise(s, s, 1.4, 4)
yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
rad = np.sqrt((xx - s / 2) ** 2 + (yy - s / 2) ** 2) / (s / 2)
m = np.clip((1.0 - rad) * 1.6 + (n1 - 0.5) * 1.4, 0, 1)
edge = np.clip(1.0 - np.abs(m - 0.35) * 8, 0, 1)
rgba = np.zeros((s, s, 4), np.float32)
rgba[..., :3] = np.stack([150 - 40 * edge, 125 - 40 * edge, 80 - 30 * edge], -1)
rgba[..., 3] = np.clip(m * 140 + edge * 90, 0, 220)
Image.fromarray(rgba.astype(np.uint8), "RGBA").save(os.path.join(OUT, "stain_damp.png"))
a = solid(64, 64, (60, 70, 72))
a = shade(a, noise(64, 64, 2), 0.3)
yy, xx = np.mgrid[0:64, 0:64]
a[((xx + yy) % 16 == 0) | ((xx - yy) % 16 == 0)] = (160, 165, 160)
a[:2, :] = a[-2:, :] = (150, 150, 150)
save("wire_glass.png", a)
a = solid(64, 64, (214, 212, 204))
a[4:60, 4:60] = (60, 60, 62)
for y in range(6, 60, 6):
    a[y:y + 3, 6:58] = (200, 198, 190)
save("vent.png", shade(a, noise(64, 64, 2), 0.1))
a = solid(64, 32, (202, 196, 180))
for y in range(4, 28, 4):
    a[y:y + 2, 4:60] = (70, 68, 64)
save("grille.png", a)


# ================================================================ dressing fixes (payphone, waiting-room TV, morgue toe
# tag), appended last so every texture above keeps its noise. Made-up text only.
def handset_icon(d, x, y, s, col):
    """A telephone handset pictogram in an s x s box: curved grip with an earpiece and a mouthpiece."""
    w = max(2, s // 4)
    d.arc([x, y + s * 0.08, x + s * 1.3, y + s * 0.92], 118, 242, fill=col, width=w)
    d.rounded_rectangle([x + s * 0.2, y, x + s * 0.7, y + s * 0.3], radius=max(1, s // 7), fill=col)
    d.rounded_rectangle([x + s * 0.2, y + s * 0.7, x + s * 0.7, y + s], radius=max(1, s // 7), fill=col)


# Payphone face: blue cap, LCD, keypad, coin slot plate, instruction card, coin return
img = Image.new("RGB", (64, 128), (168, 170, 174))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 63, 13], fill=(28, 62, 140))
d.text((14, 1), "PHONE", font=font("arialbd.ttf", 10), fill=(250, 250, 245))
d.rectangle([7, 18, 56, 31], fill=(40, 46, 40))
d.rectangle([9, 20, 54, 29], fill=(120, 170, 110))
d.text((11, 20), "COINS", font=font("consola.ttf|cour.ttf", 9), fill=(30, 50, 30))
d.rectangle([5, 36, 41, 86], fill=(26, 26, 30))
for r_ in range(4):
    for c_ in range(3):
        x0, y0 = 8 + c_ * 11, 39 + r_ * 12
        d.rectangle([x0, y0, x0 + 8, y0 + 9], fill=(214, 214, 208))
        d.rectangle([x0, y0 + 8, x0 + 8, y0 + 9], fill=(120, 120, 118))
d.rectangle([45, 36, 59, 62], fill=(205, 206, 208))
d.rectangle([51, 40, 53, 58], fill=(10, 10, 10))
d.rectangle([45, 66, 59, 74], fill=(200, 40, 30))
d.rectangle([6, 90, 58, 101], fill=(238, 232, 200))
for k in range(3):
    d.line([9, 92 + k * 3, 55 - k * 9, 92 + k * 3], fill=(70, 70, 80))
d.rectangle([18, 106, 46, 122], fill=(40, 40, 44))
d.rectangle([20, 108, 44, 116], fill=(190, 192, 196))
_img("payphone_face.png", img, 0.08)

# Payphone sign band: handset pictogram + PHONE, white on blue (canopy fascia)
img = Image.new("RGB", (128, 32), (28, 62, 140))
d = ImageDraw.Draw(img)
d.rectangle([1, 1, 126, 30], outline=(235, 238, 245))
handset_icon(d, 7, 5, 22, (250, 250, 250))
d.text((36, 3), "PHONE", font=font("arialbd.ttf", 23), fill=(250, 250, 250))
_img("sign_phone.png", img, 0.05)

# Waiting-room TV picture: daytime news (presenter, red lower third) | weather map, with scanlines
img = Image.new("RGB", (128, 48), (0, 0, 0))
d = ImageDraw.Draw(img)
for y in range(48):
    d.line([0, y, 63, y], fill=(26 + y // 3, 54 + y // 2, 120 + y))
d.rectangle([38, 6, 60, 26], fill=(200, 196, 150))
d.rectangle([40, 8, 58, 24], fill=(120, 150, 170))
d.rectangle([44, 14, 54, 24], fill=(210, 210, 205))
d.text((41, 7), "BUG?", font=font("arialbd.ttf", 7), fill=(150, 20, 20))
d.ellipse([16, 8, 29, 23], fill=(214, 168, 136))
d.chord([15, 6, 30, 18], 180, 360, fill=(60, 40, 28))
d.polygon([(8, 34), (12, 25), (33, 25), (37, 34)], fill=(24, 26, 44))
d.polygon([(20, 25), (25, 25), (22, 31)], fill=(235, 235, 235))
d.rectangle([0, 33, 63, 41], fill=(176, 20, 24))
d.text((2, 33), "MYSTERY BUG", font=font("arialbd.ttf", 8), fill=(255, 255, 255))
d.rectangle([0, 42, 63, 47], fill=(230, 230, 230))
d.text((2, 41), "WARDS ON ALERT", font=font("arial.ttf", 6), fill=(20, 20, 40))
d.rectangle([50, 1, 62, 6], fill=(240, 240, 240))
d.text((51, 0), "11:42", font=font("arial.ttf", 6), fill=(20, 20, 60))
x0 = 64
d.rectangle([x0, 0, 127, 47], fill=(40, 92, 176))
d.polygon([(x0 + 14, 4), (x0 + 30, 2), (x0 + 42, 8), (x0 + 40, 18), (x0 + 48, 26), (x0 + 44, 36), (x0 + 30, 40),
           (x0 + 22, 34), (x0 + 12, 30), (x0 + 16, 20), (x0 + 10, 12)], fill=(70, 150, 70))
d.polygon([(x0 + 50, 10), (x0 + 58, 8), (x0 + 60, 18), (x0 + 54, 20)], fill=(70, 150, 70))
d.ellipse([x0 + 18, 8, x0 + 28, 18], fill=(250, 210, 40))
for cx_, cy_ in ((x0 + 34, 22), (x0 + 24, 28)):
    d.ellipse([cx_ - 6, cy_ - 3, cx_ + 2, cy_ + 3], fill=(240, 240, 240))
    d.ellipse([cx_ - 2, cy_ - 5, cx_ + 6, cy_ + 3], fill=(240, 240, 240))
for tx_, ty_, t_ in ((x0 + 36, 10, "14"), (x0 + 13, 22, "12"), (x0 + 34, 30, "11")):
    d.rectangle([tx_ - 1, ty_, tx_ + 9, ty_ + 7], fill=(20, 20, 20))
    d.text((tx_, ty_ - 1), t_, font=font("arialbd.ttf", 7), fill=(255, 220, 60))
d.rectangle([x0, 40, 127, 47], fill=(20, 40, 110))
d.text((x0 + 2, 39), "WEATHER", font=font("arialbd.ttf", 8), fill=(255, 255, 255))
a = np.asarray(img, np.float32)
a[1::2] *= 0.8
save("tv_news.png", a)

# Morgue toe tag: buff card, reinforced hole, a few handwritten lines
img = Image.new("RGB", (24, 40), (234, 216, 164))
d = ImageDraw.Draw(img)
d.ellipse([8, 2, 15, 9], fill=(176, 150, 96))
d.ellipse([10, 4, 13, 7], fill=(40, 34, 26))
for k in range(4):
    d.line([3, 15 + k * 6, 20 - (k % 2) * 5, 14 + k * 6], fill=(40, 40, 70))
_img("toe_tag.png", img, 0.08)

print("textures ->", OUT)
