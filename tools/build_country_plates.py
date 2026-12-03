"""Prepare per-country texture crops for the country portrait renders.

For each of the 182 countries this crops the game's own map layers (NASA GEBCO relief, NASA Black Marble
night lights, Natural Earth rivers/roads, country outline) around the country, corrects the east-west
stretch of the equirectangular map, and writes small textures that tools/render_country_plates.py
turns into a 3D relief render.

Usage: python tools/build_country_plates.py <work_dir> [country_id ...]
"""

import io
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

W4, H4 = 4096, 2048
LAT_MAX, LAT_MIN = 82.5, -56.5
OUT_W, OUT_H = 1024, 488  # 2.1 : 1, matches the details panel
ASPECT = OUT_W / OUT_H


FRAME_PAD = {"mys": 2.2}


def load(path, mode):
    return np.asarray(Image.open(path).convert(mode), np.float32) / 255.0


def wrap_crop(a, y0, y1, x0, x1):
    cols = np.arange(x0, x1) % a.shape[1]
    return a[y0:y1][:, cols]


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


def components(mask):
    """4-connected components with horizontal wrap; returns [(ys, xs)]."""
    h, w = mask.shape
    seen = np.zeros_like(mask, bool)
    out = []
    pts = np.argwhere(mask)
    for y0, x0 in pts:
        if seen[y0, x0]:
            continue
        stack = [(y0, x0)]
        seen[y0, x0] = True
        cy, cx = [], []
        while stack:
            y, x = stack.pop()
            cy.append(y)
            cx.append(x)
            for ny, nx in ((y - 1, x), (y + 1, x), (y, (x - 1) % w), (y, (x + 1) % w)):
                if 0 <= ny < h and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        out.append((np.array(cy), np.array(cx)))
    return out


def circ_mean(xs, w):
    a = xs / w * 2 * np.pi
    return (np.arctan2(np.sin(a).mean(), np.cos(a).mean()) / (2 * np.pi) * w) % w


def circ_span(xs, w):
    c = circ_mean(xs, w)
    d = ((xs - c + w / 2) % w) - w / 2
    return float(d.max() - d.min())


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
    lat_rows = LAT_MAX - (np.arange(H4) + 0.5) / H4 * (LAT_MAX - LAT_MIN)
    ky = (LAT_MAX - LAT_MIN) / H4 * 110.57  # km per pixel, north-south
    manifest = {}

    for idx, reg in enumerate(regions):
        cid = reg["id"]
        if only and cid not in only:
            continue
        # Frame the country's main landmass (by population) plus nearby islands; skip far-flung
        # territories like French Guiana or Hawaii that would pull the camera into the ocean.
        comps = components(rid4 == idx + 1)
        if not comps:
            # Tiny countries vanish at 1/4 scale: use the full-resolution pixels as one component
            fy, fx = np.nonzero(rid == idx + 1)
            if len(fy) == 0:
                continue
            comps = [(np.clip(fy // 4, 0, H1 - 1), np.clip(fx // 4, 0, W1 - 1))]
        pops = [float(dens4[c[0], c[1]].sum()) + 0.01 * len(c[0]) for c in comps]
        main_i = int(np.argmax(pops))
        my, mx = comps[main_i]
        keep_y, keep_x = [my], [mx]
        mcx = circ_mean(mx, W1)
        mcy = float(my.mean())
        span = max(np.ptp(my), circ_span(mx, W1), 8)
        for ci, (cy_, cx_) in enumerate(comps):
            if ci == main_i:
                continue
            dx = abs(((circ_mean(cx_, W1) - mcx + W1 / 2) % W1) - W1 / 2)
            dy = abs(float(cy_.mean()) - mcy)
            if pops[ci] >= 0.25 * pops[main_i] or max(dx, dy) < span * 0.9 + 18:
                keep_y.append(cy_)
                keep_x.append(cx_)
        ys = np.concatenate(keep_y)
        xs = np.concatenate(keep_x)
        start = int(round(mcx - W1 / 2)) % W1
        xr = (xs - start) % W1
        wpop = dens4[ys, xs] + 0.02

        def wpct(vals, wts, qs):
            o = np.argsort(vals)
            c = np.cumsum(wts[o])
            c /= c[-1]
            return [vals[o][min(len(o) - 1, np.searchsorted(c, q))] for q in qs]

        px0, px1 = wpct(xr.astype(float), wpop, (0.02, 0.98))
        ax0, ax1 = np.percentile(xr, (3, 97))
        py0, py1 = wpct(ys.astype(float), wpop, (0.02, 0.98))
        ay0, ay1 = np.percentile(ys, (3, 97))
        bx0, bx1 = (min(px0, ax0) + start) * 4, (max(px1, ax1) + 1 + start) * 4
        by0, by1 = min(py0, ay0) * 4, (max(py1, ay1) + 1) * 4
        cy = 0.5 * (by0 + by1)
        lat_c = float(np.interp(cy, np.arange(H4), lat_rows))
        kx = 360.0 / W4 * 111.32 * max(0.25, np.cos(np.radians(lat_c)))
        w_km = (bx1 - bx0) * kx
        h_km = (by1 - by0) * ky
        pad = FRAME_PAD.get(cid, 1.5)  # a few split countries need more room so both halves show
        h_km = max(h_km * pad, w_km * pad / ASPECT, 650.0)
        w_km = h_km * ASPECT
        h_px = int(min(H4 - 2, h_km / ky))
        w_px = int(min(W4, w_km / kx))
        cxp = int(round(0.5 * (bx0 + bx1))) % W4
        y0 = int(round(cy - h_px / 2))
        y0 = max(0, min(H4 - h_px, y0))
        y1 = y0 + h_px
        x0 = cxp - w_px // 2
        x1 = x0 + w_px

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
