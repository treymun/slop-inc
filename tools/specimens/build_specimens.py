"""Build and render the Slop Inc pathogen specimens and result art procedurally (no downloaded assets).

Run from the repo root:
    blender -b -P tools/specimens/build_specimens.py -- <name|all> [more names] [--preview] [--samples N] [--noblend]
        [--look "AgX - High Contrast"] [--exposure 0.4] [--suffix _test]
Names: virus bacteria fungus parasite prion revenant result_victory result_defeat
Writes 8-bit renders to art_src/specimens/renders/<name>.png (previews: <name>_preview.png, half size, 48 samples)
and the scene to art_src/specimens/blend/<name>.blend. Then run:
    python tools/specimens/finish_specimens.py            (black floor, grain, edge fade -> assets/art)
    python tools/specimens/finish_specimens.py --sheet    (contact sheet incl. simulated additive stage)
Shared look: Cycles (OptiX), 384 samples + OIDN, AgX High Contrast +0.4 EV, 100 mm lens, f/0.3-0.75 macro depth of
field, one small hard rim light behind/above-left plus a weak opposite kick and a camera-invisible ambient fill.
Whole set renders in well under a minute on an RTX 5070 Ti laptop GPU.
"""

import math
import os
import random
import sys
import zlib

import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS
NOBLEND = "--noblend" in ARGS
SAMPLES = None
if "--samples" in ARGS:
    SAMPLES = int(ARGS[ARGS.index("--samples") + 1])
LOOK = "AgX - High Contrast"       # shared tone curve for every image
EXPOSURE = 0.4                     # shared exposure offset (stops)
SUFFIX = ""
if "--look" in ARGS:
    LOOK = ARGS[ARGS.index("--look") + 1]
if "--exposure" in ARGS:
    EXPOSURE = float(ARGS[ARGS.index("--exposure") + 1])
if "--suffix" in ARGS:
    SUFFIX = ARGS[ARGS.index("--suffix") + 1]
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "art_src", "specimens")

ACCENT = {
    "virus": "#ff3b5c",
    "bacteria": "#ff9e2c",
    "fungus": "#39d98a",
    "parasite": "#c46cf0",
    "prion": "#8fa8ff",
    "revenant": "#a8d84a",
    "result_victory": "#ffb340",
    "result_defeat": "#59ccf2",
}
SIZES = {"result_victory": (512, 360), "result_defeat": (512, 360)}

# ================================================================================================= VIRUS
# Icosahedral, non-enveloped capsid (adenovirus-like): faceted shell of hexon capsomeres, a penton at each of the
# 12 vertices carrying a long flexible fibre with a knob. Neighbouring virions out of focus behind.

ICO_V = None
ICO_F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
         (8, 6, 7), (9, 8, 1)]


