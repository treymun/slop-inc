"""Prepare per-country texture crops for the country portrait renders.

For each of the 182 countries this crops the game's own map layers (NASA GEBCO relief, NASA Black Marble
night lights, Natural Earth rivers/roads, country outline) around the country, corrects the east-west
stretch of the equirectangular map, and writes small textures that tools/render_country_plates.py
turns into a 3D relief render.

Usage: python tools/build_country_plates.py <work_dir> [--nasa <nasa_dir> --ne <ne_dir>] [country_id ...]

Framing (which part of the country, and where the crop sits so the render camera sees it) is in
tools/plate_framing.py; tools/audit_country_plates.py checks it for every portrait.
"""

import io
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plate_framing import FRAME_FOCUS, FRAME_PAD, FRAME_WHOLE, KY, fit_crop, frame_box  # noqa: E402

W4, H4 = 4096, 2048
LAT_MAX, LAT_MIN = 82.5, -56.5
OUT_W, OUT_H = 1024, 488  # 2.1 : 1, matches the details panel
ASPECT = OUT_W / OUT_H


def load(path, mode):
    return np.asarray(Image.open(path).convert(mode), np.float32) / 255.0


def wrap_crop(a, y0, y1, x0, x1):
    """Rows past the map's top or bottom (a crop may reach beyond 82.5N / 56.5S) come back empty."""
    cols = np.arange(x0, x1) % a.shape[1]
    rows = np.arange(y0, y1)
    out = a[np.clip(rows, 0, a.shape[0] - 1)][:, cols]
    out[(rows < 0) | (rows >= a.shape[0])] = 0
    return out


def resize(a, w, h, method=Image.Resampling.BICUBIC):
    if a.ndim == 2:
        return np.clip(np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize((w, h), method), np.float32), 0, 1)
    return np.stack([resize(a[..., c], w, h, method) for c in range(a.shape[2])], -1)


def gblur(a, sigma):
    """Separable gaussian blur for float arrays (Pillow can't blur mode F)."""
    r = max(1, int(sigma * 3))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    pa = np.pad(a, ((r, r), (r, r)), mode="edge")
    row = sum(k[i] * pa[:, i:i + a.shape[1]] for i in range(2 * r + 1))
    col = sum(k[i] * row[i:i + a.shape[0], :] for i in range(2 * r + 1))
    return col.astype(np.float32)


