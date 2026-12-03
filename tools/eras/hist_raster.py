"""Rasterise a historical-basemaps GeoJSON (e.g. world_1920.geojson) onto the game's map grid.

rasterize(geojson_path, w, h) -> (labels int32 [h, w], names list): label k+1 = feature k, 0 = none.
Projection: equirectangular, lon -180..180 -> x 0..w, lat 82.5 .. -56.5 -> y 0..h (the game's map).
Polygons crossing the antimeridian are drawn shifted by +-360 as well. Holes are cut out.
"""
import json

import numpy as np
from PIL import Image, ImageDraw

LAT_MAX, LAT_MIN = 82.5, -56.5


def _to_px(ring, w, h, shift):
    return [((lon + shift + 180.0) / 360.0 * w, (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * h) for lon, lat in ring]


def rasterize(path, w, h):
    doc = json.load(open(path, encoding="utf-8"))
    feats = doc["features"]
    img = Image.new("I", (w, h), 0)
    dr = ImageDraw.Draw(img)
    names = []
    # Big features first, small ones last, so enclaves and islands drawn on top of a neighbour win
    order = []
    for i, f in enumerate(feats):
        g = f.get("geometry") or {}
        polys = g.get("coordinates", []) if g.get("type") == "MultiPolygon" else ([g.get("coordinates", [])] if g.get("type") == "Polygon" else [])
        area = 0.0
        for poly in polys:
            if poly:
                xs = np.array([p[0] for p in poly[0]]); ys = np.array([p[1] for p in poly[0]])
                area += abs(np.dot(xs, np.roll(ys, 1)) - np.dot(ys, np.roll(xs, 1))) * 0.5
        order.append((area, i, polys))
        names.append((f.get("properties") or {}).get("NAME"))
    order.sort(key=lambda t: -t[0])
    for area, i, polys in order:
        for poly in polys:
            if not poly or len(poly[0]) < 3:
                continue
            lons = [p[0] for p in poly[0]]
            shifts = [0.0]
            if max(lons) > 180.0:
                shifts.append(-360.0)
            if min(lons) < -180.0:
                shifts.append(360.0)
            if max(lons) - min(lons) > 300.0:
                continue  # degenerate wrap polygon; its parts are usually duplicated elsewhere
            for sh in shifts:
                dr.polygon(_to_px(poly[0], w, h, sh), fill=i + 1)
                for hole in poly[1:]:
                    if len(hole) >= 3:
                        dr.polygon(_to_px(hole, w, h, sh), fill=0)
    return np.asarray(img, np.int32), names
