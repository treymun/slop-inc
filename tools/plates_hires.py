"""High-detail sources for country portraits.

Instead of cropping the game's 4096x2048 layers, each portrait crop is built from the original data at
the crop's own resolution: NASA Black Marble night lights (3 km), NASA GEBCO relief, Natural Earth
country polygons (crisp borders and coastlines) and Natural Earth roads/rivers drawn per crop.
"""

import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import ne_lines


class HiRes:
    def __init__(self, nasa_dir, ne_dir, geojson_path):
        Image.MAX_IMAGE_PIXELS = None
        # Lights must be brighter than their surroundings (the composite tints bare land brown) AND warm
        # (moonlit snow and cloud are grey-blue). Keep brightness and warmth separately.
        rgb = np.asarray(Image.open(os.path.join(nasa_dir, "blackmarble_2012_3km.tif")).convert("RGB"), np.int16)
        self.bm = (rgb.mean(axis=2)).astype(np.uint8)
        self.warm = np.clip((rgb[:, :, 0] - rgb[:, :, 2]) * 4, 0, 255).astype(np.uint8)
        del rgb
        self.ev = np.asarray(Image.open(os.path.join(nasa_dir, "elev_5400.tif")).convert("L"), np.uint8)
        gj = json.load(open(geojson_path, encoding="utf-8"))
        self.feats = []  # (code, [rings as (n,2) arrays: exterior first, then holes] per polygon, bbox)
        for f in gj["features"]:
            p = f["properties"]
            code = p.get("ADM0_A3") or p.get("ISO_A3")
            g = f["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in polys:
                rings = [np.asarray(r, np.float64) for r in poly]
                ext = rings[0]
                self.feats.append((code, rings, (ext[:, 0].min(), ext[:, 1].min(), ext[:, 0].max(), ext[:, 1].max())))
        self.lines = []
        for name, wfn, width in (
            ("ne_10m_roads", self._road_w, 1),
            ("ne_10m_railroads", self._rail_w, 1),
            ("ne_10m_rivers_lake_centerlines", self._river_w, 2),
        ):
            shp = ne_lines.read_polylines(os.path.join(ne_dir, name + ".shp"))
            dbf = ne_lines.read_dbf(os.path.join(ne_dir, name + ".dbf"), {"scalerank", "type"})
            recs = []
            for parts, row in zip(shp, dbf):
                if not parts:
                    continue
                w = wfn(row)
                if w <= 0:
                    continue
                allp = np.concatenate(parts)
                recs.append((parts, w, (allp[:, 0].min(), allp[:, 1].min(), allp[:, 0].max(), allp[:, 1].max())))
            self.lines.append((name, recs, width))

    @staticmethod
    def _sr(row, default):
        try:
            return float((row.get("scalerank", "") or str(default)).strip("\x00 ") or default)
        except ValueError:
            return float(default)

    def _road_w(self, row):
        if "Ferry" in row.get("type", ""):
            return 0.0
        return max(0.25, min(1.0, 1.15 - (self._sr(row, 8) - 3.0) * 0.11))

    def _rail_w(self, row):
        return max(0.2, min(0.8, 0.95 - (self._sr(row, 8) - 4.0) * 0.09))

    def _river_w(self, row):
        return max(0.25, min(1.0, 1.1 - self._sr(row, 9) * 0.09))

    # ---- sampling a full-globe equirectangular raster (90N..90S) over a lon/lat window
    @staticmethod
    def _globe_crop(arr, lon0, lon1, lat_t, lat_b, w, h, method):
        H, W = arr.shape
        x0 = (lon0 + 180.0) / 360.0 * W
        x1 = (lon1 + 180.0) / 360.0 * W
        y0 = max(0.0, (90.0 - lat_t) / 180.0 * H)
        y1 = min(float(H), (90.0 - lat_b) / 180.0 * H)
        xi0, xi1 = int(math.floor(x0)), int(math.ceil(x1))
        yi0, yi1 = int(math.floor(y0)), int(math.ceil(y1))
        cols = np.arange(xi0, xi1) % W
        sub = arr[yi0:yi1][:, cols].astype(np.float32) / 255.0
        img = Image.fromarray(sub, mode="F")
        # exact sub-pixel window
        box = (x0 - xi0, y0 - yi0, x1 - xi0, y1 - yi0)
        return np.asarray(img.resize((w, h), method, box=box), np.float32), (xi1 - xi0) / max(1.0, x1 - x0) * (x1 - x0) / w

    def lights(self, lon0, lon1, lat_t, lat_b, w, h):
        H, W = self.bm.shape
        px_per_out = (lon1 - lon0) / 360.0 * W / w
        # Work at source resolution (or output, whichever is coarser), remove moonlit ground, then resize
        sw = max(16, int(round((lon1 - lon0) / 360.0 * W)))
        sh = max(8, int(round((lat_t - lat_b) / 180.0 * H)))
        src, _ = self._globe_crop(self.bm, lon0, lon1, lat_t, lat_b, sw, sh, Image.Resampling.BOX)
        wrm, _ = self._globe_crop(self.warm, lon0, lon1, lat_t, lat_b, sw, sh, Image.Resampling.BOX)
        s8 = Image.fromarray(np.clip(src * 255, 0, 255).astype(np.uint8))
        r = 11
        ground = np.asarray(s8.filter(ImageFilter.MinFilter(r)).filter(ImageFilter.MaxFilter(r)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255.0
        lit = np.clip((src - ground - 0.05) / 0.50, 0.0, 1.0)
        gate = np.clip((wrm - 0.10) / 0.25, 0.0, 1.0)
        lit = np.clip(np.power(lit * gate, 0.8) * 1.3, 0.0, 1.0)
        out = np.asarray(Image.fromarray(lit, mode="F").resize((w, h), Image.Resampling.LANCZOS if px_per_out > 1 else Image.Resampling.BICUBIC), np.float32)
        return np.clip(out, 0, 1)

    def elevation(self, lon0, lon1, lat_t, lat_b, w, h):
        e, _ = self._globe_crop(self.ev, lon0, lon1, lat_t, lat_b, w, h, Image.Resampling.BICUBIC)
        return np.clip(e, 0, 1)

    # ---- polygons
    def _to_px(self, ring, lon0, lon1, lat_t, lat_b, w, h, lonc):
        lon = ring[:, 0].copy()
        m = lon.mean()
        if m - lonc > 180.0:
            lon -= 360.0
        elif lonc - m > 180.0:
            lon += 360.0
        xs = (lon - lon0) / (lon1 - lon0) * w
        ys = (lat_t - ring[:, 1]) / (lat_t - lat_b) * h
        return list(zip(xs.tolist(), ys.tolist()))

    def masks(self, code, lon0, lon1, lat_t, lat_b, w, h, ss=3):
        W, H = w * ss, h * ss
        country = Image.new("L", (W, H), 0)
        land = Image.new("L", (W, H), 0)
        dc, dl = ImageDraw.Draw(country), ImageDraw.Draw(land)
        codes = set(code) if isinstance(code, (list, tuple, set)) else {code}
        lonc = 0.5 * (lon0 + lon1)
        for fcode, rings, (bx0, by0, bx1, by1) in self.feats:
            if by1 < lat_b or by0 > lat_t:
                continue
            # longitude overlap, allowing +-360 shifts
            hit = False
            for sh in (-360.0, 0.0, 360.0):
                if bx1 + sh >= lon0 and bx0 + sh <= lon1:
                    hit = True
            if not hit:
                continue
            pts = [self._to_px(r, lon0, lon1, lat_t, lat_b, W, H, lonc) for r in rings]
            dl.polygon(pts[0], fill=255)
            for hole in pts[1:]:
                dl.polygon(hole, fill=0)
            if fcode in codes:
                dc.polygon(pts[0], fill=255)
                for hole in pts[1:]:
                    dc.polygon(hole, fill=0)
        c = np.asarray(country.resize((w, h), Image.Resampling.BOX), np.float32) / 255.0
        l = np.asarray(land.resize((w, h), Image.Resampling.BOX), np.float32) / 255.0
        return c, np.maximum(l, c)

    def line_layer(self, which, lon0, lon1, lat_t, lat_b, w, h, ss=2):
        name, recs, width = [x for x in self.lines if x[0] == which][0]
        W, H = w * ss, h * ss
        img = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(img)
        lonc = 0.5 * (lon0 + lon1)
        for parts, wt, (bx0, by0, bx1, by1) in recs:
            if by1 < lat_b or by0 > lat_t:
                continue
            ok = False
            for sh in (-360.0, 0.0, 360.0):
                if bx1 + sh >= lon0 and bx0 + sh <= lon1:
                    ok = True
            if not ok:
                continue
            val = int(255 * wt)
            for pts in parts:
                if len(pts) < 2:
                    continue
                d.line(self._to_px(pts, lon0, lon1, lat_t, lat_b, W, H, lonc), fill=val, width=width * ss // 2 + 1)
        return np.asarray(img.resize((w, h), Image.Resampling.LANCZOS), np.float32) / 255.0
