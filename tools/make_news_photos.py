"""Bake the newspaper front-page photos: a frame from the game's own tapes, printed as a newsprint halftone (ink dots
on white, a 45-degree screen with a Euclidean spot) at 2x for crisp scaling. White stands for the page: the game
tints the photo with its paper colour, so 1919 newsprint and today's white stock both match. One photo per
story kind and era.

Run:  python tools/make_news_photos.py      (needs art_src/tapes/frames*/<tape>/NNNN.png from tape_scene.py)
Writes assets/news/photo_<kind>.png and photo_<kind>_1919.png.
"""
import os
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "assets", "news")
W, H = 480, 384            # 2x of the largest photo box on the page (237 x 190), aspect 1.25
STEP = 6.2                 # screen pitch at 2x (3.1 px on the page, about a newspaper's 85 lines per inch)
ANGLE = 45.0               # black is screened at 45 degrees, so the dot rows never line up with the page
INK = np.array([0.10, 0.09, 0.08])
SS = 3                     # supersampling per axis (antialiased dot edges)

# kind -> (tape folder, frame fraction through the clip, crop centre x, y (0..1 of the frame), zoom)
# Picked for a readable subject at page size: one figure, filling the box, doing the thing the story is about.
PICKS = {
    "": {
        "ill": ("sy_coughing", 0.35, 0.47, 0.50, 1.45), "lab": ("ab_lab", 0.20, 0.42, 0.48, 1.20),
        "chaos": ("sy_insanity", 0.40, 0.50, 0.46, 1.25), "dead": ("sy_necrosis", 0.35, 0.50, 0.50, 1.30),
        "cure": ("tx_blood", 0.30, 0.47, 0.55, 1.25),
    },
    "_1919": {
        "ill": ("sy_coughing", 0.20, 0.48, 0.50, 1.50), "lab": ("ab_lab", 0.20, 0.52, 0.50, 1.25),
        "chaos": ("sy_insanity", 0.35, 0.48, 0.48, 1.25), "dead": ("sy_organ_failure", 0.70, 0.52, 0.62, 1.55),
        "cure": ("tx_blood", 0.65, 0.50, 0.58, 1.20),
    },
}


def frame(folder, tape, frac):
    d = os.path.join(ROOT, "art_src", "tapes", folder, tape)
    if not os.path.isdir(d):
        return None
    fs = sorted(f for f in os.listdir(d) if f.endswith(".png"))
    if not fs:
        return None
    return Image.open(os.path.join(d, fs[int(frac * (len(fs) - 1))])).convert("L")


def framed(img, cx, cy, zoom):
    """Crop the photo box (aspect W/H) around (cx, cy), `zoom` times tighter than a cover crop."""
    sw, sh = img.size
    a = W / H
    cw, ch = (sh * a, sh) if sw / sh > a else (sw, sw / a)
    cw, ch = cw / zoom, ch / zoom
    x0 = min(max(cx * sw - cw / 2, 0), sw - cw)
    y0 = min(max(cy * sh - ch / 2, 0), sh - ch)
    img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    img = img.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2.2, percent=110, threshold=2))
    return img


def halftone(img):
    """Amplitude-modulated screen at 45 degrees with a Euclidean spot: round dots in the light tones, a chequer at
    50%, white holes in the shadows, as on a printed page. Thresholded per sub-pixel against the spot function, so
    the dots carry edges inside a cell instead of being one flat sample each."""
    lum = np.asarray(img, np.float32) / 255.0
    lo, hi = np.percentile(lum, 2), np.percentile(lum, 99.6)
    lum = np.clip((lum - lo) / max(1e-3, hi - lo), 0, 1)
    lum = lum ** 0.85
    lum = lum * lum * (3.0 - 2.0 * lum) * 0.55 + lum * 0.45          # gentle S-curve: firmer blacks, open highlights
    dark = np.clip(1.0 - lum, 0, 1) * 0.94                             # keep a speck of paper in the deepest black
    dark = np.asarray(Image.fromarray(dark, "F").resize((W * SS, H * SS), Image.BILINEAR), np.float32)
    yy, xx = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32)
    xx = (xx + 0.5) / SS
    yy = (yy + 0.5) / SS
    t = np.radians(ANGLE)
    u = (xx * np.cos(t) + yy * np.sin(t)) / STEP
    v = (-xx * np.sin(t) + yy * np.cos(t)) / STEP
    spot = 0.5 + 0.25 * (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v))   # 1 at the dot centre
    rng = np.random.default_rng(7)
    rough = np.asarray(Image.fromarray(rng.random((H, W)).astype(np.float32), "F").resize((W * SS, H * SS), Image.BICUBIC), np.float32)
    ink = (dark + (rough - 0.5) * 0.06 > 1.0 - spot).astype(np.float32)  # ink edges are a little ragged, like newsprint
    cov = ink.reshape(H, SS, W, SS).mean(axis=(1, 3))
    cov = np.clip(cov * 1.04, 0, 1)                                     # a touch of dot gain
    col = (1.0 - cov[..., None]) + INK[None, None, :] * cov[..., None]
    return Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8), "RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    for era, picks in PICKS.items():
        folder = "frames_1919" if era else "frames"
        for kind, (tape, frac, cx, cy, zoom) in picks.items():
            img = frame(folder, tape, frac)
            if img is None:
                print(f"skip {kind}{era}: no frames for {tape}")
                continue
            halftone(framed(img, cx, cy, zoom)).save(os.path.join(OUT, f"photo_{kind}{era}.png"), optimize=True)
            print(f"photo_{kind}{era}.png <- {folder}/{tape}")


if __name__ == "__main__":
    main()
