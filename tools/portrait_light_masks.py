"""Writes assets/art/countries/<id>_lights.png: where the city lights are in each country portrait.

Usage: python tools/portrait_light_masks.py [ids...]
The portrait shader uses the mask to animate each town's lights on its own (twinkle, turn red,
flicker out, burn, relight) instead of guessing lights from colour at runtime.
"""

import glob
import os
import sys

import numpy as np
from PIL import Image, ImageFilter


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    only = set(sys.argv[1:])
    n = 0
    for path in sorted(glob.glob("assets/art/countries/*.jpg")):
        cid = os.path.splitext(os.path.basename(path))[0]
        if only and cid not in only:
            continue
        im = Image.open(path).convert("RGB")
        a = np.asarray(im, np.float32) / 255.0
        lum = a.mean(axis=2)
        warm = a[:, :, 0] - a[:, :, 2]
        l8 = Image.fromarray((lum * 255).astype(np.uint8))
        bg = np.asarray(l8.filter(ImageFilter.GaussianBlur(6)), np.float32) / 255.0
        local = np.clip((lum - bg - 0.025) / 0.22, 0.0, 1.0)
        bright = np.clip((np.maximum(a[:, :, 0], a[:, :, 1]) - 0.30) / 0.40, 0.0, 1.0)
        gate = np.clip((warm - 0.015) / 0.09, 0.0, 1.0)
        m = np.clip(np.maximum(local, bright * 0.8) * gate, 0.0, 1.0)
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)))
        Image.fromarray(m, "L").save(f"assets/art/countries/{cid}_lights.png", optimize=True)
        n += 1
    print(f"light masks written: {n}")


if __name__ == "__main__":
    main()
