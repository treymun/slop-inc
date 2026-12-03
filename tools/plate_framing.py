"""Framing for the country portraits: which part of a country a portrait shows, and where the crop has to sit
so the low oblique camera of tools/render_country_plates.py actually sees it.

Used by tools/build_country_plates.py (3D relief renders), tools/eras/make_era_portraits.py (1919, flat) and
tools/audit_country_plates.py (checks every portrait's framing).

Two problems this fixes:
- Which pixels to frame. The old rule kept every piece of a country within ~one country-width of its main
  landmass and then framed the union of the area and population boxes, so the USA framed Alaska as well (the
  picture sat on Canada, between the two) and Spain or Portugal could pull in their Atlantic islands. Now a
  piece is kept only if it carries enough of the country's people for the room it adds to the frame, and a
  country far wider than the picture (Russia) frames its population mass, letting the empty far end run off.
- Where the camera looks. The render camera looks across the plate from the south at 45 degrees and sees a
  trapezoid in its middle: about 25-75% of the plate's width at the bottom of the picture, 13-87% at the top,
  and nothing of its southern fifth. The old crop centred the country on the plate at 1.5x its size, so wide
  countries ran off both sides and the bottom (Russia, Kazakhstan, Sudan...). fit_crop() solves for the crop
  that puts the framed box inside that trapezoid, with margins, centred in the picture.
"""

import numpy as np

W4, H4 = 4096, 2048
LAT_MAX, LAT_MIN = 82.5, -56.5
KY = (LAT_MAX - LAT_MIN) / H4 * 110.57  # km per map pixel, north-south
Y_MIN_PX = int((LAT_MAX - 88.0) / (LAT_MAX - LAT_MIN) * H4)      # how far past the map a crop may reach (88N)
Y_MAX_PX = int((LAT_MAX + 78.0) / (LAT_MAX - LAT_MIN) * H4)      # (78S)

# Per-region framing tweaks. FRAME_PAD widens the framed box (split groups); FRAME_FOCUS frames only the middle
# share of the people (see frame_box); FRAME_WHOLE: scattered island groups, where every piece is the country
# (the Caribbean, the Pacific islands) and the portrait frames the whole group
FRAME_PAD = {"mys": 1.15}
FRAME_FOCUS = {"rus": (0.08, 0.88)}
FRAME_WHOLE = {"cbn", "pac"}

# --- The render camera (keep in sync with tools/render_country_plates.py) ---
ASPECT = 1024 / 488                 # plate: X in [-ASPECT/2, ASPECT/2], Y in [-0.5, 0.5]; north = +Y (far)
CAM = np.array([0.0, -0.98, 1.04])
TARGET = np.array([0.0, 0.06, 0.0])
TAN_H = 18.0 / 42.0                 # 36 mm sensor (horizontal fit), 42 mm lens
RES_X, RES_Y = 720, 343
TAN_V = TAN_H * RES_Y / RES_X
Z_GROUND = 0.01                     # typical displaced land height
_F = (TARGET - CAM) / np.linalg.norm(TARGET - CAM)
_R = np.array([1.0, 0.0, 0.0])
_U = np.cross(_R, _F)


def project(X, Y, Z=Z_GROUND):
    """Plate point(s) -> screen (sx, sy), both -1..1 across the picture (sy = +1 at the top)."""
    d = np.stack([np.asarray(X, float) - CAM[0], np.asarray(Y, float) - CAM[1], np.broadcast_to(Z, np.shape(X)) - CAM[2]], -1)
    zc = d @ _F
    return (d @ _R) / (zc * TAN_H), (d @ _U) / (zc * TAN_V)


def half_width(Y, Z=Z_GROUND):
    """Half-width of the ground the camera sees at plate row Y (|sx| = 1)."""
    return TAN_H * ((Y - CAM[1]) * _F[1] + (Z - CAM[2]) * _F[2])


def y_at(sy, Z=Z_GROUND):
    """Plate row Y that the screen row sy looks at."""
    lo, hi = -3.0, 3.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if project(0.0, mid, Z)[1] < sy:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# --- Connected pieces of a country ---
def components(mask):
    """4-connected components with horizontal wrap; returns [(ys, xs)]."""
    h, w = mask.shape
    seen = np.zeros_like(mask, bool)
    out = []
    for y0, x0 in np.argwhere(mask):
        if seen[y0, x0]:
            continue
        stack = [(y0, x0)]
        seen[y0, x0] = True
        cy, cx = [], []
        while stack:
            y, x = stack.pop()
            cy.append(y)
            cx.append(x)
            for ny, nx in ((y - 1, x), (y + 1, x), (y, (x - 1) % w), (y, (x + 1) % w)):
                if 0 <= ny < h and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        out.append((np.array(cy), np.array(cx)))
    return out


