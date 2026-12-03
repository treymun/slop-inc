"""Builds the v5 population / night-lights layer and the precomputed spread-rank atlas.

Outputs
  assets/map/world_population.png  4096x2048 RGB
      R = smooth population density (log10 scaled, 0 = empty, 1 = ~10,000 / km^2)
      G = settlement night-lights (crisp points, cities as dense clusters)
      B = transport network (anti-aliased road/rail lines between settlements)
  assets/map/spread_id.png         1600x800 L  country index + 1 per spread cell (0 = ocean)
  assets/map/spread_ranks.png      1600x(800*17) RGB  per-country geodesic arrival rank, 16-bit (R=hi, G=lo)
      layer k (0..7) = infection front seeded at district k, layer 8 = Cure sweep seeded at district 0

Run from the repo root:  python tools/build_spread_layers.py [nasa_dir]
nasa_dir (optional) holds two public-domain NASA Visible Earth files:
  blackmarble_2012_3km.tif  (Black Marble 2012 night lights, 13500x6750 equirectangular)
  elev_5400.tif             (GEBCO 08 topography, 5400x2700 equirectangular)
With them, the lights channel uses real night lights, density blends in real lights, and
assets/map/world_terrain.png gets real hillshaded relief.
Also writes data/geo/spread_popcurve.json: per country and entry layer, the share of population
reached when the front has covered k/32 of the country's area (used by the district-front sim).
"""

from __future__ import annotations

import heapq
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from world_cities import CITIES  # noqa: E402

W4, H4 = 4096, 2048
W2, H2 = 2048, 1024
GW, GH = 1600, 800
LAT_MAX, LAT_MIN = 82.5, -56.5
N_LAYERS = 9
# Border-entry layers: for each country, arrival ranks seeded along its border with each of its first
# N_BORDER land neighbours (in land_links order). Layer index N_LAYERS + k. Used by the map so an outbreak
# that crossed a land border visibly flows in from that border; the simulation never reads them.
N_BORDER = 8
N_ALL = N_LAYERS + N_BORDER

rng = np.random.default_rng(20261201)


