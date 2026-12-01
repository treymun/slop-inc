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


def save_icon(name: str, img: Image.Image):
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

print("Generated 20 crisp evolution node icons!")