def save(path, a, mode="L"):
    a8 = np.clip(a * 255.0 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(a8, mode=mode).save(path)


def main():
    os.chdir(os.path.join(os.path.dirname(__file__), ".."))
    args = sys.argv[1:]
    hires = None
    if "--nasa" in args:
        ni = args.index("--nasa")
        nasa_dir = args[ni + 1]
        ne_dir = args[args.index("--ne") + 1]
        args = [a for i, a in enumerate(args) if i not in (ni, ni + 1, args.index("--ne"), args.index("--ne") + 1)]
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from plates_hires import HiRes
        hires = HiRes(nasa_dir, ne_dir, "tools/ne_50m_admin_0_countries.geojson")
        print("high-detail sources loaded")
    work = args[0]
    only = set(args[1:])
    os.makedirs(work, exist_ok=True)
    regions = json.load(io.open("data/geo/world_regions.json", encoding="utf-8"))["regions"]

    rid = np.asarray(Image.open("assets/map/world_region_id.png").convert("RGB"), np.uint8)[:, :, 0].astype(np.int32)
    pop = load("assets/map/world_population.png", "RGBA")
    ter = load("assets/map/world_terrain.png", "RGB")
    base = load("assets/map/world_base.png", "RGB")
    land = (rid > 0).astype(np.float32)
    dens, lights, roads = pop[..., 0], pop[..., 1], pop[..., 2]
    hill, elev, rivers = ter[..., 0], ter[..., 1], ter[..., 2]
    lum = base.mean(-1, keepdims=True)
    tint = np.clip(base - lum, -0.2, 0.2)  # biome hue only

    rid4 = rid[::4, ::4]
    dens4 = dens[::4, ::4]
    H1, W1 = rid4.shape
    ky = KY  # km per pixel, north-south
    manifest = {}

    for idx, reg in enumerate(regions):
        cid = reg["id"]
        if only and cid not in only:
            continue
        # What to frame: the country's main landmass and the pieces that carry its people (not Alaska, Hawaii or
        # far islands), and where the crop must sit for the low oblique camera to see all of it (plate_framing)
        m4 = rid4 == idx + 1
        if not m4.any():
            # Tiny countries vanish at 1/4 scale: use the full-resolution pixels
            fy, fx = np.nonzero(rid == idx + 1)
            if len(fy) == 0:
                continue
            m4 = np.zeros_like(rid4, bool)
            m4[np.clip(fy // 4, 0, H1 - 1), np.clip(fx // 4, 0, W1 - 1)] = True
        (fx0, fx1, fy0, fy1), _ = frame_box(m4, dens4, group=bool(reg.get("member_codes")), focus=FRAME_FOCUS.get(cid),
                                          whole=cid in FRAME_WHOLE)
        x0, x1, y0, y1 = fit_crop((fx0 * 4, fx1 * 4, fy0 * 4, fy1 * 4), pad=FRAME_PAD.get(cid, 1.0))
        lat_c = LAT_MAX - 0.5 * (y0 + y1) / H4 * (LAT_MAX - LAT_MIN)
        kx = 360.0 / W4 * 111.32 * max(0.25, np.cos(np.radians(lat_c)))
        w_km = (x1 - x0) * kx
        h_km = (y1 - y0) * ky

        def crop(a):
            return wrap_crop(a, y0, y1, x0, x1)

        tn = resize(crop(tint), OUT_W, OUT_H)
        if hires is not None:
            lon0 = x0 / W4 * 360.0 - 180.0
            lon1 = x1 / W4 * 360.0 - 180.0
            lat_t = LAT_MAX - y0 / H4 * (LAT_MAX - LAT_MIN)
            lat_b = LAT_MAX - y1 / H4 * (LAT_MAX - LAT_MIN)
            mask, lnd = hires.masks(reg.get("member_codes", reg["code"]), lon0, lon1, lat_t, lat_b, OUT_W, OUT_H)
            if mask.sum() < 1.0:  # code not in the polygon set: fall back to the game map
                mask = resize((crop(rid) == idx + 1).astype(np.float32), OUT_W, OUT_H, Image.Resampling.BILINEAR)
                lnd = np.maximum(lnd, mask)
            ev = hires.elevation(lon0, lon1, lat_t, lat_b, OUT_W, OUT_H)
            gy_, gx_ = np.gradient(gblur(ev, 1.5) * 40.0)
            nz = 1.0 / np.sqrt(gx_ * gx_ + gy_ * gy_ + 1.0)
            hs = np.clip((-gx_ * -0.55 + -gy_ * -0.55 + 0.63) * nz, 0, 1)
            lt = hires.lights(lon0, lon1, lat_t, lat_b, OUT_W, OUT_H) * np.clip(lnd * 1.2, 0, 1)
            rv = hires.line_layer("ne_10m_rivers_lake_centerlines", lon0, lon1, lat_t, lat_b, OUT_W, OUT_H)
            rd = np.maximum(hires.line_layer("ne_10m_roads", lon0, lon1, lat_t, lat_b, OUT_W, OUT_H),
                            hires.line_layer("ne_10m_railroads", lon0, lon1, lat_t, lat_b, OUT_W, OUT_H) * 0.8)
        else:
            mask = resize((crop(rid) == idx + 1).astype(np.float32), OUT_W, OUT_H, Image.Resampling.BILINEAR)
            lnd = resize(crop(land), OUT_W, OUT_H, Image.Resampling.BILINEAR)
            ev = resize(crop(elev), OUT_W, OUT_H)
            hs = resize(crop(hill), OUT_W, OUT_H)
            lt = resize(crop(lights), OUT_W, OUT_H, Image.Resampling.LANCZOS)
            rv = resize(crop(rivers), OUT_W, OUT_H)
            rd = resize(crop(roads), OUT_W, OUT_H)

        # Height: land plateau + real elevation, gently smoothed (sea = 0)
        height = lnd * (0.08 + 0.92 * np.power(np.clip(ev, 0, 1), 0.85))
        height = gblur(height.astype(np.float32), 1.4 if hires is not None else 2.2)

        # Albedo: dark ground, country lifted, neighbours dimmed, rivers dark blue
        focus = 0.55 + 0.60 * mask
        g = (0.085 + 0.05 * hs)[..., None] * np.array([1.0, 1.0, 1.02]) + tn * (0.0 if hires is not None else 0.25)
        g = g * focus[..., None]
        g = g * (1.0 - 0.75 * rv[..., None]) + np.array([0.02, 0.05, 0.08]) * 0.75 * rv[..., None]
        g += np.array([0.05, 0.04, 0.03]) * (rd * mask)[..., None] * 0.6
        albedo = np.clip(g, 0, 1) * lnd[..., None]

        # Emission: real night lights, full strength in the country, faint beyond its borders
        lt_f = np.power(np.clip(lt, 0, 1), 1.25) * (0.10 + 0.90 * mask)
        emit = lt_f[..., None] * np.array([1.0, 0.70, 0.40])

        # Outline: thin band on the country's edge
        m8 = Image.fromarray((mask * 255).astype(np.uint8))
        edge = (np.asarray(m8.filter(ImageFilter.MaxFilter(3)), np.float32) - np.asarray(m8.filter(ImageFilter.MinFilter(3)), np.float32)) / 255.0
        edge = gblur(edge.astype(np.float32), 0.8)

        d = os.path.join(work, cid)
        os.makedirs(d, exist_ok=True)
        h16 = np.clip(height * 65535.0 + 0.5, 0, 65535).astype(np.uint16)
        Image.fromarray(h16).save(os.path.join(d, "height.png"))
        save(os.path.join(d, "albedo.png"), np.power(albedo, 1 / 2.2), "RGB")
        save(os.path.join(d, "emit.png"), np.power(np.clip(emit, 0, 1), 1 / 2.2), "RGB")
        save(os.path.join(d, "edge.png"), edge)
        manifest[cid] = {"lat": round(lat_c, 2), "km": [round(w_km), round(h_km)]}

    json.dump(manifest, open(os.path.join(work, "manifest.json"), "w"), indent=1)
    print("plates prepared:", len(manifest))


if __name__ == "__main__":
    main()
