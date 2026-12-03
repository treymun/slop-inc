"""Paint the extra textures for the Transmission / Abilities tapes (airport gate, basement, barn, lab, blood bag).

Run:  python tools/tapes/make_textures_tx.py [out_dir]
Same rules as make_textures.py: everything generated, small and crunchy (the tapes are 320x240 through a VHS pass).
All names and signs are made up.
"""

import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "art_src/tapes/tex"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(2024)
random.seed(2024)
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
        arr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    arr.save(os.path.join(OUT, name))


def shade(rgb, n, amt):
    base = np.array(rgb, np.float32)[None, None, :]
    return base * (1.0 + (n[..., None] - 0.5) * 2.0 * amt)


# ---------------------------------------------------------------------------------------- surfaces
def concrete(name, rgb=(118, 116, 110), size=128, stains=True):
    n = noise(size, size, 2.0, 4)
    a = shade(rgb, n, 0.18)
    a += (rng.random((size, size, 1)) - 0.5) * 18
    if stains:
        s = noise(size, size, 0.6, 2)
        a *= (1.0 - np.clip((s - 0.62) * 2.2, 0, 0.35))[..., None]
    save(name, a)


def brick(name, size=128):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (150, 148, 140)  # mortar
    bh, bw = 10, 26
    for row in range(size // bh + 1):
        off = (bw // 2) * (row % 2)
        for col in range(-1, size // bw + 2):
            x0, y0 = col * bw + off + 1, row * bh + 1
            c = np.array((128, 58, 42), np.float32) * rng.uniform(0.75, 1.15)
            a[max(0, y0):min(size, y0 + bh - 2), max(0, x0):min(size, x0 + bw - 2)] = c
    n = noise(size, size, 2.0, 3)
    a *= (0.85 + 0.3 * n)[..., None]
    damp = noise(size, size, 0.5, 2)
    a *= (1.0 - np.clip((damp - 0.55) * 1.6, 0, 0.45))[..., None]
    save(name, a)


def planks(name, size=128, rgb=(122, 92, 60)):
    a = np.zeros((size, size, 3), np.float32)
    pw = 16
    for i in range(size // pw):
        c = np.array(rgb, np.float32) * rng.uniform(0.7, 1.1)
        grain = noise(pw, size, 1.0, 3)
        a[:, i * pw:(i + 1) * pw] = c * (0.8 + 0.4 * grain[..., None])
        a[:, i * pw] *= 0.45
    for _ in range(10):
        x, y = rng.integers(0, size, 2)
        a[max(0, y - 1):y + 2, max(0, x - 1):x + 2] *= 0.4  # nail holes / knots
    save(name, a)


def hay(name, size=128):
    img = Image.new("RGB", (size, size), (150, 120, 55))
    d = ImageDraw.Draw(img)
    for _ in range(900):
        x, y = rng.integers(0, size, 2)
        ln = rng.integers(4, 14)
        dx = rng.integers(-ln, ln)
        c = tuple(int(v) for v in np.array((205, 172, 88)) * rng.uniform(0.6, 1.15))
        d.line([x, y, x + dx, y + rng.integers(-3, 4)], fill=c, width=1)
    save(name, img)


def tiles_lab(name, size=128):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (204, 214, 216)
    n = 8
    s = size // n
    for i in range(n):
        for j in range(n):
            a[j * s:(j + 1) * s, i * s:(i + 1) * s] *= rng.uniform(0.94, 1.03)
    a[::s, :] = (150, 158, 160)
    a[:, ::s] = (150, 158, 160)
    save(name, a)


def carpet_airport(name, size=128):
    a = np.zeros((size, size, 3), np.float32)
    a[:] = (38, 52, 92)
    n = noise(size, size, 3.0, 3)
    a *= (0.8 + 0.4 * n)[..., None]
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    for y in range(0, size, 32):
        for x in range(0, size, 32):
            d.polygon([(x + 16, y + 6), (x + 26, y + 16), (x + 16, y + 26), (x + 6, y + 16)], outline=(150, 120, 60))
            d.point((x + 16, y + 16), fill=(180, 60, 50))
    save(name, img)


# ---------------------------------------------------------------------------------------- screens and signs
def departures(name):
    w, h = 256, 160
    img = Image.new("RGB", (w, h), (8, 8, 10))
    d = ImageDraw.Draw(img)
    f = font("consola.ttf|cour.ttf", 11)
    fb = font("consolab.ttf|courbd.ttf", 12)
    d.rectangle([0, 0, w, 16], fill=(20, 20, 28))
    d.text((6, 2), "DEPARTURES      14:52", font=fb, fill=(255, 190, 40))
    d.text((6, 20), "FLT    TO           GATE  REMARK", font=f, fill=(180, 180, 190))
    rows = [("SX 211", "LISBON", "14", "CANCELLED"), ("NA 090", "OSAKA", "9", "CANCELLED"), ("KR 552", "CAIRO", "14", "DELAYED"),
            ("SX 418", "LIMA", "3", "CANCELLED"), ("TA 007", "TORONTO", "11", "BOARDING"), ("MV 330", "PERTH", "14", "CANCELLED"),
            ("OL 121", "OSLO", "6", "CANCELLED"), ("BH 902", "MUMBAI", "2", "DELAYED"), ("SX 077", "QUITO", "14", "CANCELLED")]
    for i, (fl, to, g, rm) in enumerate(rows):
        y = 34 + i * 13
        col = (255, 190, 40)
        d.text((6, y), f"{fl:<7}{to:<13}{g:>3}", font=f, fill=col)
        rc = (255, 60, 50) if rm == "CANCELLED" else ((120, 255, 120) if rm == "BOARDING" else col)
        d.text((178, y), rm, font=f, fill=rc)
    # dot-matrix look: dark grid between the LEDs
    a = np.asarray(img, np.float32)
    a[::2, :] *= 0.55
    a[:, ::2] *= 0.75
    save(name, a)


def window_tarmac(name):
    w, h = 256, 160
    a = np.zeros((h, w, 3), np.float32)
    for y in range(h):
        t = y / h
        a[y] = np.array((20, 26, 48)) * (1 - t) + np.array((70, 60, 70)) * t
    img = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(img)
    hz = int(h * 0.62)
    d.rectangle([0, hz, w, h], fill=(30, 30, 34))
    for x in range(0, w, 9):
        d.point((x, hz + 6), fill=(255, 200, 90))
        d.point((x + 4, hz + 18), fill=(90, 160, 255))
    for x in range(0, w, 23):
        d.point((x, hz + 32), fill=(255, 80, 60))
    # terminal lights far away
    for _ in range(40):
        x = rng.integers(0, w)
        d.point((x, hz - rng.integers(1, 6)), fill=(255, 230, 170))
    save(name, img)


def plane_side(name):
    """Side view of a parked airliner (alpha), for the shape taxiing past the gate window."""
    w, h = 256, 96
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    body = (210, 212, 218, 255)
    d.rounded_rectangle([20, 40, 236, 64], radius=12, fill=body)
    d.polygon([(236, 46), (252, 52), (236, 60)], fill=body)                   # nose
    d.polygon([(24, 42), (8, 12), (30, 12), (56, 42)], fill=(170, 30, 34, 255))  # tail fin
    d.polygon([(100, 58), (150, 58), (120, 84), (96, 84)], fill=(180, 182, 190, 255))  # wing
    d.ellipse([110, 72, 136, 86], fill=(120, 120, 128, 255))                  # engine
    for x in range(60, 228, 8):
        d.rectangle([x, 47, x + 3, 51], fill=(255, 220, 140, 255))            # lit cabin windows
    d.rectangle([228, 45, 236, 51], fill=(30, 40, 60, 255))                    # cockpit
    d.point((10, 13), fill=(255, 40, 40, 255))
    save(name, img)


def sign_gate(name):
    img = Image.new("RGB", (160, 48), (40, 42, 46))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 159, 47], outline=(250, 200, 0), width=3)
    d.text((14, 8), "GATE 14", font=font("arialbd.ttf", 26), fill=(250, 200, 0))
    d.polygon([(132, 14), (148, 24), (132, 34)], fill=(250, 200, 0))
    save(name, img)


def poster(name, w, h, bg, lines, fg=(20, 20, 20), border=None):
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle([2, 2, w - 3, h - 3], outline=border, width=4)
    y = 10
    for (txt, size, col) in lines:
        f = font("arialbd.ttf", size)
        tw = d.textlength(txt, font=f)
        d.text(((w - tw) / 2, y), txt, font=f, fill=col or fg)
        y += size + 6
    a = np.asarray(img, np.float32)
    a *= (0.88 + 0.12 * noise(w, h, 1.5, 2))[..., None]
    save(name, a)


def dna_screen(name, frames=1):
    w, h = 128, 96
    img = Image.new("RGB", (w, h), (2, 12, 6))
    d = ImageDraw.Draw(img)
    import math
    for i in range(0, 80):
        y = 8 + i
        a = math.sin(i * 0.22) * 22
        x1, x2 = 40 + a, 40 - a
        d.point((x1, y), fill=(90, 255, 140))
        d.point((x2, y), fill=(60, 200, 255))
        if i % 5 == 0:
            d.line([x1, y, x2, y], fill=(40, 120, 70))
    f = font("consola.ttf|cour.ttf", 9)
    d.text((72, 10), "SEQ 0441", font=f, fill=(90, 255, 140))
    d.text((72, 24), "MATCH", font=f, fill=(90, 255, 140))
    d.text((72, 34), "  12.7%", font=f, fill=(255, 80, 60))
    d.text((72, 50), "RESIST", font=f, fill=(255, 200, 60))
    d.text((72, 60), "  +++", font=f, fill=(255, 80, 60))
    d.text((72, 78), "MUTATING", font=f, fill=(255, 80, 60))
    save(name, img)


def bag_label(name):
    img = Image.new("RGB", (64, 96), (120, 6, 10))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 12, 56, 58], fill=(236, 234, 226))
    d.text((14, 16), "O NEG", font=font("arialbd.ttf", 12), fill=(20, 20, 20))
    d.text((14, 32), "450 ml", font=font("arial.ttf", 10), fill=(20, 20, 20))
    for y in range(46, 56, 2):
        d.line([14, y, 50, y], fill=(30, 30, 30))
    a = np.asarray(img, np.float32)
    a[60:, :] *= 0.6 + 0.4 * noise(64, 36, 1.0, 2)[..., None]
    save(name, a)