def circ_mean(xs, w):
    a = xs / w * 2 * np.pi
    return (np.arctan2(np.sin(a).mean(), np.cos(a).mean()) / (2 * np.pi) * w) % w


def wpct(vals, wts, qs):
    o = np.argsort(vals)
    c = np.cumsum(wts[o])
    c /= c[-1]
    return [float(vals[o][min(len(o) - 1, np.searchsorted(c, q))]) for q in qs]


def frame_box(mask, dens, group=False, focus=None, whole=False):
    """The part of a country a portrait should frame, in the pixel grid of `mask` (any scale, equirectangular,
    82.5N..56.5S). `dens` is world_population.png's density channel (0..1) on the same grid. `group`: a region
    made of several countries (tools/merge_countries.py), whose members' islands all count. `focus` (lo, hi):
    frame only the people between those shares west to east (Russia: from St Petersburg to the Yenisei, letting
    the empty far east run off). `whole`: keep every piece (FRAME_WHOLE).
    Returns (x0, x1, y0, y1) with x unwrapped (x0 may be negative or x1 past the width: use modulo) and the kept
    pieces as [(ys, xs)]."""
    h, w = mask.shape
    comps = components(mask)
    if not comps:
        return None
    # People per pixel from world_population.png's R (log10(1 + people per km2) / 4, blended with lit density and
    # smoothed, so empty land keeps a floor): weighting by R itself made empty land count nearly as much as cities
    # (Alaska held 17% of the USA). 10^(6R) rather than the 10^(4R) that undoes the encoding matched known shares
    # best: Russia west of the Urals 77% (real 78%), Alaska 0.9% (0.6%), China west of 100E 6% (6%).
    rows = np.arange(h)
    cosr = np.maximum(np.cos(np.radians(LAT_MAX - (rows + 0.5) / h * (LAT_MAX - LAT_MIN))), 0.05)
    people = (np.power(10.0, 6.0 * np.clip(dens, 0.0, 1.0)) - 1.0) * cosr[:, None]
    pops = np.array([float(people[c[0], c[1]].sum()) + 0.5 * len(c[0]) for c in comps])
    order = np.argsort(-pops)
    main = int(order[0])
    start = (int(round(circ_mean(comps[main][1], w) - w / 2))) % w

    def ux(xs):
        return (xs - start) % w

    def lat_of(y):
        return LAT_MAX - (y + 0.5) / h * (LAT_MAX - LAT_MIN)

    def box_of(cs):
        ys = np.concatenate([c[0] for c in cs])
        xs = ux(np.concatenate([c[1] for c in cs]))
        return float(xs.min()), float(xs.max() + 1), float(ys.min()), float(ys.max() + 1)

    def cos_of(b):
        return max(0.25, np.cos(np.radians(lat_of(0.5 * (b[2] + b[3])))))

    def area(b):
        return max(b[1] - b[0], 2.0) * cos_of(b) * max(b[3] - b[2], 2.0)

    # Grow from the main landmass. A further piece is kept if its share of the people pays for the room it adds
    # to the frame and it lies close by, or if it holds a real share of the people wherever it is. Kyushu,
    # Hokkaido, Sicily, Corsica, Crete, Tasmania, Sumatra and Sulawesi stay; Alaska, Hawaii, the Canaries, the
    # Azores, Svalbard and the Galapagos do not.
    total = float(pops.sum())
    kept = [main]
    box = box_of([comps[main]])
    for ci in order[1:]:
        share = pops[ci] / total
        cb = box_of([comps[ci]])
        nb = (min(box[0], cb[0]), max(box[1], cb[1]), min(box[2], cb[2]), max(box[3], cb[3]))
        growth = area(nb) / area(box)
        gx = max(0.0, cb[0] - box[1], box[0] - cb[1]) * cos_of(box)
        gy = max(0.0, cb[2] - box[3], box[2] - cb[3])
        gap = (gx * gx + gy * gy) ** 0.5 / area(box) ** 0.5
        if whole or share >= 0.10 or (share >= 0.05 * (growth - 1.0) and (gap < 0.25 or share >= 0.04)) or (group and share >= 0.04):
            kept.append(int(ci))
            box = nb
    cs = [comps[i] for i in kept]
    ys = np.concatenate([c[0] for c in cs])
    xs = ux(np.concatenate([c[1] for c in cs]))
    wt = people[ys, (xs + start) % w] + 0.5
    if focus is not None:
        px0, px1 = wpct(xs.astype(float), wt, focus)
        py0, py1 = wpct(ys.astype(float), wt, (0.03, 0.97))
        b = [px0, px1 + 1, py0, py1 + 1]
    else:
        # Union of where the people are and the bulk of the land itself (an empty interior or north still shows)
        px0, px1 = wpct(xs.astype(float), wt, (0.02, 0.98))
        py0, py1 = wpct(ys.astype(float), wt, (0.02, 0.98))
        ax0, ax1 = np.percentile(xs, (3, 97))
        ay0, ay1 = np.percentile(ys, (3, 97))
        b = [min(px0, ax0), max(px1, ax1) + 1, min(py0, ay0), max(py1, ay1) + 1]
    return (b[0] + start, b[1] + start, b[2], b[3]), cs


