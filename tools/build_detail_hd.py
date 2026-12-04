"""Builds assets/map/world_detail.png at 16384x8192: the close-zoom detail layer for the map shader.
(Replaces the 8192x4096 layer from tools/build_city_detail.py, which used the 3 km 2012 lights.)

Usage: python tools/build_detail_hd.py <bm2016_dir> <ne_dir>

  bm2016_dir: NASA Black Marble 2016 colour tiles at 500 m, BlackMarble_2016_{A,B,C,D}{1,2}.jpg (21600x21600 each,
      public domain), from https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/144000/144898/
  ne_dir: Natural Earth 10m ne_10m_roads, ne_10m_railroads, ne_10m_urban_areas (.shp + .dbf), public domain.

  R = night lights (~2.4 km per texel from the 500 m mosaic), moonlit ground and bare land removed
  G = Natural Earth 10m roads and railways, about one texel wide
  B = urban footprint: Natural Earth urban areas, joined by where lights cluster into a city
  A = land, anti-aliased from the Natural Earth 50m country polygons (the same outlines as the region map)

Same projection as every other map layer: equirectangular, 180W..180E, 82.5N..56.5S. Needs about 6 GB of memory.
"""

import json
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ne_lines  # noqa: E402

W, H = 16384, 8192
LAT_MAX, LAT_MIN = 82.5, -56.5
TILE_PX = 8192           # each 90-degree tile is reduced to this before the mosaic is cropped and resampled


def to_px(pts, ss):
    xs = (pts[:, 0] + 180.0) / 360.0 * W * ss
    ys = (LAT_MAX - pts[:, 1]) / (LAT_MAX - LAT_MIN) * H * ss
    return list(zip(xs.tolist(), ys.tolist()))


def sr(row, default):
    try:
        return float((row.get("scalerank", "") or str(default)).strip("\x00 ") or default)
    except ValueError:
        return float(default)


