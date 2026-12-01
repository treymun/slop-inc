#!/usr/bin/env python3
"""Applies dark-field microscopy optical bloom, lens vignette, and micro-contrast to Blender renders."""
import numpy as np
from PIL import Image, ImageFilter

TARGETS = [
    ("assets/art/specimen_bacteria.png", (0.24, 0.12, 0.03)),
    ("assets/art/specimen_virus.png", (0.24, 0.04, 0.14)),
    ("assets/art/specimen_fungus.png", (0.04, 0.22, 0.14)),
    ("assets/art/menu_hero.png", (0.14, 0.10, 0.18)),
    ("assets/art/result_victory.png", (0.28, 0.08, 0.04)),
    ("assets/art/result_defeat.png", (0.04, 0.20, 0.28)),
    ("assets/icons/app_icon.png", (0.18, 0.12, 0.18)),
]

for path, tint in TARGETS:
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    h, w, _ = arr.shape
    bright = np.clip((arr - 0.48) * 2.2, 0.0, 1.0)
    b_img = Image.fromarray((bright * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=max(6, w // 44)))
    bloom = np.asarray(b_img, dtype=np.float32) / 255.0
    arr = np.clip(arr + bloom * 0.48, 0.0, 1.0)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / w - 0.5) * 2.0
    ny = (yy / h - 0.5) * 2.0
    r2 = nx * nx + ny * ny
    vig = np.clip(1.08 - 0.48 * r2, 0.26, 1.06)[:, :, None]
    glow = np.exp(-r2 * 1.35)[:, :, None] * np.array(tint, dtype=np.float32)[None, None, :] * 0.30
    arr = np.clip(arr * vig + glow, 0.0, 1.0)
    arr = np.clip((arr - 0.5) * 1.08 + 0.5, 0.0, 1.0)
    Image.fromarray((arr * 255).astype(np.uint8), mode="RGB").save(path, compress_level=6)
    print("Polished", path)
