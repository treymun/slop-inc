"""Finish country portrait renders: light bloom, vignette, fine grain; save to assets/art/countries/<id>.jpg.

Usage: python tools/finish_country_plates.py <work_dir>
"""

import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter


def main():
    os.chdir(os.path.join(os.path.dirname(__file__), ".."))
    work = sys.argv[1]
    out_dir = "assets/art/countries"
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(7)
    n = 0
    for cid in sorted(json.load(open(os.path.join(work, "manifest.json")))):
        src = os.path.join(work, cid, "render.png")
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGB")
        a = np.asarray(im, np.float32) / 255.0
        # Bloom: only the brightest pixels (city lights), two radii
        bright = np.clip(a - 0.55, 0.0, 1.0)
        b8 = Image.fromarray((bright * 255).astype(np.uint8))
        bloom = (np.asarray(b8.filter(ImageFilter.GaussianBlur(3)), np.float32) * 0.55
                 + np.asarray(b8.filter(ImageFilter.GaussianBlur(10)), np.float32) * 0.35) / 255.0
        a = a + bloom * np.array([1.0, 0.82, 0.62])
        # Vignette: darker corners, a little more at the top (sky side)
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.sqrt(((xx / w - 0.5) * 1.2) ** 2 + ((yy / h - 0.55) * 1.0) ** 2)
        a *= (1.0 - 0.45 * np.clip((d - 0.30) / 0.55, 0.0, 1.0) ** 1.6)[..., None]
        # Fine grain so it reads as a photograph rather than a flat render
        a += (rng.standard_normal((h, w, 1)) * 0.012)
        Image.fromarray(np.clip(a * 255.0 + 0.5, 0, 255).astype(np.uint8)).save(
            os.path.join(out_dir, f"{cid}.jpg"), quality=88, optimize=True, progressive=True)
        n += 1
    print("country portraits written:", n)


if __name__ == "__main__":
    main()