def window_glare(name):
    w, h = 128, 96
    a = np.zeros((h, w, 3), np.float32)
    n = noise(w, h, 1.0, 2)
    a[:] = (255, 246, 214)
    a *= (0.85 + 0.15 * n)[..., None]
    a[int(h * 0.7):] *= np.array((0.95, 0.9, 0.75))  # parched yard
    save(name, a)


def calendar_heat(name):
    poster(name, 96, 128, (240, 236, 224), [("JULY", 16, (180, 30, 30)), ("1997", 12, None), ("", 4, None),
                                            ("HEAT", 14, (200, 90, 20)), ("WARNING", 12, (200, 90, 20)),
                                            ("STAY", 11, None), ("INDOORS", 11, None)], border=(180, 30, 30))


concrete("concrete.png")
concrete("concrete_dark.png", (86, 84, 80))
brick("brick.png")
planks("planks.png")
planks("planks_grey.png", rgb=(120, 116, 108))
hay("hay.png")
tiles_lab("tile_lab.png")
carpet_airport("carpet_airport.png")
departures("departures.png")
window_tarmac("window_tarmac.png")
plane_side("plane_side.png")
sign_gate("sign_gate.png")
dna_screen("dna_screen.png")
bag_label("bag_blood.png")
window_glare("window_glare.png")
calendar_heat("calendar_heat.png")
poster("poster_pest.png", 96, 128, (250, 214, 40), [("DANGER", 20, (180, 20, 20)), ("RAT", 18, None), ("POISON", 16, None),
                                                    ("", 2, None), ("KEEP AWAY", 11, None)],
       border=(20, 20, 20))
