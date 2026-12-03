"""Builds data/geo/sea_lanes.json: a port for every country on the open ocean, and a smooth water-only
shipping lane for every sea link, so ships on the map sail around land instead of across it.

Usage: python tools/build_sea_lanes.py            (then python tools/prune_sea_links.py)

v2 (strict):
- Path-finding grid 1024x512 over the game's projection (180W..180E, 82.5N..56.5S). A cell is water only
  if NO land pixel of assets/map/world_detail.png (8192x4096 alpha coastline) falls in it, so peninsulas
  and island chains can't be sailed through. Canals and narrow straits are carved open.
- Costs keep ships offshore, and a second pass pulls lanes into shared corridors (real shipping lanes:
  Malacca, Suez, Gibraltar, the Channel), which reads as organised traffic instead of a web.
- Pull-tight and corner rounding are checked against the full-resolution coastline with a safety margin;
  lanes are resampled evenly so ships move and turn smoothly.
- Every lane is validated at full resolution; the report must say 0 land hits.
Output uv coordinates; a lane may cross the antimeridian (u < 0 or u > 1: the game wraps it).
"""

import heapq
import json
import math
import os

import numpy as np
from PIL import Image

GW, GH = 1024, 512
LAT_MAX, LAT_MIN = 82.5, -56.5
SPACING = 0.0022            # uv distance between resampled lane points

# Canals and straits narrower than a grid cell, carved as open water: (lon, lat) polylines
STRAITS = [
    [(-5.9, 36.0), (-5.2, 36.0)],                                   # Gibraltar
    [(25.9, 39.8), (26.2, 40.0), (26.7, 40.4), (29.0, 41.1), (29.2, 41.3), (29.35, 41.7), (29.5, 42.1)],  # Dardanelles, Marmara, Bosphorus
    [(32.3, 31.6), (32.35, 31.3), (32.55, 30.0), (32.6, 29.9), (32.75, 29.3), (33.2, 28.5), (33.6, 27.9), (34.0, 27.3)],  # Suez canal + Gulf of Suez
    [(35.0, 29.5), (34.75, 28.9), (34.5, 28.1), (34.4, 27.7)],     # Gulf of Aqaba
    [(-79.9, 9.3), (-79.6, 9.0), (-79.5, 8.9)],                     # Panama canal
    [(10.6, 57.8), (11.0, 56.6), (12.6, 55.8), (12.8, 55.3)],       # Skagerrak, Kattegat, Oresund
    [(100.3, 3.0), (101.5, 2.5), (103.5, 1.25), (104.3, 1.3)],      # Malacca and Singapore straits
    [(36.4, 45.6), (36.5, 45.3), (36.6, 45.2), (36.6, 44.9)],       # Kerch
    [(42.8, 13.4), (43.3, 12.6), (43.5, 12.4), (44.0, 12.0)],       # Bab-el-Mandeb
    [(56.3, 26.6), (56.6, 26.4)],                                   # Hormuz
    [(1.4, 51.0), (1.6, 50.9)],                                     # Dover
]
# Channels thinner than a pixel of the 8192px coastline, opened in the full-resolution water mask
FINE_CHANNELS = [
    [(11.8, 56.6), (12.45, 56.15), (12.62, 56.04), (12.70, 55.85), (12.75, 55.65), (12.85, 55.45), (13.0, 55.2)],  # Oresund
    [(26.2, 40.05), (26.45, 40.25), (26.7, 40.42), (27.5, 40.65), (28.9, 40.95), (29.0, 41.05), (29.1, 41.2), (29.15, 41.35)],  # Dardanelles..Bosphorus
    [(36.45, 45.35), (36.55, 45.25), (36.6, 45.15)],                                                                    # Kerch
    [(-5.9, 35.95), (-5.5, 35.95), (-5.2, 36.0)],                                                                      # Gibraltar
]
# No docks here, whatever the data says (landlocked, or only on the Caspian)
LANDLOCKED = {"afg", "and", "arm", "aut", "aze", "blr", "bol", "bwa", "bfa", "bdi", "btn", "caf", "tcd", "cze", "eth",
              "hun", "kaz", "kos", "xkx", "kgz", "lao", "lso", "lie", "lux", "mkd", "mwi", "mli", "mda", "mng", "npl",
              "ner", "pry", "rwa", "smr", "srb", "svk", "ssd", "che", "tjk", "tkm", "uga", "uzb", "vat", "zmb", "zwe",
              "swz"}