def mosaic_lights(bm_dir):
    """Brightness and warmth (red minus blue) of the 8 tiles, as two 4*TILE_PX x 2*TILE_PX grey mosaics."""
    bright = Image.new("L", (TILE_PX * 4, TILE_PX * 2), 0)
    warm = Image.new("L", (TILE_PX * 4, TILE_PX * 2), 0)
    for ci, col in enumerate("ABCD"):
        for ri, row in enumerate("12"):
            path = os.path.join(bm_dir, f"BlackMarble_2016_{col}{row}.jpg")
            im = Image.open(path)
            im.draft("RGB", (im.size[0] // 2, im.size[1] // 2))   # JPEG decodes at half size directly
            im = im.convert("RGB")
            r, g, b = im.split()
            del im
            br = Image.merge("RGB", (r, g, b)).convert("L")
            wm = ImageChops.subtract(r, b, scale=0.25)              # (r - b) * 4, clipped
            del r, g, b
            bright.paste(br.resize((TILE_PX, TILE_PX), Image.Resampling.BOX), (ci * TILE_PX, ri * TILE_PX))
            warm.paste(wm.resize((TILE_PX, TILE_PX), Image.Resampling.BOX), (ci * TILE_PX, ri * TILE_PX))
            print("tile", col + row)
    return bright, warm


def crop_resample(img):
    full_h = img.size[1]
    y0 = (90.0 - LAT_MAX) / 180.0 * full_h
    y1 = (90.0 - LAT_MIN) / 180.0 * full_h
    return img.resize((W, H), Image.Resampling.LANCZOS, box=(0.0, y0, float(img.size[0]), y1))


def build_lights(bm_dir):
    bright_m, warm_m = mosaic_lights(bm_dir)
    bright = crop_resample(bright_m)
    warm = crop_resample(warm_m)
    del bright_m, warm_m
    # Ground: a morphological opening (min then max) of a 4x smaller copy, so only broad glow survives;
    # lights are small and sharp and stand above it
    small = bright.resize((W // 4, H // 4), Image.Resampling.BOX)
    ground_s = small.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))
    ground = np.asarray(ground_s.resize((W, H), Image.Resampling.BILINEAR), np.float32) / 255.0
    src = np.asarray(bright, np.float32) / 255.0
    # The ground is capped: a big city is wider than the opening and would otherwise subtract itself into a flat disc
    lit = np.clip((src - np.minimum(ground, 0.12) * 1.05 - 0.035) / 0.80, 0.0, 1.0)
    del ground
    wv = np.asarray(warm, np.float32) / 255.0
    # Lights are warm; moonlit snow and bare ground are blue-grey. The brightest cores pass even when white.
    gate = np.maximum(np.clip((wv - 0.08) / 0.25, 0.0, 1.0), np.clip((src - 0.55) / 0.25, 0.0, 1.0))
    del wv, src
    lit = np.clip(np.power(lit * gate, 0.95), 0.0, 1.0)
    print("lights done")
    return lit


def build_urban(lights, ne_dir):
    l8 = Image.fromarray((lights * 255).astype(np.uint8))
    cl = np.asarray(l8.filter(ImageFilter.GaussianBlur(10)), np.float32) / 255.0
    from_lights = np.clip((cl - 0.10) / 0.35, 0.0, 1.0)
    del cl
    SS = 2
    img = Image.new("L", (W * SS, H * SS), 0)
    d = ImageDraw.Draw(img)
    path = os.path.join(ne_dir, "ne_10m_urban_areas.shp")
    if os.path.exists(path):
        for parts in ne_lines.read_polylines(path, polygons=True):
            for ring in parts:
                if len(ring) >= 3:
                    d.polygon(to_px(ring, SS), fill=255)
    ne_urban = np.asarray(img.resize((W, H), Image.Resampling.BOX), np.float32) / 255.0
    del img
    urban = np.maximum(from_lights, ne_urban * 0.85)
    urban = np.asarray(Image.fromarray((urban * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255.0
    print("urban done")
    return urban


def build_roads(ne_dir):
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
                pp = to_px(pts, SS)
                seg = [pp[0]]
                for a, b in zip(pp, pp[1:]):
                    if abs(b[0] - a[0]) > W * SS * 0.5:   # split lines that wrap the antimeridian
                        if len(seg) > 1:
                            d.line(seg, fill=val, width=2)
                        seg = [b]
                    else:
                        seg.append(b)
                if len(seg) > 1:
                    d.line(seg, fill=val, width=2)
    roads = np.asarray(img.resize((W, H), Image.Resampling.BOX), np.float32) / 255.0
    print("roads done")
    return np.clip(roads * 1.6, 0.0, 1.0)


def build_land():
    gj = json.load(open("tools/ne_50m_admin_0_countries.geojson", encoding="utf-8"))
    SS = 2
    img = Image.new("L", (W * SS, H * SS), 0)
    dl = ImageDraw.Draw(img)
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            dl.polygon(to_px(np.asarray(poly[0], np.float64), SS), fill=255)
            for hole in poly[1:]:
                dl.polygon(to_px(np.asarray(hole, np.float64), SS), fill=0)
    land = np.asarray(img.resize((W, H), Image.Resampling.BOX), np.uint8)
    print("land done")
    return land


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    bm_dir, ne_dir = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    Image.MAX_IMAGE_PIXELS = None
    lights = build_lights(bm_dir)
    urban = build_urban(lights, ne_dir)
    out = np.zeros((H, W, 4), np.uint8)
    out[:, :, 0] = (lights * 255.0 + 0.5).astype(np.uint8)
    del lights
    out[:, :, 2] = (urban * 255.0 + 0.5).astype(np.uint8)
    del urban
    out[:, :, 1] = (build_roads(ne_dir) * 255.0 + 0.5).astype(np.uint8)
    out[:, :, 3] = build_land()
    Image.fromarray(out, "RGBA").save("assets/map/world_detail.png", optimize=True)
    print("wrote assets/map/world_detail.png", out.shape, os.path.getsize("assets/map/world_detail.png") // 1024, "KB")


if __name__ == "__main__":
    main()
