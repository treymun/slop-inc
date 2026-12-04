"""Minimal readers for Natural Earth polyline shapefiles (.shp + .dbf) and a rasterizer.

No third-party GIS dependency: polyline shapefiles (shape type 3) and dBase III tables are simple
fixed-layout binary formats. Used by tools/build_spread_layers.py for real roads, railways and rivers.
"""

import struct

import numpy as np
from PIL import Image, ImageDraw


def read_polylines(shp_path, polygons=False):
    """Yield a list of parts (each a list of (lon, lat)) per record, in file order. With polygons=True, reads a
    polygon shapefile instead (same layout: each part is a ring)."""
    with open(shp_path, "rb") as f:
        data = f.read()
    shape_type = struct.unpack("<i", data[32:36])[0]
    if shape_type not in ((5, 15, 25) if polygons else (3, 13, 23)):
        raise ValueError(f"{shp_path}: not a {'polygon' if polygons else 'polyline'} shapefile (type {shape_type})")
    pos = 100
    out = []
    n = len(data)
    while pos + 8 <= n:
        content_len = struct.unpack(">i", data[pos + 4:pos + 8])[0] * 2
        rec = data[pos + 8:pos + 8 + content_len]
        pos += 8 + content_len
        if len(rec) < 4:
            continue
        st = struct.unpack("<i", rec[0:4])[0]
        if st == 0:
            out.append([])
            continue
        num_parts, num_points = struct.unpack("<ii", rec[36:44])
        parts = list(struct.unpack(f"<{num_parts}i", rec[44:44 + 4 * num_parts]))
        pts_off = 44 + 4 * num_parts
        pts = np.frombuffer(rec, dtype="<f8", count=num_points * 2, offset=pts_off).reshape(-1, 2)
        parts.append(num_points)
        out.append([pts[parts[i]:parts[i + 1]] for i in range(num_parts)])
    return out


def read_dbf(dbf_path, fields):
    """Return a list of dicts (only the requested fields) per record."""
    with open(dbf_path, "rb") as f:
        data = f.read()
    n_rec = struct.unpack("<I", data[4:8])[0]
    hdr_len, rec_len = struct.unpack("<HH", data[8:12])
    descs = []
    off = 32
    while data[off] != 0x0D:
        name = data[off:off + 11].split(b"\x00")[0].decode("latin-1").lower()
        flen = data[off + 16]
        descs.append((name, flen))
        off += 32
    rows = []
    for r in range(n_rec):
        base = hdr_len + r * rec_len + 1
        row = {}
        p = base
        for name, flen in descs:
            if name in fields:
                row[name] = data[p:p + flen].decode("latin-1", "replace").strip()
            p += flen
        rows.append(row)
    return rows


def rasterize(lines_with_weight, w, h, lat_max, lat_min, supersample=2, width_px=2):
    """Draw [(parts, weight 0..1)] onto a w x h float image (equirectangular, anti-aliased by supersampling)."""
    W, H = w * supersample, h * supersample
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    span = lat_max - lat_min
    for parts, weight in lines_with_weight:
        val = int(round(255 * max(0.0, min(1.0, weight))))
        if val <= 0:
            continue
        for pts in parts:
            if len(pts) < 2:
                continue
            xs = (pts[:, 0] + 180.0) / 360.0 * W
            ys = (lat_max - pts[:, 1]) / span * H
            # split at the antimeridian so lines don't streak across the map
            seg = [(float(xs[0]), float(ys[0]))]
            for i in range(1, len(xs)):
                if abs(xs[i] - xs[i - 1]) > W * 0.5:
                    if len(seg) > 1:
                        d.line(seg, fill=val, width=width_px * supersample // 2 + 1)
                    seg = []
                seg.append((float(xs[i]), float(ys[i])))
            if len(seg) > 1:
                d.line(seg, fill=val, width=width_px * supersample // 2 + 1)
    small = img.resize((w, h), Image.Resampling.LANCZOS)
    return np.asarray(small, np.float32) / 255.0