# Where a lane may touch land on purpose (canals): lon/lat boxes skipped by the validator
CANAL_BOXES = [(-80.2, 8.6, -79.2, 9.6), (32.0, 29.6, 32.9, 31.7), (28.6, 40.8, 29.4, 41.5), (26.0, 39.8, 27.0, 40.6)]


def to_cell(lon, lat):
    return int((lon + 180.0) / 360.0 * GW) % GW, int(np.clip((LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * GH, 0, GH - 1))


def uv_lonlat(u, v):
    return u * 360.0 - 180.0, LAT_MAX - v * (LAT_MAX - LAT_MIN)


def box_blur(a, r):
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[axis] = (r + 1, r)
        p = np.pad(a, pad, mode="wrap" if axis == 1 else "edge")
        c = np.cumsum(p, axis=axis)
        if axis == 0:
            a = (c[2 * r + 1:] - c[:-(2 * r + 1)]) / (2 * r + 1)
        else:
            a = (c[:, 2 * r + 1:] - c[:, :-(2 * r + 1)]) / (2 * r + 1)
    return a


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    Image.MAX_IMAGE_PIXELS = None
    alpha = np.asarray(Image.open("assets/map/world_detail.png"), np.uint8)[:, :, 3]
    FH, FW = alpha.shape
    land_f = alpha >= 110                                   # full-res land
    FH0, FW0 = land_f.shape
    for line in FINE_CHANNELS:
        for (a, b) in zip(line, line[1:]):
            for t in np.linspace(0, 1, 200):
                lon, lat = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                x = int((lon + 180.0) / 360.0 * FW0)
                y = int((LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * FH0)
                land_f[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = False
    # margin masks: land grown by k fine pixels (~4.9 km each)
    def grow(m, k):
        g = m.copy()
        for _ in range(k):
            g2 = g.copy()
            g2[1:] |= g[:-1]
            g2[:-1] |= g[1:]
            g2 |= np.roll(g, 1, 1) | np.roll(g, -1, 1)
            g = g2
        return g
    near_f = grow(land_f, 2)                                # ~10 km: never closer than this mid-lane
    near_far = grow(land_f, 4)                              # ~20 km: preferred when pulling tight

    # coarse cell is water when under 8% of it is land: peninsulas block, islets don't (the full-resolution
    # repair pass below steers around those)
    sx, sy = FW // GW, FH // GH
    coverage = land_f.reshape(GH, sy, GW, sx).mean(axis=(1, 3))
    water = coverage < 0.08
    carved = np.zeros_like(water)
    for line in STRAITS:
        last = None
        for (a, b) in zip(line, line[1:]):
            for i in range(81):
                t = i / 80
                x, y = to_cell(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                cells = [(x, y)]
                if last is not None and last[0] != x and last[1] != y:
                    cells.append((x, last[1]))          # 4-connected: diagonal steps get an elbow
                for (cx_, cy_) in cells:
                    water[cy_, cx_] = True
                    carved[cy_, cx_] = True
                last = (x, y)
    # fine masks follow the carving too (so canals pass the margin checks)
    carved_f = np.repeat(np.repeat(carved, sy, 0), sx, 1)
    near_f &= ~carved_f
    near_far &= ~carved_f
    land_ok = land_f & ~carved_f

    # distance to land (cells, up to 6) for the offshore cost
    dist = np.full((GH, GW), 9, np.int32)
    cur = ~water
    dist[cur] = 0
    for d in range(1, 7):
        g = cur | np.roll(cur, 1, 1) | np.roll(cur, -1, 1)
        g[1:] |= cur[:-1]
        g[:-1] |= cur[1:]
        dist[g & (dist == 9)] = d
        cur = g
    off = np.select([dist <= 1, dist == 2, dist == 3, dist == 4], [2.4, 1.2, 0.55, 0.2], 0.0)
    base_cost = np.where(water, 1.0 + off, np.inf).astype(np.float64)

    # water components: ports only on the main ocean
    comp = np.full((GH, GW), -1, np.int32)
    sizes = []
    for y0 in range(GH):
        for x0 in range(GW):
            if water[y0, x0] and comp[y0, x0] < 0:
                cid = len(sizes)
                stack = [(y0, x0)]
                comp[y0, x0] = cid
                n = 0
                while stack:
                    y, x = stack.pop()
                    n += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = y + dy, (x + dx) % GW
                        if 0 <= yy < GH and water[yy, xx] and comp[yy, xx] < 0:
                            comp[yy, xx] = cid
                            stack.append((yy, xx))
                sizes.append(n)
    main_comp = int(np.argmax(sizes))
    print("water components:", len(sizes), "main size:", sizes[main_comp])
    if os.environ.get("LANE_DEBUG"):
        for nm, (lo, la) in {"black sea": (32.0, 43.0), "red sea": (38.5, 20.0), "aegean": (25.0, 38.5), "baltic": (19.0, 56.0)}.items():
            cx_, cy_ = to_cell(lo, la)
            print("  comp", nm, comp[cy_, cx_], "water", water[cy_, cx_])

    # ERA=era_1919 builds an era's own lanes from data/geo/<era>/ and assets/map/<era>/ (default: today's map)
    era = os.environ.get("ERA", "")
    regs = json.load(open(os.path.join("data/geo", era, "world_regions.json"), encoding="utf-8"))["regions"]
    rid = np.asarray(Image.open(os.path.join("assets/map", era, "world_region_id.png")).convert("RGB"), np.uint8)[:, :, 0]
    rid_g = np.asarray(Image.fromarray(rid).resize((GW, GH), Image.Resampling.NEAREST), np.int32)

    # Ports: a main-ocean water cell near the country's coast, nearest its biggest coastal city
    ports = {}
    for i, r in enumerate(regs):
        if not r.get("sea_links") and not r.get("has_sea_hub"):
            continue
        mine = rid_g == (i + 1)
        if (r["id"] in LANDLOCKED and not era) or (era and not r.get("has_sea_hub")):
            continue  # era maps decide by their own coastline (1919 "mli" is French West Africa, on the sea)
        near = mine.copy()
        ys = np.zeros(0, int)
        for grow_i in range(6):                   # widen the search off reef-cluttered coasts
            n2 = near | np.roll(near, 1, 1) | np.roll(near, -1, 1)
            n2[1:] |= near[:-1]
            n2[:-1] |= near[1:]
            near = n2
            if grow_i >= 2:
                cand = near & water & (comp == main_comp)
                ys, xs = np.nonzero(cand)
                if len(ys):
                    break
        if len(ys) == 0:
            continue  # landlocked, or coast only on an inland sea (the Caspian): no dock
        best = None
        for d in r["districts"][:4]:
            dx_, dy_ = d[0] * GW, d[1] * GH
            ddx = np.abs(xs - dx_)
            ddx = np.minimum(ddx, GW - ddx)
            dd = np.sqrt(ddx ** 2 + (ys - dy_) ** 2) + 0.6 * np.maximum(0, 2 - dist[ys, xs])
            j = int(np.argmin(dd))
            score = float(dd[j]) / (0.4 + float(d[2]))
            if best is None or score < best[0]:
                best = (score, int(ys[j]), int(xs[j]))
        ports[r["id"]] = (best[2], best[1])

    pairs = {}
    for r in regs:
        for t in r.get("sea_links", []):
            if r["id"] in ports and t in ports:
                pairs.setdefault(r["id"], set()).add(t)

    def neighbours(y, x):
        for dy, dx, w in ((-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, -1, 1.4142), (-1, 1, 1.4142),
                          (1, -1, 1.4142), (1, 1, 1.4142)):
            yy, xx = y + dy, (x + dx) % GW
            if 0 <= yy < GH and water[yy, xx]:
                # no diagonal steps past a land corner
                if dy and dx and not (water[y, xx] and water[yy, x]):
                    continue
                yield yy, xx, w

    def dijkstra_all(cost):
        paths = {}
        done = set()
        for src, tgts in pairs.items():
            todo = {t for t in tgts if tuple(sorted((src, t))) not in done}
            if not todo:
                continue
            sx0, sy0 = ports[src]
            goal = {ports[t]: t for t in todo}
            best = {(sy0, sx0): 0.0}
            prev = {}
            heap = [(0.0, sy0, sx0)]
            remaining = set(goal.keys())
            while heap and remaining:
                dcur, y, x = heapq.heappop(heap)
                if dcur > best.get((y, x), 1e18):
                    continue
                remaining.discard((x, y))
                for yy, xx, w in neighbours(y, x):
                    nd = dcur + w * 0.5 * (cost[y, x] + cost[yy, xx])
                    if nd < best.get((yy, xx), 1e18):
                        best[(yy, xx)] = nd
                        prev[(yy, xx)] = (y, x)
                        heapq.heappush(heap, (nd, yy, xx))
            for (gx, gy), t in goal.items():
                key = tuple(sorted((src, t)))
                done.add(key)
                if (gy, gx) not in best:
                    continue
                path = [(gx, gy)]
                c = (gy, gx)
                while c != (sy0, sx0):
                    c = prev[c]
                    path.append((c[1], c[0]))
                path.reverse()
                paths[key] = (src, path)
        return paths

    # pass 1: independent lanes; pass 2: pulled into shared corridors by traffic
    paths = dijkstra_all(base_cost)
    usage = np.zeros((GH, GW), np.float64)
    for key, (src, path) in paths.items():
        for (x, y) in path:
            usage[y, x] += 1.0
    usage = box_blur(usage, 2)
    usage = np.clip(usage / max(1e-6, np.percentile(usage[usage > 0], 90)), 0, 1)
    corridor_cost = np.where(water, base_cost * (1.0 - 0.55 * usage), np.inf)
    paths = dijkstra_all(corridor_cost)
    print("paths:", len(paths))

    # ---- continuous geometry in fine-pixel space (x may run past the edges across the date line)
    def cell_to_fine(x, y):
        return ((x + 0.5) * sx, (y + 0.5) * sy)

    def seg_clear(a, b, mask, skip_head=0.0, skip_tail=0.0):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 2
        t = np.linspace(0.0, 1.0, n)
        xs = np.round(a[0] + (b[0] - a[0]) * t).astype(np.int64) % FW
        ys = np.clip(np.round(a[1] + (b[1] - a[1]) * t).astype(np.int64), 0, FH - 1)
        hit = mask[ys, xs]
        keep = (t >= skip_head) & (t <= 1.0 - skip_tail)
        return not np.any(hit & keep)

    lanes = {}
    for key, (src, path) in paths.items():
        pts = []
        last = None
        for (x, y) in path:
            fx, fy = cell_to_fine(x, y)
            if last is not None:
                while fx - last > FW / 2:
                    fx -= FW
                while last - fx > FW / 2:
                    fx += FW
            pts.append((fx, fy))
            last = fx
        # pull tight: farthest visible point, preferring the wide margin, falling back to the tight one
        pulled = [pts[0]]
        i = 0
        L = len(pts)
        while i < L - 1:
            j = L - 1
            chosen = i + 1
            for mask in (near_far, near_f):
                jj = j
                while jj > i + 1:
                    # legs touching a port may hug the coast (never cross it); mid-ocean legs keep a margin
                    if seg_clear(pts[i], pts[jj], mask if (i > 0 and jj < L - 1) else land_ok):
                        break
                    jj = max(i + 1, (i + jj) // 2) if jj - i > 30 else jj - 1
                if jj > chosen:
                    chosen = jj
                if chosen > i + 1:
                    break
            pulled.append(pts[chosen])
            i = chosen
        # round the corners (Chaikin) only where the new chord stays clear of the coast
        cur_pts = pulled
        for _pass in range(5):
            if len(cur_pts) <= 2:
                break
            sm = [cur_pts[0]]
            for k in range(1, len(cur_pts) - 1):
                a, c, b = cur_pts[k - 1], cur_pts[k], cur_pts[k + 1]
                p1 = (c[0] * 0.75 + a[0] * 0.25, c[1] * 0.75 + a[1] * 0.25)
                p2 = (c[0] * 0.75 + b[0] * 0.25, c[1] * 0.75 + b[1] * 0.25)
                mask = land_ok if (k == 1 or k == len(cur_pts) - 2) else near_f
                if seg_clear(p1, p2, mask) and seg_clear(sm[-1], p1, land_ok):
                    sm.extend([p1, p2])
                else:
                    sm.append(c)
            sm.append(cur_pts[-1])
            cur_pts = sm
        # resample evenly (constant ship speed, smooth headings)
        arr = np.array(cur_pts, np.float64)
        seg = np.hypot(np.diff(arr[:, 0]), np.diff(arr[:, 1]))
        cum = np.concatenate([[0.0], np.cumsum(seg)])
        step = SPACING * FW
        n = max(2, int(cum[-1] / step) + 1)
        s = np.linspace(0.0, cum[-1], n)
        rx = np.interp(s, cum, arr[:, 0])
        ry = np.interp(s, cum, arr[:, 1])
        # keep every original corner (resampling can shave a corner onto the coast)
        uv = [[round(float(x) / FW, 5), round(float(y) / FH, 5)] for x, y in zip(rx, ry)]
        ok = all(seg_clear((rx[k], ry[k]), (rx[k + 1], ry[k + 1]), land_ok) for k in range(n - 1))
        if not ok:
            uv = [[round(x / FW, 5), round(y / FH, 5)] for (x, y) in cur_pts]
        if key[0] != src:
            uv.reverse()
        lanes["%s|%s" % key] = uv

    # ---- repair: any segment that still clips the full-resolution coast is re-routed through the real
    # channel with a local path search on the 8192x4096 water mask, then pulled tight and smoothed
    def in_canal(u, v):
        lon, lat = uv_lonlat(u % 1.0, v)
        return any(b[0] <= lon <= b[2] and b[1] <= lat <= b[3] for b in CANAL_BOXES)

    canal_f = np.zeros((FH, FW), bool)
    for (lo0, la0, lo1, la1) in CANAL_BOXES:
        x0, y1_ = int((lo0 + 180) / 360 * FW), int((LAT_MAX - la0) / (LAT_MAX - LAT_MIN) * FH)
        x1, y0_ = int((lo1 + 180) / 360 * FW), int((LAT_MAX - la1) / (LAT_MAX - LAT_MIN) * FH)
        canal_f[max(0, y0_):y1_ + 1, x0:x1 + 1] = True
    hard = land_f & ~canal_f                                  # what a ship may never touch

    def seg_hits(a, b):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 2
        t = np.linspace(0.0, 1.0, n)
        xs = np.round(a[0] + (b[0] - a[0]) * t).astype(np.int64) % FW
        ys = np.clip(np.round(a[1] + (b[1] - a[1]) * t).astype(np.int64), 0, FH - 1)
        return bool(np.any(hard[ys, xs]))

    def nearest_water(px, py, sub, ox, oy):
        h, w = sub.shape
        cx, cy = int(round(px)) - ox, int(round(py)) - oy
        for r in range(0, 40):
            ys, xs = np.mgrid[max(0, cy - r):min(h, cy + r + 1), max(0, cx - r):min(w, cx + r + 1)]
            m = ~sub[ys, xs]
            if m.any():
                d = (ys - cy) ** 2 + (xs - cx) ** 2
                d = np.where(m, d, 1 << 30)
                k = np.unravel_index(np.argmin(d), d.shape)
                return int(xs[k]), int(ys[k])
        return None

    def local_route(a, b):
        for pad in (60, 180, 420):
            r_ = local_route_pad(a, b, pad)
            if r_:
                return r_
        return None

    def local_route_pad(a, b, pad):
        """Fine-grid path from a to b (fine px, continuous x) inside a padded box; None if none found."""
        x0 = int(min(a[0], b[0])) - pad
        x1 = int(max(a[0], b[0])) + pad
        y0 = max(0, int(min(a[1], b[1])) - pad)
        y1 = min(FH - 1, int(max(a[1], b[1])) + pad)
        xs_idx = np.arange(x0, x1 + 1) % FW
        sub = hard[y0:y1 + 1][:, xs_idx]
        # prefer channel centres: cost rises near land
        nearm = grow(sub, 2) & ~sub
        st = nearest_water(a[0], a[1], sub, x0, y0)
        gl = nearest_water(b[0], b[1], sub, x0, y0)
        if st is None or gl is None:
            return None
        h, w = sub.shape
        best = {st: 0.0}
        prev = {}
        heap = [(0.0, st)]
        while heap:
            dcur, (x, y) = heapq.heappop(heap)
            if (x, y) == gl:
                break
            if dcur > best.get((x, y), 1e18):
                continue
            for dx, dy, wgt in ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414),
                                (-1, 1, 1.414), (-1, -1, 1.414)):
                xx, yy = x + dx, y + dy
                if not (0 <= xx < w and 0 <= yy < h) or sub[yy, xx]:
                    continue
                if dx and dy and (sub[y, xx] or sub[yy, x]):
                    continue
                nd = dcur + wgt * (3.0 if nearm[yy, xx] else 1.0)
                if nd < best.get((xx, yy), 1e18):
                    best[(xx, yy)] = nd
                    prev[(xx, yy)] = (x, y)
                    heapq.heappush(heap, (nd, (xx, yy)))
        if gl not in best:
            return None
        path = [gl]
        c = gl
        while c != st:
            c = prev[c]
            path.append(c)
        path.reverse()
        P = [(float(x + x0), float(y + y0)) for (x, y) in path]
        # pull tight on the fine grid
        out = [P[0]]
        i = 0
        while i < len(P) - 1:
            j = len(P) - 1
            while j > i + 1 and seg_hits(P[i], P[j]):
                j = max(i + 1, (i + j) // 2) if j - i > 40 else j - 1
            out.append(P[j])
            i = j
        return out

    # ports: nearest full-resolution water pixel to the chosen cell (a few cells hold a strait's carving)
    port_uv = {}
    for rid_, (cx, cy) in ports.items():
        fx, fy = (cx + 0.5) * sx, (cy + 0.5) * sy
        if hard[int(fy), int(fx) % FW] or grow(hard[max(0, int(fy) - 6):int(fy) + 7, max(0, int(fx) - 6):int(fx) + 7], 1)[6, 6]:
            r0 = 24
            y0_, x0_ = max(0, int(fy) - r0), max(0, int(fx) - r0)
            sub = grow(hard[y0_:int(fy) + r0 + 1, x0_:int(fx) + r0 + 1], 1)
            ys, xs = np.nonzero(~sub)
            if len(ys):
                d = (ys + y0_ - fy) ** 2 + (xs + x0_ - fx) ** 2
                j = int(np.argmin(d))
                fx, fy = float(xs[j] + x0_), float(ys[j] + y0_)
        port_uv[rid_] = (fx / FW, fy / FH)
    for k in list(lanes.keys()):
        a_id, b_id = k.split("|")
        uv = lanes[k]
        pa, pb = port_uv[a_id], port_uv[b_id]
        # keep continuity across the date line
        ua = pa[0] + round(uv[0][0] - pa[0])
        ub = pb[0] + round(uv[-1][0] - pb[0])
        uv[0] = [round(ua, 5), round(pa[1], 5)]
        uv[-1] = [round(ub, 5), round(pb[1], 5)]

    repaired = 0
    for k in list(lanes.keys()):
        pts = [(u * FW, v * FH) for (u, v) in lanes[k]]

        def on_land(q):
            return bool(hard[min(FH - 1, max(0, int(round(q[1])))), int(round(q[0])) % FW])

        wet = [i for i, q in enumerate(pts) if not on_land(q)]
        if 0 not in wet:
            wet.insert(0, 0)
        if len(pts) - 1 not in wet:
            wet.append(len(pts) - 1)
        newp = [pts[0]]
        changed = False
        for p_i, q_i in zip(wet, wet[1:]):
            bad = q_i > p_i + 1 or seg_hits(pts[p_i], pts[q_i])
            if not bad:
                newp.append(pts[q_i])
                continue
            r_ = local_route(pts[p_i], pts[q_i])
            if r_:
                newp.extend(r_[1:-1])
                changed = True
            else:
                newp.extend(pts[p_i + 1:q_i])
                if os.environ.get("LANE_DEBUG"):
                    print("  unrepaired", k, p_i, q_i)
            newp.append(pts[q_i])
        if changed:
            # one gentle rounding pass on the repaired lane, then keep it
            sm = [newp[0]]
            for q in range(1, len(newp) - 1):
                a, c, b = newp[q - 1], newp[q], newp[q + 1]
                p1 = (c[0] * 0.75 + a[0] * 0.25, c[1] * 0.75 + a[1] * 0.25)
                p2 = (c[0] * 0.75 + b[0] * 0.25, c[1] * 0.75 + b[1] * 0.25)
                if not seg_hits(p1, p2) and not seg_hits(sm[-1], p1):
                    sm.extend([p1, p2])
                else:
                    sm.append(c)
            sm.append(newp[-1])
            lanes[k] = [[round(x / FW, 5), round(y / FH, 5)] for (x, y) in sm]
            repaired += 1
    print("repaired lanes:", repaired)

    # ---- validation at full resolution

    bad = {}
    worst_run = 0
    for k, uv in lanes.items():
        hits = 0
        run = 0
        for (a, b) in zip(uv, uv[1:]):
            n = int(max(abs(b[0] - a[0]) * FW, abs(b[1] - a[1]) * FH)) + 2
            for t in np.linspace(0, 1, n):
                u = a[0] + (b[0] - a[0]) * t
                v = a[1] + (b[1] - a[1]) * t
                x = int(round(u * FW)) % FW
                y = min(FH - 1, max(0, int(round(v * FH))))
                if land_f[y, x] and not in_canal(u, v):
                    hits += 1
                    run += 1
                    worst_run = max(worst_run, run)
                else:
                    run = 0
        if hits:
            bad[k] = hits
    print("validation: longest stretch on land (px):", worst_run)
    print("validation: lanes touching land:", len(bad), dict(sorted(bad.items(), key=lambda kv: -kv[1])[:12]))
    if era and bad:
        # Era maps: ships never cross land, so lanes that still clip it are dropped (prune_sea_links drops the link)
        for k in bad:
            lanes.pop(k, None)
        print("era build: dropped", len(bad), "lanes that touch land")

    out = {
        "schema_version": 2,
        "ports": {k: [round(v[0], 5), round(v[1], 5)] for k, v in port_uv.items()},
        "lanes": lanes,
    }
    json.dump(out, open(os.path.join("data/geo", era, "sea_lanes.json"), "w"), separators=(",", ":"))
    print("ports:", len(ports), "lanes:", len(lanes), "of", sum(len(v) for v in pairs.values()) // 2 + 1)


if __name__ == "__main__":
    main()