poster("poster_bsl.png", 96, 128, (236, 236, 230), [("BIOSAFETY", 13, (20, 20, 20)), ("LEVEL 3", 18, (200, 30, 30)), ("", 6, None),
                                                    ("AUTHORISED", 10, None), ("STAFF ONLY", 10, None), ("", 4, None)], border=(200, 30, 30))
poster("poster_poultry.png", 96, 128, (236, 230, 210), [("AVIAN", 16, (30, 30, 30)), ("FLU", 22, (190, 30, 30)), ("", 4, None),
                                                        ("REPORT SICK", 10, None), ("OR DEAD", 10, None), ("BIRDS", 10, None)], border=(30, 30, 30))
poster("poster_travel.png", 96, 128, (40, 90, 160), [("TRAVEL", 16, (255, 255, 255)), ("ADVISORY", 13, (255, 220, 60)), ("", 6, None),
                                                    ("FEVER?", 13, (255, 255, 255)), ("COUGH?", 13, (255, 255, 255)), ("", 4, None),
                                                    ("TELL STAFF", 10, (255, 220, 60))])
def ripple(name, size=64):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = np.hypot(xx - size / 2 + 0.5, yy - size / 2 + 0.5) / (size / 2)
    ring = np.exp(-((r - 0.82) / 0.07) ** 2) + 0.45 * np.exp(-((r - 0.55) / 0.06) ** 2)
    a = np.zeros((size, size, 4), np.float32)
    a[..., :3] = 235
    a[..., 3] = np.clip(ring, 0, 1) * 255 * (r < 1.0)
    Image.fromarray(a.astype(np.uint8), "RGBA").save(os.path.join(OUT, name))


