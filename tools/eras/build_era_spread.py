"""Spread grid, arrival-rank atlas and population curves for an era's own map (e.g. the 1919 countries).

Usage:  python tools/eras/build_era_spread.py era_1919
Reads data/geo/<era>/world_regions.json and assets/map/<era>/world_hit_id.png, plus the shared
population/roads layer (assets/map/world_population.png) and rivers (world_terrain.png); writes
assets/map/<era>/spread_id.png, spread_ranks.png and data/geo/<era>/spread_popcurve.json.
The rank section is copied from tools/build_spread_layers.py (keep the two in step).
"""
import heapq
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from build_spread_layers import W4, H4, W2, H2, GW, GH, LAT_MAX, LAT_MIN, N_LAYERS, N_BORDER, N_ALL, fbm, rng  # noqa: E402,F401


def main():
    era = sys.argv[1]
    Image.MAX_IMAGE_PIXELS = None
    os.chdir(os.path.join(os.path.dirname(__file__), "..", ".."))
    MAPD = os.path.join("assets/map", era)
    GEOD = os.path.join("data/geo", era)
    regions = json.load(open(os.path.join(GEOD, "world_regions.json"), encoding="utf-8"))["regions"]
    n_reg = len(regions)
    # Density and roads from the shared population layer (R = log10 density 0..1, B = roads)
    pop = np.asarray(Image.open("assets/map/world_population.png").convert("RGBA"), np.float32) / 255.0
    dens_norm = np.asarray(Image.fromarray(pop[:, :, 0], mode="F").resize((W2, H2), Image.Resampling.BOX), np.float32)
    roads = pop[:, :, 2]

    # ---------------- Spread grid + precomputed geodesic ranks ----------------
    hit = np.asarray(Image.open(os.path.join(MAPD, "world_hit_id.png")).convert("RGB"), np.uint8)[:, :, 0].astype(np.int32)
    hh, hw = hit.shape
    gid = np.zeros((GH, GW), np.int32)
    for ox, oy in [(0.5, 0.5), (0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)]:
        xs = np.clip(((np.arange(GW) + ox) / GW * hw).astype(np.int32), 0, hw - 1)
        ys = np.clip(((np.arange(GH) + oy) / GH * hh).astype(np.int32), 0, hh - 1)
        samp = hit[np.ix_(ys, xs)]
        samp[(samp > n_reg)] = 0
        fill = (gid == 0) & (samp > 0)
        gid[fill] = samp[fill]
    Image.fromarray(gid.astype(np.uint8), mode="L").save(os.path.join(MAPD, "spread_id.png"), optimize=True)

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
    Image.fromarray(rgb, mode="RGB").save(os.path.join(MAPD, "spread_ranks.png"), optimize=True)
    print("spread ranks written")
    json.dump({"bins": 32, "curves": popcurves}, open(os.path.join(GEOD, "spread_popcurve.json"), "w"), separators=(",", ":"))
    print("population curves written")



if __name__ == "__main__":
    main()