def lonlat_to_xy(lon, lat, w, h):
    return (lon + 180.0) / 360.0 * w, (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * h


def row_lats(h):
    return LAT_MAX - (np.arange(h, dtype=np.float32) + 0.5) / h * (LAT_MAX - LAT_MIN)


def fbm(h, w, octaves, base, seed):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gw, gh = base * (2 ** o), max(2, base * (2 ** o) // 2)
        g = r.random((gh, gw), dtype=np.float32)
        img = Image.fromarray(g, mode="F").resize((w, h), Image.Resampling.BICUBIC)
        out += np.asarray(img, np.float32) * amp
        tot += amp
        amp *= 0.5
    return out / tot


def blur(a, radius):
    img = Image.fromarray(a.astype(np.float32), mode="F")
    # PIL has no float gaussian; emulate with downsample + bicubic upsample (smooth, cheap)
    h, w = a.shape
    f = max(1, int(radius))
    small = img.resize((max(2, w // f), max(2, h // f)), Image.Resampling.BOX)
    return np.asarray(small.resize((w, h), Image.Resampling.BICUBIC), np.float32)


def ellipse(lon_g, lat_g, clon, clat, rlon, rlat):
    d = ((lon_g - clon) / rlon) ** 2 + ((lat_g - clat) / rlat) ** 2
    return np.exp(-d * 1.6)


def crop_equirect(img_arr):
    """Full-globe equirect (90N..90S) -> the game's LAT_MAX..LAT_MIN band."""
    h = img_arr.shape[0]
    y0 = int(round((90.0 - LAT_MAX) / 180.0 * h))
    y1 = int(round((90.0 - LAT_MIN) / 180.0 * h))
    return img_arr[y0:y1]


def main():
    nasa = sys.argv[1] if len(sys.argv) > 1 else ""
    ne_dir = sys.argv[2] if len(sys.argv) > 2 else ""
    have_ne = bool(ne_dir) and os.path.exists(os.path.join(ne_dir, "ne_10m_roads.shp"))
    if have_ne:
        import ne_lines
    Image.MAX_IMAGE_PIXELS = None
    os.chdir(os.path.join(os.path.dirname(__file__), ".."))
    regions = json.load(open("data/geo/world_regions.json"))["regions"]
    n_reg = len(regions)

    id4 = np.asarray(Image.open("assets/map/world_region_id.png").convert("RGB"), np.uint8)[:, :, 0].astype(np.int32)
    land4 = id4 > 0
    id2 = np.asarray(Image.fromarray(id4.astype(np.uint8)).resize((W2, H2), Image.Resampling.NEAREST), np.int32)
    land2 = id2 > 0

    # ---------------- Population density (people / km^2) at 2048x1024 ----------------
    lats2 = row_lats(H2)
    lons2 = (np.arange(W2, dtype=np.float32) + 0.5) / W2 * 360.0 - 180.0
    lon_g, lat_g = np.meshgrid(lons2, lats2)
    km_x = 360.0 / W2 * 111.32 * np.cos(np.radians(lat_g))
    km_y = (LAT_MAX - LAT_MIN) / H2 * 110.57
    px_area = np.maximum(km_x * km_y, 1.0)

    # Coast distance (in 2048 px) via iterative dilation of ocean
    dist = np.full((H2, W2), 60, np.int32)
    front = ~land2
    dist[front] = 0
    reached = front.copy()
    for step in range(1, 60):
        nb = reached.copy()
        nb[1:, :] |= reached[:-1, :]
        nb[:-1, :] |= reached[1:, :]
        nb[:, 1:] |= reached[:, :-1]
        nb[:, :-1] |= reached[:, 1:]
        newly = nb & ~reached
        if not newly.any():
            break
        dist[newly] = step
        reached = nb
    coast_bonus = 1.0 + 1.6 * np.exp(-dist / 4.0) + 0.5 * np.exp(-dist / 14.0)

    abs_lat = np.abs(lat_g)
    lat_pen = np.where(abs_lat > 52.0, np.exp(-(abs_lat - 52.0) / 5.5), 1.0)

    desert = np.ones((H2, W2), np.float32)
    for clon, clat, rlon, rlat, f in [
        (10, 23, 24, 7.5, 0.025), (47, 21, 9, 6, 0.06), (93, 41, 16, 5, 0.05), (87, 33, 10, 4, 0.05),
        (132, -25, 14, 8.5, 0.02), (19, -23, 5, 5, 0.15), (-69.5, -23, 1.6, 5, 0.1), (-69, -45, 4, 6, 0.18),
        (-63, -5, 10, 6, 0.12), (22, 0, 5, 3, 0.45), (-115, 39, 5, 4, 0.2), (105, 62, 32, 8, 0.12),
        (61, 41, 6, 3, 0.15), (56, 32.5, 4, 3, 0.12), (71, 27, 3, 2, 0.45), (-105, 62, 30, 9, 0.12),
        (55, 65, 10, 5, 0.25), (18, 66, 6, 3, 0.4), (-42, 72, 18, 9, 0.02), (43, 11, 5, 4, 0.6),
        (30, 3, 6, 4, 0.6), (115, -27, 4, 5, 0.3), (-7, 23, 8, 6, 0.05), (125, 48, 5, 4, 0.5),
    ]:
        desert *= 1.0 - (1.0 - f) * ellipse(lon_g, lat_g, clon, clat, rlon, rlat)
    # Fertile river corridors restore density inside deserts
    river = np.zeros((H2, W2), np.float32)
    for path in [
        [(31.2, 31.5), (30.0, 31.2), (27.0, 31.0), (24.0, 32.9), (19.5, 33.0), (15.6, 32.5)],  # Nile
        [(33.3, 44.4), (31.0, 46.5), (30.5, 47.8), (36.3, 43.1)],  # Mesopotamia
        [(24.8, 67.0), (27.7, 68.8), (30.2, 71.5), (31.5, 74.3)],  # Indus
        [(40.8, 111.7), (38.5, 106.2), (36.1, 103.8)],  # Yellow River upper
    ]:
        for (la0, lo0), (la1, lo1) in zip(path[:-1], path[1:]):
            for t in np.linspace(0, 1, 24):
                la, lo = la0 + (la1 - la0) * t, lo0 + (lo1 - lo0) * t
                river = np.maximum(river, np.exp(-(((lon_g - lo) / 0.55) ** 2 + ((lat_g - la) / 0.55) ** 2)))
    desert = np.maximum(desert, river * 0.9)

    noise = fbm(H2, W2, 5, 24, 7)
    noise2 = fbm(H2, W2, 3, 96, 11)
    pattern = np.exp((noise - 0.5) * 2.6 + (noise2 - 0.5) * 1.4) * coast_bonus * lat_pen * desert
    pattern *= land2

    dens = np.zeros((H2, W2), np.float32)
    # Rural share per country follows its pattern; cities add concentrated kernels
    city_pop_by_country = np.zeros(n_reg + 1, np.float64)
    city_px = []
    for (la, lo, pm) in CITIES:
        x, y = lonlat_to_xy(lo, la, W2, H2)
        xi, yi = int(np.clip(x, 0, W2 - 1)), int(np.clip(y, 0, H2 - 1))
        cid = id2[yi, xi]
        if cid == 0:
            # snap to nearest land within 6 px
            best = None
            for r in range(1, 7):
                ys, xs = np.mgrid[max(0, yi - r):min(H2, yi + r + 1), max(0, xi - r):min(W2, xi + r + 1)]
                m = id2[ys, xs] > 0
                if m.any():
                    k = np.argmin(((ys - yi) ** 2 + (xs - xi) ** 2) + (~m) * 1e9)
                    best = (int(ys.flat[k]), int(xs.flat[k]))
                    break
            if best is None:
                continue
            yi, xi = best
            cid = id2[yi, xi]
        city_pop_by_country[cid] += pm * 1e6
        city_px.append((la, lo, pm, cid))

    for idx, r in enumerate(regions):
        cid = idx + 1
        m = id2 == cid
        if not m.any():
            continue
        pop = float(r["synthetic_pop"])
        rural = max(pop * 0.25, pop - city_pop_by_country[cid] * 0.85)
        w = pattern * m
        tot = float((w * px_area).sum())
        if tot <= 0:
            w = m.astype(np.float32)
            tot = float((w * px_area).sum())
        dens += w * (rural / max(tot, 1.0))

    # Soften hard per-country density steps so borders don't read as rectangles
    soft = blur(dens * land2, 12) / np.maximum(blur(land2.astype(np.float32), 12), 0.05)
    dens = np.maximum(dens * 0.35 + soft * 0.65, 0.0) * land2

    for (la, lo, pm, cid) in city_px:
        sig_km = 7.0 * (pm ** 0.42)
        x, y = lonlat_to_xy(lo, la, W2, H2)
        kx = 111.32 * 360.0 / W2 * max(0.2, math.cos(math.radians(la)))
        sx, sy = max(0.6, sig_km / kx), max(0.6, sig_km / km_y)
        r = int(4 * max(sx, sy) * 2.2) + 2
        x0, x1 = int(x) - r, int(x) + r + 1
        y0, y1 = max(0, int(y) - r), min(H2, int(y) + r + 1)
        ys, xs = np.mgrid[y0:y1, x0:x1]
        g_core = np.exp(-0.5 * (((xs - x) / sx) ** 2 + ((ys - y) / sy) ** 2))
        g_halo = np.exp(-0.5 * (((xs - x) / (sx * 2.6)) ** 2 + ((ys - y) / (sy * 2.6)) ** 2))
        g = g_core * 0.7 / (2 * math.pi * sx * sy) + g_halo * 0.3 / (2 * math.pi * sx * sy * 6.76)
        add = g * pm * 1e6 / (km_x[y0:y1, 0:1] * km_y)
        xs_w = np.mod(xs, W2)
        np.add.at(dens, (ys, xs_w), add * land2[ys, xs_w])

    dens_norm = np.clip(np.log10(1.0 + dens) / 4.0, 0.0, 1.0)

    # ---------------- Night lights at 4096x2048 ----------------
    lights = np.zeros((H4, W4), np.float32)

    def splat(xs, ys, vals):
        xs = np.mod(xs, W4)
        ys = np.clip(ys, 0, H4 - 1.001)
        x0 = np.floor(xs).astype(np.int64)
        y0 = np.floor(ys).astype(np.int64)
        fx, fy = xs - x0, ys - y0
        x1 = (x0 + 1) % W4
        y1 = np.minimum(y0 + 1, H4 - 1)
        np.add.at(lights, (y0, x0), vals * (1 - fx) * (1 - fy))
        np.add.at(lights, (y0, x1), vals * fx * (1 - fy))
        np.add.at(lights, (y1, x0), vals * (1 - fx) * fy)
        np.add.at(lights, (y1, x1), vals * fx * fy)

    prob = (np.power(dens, 0.62) * land2).ravel().astype(np.float64)
    prob /= prob.sum()
    n_towns = 210_000
    picks = rng.choice(prob.size, size=n_towns, p=prob)
    py, px = np.divmod(picks, W2)
    tx = (px + rng.random(n_towns)) * 2.0
    ty = (py + rng.random(n_towns)) * 2.0
    tv = rng.lognormal(-1.55, 0.75, n_towns).astype(np.float32) * (0.35 + 0.65 * dens_norm.ravel()[picks])
    splat(tx, ty, tv)

    for (la, lo, pm, cid) in city_px:
        x, y = lonlat_to_xy(lo, la, W4, H4)
        n = int(60 + 260 * math.sqrt(pm))
        sig_km = 5.5 * (pm ** 0.45)
        kx = 111.32 * 360.0 / W4 * max(0.2, math.cos(math.radians(la)))
        ky = (LAT_MAX - LAT_MIN) / H4 * 110.57
        rr = np.abs(rng.standard_t(3, n)) * 0.8
        ang = rng.random(n) * 2 * math.pi
        cx = x + np.cos(ang) * rr * sig_km / kx
        cy = y + np.sin(ang) * rr * sig_km / ky
        splat(cx, cy, rng.lognormal(-1.1, 0.6, n).astype(np.float32) * 0.55)
        splat(np.array([x]), np.array([y]), np.array([1.1 + 0.45 * math.log1p(pm)], np.float32))

    # 3x3 soften then tone-map
    k = lights.copy()
    k[1:-1, :] = lights[1:-1, :] * 0.5 + (lights[:-2, :] + lights[2:, :]) * 0.25
    k2 = k * 0.5 + (np.roll(k, 1, 1) + np.roll(k, -1, 1)) * 0.25
    land4_soft = land4 | np.roll(land4, 1, 0) | np.roll(land4, -1, 0) | np.roll(land4, 1, 1) | np.roll(land4, -1, 1)
    g_lights = (1.0 - np.exp(-k2 * 1.45)) * land4_soft

    if nasa and os.path.exists(os.path.join(nasa, "blackmarble_2012_3km.tif")):
        bm = np.asarray(Image.open(os.path.join(nasa, "blackmarble_2012_3km.tif")).convert("L"), np.float32) / 255.0
        bm = crop_equirect(bm)
        bm4 = np.asarray(Image.fromarray(bm, mode="F").resize((W4, H4), Image.Resampling.BOX), np.float32)
        # The colour composite includes moonlit ground (deserts glow). Lights are small and sharp, ground is
        # smooth: estimate the ground with a morphological opening (min then max filter) and subtract it.
        from PIL import ImageFilter
        small = Image.fromarray(np.clip(bm4 * 255.0, 0, 255).astype(np.uint8), mode="L").resize((W4 // 2, H4 // 2), Image.Resampling.BOX)
        opened = small.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
        ground = np.asarray(opened.resize((W4, H4), Image.Resampling.BILINEAR), np.float32) / 255.0
        bm4 = np.clip((bm4 - ground * 1.05 - 0.02) / 0.60, 0.0, 1.0)
        real = np.clip(np.power(bm4, 0.75) * 1.25, 0.0, 1.0) * land4_soft
        g_lights = np.clip(real * 0.88 + g_lights * 0.18, 0.0, 1.0)
        # Real lights also inform population density (blend: poorer regions are under-lit at night)
        bm2 = np.asarray(Image.fromarray(bm4, mode="F").resize((W2, H2), Image.Resampling.BOX), np.float32)
        lit_dens = np.clip(np.log10(1.0 + np.maximum(blur(bm2, 3), 0.0) * 4000.0) / 3.6, 0.0, 1.0) * land2
        dens_norm = np.clip(dens_norm * 0.62 + lit_dens * 0.38, 0.0, 1.0)
        print("real night lights blended")

    if nasa and os.path.exists(os.path.join(nasa, "elev_5400.tif")):
        ev = np.asarray(Image.open(os.path.join(nasa, "elev_5400.tif")).convert("L"), np.float32) / 255.0
        ev = crop_equirect(ev)
        ev4 = np.clip(np.asarray(Image.fromarray(ev, mode="F").resize((W4, H4), Image.Resampling.BICUBIC), np.float32), 0.0, 1.0)
        gy, gx = np.gradient(ev4 * 60.0)
        nx, ny, nz = -gx, -gy, np.ones_like(ev4)
        inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
        shade = np.clip((nx * -0.55 + ny * -0.55 + nz * 0.63) * inv, 0.0, 1.0)
        terr = np.zeros((H4, W4, 3), np.uint8)
        terr[:, :, 0] = np.clip(shade * 255.0, 0, 255).astype(np.uint8)
        terr[:, :, 1] = np.clip(np.power(ev4, 0.7) * 255.0, 0, 255).astype(np.uint8)
        if have_ne:
            rl = ne_lines.read_polylines(os.path.join(ne_dir, "ne_10m_rivers_lake_centerlines.shp"))
            rr = ne_lines.read_dbf(os.path.join(ne_dir, "ne_10m_rivers_lake_centerlines.dbf"), {"scalerank"})
            items = []
            for parts, row in zip(rl, rr):
                try:
                    sr = float(row.get("scalerank", "9").strip("\x00") or 9)
                except ValueError:
                    sr = 9.0
                items.append((parts, max(0.2, min(1.0, 1.1 - sr * 0.09))))
            rivers4 = ne_lines.rasterize(items, W4, H4, LAT_MAX, LAT_MIN, supersample=2, width_px=2)
            terr[:, :, 2] = np.clip(rivers4 * 255.0, 0, 255).astype(np.uint8)
            print("rivers rasterized:", len(items))
        Image.fromarray(terr, mode="RGB").save("assets/map/world_terrain.png", optimize=True)
        print("terrain written")

    # ---------------- Transport network ----------------
    nodes = [(lo, la, pm, True) for (la, lo, pm, cid) in city_px]
    town_picks = rng.choice(prob.size, size=4200, p=np.power(prob, 1.25) / np.power(prob, 1.25).sum())
    for p in town_picks:
        yy, xx = divmod(int(p), W2)
        nodes.append((lons2[xx] + rng.random() * 0.15, lats2[yy] - rng.random() * 0.1, 0.05, False))
    pts = np.array([[n[0], n[1]] for n in nodes], np.float64)
    cosl = np.cos(np.radians(pts[:, 1]))
    canvas_w, canvas_h = W4 * 2, H4 * 2
    road_img = Image.new("L", (canvas_w, canvas_h), 0)
    draw = ImageDraw.Draw(road_img)
    drawn = set()

    def over_land(a, b):
        hits = 0
        for t in np.linspace(0, 1, 22):
            lo = a[0] + (b[0] - a[0]) * t
            la = a[1] + (b[1] - a[1]) * t
            x, y = lonlat_to_xy(lo, la, W4, H4)
            if land4[int(np.clip(y, 0, H4 - 1)), int(x) % W4]:
                hits += 1
        return hits >= 21

    for i, (lo, la, pm, is_city) in enumerate(nodes):
        dx = (pts[:, 0] - lo) * cosl[i]
        dy = pts[:, 1] - la
        d = np.sqrt(dx * dx + dy * dy)
        d[i] = 1e9
        order = np.argsort(d)[: (4 if is_city else 2)]
        lim = 7.5 if is_city else 2.2
        for j in order:
            if d[j] > lim or abs(pts[j, 0] - lo) > 180:
                continue
            key = (min(i, j), max(i, j))
            if key in drawn:
                continue
            if not over_land((lo, la), (pts[j, 0], pts[j, 1])):
                continue
            drawn.add(key)
            both = is_city and nodes[j][3]
            x0, y0 = lonlat_to_xy(lo, la, canvas_w, canvas_h)
            x1, y1 = lonlat_to_xy(pts[j, 0], pts[j, 1], canvas_w, canvas_h)
            # gentle curvature: split into 2 segments with a perpendicular nudge
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            nx, ny = -(y1 - y0), (x1 - x0)
            nl = math.hypot(nx, ny) + 1e-6
            off = (random.Random(int(i) * 7919 + int(j)).random() - 0.5) * 0.18 * nl
            mx += nx / nl * off
            my += ny / nl * off
            draw.line([(x0, y0), (mx, my), (x1, y1)], fill=255 if both else 150, width=3 if both else 2, joint="curve")
    roads = np.asarray(road_img.resize((W4, H4), Image.Resampling.LANCZOS), np.float32) / 255.0
    if have_ne:
        rl = ne_lines.read_polylines(os.path.join(ne_dir, "ne_10m_roads.shp"))
        rr = ne_lines.read_dbf(os.path.join(ne_dir, "ne_10m_roads.dbf"), {"scalerank", "type"})
        items = []
        for parts, row in zip(rl, rr):
            if "Ferry" in row.get("type", ""):
                continue
            try:
                sr = float(row.get("scalerank", "8") or 8)
            except ValueError:
                sr = 8.0
            items.append((parts, max(0.25, min(1.0, 1.15 - (sr - 3.0) * 0.11))))
        ne_roads = ne_lines.rasterize(items, W4, H4, LAT_MAX, LAT_MIN, supersample=2, width_px=2)
        rl2 = ne_lines.read_polylines(os.path.join(ne_dir, "ne_10m_railroads.shp"))
        rr2 = ne_lines.read_dbf(os.path.join(ne_dir, "ne_10m_railroads.dbf"), {"scalerank"})
        items2 = []
        for parts, row in zip(rl2, rr2):
            try:
                sr = float(row.get("scalerank", "8") or 8)
            except ValueError:
                sr = 8.0
            items2.append((parts, max(0.2, min(0.8, 0.95 - (sr - 4.0) * 0.09))))
        ne_rail = ne_lines.rasterize(items2, W4, H4, LAT_MAX, LAT_MIN, supersample=2, width_px=1)
        roads = np.maximum(np.maximum(ne_roads, ne_rail * 0.85), roads * 0.30)
        print("real roads/rail rasterized:", len(items), len(items2))
    roads *= land4_soft

    dens4 = np.asarray(Image.fromarray(dens_norm.astype(np.float32), mode="F").resize((W4, H4), Image.Resampling.BICUBIC), np.float32)
    # Smooth multi-scale ocean shelf glow (alpha): gaussian-like blur via repeated box/bicubic passes
    land_s = np.asarray(Image.fromarray((land4.astype(np.float32)), mode="F").resize((1024, 512), Image.Resampling.BOX), np.float32)

    def gblur(a, r):
        im = Image.fromarray(a, mode="F")
        for _ in range(3):
            w, h = im.size
            im = im.resize((max(2, w // r), max(2, h // r)), Image.Resampling.BOX).resize((w, h), Image.Resampling.BICUBIC)
        return np.clip(np.asarray(im, np.float32), 0.0, 1.0)

    shelf = np.clip(gblur(land_s, 3) * 1.3, 0, 1) * 0.45 + np.clip(gblur(land_s, 8) * 1.5, 0, 1) * 0.35 + np.clip(gblur(land_s, 20) * 1.7, 0, 1) * 0.20
    shelf4 = np.clip(np.asarray(Image.fromarray(shelf, mode="F").resize((W4, H4), Image.Resampling.BICUBIC), np.float32), 0, 1)

    out = np.zeros((H4, W4, 4), np.uint8)
    out[:, :, 0] = np.clip(dens4 * land4_soft * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 1] = np.clip(g_lights * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 2] = np.clip(roads * 255.0, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(shelf4 * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(out, mode="RGBA").save("assets/map/world_population.png", optimize=True)
    print("population layer written; roads:", len(drawn))

    # ---------------- Spread grid + precomputed geodesic ranks ----------------
    hit = np.asarray(Image.open("assets/map/world_hit_id.png").convert("RGB"), np.uint8)[:, :, 0].astype(np.int32)
    hh, hw = hit.shape
    gid = np.zeros((GH, GW), np.int32)
    for ox, oy in [(0.5, 0.5), (0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)]:
        xs = np.clip(((np.arange(GW) + ox) / GW * hw).astype(np.int32), 0, hw - 1)
        ys = np.clip(((np.arange(GH) + oy) / GH * hh).astype(np.int32), 0, hh - 1)
        samp = hit[np.ix_(ys, xs)]
        samp[(samp > n_reg)] = 0
        fill = (gid == 0) & (samp > 0)
        gid[fill] = samp[fill]
    Image.fromarray(gid.astype(np.uint8), mode="L").save("assets/map/spread_id.png", optimize=True)

    gdens = np.asarray(Image.fromarray(dens_norm.astype(np.float32), mode="F").resize((GW, GH), Image.Resampling.BOX), np.float32)
    g_people_km2 = np.asarray(Image.fromarray(np.power(10.0, dens_norm * 4.0).astype(np.float32) - 1.0, mode="F").resize((GW, GH), Image.Resampling.BOX), np.float32)
    g_lat = LAT_MAX - (np.arange(GH) + 0.5) / GH * (LAT_MAX - LAT_MIN)
    g_cell_km2 = (360.0 / GW * 111.32 * np.cos(np.radians(g_lat)))[:, None] * ((LAT_MAX - LAT_MIN) / GH * 110.57)
    g_cell_pop = np.maximum(g_people_km2, 0.0) * g_cell_km2
    popcurves = {}
    groad = np.asarray(Image.fromarray(roads.astype(np.float32), mode="F").resize((GW, GH), Image.Resampling.BOX), np.float32)
    if os.path.exists("assets/map/world_terrain.png"):
        triv = np.asarray(Image.open("assets/map/world_terrain.png").convert("RGB"), np.float32)[:, :, 2] / 255.0
        griv = np.asarray(Image.fromarray(triv, mode="F").resize((GW, GH), Image.Resampling.BOX), np.float32)
        groad = np.maximum(groad, griv * 0.7)
    pn = fbm(GH, GW, 3, 40, 99)
    ridge = np.abs(pn * 2.0 - 1.0)
    perm = np.clip(0.30 + ridge * 1.15 + fbm(GH, GW, 2, 110, 5) * 0.40, 0.26, 1.9)
    land_g = gid > 0
    coast_g = land_g & ~(np.roll(land_g, 1, 0) & np.roll(land_g, -1, 0) & np.roll(land_g, 1, 1) & np.roll(land_g, -1, 1))
    base_cost = perm * (1.30 - 0.95 * np.clip(gdens * 1.15, 0, 1))
    base_cost *= np.where(groad > 0.06, 0.45, 1.0)
    base_cost *= np.where(coast_g, 0.8, 1.0)
    base_cost = np.clip(base_cost, 0.12, 3.0).astype(np.float64)
    cure_cost = np.clip((2.2 - perm) * (1.1 - 0.5 * gdens), 0.2, 3.0).astype(np.float64)

    ranks = np.zeros((GH * N_ALL, GW), np.uint16)
    id_index = {r["id"]: i + 1 for i, r in enumerate(regions)}

    def border_seeds(own_y, own_x, nb_cid):
        """Cells of this country closest to neighbour nb_cid: the shared border, or the nearest coast."""
        ny, nx = np.nonzero(gid == nb_cid)
        if len(ny) == 0:
            return None
        # Edge cells only keep the distance matrix small
        def edges(yy, xx, cid):
            m = gid == cid
            inner = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
            e = m & ~inner
            ey, ex = np.nonzero(e)
            return ey, ex
        ey, ex = edges(own_y, own_x, gid[own_y[0], own_x[0]])
        fy, fx = edges(ny, nx, nb_cid)
        if len(fy) > 1500:
            sel = np.linspace(0, len(fy) - 1, 1500).astype(np.int64)
            fy, fx = fy[sel], fx[sel]
        dx = np.abs(ex[:, None] - fx[None, :])
        dx = np.minimum(dx, GW - dx)
        d = np.sqrt(dx.astype(np.float64) ** 2 + (ey[:, None] - fy[None, :]).astype(np.float64) ** 2).min(axis=1)
        dmin = float(d.min())
        keep = d <= dmin + 1.6
        return ey[keep], ex[keep]

    # 16-direction stencil (adds knight moves): distances grow round, not as octagons with long straight edges
    nbrs = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, -1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (1, 1, 1.414),
            (1, 2, 2.236), (2, 1, 2.236), (-1, 2, 2.236), (-2, 1, 2.236), (1, -2, 2.236), (2, -1, 2.236), (-1, -2, 2.236), (-2, -1, 2.236)]
    jit = (rng.random((GH, GW)) - 0.5) * 0.012

    for idx, r in enumerate(regions):
        cid = idx + 1
        ys, xs = np.nonzero(gid == cid)
        n = len(ys)
        if n == 0:
            continue
        local = {(int(y), int(x)): i for i, (y, x) in enumerate(zip(ys, xs))}
        cell_nb = []
        for i in range(n):
            y, x = int(ys[i]), int(xs[i])
            lst = []
            for dx, dy, w in nbrs:
                j = local.get((y + dy, (x + dx) % GW))
                if j is not None:
                    lst.append((j, w))
            cell_nb.append(lst)
        dists_l = r["districts"]
        land_nb = [x for x in r.get("land_links", []) if x in id_index][:N_BORDER]
        for layer in range(N_ALL):
            is_cure = layer == N_LAYERS - 1
            is_border = layer >= N_LAYERS
            seeds = None
            if is_border:
                k = layer - N_LAYERS
                if k < len(land_nb):
                    bs = border_seeds(ys, xs, id_index[land_nb[k]])
                    if bs is not None and len(bs[0]) > 0:
                        seeds = [local[(int(a), int(b))] for a, b in zip(bs[0], bs[1]) if (int(a), int(b)) in local]
                if not seeds:
                    # No such neighbour: repeat layer 0 so every index is valid
                    ranks[layer * GH + ys, xs] = ranks[0 * GH + ys, xs]
                    popcurves[r["id"]].append(list(popcurves[r["id"]][0]))
                    continue
            d_uv = dists_l[0 if (is_cure or is_border) else min(layer, len(dists_l) - 1)]
            sx, sy = d_uv[0] * GW - 0.5, d_uv[1] * GH - 0.5
            ddx = np.abs(xs - sx)
            ddx = np.minimum(ddx, GW - ddx)
            seed_d2 = ddx ** 2 + (ys - sy) ** 2
            start = int(np.argmin(seed_d2)) if not seeds else seeds[0]
            if seeds:
                # Archipelago hops measure from the border, not from the capital
                sy_m = float(np.mean(ys[seeds]))
                sx_m = float(np.mean(xs[seeds]))
                ddx = np.abs(xs - sx_m)
                ddx = np.minimum(ddx, GW - ddx)
                seed_d2 = ddx ** 2 + (ys - sy_m) ** 2
            cost = cure_cost if is_cure else base_cost
            cvals = cost[ys, xs]
            dist_arr = np.full(n, np.inf)
            heap = []
            for sd in (seeds if seeds else [start]):
                dist_arr[sd] = 0.0
                heap.append((0.0, sd))
            heapq.heapify(heap)
            visited = np.zeros(n, bool)
            n_vis = 0
            maxd = 0.0
            mean_c = float(cvals.mean())
            while n_vis < n:
                while heap:
                    dcur, u = heapq.heappop(heap)
                    if visited[u]:
                        continue
                    visited[u] = True
                    n_vis += 1
                    if dcur > maxd:
                        maxd = dcur
                    cu = cvals[u]
                    for v, w in cell_nb[u]:
                        if visited[v]:
                            continue
                        nd = dcur + w * 0.5 * (cu + cvals[v])
                        if nd < dist_arr[v]:
                            dist_arr[v] = nd
                            heapq.heappush(heap, (nd, v))
                if n_vis >= n:
                    break
                # archipelago hop: nearest unvisited cell to the seed
                cand = np.where(~visited, seed_d2, np.inf)
                j = int(np.argmin(cand))
                hop = maxd + 14.0 * (GW / 800.0) * mean_c
                dist_arr[j] = hop
                heapq.heappush(heap, (hop, j))
            # Percentile ranks: coverage c then means "front has passed c of this country's area",
            # independent of far-flung overseas territories stretching the raw distances.
            order = np.argsort(dist_arr + jit[ys, xs] * 0.02 * max(maxd, 1e-6), kind="stable")
            rk = np.empty(n, np.float64)
            rk[order] = np.arange(n, dtype=np.float64) / max(1, n - 1)
            rk = np.clip(rk, 0.0, 1.0)
            if not seeds:
                rk[start] = 0.0
            ranks[layer * GH + ys, xs] = np.round(rk * 65535.0).astype(np.uint16)
            cp = g_cell_pop[ys, xs].astype(np.float64)
            order_r = np.argsort(rk, kind="stable")
            cum = np.cumsum(cp[order_r])
            tot = max(float(cum[-1]), 1e-9)
            curve = []
            for k in range(33):
                i = min(n - 1, int(round(k / 32.0 * (n - 1))))
                curve.append(round(float(cum[i]) / tot if k > 0 else 0.0, 4))
            curve[-1] = 1.0
            popcurves.setdefault(r["id"], []).append(curve)
        if idx % 30 == 0:
            print(f"ranks {idx}/{n_reg}")

    rgb = np.zeros((GH * N_ALL, GW, 3), np.uint8)
    rgb[:, :, 0] = (ranks >> 8).astype(np.uint8)
    rgb[:, :, 1] = (ranks & 255).astype(np.uint8)
    Image.fromarray(rgb, mode="RGB").save("assets/map/spread_ranks.png", optimize=True)
    print("spread ranks written")
    json.dump({"bins": 32, "curves": popcurves}, open("data/geo/spread_popcurve.json", "w"), separators=(",", ":"))
    print("population curves written")


if __name__ == "__main__":
    main()
