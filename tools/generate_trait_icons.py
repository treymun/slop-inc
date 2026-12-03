"""Trait icons v2: one distinct icon per evolution trait, drawn as a consistent line-art family.

Usage: python tools/generate_trait_icons.py
Writes assets/icons/node_<icon>.png (128x128, white on transparent; the UI tints them) for every
`icon` named in data/upgrades/evolution_tree.json. Drawn at 512px on a 100x100 design grid and
downsampled, so strokes are crisp. Stroke weight, caps and padding are shared by every icon.
"""

import json
import math
import os

from PIL import Image, ImageDraw

M = 512            # master size
OUT = 128          # output size
K = M / 100.0      # design units -> pixels
SW = 6.2           # standard stroke (design units)
WHITE = (255, 255, 255, 255)
CLEAR = (0, 0, 0, 0)


class Pen:
    def __init__(self):
        self.img = Image.new("RGBA", (M, M), CLEAR)
        self.d = ImageDraw.Draw(self.img)

    def P(self, p):
        return (p[0] * K, p[1] * K)

    def line(self, pts, w=SW, col=WHITE):
        # Stamped round brush: perfectly smooth curves and round joins at any angle
        pp = [self.P(p) for p in pts]
        r = w * K / 2.0
        step = max(1.0, r * 0.25)
        for (x0, y0), (x1, y1) in zip(pp, pp[1:] if len(pp) > 1 else pp):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
            for i in range(n + 1):
                t = i / n
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                self.d.ellipse((x - r, y - r, x + r, y + r), fill=col)

    def curve(self, pts, w=SW, col=WHITE, n=40):
        """Quadratic/cubic Bezier through control points."""
        out = []
        for i in range(n + 1):
            t = i / n
            q = list(pts)
            while len(q) > 1:
                q = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(q, q[1:])]
            out.append(q[0])
        self.line(out, w, col)

    def circle(self, c, r, fill=False, w=SW, col=WHITE):
        x, y = self.P(c)
        rr = r * K
        if fill:
            self.d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)
        else:
            self.d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=col, width=int(w * K))

    def arc(self, c, r, a0, a1, w=SW, col=WHITE):
        pts = [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in [a0 + (a1 - a0) * i / 40 for i in range(41)]]
        self.line(pts, w, col)

    def poly(self, pts, fill=True, w=SW, col=WHITE):
        pp = [self.P(p) for p in pts]
        if fill:
            self.d.polygon(pp, fill=col)
        else:
            self.line(list(pts) + [pts[0]], w, col)

    def erase_circle(self, c, r):
        x, y = self.P(c)
        rr = r * K
        self.d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=CLEAR)

    def save(self, name):
        im = self.img.resize((OUT, OUT), Image.Resampling.LANCZOS)
        im.save(os.path.join("assets/icons", "node_%s.png" % name))


# ---------------- shared motifs ----------------
def drop(p, cx, cy, s, fill=False, w=SW):
    pts = []
    for i in range(41):
        a = math.radians(-90 + 360 * i / 40)
        r = s * (0.55 + 0.45 * (1 - math.sin(a)) / 2) if False else s
        x = cx + s * 0.62 * math.cos(a) * (0.35 + 0.65 * (1 + math.sin(a)) / 2)
        y = cy + s * 0.62 * math.sin(a) + s * 0.25
        pts.append((x, y))
    # teardrop: point at the top
    top = (cx, cy - s * 0.75)
    body = [(cx + s * 0.55 * math.cos(math.radians(a)), cy + s * 0.25 + s * 0.55 * math.sin(math.radians(a))) for a in range(-30, 211, 6)]
    shape = [top] + body[::-1] if False else [top] + [(cx + s * 0.55 * math.cos(math.radians(a)), cy + s * 0.25 + s * 0.55 * math.sin(math.radians(a))) for a in range(-35, 216, 5)]
    if fill:
        p.poly(shape, True)
    else:
        p.poly(shape, False, w)


def wind(p, y, x0=16, x1=78, amp=5, curl=True, w=SW):
    pts = [(x, y + amp * math.sin((x - x0) / (x1 - x0) * math.pi * 1.4)) for x in range(int(x0), int(x1) + 1, 2)]
    p.line(pts, w)
    if curl:
        ex, ey = pts[-1]
        p.arc((ex, ey - 6), 6, 90, -150, w)