def wire_mesh(name, size=64, step=8):
    a = np.zeros((size, size, 4), np.uint8)
    a[::step, :, :3] = (150, 150, 140)
    a[:, ::step, :3] = (150, 150, 140)
    a[::step, :, 3] = 255
    a[:, ::step, 3] = 255
    Image.fromarray(a, "RGBA").save(os.path.join(OUT, name))


ripple("ripple.png")
wire_mesh("wire_mesh.png")


# ---------------------------------------------------------------------------------------- remade / new tapes (v6.1)
# appended last (own generator) so every texture above keeps its exact pixels
rng2 = np.random.default_rng(6101)


def noise2(w, h, scale=1.0, octaves=3):
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gw, gh = max(2, int(4 * scale * 2 ** o)), max(2, int(4 * scale * 2 ** o))
        g = rng2.random((gh, gw)).astype(np.float32)
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += amp * np.asarray(img, np.float32) / 255.0
        tot += amp
        amp *= 0.5
    return acc / tot


def notice_boil(name, w=128, h=168):
    """Council flyer taped up in the kitchen: huge words, readable through a 320x240 VHS pass."""
    img = Image.new("RGB", (w, h), (250, 222, 40))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, 44], fill=(200, 24, 20))
    for txt, y, size, col in (("BOIL", 2, 40, (255, 255, 255)), ("WATER", 48, 30, (20, 20, 20)), ("NOTICE", 80, 22, (20, 20, 20)),
                              ("DO NOT", 108, 20, (200, 24, 20)), ("DRINK", 130, 30, (200, 24, 20))):
        f = font("arialbd.ttf", size)
        d.text(((w - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=col)
    a = np.asarray(img, np.float32) * (0.9 + 0.1 * noise2(w, h, 1.5, 2))[..., None]
    save(name, a)


def screen_align(name, w=128, h=96):
    img = Image.new("RGB", (w, h), (4, 16, 10))
    d = ImageDraw.Draw(img)
    f = font("consola.ttf|cour.ttf", 10)
    d.text((6, 4), "SEQ ALIGN", font=f, fill=(110, 255, 150))
    cols = [(90, 255, 140), (60, 200, 255), (255, 220, 80), (255, 120, 90)]
    for row in range(6):
        y = 22 + row * 10
        for k in range(26):
            d.rectangle([6 + k * 4, y, 8 + k * 4, y + 6], fill=cols[int(rng2.integers(0, 4))])
    d.rectangle([6, 84, 120, 90], outline=(110, 255, 150))
    d.rectangle([8, 86, 86, 88], fill=(110, 255, 150))
    save(name, img)


def screen_mismatch(name, w=128, h=96):
    """The sequencer's verdict: a red screen that says it plainly."""
    img = Image.new("RGB", (w, h), (190, 10, 10))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, w - 4, h - 4], outline=(255, 230, 230), width=3)
    for txt, y, size in (("MISMATCH", 14, 22), ("NO MATCH", 44, 16), ("CURE FAILED", 66, 14)):
        f = font("arialbd.ttf", size)
        d.text(((w - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=(255, 255, 255))
    save(name, img)


def label_rx(name, w=96, h=48):
    img = Image.new("RGB", (w, h), (246, 244, 236))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, 12], fill=(30, 70, 150))
    d.text((4, 0), "PHARMACY", font=font("arialbd.ttf", 10), fill=(255, 255, 255))
    d.text((4, 14), "AMOXICILLIN", font=font("arialbd.ttf", 12), fill=(20, 20, 20))
    d.text((4, 30), "500MG  3X DAY", font=font("arial.ttf", 10), fill=(40, 40, 40))
    save(name, img)


