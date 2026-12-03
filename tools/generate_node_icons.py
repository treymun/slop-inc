#!/usr/bin/env python3
"""
Generates crisp, original 64x64 transparent scientific vector-style icons for Clade Zero evolution nodes.
Icons: air, sea, land, bio_wave, urban, shield, dna, cold, stealth, symptom_mild, symptom_mid,
neural, heart, skull, fire, apex, scramble, bacteria, virus, fungus.
"""

import math
import os
from PIL import Image, ImageDraw

OUT = "assets/icons"
os.makedirs(OUT, exist_ok=True)
S = 128 # Supersample 2x then downsample to 64x64 for razor-sharp antialiasing


def new_canvas():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


BASE = {}  # name -> 128px master, reused by the tiered variants below


def save_icon(name: str, img: Image.Image):
    BASE[name] = img.copy()
    small = img.resize((64, 64), Image.Resampling.LANCZOS)
    small.save(os.path.join(OUT, f"node_{name}.png"))


W = (242, 248, 255, 245)
SOFT = (242, 248, 255, 130)

# 1. air (jetstream / aerosol waves)
im, d = new_canvas()
for y_off in (-22, 0, 22):
    pts = [(20 + x, 64 + y_off + math.sin(x * 0.075) * 9) for x in range(0, 86, 4)]
    d.line(pts, fill=W, width=7)
d.polygon([(94, 52), (112, 64), (94, 76)], fill=W)
save_icon("air", im)

# 2. sea (maritime wave + droplet)
im, d = new_canvas()
for y_off in (12, 30):
    pts = [(16 + x, 64 + y_off + math.sin(x * 0.09) * 8) for x in range(0, 96, 4)]
    d.line(pts, fill=W, width=7)
d.polygon([(64, 18), (82, 48), (64, 62), (46, 48)], fill=W)
save_icon("sea", im)

# 3. land (avian / frontier arrows)
im, d = new_canvas()
d.line([(20, 74), (64, 42), (108, 74)], fill=W, width=8)
d.line([(32, 92), (64, 66), (96, 92)], fill=SOFT, width=7)
d.ellipse((55, 22, 73, 40), fill=W)
save_icon("land", im)

# 4. bio_wave (concentric global radiation arcs)
im, d = new_canvas()
d.ellipse((52, 52, 76, 76), fill=W)
for rad in (26, 42):
    d.arc((64 - rad, 64 - rad, 64 + rad, 64 + rad), 20, 160, fill=W, width=6)
    d.arc((64 - rad, 64 - rad, 64 + rad, 64 + rad), 200, 340, fill=W, width=6)
save_icon("bio_wave", im)

# 5. urban (dense megacity towers)
im, d = new_canvas()
d.rectangle((22, 54, 44, 102), fill=SOFT, outline=W, width=4)
d.rectangle((50, 26, 78, 102), fill=W)
d.rectangle((84, 44, 106, 102), fill=SOFT, outline=W, width=4)
save_icon("urban", im)

# 6. shield (armored hexagonal bio-shield)
im, d = new_canvas()
d.polygon([(64, 18), (102, 34), (96, 80), (64, 110), (32, 80), (26, 34)], outline=W, width=8)
d.line([(64, 34), (64, 92)], fill=SOFT, width=6)
d.line([(42, 58), (86, 58)], fill=SOFT, width=6)
save_icon("shield", im)

# 7. dna (double helix)
im, d = new_canvas()
pts1, pts2 = [], []
for y in range(20, 110, 4):
    ph = (y - 20) * 0.085
    pts1.append((64 + math.sin(ph) * 26, y))
    pts2.append((64 - math.sin(ph) * 26, y))
    if y % 16 == 4:
        d.line([(64 + math.sin(ph) * 24, y), (64 - math.sin(ph) * 24, y)], fill=SOFT, width=5)
d.line(pts1, fill=W, width=7)
d.line(pts2, fill=W, width=7)
save_icon("dna", im)

# 8. cold (cryo-crystal snowflake)
im, d = new_canvas()
for i in range(6):
    ang = i * math.pi / 3.0
    x2, y2 = 64 + math.cos(ang) * 44, 64 + math.sin(ang) * 44
    d.line([(64, 64), (x2, y2)], fill=W, width=6)
    mx, my = 64 + math.cos(ang) * 28, 64 + math.sin(ang) * 28
    for side in (-0.6, 0.6):
        d.line([(mx, my), (mx + math.cos(ang + side) * 14, my + math.sin(ang + side) * 14)], fill=W, width=5)