def bird(p, cx, cy, s, w=SW):
    p.curve([(cx - s, cy - s * 0.25), (cx - s * 0.5, cy - s * 0.75), (cx, cy)], w)
    p.curve([(cx, cy), (cx + s * 0.5, cy - s * 0.75), (cx + s, cy - s * 0.25)], w)


def rod(p, cx, cy, l, r, ang, fill=False, w=SW):
    a = math.radians(ang)
    dx, dy = math.cos(a) * l / 2, math.sin(a) * l / 2
    nx, ny = -math.sin(a) * r, math.cos(a) * r
    if fill:
        p.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], r * 2)
    else:
        p.line([(cx - dx + nx, cy - dy + ny), (cx + dx + nx, cy + dy + ny)], w)
        p.line([(cx - dx - nx, cy - dy - ny), (cx + dx - nx, cy + dy - ny)], w)
        p.arc((cx + dx, cy + dy), r, math.degrees(a) - 90, math.degrees(a) + 90, w)
        p.arc((cx - dx, cy - dy), r, math.degrees(a) + 90, math.degrees(a) + 270, w)


def virus(p, cx, cy, r, spikes=10, w=SW, fill_core=False):
    p.circle((cx, cy), r, fill=fill_core, w=w)
    for i in range(spikes):
        a = math.radians(360 * i / spikes)
        x0, y0 = cx + math.cos(a) * r, cy + math.sin(a) * r
        x1, y1 = cx + math.cos(a) * (r + 8), cy + math.sin(a) * (r + 8)
        p.line([(x0, y0), (x1, y1)], w * 0.8)
        p.circle((x1, y1), 2.6, fill=True)


def shield(p, cx, cy, s, w=SW, fill=False):
    pts = [(cx, cy - s), (cx + s * 0.85, cy - s * 0.65), (cx + s * 0.8, cy + s * 0.1), (cx, cy + s), (cx - s * 0.8, cy + s * 0.1), (cx - s * 0.85, cy - s * 0.65)]
    p.poly(pts, fill, w)


def lungs(p, w=SW):
    p.line([(50, 18), (50, 46)], w)
    p.curve([(50, 40), (42, 44), (38, 50)], w * 0.8)
    p.curve([(50, 40), (58, 44), (62, 50)], w * 0.8)
    for sgn in (-1, 1):
        x = 50 + sgn * 6
        pts = [(x, 30), (x + sgn * 24, 28), (x + sgn * 30, 62), (x + sgn * 22, 82), (x + sgn * 4, 76)]
        p.curve(pts[:3], w)
        p.curve(pts[2:], w)
        p.line([(x, 30), (x + sgn * 4, 76)], w)


def snowflake(p, cx, cy, r, w=SW):
    for i in range(6):
        a = math.radians(60 * i - 90)
        ex, ey = cx + math.cos(a) * r, cy + math.sin(a) * r
        p.line([(cx, cy), (ex, ey)], w)
        for t, b in ((0.6, 0.30),):
            bx, by = cx + math.cos(a) * r * t, cy + math.sin(a) * r * t
            for sg in (-1, 1):
                a2 = a + sg * math.radians(45)
                p.line([(bx, by), (bx + math.cos(a2) * r * b, by + math.sin(a2) * r * b)], w * 0.85)


def sun(p, cx, cy, r, w=SW):
    p.circle((cx, cy), r, w=w)
    for i in range(8):
        a = math.radians(45 * i)
        p.line([(cx + math.cos(a) * (r + 6), cy + math.sin(a) * (r + 6)), (cx + math.cos(a) * (r + 14), cy + math.sin(a) * (r + 14))], w)


def pill(p, cx, cy, l, r, ang, w=SW):
    rod(p, cx, cy, l, r, ang, w=w)
    a = math.radians(ang + 90)
    p.line([(cx - math.cos(a) * r, cy - math.sin(a) * r), (cx + math.cos(a) * r, cy + math.sin(a) * r)], w)