def decal_wet(name, size=64):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = np.hypot(xx - size / 2, yy - size / 2) / (size / 2)
    n = noise2(size, size, 1.2, 3)
    m = np.clip((1.0 - r) * 1.8 + (n - 0.5) * 1.4, 0, 1)
    a = np.zeros((size, size, 4), np.float32)
    a[..., 0], a[..., 1], a[..., 2] = 70, 66, 52
    a[..., 3] = np.clip(m * 1.6, 0, 1) * 200
    Image.fromarray(a.astype(np.uint8), "RGBA").save(os.path.join(OUT, name))


def mould(name, size=128):
    """Black mould bloom for damp walls (RGBA): dense dark core, furry grey-green edge, scattered spots."""
    n = noise2(size, size, 1.6, 4)
    n2 = noise2(size, size, 5.0, 2)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = np.hypot(xx - size / 2, yy - size / 2) / (size / 2)
    core = np.clip((n * 1.3 - r * 0.9 + 0.05) * 3.0, 0, 1)
    spots = (rng2.random((size, size)) < 0.04 * np.clip(1.2 - r, 0, 1)).astype(np.float32)
    spots = np.asarray(Image.fromarray((spots * 255).astype(np.uint8)).filter(__import__("PIL.ImageFilter", fromlist=["x"]).MaxFilter(3)), np.float32) / 255.0
    alpha = np.clip(np.maximum(core, spots * 0.9) * (0.75 + 0.35 * n2), 0, 1) * (r < 1.0)
    a = np.zeros((size, size, 4), np.float32)
    edge = np.clip(1.0 - core, 0, 1)
    a[..., 0] = 18 + 40 * edge
    a[..., 1] = 20 + 50 * edge
    a[..., 2] = 14 + 30 * edge
    a[..., 3] = alpha * 255
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, name))


def notes_fail(name, w=64, h=84):
    img = Image.new("RGB", (w, h), (244, 242, 232))
    d = ImageDraw.Draw(img)
    for y in range(10, h, 7):
        d.line([2, y, w - 3, y], fill=(170, 190, 220))
    for y in range(12, h - 6, 7):
        x = 6
        while x < w - 10:
            ln = int(rng2.integers(4, 12))
            d.line([x, y + 2, x + ln, y + 1], fill=(30, 30, 90))
            x += ln + 3
    d.line([8, 20, 56, 70], fill=(210, 20, 20), width=4)
    d.line([56, 20, 8, 70], fill=(210, 20, 20), width=4)
    save(name, img)


