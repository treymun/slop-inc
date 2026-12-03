"""Country portraits for an era's own countries (the 1919 map), in the spirit of the 3D relief renders used today:
relief shading from the game's terrain layer, settlement lights (dimmer in 1919), the country lit and outlined
with a glow, a slight tilt, and an old-photograph tone.

Usage:  python -I tools/eras/make_era_portraits.py era_1919 [id ...]
Writes assets/art/countries/<era>/<id>.jpg (720x343) and <id>_lights.png (its lights, for the panel's
infection overlay), plus Godot .import files with the same settings as today's portraits.
Which part of a country is framed comes from tools/plate_framing.py (as for today's portraits): its main landmass
and the pieces that carry its people, not far islands or empty outliers (Alaska, Svalbard, the Azores, the
Galapagos). tools/audit_country_plates.py --era era_1919 checks the framing of every portrait.
"""
import io
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from plate_framing import FRAME_WHOLE, frame_box  # noqa: E402

OUT_W, OUT_H = 720, 343
LAT_MAX, LAT_MIN = 82.5, -56.5
TILT = 0.06   # the far (top) edge of the picture shows this much more map on each side than the near edge


def write_import(rel, like_rel):
    src = io.open(os.path.join(ROOT, like_rel + ".import"), encoding="utf-8").read()
    params = src[src.index("[params]"):]
    head = src[:src.index("[deps]")]
    importer = [ln for ln in head.splitlines() if ln.startswith("importer=") or ln.startswith("type=")]
    body = "[remap]\n\n%s\n\n[deps]\n\nsource_file=\"res://%s\"\n\n%s" % ("\n".join(importer), rel.replace("\\", "/"), params)
    io.open(os.path.join(ROOT, rel + ".import"), "w", encoding="utf-8", newline="\n").write(body)


