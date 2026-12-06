"""Finish the Blender specimen renders and install them as game art.

    python tools/specimens/finish_specimens.py                 # finals -> assets/art/*.png
    python tools/specimens/finish_specimens.py --sheet [--preview] [out.png]   # contact sheet only

Finishing: hard black floor (the game draws these with additive blending, so the backdrop must be exactly 0),
a whisper of luminance-scaled grain (never on black), a soft fade to black at the frame edges (so nothing is cut
by the image border on the additive stage), 8-bit RGB PNG at the game's sizes, no metadata.
The sheet shows each render plain and composited additively over a dark stage with its accent glow,
roughly as CampaignSetup / CampaignResultScreen draw them.
"""

import os
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
REN = os.path.join(ROOT, "art_src", "specimens", "renders")
ART = os.path.join(ROOT, "assets", "art")

FILES = {
    "virus": ("specimen_virus.png", (768, 768), "#ff3b5c"),
    "bacteria": ("specimen_bacteria.png", (768, 768), "#ff9e2c"),
    "fungus": ("specimen_fungus.png", (768, 768), "#39d98a"),
    "parasite": ("specimen_parasite.png", (768, 768), "#c46cf0"),
    "prion": ("specimen_prion.png", (768, 768), "#8fa8ff"),
    "revenant": ("specimen_revenant.png", (768, 768), "#a8d84a"),
    "result_victory": ("result_victory.png", (512, 360), "#ffb340"),
    "result_defeat": ("result_defeat.png", (512, 360), "#59ccf2"),
}


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


def finish(name, preview=False):
    src = os.path.join(REN, name + ("_preview" if preview else "") + ".png")
    a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255.0
    _, size, _ = FILES[name]
    lum = a.max(axis=2)
    # black floor with a soft knee: anything under ~1.2/255 is exactly black
    floor = 1.2 / 255.0
    k = np.clip((lum - floor) / (3.0 / 255.0), 0.0, 1.0)
    a = a * k[..., None]
    # luminance-scaled grain, fixed seed per image
    rng = np.random.default_rng(zlib.crc32(name.encode()))
    g = rng.normal(0.0, 1.0, a.shape[:2]).astype(np.float32)
    g = np.asarray(Image.fromarray(((g * 0.25 + 0.5).clip(0, 1) * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(0.45))).astype(np.float32) / 255.0 - 0.5
    amp = 0.05 * np.sqrt(np.clip(lum, 0, 1)) * (lum > floor)
    a = np.clip(a * (1.0 + g[..., None] * amp[..., None] * 4.0), 0.0, 1.0)
    # soft edge fade: anything leaving the frame dissolves instead of being cut by the image border
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / (0.09 * min(w, h))
    d = np.clip(d, 0.0, 1.0)
    a = a * (d * d * (3 - 2 * d))[..., None]
    out = Image.fromarray((a * 255.0 + 0.5).astype(np.uint8), "RGB")
    if out.size != size and not preview:
        out = out.resize(size, Image.LANCZOS)
    return out


def stage(img, acc, size):
    """Approximate the in-game stage: dark backdrop + soft accent glow, art added on top."""
    w, h = size
    bg = np.zeros((h, w, 3), np.float32)
    bg[:] = np.array([0.055, 0.05, 0.048])
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    glow = np.clip(1.0 - r, 0, 1) ** 1.6 * 0.30
    bg += glow[..., None] * hexrgb(acc)[None, None, :]
    art = np.asarray(img.convert("RGB").resize(size, Image.LANCZOS)).astype(np.float32) / 255.0
    return Image.fromarray((np.clip(bg + art, 0, 1) * 255).astype(np.uint8))


def sheet(preview, out_path):
    tiles = []
    for name, (fn, size, acc) in FILES.items():
        try:
            im = finish(name, preview)
        except FileNotFoundError:
            continue
        sz = (320, 320) if size[0] == size[1] else (384, 270)
        tiles.append((name, im.resize(sz, Image.LANCZOS), stage(im, acc, sz)))
    W = sum(t[1].size[0] for t in tiles) + 10 * (len(tiles) + 1)
    H = 2 * 330 + 40
    sh = Image.new("RGB", (W, H), (20, 20, 20))
    x = 10
    d = ImageDraw.Draw(sh)
    for name, a, b in tiles:
        sh.paste(a, (x, 10))
        sh.paste(b, (x, 350))
        d.text((x + 4, H - 22), name, fill=(200, 200, 200))
        x += a.size[0] + 10
    sh.save(out_path)
    print("sheet", out_path)


def main():
    args = sys.argv[1:]
    preview = "--preview" in args
    rest = [a for a in args if not a.startswith("--")]
    if "--sheet" in args:
        sheet(preview, rest[0] if rest else os.path.join(ROOT, "art_src", "specimens", "sheet.png"))
        return
    names = rest or list(FILES.keys())
    for name in names:
        fn, size, _ = FILES[name]
        im = finish(name)
        assert im.size == size, (name, im.size)
        dst = os.path.join(ART, fn)
        im.save(dst, optimize=True)
        print("installed", dst, im.size)


if __name__ == "__main__":
    main()