def ico_verts():
    t = (1 + 5 ** 0.5) / 2
    vs = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
          (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    return [Vector(v).normalized() for v in vs]


def capsid(mb_shell, mb_core, mb_fib, M, R, freq, rng, fibres=True, fibre_len=0.95, fibre_r=0.02, puff=0.05):
    V = [M.to_3x3() @ (v * R) for v in ico_verts()]
    O = M.translation.copy()
    pts = {}
    for (a, b, c) in ICO_F:
        A, B, C = V[a], V[b], V[c]
        fn = (B - A).cross(C - A).normalized()
        if fn.dot(A) < 0:
            fn = -fn
        for i in range(freq + 1):
            for j in range(freq + 1 - i):
                k = freq - i - j
                p = (A * i + B * j + C * k) / freq
                key = tuple(round(x, 4) for x in p)
                kind = "penton" if max(i, j, k) == freq else "hexon"
                if key in pts:
                    pts[key][1] += fn
                else:
                    pts[key] = [p, fn.copy(), kind]
    edge = (V[0] - V[11]).length
    s = edge / freq
    c = 0.5 * s * 1.12
    h = 0.42 * c

    def hexr(a, z, lobes=True):
        # hexagonal outline with rounded corners; the crown carries the three lobes of the hexon trimer
        q = (a % (math.pi / 3)) - math.pi / 6
        hx = math.cos(math.pi / 6) / math.cos(q)
        r = 0.75 * hx + 0.25 - 1.0
        if lobes and z > 0.55 * h:
            r += 0.10 * math.cos(3 * a) * min(1.0, (z - 0.55 * h) / (0.4 * h))
        return r

    for key, (p, nsum, kind) in pts.items():
        n = nsum.normalized()
        if kind == "penton":
            n = p.normalized()
        # facets bulge very slightly so the shell is not a hard-edged polyhedron
        pr = p + p.normalized() * (R - p.length) * puff * 4.0
        jit = rng.uniform(0.9, 1.1)
        if kind == "hexon":
            prof = [(-0.5 * h, 0), (-0.5 * h, 0.86 * c), (0.3 * h, 0.9 * c), (0.75 * h * jit, 0.82 * c),
                    (0.97 * h * jit, 0.6 * c), (1.0 * h * jit, 0.3 * c), (0.82 * h * jit, 0.1 * c),
                    (0.78 * h * jit, 0)]
            mb_shell.lathe(prof, 18, Matrix.Translation(O) @ L.frame_z(n, pr, rng.uniform(-0.12, 0.12)),
                           wobble=hexr)
        else:
            cp = 0.86 * c
            hp = 1.15 * h
            prof = [(-0.4 * hp, 0), (-0.4 * hp, 0.8 * cp), (0.3 * hp, 0.95 * cp), (0.75 * hp, 0.8 * cp),
                    (1.0 * hp, 0.45 * cp), (1.05 * hp, 0)]
            mb_shell.lathe(prof, 5, Matrix.Translation(O) @ L.frame_z(n, pr, 0.0))
            if fibres:
                base = O + pr + n * hp * 0.95
                ln = R * fibre_len * rng.uniform(0.85, 1.1)
                d0 = (n + L.rand_unit(rng) * 0.18).normalized()
                path = L.smooth_path(base, d0, ln, 14, wander=0.22, rng=rng)
                # a small kink a third of the way out, as real fibres have
                kidx = 5
                kick = L.rand_unit(rng) * ln * 0.05
                path = [q + (kick * min(1.0, max(0.0, (i - kidx) / 3.0)) if i > kidx else Vector()) for i, q in
                        enumerate(path)]
                rad = [fibre_r * R * (1.15 - 0.3 * i / len(path)) for i in range(len(path))]
                mb_fib.sweep(path, rad, segs=7)
                tip = path[-1]
                td = (path[-1] - path[-2]).normalized()
                kr = 0.055 * R
                # trimeric knob: three fused lobes
                perp = L.any_perp(td)
                for q in range(3):
                    off = Matrix.Rotation(2 * math.pi * q / 3, 3, td) @ perp * kr * 0.55
                    mb_fib.sphere(tip + td * kr * 0.6 + off, kr * 0.72, segs=10, rings=7)
    core = []
    for v in V:
        core.append(O + v * 0.985)
    mb_core._add([tuple(v) for v in core], ICO_F)


def build_virus(rng):
    acc = ACCENT["virus"]
    shell_m = L.specimen_material("capsid", L.hex_lin(acc, desat=0.12, value=0.82), sss=0.55,
                                  sss_radius=(1.0, 0.3, 0.28), sss_scale=0.05, rough=0.58, sheen=0.4,
                                  sheen_tint=(1.0, 0.85, 0.85), bump=0.18, bump_scale=55.0, var=0.22,
                                  var_scale=3.0)
    core_m = L.specimen_material("core", L.hex_lin(acc, desat=0.3, value=0.28), sss=0.2, rough=0.7, bump=0.0,
                                 sheen=0.0, var=0.1)
    fib_m = L.specimen_material("fibre", L.hex_lin(acc, desat=0.2, value=0.9), sss=0.6, sss_radius=(1, 0.4, 0.35),
                                sss_scale=0.03, rough=0.55, sheen=0.5, bump=0.1, bump_scale=80.0, var=0.15)
    R = 1.0
    placements = [
        # (centre, radius, rotation seed, fibres)
        ((0.0, 0.0, 0.0), 1.0, 1),
        ((-3.6, 10.0, 2.1), 0.95, 2),
        ((3.9, 15.0, -2.6), 0.9, 3),
    ]
    for idx, (c, rs, sd) in enumerate(placements):
        r2 = random.Random(100 + sd)
        rot = Matrix.Rotation(r2.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(r2.uniform(0, 6.28), 4, "X")
        M = Matrix.Translation(Vector(c)) @ rot
        shell, core, fib = L.MB(), L.MB(), L.MB()
        capsid(shell, core, fib, M, R * rs, 6, r2)
        shell.build("capsid_%d" % idx, shell_m, subsurf=1 if idx == 0 else 0)
        core.build("core_%d" % idx, core_m, smooth=False)
        fib.build("fibres_%d" % idx, fib_m, subsurf=0)
    rig = L.Rig((0, 0, 0), (0.05, -1.0, 0.12), 12.2, lens=100, fstop=0.28, focus=12.2 - 0.6)
    standard_lights(rig, 4.0, acc, rim=2600.0)
    return {}


def standard_lights(rig, scale, acc, rim=2600.0, kick=0.15, fill=0.05, rim_color=(1.0, 0.94, 0.88), size_frac=0.10,
                    side=-1.0):
    """The shared rig: one small hard light behind/above-left (rim + grazing key), a weak opposite kick tinted
    toward the accent, and an ambient fill that never reaches the camera directly."""
    k = (scale / 4.0) ** 2
    rig.rim_key(scale, rim * k, color=rim_color, size_frac=size_frac, side=side, height=0.9, back=1.2)
    a = L.hex_lin(acc, desat=0.35)
    tint = tuple(0.55 + 0.45 * x / max(a) for x in a)
    rig.area("Kick", (-side * 1.25 * scale, -0.25 * scale, 0.7 * scale), rim * kick * k, 0.12 * scale, tint)
    L.world_fill(tuple(0.4 + 0.6 * x / max(a) for x in a), fill)


# ================================================================================================= BACTERIA
# A clump of rod-shaped bacilli (several mid-division), furred with pili, a few long helical flagella.


def seg_dist(p1, q1, p2, q2):
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1.dot(d1), d2.dot(d2), d2.dot(r)
    c = d1.dot(r)
    b = d1.dot(d2)
    den = a * e - b * b
    s = max(0.0, min(1.0, (b * f - c * e) / den)) if den > 1e-9 else 0.0
    t = (b * s + f) / e if e > 1e-9 else 0.0
    if t < 0:
        t = 0.0
        s = max(0.0, min(1.0, -c / a))
    elif t > 1:
        t = 1.0
        s = max(0.0, min(1.0, (b - c) / a))
    return ((p1 + d1 * s) - (p2 + d2 * t)).length


def rod_path(p0, d, length, r, bend, pinch, n=34):
    """Centreline points and radii for a capsule-shaped cell; bend bows it, pinch makes a division furrow."""
    tot = length + 2 * r
    perp = L.any_perp(d)
    pts, rad = [], []
    for i in range(n):
        u = i / (n - 1)
        s = 0.015 * r + u * (tot - 0.03 * r)
        if s < r:
            rr = r * math.sqrt(max(0.0, 1 - ((r - s) / r) ** 2))
        elif s > tot - r:
            rr = r * math.sqrt(max(0.0, 1 - ((s - (tot - r)) / r) ** 2))
        else:
            rr = r
        if pinch > 0:
            m = (s - tot / 2) / (0.32 * r)
            rr *= 1.0 - pinch * math.exp(-m * m)
        pts.append(Vector(p0) + d * (s - tot / 2) + perp * bend * math.sin(math.pi * u))
        rad.append(max(rr, 0.02 * r))
    return pts, rad


def build_bacteria(rng):
    acc = ACCENT["bacteria"]
    cell_m = L.specimen_material("cell", L.hex_lin(acc, desat=0.22, value=0.78), sss=0.6, sss_radius=(1.0, 0.5, 0.25),
                                 sss_scale=0.12, rough=0.66, sheen=0.3, sheen_tint=(1.0, 0.9, 0.75), bump=0.6,
                                 bump_scale=7.0, pits=0.35, pit_scale=9.0, var=0.38, var_scale=1.3)
    hair_m = L.specimen_material("pili", L.hex_lin(acc, desat=0.25, value=0.9), sss=0.4, rough=0.6, sheen=0.4,
                                 bump=0.0, var=0.1)
    r = 0.29
    rods = []
    tries = 0
    while len(rods) < 60 and tries < 30000:
        tries += 1
        if not rods:
            c, d = Vector((0, 0, 0)), Vector((1, 0.2, 0.15)).normalized()
        else:
            ref = rods[rng.randrange(len(rods))]
            t = rng.uniform(-0.5, 0.5)
            c = ref["c"] + ref["d"] * t * ref["len"] + L.rand_unit(rng) * (2 * r + rng.uniform(0.0, 0.12))
            d = L.rand_unit(rng)
            d.z *= 0.55
            d.normalize()
        ln = rng.uniform(0.9, 1.75)
        if (c.x / 2.5) ** 2 + (c.y / 2.0) ** 2 + (c.z / 2.1) ** 2 > 1.0:
            continue
        p1, q1 = c - d * ln / 2, c + d * ln / 2
        ok = True
        for o in rods:
            if seg_dist(p1, q1, o["p"], o["q"]) < 2 * r * 0.93:
                ok = False
                break
        if ok:
            rods.append({"c": c, "d": d, "len": ln, "p": p1, "q": q1})
    print("rods", len(rods), "tries", tries)
    cells, hairs = L.MB(), L.MB()
    for k, o in enumerate(rods):
        pinch = 0.42 if (k % 5 == 2 and o["len"] > 1.35) else 0.0
        bend = rng.uniform(-0.08, 0.08)
        rr = r * rng.uniform(0.92, 1.06)
        pts, rad = rod_path(o["c"], o["d"], o["len"], rr, bend, pinch)
        cells.sweep(pts, rad, segs=20, cap=True)
        # pili: short, fine, slightly wavy hairs all over the cell
        frames = L.path_frames(pts)
        for h in range(34):
            i = rng.randrange(3, len(pts) - 3)
            T, N, B = frames[i]
            a = rng.uniform(0, 2 * math.pi)
            nrm = (N * math.cos(a) + B * math.sin(a)).normalized()
            base = pts[i] + nrm * rad[i] * 0.97
            dirn = (nrm + T * rng.uniform(-0.6, 0.6) + L.rand_unit(rng) * 0.3).normalized()
            hp = L.smooth_path(base, dirn, rng.uniform(0.12, 0.3), 6, wander=0.9, rng=rng)
            hairs.sweep(hp, [0.009 * (1 - 0.5 * q / 6) for q in range(len(hp))], segs=4)
    # flagella: long, thin, helical, trailing out of the clump
    for fl in range(7):
        o = rods[rng.randrange(len(rods))]
        end = o["q"] if rng.random() < 0.5 else o["p"]
        out = (end - Vector((0, 0, 0))).normalized()
        if out.length < 0.5:
            continue
        cl = L.smooth_path(end, (out + L.rand_unit(rng) * 0.4).normalized(), rng.uniform(1.8, 2.9), 50, wander=0.35,
                           rng=rng)
        cl = L.resample(cl, 0.03)
        frames = L.path_frames(cl)
        helix = []
        for i, (pnt, (T, N, B)) in enumerate(zip(cl, frames)):
            ph = i * 0.03 / 0.42 * 2 * math.pi
            amp = 0.065 * min(1.0, i / 8.0)
            helix.append(pnt + (N * math.cos(ph) + B * math.sin(ph)) * amp)
        hairs.sweep(helix, 0.015, segs=5)
    cob = cells.build("bacilli", cell_m, subsurf=0)
    L.displace(cob, 0.035, 0.16)
    hairs.build("pili", hair_m, subsurf=0)
    # a couple of loose cells drifting behind, out of focus
    loose = L.MB()
    for c, d in (((-4.4, 12.5, 2.6), (1, 0.3, 0.6)), ((-3.6, 14.0, -3.4), (1, 0, 0.2))):
        pts, rad = rod_path(Vector(c), Vector(d).normalized(), 1.4, r, 0.05, 0.0)
        loose.sweep(pts, rad, segs=16)
    loose.build("loose", cell_m)
    rig = L.Rig((0, 0, 0), (0.1, -1.0, 0.35), 21.0, lens=100, fstop=0.5, focus=21.0 - 1.1)
    standard_lights(rig, 5.5, acc, rim=2600.0)
    return {}


# ================================================================================================= FUNGUS
# Aspergillus-type mould: a mat of septate hyphae, conidiophores rising to swollen vesicles crowded with phialides
# and radiating chains of rough conidia; loose spores drifting. Muted, natural colour.


def hypha_radii(pts, r, rng):
    out = []
    nxt = rng.uniform(0.3, 0.6)
    acc = 0.0
    for i in range(len(pts)):
        if i:
            acc += (pts[i] - pts[i - 1]).length
        rr = r
        if abs(acc - nxt) < 0.03:
            rr = r * 1.13     # septum ridge
        if acc > nxt + 0.03:
            nxt += rng.uniform(0.45, 0.8)
        out.append(rr)
    return out


def build_fungus(rng):
    acc = ACCENT["fungus"]
    hy_m = L.specimen_material("hyphae", L.hex_lin(acc, desat=0.8, value=0.15), sss=0.3, sss_radius=(0.9, 1.0, 0.6),
                               sss_scale=0.05, rough=0.68, sheen=0.25, sheen_tint=(0.95, 1.0, 0.9), bump=0.25,
                               bump_scale=14.0, var=0.3, var_scale=1.2,
                               base2=L.hex_lin("#c2b98f", desat=0.35, value=0.15))
    sp_m = L.specimen_material("conidia", L.hex_lin(acc, desat=0.55, value=0.7), sss=0.45, sss_radius=(0.7, 1.0, 0.6),
                               sss_scale=0.03, rough=0.72, sheen=0.2, bump=0.6, bump_scale=70.0, var=0.3,
                               var_scale=2.0, base2=L.hex_lin("#71855a", desat=0.25, value=0.95))
    ves_m = L.specimen_material("vesicle", L.hex_lin(acc, desat=0.72, value=0.62), sss=0.6, sss_radius=(0.75, 1.0, 0.7),
                                sss_scale=0.05, rough=0.64, sheen=0.25, bump=0.2, bump_scale=25.0, var=0.2)
    hy, sp, ves = L.MB(), L.MB(), L.MB()
    # substrate mat of tangled hyphae
    mat_pts = []
    for k in range(16):
        start = Vector((rng.uniform(-3.8, 3.8), rng.uniform(0.6, 6.5), rng.uniform(-3.25, -2.75)))
        d = L.rand_unit(rng)
        d.z *= 0.12
        pth = L.smooth_path(start, d, rng.uniform(2.5, 4.5), 40, wander=0.9, rng=rng, pull=(0, 0, -0.15), pull_w=0.0)
        pth = [Vector((q.x, q.y, -3.0 + (q.z + 3.0) * 0.35)) for q in pth]
        hy.sweep(pth, hypha_radii(pth, 0.045, rng), segs=10)
        mat_pts.extend(pth[5:-5])
        for b in range(rng.randrange(1, 3)):
            i = rng.randrange(5, len(pth) - 5)
            bd = (pth[i + 1] - pth[i]).normalized().lerp(L.rand_unit(rng), 0.6).normalized()
            bd.z = abs(bd.z) * 0.4
            bp = L.smooth_path(pth[i], bd, rng.uniform(0.8, 1.8), 16, wander=0.9, rng=rng)
            hy.sweep(bp, hypha_radii(bp, 0.035, rng), segs=8)
    heads = [((-0.15, 0.0), 2.5, 0.5), ((2.6, 6.5), 3.2, 0.42), ((-3.0, 10.0), 2.4, 0.4)]
    for (hx, hyy), height, vr in heads:
        base = Vector((hx, hyy, -3.0))
        top = Vector((hx + rng.uniform(-0.3, 0.3), hyy + rng.uniform(-0.2, 0.2), -2.2 + height))
        stalk = []
        for i in range(30):
            u = i / 29
            q = base.lerp(top, u)
            q += Vector((math.sin(u * 2.6 + hx) * 0.12, math.cos(u * 2.1 + hyy) * 0.08, 0))
            stalk.append(q)
        # stalk widens into the vesicle (foot cell at the base)
        rads = [0.055 + 0.025 * max(0.0, 1 - i / 4) + 0.05 * (i / 29) ** 6 for i in range(30)]
        ves.sweep(stalk, rads, segs=12)
        vc = stalk[-1] + (stalk[-1] - stalk[-2]).normalized() * vr * 0.75
        ves.sphere(vc, vr, segs=24, rings=16)
        up = (stalk[-1] - stalk[-2]).normalized()
        # phialides + conidial chains over the upper two thirds of the vesicle
        nchains = int(340 * (vr / 0.36) ** 2)
        for ch in range(nchains):
            dd = L.rand_unit(rng)
            if dd.dot(up) < -0.42:
                continue
            p0 = vc + dd * vr * 0.96
            ph = [(-0.02, 0), (-0.02, 0.035), (0.05, 0.045), (0.1, 0.03), (0.13, 0.018), (0.14, 0)]
            ves.lathe(ph, 6, L.frame_z(dd, p0))
            nsp = rng.randrange(5, 12)
            pos = p0 + dd * 0.19
            dirn = dd
            for q in range(nsp):
                rr = 0.055 * rng.uniform(0.85, 1.1)
                sp.sphere(pos, rr, segs=9, rings=6)
                dirn = (dirn + L.rand_unit(rng) * 0.16).normalized()
                pos = pos + dirn * rr * 1.85
    # drifting spores, mostly out of focus
    for k in range(26):
        c = Vector((rng.uniform(-2.6, 2.6), rng.uniform(-1.5, 7.0), rng.uniform(-0.8, 2.4)))
        sp.sphere(c, 0.06 * rng.uniform(0.8, 1.2), segs=9, rings=6)
    hy.build("hyphae", hy_m)
    ves.build("vesicles", ves_m)
    sp.build("conidia", sp_m)
    rig = L.Rig((-0.1, 0.0, 0.55), (0.12, -1.0, 0.3), 12.5, lens=100, fstop=0.4, focus=12.5 - 0.5)
    standard_lights(rig, 4.0, acc, rim=2600.0)
    return {}


# ================================================================================================= PARASITE
# Trypanosomes (Trypanosoma brucei, sleeping sickness): slender spindle cells on a left-handed corkscrew, the body
# flattened and twisting along its length, an undulating membrane rippling down one edge with the flagellum along
# its free margin, running on past the front end as a whip. Red blood cells out of focus behind, desaturated.


def tryp_cell(mb_body, mb_fin, mb_flag, a0, a1, phase=0.0, hel_r=0.42, hel_turns=1.2, rmax=0.22, flat=0.6,
              twist_turns=1.0, psi0=0.0, fin_h=0.17, ripple_k=6.5, ripple_a=0.075, whip_len=1.4, n=170, segs=20):
    A0, A1 = Vector(a0), Vector(a1)
    ax = A1 - A0
    lax = ax.length
    axn = ax.normalized()
    p1 = L.any_perp(axn)
    p2 = axn.cross(p1)

    def centre(u, amp_k=1.0):
        th = phase - 2 * math.pi * hel_turns * u           # left-handed helix about the swimming axis
        amp = hel_r * (0.5 + 0.5 * math.sin(math.pi * min(1.0, max(0.0, u)) * 0.9 + 0.15)) * amp_k
        return A0 + ax * u + (p1 * math.cos(th) + p2 * math.sin(th)) * amp

    def rad(u):
        if u < 0.1:
            return rmax * (0.35 + 0.65 * math.sqrt(u / 0.1))   # blunt posterior end
        if u < 0.38:
            return rmax
        return max(0.028, rmax * ((1.0 - u) / 0.62) ** 0.85)  # tapering to the anterior tip

    us = [i / (n - 1) for i in range(n)]
    pts = [centre(u) for u in us]
    fr = L.path_frames(pts)
    E, F = [], []
    for u, (T, N, B) in zip(us, fr):
        psi = psi0 + 2 * math.pi * twist_turns * u
        e = (N * math.cos(psi) + B * math.sin(psi)).normalized()
        E.append(e)
        F.append(T.cross(e).normalized())
    # body: flattened section (wide along e) that rotates with the twist
    verts, faces = [], []
    for i, u in enumerate(us):
        r = rad(u)
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append(pts[i] + E[i] * (math.cos(a) * r) + F[i] * (math.sin(a) * r * flat))
    for i in range(n - 1):
        for k in range(segs):
            a0_ = i * segs + k
            a1_ = i * segs + (k + 1) % segs
            faces.append((a0_, a1_, a1_ + segs, a0_ + segs))
    c0 = len(verts)
    verts.append(pts[0] - fr[0][0] * rad(0) * 0.55)
    c1 = len(verts)
    verts.append(pts[-1] + fr[-1][0] * rad(1.0) * 0.8)
    for k in range(segs):
        faces.append((c0, (k + 1) % segs, k))
        faces.append((c1, (n - 1) * segs + k, (n - 1) * segs + (k + 1) % segs))
    mb_body._add(verts, faces)
    # undulating membrane: a rippling fin from the body's edge out to the flagellum
    rows = 5
    grid = []
    flag = []
    u_start, u_end = 0.11, 0.985
    for i, u in enumerate(us):
        if u < u_start or u > u_end:
            continue
        env = min(1.0, (u - u_start) / 0.12) * (0.5 + 0.5 * (1.0 - u) / (1.0 - u_start))
        hh = fin_h * env
        w = ripple_a * math.sin(2 * math.pi * ripple_k * u + phase * 1.7) * min(1.0, (u - u_start) / 0.08)
        r = rad(u)
        root = pts[i] + E[i] * (r * 0.82)
        tip = pts[i] + E[i] * (r + hh + 0.02)
        row = []
        for j in range(rows + 1):
            t = j / rows
            row.append(root.lerp(tip, t) + F[i] * (w * t ** 1.4))
        grid.append(row)
        flag.append(row[-1])
    fv, ff = [], []
    for col in grid:
        fv.extend(col)
    for i in range(len(grid) - 1):
        for j in range(rows):
            a_ = i * (rows + 1) + j
            ff.append((a_, a_ + 1, a_ + rows + 2, a_ + rows + 1))
    mb_fin._add(fv, ff)
    # flagellum: from its pocket near the posterior, along the fin margin, then free as a whip
    start = pts[int(u_start * (n - 1)) - 3] + E[int(u_start * (n - 1)) - 3] * rad(u_start) * 0.5
    fpath = [start] + flag
    last_off = flag[-1] - centre(u_end)
    steps = 40
    for s_ in range(1, steps + 1):
        q = s_ / steps
        u = u_end + q * (whip_len / lax)
        blend = max(0.0, 1.0 - q / 0.35)
        wob = F[-1] * (ripple_a * 1.6 * q * math.sin(2 * math.pi * (ripple_k * u) + phase * 1.7))
        fpath.append(centre(u, 1.0 + 0.6 * q) + last_off * blend + wob)
    fr_ = [0.032] * len(fpath)
    for q in range(steps):
        fr_[-1 - q] = 0.032 * (0.45 + 0.55 * q / steps)
    mb_flag.sweep(fpath, fr_, segs=8)


def rbc(mb, c, R, normal, spin=0.0):
    """Biconcave red blood cell (Evans-Fung thickness profile)."""
    def z(x):
        return R * math.sqrt(max(0.0, 1 - x * x)) * (0.104 + 1.0 * x * x - 0.56 * x ** 4)
    xs = [i / 24 for i in range(25)]
    prof = [(-z(x), x * R) for x in xs] + [(z(x), x * R) for x in reversed(xs[:-1])]
    mb.lathe(prof, 40, L.frame_z(normal, c, spin))


def build_parasite(rng):
    acc = ACCENT["parasite"]
    body_m = L.specimen_material("trypanosome", L.hex_lin(acc, desat=0.12, value=0.82), sss=0.6,
                                 sss_radius=(1.0, 0.55, 1.0), sss_scale=0.08, rough=0.58, sheen=0.4,
                                 sheen_tint=(0.95, 0.85, 1.0), bump=0.35, bump_scale=34.0, var=0.25, var_scale=1.4)
    fin_m = L.specimen_material("membrane", L.hex_lin(acc, desat=0.1, value=0.92), sss=0.75,
                                sss_radius=(1.0, 0.6, 1.0), sss_scale=0.05, rough=0.55, sheen=0.5,
                                sheen_tint=(0.95, 0.85, 1.0), bump=0.2, bump_scale=40.0, var=0.2)
    flag_m = L.specimen_material("flagellum", L.hex_lin("#e6c8ff", desat=0.15, value=0.95), sss=0.5,
                                 sss_radius=(1.0, 0.7, 1.0), sss_scale=0.03, rough=0.5, sheen=0.3, bump=0.0, var=0.1)
    rbc_m = L.specimen_material("erythrocyte", L.hex_lin(acc, desat=0.58, value=0.26), sss=0.6,
                                sss_radius=(1.0, 0.7, 0.9), sss_scale=0.15, rough=0.62, sheen=0.3, bump=0.15,
                                bump_scale=10.0, var=0.2)
    body, fin, flag = L.MB(), L.MB(), L.MB()
    # two cells swimming together, wrapped round each other; a third behind, crossing the other way
    tryp_cell(body, fin, flag, (-2.25, 0.0, -1.45), (1.55, 0.0, 1.05), phase=0.3, psi0=0.4, rmax=0.245, whip_len=1.2)
    tryp_cell(body, fin, flag, (-1.65, 0.45, -1.95), (2.1, 0.45, 0.4), phase=0.3 + math.pi, psi0=2.2, hel_r=0.36,
              rmax=0.23, whip_len=0.95, ripple_k=7.0)
    tryp_cell(body, fin, flag, (1.75, 2.6, -0.1), (-1.25, 2.6, 1.75), phase=1.1, psi0=1.0, hel_r=0.34, rmax=0.2,
              whip_len=0.75, ripple_k=6.0)
    body.build("bodies", body_m, subsurf=1)
    fob = fin.build("membranes", fin_m, subsurf=1)
    sol = fob.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = 0.014
    sol.offset = 0.0
    flag.build("flagella", flag_m)
    # erythrocytes drifting behind, out of focus
    rb = L.MB()
    for c, nrm in (((-2.6, 7.0, 1.9), (0.5, -1, 0.6)), ((2.0, 8.5, -2.2), (-0.9, -0.7, 0.2)),
                   ((3.0, 10.0, 2.2), (0.3, -1, -0.9)), ((-0.6, 11.5, -3.0), (1.0, -0.4, 0.3)),
                   ((-3.8, 10.5, -1.2), (0.2, -1, 0.1)), ((0.8, 9.0, 3.1), (-0.4, -0.8, 1.0)),
                   ((4.2, 12.0, -0.2), (-1.0, -0.5, 0.0))):
        rbc(rb, Vector(c), 0.85, Vector(nrm), rng.uniform(0, 6.28))
    rb.build("erythrocytes", rbc_m, subsurf=0)
    rig = L.Rig((-0.05, 0.3, -0.15), (0.06, -1.0, 0.12), 17.5, lens=100, fstop=0.42, focus=17.5 - 0.1)
    standard_lights(rig, 4.5, acc, rim=2500.0)
    return {}


# ================================================================================================= PRION
# Amyloid plaque: a dense core of misfolded protein from which twisted fibrils (paired protofilaments with a fine
# cross-beta ribbing) radiate and tangle; broken fragments (new seeds) drift away.


def fibril(mb, centre, pitch, r, sep, rng, stri=0.05, period=0.05):
    cl = L.resample(centre, 0.018)
    fr = L.path_frames(cl)
    for strand in range(2):
        pts, rad = [], []
        acc = 0.0
        for i, (p, (T, N, B)) in enumerate(zip(cl, fr)):
            ph = acc / pitch * 2 * math.pi + strand * math.pi
            pts.append(p + (N * math.cos(ph) + B * math.sin(ph)) * sep)
            taper = min(1.0, i / 6.0, (len(cl) - 1 - i) / 6.0)
            rad.append(r * (1 + stri * math.sin(acc / period * 2 * math.pi)) * (0.35 + 0.65 * taper))
            acc += 0.018
        mb.sweep(pts, rad, segs=8)


def build_prion(rng):
    acc = ACCENT["prion"]
    fib_m = L.specimen_material("fibril", L.hex_lin(acc, desat=0.15, value=0.85), sss=0.55,
                                sss_radius=(0.6, 0.7, 1.0), sss_scale=0.03, rough=0.55, sheen=0.35,
                                sheen_tint=(0.85, 0.9, 1.0), bump=0.15, bump_scale=60.0, var=0.25, var_scale=1.5)
    core_m = L.specimen_material("aggregate", L.hex_lin(acc, desat=0.3, value=0.6), sss=0.5, sss_radius=(0.6, 0.7, 1.0),
                                 sss_scale=0.06, rough=0.7, sheen=0.3, bump=0.5, bump_scale=20.0, pits=0.4,
                                 pit_scale=18.0, var=0.3, var_scale=2.0)
    core = L.MB()
    core.sphere((0, 0, 0), 0.72, segs=48, rings=32)
    cob = core.build("core", core_m)
    L.displace(cob, 0.5, 0.3, levels=2)
    glob = L.MB()
    for k in range(140):
        dd = L.rand_unit(rng)
        glob.sphere(dd * rng.uniform(0.55, 0.86), rng.uniform(0.06, 0.15), segs=12, rings=8)
    gob = glob.build("globules", core_m)
    L.displace(gob, 0.05, 0.1, levels=1)
    fb = L.MB()
    nf = 110
    for k in range(nf):
        dd = L.rand_unit(rng)
        dd.y *= 0.55
        dd.normalize()
        start = dd * 0.5
        ln = rng.uniform(1.1, 2.7) * (1.25 if k % 7 == 0 else 1.0)
        path = L.smooth_path(start, dd, ln, 40, wander=0.3, rng=rng)
        fibril(fb, path, rng.uniform(0.8, 1.15), 0.024, 0.022, rng)
    # broken fragments drifting off
    for k in range(9):
        c = L.rand_unit(rng) * rng.uniform(2.6, 3.4)
        c.y += rng.uniform(-0.5, 3.0)
        path = L.smooth_path(c, L.rand_unit(rng), rng.uniform(0.25, 0.55), 6, wander=0.4, rng=rng)
        fibril(fb, path, 0.9, 0.024, 0.022, rng)
    fb.build("fibrils", fib_m)
    rig = L.Rig((0, 0, 0), (0.15, -1.0, 0.2), 21.0, lens=100, fstop=0.55, focus=21.0 - 0.7)
    standard_lights(rig, 6.0, acc, rim=2500.0)
    return {}


# ================================================================================================= REVENANT
# A dead nerve cell, its dendrites limp and its body pitted, with spiked virions still crawling over it: the agent
# that keeps the motor nerves firing after the host has died.


def dendrite_tree(mb, start, d0, length, r0, depth, rng):
    path = L.smooth_path(start, d0, length, 18, wander=0.45, rng=rng)
    rad = [r0 * (1.0 - 0.75 * i / (len(path) - 1)) for i in range(len(path))]
    mb.sweep(path, rad, segs=8)
    tips = []
    if depth > 0:
        for k in (int(len(path) * 0.45), int(len(path) * 0.75), len(path) - 1):
            p = path[k]
            d = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
            nd = (d + L.rand_unit(rng) * 0.9).normalized()
            tips += dendrite_tree(mb, p, nd, length * rng.uniform(0.45, 0.62), rad[k] * 0.8, depth - 1, rng)
    else:
        tips.append(path[-1])
    return tips + [path[len(path) // 2]]


def build_revenant(rng):
    acc = ACCENT["revenant"]
    cell_m = L.specimen_material("neuron", L.hex_lin("#8a9478", desat=0.35, value=0.62), sss=0.5,
                                 sss_radius=(0.8, 0.9, 0.6), sss_scale=0.05, rough=0.66, sheen=0.25, bump=0.45,
                                 bump_scale=24.0, pits=0.55, pit_scale=16.0, var=0.4, var_scale=1.8)
    vir_m = L.specimen_material("revenant_virion", L.hex_lin(acc, desat=0.05, value=0.95), sss=0.6,
                                sss_radius=(0.7, 1.0, 0.4), sss_scale=0.03, rough=0.45, sheen=0.4,
                                sheen_tint=(0.9, 1.0, 0.7), bump=0.2, bump_scale=50.0, var=0.2, var_scale=2.0)
    soma = L.MB()
    soma.sphere((0, 0, 0), 0.62, segs=48, rings=32, scale=(1.15, 0.9, 1.0))
    sob = soma.build("soma", cell_m)
    L.displace(sob, 0.35, 0.25, levels=2)
    tree = L.MB()
    anchors = []
    for k in range(7):
        dd = L.rand_unit(rng)
        dd.y *= 0.5
        dd.normalize()
        anchors += dendrite_tree(tree, dd * 0.45, dd, rng.uniform(1.6, 2.4), 0.14, 2, rng)
    # the axon, long and trailing off out of frame
    axon = L.smooth_path(Vector((0.5, -0.2, -0.1)), Vector((1.0, -0.25, -0.3)).normalized(), 5.0, 30, wander=0.2, rng=rng)
    tree.sweep(axon, [0.11] * len(axon), segs=10)
    tob = tree.build("dendrites", cell_m)
    L.displace(tob, 0.04, 0.12, levels=1)
    # virions: spiked spheres clinging to the cell body and the dendrites
    vir = L.MB()
    spots = [L.rand_unit(rng) * 0.66 for _ in range(16)] + rng.sample(anchors, min(len(anchors), 26))
    for c in spots:
        r = rng.uniform(0.055, 0.09)
        vir.sphere(c, r, segs=16, rings=10)
        for j in range(14):
            u = L.rand_unit(rng)
            vir.sweep([c + u * r * 0.9, c + u * r * 1.65], [r * 0.18, r * 0.08], segs=5)
            vir.sphere(c + u * r * 1.72, r * 0.16, segs=6, rings=4)
    vir.build("virions", vir_m)
    rig = L.Rig((0, 0, 0), (0.2, -1.0, 0.35), 17.0, lens=100, fstop=0.6, focus=17.0 - 0.6)
    standard_lights(rig, 6.0, acc, rim=2600.0)
    return {}


# ================================================================================================= RESULTS
# Victory: a host cell lysing, its membrane torn open and the new particles pouring out.
# Defeat: the pathogen neutralised: antibodies (IgG, the Y-shaped proteins) clamped onto a dead, grey particle.


def particle(mb, c, r, rng, segs=10, rings=7):
    mb.sphere(c, r, segs=segs, rings=rings, scale=(1.0, rng.uniform(0.9, 1.1), rng.uniform(0.88, 1.08)))


def build_result_victory(rng):
    acc = ACCENT["result_victory"]
    cell_m = L.specimen_material("hostcell", L.hex_lin("#a02c24", desat=0.32, value=0.55), sss=0.7,
                                 sss_radius=(1.0, 0.35, 0.2), sss_scale=0.2, rough=0.68, sheen=0.4,
                                 sheen_tint=(1.0, 0.8, 0.7), bump=0.45, bump_scale=7.0, var=0.35, var_scale=1.4)
    vir_m = L.specimen_material("progeny", L.hex_lin(acc, desat=0.08, value=0.95), sss=0.5, sss_radius=(1.0, 0.6, 0.3),
                                sss_scale=0.03, rough=0.55, sheen=0.3, bump=0.35, bump_scale=60.0, var=0.2)
    D = Vector((0.74, -0.58, 0.3)).normalized()
    R = 1.7
    th0 = math.radians(42)
    prof = []
    n = 56
    for i in range(n + 1):
        th = math.pi - (math.pi - th0) * i / n
        prof.append((R * math.cos(th), R * math.sin(th)))
    for j in range(1, 7):          # the torn lip peels back
        u = j / 6
        th = th0 - math.radians(5) * u
        prof.append((R * math.cos(th) - 0.3 * u * u, R * math.sin(th) * (1 + 0.2 * u)))
    prof[0] = (prof[0][0], 0.0)
    zt = R * math.cos(th0)

    def tear(a, z):
        if z < zt - 0.35:
            return 0.0
        k = min(1.0, (z - (zt - 0.35)) / 0.35)
        return k * 0.22 * noise.noise(Vector((math.cos(a) * 2.5, math.sin(a) * 2.5, 0.5)))

    cell = L.MB()
    cell.lathe(prof, 128, L.frame_z(D, (0, 0, 0)), wobble=tear)
    cob = cell.build("cell", cell_m)
    L.displace(cob, 0.13, 0.5, levels=1)
    md = cob.modifiers.new("Fine", "DISPLACE")
    tx = bpy.data.textures.new("fine", "CLOUDS")
    tx.noise_scale = 0.12
    md.texture = tx
    md.strength = 0.035
    md.texture_coords = "LOCAL"
    sol = cob.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = 0.08
    sol.offset = -1.0
    # microvilli over the intact membrane
    vil = L.MB()
    perp1 = L.any_perp(D)
    perp2 = D.cross(perp1)
    for k in range(1400):
        dd = L.rand_unit(rng)
        if dd.dot(D) > math.cos(th0) - 0.08:
            continue
        b0 = dd * (R - 0.02)
        vil.sweep([b0, b0 + (dd + L.rand_unit(rng) * 0.4).normalized() * rng.uniform(0.06, 0.13)], [0.016, 0.012],
                  segs=5)
    vil.build("microvilli", cell_m)
    inner_m = L.specimen_material("cytoplasm", L.hex_lin("#8a2a1c", desat=0.3, value=0.5), sss=0.6, sss_scale=0.15,
                                  rough=0.7, bump=0.5, bump_scale=8.0)
    inner = L.MB()
    for k in range(60):
        inner.sphere(L.rand_unit(rng) * rng.uniform(0.2, 1.3), rng.uniform(0.08, 0.22), segs=10, rings=7)
    inner.build("debris", inner_m)
    vir = L.MB()
    rim_c = D * zt
    # progeny pouring out of the tear: a plume that widens and thins as it leaves
    for k in range(320):
        t = rng.random() ** 1.5 * 4.2
        spread = 0.45 + 0.5 * t
        a = rng.uniform(0, 2 * math.pi)
        rr = math.sqrt(rng.random()) * spread
        bend = Vector((0.0, 0.0, 0.03 * t * t))
        c = rim_c + D * (t * 1.0 - 0.4) + (perp1 * math.cos(a) + perp2 * math.sin(a)) * rr + bend
        particle(vir, c, rng.uniform(0.06, 0.09), rng)
    for k in range(220):
        dd = L.rand_unit(rng)
        if dd.dot(D) > math.cos(th0) - 0.05:
            continue
        particle(vir, dd * (R + 0.06), rng.uniform(0.05, 0.075), rng)
    vir.build("progeny", vir_m)
    shred = L.MB()
    for k in range(10):
        c = rim_c + D * rng.uniform(0.5, 2.6) + L.rand_unit(rng) * rng.uniform(0.3, 1.1)
        dd = L.rand_unit(rng)
        shred.lathe([(0, 0), (0.0, 0.18), (0.03, 0.22), (0.05, 0.0)], 12, L.frame_z(dd, c), sx=1.0, sy=0.5,
                    wobble=lambda a_, z_, k=k: 0.3 * noise.noise(Vector((math.cos(a_) * 2, math.sin(a_) * 2, k))))
    shred.build("shreds", cell_m)
    rig = L.Rig((1.15, 0.0, 0.2), (0.05, -1.0, 0.12), 19.5, lens=100, fstop=0.6, focus=19.5 - 1.2)
    standard_lights(rig, 5.5, acc, rim=2600.0)
    return {}


def antibody(name, M, mat, rng):
    """IgG as fused globular domains: Fc stem (CH2/CH3 pairs), a short hinge, two Fab arms (CH1/CL + VH/VL).
    Local +Z is the arms' side; the arm tips sit about 0.8 units from the hinge."""
    el = []
    for i, z in enumerate((-0.14, -0.3, -0.46, -0.6)):
        r = 0.245 if i % 2 == 0 else 0.2
        for x in (-0.075, 0.075):
            el.append(((x + rng.uniform(-0.012, 0.012), rng.uniform(-0.02, 0.02), z), r * rng.uniform(0.95, 1.05),
                       (0.95, 0.8, 1.1), None))
    el.append(((0, 0, -0.02), 0.17, None, None))   # hinge
    el.append(((0, 0, 0.06), 0.14, None, None))
    spread = math.radians(56) if name == "AbHero" else math.radians(rng.uniform(48, 64))
    for sgn in (-1, 1):
        a = Vector((sgn * math.sin(spread), rng.uniform(-0.12, 0.12), math.cos(spread))).normalized()
        perp = Vector((a.z, 0, -a.x)).normalized()
        q = a.to_track_quat("Z", "Y")
        for i, t in enumerate((0.17, 0.33, 0.5, 0.66)):
            r = 0.245 if i % 2 == 0 else 0.2
            for off in (-0.07, 0.07):
                c = a * t + perp * off + Vector((0, off * 0.6, 0)) + Vector((rng.uniform(-0.012, 0.012),) * 3)
                el.append((tuple(c), r * rng.uniform(0.95, 1.05), (0.85, 0.8, 1.1), q))
    return L.metaball(name, el, mat, M, res=0.022, threshold=0.6)


def build_result_defeat(rng):
    acc = ACCENT["result_defeat"]
    ab_m = L.specimen_material("antibody", L.hex_lin(acc, desat=0.1, value=0.9), sss=0.55, sss_radius=(0.4, 0.8, 1.0),
                               sss_scale=0.04, rough=0.6, sheen=0.35, sheen_tint=(0.8, 0.95, 1.0), bump=0.45,
                               bump_scale=22.0, pits=0.3, pit_scale=16.0, var=0.25)
    dead_m = L.specimen_material("neutralised", L.hex_lin("#9aa4ae", desat=0.6, value=0.6), sss=0.3,
                                 sss_radius=(0.7, 0.8, 1.0), sss_scale=0.08, rough=0.78, sheen=0.25, bump=0.5,
                                 bump_scale=8.0, pits=0.6, pit_scale=5.0, var=0.35)
    # hero antibody: upright Y, face on to the camera (camera looks along +Y), leaning slightly right
    tilt = math.radians(-16)
    Z = Vector((math.sin(-tilt), 0, math.cos(tilt)))       # the arms' side of the Y
    X = Vector((math.cos(tilt), 0, math.sin(tilt)))
    Y = Z.cross(X)
    sc = 1.9
    Mh = Matrix((X * sc, Y * sc, Z * sc)).transposed().to_4x4()
    Mh.translation = Vector((-0.75, 0.0, -0.45))
    hrng = random.Random(11)
    antibody("AbHero", Mh, ab_m, hrng)
    spread = math.radians(56)
    arm = Vector((math.sin(spread), 0, math.cos(spread)))
    tip = Mh @ (arm * 0.8)
    out = (Mh.to_3x3() @ arm).normalized()
    R = 1.25
    P = tip + out * (R - 0.14)
    pm = L.MB()
    pm.sphere(P, R, segs=80, rings=56)
    pob = pm.build("pathogen", dead_m)
    L.displace(pob, 0.14, 0.32, levels=1)
    # more antibodies clamped round the particle, stems out
    k = 0
    for i in range(400):
        dd = L.rand_unit(rng)
        if dd.y < -0.55 or (P + dd * R - tip).length < 0.8:
            continue
        Mf = L.frame_z(-dd, P + dd * (R + 0.36), rng.uniform(0, 6.28)) @ Matrix.Scale(0.62, 4)
        antibody("Ab%02d" % k, Mf, ab_m, rng)
        k += 1
        if k >= 12:
            break
    # free antibodies drifting behind, out of focus
    for j, c in enumerate(((-2.6, 6.0, 1.4), (2.6, 9.0, -1.6), (-1.0, 11.0, 2.4), (3.4, 6.5, 1.9))):
        antibody("AbFree%02d" % j, L.frame_z(L.rand_unit(rng), Vector(c), rng.uniform(0, 6.28)) @ Matrix.Scale(1.4, 4),
                 ab_m, rng)
    rig = L.Rig((0.25, 0.0, 0.1), (0.0, -1.0, 0.06), 19.5, lens=100, fstop=0.6, focus=19.5)
    standard_lights(rig, 5.5, acc, rim=2500.0)
    return {}


# ================================================================================================= MAIN

BUILDERS = {
    "virus": build_virus,
    "bacteria": build_bacteria,
    "fungus": build_fungus,
    "parasite": build_parasite,
    "prion": build_prion,
    "revenant": build_revenant,
    "result_victory": build_result_victory,
    "result_defeat": build_result_defeat,
}


def run(name):
    L.reset()
    res = SIZES.get(name, (768, 768))
    if PREVIEW:
        res = (res[0] // 2, res[1] // 2)
    samples = SAMPLES or (48 if PREVIEW else 384)
    L.setup_render(res, samples)
    rng = random.Random(zlib.crc32(name.encode()))
    opts = BUILDERS[name](rng) or {}
    sc = bpy.context.scene
    sc.view_settings.exposure = EXPOSURE + opts.get("exposure", 0.0)
    sc.view_settings.look = opts.get("look", LOOK)
    os.makedirs(os.path.join(OUT, "renders"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "blend"), exist_ok=True)
    if not NOBLEND and not PREVIEW:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "blend", name + ".blend"), compress=True)
    path = os.path.join(OUT, "renders", name + SUFFIX + ("_preview" if PREVIEW else "") + ".png")
    L.render(path)
    print("WROTE", path)


if __name__ == "__main__":
    vals = {ARGS[i + 1] for i, x in enumerate(ARGS[:-1]) if x in ("--samples", "--look", "--exposure", "--suffix")}
    names = [a for a in ARGS if not a.startswith("--") and a not in vals]
    if names == ["all"] or not names:
        names = list(BUILDERS.keys())
    for nm in names:
        run(nm)
