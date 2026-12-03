"""Audit the framing of every country portrait, as the render camera sees it.

Usage: python tools/audit_country_plates.py [--era era_1919] [--json out.json] [ids ...]

Today's portraits (3D relief renders): the crop the previous framing rule made (reproduced here) and the crop
tools/plate_framing.py makes now are both projected through the camera of tools/render_country_plates.py, and
for each the script reports how much of the country's people (vis_pop) and of the land it frames (vis_land)
end up in the picture, how much of the picture the country fills (fill), and where its people sit on screen.
1919 portraits (flat, tools/eras/make_era_portraits.py): the same figures for the old and new frame.
A portrait is flagged when people or land run out of the picture, outlying pieces (Alaska) take a good share of
it, the land sits well off-centre, or the country is a speck in it.
"""

import importlib.util
import io
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plate_framing as pf  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OLD_FRAME_PAD = {"mys": 2.2}


def old_crop_3d(rid4, dens4, idx, rid, cid):
    """The crop tools/build_country_plates.py made before the framing fix (kept for the audit)."""
    W1 = rid4.shape[1]
    comps = pf.components(rid4 == idx + 1)
    H1 = rid4.shape[0]
    if not comps:
        fy, fx = np.nonzero(rid == idx + 1)
        if len(fy) == 0:
            return None
        comps = [(np.clip(fy // 4, 0, H1 - 1), np.clip(fx // 4, 0, W1 - 1))]
    pops = [float(dens4[c[0], c[1]].sum()) + 0.01 * len(c[0]) for c in comps]
    mi = int(np.argmax(pops))
    my, mx = comps[mi]
    ky_, kx_ = [my], [mx]
    mcx = pf.circ_mean(mx, W1)
    mcy = float(my.mean())
    d = ((mx - mcx + W1 / 2) % W1) - W1 / 2
    span = max(np.ptp(my), float(d.max() - d.min()), 8)
    for ci, (cy_, cx_) in enumerate(comps):
        if ci == mi:
            continue
        dx = abs(((pf.circ_mean(cx_, W1) - mcx + W1 / 2) % W1) - W1 / 2)
        dy = abs(float(cy_.mean()) - mcy)
        if pops[ci] >= 0.25 * pops[mi] or max(dx, dy) < span * 0.9 + 18:
            ky_.append(cy_)
            kx_.append(cx_)
    ys = np.concatenate(ky_)
    xs = np.concatenate(kx_)
    start = int(round(mcx - W1 / 2)) % W1
    xr = (xs - start) % W1
    wpop = dens4[ys, xs] + 0.02
    px0, px1 = pf.wpct(xr.astype(float), wpop, (0.02, 0.98))
    ax0, ax1 = np.percentile(xr, (3, 97))
    py0, py1 = pf.wpct(ys.astype(float), wpop, (0.02, 0.98))
    ay0, ay1 = np.percentile(ys, (3, 97))
    bx0, bx1 = (min(px0, ax0) + start) * 4, (max(px1, ax1) + 1 + start) * 4
    by0, by1 = min(py0, ay0) * 4, (max(py1, ay1) + 1) * 4
    cy = 0.5 * (by0 + by1)
    lat_c = pf.LAT_MAX - cy / pf.H4 * (pf.LAT_MAX - pf.LAT_MIN)
    kx = 360.0 / pf.W4 * 111.32 * max(0.25, np.cos(np.radians(lat_c)))
    w_km = (bx1 - bx0) * kx
    h_km = (by1 - by0) * pf.KY
    pad = OLD_FRAME_PAD.get(cid, 1.5)
    h_km = max(h_km * pad, w_km * pad / pf.ASPECT, 650.0)
    w_km = h_km * pf.ASPECT
    h_px = int(min(pf.H4 - 2, h_km / pf.KY))
    w_px = int(min(pf.W4, w_km / kx))
    cxp = int(round(0.5 * (bx0 + bx1))) % pf.W4
    y0 = int(round(cy - h_px / 2))
    y0 = max(0, min(pf.H4 - h_px, y0))
    x0 = cxp - w_px // 2
    return x0, x0 + w_px, y0, y0 + h_px


def screen_stats(crop, xs, ys, dens, lat):
    """vis_pop, fill, screen positions and screen area of each pixel for a 3D-render crop (full-res pixel lists)."""
    cosw = np.cos(np.radians(lat))
    pop_w = (np.power(10.0, 6.0 * dens) - 1.0 + 0.5) * cosw   # people, as plate_framing.frame_box counts them
    vp, sx, sy, vis = pf.visibility(crop, xs.astype(float), ys.astype(float), pop_w)
    # screen area of each map pixel: project its neighbours
    _, sx1, sy1, _ = pf.visibility(crop, xs + 1.0, ys.astype(float), pop_w)
    _, sx2, sy2, _ = pf.visibility(crop, xs.astype(float), ys + 1.0, pop_w)
    ax, ay = (sx1 - sx) * pf.RES_X / 2, (sy1 - sy) * pf.RES_Y / 2
    bx, by = (sx2 - sx) * pf.RES_X / 2, (sy2 - sy) * pf.RES_Y / 2
    area = np.abs(ax * by - ay * bx)
    fill = float(area[vis].sum() / (pf.RES_X * pf.RES_Y))
    return vp, fill, sx, sy, area, vis


def audit_3d(only):
    regions = json.load(io.open(os.path.join(ROOT, "data/geo/world_regions.json"), encoding="utf-8"))["regions"]
    rid = np.asarray(Image.open(os.path.join(ROOT, "assets/map/world_region_id.png")).convert("RGB"), np.uint8)[:, :, 0].astype(np.int32)
    dens = np.asarray(Image.open(os.path.join(ROOT, "assets/map/world_population.png")).convert("RGBA"), np.float32)[..., 0] / 255.0
    rid4, dens4 = rid[::4, ::4], dens[::4, ::4]
    rows = []
    for idx, reg in enumerate(regions):
        cid = reg["id"]
        if only and cid not in only:
            continue
        ys, xs = np.nonzero(rid == idx + 1)
        if len(ys) == 0:
            continue
        lat = pf.LAT_MAX - (ys + 0.5) / pf.H4 * (pf.LAT_MAX - pf.LAT_MIN)
        dv = dens[ys, xs]
        oc = old_crop_3d(rid4, dens4, idx, rid, cid)
        group = bool(reg.get("member_codes"))
        focus = pf.FRAME_FOCUS.get(cid)
        fb = pf.frame_box(rid4 == idx + 1, dens4, group=group, focus=focus, whole=cid in pf.FRAME_WHOLE) if (rid4 == idx + 1).any() else None
        if fb is None:
            fy4 = np.clip(ys // 4, 0, rid4.shape[0] - 1)
            fx4 = np.clip(xs // 4, 0, rid4.shape[1] - 1)
            m = np.zeros_like(rid4, bool)
            m[fy4, fx4] = True
            fb = pf.frame_box(m, dens4, group=group, focus=focus, whole=cid in pf.FRAME_WHOLE)
        (bx0, bx1, by0, by1), kept = fb
        nc = pf.fit_crop((bx0 * 4, bx1 * 4, by0 * 4, by1 * 4), pad=pf.FRAME_PAD.get(cid, 1.0))
        # the land the new rule frames: every full-res pixel except those of pieces it leaves out (Alaska, the
        # Canaries...); coastal pixels whose quarter-res cell belongs to no piece count as framed land
        drop = np.zeros_like(rid4, bool)
        kept_ids = {(int(c[0][0]), int(c[1][0])) for c in kept}
        for c in pf.components(rid4 == idx + 1):
            if (int(c[0][0]), int(c[1][0])) not in kept_ids:
                drop[c[0], c[1]] = True
        core = ~drop[np.clip(ys // 4, 0, rid4.shape[0] - 1), np.clip(xs // 4, 0, rid4.shape[1] - 1)]
        out = {"id": cid}
        for tag, crop in (("old", oc), ("new", nc)):
            vp, fill, sx, sy, area, vis = screen_stats(crop, xs, ys, dv, lat)
            # where the framed land sits in the picture (its visible part, by screen area)
            cwt = area * vis * core
            if cwt.sum() > 0:
                cx, cyy = float((sx * cwt).sum() / cwt.sum()), float((sy * cwt).sum() / cwt.sum())
            else:
                cx = cyy = float("nan")
            land_w = np.cos(np.radians(lat)) * core
            vl = float((land_w * vis).sum() / max(land_w.sum(), 1e-9))
            # how much of what shows of the country is outlying pieces the frame should not be built around
            cw = np.cos(np.radians(lat)) * vis
            far = float((cw * ~core).sum() / max(cw.sum(), 1e-9))
            out[tag] = {"crop": [int(v) for v in crop], "vis_pop": round(vp, 3), "vis_land": round(vl, 3),
                        "fill": round(fill, 3), "far": round(far, 3), "centre": [round(cx, 2), round(cyy, 2)],
                        "focus": bool(focus) and tag == "new"}
        rows.append(out)
    return rows


def _era_portraits():
    spec = importlib.util.spec_from_file_location("make_era_portraits", os.path.join(ROOT, "tools/eras/make_era_portraits.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def old_window_flat(rid, k, out_w, out_h):
    """The window tools/eras/make_era_portraits.py used before the framing fix (kept for the audit): the
    1.5..98.5 percentile box of every pixel of the region, so far islands and outliers counted."""
    H, W = rid.shape
    ys, xs = np.nonzero(rid == k)
    shift = 0
    if xs.max() - xs.min() > W * 0.6:
        shift = W // 2
        xs = (xs + shift) % W
    x0, x1 = np.percentile(xs, 1.5), np.percentile(xs, 98.5)
    y0, y1 = np.percentile(ys, 1.5), np.percentile(ys, 98.5)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    lat = pf.LAT_MAX - cy / H * (pf.LAT_MAX - pf.LAT_MIN)
    cosl = max(0.25, math.cos(math.radians(lat)))
    w = max(x1 - x0, 6) * 1.45
    h = max(y1 - y0, 6) * 1.55
    if w * cosl / h > out_w / out_h:
        h = w * cosl / (out_w / out_h)
    else:
        w = h * (out_w / out_h) / cosl
    if w < 150:
        h *= 150 / w
        w = 150
    return int(round(cx - w / 2)) + shift, int(round(cy - h / 2)), int(round(w)), int(round(h))


def flat_stats(win, xs, ys, W, out_w, out_h, tilt, pop_w):
    """vis_pop, fill, screen positions, screen area and visibility of map pixels in a flat (tilted) portrait."""
    bx0, by0, bw, bh = win
    u = ((xs + 0.5 - bx0) % W) / bw
    t = (ys + 0.5 - by0) / bh
    sq = 1.0 - 2.0 * tilt * t             # the picture's row t shows this share of the window's width
    s = (u - tilt * t) / sq
    vis = (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1)
    area = (out_w / bw) * (out_h / bh) / sq
    vp = float((pop_w * vis).sum() / max(pop_w.sum(), 1e-9))
    fill = float(area[vis].sum() / (out_w * out_h))
    return vp, fill, 2.0 * s - 1.0, 1.0 - 2.0 * t, area, vis


def audit_flat(era, only):
    """The same figures for an era's flat portraits (tools/eras/make_era_portraits.py), old window and new."""
    mep = _era_portraits()
    regions = json.load(io.open(os.path.join(ROOT, "data/geo", era, "world_regions.json"), encoding="utf-8"))["regions"]
    rid = np.asarray(Image.open(os.path.join(ROOT, "assets/map", era, "world_region_id.png")).convert("RGB"), np.uint8)[:, :, 0].astype(np.int32)
    dens = np.asarray(Image.open(os.path.join(ROOT, "assets/map/world_population.png")).convert("RGBA"), np.float32)[..., 0] / 255.0
    H, W = rid.shape
    rid4, dens4 = rid[::4, ::4], dens[::4, ::4]
    rows = []
    for reg in regions:
        cid = reg["id"]
        if only and cid not in only:
            continue
        k = reg["index"] + 1
        ys, xs = np.nonzero(rid == k)
        if len(ys) == 0:
            continue
        lat = pf.LAT_MAX - (ys + 0.5) / H * (pf.LAT_MAX - pf.LAT_MIN)
        cosw = np.cos(np.radians(lat))
        pop_w = (np.power(10.0, 6.0 * dens[ys, xs]) - 1.0 + 0.5) * cosw
        m4 = rid4 == k
        if not m4.any():
            m4 = np.zeros_like(rid4, bool)
            m4[np.clip(ys // 4, 0, rid4.shape[0] - 1), np.clip(xs // 4, 0, rid4.shape[1] - 1)] = True
        focus = None   # the flat portraits frame wide countries whole (see make_era_portraits.portrait_window)
        _, kept = pf.frame_box(m4, dens4, whole=cid in pf.FRAME_WHOLE)
        drop = np.zeros_like(rid4, bool)
        kept_ids = {(int(c[0][0]), int(c[1][0])) for c in kept}
        for c in pf.components(m4):
            if (int(c[0][0]), int(c[1][0])) not in kept_ids:
                drop[c[0], c[1]] = True
        core = ~drop[np.clip(ys // 4, 0, rid4.shape[0] - 1), np.clip(xs // 4, 0, rid4.shape[1] - 1)]
        out = {"id": cid}
        wins = (("old", old_window_flat(rid, k, mep.OUT_W, mep.OUT_H)),
                ("new", mep.portrait_window(rid, rid4, dens4, k, cid)))
        for tag, win in wins:
            vp, fill, sx, sy, area, vis = flat_stats(win, xs, ys, W, mep.OUT_W, mep.OUT_H, mep.TILT, pop_w)
            cwt = area * vis * core
            if cwt.sum() > 0:
                cx, cyy = float((sx * cwt).sum() / cwt.sum()), float((sy * cwt).sum() / cwt.sum())
            else:
                cx = cyy = float("nan")
            land_w = cosw * core
            vl = float((land_w * vis).sum() / max(land_w.sum(), 1e-9))
            cw = cosw * vis
            far = float((cw * ~core).sum() / max(cw.sum(), 1e-9))
            out[tag] = {"crop": [int(v) for v in win], "vis_pop": round(vp, 3), "vis_land": round(vl, 3),
                        "fill": round(fill, 3), "far": round(far, 3), "centre": [round(cx, 2), round(cyy, 2)],
                        "focus": bool(focus) and tag == "new"}
        rows.append(out)
    return rows


def flag(r):
    why = []
    if r["vis_pop"] < 0.90:
        why.append("people cut %.0f%%" % (100 * (1 - r["vis_pop"])))
    if r["vis_land"] < 0.88 and not r.get("focus"):
        why.append("land cut %.0f%%" % (100 * (1 - r["vis_land"])))
    if r["fill"] < 0.035:
        why.append("speck %.1f%%" % (100 * r["fill"]))
    if r["far"] > 0.12:
        why.append("outlying %.0f%%" % (100 * r["far"]))
    if not math.isnan(r["centre"][0]) and (abs(r["centre"][0]) > 0.25 or not -0.55 < r["centre"][1] < 0.40):
        why.append("off-centre %+.2f,%+.2f" % tuple(r["centre"]))
    return why


def main():
    args = sys.argv[1:]
    out_json = None
    if "--json" in args:
        i = args.index("--json")
        out_json = args[i + 1]
        args = args[:i] + args[i + 2:]
    era = None
    if "--era" in args:
        i = args.index("--era")
        era = args[i + 1]
        args = args[:i] + args[i + 2:]
    rows = audit_flat(era, set(args)) if era else audit_3d(set(args))
    bad = []
    for r in rows:
        wo, wn = flag(r["old"]), flag(r["new"])
        if wo:
            bad.append(r["id"])
        print("%-4s old pop %.2f land %.2f fill %.3f c %+.2f,%+.2f %-40s | new pop %.2f land %.2f fill %.3f c %+.2f,%+.2f %s" % (
            r["id"], r["old"]["vis_pop"], r["old"]["vis_land"], r["old"]["fill"], r["old"]["centre"][0], r["old"]["centre"][1],
            ", ".join(wo)[:40], r["new"]["vis_pop"], r["new"]["vis_land"], r["new"]["fill"], r["new"]["centre"][0],
            r["new"]["centre"][1], ", ".join(wn)))
    print("flagged (old framing): %d: %s" % (len(bad), " ".join(bad)))
    if out_json:
        json.dump({"rows": rows, "flagged_old": bad}, open(out_json, "w"), indent=1)


if __name__ == "__main__":
    main()