def helix(p, x0, x1, cy, amp, w=SW):
    for ph in (0.0, math.pi):
        pts = [(x, cy + amp * math.sin((x - x0) / (x1 - x0) * math.pi * 2 + ph)) for x in range(int(x0), int(x1) + 1, 1)]
        p.line(pts, w)
    for i in range(1, 8):
        x = x0 + (x1 - x0) * i / 8
        y1 = cy + amp * math.sin((x - x0) / (x1 - x0) * math.pi * 2)
        y2 = cy + amp * math.sin((x - x0) / (x1 - x0) * math.pi * 2 + math.pi)
        p.line([(x, y1), (x, y2)], w * 0.5)


def tier_bars(p, n):
    """Small tier marks along the bottom right: one, two or three short bars."""
    for i in range(n):
        x = 80 - i * 7
        p.line([(x, 90), (x, 96)], 3.6)


def spore(p, cx, cy, r, w=SW):
    p.circle((cx, cy), r, w=w)
    for i in range(7):
        a = math.radians(360 * i / 7 + 10)
        p.circle((cx + math.cos(a) * r * 0.45, cy + math.sin(a) * r * 0.45), r * 0.14, fill=True)


def eye(p, cx, cy, s, open_=True, w=SW):
    p.curve([(cx - s, cy), (cx, cy - s * 0.85), (cx + s, cy)], w)
    if open_:
        p.curve([(cx - s, cy), (cx, cy + s * 0.85), (cx + s, cy)], w)
        p.circle((cx, cy), s * 0.32, fill=True)
    else:
        p.curve([(cx - s, cy), (cx, cy + s * 0.55), (cx + s, cy)], w)


def heart(p, cx, cy, s, fill=False, w=SW):
    pts = []
    for i in range(61):
        t = math.radians(360 * i / 60)
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 16, cy + y * s / 16))
    p.poly(pts, fill, w)


def head_profile(p, w=SW):
    p.curve([(36, 88), (34, 70), (28, 62)], w)
    p.curve([(28, 62), (22, 54), (30, 50)], w)
    p.curve([(30, 50), (26, 22), (54, 16)], w)
    p.curve([(54, 16), (78, 16), (80, 42)], w)
    p.curve([(80, 42), (80, 60), (70, 70)], w)
    p.line([(70, 70), (70, 88)], w)


# ---------------- icon recipes ----------------
R = {}


def icon(name):
    def deco(fn):
        R[name] = fn
        return fn
    return deco


@icon("air_1")
def _(p):
    wind(p, 34); wind(p, 54, 22, 84); wind(p, 74, 16, 70, curl=False)


@icon("air_2")
def _(p):
    wind(p, 30); wind(p, 50, 22, 84); wind(p, 70, 16, 70, curl=False)
    for (x, y) in ((78, 74), (86, 64), (88, 80)):
        p.circle((x, y), 3.4, fill=True)


@icon("bio_wave")
def _(p):
    for (cx, cy, r) in ((36, 52, 16), (56, 40, 20), (68, 58, 14)):
        p.arc((cx, cy), r, 150, 390)
    p.line([(22, 66), (82, 66)])
    for (x, y) in ((28, 80), (44, 86), (60, 80), (76, 88), (52, 94)):
        p.circle((x, y), 3.2, fill=True)


@icon("water_1")
def _(p):
    drop(p, 50, 42, 40)


@icon("water_2")
def _(p):
    drop(p, 50, 34, 32)
    for y in (78, 90):
        pts = [(x, y + 3.5 * math.sin(x / 7.0)) for x in range(14, 87, 2)]
        p.line(pts)


@icon("bird_1")
def _(p):
    # Gull in flight: arched wings, a small body and tail
    p.curve([(10, 44), (26, 26), (46, 46)], SW * 1.1)
    p.curve([(54, 46), (74, 26), (90, 44)], SW * 1.1)
    p.circle((50, 50), 7, fill=True)
    p.poly([(46, 54), (54, 54), (50, 70)], True)


@icon("bird_2")
def _(p):
    bird(p, 40, 64, 26); bird(p, 68, 36, 18)


def cow(p, cx, cy, s, w=SW):
    p.curve([(cx - s * 0.55, cy - s * 0.35), (cx - s * 1.05, cy - s * 0.55), (cx - s * 0.95, cy - s * 0.95)], w)
    p.curve([(cx + s * 0.55, cy - s * 0.35), (cx + s * 1.05, cy - s * 0.55), (cx + s * 0.95, cy - s * 0.95)], w)
    pts = [(cx - s * 0.55, cy - s * 0.4), (cx + s * 0.55, cy - s * 0.4), (cx + s * 0.45, cy + s * 0.55), (cx - s * 0.45, cy + s * 0.55)]
    p.poly(pts, False, w)
    p.circle((cx - s * 0.2, cy + s * 0.32), s * 0.07, fill=True)
    p.circle((cx + s * 0.2, cy + s * 0.32), s * 0.07, fill=True)