def portrait_window(rid, rid4, dens4, k, cid):
    """The map window (x0, y0, w, h) in full-resolution map pixels (x unwrapped: use modulo) for region k's
    portrait. rid4 / dens4: the region-id map and world_population.png's density at quarter resolution."""
    H4 = rid.shape[0]
    m4 = rid4 == k
    if not m4.any():
        # Small countries vanish at quarter resolution: mark the quarter cells their pixels fall in
        fy, fx = np.nonzero(rid == k)
        m4 = np.zeros_like(rid4, bool)
        m4[np.clip(fy // 4, 0, rid4.shape[0] - 1), np.clip(fx // 4, 0, rid4.shape[1] - 1)] = True
    # (No FRAME_FOCUS here: that is for the 3D camera, which can't take in a country as wide as Russia. A flat
    # 2.1:1 picture can, so Russia is framed whole.)
    (fx0, fx1, fy0, fy1), _ = frame_box(m4, dens4, whole=cid in FRAME_WHOLE)
    x0, x1, y0, y1 = fx0 * 4.0, fx1 * 4.0, fy0 * 4.0, fy1 * 4.0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    lat = LAT_MAX - cy / H4 * (LAT_MAX - LAT_MIN)
    cosl = max(0.25, math.cos(math.radians(lat)))
    w = max(x1 - x0, 6) * 1.45
    h = max(y1 - y0, 6) * 1.55
    aspect = OUT_W / OUT_H
    if w * cosl / h > aspect:
        h = w * cosl / aspect
    else:
        w = h * aspect / cosl
    # Small countries: keep some context instead of zooming past the map's resolution
    if w < 150:
        h *= 150 / w
        w = 150
    return int(round(cx - w / 2)), int(round(cy - h / 2)), int(round(w)), int(round(h))


def main():
    era = sys.argv[1]
    only = set(sys.argv[2:])
    regs = json.load(io.open(os.path.join(ROOT, "data/geo", era, "world_regions.json"), encoding="utf-8"))["regions"]
    rid = np.asarray(Image.open(os.path.join(ROOT, "assets/map", era, "world_region_id.png")).convert("RGB"))[:, :, 0]
    terr = np.asarray(Image.open(os.path.join(ROOT, "assets/map/world_terrain.png")).convert("RGB"), np.float32) / 255.0
    det = Image.open(os.path.join(ROOT, "assets/map/world_detail.png"))
    det_a = np.asarray(det, np.uint8)
    lights8 = det_a[:, :, 0].astype(np.float32) / 255.0
    coast8 = det_a[:, :, 3].astype(np.float32) / 255.0
    rid4 = rid[::4, ::4]
    dens4 = np.asarray(Image.open(os.path.join(ROOT, "assets/map/world_population.png")).convert("RGBA"), np.float32)[::4, ::4, 0] / 255.0
    old = era == "era_1919"
    out_dir = os.path.join(ROOT, "assets/art/countries", era)
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(1919)

    for r in regs:
        if only and r["id"] not in only:
            continue
        k = r["index"] + 1
        mask_full = rid == k
        if not mask_full.any():
            continue
        bx0, by0, bw, bh = portrait_window(rid, rid4, dens4, k, r["id"])

        def crop(a, scale=1):
            hh, ww = a.shape[:2]
            yr = np.arange(by0 * scale, (by0 + bh) * scale)
            yy = np.clip(yr, 0, hh - 1)
            xx = np.arange(bx0 * scale, (bx0 + bw) * scale) % ww
            out = a[np.ix_(yy, xx)].copy()
            out[(yr < 0) | (yr >= hh)] = 0   # beyond the map's top or bottom: empty sea, not smeared rows
            return out

        def fit(a, resample=Image.Resampling.BILINEAR):
            if a.dtype == bool:
                a = a.astype(np.float32)
            return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((OUT_W, OUT_H), resample), np.float32)

        m = fit(crop(mask_full), Image.Resampling.BILINEAR)
        land = fit(crop(rid > 0), Image.Resampling.BILINEAR)
        hs = fit(crop(terr[:, :, 0]))
        lt = fit(crop(lights8, 2), Image.Resampling.BOX)
        cst = fit(crop(coast8, 2), Image.Resampling.BOX)
        land = np.maximum(land, cst)

        # Relief and colour: night-side land, the country a touch brighter and warmer
        base_dark = np.array([0.075, 0.068, 0.060])
        base_lit = np.array([0.30, 0.27, 0.23]) * (1.25 if old else 1.0)   # 1919 has few lights: lift the land a little
        col = base_dark + (base_lit - base_dark) * (0.25 + 0.75 * hs[..., None])
        col *= (0.62 + 0.38 * m)[..., None]
        ocean = np.array([0.028, 0.030, 0.034])
        col = col * land[..., None] + ocean * (1.0 - land[..., None])
        # Lights: dim and warm in 1919, sparse outside the country
        gain_in, gain_out = (1.15, 0.34) if old else (1.2, 0.45)
        lv = np.clip(lt, 0, 1) ** 1.25
        li = lv * (gain_out + (gain_in - gain_out) * m)
        glow = np.asarray(Image.fromarray((li * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255.0
        warm = np.array([1.0, 0.70, 0.40]) if old else np.array([1.0, 0.82, 0.58])
        col += warm * (li * 0.95 + glow * 0.8)[..., None]
        # Outline glow along the border of the country
        edge = np.clip(m - np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)), np.float32) / 255.0, 0, 1)
        eg = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)), np.float32) / 255.0
        col += np.array([0.95, 0.88, 0.74]) * (edge * 0.75 + eg * 0.55)[..., None]
        if old:
            # exposure: the sparse 1919 lights left these ~35% darker than today's portraits
            col *= 1.0 + 0.30 * (0.5 + 0.5 * m[..., None])
        # Old photograph: sepia, grain, soft vignette
        if old:
            l = col @ np.array([0.299, 0.587, 0.114])
            sep = np.stack([l * 1.10, l * 0.94, l * 0.74], -1) + np.array([0.012, 0.008, 0.003])
            col = col * 0.35 + sep * 0.65
            col += (rng.random((OUT_H, OUT_W, 1)) - 0.5) * 0.035
        yy, xx = np.mgrid[0:OUT_H, 0:OUT_W]
        vig = 1.0 - (0.42 if old else 0.55) * (((xx - OUT_W / 2) / (OUT_W / 2)) ** 2 * 0.6 + ((yy - OUT_H / 2) / (OUT_H / 2)) ** 2 * 0.8)
        col *= np.clip(vig, 0.35, 1.0)[..., None]
        img = Image.fromarray(np.clip(col * 255, 0, 255).astype(np.uint8), "RGB")
        lim = Image.fromarray(np.clip(li * m * 255 * 1.4, 0, 255).astype(np.uint8), "L")
        # A slight tilt, like the relief renders: the far edge narrower
        tilt = TILT
        quad = (0, 0, OUT_W * tilt, OUT_H, OUT_W * (1 - tilt), OUT_H, OUT_W, 0)
        img = img.transform((OUT_W, OUT_H), Image.Transform.QUAD, quad, Image.Resampling.BICUBIC, fillcolor=(7, 8, 9))
        lim = lim.transform((OUT_W, OUT_H), Image.Transform.QUAD, quad, Image.Resampling.BICUBIC, fillcolor=0)
        img.save(os.path.join(out_dir, r["id"] + ".jpg"), quality=90)
        lim.save(os.path.join(out_dir, r["id"] + "_lights.png"))
        write_import(os.path.join("assets/art/countries", era, r["id"] + ".jpg"), "assets/art/countries/fra.jpg")
        write_import(os.path.join("assets/art/countries", era, r["id"] + "_lights.png"), "assets/art/countries/fra_lights.png")
    print("portraits written to", out_dir)


if __name__ == "__main__":
    main()
