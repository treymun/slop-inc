"""Builds the close-up terrain layers the map shader blends in as you zoom in.

Sources (public domain, not kept in the repo):
  ETOPO_2022_v1_60s_N90W180_surface.tif  NOAA NCEI ETOPO 2022, 60 arc-second (~1.8 km) surface elevation, float32 metres
      https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/60s/60s_surface_elev_gtif/
  ne_10m_rivers_lake_centerlines.shp/.dbf  Natural Earth 10m rivers (naciscdn.org/naturalearth/10m/physical/)

Outputs
  assets/map/world_relief_hd.png  16384x8192 RGB. R = hillshade lit from the upper left, on the same scale as
      world_terrain.png's R (flat ground = 0.63), so the shader can cross-fade between them. G = B = 0: Godot then
      imports it as a one-channel BC4 texture (85 MB of video memory with mipmaps instead of 512 MB).
  assets/map/world_rivers_hd.png  8192x4096 RGB. R = rivers, anti-aliased, brighter = larger river. G = B = 0.
  assets/map/world_bathy.png      8192x4096 RGB. R = sea depth on a log scale (0 = coast, 1 = 8 km), G = sea-floor
      hillshade (flat = 0.63, land = 0.63), B = 0: imported as two-channel BC5.

Same equirectangular crop as every other map layer: longitude -180..180, latitude 82.5..-56.5.

Run from the repo root:  python tools/build_terrain_hd.py <etopo_tif> <ne_dir> [only=bathy]
Needs numpy, Pillow and rasterio.
"""

from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import ne_lines  # noqa: E402

Image.MAX_IMAGE_PIXELS = None

LAT_MAX, LAT_MIN = 82.5, -56.5
RW, RH = 16384, 8192   # relief
VW, VH = 8192, 4096    # rivers
# Hillshade height scale in "texels per metre" (the old 4096-wide layer used 60 / 6400 per texel; this one has 4x the
# texels). Heights first go through a gentle curve, so low hills and river valleys read as clearly as on a relief
# print instead of vanishing next to the Alps; the 30 m offset keeps flat deltas and coasts from turning noisy.
Z_PER_M = 60.0 / 6400.0 / 4.0 * 2.6
CURVE = 0.55
LIGHT = np.array([-0.55, -0.55, 0.63], np.float32)


def read_elevation(path: str) -> np.ndarray:
    import rasterio
    from rasterio.windows import Window
    with rasterio.open(path) as r:
        per_deg = r.width / 360.0
        top = r.transform.f
        y0 = int(round((top - LAT_MAX) * per_deg))
        y1 = int(round((top - LAT_MIN) * per_deg))
        e = r.read(1, window=Window(0, y0, r.width, y1 - y0)).astype(np.float32)
    print("elevation", e.shape, float(e.min()), float(e.max()))
    return e


def build_relief(e: np.ndarray) -> np.ndarray:
    # The sea is drawn by the shader from its own layers: only land needs relief, so the sea floor is flattened
    e = np.maximum(e, 0.0)
    h = 6400.0 * np.power((e + 30.0) / 6400.0, CURVE) - 6400.0 * (30.0 / 6400.0) ** CURVE
    del e
    er = np.asarray(Image.fromarray(h.astype(np.float32), "F").resize((RW, RH), Image.Resampling.LANCZOS), np.float32)
    er = np.maximum(er, 0.0) * Z_PER_M
    out = np.zeros((RH, RW), np.uint8)
    strip = 1024
    for y0 in range(0, RH, strip):
        a = max(0, y0 - 1)
        b = min(RH, y0 + strip + 1)
        blk = er[a:b]
        gy, gx = np.gradient(blk)
        # x wraps around the antimeridian
        gx[:, 0] = (blk[:, 1] - blk[:, -1]) * 0.5
        gx[:, -1] = (blk[:, 0] - blk[:, -2]) * 0.5
        inv = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
        shade = np.clip((-gx * LIGHT[0] - gy * LIGHT[1] + LIGHT[2]) * inv, 0.0, 1.0)
        out[y0:y0 + strip] = np.clip(shade[y0 - a:y0 - a + min(strip, RH - y0)] * 255.0 + 0.5, 0, 255).astype(np.uint8)
    return out