@icon("livestock_1")
def _(p):
    cow(p, 50, 56, 34)


@icon("livestock_2")
def _(p):
    cow(p, 38, 62, 24)
    cow(p, 70, 40, 18, w=SW * 0.85)


def rat(p, ox=0, oy=0, s=1.0, w=SW):
    def T(x, y):
        return (50 + (x - 50) * s + ox, 50 + (y - 50) * s + oy)
    # Rounded body tapering to a pointed snout, big ear, long curling tail, little feet
    body = []
    for i in range(41):
        a = math.radians(180 + 180 * i / 40)
        body.append(T(44 + 24 * math.cos(a), 60 + 18 * math.sin(a)))
    p.line(body, w)
    p.line([T(68, 60), T(84, 56), T(68, 48)], w)
    p.line([T(20, 60), T(68, 60)], w)
    p.circle(T(62, 42), 7 * s, fill=True)
    p.circle(T(76, 54), 2.2 * s, fill=True)
    p.curve([T(20, 60), T(4, 62), T(10, 80), T(26, 78)], w * 0.75)
    for x in (32, 56):
        p.line([T(x, 60), T(x, 66)], w * 0.7)


@icon("rodent_1")
def _(p):
    rat(p)


@icon("rodent_2")
def _(p):
    rat(p, -4, -10, 0.9)
    for (x, y) in ((60, 84), (74, 78), (88, 86)):
        p.circle((x, y), 3.2, fill=True)
        for d in (-1, 0, 1):
            p.circle((x + d * 3.5, y - 4.6), 1.5, fill=True)


@icon("zoonosis")
def _(p):
    p.circle((50, 60), 14, fill=True)
    for (x, y) in ((30, 42), (42, 30), (58, 30), (70, 42)):
        p.circle((x, y), 7, fill=True)
    for i in range(12):
        a = math.radians(30 * i)
        p.line([(50 + math.cos(a) * 34, 54 + math.sin(a) * 34), (50 + math.cos(a) * 42, 54 + math.sin(a) * 42)], 4)


def mosquito(p, cx, cy, s, w=SW):
    p.line([(cx, cy - s * 0.5), (cx, cy + s * 0.6)], w * 1.3)
    p.line([(cx, cy - s * 0.5), (cx, cy - s * 0.9)], w * 0.6)
    for sg in (-1, 1):
        p.curve([(cx, cy - s * 0.2), (cx + sg * s * 0.9, cy - s * 0.7), (cx + sg * s * 0.7, cy + s * 0.05)], w * 0.8)
        for k in (-0.1, 0.15, 0.4):
            p.line([(cx, cy + s * k), (cx + sg * s * 0.55, cy + s * (k + 0.35)), (cx + sg * s * 0.65, cy + s * (k + 0.6))], w * 0.55)


@icon("insect_1")
def _(p):
    mosquito(p, 50, 50, 36)


@icon("insect_2")
def _(p):
    mosquito(p, 40, 56, 28)
    mosquito(p, 74, 30, 16, w=SW * 0.75)


@icon("blood_1")
def _(p):
    drop(p, 50, 42, 40, fill=True)
    p.erase_circle((40, 58), 5)


@icon("blood_2")
def _(p):
    drop(p, 38, 48, 30, fill=True)
    drop(p, 70, 32, 20, fill=True)


@icon("hematophagy")
def _(p):
    p.curve([(14, 30), (50, 46), (86, 30)])
    for x in (36, 64):
        p.poly([(x - 7, 38), (x + 7, 38), (x, 62)], True)
    drop(p, 50, 72, 16, fill=True)


# --- symptoms
@icon("nausea")
def _(p):
    pts = []
    for i in range(160):
        a = i / 160 * math.pi * 5
        r = 4 + i * 0.22
        pts.append((50 + math.cos(a) * r, 50 + math.sin(a) * r))
    p.line(pts)