save_icon("cold", im)

# 9. stealth (masked eye / ghost ring)
im, d = new_canvas()
d.arc((20, 36, 108, 92), 180, 360, fill=W, width=7)
d.arc((20, 36, 108, 92), 0, 180, fill=SOFT, width=6)
d.ellipse((52, 52, 76, 76), outline=W, width=6)
d.line([(26, 98), (102, 30)], fill=W, width=7)
save_icon("stealth", im)

# 10. symptom_mild (cellular cluster)
im, d = new_canvas()
for cx, cy, r in [(50, 54, 18), (80, 50, 14), (66, 82, 16)]:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=W, width=6)
    d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=W)
save_icon("symptom_mild", im)

# 11. symptom_mid (radiating bio-star)
im, d = new_canvas()
d.ellipse((46, 46, 82, 82), fill=W)
for i in range(8):
    ang = i * math.pi / 4.0
    d.line([(64 + math.cos(ang) * 24, 64 + math.sin(ang) * 24), (64 + math.cos(ang) * 44, 64 + math.sin(ang) * 44)], fill=W, width=6)
save_icon("symptom_mid", im)

# 12. neural (synaptic network)
im, d = new_canvas()
nodes = [(64, 24), (30, 54), (98, 54), (42, 98), (86, 98), (64, 64)]
edges = [(0, 5), (1, 5), (2, 5), (3, 5), (4, 5), (0, 1), (0, 2), (3, 4)]
for a, b in edges:
    d.line([nodes[a], nodes[b]], fill=SOFT, width=5)
for nx, ny in nodes:
    d.ellipse((nx - 9, ny - 9, nx + 9, ny + 9), fill=W)
save_icon("neural", im)

# 13. heart (vascular pulse)
im, d = new_canvas()
d.line([(16, 66), (40, 66), (52, 30), (66, 98), (80, 50), (92, 66), (112, 66)], fill=W, width=8)
save_icon("heart", im)

# 14. skull (hazard / collapse emblem)
im, d = new_canvas()
d.ellipse((32, 22, 96, 80), fill=W)
d.rectangle((46, 72, 82, 102), fill=W)
d.ellipse((44, 44, 58, 58), fill=(12, 22, 32, 255))
d.ellipse((70, 44, 84, 58), fill=(12, 22, 32, 255))
d.line([(56, 86), (56, 102)], fill=(12, 22, 32, 255), width=4)
d.line([(64, 86), (64, 102)], fill=(12, 22, 32, 255), width=4)
d.line([(72, 86), (72, 102)], fill=(12, 22, 32, 255), width=4)
save_icon("skull", im)

# 15. fire (thermal flare)
im, d = new_canvas()
d.polygon([(64, 16), (92, 58), (84, 98), (64, 110), (44, 98), (36, 58)], fill=W)
d.polygon([(64, 48), (76, 74), (64, 94), (52, 74)], fill=(12, 22, 32, 255))
save_icon("fire", im)

# 16. apex (extinction starburst)
im, d = new_canvas()
pts = []
for i in range(16):
    ang = i * math.pi / 8.0
    rad = 48 if i % 2 == 0 else 22
    pts.append((64 + math.cos(ang) * rad, 64 + math.sin(ang) * rad))
d.polygon(pts, fill=W)
d.ellipse((50, 50, 78, 78), fill=(12, 22, 32, 255))
save_icon("apex", im)

# 17. scramble (re-encoding cycle arrows)
im, d = new_canvas()
d.arc((24, 24, 104, 104), 25, 165, fill=W, width=8)
d.arc((24, 24, 104, 104), 205, 345, fill=W, width=8)
d.polygon([(94, 42), (108, 60), (86, 56)], fill=W)
d.polygon([(34, 86), (20, 68), (42, 72)], fill=W)
save_icon("scramble", im)

# 18. bacteria (capsule)
im, d = new_canvas()
d.rounded_rectangle((28, 44, 100, 84), radius=20, outline=W, width=8)
d.ellipse((46, 56, 62, 72), fill=W)
d.ellipse((70, 58, 82, 70), fill=SOFT)
save_icon("bacteria", im)

