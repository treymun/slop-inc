"""Draws the Slop Inc house mark (the melting crimson blob with the clade cut out, as MainMenu's _CladeEmblem
draws it in the modern skin) into assets/icons/app_icon.png (256) and app_icon.ico (16-256) for the exe.

    python tools/make_app_icon.py
"""
import math
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "icons")
S = 2048  # supersampled canvas
RED = (230, 61, 54, 255)
CUT = (0, 0, 0, 0)


def disc(d, x, y, rad, col):
    d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=col)


def draw_mark(size):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = S * 0.92 / 2.18
    cx = S * 0.5
    cy = S * 0.04 + 0.9 * r
    bx, by = cx, cy - r * 0.16
    br = r * 0.74
    disc(d, bx, by, br, RED)
    for dxf, lenf, wf in [(-0.44, 0.78, 0.12), (0.08, 1.12, 0.16), (0.48, 0.58, 0.10)]:
        dx, w = dxf * r, wf * r
        top = by + math.sqrt(max(0.0, br * br - dx * dx)) - w * 1.4
        tip = by + lenf * r
        d.rectangle((bx + dx - w, top, bx + dx + w, tip), fill=RED)
        disc(d, bx + dx, tip, w, RED)
        disc(d, bx + dx, top + w * 0.2, w * 1.25, RED)
    # the clade, cut out (transparent)
    cut = Image.new("L", (S, S), 0)
    c = ImageDraw.Draw(cut)
    lw = max(2.0, r * 0.07)
    for i in range(3):
        a = -math.pi / 2 + i * (2 * math.pi / 3)
        px, py = bx + math.cos(a) * br * 0.46, by + math.sin(a) * br * 0.46
        c.line((bx, by, px, py), fill=255, width=int(lw * 1.0))
        disc(c, px, py, br * 0.17, 255)
    disc(c, bx, by, br * 0.15, 255)
    img.paste(Image.new("RGBA", (S, S), CUT), (0, 0), cut)
    return img.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    big = draw_mark(256)
    big.save(os.path.join(OUT, "app_icon.png"))
    sizes = [16, 24, 32, 48, 64, 128, 256]
    draw_mark(256).save(os.path.join(OUT, "app_icon.ico"), sizes=[(s, s) for s in sizes])
    print("wrote", os.path.join(OUT, "app_icon.png"), "and app_icon.ico")