@icon("coughing")
def _(p):
    head_profile(p)
    for i, (dx, dy) in enumerate(((0, -6), (8, 0), (0, 6))):
        p.line([(86 + dx * 0.2, 46 + dy), (96, 46 + dy * 2)], 4)


@icon("rash")
def _(p):
    p.circle((50, 50), 36)
    for (x, y, r) in ((40, 40, 4), (58, 36, 3), (62, 56, 5), (42, 60, 3.5), (52, 50, 3), (34, 52, 2.6), (66, 44, 2.6)):
        p.circle((x, y), r, fill=True)


@icon("insomnia")
def _(p):
    eye(p, 46, 58, 30)
    p.arc((78, 26), 12, 100, 330)


@icon("symptom_mild")  # cysts
def _(p):
    for (x, y, r) in ((40, 58, 16), (62, 44, 12), (64, 70, 9), (34, 32, 8)):
        p.circle((x, y), r)


@icon("anaemia")
def _(p):
    drop(p, 50, 42, 40)
    p.line([(26, 66), (74, 66)], 4)
    for y in (74,):
        p.line([(32, y), (68, y)], 4)


@icon("vomiting")
def _(p):
    head_profile(p)
    p.curve([(82, 50), (94, 60), (88, 86)], 5)
    p.curve([(82, 54), (90, 66), (80, 92)], 4)


@icon("pneumonia")
def _(p):
    lungs(p)
    for (x, y) in ((32, 56), (68, 60), (36, 70)):
        p.circle((x, y), 3.2, fill=True)


@icon("sneezing")
def _(p):
    head_profile(p)
    for (x, y, r) in ((88, 36, 2.6), (94, 46, 3.2), (88, 56, 2.4), (96, 60, 2.0), (92, 28, 2.0)):
        p.circle((x, y), r, fill=True)


@icon("sweating")
def _(p):
    p.arc((50, 66), 34, 200, 340)
    for (x, y, s) in ((30, 52, 12), (52, 60, 14), (72, 50, 11)):
        drop(p, x, y, s, fill=True)


@icon("skin_lesions")
def _(p):
    p.poly([(14, 70), (30, 56), (52, 64), (74, 52), (88, 62), (88, 86), (14, 86)], False)
    for (x, y, r) in ((34, 72, 5), (58, 74, 6), (76, 72, 4)):
        p.circle((x, y), r, fill=True)
    p.circle((50, 30), 10)


@icon("paranoia")
def _(p):
    eye(p, 50, 52, 30)
    for a in (-150, -120, -90, -60, -30):
        r = math.radians(a)
        p.line([(50 + math.cos(r) * 34, 52 + math.sin(r) * 34), (50 + math.cos(r) * 44, 52 + math.sin(r) * 44)], 4.5)


@icon("seizures")
def _(p):
    p.line([(56, 10), (34, 50), (54, 50), (40, 90)], SW * 1.2)
    p.line([(70, 30), (80, 30)], 4); p.line([(66, 64), (78, 64)], 4)


@icon("symptom_mid")  # hyper sensitivity
def _(p):
    p.circle((50, 50), 6, fill=True)
    for r in (16, 28, 40):
        p.arc((50, 50), r, -60, 60, 4.8)
        p.arc((50, 50), r, 120, 240, 4.8)


@icon("abscesses")
def _(p):
    p.line([(12, 76), (88, 76)])
    p.arc((50, 76), 22, 180, 360)
    p.circle((50, 62), 6, fill=True)


@icon("haemophilia")
def _(p):
    drop(p, 46, 44, 36, fill=True)
    p.line([(64, 72), (88, 72)], 7)
    p.line([(76, 60), (76, 84)], 7)


@icon("tumours")
def _(p):
    for (x, y, r) in ((44, 56, 18), (62, 42, 14), (66, 64, 12), (36, 36, 10)):
        p.circle((x, y), r, fill=True)
    for (x, y, r) in ((44, 56, 11), (62, 42, 8), (66, 64, 6), (36, 36, 5)):
        p.erase_circle((x, y), r)


@icon("fever")
def _(p):
    p.line([(46, 16), (46, 66)], 12)
    p.line([(46, 16), (46, 66)], 4, CLEAR)
    p.circle((46, 76), 12, fill=True)
    p.line([(46, 40), (46, 74)], 5)
    for y in (26, 38, 50):
        p.line([(58, y), (66, y)], 4)