def sign_neuro(name, w=128, h=40):
    img = Image.new("RGB", (w, h), (30, 60, 120))
    d = ImageDraw.Draw(img)
    d.text((8, 6), "NEURO OBS", font=font("arialbd.ttf", 20), fill=(255, 255, 255))
    save(name, img)


notice_boil("notice_boil.png")
screen_align("screen_align.png")
screen_mismatch("screen_mismatch.png")
label_rx("label_rx.png")
decal_wet("decal_wet.png")
mould("mould.png")
notes_fail("notes_fail.png")
sign_neuro("sign_neuro.png")


def label_rx_big(name, w=160, h=96):
    """The antibiotics carton face for the opening insert: one word that reads through a VHS pass."""
    img = Image.new("RGB", (w, h), (248, 247, 242))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, 26], fill=(28, 70, 160))
    f = font("arialbd.ttf", 19)
    d.text(((w - d.textlength("ANTIBIOTIC", font=f)) / 2, 2), "ANTIBIOTIC", font=f, fill=(255, 255, 255))
    f = font("arialbd.ttf", 22)
    d.text(((w - d.textlength("AMOXICILLIN", font=f)) / 2, 34), "AMOXICILLIN", font=f, fill=(20, 20, 20))
    f = font("arialbd.ttf", 16)
    d.text(((w - d.textlength("500 mg  CAPSULES", font=f)) / 2, 66), "500 mg  CAPSULES", font=f, fill=(200, 24, 20))
    save(name, img)


label_rx_big("label_rx_big.png")


def duvet_plain(name, size=128):
    """A plain quilted duvet: soft dusty colour, faint stitched channels - nothing NIGHTSHOT can turn into a chessboard."""
    n = noise2(size, size, 1.2, 3)
    a = np.zeros((size, size, 3), np.float32)
    a[:] = np.array((150, 128, 132), np.float32)
    a *= (0.93 + 0.1 * n)[..., None]
    yy = np.arange(size)[:, None]
    stitch = (np.abs((yy % 32) - 16) < 1).astype(np.float32)
    puff = 0.96 + 0.06 * np.cos((yy % 32) / 32.0 * 2 * np.pi)
    a *= (puff * (1 - 0.06 * stitch))[..., None]
    save(name, a)


SEG7 = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg",
        "9": "abcfgd"}


def led_face(name, text, w=128, h=56):
    """A big bedside LED clock face (emissive), segments sharp enough to read across a dark bedroom."""
    img = Image.new("RGB", (w, h), (12, 3, 3))
    d = ImageDraw.Draw(img)
    dh, th = 40, 5
    x, y = 8, 8
    for ch in text:
        if ch == ":":
            d.rectangle([x + 2, y + 10, x + 6, y + 14], fill=(255, 45, 30))
            d.rectangle([x + 2, y + 26, x + 6, y + 30], fill=(255, 45, 30))
            x += 10
            continue
        dw = 22
        segs = {"a": [x + 2, y, x + dw - 2, y + th], "b": [x + dw - th, y + 2, x + dw, y + dh // 2 - 1], "c": [x + dw - th, y + dh // 2 + 1, x + dw, y + dh - 2],
                "d": [x + 2, y + dh - th, x + dw - 2, y + dh], "e": [x, y + dh // 2 + 1, x + th, y + dh - 2], "f": [x, y + 2, x + th, y + dh // 2 - 1],
                "g": [x + 2, y + dh // 2 - th // 2, x + dw - 2, y + dh // 2 + th // 2]}
        for k, r_ in segs.items():
            d.rectangle(r_, fill=(255, 45, 30) if k in SEG7.get(ch, "") else (34, 8, 8))
        x += dw + 6
    save(name, img)


duvet_plain("duvet_plain.png")
for t in ("3:12", "3:31", "3:47", "3:48"):
    led_face("led_" + t.replace(":", "") + ".png", t)
print("tx textures ->", OUT)
