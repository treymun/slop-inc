"""Thumbnails for the main menu's tape archive: assets/tape_thumbs/{vhs,film}/<id>.jpg (320x240) from the tape
posters (art_src/tapes/posters, posters_1919). Re-run after re-rendering tapes.

Usage:  python tools/tapes/make_thumbs.py
"""
import os
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for src, dst in (("posters", "vhs"), ("posters_1919", "film")):
    sd = os.path.join(ROOT, "art_src", "tapes", src)
    dd = os.path.join(ROOT, "assets", "tape_thumbs", dst)
    os.makedirs(dd, exist_ok=True)
    n = 0
    for f in sorted(os.listdir(sd)):
        if f.endswith(".png"):
            Image.open(os.path.join(sd, f)).convert("RGB").resize((320, 240), Image.LANCZOS).save(
                os.path.join(dd, f[:-4] + ".jpg"), quality=86)
            n += 1
    print(dst, n)