@icon("pulm_fibrosis")
def _(p):
    lungs(p)
    for k in range(4):
        p.line([(26 + k * 4, 46 + k * 8), (36 + k * 4, 40 + k * 8)], 3)
        p.line([(64 + k * 4, 40 + k * 8), (74 + k * 4, 46 + k * 8)], 3)


@icon("pulm_oedema")
def _(p):
    lungs(p)
    for x0 in (22, 58):
        pts = [(x, 66 + 2.5 * math.sin(x / 3.0)) for x in range(x0, x0 + 21, 1)]
        p.line(pts, 3.6)


@icon("diarrhoea")
def _(p):
    pts = []
    for i in range(220):
        t = i / 220
        pts.append((50 + 30 * math.sin(t * math.pi * 3) * (1 - t * 0.3), 14 + t * 72))
    p.line(pts)


@icon("immune_supp")
def _(p):
    shield(p, 50, 50, 38)
    p.line([(52, 14), (44, 44), (58, 54), (48, 88)], 4, CLEAR)
    p.line([(52, 14), (44, 44), (58, 54), (48, 88)], 3.2)


@icon("insanity")
def _(p):
    head_profile(p)
    pts = []
    for i in range(90):
        a = i / 90 * math.pi * 4
        r = 2 + i * 0.13
        pts.append((54 + math.cos(a) * r, 40 + math.sin(a) * r))
    p.line(pts, 4)


@icon("paralysis")
def _(p):
    for k in range(6):
        y = 14 + k * 12
        p.poly([(40, y), (60, y), (58, y + 8), (42, y + 8)], True)
    p.line([(24, 46), (76, 62)], 5)


@icon("internal_haem")
def _(p):
    p.circle((50, 20), 9)
    p.curve([(32, 92), (28, 50), (50, 32)])
    p.curve([(68, 92), (72, 50), (50, 32)])
    drop(p, 50, 56, 18, fill=True)


@icon("systemic_inf")
def _(p):
    nodes = [(50, 50), (24, 28), (78, 26), (20, 72), (80, 74), (50, 14), (50, 88)]
    for n in nodes[1:]:
        p.line([nodes[0], n], 4)
    p.line([nodes[1], nodes[5]], 3); p.line([nodes[2], nodes[4]], 3); p.line([nodes[3], nodes[6]], 3)
    for n in nodes:
        p.circle(n, 6 if n == nodes[0] else 4.6, fill=True)


@icon("skull")  # necrosis
def _(p):
    p.circle((50, 44), 30, fill=True)
    p.poly([(32, 60), (68, 60), (64, 86), (36, 86)], True)
    p.erase_circle((38, 46), 9)
    p.erase_circle((62, 46), 9)
    p.poly([(50, 58), (45, 68), (55, 68)], True, col=CLEAR)
    for x in (42, 50, 58):
        p.line([(x, 76), (x, 86)], 2.6, CLEAR)


@icon("haem_shock")
def _(p):
    heart(p, 50, 46, 34)
    drop(p, 50, 74, 14, fill=True)


@icon("coma")
def _(p):
    eye(p, 42, 66, 28, open_=False)
    for (x, y, s) in ((70, 34, 8), (82, 20, 6)):
        p.line([(x - s, y - s), (x + s, y - s), (x - s, y + s), (x + s, y + s)], 4.4)


@icon("apex")  # total organ failure
def _(p):
    heart(p, 50, 40, 30)
    p.line([(8, 74), (36, 74), (42, 62), (50, 86), (56, 74), (92, 74)], 5)


# --- abilities
@icon("cold_1")
def _(p):
    snowflake(p, 50, 48, 36); tier_bars(p, 1)


@icon("cold_2")
def _(p):
    shield(p, 50, 48, 40, w=4.6)
    snowflake(p, 50, 46, 22, w=5); tier_bars(p, 2)


@icon("heat_1")
def _(p):
    sun(p, 50, 48, 18); tier_bars(p, 1)


@icon("heat_2")
def _(p):
    shield(p, 50, 48, 40, w=4.6)
    sun(p, 50, 46, 10, w=4.6); tier_bars(p, 2)


@icon("drug_1")
def _(p):
    pill(p, 50, 48, 36, 13, -40); tier_bars(p, 1)