# 19. virus (spiked capsid)
im, d = new_canvas()
d.ellipse((42, 42, 86, 86), outline=W, width=7)
for i in range(8):
    ang = i * math.pi / 4.0
    x1, y1 = 64 + math.cos(ang) * 22, 64 + math.sin(ang) * 22
    x2, y2 = 64 + math.cos(ang) * 40, 64 + math.sin(ang) * 40
    d.line([(x1, y1), (x2, y2)], fill=W, width=6)
    d.ellipse((x2 - 6, y2 - 6, x2 + 6, y2 + 6), fill=W)
save_icon("virus", im)

# 20. fungus (mycelial spore cap)
im, d = new_canvas()
d.pieslice((24, 28, 104, 88), 180, 360, fill=W)
d.rectangle((54, 58, 74, 106), fill=W)
for sx, sy in [(32, 22), (64, 14), (96, 22)]:
    d.ellipse((sx - 5, sy - 5, sx + 5, sy + 5), fill=SOFT)
save_icon("fungus", im)


# ---------------------------------------------------------------------------
# Per-trait icons: every evolution node gets its own pictogram.
# Shapes are cut out with CUT (true transparency) instead of a dark fill so
# the glyphs tint cleanly in-game.
# ---------------------------------------------------------------------------
CUT = (0, 0, 0, 0)


def disc(d, cx, cy, r, fill=W):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill)


def ring(d, cx, cy, r, width=6, fill=W):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=fill, width=width)


def drop_pts(cx, cy, r, tip=2.1):
    """Teardrop: round bottom centred on (cx, cy), point straight up."""
    th = math.acos(1.0 / tip)
    pts = [(cx, cy - r * tip)]
    a0 = -math.pi / 2 + th
    a1 = 3 * math.pi / 2 - th
    for i in range(25):
        a = a0 + (a1 - a0) * i / 24
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


def drop(d, cx, cy, r, fill=W):
    d.polygon(drop_pts(cx, cy, r), fill=fill)


