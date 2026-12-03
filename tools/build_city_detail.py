"""Builds assets/map/world_detail.png (8192x4096), the close-zoom detail layer for the map shader.

Usage: python tools/build_city_detail.py <nasa_dir> <ne_dir>

  R = night lights at 3 km (NASA Black Marble 2012), moonlit ground and bare land removed
  G = Natural Earth 10m roads and railways, drawn thin (the street-scale transport web)
  B = urban footprint: where lights cluster into a city (used for block patterns when zoomed in)

Same projection as every other map layer: equirectangular, 180W..180E, 82.5N..56.5S.
"""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ne_lines  # noqa: E402

W, H = 8192, 4096
LAT_MAX, LAT_MIN = 82.5, -56.5


def crop_equirect(a):
    h = a.shape[0]
    y0 = int(round((90.0 - LAT_MAX) / 180.0 * h))
    y1 = int(round((90.0 - LAT_MIN) / 180.0 * h))
    return a[y0:y1]


def to_px(pts):
    xs = (pts[:, 0] + 180.0) / 360.0 * W
    ys = (LAT_MAX - pts[:, 1]) / (LAT_MAX - LAT_MIN) * H
    return list(zip(xs.tolist(), ys.tolist()))


def sr(row, default):
    try:
        return float((row.get("scalerank", "") or str(default)).strip("\x00 ") or default)
    except ValueError:
        return float(default)


def main():
    nasa, ne_dir = sys.argv[1], sys.argv[2]
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    Image.MAX_IMAGE_PIXELS = None

    # ---- Lights: brightness above a morphological opening, gated by warmth (moonlit snow is blue-grey)
    rgb = np.asarray(Image.open(os.path.join(nasa, "blackmarble_2012_3km.tif")).convert("RGB"), np.int16)
    rgb = crop_equirect(rgb)
    bright = rgb.mean(axis=2).astype(np.uint8)
    warm = np.clip((rgb[:, :, 0] - rgb[:, :, 2]) * 4, 0, 255).astype(np.uint8)
    del rgb
    b8 = Image.fromarray(bright)
    ground = np.asarray(b8.filter(ImageFilter.MinFilter(11)).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255.0
    src = np.asarray(b8, np.float32) / 255.0
    lit = np.clip((src - ground - 0.04) / 0.50, 0.0, 1.0)
    gate = np.clip((np.asarray(Image.fromarray(warm), np.float32) / 255.0 - 0.08) / 0.25, 0.0, 1.0)
    lit = np.clip(np.power(lit * gate, 0.8) * 1.3, 0.0, 1.0)
    lights = np.asarray(Image.fromarray(lit, mode="F").resize((W, H), Image.Resampling.LANCZOS), np.float32)
    lights = np.clip(lights, 0.0, 1.0)
    print("lights done")

    # ---- Urban footprint: lights that cluster, smoothed into city shapes
    l8 = Image.fromarray((lights * 255).astype(np.uint8))
    cl = np.asarray(l8.filter(ImageFilter.GaussianBlur(6)), np.float32) / 255.0
    urban = np.clip((cl - 0.10) / 0.35, 0.0, 1.0)
    urban = np.asarray(Image.fromarray((urban * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255.0
    print("urban done")

    # ---- Roads and railways (supersampled 2x, then reduced so lines stay sub-pixel thin)
    SS = 2
    img = Image.new("L", (W * SS, H * SS), 0)
    d = ImageDraw.Draw(img)
    for name, wfn in (
        ("ne_10m_roads", lambda r: 0.0 if "Ferry" in r.get("type", "") else max(0.30, min(1.0, 1.15 - (sr(r, 8) - 3.0) * 0.10))),
        ("ne_10m_railroads", lambda r: max(0.25, min(0.75, 0.90 - (sr(r, 8) - 4.0) * 0.08))),
    ):
        shp = ne_lines.read_polylines(os.path.join(ne_dir, name + ".shp"))
        dbf = ne_lines.read_dbf(os.path.join(ne_dir, name + ".dbf"), {"scalerank", "type"})
        for parts, row in zip(shp, dbf):
            wt = wfn(row)
            if wt <= 0 or not parts:
                continue
            val = int(255 * wt)
            for pts in parts:
                if len(pts) < 2:
                    continue
                pp = [(x * SS, y * SS) for x, y in to_px(pts)]
                # split lines that wrap the antimeridian
                seg = [pp[0]]
                for a, b in zip(pp, pp[1:]):
                    if abs(b[0] - a[0]) > W * SS * 0.5:
                        if len(seg) > 1:
                            d.line(seg, fill=val, width=2)
                        seg = [b]
                    else:
                        seg.append(b)
                if len(seg) > 1:
                    d.line(seg, fill=val, width=2)
    roads = np.asarray(img.resize((W, H), Image.Resampling.BOX), np.float32) / 255.0
    roads = np.clip(roads * 1.6, 0.0, 1.0)
    print("roads done")

    # ---- Land: antialiased coastline from the Natural Earth 50m country polygons (4x supersampled)
    import json
    gj = json.load(open("tools/ne_50m_admin_0_countries.geojson", encoding="utf-8"))
    SSL = 4
    land_img = Image.new("L", (W * SSL, H * SSL), 0)
    dl = ImageDraw.Draw(land_img)
    def ring_px(ring):
        r = np.asarray(ring, np.float64)
        xs = (r[:, 0] + 180.0) / 360.0 * W * SSL
        ys = (LAT_MAX - r[:, 1]) / (LAT_MAX - LAT_MIN) * H * SSL
        return list(zip(xs.tolist(), ys.tolist()))
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            dl.polygon(ring_px(poly[0]), fill=255)
            for hole in poly[1:]:
                dl.polygon(ring_px(hole), fill=0)
    land = np.asarray(land_img.resize((W, H), Image.Resampling.BOX), np.uint8)
    del land_img
    print("land done")

    out = np.stack([
        (lights * 255).astype(np.uint8),
        (roads * 255).astype(np.uint8),
        (urban * 255).astype(np.uint8),
        land,
    ], axis=-1)
    Image.fromarray(out, "RGBA").save("assets/map/world_detail.png", optimize=True)
    print("wrote assets/map/world_detail.png", out.shape)


if __name__ == "__main__":
    main()