BW, BH = 8192, 4096    # bathymetry


def build_bathy(e: np.ndarray) -> np.ndarray:
    """Sea depth and a sea-floor hillshade: shelves, ridges, trenches and seamounts for the ocean shader."""
    d = np.maximum(-e, 0.0)
    d = np.asarray(Image.fromarray(d.astype(np.float32), "F").resize((BW, BH), Image.Resampling.LANCZOS), np.float32)
    d = np.maximum(d, 0.0)
    depth = np.log1p(d / 40.0) / np.log1p(8000.0 / 40.0)
    # Shade a curved depth so the continental slope, mid-ocean ridges and trenches all read without the abyssal
    # plains going noisy. Texels per metre scaled like the land relief (this layer is half as wide).
    h = -6400.0 * np.power(d / 6400.0 + 1e-6, 0.6) * (60.0 / 6400.0 / 2.0 * 1.6)
    gy, gx = np.gradient(h)
    gx[:, 0] = (h[:, 1] - h[:, -1]) * 0.5
    gx[:, -1] = (h[:, 0] - h[:, -2]) * 0.5
    inv = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
    shade = np.clip((-gx * LIGHT[0] - gy * LIGHT[1] + LIGHT[2]) * inv, 0.0, 1.0)
    out = np.zeros((BH, BW, 3), np.uint8)
    out[:, :, 0] = np.clip(depth * 255.0 + 0.5, 0, 255).astype(np.uint8)
    out[:, :, 1] = np.clip(shade * 255.0 + 0.5, 0, 255).astype(np.uint8)
    print("bathy depth mean", float(depth[d > 0].mean()), "shade std", float(shade[d > 0].std()))
    return out


def build_rivers(ne_dir: str) -> np.ndarray:
    rl = ne_lines.read_polylines(os.path.join(ne_dir, "ne_10m_rivers_lake_centerlines.shp"))
    rr = ne_lines.read_dbf(os.path.join(ne_dir, "ne_10m_rivers_lake_centerlines.dbf"), {"scalerank"})
    items = []
    for parts, row in zip(rl, rr):
        try:
            sr = float(row.get("scalerank", "9").strip("\x00") or 9)
        except ValueError:
            sr = 9.0
        items.append((parts, max(0.2, min(1.0, 1.1 - sr * 0.09))))
    riv = ne_lines.rasterize(items, VW, VH, LAT_MAX, LAT_MIN, supersample=4, width_px=2)
    print("rivers rasterized:", len(items))
    return np.clip(riv * 255.0 + 0.5, 0, 255).astype(np.uint8)


def save_r(path: str, r: np.ndarray) -> None:
    rgb = np.zeros(r.shape + (3,), np.uint8)
    rgb[:, :, 0] = r
    Image.fromarray(rgb, "RGB").save(path, optimize=True)
    print("wrote", path, os.path.getsize(path) // 1024, "KB")


def main() -> None:
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    etopo, ne_dir = sys.argv[1], sys.argv[2]
    only = sys.argv[3].split("=", 1)[1] if len(sys.argv) > 3 and sys.argv[3].startswith("only=") else ""
    e = read_elevation(etopo)
    b = build_bathy(e)
    Image.fromarray(b, "RGB").save("assets/map/world_bathy.png", optimize=True)
    print("wrote assets/map/world_bathy.png", os.path.getsize("assets/map/world_bathy.png") // 1024, "KB")
    del b
    if only == "bathy":
        return
    relief = build_relief(e)
    land = relief != int(LIGHT[2] * 255.0 + 0.5)
    print("relief land median", float(np.median(relief[land])) / 255.0, "std", float(relief[land].std()) / 255.0)
    save_r("assets/map/world_relief_hd.png", relief)
    del relief
    save_r("assets/map/world_rivers_hd.png", build_rivers(ne_dir))


if __name__ == "__main__":
    main()