def fit_crop(box4, side=0.12, bottom=-0.80, top=0.80, aim=-0.06, tol=0.10, min_km=650.0, pad=1.0):
    """Crop window (x0, x1, y0, y1) in 4096 x 2048 map pixels (x unwrapped) for the 3D render, such that the
    framed box (in the same pixels) lands inside what the camera sees: its near corners within (1 - side) of
    the picture's half-width, its near edge above screen row `bottom`, its far edge below `top` and on the plate,
    and the box centred near screen row `aim` where that leaves room. `pad` widens the box (split countries)."""
    bx0, bx1, by0, by1 = box4
    bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
    lat_c = LAT_MAX - bcy / H4 * (LAT_MAX - LAT_MIN)
    kx = 360.0 / W4 * 111.32 * max(0.25, np.cos(np.radians(lat_c)))
    w_km = (bx1 - bx0) * kx * pad
    h_km = (by1 - by0) * KY * pad
    y_lo = y_at(bottom)
    y_hi = min(0.5 - 0.03, y_at(top))

    def place(s):
        """Box rows (yb, yt) on the plate for crop height s km, or None if it can't fit."""
        W, H = w_km / s, h_km / s
        # the near edge is the narrowest: it must sit far enough out for the box's width
        lo, hi = -3.0, 3.0
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            if half_width(mid) * (1.0 - side) < W / 2:
                lo = mid
            else:
                hi = mid
        yb_min = max(y_lo, hi)
        yb_max = y_hi - H
        if yb_min > yb_max:
            return None
        # keep the box centred on screen near `aim`: pushing a wide country far back, where the view is wider,
        # would let it zoom in further but leaves it a strip along the top of the picture
        best, best_e = None, 9.0
        for yb in np.linspace(yb_min, yb_max, 41):
            sb, st = project(0.0, yb)[1], project(0.0, yb + H)[1]
            e = abs(0.5 * (sb + st) - aim)
            if e < best_e:
                best, best_e = yb, e
        if best_e > tol:
            return None
        return best, best + H

    lo, hi = 1.0, 1e5
    for _ in range(60):
        mid = (lo * hi) ** 0.5
        if place(mid) is None:
            lo = mid
        else:
            hi = mid
    s = max(hi, min_km)
    h_px = min(H4 - 2, s / KY)
    w_px = min(W4, s * ASPECT / kx)
    s = h_px * KY
    yb, yt = place(s) or (-0.25, 0.25)
    yc = 0.5 * (yb + yt)                     # box centre on the plate (+ = north of the plate's centre)
    cy = bcy + yc * h_px
    y0 = int(round(cy - h_px / 2))
    # The crop may run past the game map's 82.5N / 56.5S (the high-detail sources cover the globe): clamping it
    # to the map pushed southern countries (Chile, New Zealand) down out of the picture
    y0 = max(Y_MIN_PX, min(Y_MAX_PX - int(h_px), y0))
    x0 = int(round(bcx - w_px / 2))
    return x0, x0 + int(w_px), y0, y0 + int(h_px)


def visibility(crop, xs, ys, wts):
    """Share of the weighted map pixels (full-res x, y) that the render camera sees for this crop, and their
    screen positions (sx, sy) with a visible flag."""
    x0, x1, y0, y1 = crop
    u = ((xs - x0) % W4) / float(x1 - x0)
    v = (ys - y0) / float(y1 - y0)
    on = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)
    sx, sy = project((u - 0.5) * ASPECT, 0.5 - v)
    vis = on & (np.abs(sx) <= 1.0) & (np.abs(sy) <= 1.0)
    return float(wts[vis].sum() / max(wts.sum(), 1e-9)), sx, sy, vis