@icon("drug_2")
def _(p):
    pill(p, 44, 52, 30, 11, -40)
    p.circle((70, 30), 14, w=5)
    p.line([(60, 40), (80, 20)], 5); tier_bars(p, 2)


@icon("hardening_1")
def _(p):
    pts = [(50 + 38 * math.cos(math.radians(60 * i - 90)), 48 + 38 * math.sin(math.radians(60 * i - 90))) for i in range(6)]
    p.poly(pts, False)
    helix(p, 32, 68, 48, 9, 4.4); tier_bars(p, 1)


@icon("hardening_2")
def _(p):
    for rr in (40, 30):
        pts = [(50 + rr * math.cos(math.radians(60 * i - 90)), 48 + rr * math.sin(math.radians(60 * i - 90))) for i in range(6)]
        p.poly(pts, False, 4.6)
    helix(p, 36, 64, 48, 7, 3.8); tier_bars(p, 2)


def reshuffle(p, n):
    helix(p, 16, 84, 46, 14)
    p.arc((50, 46), 34, 200, 250, 4.4)
    p.arc((50, 46), 34, 20, 70, 4.4)
    p.poly([(20, 30), (24, 18), (30, 28)], True)
    p.poly([(80, 62), (76, 74), (70, 64)], True)
    tier_bars(p, n)


@icon("reshuffle_1")
def _(p):
    reshuffle(p, 1)


@icon("reshuffle_2")
def _(p):
    reshuffle(p, 2)


@icon("reshuffle_3")
def _(p):
    reshuffle(p, 3)


def bac_shell(p, n):
    rod(p, 50, 48, 36, 12, -30)
    for k in range(1, n):
        rod(p, 50, 48, 36 + k * 10, 12 + k * 7, -30, w=3.4)
    tier_bars(p, n)


@icon("bac_shell_1")
def _(p):
    bac_shell(p, 1)


@icon("bac_shell_2")
def _(p):
    bac_shell(p, 2)


@icon("bac_shell_3")
def _(p):
    bac_shell(p, 3)


def vir_flux(p, n):
    virus(p, 50, 48, 18, spikes=9)
    for k in range(n):
        r = 36 + k * 6
        p.arc((50, 48), r, 200 + k * 25, 250 + k * 25, 4)
        p.arc((50, 48), r, 20 + k * 25, 70 + k * 25, 4)
    tier_bars(p, n)


@icon("vir_flux_1")
def _(p):
    vir_flux(p, 1)


@icon("vir_flux_2")
def _(p):
    vir_flux(p, 2)


@icon("vir_flux_3")
def _(p):
    vir_flux(p, 3)


@icon("fun_spore_1")
def _(p):
    spore(p, 44, 56, 22)
    for (x, y, r) in ((74, 30, 4), (82, 44, 3), (66, 20, 2.6)):
        p.circle((x, y), r, fill=True)
    tier_bars(p, 1)


@icon("fun_spore_2")
def _(p):
    spore(p, 40, 60, 20)
    for (x, y, r) in ((70, 34, 5), (82, 46, 4), (62, 20, 3.4), (84, 24, 3), (74, 60, 2.6)):
        p.circle((x, y), r, fill=True)
    tier_bars(p, 2)


@icon("fun_eruption")
def _(p):
    p.poly([(14, 88), (40, 52), (60, 52), (86, 88)], False)
    for (x, y, r) in ((50, 36, 6), (38, 24, 4.4), (62, 22, 4.4), (50, 12, 3.4), (28, 38, 3), (72, 38, 3)):
        p.circle((x, y), r, fill=True)


@icon("fun_hardening")
def _(p):
    shield(p, 50, 50, 40, w=4.6)
    spore(p, 50, 48, 16, w=4.6)


# generic fallbacks for any icon the tree names that has no recipe
def fallback(p, name):
    virus(p, 50, 50, 22)


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    nodes = json.load(open("data/upgrades/evolution_tree.json", encoding="utf-8"))["nodes"]
    names = sorted({n["icon"] for n in nodes if n.get("icon")})
    missing = []
    for nm in names:
        p = Pen()
        if nm in R:
            R[nm](p)
        else:
            fallback(p, nm)
            missing.append(nm)
        p.save(nm)
    print("icons written:", len(names), "without a recipe:", missing)


if __name__ == "__main__":
    main()