def masked(shape_mask: Image.Image, layer: Image.Image) -> Image.Image:
    """Keep only the part of `layer` that lies inside the L-mode `shape_mask`."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(layer, (0, 0), Image.composite(layer.getchannel("A"), Image.new("L", (S, S), 0), shape_mask))
    return out


def tiered(base: Image.Image, tier: int) -> Image.Image:
    """Shared base glyph shrunk slightly with 1-3 tier pips underneath."""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    k = 0.78
    sz = int(S * k)
    img.alpha_composite(base.resize((sz, sz), Image.Resampling.LANCZOS), ((S - sz) // 2, -2))
    d = ImageDraw.Draw(img)
    gap = 30
    x0 = 64 - (tier - 1) * gap / 2
    for i in range(tier):
        disc(d, x0 + i * gap, 115, 11)
    return img


def eye_pts(cx, cy, w, h):
    top = [(cx + x, cy - h * (1 - (x / w) ** 2)) for x in [w * (i / 12 - 1) * 1 for i in range(0, 25)]]
    bot = [(cx + x, cy + h * (1 - (x / w) ** 2)) for x in [w * (1 - i / 12) for i in range(1, 24)]]
    return top + bot


def head_profile(d, dx=-12):
    """Side-on head silhouette facing right."""
    pts = [(40, 112), (40, 90), (28, 74), (25, 54), (32, 36), (48, 24), (68, 22), (82, 32), (86, 46),
           (96, 62), (86, 66), (88, 74), (82, 78), (87, 83), (80, 94), (66, 94), (64, 112)]
    d.polygon([(x + dx, y) for x, y in pts], fill=W)


def lungs_mask():
    m = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(m)
    md.rounded_rectangle((16, 36, 58, 112), radius=20, fill=255)
    md.rounded_rectangle((70, 36, 112, 112), radius=20, fill=255)
    md.polygon([(58, 36), (58, 70), (48, 36)], fill=0)
    md.polygon([(70, 36), (70, 70), (80, 36)], fill=0)
    return m


def draw_airway(d):
    d.line([(64, 12), (64, 48)], fill=W, width=8)
    d.line([(64, 46), (48, 60)], fill=W, width=7)
    d.line([(64, 46), (80, 60)], fill=W, width=7)


def mask_outline(m: Image.Image, width: int) -> Image.Image:
    """White outline layer of an L mask."""
    from PIL import ImageFilter
    inner = m.filter(ImageFilter.MinFilter(width * 2 + 1))
    edge = Image.eval(Image.composite(Image.new("L", (S, S), 0), m, inner), lambda v: v)
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    layer.paste(W, (0, 0), edge)
    return layer


def rotated(img: Image.Image, deg: float) -> Image.Image:
    return img.rotate(deg, resample=Image.Resampling.BICUBIC, center=(64, 64))


def brain(d):
    for cx, cy, r in [(42, 54, 22), (64, 42, 24), (86, 54, 22), (48, 76, 20), (80, 76, 20), (64, 72, 22)]:
        disc(d, cx, cy, r)
    d.line([(64, 24), (64, 94)], fill=CUT, width=5)


def bolt(d, fill=W, s=1.0, ox=0, oy=0):
    pts = [(70, 14), (42, 70), (62, 70), (52, 114), (88, 52), (66, 52), (80, 14)]
    d.polygon([(64 + (x - 64) * s + ox, 64 + (y - 64) * s + oy) for x, y in pts], fill=fill)


def shield_pts(k=1.0, ox=0, oy=0):
    pts = [(64, 14), (104, 30), (98, 80), (64, 114), (30, 80), (24, 30)]
    return [(64 + (x - 64) * k + ox, 64 + (y - 64) * k + oy) for x, y in pts]


# ---- base glyphs that only exist as tier variants (not saved on their own) ----
def g_bird():
    im, d = new_canvas()
    # gull in flight: two swept wings meeting at a small body
    for side in (-1, 1):
        pts = [(64, 62), (64 + side * 18, 34), (64 + side * 56, 26), (64 + side * 36, 46), (64 + side * 14, 80)]
        d.polygon(pts, fill=W)
    d.ellipse((50, 50, 78, 92), fill=W)
    disc(d, 64, 46, 11)
    d.polygon([(54, 86), (74, 86), (78, 108), (64, 100), (50, 108)], fill=W)
    return im


def g_cow():
    im, d = new_canvas()
    d.polygon([(40, 40), (88, 40), (82, 86), (46, 86)], fill=W)          # head
    d.rounded_rectangle((38, 76, 90, 108), radius=16, fill=W)              # muzzle
    disc(d, 54, 94, 5, CUT)
    disc(d, 74, 94, 5, CUT)
    d.line([(40, 44), (24, 34), (22, 18)], fill=W, width=8)              # horns
    d.line([(88, 44), (104, 34), (106, 18)], fill=W, width=8)
    d.polygon([(40, 48), (16, 54), (36, 64)], fill=W)                     # ears
    d.polygon([(88, 48), (112, 54), (92, 64)], fill=W)
    disc(d, 54, 58, 5, CUT)
    disc(d, 74, 58, 5, CUT)
    return im


def g_rat():
    im, d = new_canvas()
    d.ellipse((26, 46, 86, 96), fill=W)                                     # body
    d.polygon([(70, 52), (114, 78), (76, 92)], fill=W)                     # snout
    disc(d, 72, 46, 12)                                                    # ear
    disc(d, 72, 46, 5, CUT)
    disc(d, 92, 72, 4, CUT)                                                # eye
    d.line([(30, 84), (16, 92), (14, 108), (30, 112), (48, 106)], fill=W, width=6, joint="curve")  # tail
    d.line([(44, 94), (42, 106)], fill=W, width=7)
    d.line([(70, 92), (72, 106)], fill=W, width=7)
    return im


def g_mosquito():
    im, d = new_canvas()
    d.ellipse((38, 28, 64, 56), fill=SOFT)                                  # wings
    d.ellipse((66, 28, 92, 56), fill=SOFT)
    d.ellipse((54, 48, 74, 106), fill=W)                                    # abdomen
    disc(d, 64, 44, 10)                                                    # head/thorax
    d.line([(64, 36), (64, 10)], fill=W, width=5)                         # proboscis
    for side in (-1, 1):
        d.line([(64, 58), (64 + side * 24, 66), (64 + side * 38, 92)], fill=W, width=4)
        d.line([(64, 64), (64 + side * 18, 82), (64 + side * 26, 112)], fill=W, width=4)
    return im


def g_drop():
    im, d = new_canvas()
    drop(d, 64, 76, 30)
    d.arc((44, 58, 76, 90), 110, 170, fill=CUT, width=6)
    return im


def g_flame():
    im, d = new_canvas()
    outer = [(64, 12), (76, 34), (92, 50), (98, 74), (90, 98), (64, 114), (38, 98), (30, 74), (38, 54), (48, 64), (50, 40)]
    d.polygon(outer, fill=W)
    d.polygon([(64, 58), (76, 80), (72, 98), (64, 104), (56, 98), (52, 80)], fill=CUT)
    return im


def g_pill():
    im, d = new_canvas()
    d.rounded_rectangle((20, 44, 108, 84), radius=20, outline=W, width=7)
    d.pieslice((20, 44, 60, 84), 90, 270, fill=W)
    d.rectangle((40, 44, 64, 84), fill=W)
    d.line([(78, 56), (94, 56)], fill=SOFT, width=5)
    return rotated(im, 35)


def g_lock():
    im, d = new_canvas()
    d.arc((38, 14, 90, 66), 180, 360, fill=W, width=9)
    d.line([(42, 40), (42, 58)], fill=W, width=9)
    d.line([(86, 40), (86, 58)], fill=W, width=9)
    d.rounded_rectangle((28, 54, 100, 110), radius=10, fill=W)
    disc(d, 64, 76, 8, CUT)
    d.polygon([(60, 78), (68, 78), (72, 98), (56, 98)], fill=CUT)
    return im


def g_shell_bacteria():
    im, d = new_canvas()
    d.rounded_rectangle((16, 32, 112, 96), radius=32, outline=W, width=6)
    d.rounded_rectangle((32, 46, 96, 82), radius=18, fill=W)
    disc(d, 52, 64, 7, CUT)
    disc(d, 76, 64, 5, CUT)
    return im


# ---- transmission ----
for t in (1, 2):
    save_icon(f"air_{t}", tiered(BASE["air"], t))
    save_icon(f"water_{t}", tiered(BASE["sea"], t))
    save_icon(f"bird_{t}", tiered(g_bird(), t))
    save_icon(f"livestock_{t}", tiered(g_cow(), t))
    save_icon(f"rodent_{t}", tiered(g_rat(), t))
    save_icon(f"insect_{t}", tiered(g_mosquito(), t))
    save_icon(f"blood_{t}", tiered(g_drop(), t))

# zoonosis (paw print)
im, d = new_canvas()
d.ellipse((38, 62, 90, 108), fill=W)
for cx, cy, r in [(28, 52, 11), (48, 30, 12), (80, 30, 12), (100, 52, 11)]:
    d.ellipse((cx - r, cy - r * 1.25, cx + r, cy + r * 1.25), fill=W)
save_icon("zoonosis", im)

# hematophagy (biting fangs over a blood drop)
im, d = new_canvas()
d.arc((16, -34, 112, 46), 20, 160, fill=W, width=9)
d.polygon([(34, 30), (50, 34), (44, 58)], fill=W)
d.polygon([(94, 30), (78, 34), (84, 58)], fill=W)
drop(d, 64, 88, 20)
save_icon("hematophagy", im)

# ---- symptoms ----
# nausea: stomach with queasy waves
im, d = new_canvas()
d.line([(48, 12), (50, 34)], fill=W, width=10)
d.line([(50, 30), (70, 34), (90, 50), (92, 74), (78, 94), (54, 100), (34, 92), (30, 80)], fill=W, width=22, joint="curve")
disc(d, 30, 82, 11)
disc(d, 50, 32, 11)
for yy in (60, 78):
    d.line([(46 + x, yy + math.sin(x * 0.35) * 3) for x in range(0, 30, 2)], fill=CUT, width=4)
for yy in (40, 58):
    d.line([(100 + x, yy + math.sin(x * 0.45) * 4) for x in range(0, 22, 2)], fill=SOFT, width=4)
save_icon("nausea", im)

# vomiting: profile with a stream arcing down from the mouth
im, d = new_canvas()
head_profile(d, -18)
d.line([(70, 80), (86, 80), (100, 88), (106, 102), (108, 116)], fill=W, width=10, joint="curve")
disc(d, 94, 112, 5)
disc(d, 118, 108, 4)
save_icon("vomiting", im)

# diarrhoea: coiled intestine with a drip
im, d = new_canvas()
path = [(22, 30), (106, 30), (106, 52), (22, 52), (22, 74), (106, 74), (106, 96), (64, 96)]
d.line(path, fill=W, width=12, joint="curve")
for x, y in path[1:-1]:
    disc(d, x, y, 6)
disc(d, 22, 30, 6)
drop(d, 64, 112, 7)
save_icon("diarrhoea", im)

# coughing: profile with droplets puffing out of the mouth
im, d = new_canvas()
head_profile(d, -18)
for cx, cy, r in [(86, 78, 6), (100, 68, 5), (102, 86, 6), (116, 60, 4), (118, 78, 5), (114, 98, 5)]:
    disc(d, cx, cy, r)
save_icon("coughing", im)

# sneezing: profile with a burst of spray lines from the nose
im, d = new_canvas()
head_profile(d, -18)
for ang in (-40, -18, 4, 26):
    a = math.radians(ang)
    x1, y1 = 84 + math.cos(a) * 6, 60 + math.sin(a) * 6
    x2, y2 = 84 + math.cos(a) * 34, 60 + math.sin(a) * 34
    d.line([(x1, y1), (x2, y2)], fill=W, width=5)
    disc(d, x2 + math.cos(a) * 6, y2 + math.sin(a) * 6, 4)
save_icon("sneezing", im)

# pneumonia: lungs with infected spots
m = lungs_mask()
layer = Image.new("RGBA", (S, S), W)
im = masked(m, layer)
d = ImageDraw.Draw(im)
for cx, cy, r in [(34, 62, 6), (44, 86, 7), (30, 98, 5), (94, 62, 6), (84, 84, 7), (98, 98, 5)]:
    disc(d, cx, cy, r, CUT)
draw_airway(d)
save_icon("pneumonia", im)

# pulmonary fibrosis: outlined lungs filled with scar hatching
m = lungs_mask()
im = mask_outline(m, 6)
hatch = Image.new("RGBA", (S, S), (0, 0, 0, 0))
hd = ImageDraw.Draw(hatch)
for k in range(-128, 128, 14):
    hd.line([(k, 128), (k + 128, 0)], fill=W, width=4)
im.alpha_composite(masked(m, hatch))
d = ImageDraw.Draw(im)
draw_airway(d)
save_icon("pulm_fibrosis", im)

# pulmonary oedema: outlined lungs with a water line
m = lungs_mask()
im = mask_outline(m, 6)
water = Image.new("RGBA", (S, S), (0, 0, 0, 0))
wd = ImageDraw.Draw(water)
wave = [(x, 78 + math.sin(x * 0.2) * 4) for x in range(0, 132, 4)]
wd.polygon(wave + [(128, 128), (0, 128)], fill=W)
im.alpha_composite(masked(m, water))
d = ImageDraw.Draw(im)
draw_airway(d)
save_icon("pulm_oedema", im)

# rash: patch of raised spots on a skin line
im, d = new_canvas()
d.line([(12, 100), (40, 94), (64, 98), (88, 94), (116, 100)], fill=W, width=8, joint="curve")
for cx, cy, r in [(38, 70, 9), (62, 58, 10), (88, 70, 9), (50, 36, 8), (78, 34, 8), (64, 82, 7), (102, 46, 6), (26, 48, 6)]:
    disc(d, cx, cy, r)
save_icon("rash", im)

# sweating: brow line with falling droplets
im, d = new_canvas()
d.arc((14, 12, 114, 70), 200, 340, fill=W, width=9)
drop(d, 40, 72, 11)
drop(d, 66, 96, 13)
drop(d, 92, 70, 10)
save_icon("sweating", im)

# skin lesions: skin patch with open sores
im, d = new_canvas()
d.rounded_rectangle((14, 22, 114, 106), radius=18, fill=W)
for cx, cy, rx, ry in [(42, 50, 16, 12), (84, 46, 12, 10), (70, 82, 20, 13), (34, 86, 8, 7)]:
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=CUT)
    d.ellipse((cx - rx * 0.4, cy - ry * 0.4, cx + rx * 0.4, cy + ry * 0.4), fill=SOFT)
save_icon("skin_lesions", im)

# abscesses: swollen pocket on the skin with inflammation ticks
im, d = new_canvas()
d.line([(10, 98), (118, 98)], fill=W, width=9)
d.pieslice((28, 46, 100, 150), 180, 360, fill=W)
disc(d, 64, 72, 9, CUT)
for ang in (-150, -90, -30):
    a = math.radians(ang)
    d.line([(64 + math.cos(a) * 46, 92 + math.sin(a) * 58), (64 + math.cos(a) * 62, 92 + math.sin(a) * 74)], fill=W, width=7)
save_icon("abscesses", im)

# tumours: irregular lumpy mass
im, d = new_canvas()
for cx, cy, r in [(52, 58, 26), (78, 50, 20), (84, 78, 22), (56, 86, 20), (36, 76, 14), (70, 30, 12)]:
    disc(d, cx, cy, r)
for cx, cy, r in [(54, 60, 7), (82, 78, 6), (76, 48, 4)]:
    disc(d, cx, cy, r, CUT)
save_icon("tumours", im)

# anaemia: drained blood drop (outline, low level)
im, d = new_canvas()
dp = drop_pts(64, 76, 34)
d.polygon(dp, outline=W, width=7)
lvl = Image.new("L", (S, S), 0)
ImageDraw.Draw(lvl).polygon(dp, fill=255)
fill_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(fill_layer).rectangle((0, 92, 128, 128), fill=W)
im.alpha_composite(masked(lvl, fill_layer))
d = ImageDraw.Draw(im)
d.line([(98, 30), (98, 56)], fill=W, width=6)
d.polygon([(88, 52), (108, 52), (98, 64)], fill=W)
save_icon("anaemia", im)

# haemophilia: bandage that won't hold + drip
im, d = new_canvas()
band, bd = new_canvas()
bd.rounded_rectangle((14, 46, 114, 82), radius=18, fill=W)
bd.rectangle((48, 46, 80, 82), fill=CUT)
bd.rectangle((52, 50, 76, 78), fill=SOFT)
im.alpha_composite(rotated(band, 35).transform((S, S), Image.Transform.AFFINE, (1, 0, 0, 0, 1, 12)))
d = ImageDraw.Draw(im)
drop(d, 94, 104, 11)
save_icon("haemophilia", im)

# internal haemorrhaging: ruptured vessel spilling drops
im, d = new_canvas()
d.line([(8, 42), (50, 42)], fill=W, width=24)
d.line([(78, 42), (120, 42)], fill=W, width=24)
d.line([(8, 42), (50, 42)], fill=CUT, width=7)
d.line([(78, 42), (120, 42)], fill=CUT, width=7)
d.polygon([(50, 30), (58, 36), (52, 44), (58, 54), (50, 54)], fill=W)
d.polygon([(78, 30), (70, 38), (76, 46), (70, 54), (78, 54)], fill=W)
drop(d, 64, 78, 10)
drop(d, 46, 104, 8)
drop(d, 82, 108, 8)
save_icon("internal_haem", im)

# haemorrhagic shock: blood drop split by a lightning bolt
im, d = new_canvas()
drop(d, 64, 76, 34)
bolt(d, CUT, 0.62, 0, 10)
save_icon("haem_shock", im)

# systemic infection: whole body peppered with pathogen
im, d = new_canvas()
disc(d, 64, 24, 14)
d.rounded_rectangle((34, 44, 94, 112), radius=20, fill=W)
d.line([(30, 52), (16, 92)], fill=W, width=11)
d.line([(98, 52), (112, 92)], fill=W, width=11)
for cx, cy in [(52, 62), (76, 60), (64, 80), (48, 96), (80, 98)]:
    disc(d, cx, cy, 6, CUT)
save_icon("systemic_inf", im)

# fever: thermometer with heat lines
im, d = new_canvas()
d.rounded_rectangle((48, 12, 76, 90), radius=14, outline=W, width=7)
disc(d, 62, 96, 20)
d.rectangle((58, 40, 66, 92), fill=W)
for yy in (30, 50, 70):
    d.line([(88, yy), (112, yy)], fill=SOFT if yy != 50 else W, width=6)
save_icon("fever", im)

# immune suppression: cracked shield
im, d = new_canvas()
d.polygon(shield_pts(), fill=W)
d.line([(64, 8), (54, 40), (74, 60), (56, 86), (66, 120)], fill=CUT, width=9)
save_icon("immune_supp", im)

# insomnia: wide-open eye under a crescent moon
im, d = new_canvas()
d.polygon(eye_pts(60, 80, 48, 26), outline=W, width=7)
disc(d, 60, 80, 13)
disc(d, 60, 80, 5, CUT)
disc(d, 98, 28, 18)
disc(d, 108, 20, 16, CUT)
save_icon("insomnia", im)

# paranoia: two eyes glancing sideways
im, d = new_canvas()
for cx in (36, 92):
    d.polygon(eye_pts(cx, 64, 26, 18), outline=W, width=6)
    disc(d, cx + 12, 64, 9)
d.line([(14, 30), (52, 40)], fill=W, width=7)
d.line([(114, 30), (76, 40)], fill=W, width=7)
save_icon("paranoia", im)

# seizures: brain struck by a bolt
im, d = new_canvas()
brain(d)
bolt(d, CUT, 0.80, 2, 4)
bolt(d, W, 0.52, 2, 4)
save_icon("seizures", im)

# insanity: hypnotic spiral
im, d = new_canvas()
pts = []
for i in range(0, 200):
    a = i * 0.08
    r = 3 + a * 3.4
    if r > 50:
        break
    pts.append((64 + math.cos(a) * r, 64 + math.sin(a) * r))
d.line(pts, fill=W, width=8, joint="curve")
save_icon("insanity", im)

# paralysis: neuron with a severed axon
im, d = new_canvas()
disc(d, 30, 64, 20)
for ang in (125, 180, 235):
    a = math.radians(ang)
    d.line([(30 + math.cos(a) * 14, 64 + math.sin(a) * 14), (30 + math.cos(a) * 32, 64 + math.sin(a) * 32)], fill=W, width=7)
d.line([(46, 64), (64, 64)], fill=W, width=10)
d.line([(84, 64), (104, 64)], fill=W, width=10)
for dy in (-18, 0, 18):
    d.line([(100, 64), (118, 64 + dy)], fill=W, width=6)
    disc(d, 118, 64 + dy, 5)
d.line([(66, 40), (82, 88)], fill=SOFT, width=6)
save_icon("paralysis", im)

# coma: closed eye with drifting Zs
im, d = new_canvas()
d.arc((14, 46, 98, 106), 20, 160, fill=W, width=8)
for k in (-30, -10, 10, 30):
    x = 56 + k
    y = 76 + 30 * (1 - (k / 42) ** 2) - 30 + 30
    d.line([(x, y), (x + k * 0.25, y + 14)], fill=W, width=5)
for zx, zy, zs in [(84, 14, 22), (108, 46, 14)]:
    d.line([(zx, zy), (zx + zs, zy), (zx, zy + zs), (zx + zs, zy + zs)], fill=W, width=6)
save_icon("coma", im)

# ---- abilities ----
for t in (1, 2):
    save_icon(f"cold_{t}", tiered(BASE["cold"], t))
    save_icon(f"heat_{t}", tiered(g_flame(), t))
    save_icon(f"drug_{t}", tiered(g_pill(), t))
    save_icon(f"hardening_{t}", tiered(g_lock(), t))
    save_icon(f"fun_spore_{t}", tiered(BASE["fungus"], t))
for t in (1, 2, 3):
    save_icon(f"reshuffle_{t}", tiered(BASE["scramble"], t))
    save_icon(f"bac_shell_{t}", tiered(g_shell_bacteria(), t))
    save_icon(f"vir_flux_{t}", tiered(BASE["virus"], t))

# spore eruption: small mushroom blasting a plume of spores
im, d = new_canvas()
d.pieslice((36, 76, 92, 116), 180, 360, fill=W)
d.rectangle((56, 94, 72, 120), fill=W)
for i, (ang, rad, r) in enumerate([(-90, 30, 7), (-60, 36, 6), (-120, 36, 6), (-90, 56, 6), (-40, 54, 5),
                                    (-140, 54, 5), (-70, 66, 5), (-110, 66, 5), (-20, 44, 4), (-160, 44, 4)]):
    a = math.radians(ang)
    disc(d, 64 + math.cos(a) * rad, 90 + math.sin(a) * rad * 1.1, r)
save_icon("fun_eruption", im)

# spore hardening: spore ball armoured inside a shield
im, d = new_canvas()
d.polygon(shield_pts(), outline=W, width=8)
disc(d, 64, 60, 18)
for i in range(8):
    a = i * math.pi / 4
    disc(d, 64 + math.cos(a) * 26, 60 + math.sin(a) * 26, 4)
save_icon("fun_hardening", im)

print(f"Generated {len(BASE)} evolution node icons.")
