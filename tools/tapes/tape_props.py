"""Animated props for the Transmission / Abilities tapes: rats, chickens, insect swarms, cold breath, drips with
ripples, falling feathers and dust in a light shaft. Called from tape_scene.build_tape with the tape's "props" spec.

Everything is keyed per frame (positions, rotations, scale-to-zero to hide) so the renders stay deterministic.
"""

import math
import os
import random

import bpy
from mathutils import Vector, noise

import tape_lib as L

FPS = 30
DUST_EMIT = 1.0      # tape_scene sets it from the spec ("dust_emit"): dust motes glowed like fireflies in the 1919 films


def _empty(name, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    L.col().objects.link(ob)
    ob.location = loc
    return ob


def _linear(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in L._fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def _constant_scale(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in L._fcurves(ad.action):
            if fc.data_path == "scale":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


# ------------------------------------------------------------------ rats
def _rat(name, fur, tail, eye):
    root = _empty(name)
    parts = [
        L.ball(f"{name}_body", 0.055, (0, 0, 0.05), fur, subdiv=2, scale=(1.75, 1.0, 0.82)),
        L.ball(f"{name}_head", 0.033, (0.1, 0, 0.055), fur, subdiv=1, scale=(1.5, 1.0, 0.95)),
        L.ball(f"{name}_earl", 0.012, (0.085, 0.022, 0.085), tail, subdiv=1),
        L.ball(f"{name}_earr", 0.012, (0.085, -0.022, 0.085), tail, subdiv=1),
        L.ball(f"{name}_eyel", 0.005, (0.128, 0.016, 0.066), eye, subdiv=1),
        L.ball(f"{name}_eyer", 0.005, (0.128, -0.016, 0.066), eye, subdiv=1),
    ]
    tail_piv = _empty(f"{name}_tailpiv", (-0.085, 0, 0.04))
    t = L.cyl(f"{name}_tail", 0.007, 0.17, (-0.085, 0, 0), tail, seg=5, rot=(0, 90, 0), r2=0.002)
    t.parent = tail_piv
    tail_piv.parent = root
    for p in parts:
        p.parent = root
    return root, tail_piv


def _rat_path(root, tail_piv, pts, start, speed, frames, i, after="hide", before="hide"):
    """One rat running a polyline of [x, y, z] waypoints from frame `start` at `speed` m/s (over a sleeper, along a
    shelf). Before/after the run it is hidden (ran in / ran off) or sits at the end point ("sit")."""
    pts = [Vector(p) for p in pts]
    segs = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
    total = sum(s[2] for s in segs)
    s0 = root.scale.copy()
    for f in range(1, frames + 1):
        d = (f - start) * speed / FPS
        vis = 1.0
        if d < 0:
            p, h, vis = pts[0], segs[0][1] - segs[0][0], 0.0 if before == "hide" else 1.0
        elif d >= total:
            p, h, vis = pts[-1], segs[-1][1] - segs[-1][0], 0.0 if after == "hide" else 1.0
        else:
            acc = 0.0
            for a, b, ln in segs:
                if d <= acc + ln:
                    p = a.lerp(b, (d - acc) / max(1e-6, ln))
                    h = b - a
                    break
                acc += ln
        moving = 0.0 <= d < total
        bob = 0.01 * abs(math.sin(f * 1.9 + i)) if moving else 0.0
        root.location = (p.x, p.y, p.z + bob)
        pitch = -math.atan2(h.z, max(1e-6, math.hypot(h.x, h.y))) if moving else 0.0
        root.rotation_euler = (0, pitch, math.atan2(h.y, h.x) + (0.0 if moving else 0.12 * math.sin(f * 0.9 + i)))
        root.scale = s0 * vis
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        root.keyframe_insert("scale", frame=f)
        tail_piv.rotation_euler = (0, 0.15, 0.45 * math.sin(f * (0.9 if moving else 0.25) + i))
        tail_piv.keyframe_insert("rotation_euler", frame=f)
    _linear(root)
    _constant_scale(root)


def rats(spec, frames, night=False, tag=""):
    """spec: {count, area: [x0, x1, y0, y1], speed, seed, z, fur: rgb} - each rat dashes between random points, stops,
    sniffs; or {"paths": [{"pts": [[x, y, z], ...], "start": f, "speed": m/s, "after": "hide"|"sit"}]} for rats on a
    set route. A list of specs adds several packs (floor, shelves...)."""
    if isinstance(spec, list):
        for k, s in enumerate(spec):
            rats(s, frames, night, tag=f"{k}_")
        return
    r = random.Random(spec.get("seed", 3))
    fur = L.mat(f"rat_fur{tuple(spec.get('fur', (0.13, 0.11, 0.1)))}", tuple(spec.get("fur", (0.13, 0.11, 0.1))), rough=0.9)
    tail = L.mat("rat_tail", (0.55, 0.38, 0.36), rough=0.6)
    eye = L.mat("rat_eye", (0.02, 0.02, 0.02), rough=0.1, emit=(1, 1, 1), emit_strength=18.0 if night else 0.0)
    for i, pth in enumerate(spec.get("paths", [])):
        root, tail_piv = _rat(f"rat{tag}p{i}", fur, tail, eye)
        s = spec.get("scale", 1.0) * pth.get("scale", r.uniform(0.9, 1.1))
        root.scale = (s, s, s)
        _rat_path(root, tail_piv, pth["pts"], pth.get("start", 1), pth.get("speed", 1.2), frames, i,
                  pth.get("after", "hide"), pth.get("before", "hide"))
    if spec.get("paths"):
        return
    x0, x1, y0, y1 = spec.get("area", (-1.5, 1.5, -0.5, 2.0))
    z = spec.get("z", 0.0)
    for i in range(spec.get("count", 4)):
        root, tail_piv = _rat(f"rat{tag}{i}", fur, tail, eye)
        s = spec.get("scale", 1.0) * r.uniform(0.85, 1.15)
        root.scale = (s, s, s)
        p = Vector((r.uniform(x0, x1), r.uniform(y0, y1), z))
        heading = r.uniform(0, math.tau)
        target = p.copy()
        pause = r.randint(0, 30)
        speed = spec.get("speed", 0.9) * r.uniform(0.7, 1.2)
        for f in range(1, frames + 1):
            if pause > 0:
                pause -= 1
                step = 0.0
            else:
                d = target - p
                d.z = 0
                if d.length < 0.05:
                    target = Vector((r.uniform(x0, x1), r.uniform(y0, y1), z))
                    pause = r.randint(6, 40) if r.random() < 0.6 else 0
                    step = 0.0
                else:
                    want = math.atan2(d.y, d.x)
                    dh = (want - heading + math.pi) % math.tau - math.pi
                    heading += max(-0.35, min(0.35, dh))
                    step = speed / FPS
                    p += Vector((math.cos(heading), math.sin(heading), 0)) * step
            moving = step > 0
            bob = 0.008 * abs(math.sin(f * 1.9 + i)) if moving else 0.002 * math.sin(f * 0.7 + i)
            sniff = 0.0 if moving else 0.12 * math.sin(f * 0.9 + i * 2)
            root.location = (p.x, p.y, z + bob)
            root.rotation_euler = (0, 0, heading + sniff)
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)
            tail_piv.rotation_euler = (0, 0.15, 0.45 * math.sin(f * (0.9 if moving else 0.25) + i))
            tail_piv.keyframe_insert("rotation_euler", frame=f)
        _linear(root)


# ------------------------------------------------------------------ chickens
def chickens(spec, anchors, frames):
    """spec: {spots: [[x, y, z, yaw]] or "cages", seed, sick: fraction lying still}. Pecking, turning, the odd flap."""
    r = random.Random(spec.get("seed", 5))
    spots = spec.get("spots")
    if spots == "cages" or spots is None:
        spots = [[x, y, z, r.uniform(-40, 40) + 90] for (x, y, z) in anchors.get("cages", [])]
    pigeon = spec.get("pigeon", False)
    if pigeon:
        # 1919 pigeon loft: smaller slate-grey birds, a dark beak, a pale cere instead of a comb
        feathers = [L.mat("pig_grey", (0.36, 0.38, 0.42), rough=0.9), L.mat("pig_check", (0.24, 0.25, 0.28), rough=0.9),
                    L.mat("pig_pale", (0.62, 0.62, 0.64), rough=0.9)]
        comb = L.mat("pig_cere", (0.78, 0.76, 0.7), rough=0.6)
        beak = L.mat("pig_beak", (0.12, 0.1, 0.1), rough=0.5)
    else:
        feathers = [L.mat("hen_white", (0.86, 0.84, 0.78), rough=0.95), L.mat("hen_brown", (0.45, 0.26, 0.12), rough=0.95)]
        comb = L.mat("hen_comb", (0.75, 0.08, 0.06), rough=0.6)
        beak = L.mat("hen_beak", (0.85, 0.6, 0.15), rough=0.5)
    for i, (x, y, z, yaw) in enumerate(spots):
        fm = feathers[r.randint(0, len(feathers) - 1)]
        root = _empty(f"hen{i}", (x, y, z))
        if pigeon or spec.get("scale"):
            s = spec.get("scale", 0.55)
            root.scale = (s, s, s)
        body = L.ball(f"hen{i}_body", 0.11, (0, 0, 0.11), fm, subdiv=2, scale=(1.35, 0.9, 0.9))
        tailb = L.ball(f"hen{i}_tail", 0.06, (-0.13, 0, 0.19), fm, subdiv=1, scale=(0.6, 0.5, 1.2))
        wing_l = L.ball(f"hen{i}_wl", 0.07, (0, 0.085, 0.12), fm, subdiv=1, scale=(1.3, 0.35, 0.8))
        wing_r = L.ball(f"hen{i}_wr", 0.07, (0, -0.085, 0.12), fm, subdiv=1, scale=(1.3, 0.35, 0.8))
        for p in (body, tailb, wing_l, wing_r):
            p.parent = root
        neck = _empty(f"hen{i}_neck", (0.1, 0, 0.17))
        neck.parent = root
        for p in (L.ball(f"hen{i}_head", 0.05, (0.05, 0, 0.07), fm, subdiv=1),
                  L.cyl(f"hen{i}_beak", 0.017, 0.045, (0.115, 0, 0.065), beak, seg=5, rot=(0, 90, 0), r2=0.002),
                  L.ball(f"hen{i}_comb", 0.022, (0.05, 0, 0.12), comb, subdiv=1, scale=(1.2, 0.4, 0.9)),
                  L.ball(f"hen{i}_wattle", 0.012, (0.09, 0, 0.035), comb, subdiv=1)):
            p.parent = neck
        sick = r.random() < spec.get("sick", 0.25)
        h = math.radians(yaw)
        peck_t = r.randint(10, 60)
        flap_t = r.randint(30, 160)
        for f in range(1, frames + 1):
            if sick:
                # lying down, head drooping, a shiver now and then
                root.location = (x, y, z - 0.05)
                root.rotation_euler = (0.25, 0, h)
                neck.rotation_euler = (0, 0.9 + 0.05 * math.sin(f * 0.15 + i), 0)
            else:
                if f >= peck_t:
                    ph = (f - peck_t) / 8.0
                    neck.rotation_euler = (0, 1.1 * math.sin(min(1.0, ph) * math.pi), 0)
                    if ph >= 1.0:
                        peck_t = f + r.randint(8, 50)
                else:
                    neck.rotation_euler = (0, -0.1 + 0.15 * math.sin(f * 0.4 + i), 0.4 * math.sin(f * 0.07 + i))
                h += 0.03 * math.sin(f * 0.05 + i * 1.3)
                root.location = (x, y, z + 0.006 * math.sin(f * 0.5 + i))
                root.rotation_euler = (0, 0, h)
                if f >= flap_t:
                    ph = (f - flap_t) / 14.0
                    k = 1.0 + 1.8 * abs(math.sin(ph * math.pi * 4)) if ph < 1.0 else 1.0
                    wing_l.scale = (1.3, 0.35 * k, 0.8)
                    wing_r.scale = (1.3, 0.35 * k, 0.8)
                    root.location = (x, y, z + (0.05 * math.sin(ph * math.pi) if ph < 1.0 else 0.0))
                    if ph >= 1.0:
                        flap_t = f + r.randint(60, 220)
                    wing_l.keyframe_insert("scale", frame=f)
                    wing_r.keyframe_insert("scale", frame=f)
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)
            neck.keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------------ insects
def swarm(spec, frames, night=False, bp=None, tag=""):
    """spec: {centers: [[x, y, z]], count, radius, speed, size}. Insects jitter around each center (bright in nightshot).
    "flat": crawl on a surface (no height change, slow, no buzzing jitter); "follow": bone name, the centers are offsets
    from that bone (lice on a collar); "color"/"emit": the bugs' colour (pale lice). A list adds several swarms."""
    if isinstance(spec, list):
        for k, s in enumerate(spec):
            swarm(s, frames, night, bp, tag=f"{k}_")
        return
    r = random.Random(spec.get("seed", 7))
    if spec.get("color"):
        c_ = tuple(spec["color"])
        if spec.get("matte"):
            m = L.mat(f"bug_matte_{c_}", c_, rough=1.0, spec=0.0)
        else:
            m = L.mat(f"bug_{c_}", c_, rough=0.6, emit=c_, emit_strength=spec.get("emit", 0.0))
    else:
        m = (L.mat("bug_ir", (1, 1, 1), emit=(1, 1, 1), emit_strength=6.0) if night
             else L.mat("bug", (0.03, 0.03, 0.03), rough=0.6))
    rad = spec.get("radius", 0.45)
    sp = spec.get("speed", 1.0)
    flat = spec.get("flat", False)
    fol = spec.get("follow")
    gut = L.mat("louse_gut", (0.06, 0.04, 0.03), rough=1.0, spec=0.0) if spec.get("louse") else None
    for ci, c in enumerate(spec.get("centers", [[0, 1, 1]])):
        c = Vector(c)
        for i in range(spec.get("count", 40)):
            sz = spec.get("size", 0.0045) * r.uniform(0.7, 1.3)
            ob = L.ball(f"bug{tag}{ci}_{i}", sz, (0, 0, 0), m, subdiv=1, scale=(1.6, 1, 1) if not gut else (1.7, 1.0, 0.6))
            if gut:
                g = L.ball(f"bug{tag}{ci}_{i}_gut", sz * 0.5, (0, 0, sz * 0.25), gut, subdiv=1)
                g.parent = ob
            seed = r.uniform(0, 100)
            k = r.uniform(0.6, 1.4)
            for f in range(1, frames + 1):
                t = f / FPS * sp * k
                off = Vector((noise.noise(Vector((t * 0.9, seed, 0.0))), noise.noise(Vector((seed, t * 0.9, 1.0))),
                              0.0 if flat else noise.noise(Vector((2.0, seed, t * 0.9))) * 0.6)) * rad * 2.0
                if spec.get("plane") == "xz":
                    off = Vector((off.x, 0.0, off.y))      # crawling on a hanging cloth that faces the camera
                jit = Vector((noise.noise(Vector((t * 9.0, seed, 3.0))), noise.noise(Vector((seed, t * 9.0, 4.0))),
                              noise.noise(Vector((5.0, seed, t * 9.0))))) * (0.004 if (flat or spec.get("plane")) else 0.03)
                if flat:
                    jit.z = 0.0
                if spec.get("plane") == "xz":
                    jit.y = 0.0
                if spec.get("on_span") is not None and SPANS.get(spec["on_span"]):
                    c_, rot_, w_, h_, on_ = SPANS[spec["on_span"]][f - 1]
                    u_ = max(-0.42, min(0.42, c.x + off.x / max(1e-3, w_)))
                    v_ = max(0.06, min(0.9, c.z + off.z / max(1e-3, h_) * spec.get("v_scale", 1.0)))
                    side = 0.006 if (i % 2) else -0.006
                    # the folds are +-0.012 deep: sit just proud of the cloth on either face
                    ob.location = c_ + rot_ @ Vector((u_ * w_, side * 2.4, -v_ * h_))
                    ob.rotation_euler = (0, 0, seed + t)
                    v = 1.0 if on_ else 0.0
                    ob.scale = (v, v, v)
                    ob.keyframe_insert("location", frame=f)
                    ob.keyframe_insert("scale", frame=f)
                    continue
                if isinstance(fol, (list, tuple)) and bp:
                    cc = c + bp[fol[0]][f - 1].lerp(bp[fol[1]][f - 1], fol[2] if len(fol) > 2 else 0.5)
                else:
                    cc = c + (bp[fol][f - 1] if (fol and bp and bp.get(fol)) else Vector())
                ob.location = cc + off + jit
                ob.rotation_euler = (0, 0, math.atan2(off.y, off.x) + seed)
                ob.keyframe_insert("location", frame=f)
                if "from" in spec or "to" in spec:
                    v = 1.0 if spec.get("from", 0) <= f <= spec.get("to", 10 ** 6) else 0.0
                    ob.scale = (v, v, v)
                    ob.keyframe_insert("scale", frame=f)
            if "from" in spec or "to" in spec or spec.get("on_span") is not None:
                _constant_scale(ob)


# ------------------------------------------------------------------ breath, drips, feathers, dust
def breath(spec, mouth, frames, spawn):
    """Puffs of cold breath from the mouth every `every` frames (uses tape_scene.spawn_particles 'mist')."""
    r = random.Random(spec.get("seed", 9))
    origins = []
    f = spec.get("start", 6)
    while f < frames:
        mp, fwd, up = mouth[f - 1]
        for _ in range(spec.get("count", 12)):
            v = fwd * r.uniform(0.25, 0.5) + up * r.uniform(0.0, 0.12) + fwd.cross(up) * r.uniform(-0.1, 0.1)
            origins.append((f + r.randint(0, 10), mp + fwd * 0.02, v, r.uniform(0.018, 0.034), 34))
        f += int(spec.get("every", 34) * r.uniform(0.8, 1.2))
    spawn("mist", origins, frames, -5.0, spec.get("seed", 9))


def drips(spec, frames, water_z):
    """spec: {points: [[x, y, z]], every}. A drop falls from each point; a ripple spreads where it lands."""
    r = random.Random(spec.get("seed", 11))
    drop_m = L.mat("drip_drop", (0.75, 0.85, 0.85), rough=0.05, spec=1.0, emit=(0.6, 0.7, 0.7), emit_strength=0.4)
    ring_m = L.mat("ripple_m", (0.9, 0.95, 0.95), tex="ripple.png", uv_fixed=True, tex_alpha=True, rough=0.1,
                   emit=(0.6, 0.65, 0.65), emit_strength=0.6)
    n = 0
    for pi, p in enumerate(spec.get("points", [])):
        p = Vector(p)
        f = r.randint(1, 20)
        while f < frames:
            fall = math.sqrt(2 * max(0.05, p.z - water_z) / 9.8) * FPS
            d = L.ball(f"drop{n}", 0.006, (0, 0, 0), drop_m, subdiv=1, scale=(1, 1, 1.6))
            d.scale = (0, 0, 0)
            d.keyframe_insert("scale", frame=max(0, f - 1))
            land = f + int(fall)
            for g in range(f, min(frames, land) + 1):
                t = (g - f) / FPS
                d.location = (p.x, p.y, p.z - 0.5 * 9.8 * t * t)
                d.scale = (1, 1, 1)
                d.keyframe_insert("location", frame=g)
                d.keyframe_insert("scale", frame=g)
            d.scale = (0, 0, 0)
            d.keyframe_insert("scale", frame=min(frames + 1, land + 1))
            _constant_scale(d)
            ring = L.quad(f"ripple{n}", 1.0, 1.0, (p.x, p.y, water_z + 0.004), ring_m, rot=(0, 0, 0))
            ring.scale = (0, 0, 0)
            ring.keyframe_insert("scale", frame=max(0, land - 1))
            for g in range(land, min(frames, land + 24) + 1):
                s = 0.02 + 0.32 * ((g - land) / 24.0) ** 0.6
                ring.scale = (s, s, 1)
                ring.keyframe_insert("scale", frame=g)
            ring.scale = (0, 0, 0)
            ring.keyframe_insert("scale", frame=min(frames + 1, land + 25))
            n += 1
            f += int(spec.get("every", 22) * r.uniform(0.7, 1.4))


def floaters(name, spec, frames, mat, size, fall, sway, spin):
    """Shared by feathers and dust: things drifting down through a box, wrapping to the top."""
    r = random.Random(spec.get("seed", 13))
    x0, x1, y0, y1, z0, z1 = spec.get("box", (-1, 1, 0, 2, 0.1, 2.4))
    for i in range(spec.get("count", 12)):
        ob = L.quad(f"{name}{i}", size[0], size[1], (0, 0, 0), mat, rot=(0, 0, 0))
        bx, by = r.uniform(x0, x1), r.uniform(y0, y1)
        z = r.uniform(z0, z1)
        seed = r.uniform(0, 50)
        v = fall * r.uniform(0.6, 1.3)
        for f in range(1, frames + 1):
            t = f / FPS
            zz = z1 - ((z1 - z - v * t) % (z1 - z0))
            ob.location = (bx + sway * math.sin(t * 1.7 + seed), by + sway * 0.6 * math.cos(t * 1.3 + seed), zz)
            ob.rotation_euler = (spin * math.sin(t * 2.3 + seed), spin * math.cos(t * 1.9 + seed), t * spin + seed)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------------ props held in a hand
MATS = {}   # tape_scene sets this: bone name -> per-frame world matrices


def _part(builder, parent, *a, **k):
    ob = builder(*a, **k)
    ob.parent = parent
    return ob


def build_held(name, kind, it):
    """Geometry for a hand prop, origin at the grip, upright along +Z. Returns (root, liquid pivot or None)."""
    root = _empty(name)
    liq_piv = None
    if kind in ("glass", "medglass"):
        r, h = (0.034, 0.12) if kind == "glass" else (0.022, 0.06)
        glass = L.mat("held_glass", (0.85, 0.92, 0.95), rough=0.05, spec=0.9, alpha=0.28, emit=(0.5, 0.55, 0.55), emit_strength=0.15)
        _part(L.cyl, root, f"{name}_g", r, h, (0, 0, h * 0.5 - 0.03), glass, seg=10, r2=r * 0.85, caps=False)
        _part(L.cyl, root, f"{name}_b", r * 0.85, 0.008, (0, 0, -0.026), glass, seg=10)
        liq_piv = _empty(f"{name}_lp", (0, 0, -0.022))
        liq_piv.parent = root
        lc = tuple(it.get("liquid", (0.5, 0.45, 0.3)))
        lm = L.mat(f"held_liq_{lc}", lc, rough=0.15, spec=0.6, alpha=0.85, emit=lc, emit_strength=it.get("liquid_emit", 0.35))
        _part(L.cyl, liq_piv, f"{name}_l", r * 0.86, h * 0.88, (0, 0, h * 0.44), lm, seg=10, r2=r * 0.78)
    elif kind == "canteen":
        felt = L.mat("held_felt", (0.2, 0.18, 0.12), rough=1.0, spec=0.1)
        _part(L.ball, root, f"{name}_body", 0.075, (0, 0, 0.02), felt, subdiv=2, scale=(1.0, 0.45, 1.25))
        _part(L.cyl, root, f"{name}_neck", 0.014, 0.04, (0, 0, 0.12), L.mat("held_tin", (0.3, 0.3, 0.28), rough=0.4, metal=0.6), seg=8)
        _part(L.cyl, root, f"{name}_cork", 0.012, 0.03, (0, 0, 0.15), L.mat("held_cork", (0.5, 0.36, 0.22), rough=0.9), seg=6)
    elif kind == "pillbottle":
        _part(L.cyl, root, f"{name}_b", 0.024, 0.075, (0, 0, 0.0), L.mat("held_amber", (0.55, 0.24, 0.05), rough=0.25, spec=0.7, alpha=0.85), seg=10)
        _part(L.cyl, root, f"{name}_c", 0.026, 0.02, (0, 0, 0.046), L.mat("held_cap", (0.92, 0.92, 0.9), rough=0.5), seg=10)
        _part(L.cyl, root, f"{name}_lab", 0.0245, 0.04, (0, 0, -0.002), L.mat("held_label", (0.95, 0.94, 0.9), rough=0.8), seg=10, caps=False)
    elif kind in ("notes", "clipboard"):
        board = L.mat("held_board", (0.45, 0.32, 0.18) if kind == "clipboard" else (0.92, 0.9, 0.84), rough=0.8)
        _part(L.box, root, f"{name}_bd", (0.23, 0.012, 0.31), (0, 0, 0.1), board)
        pm = L.mat(f"held_paper_{it.get('tex', 'memo.png')}", tex=it.get("tex", "memo.png"), uv_fixed=True, rough=0.9)
        _part(L.quad, root, f"{name}_pp", 0.2, 0.27, (0, -0.0075, 0.09), pm, rot=(90, 0, 0))
    elif kind == "mug":
        _part(L.cyl, root, f"{name}_m", 0.04, 0.09, (0, 0, 0.0), L.mat("held_enamel", (0.86, 0.85, 0.8), rough=0.35), seg=10)
        _part(L.cyl, root, f"{name}_rim", 0.041, 0.006, (0, 0, 0.045), L.mat("held_rim", (0.12, 0.14, 0.2), rough=0.4), seg=10)
    elif kind == "mosquito":
        # a mosquito landed on skin: slim dark body, striped legs splayed, two glassy wings folded back
        dark = L.mat("mosq_body", (0.05, 0.045, 0.04), rough=0.5)
        wing = L.mat("mosq_wing", (0.8, 0.82, 0.85), rough=0.1, spec=0.8, alpha=0.45)
        _part(L.ball, root, f"{name}_abd", 0.004, (-0.005, 0, 0.003), dark, subdiv=1, scale=(2.4, 0.8, 0.8))
        _part(L.ball, root, f"{name}_thx", 0.003, (0.004, 0, 0.004), dark, subdiv=1, scale=(1.2, 1.0, 1.0))
        _part(L.ball, root, f"{name}_head", 0.0018, (0.0075, 0, 0.004), dark, subdiv=1)
        _part(L.cyl, root, f"{name}_prob", 0.0005, 0.007, (0.0105, 0, 0.002), dark, seg=4, rot=(0, 110, 0))
        for sgn in (-1, 1):
            _part(L.box, root, f"{name}_wing{sgn}", (0.011, 0.0035, 0.0004), (-0.004, sgn * 0.0025, 0.0068), wing, rot=(0, -6, sgn * 12))
            for k, ang in enumerate((40, 90, 140)):
                a = math.radians(ang)
                _part(L.cyl, root, f"{name}_leg{sgn}{k}", 0.0004, 0.012, (0.003 + 0.005 * math.cos(a), sgn * 0.005 * math.sin(a), 0.002),
                      dark, seg=4, rot=(sgn * 70, 0, ang * sgn))
    elif kind == "smear":
        # what's left after the slap: a dark smudge of blood on the skin
        _part(L.ball, root, f"{name}_sm", 0.008, (0, 0, 0), L.mat("smear_m", (0.08, 0.02, 0.02), rough=0.9, spec=0.05), subdiv=1,
              scale=(1.6, 1.0, 0.25))
    elif kind == "cloth":
        # a shirt put down flat on the table
        cc = tuple(it.get("color", (0.8, 0.8, 0.8)))
        cm = L.mat(f"held_cloth_{it.get('tex', 'canvas.png')}_{cc}", cc, tex=it.get("tex", "canvas.png"), uv_fixed=True, rough=1.0)
        _part(L.box, root, f"{name}_cl", (0.34, 0.26, 0.008), (0, 0, 0.004), L.mat("held_cloth_side", (0.4, 0.38, 0.34), rough=1.0))
        _part(L.quad, root, f"{name}_cltop", 0.34, 0.26, (0, 0, 0.0085), cm, rot=(0, 0, 0))
    elif kind == "louse":
        # one louse pinched between finger and thumb: a pale grain that catches the candle
        lc = tuple(it.get("color", (0.34, 0.3, 0.24)))
        _part(L.ball, root, f"{name}_louse", it.get("r", 0.003), (0, 0, 0), L.mat(f"held_louse_{lc}", lc, rough=1.0, spec=0.0),
              subdiv=1, scale=(1.5, 1.0, 0.7))
    elif kind == "spoon":
        st = L.mat("held_steel", (0.75, 0.76, 0.78), rough=0.3, metal=0.8)
        _part(L.box, root, f"{name}_h", (0.012, 0.004, 0.14), (0, 0, 0.04), st)
        _part(L.ball, root, f"{name}_bowl", 0.018, (0, 0, -0.04), st, subdiv=1, scale=(1.0, 0.5, 1.4))
    else:
        _part(L.box, root, f"{name}_x", (0.05, 0.05, 0.05), (0, 0, 0), L.mat("held_misc", (0.6, 0.6, 0.6)))
    return root, liq_piv


def held(items, bp, mouth, frames, spawn, floor_z=0.0):
    """Props carried by a hand bone and keyed per frame:
      {"kind": glass|medglass|canteen|pillbottle|notes|clipboard|mug|spoon, "bone": "RightHand", "from": f0, "to": f1,
       "off": [x, y, z] (bone axes, metres), "rest": [x, y, z] (where it sits before f0; hidden if absent),
       "tilt": [[frame, deg], ...] (top tips toward the face), "yaw": deg, "fill": [[frame, 0..1], ...] (liquid level),
       "after": "drop" | "place" | "hide" | "stay", "place": [x, y, z], "spill": size, "liquid": rgb}"""
    from mathutils import Matrix, Quaternion
    r = random.Random(17)
    for n, it in enumerate(items):
        root, liq = build_held(f"held{n}", it.get("kind", "glass"), it)
        root.rotation_mode = "QUATERNION"
        M = MATS.get(it.get("bone", "RightHand"))
        f0, f1 = it.get("from", 1), it.get("to", frames)
        off = Vector(it.get("off", (0.0, 0.085, 0.03)))
        rest = Vector(it["rest"]) if it.get("rest") else None
        yaw_q = Quaternion((0, 0, 1), math.radians(it.get("yaw", 0.0)))
        after = it.get("after", "stay")
        last_p = None
        prev_p = None
        fall_v = None
        landed = None
        for f in range(1, frames + 1):
            vis = 1.0
            q = yaw_q
            if f < f0:
                if rest is None:
                    p, vis = Vector((0, 0, -50)), 0.0
                else:
                    p = rest
            elif f <= f1 or after == "stay":
                fi = min(f, f1) if after == "stay" and f > f1 else f
                m = M[fi - 1]
                R = m.to_3x3().normalized()
                p = m.translation + R @ off
                if it.get("between"):
                    # sitting on a limb: a point between two bones plus a world offset (a mosquito on a forearm)
                    a_, b_, t_ = it["between"]
                    p = bp[a_][fi - 1].lerp(bp[b_][fi - 1], t_) + Vector(it.get("woff", (0, 0, 0)))
                tilt = _keyed_val(it.get("tilt"), f)
                if tilt:
                    mp, fwd, up = mouth[fi - 1]
                    v = (Vector(it["tilt_to"]) if it.get("tilt_to") else mp) - p   # tilt_to: pour toward someone else
                    v.z = 0
                    if v.length > 1e-4:
                        ax = Vector((0, 0, 1)).cross(v.normalized())
                        q = Quaternion(ax, math.radians(tilt)) @ yaw_q
                prev_p, last_p = last_p, p.copy()
            elif after == "hide":
                p, vis = Vector((0, 0, -50)), 0.0
            elif after == "place":
                p = Vector(it["place"])
            else:   # drop: falls from the hand, tumbles, lies on its side
                if fall_v is None:
                    if it.get("drop_v"):
                        fall_v = Vector(it["drop_v"])        # thrown / knocked toward a spot the camera sees
                    else:
                        fall_v = ((last_p - prev_p) * FPS if prev_p is not None else Vector()) * 0.6 + Vector((r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), 0.3))
                    fall_p = last_p.copy()
                    spin = 0.0
                if landed is None:
                    dt = 1.0 / FPS
                    fall_v.z -= 9.8 * dt
                    fall_p = fall_p + fall_v * dt
                    spin += 14.0 * dt
                    if fall_p.z <= floor_z + 0.035:
                        fall_p.z = floor_z + 0.035
                        landed = f
                        if it.get("splash", True):
                            org = [(f, fall_p + Vector((0, 0, 0.02)), Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0.5, 1.6))) * 0.9,
                                    r.uniform(0.004, 0.008), 18) for _ in range(it.get("splash_n", 24))]
                            spawn("water", org, frames, floor_z, 71 + n)
                        if it.get("spill"):
                            _spill(f"spill{n}", fall_p, it["spill"], f, frames, floor_z)
                        if it.get("shatter"):
                            _shards(f"shard{n}", fall_p, f, frames, floor_z, it["shatter"])
                        if os.environ.get("TAPE_DEBUG"):
                            print("HELDDBG landed", n, f, tuple(round(v, 2) for v in fall_p))
                p = fall_p
                q = Quaternion((1, 0, 0), min(spin, math.pi / 2) if landed is None else math.pi / 2) @ yaw_q
            if it.get("shatter") and landed is not None:
                vis = 0.0     # the glass is gone: shards and a spill are left on the floor
            vis *= it.get("scale", 1.0)
            root.location = p
            root.rotation_quaternion = q
            root.scale = (vis, vis, vis)
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_quaternion", frame=f)
            root.keyframe_insert("scale", frame=f)
            if liq is not None:
                lv = 0.001 if landed is not None else max(0.001, _keyed_val(it.get("fill"), f, 0.85))
                liq.scale = (1, 1, lv)
                liq.keyframe_insert("scale", frame=f)
        _constant_scale(root)


def _keyed_val(keys, f, default=0.0):
    if not keys:
        return default
    if f <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= f <= b:
            u = (f - a) / max(1e-6, b - a)
            return va + (vb - va) * u * u * (3 - 2 * u)
    return keys[-1][1]


def _shards(name, p, f_on, frames, floor_z, n=18):
    """Broken glass: little clear slivers scattered round where it hit, appearing on impact."""
    r = random.Random(57)
    gm = L.mat("shard_glass", (0.85, 0.92, 0.95), rough=0.05, spec=1.0, alpha=0.6, emit=(0.6, 0.65, 0.65), emit_strength=0.35)
    for k in range(int(n)):
        a, d = r.uniform(0, math.tau), r.uniform(0.02, 0.22) ** 0.8
        ob = L.box(f"{name}_{k}", (r.uniform(0.012, 0.03), r.uniform(0.008, 0.02), 0.003),
                   (p.x + math.cos(a) * d, p.y + math.sin(a) * d, floor_z + 0.003), gm, rot=(0, 0, r.uniform(0, 180)))
        ob.scale = (0, 0, 0)
        ob.keyframe_insert("scale", frame=max(0, f_on - 1))
        ob.scale = (1, 1, 1)
        ob.keyframe_insert("scale", frame=f_on)
        _constant_scale(ob)


def _spill(name, p, size, f_on, frames, floor_z):
    m = L.mat("spill_m", (0.5, 0.48, 0.42), tex="decal_wet.png", uv_fixed=True, tex_alpha=True, rough=0.05, spec=0.9, clip=True)
    ob = L.quad(name, size, size, (p.x, p.y, floor_z + 0.003), m, rot=(0, 0, 0))
    ob.scale = (0.02, 0.02, 1)
    ob.keyframe_insert("scale", frame=max(0, f_on - 1))
    ob.keyframe_insert("scale", frame=f_on)
    ob.scale = (1, 1, 1)
    ob.keyframe_insert("scale", frame=min(frames, f_on + 30))


# ------------------------------------------------------------------ running tap, spore bursts
def stream(spec, frames, spawn):
    """A thin stream of (cloudy) water from `from` down to `to`, running between frames on[0]..on[1], splashing."""
    a, b = Vector(spec["from"]), Vector(spec["to"])
    c = tuple(spec.get("color", (0.62, 0.58, 0.46)))
    m = L.mat(f"stream_{c}", c, rough=0.05, spec=0.9, alpha=0.75, emit=c, emit_strength=spec.get("emit", 0.5))
    ln = (a - b).length
    piv = _empty("stream_piv", a)
    s = L.cyl("stream", spec.get("r", 0.0055), ln, (0, 0, -ln / 2), m, seg=6)
    s.parent = piv
    f0, f1 = spec.get("on", (1, frames))
    r = random.Random(23)
    for f in range(1, frames + 1):
        on = 1.0 if f0 <= f <= f1 else 0.0
        w = 1.0 + 0.25 * math.sin(f * 2.3)
        piv.scale = (w * on, w * on, on)
        piv.rotation_euler = (0.03 * math.sin(f * 1.7), 0.03 * math.sin(f * 2.9), 0)
        piv.keyframe_insert("scale", frame=f)
        piv.keyframe_insert("rotation_euler", frame=f)
    _constant_scale(piv)
    if spec.get("splash", True):
        org = []
        for f in range(f0, min(frames, f1) + 1, 2):
            for _ in range(2):
                org.append((f, b + Vector((r.uniform(-0.01, 0.01), r.uniform(-0.01, 0.01), 0.005)),
                            Vector((r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), r.uniform(0.3, 0.9))), r.uniform(0.003, 0.005), 8))
        spawn("water", org, frames, spec.get("floor", b.z - 0.05), 29)


def puff(items, bp, frames, spawn, floor_z=0.0):
    """Spore bursts: [{"frame": f, "at": [x, y, z] or {"bone": name, "off": [..]}, "count": 220, "speed": 0.9,
    "dir": [x, y, z], "dur": 10, "cloud": size}] - a cloud of grey-green specks thrown out, drifting and settling,
    plus (cloud) a volumetric puff that swells and thins out."""
    import bpy
    r = random.Random(31)
    for n, it in enumerate(items):
        f0 = it["frame"]
        at = it["at"]
        org = []
        for k in range(it.get("count", 220)):
            f = min(frames, f0 + int(r.random() ** 2 * it.get("dur", 10)))
            c = (bp[at["bone"]][f - 1] + Vector(at.get("off", (0, 0, 0)))) if isinstance(at, dict) else Vector(at)
            d = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.6, 1))).normalized()
            v = (d + Vector(it.get("dir", (0, 0, 0.3)))) * it.get("speed", 0.9) * r.uniform(0.3, 1.2)
            org.append((f, c + d * r.uniform(0, 0.06), v, r.uniform(0.004, it.get("r", 0.014)), r.randint(70, 150)))
        spawn("spore_dark" if it.get("dark") else "spore", org, frames, floor_z, 90 + n)
        if it.get("cloud"):
            c0 = Vector(at) if not isinstance(at, dict) else bp[at["bone"]][f0 - 1] + Vector(at.get("off", (0, 0, 0)))
            m = bpy.data.materials.new(f"spore_cloud{n}")
            m.use_nodes = True
            nt = m.node_tree
            for nd in list(nt.nodes):
                if nd.type != "OUTPUT_MATERIAL":
                    nt.nodes.remove(nd)
            out = next(nd for nd in nt.nodes if nd.type == "OUTPUT_MATERIAL")
            vol = nt.nodes.new("ShaderNodeVolumePrincipled")
            vol.inputs["Color"].default_value = (*it.get("color", (0.55, 0.58, 0.46)), 1.0)
            # a soft ball of dust: density falls off from the middle, broken up with noise
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ln = nt.nodes.new("ShaderNodeVectorMath")
            ln.operation = "LENGTH"
            nt.links.new(tc.outputs["Object"], ln.inputs[0])
            fall = nt.nodes.new("ShaderNodeMapRange")
            fall.inputs["From Min"].default_value = 1.0
            fall.inputs["From Max"].default_value = 0.2
            nt.links.new(ln.outputs["Value"], fall.inputs["Value"])
            nz = nt.nodes.new("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value = 3.0
            nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            nt.links.new(fall.outputs["Result"], mul.inputs[0])
            nt.links.new(nz.outputs["Fac"], mul.inputs[1])
            dens = nt.nodes.new("ShaderNodeMath")
            dens.operation = "MULTIPLY"
            nt.links.new(mul.outputs[0], dens.inputs[0])
            nt.links.new(dens.outputs[0], vol.inputs["Density"])
            nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
            ob = L.ball(f"spore_cloud{n}", 1.0, (c0.x, c0.y, c0.z), m, subdiv=2)
            size = it["cloud"]
            peak = it.get("density", 6.0)
            for f in range(1, frames + 1):
                u = (f - f0) / 30.0
                s = 0.001 if f < f0 else size * (0.25 + 0.75 * min(1.0, u) ** 0.5) * (1.0 + 0.15 * max(0.0, u - 1.0))
                ob.scale = (s, s, s * 0.8)
                ob.location = (c0.x, c0.y, c0.z + 0.05 * max(0.0, u))
                ob.keyframe_insert("scale", frame=f)
                ob.keyframe_insert("location", frame=f)
                dens.inputs[1].default_value = 0.0 if f < f0 else peak * max(0.0, 1.0 - max(0.0, u - 0.3) / 3.2)
                dens.inputs[1].keyframe_insert("default_value", frame=f)


SPANS = {}   # span index -> per-frame (centre, rotation, width, height, shown): lice crawl on it (swarm "on_span")


def span(items, frames):
    """A cloth held taut between two hands - the shirt seam run along a candle flame ('chatting' for lice):
    [{"bones": ["LeftHand", "RightHand"], "from": f0, "to": f1, "h": 0.3, "lean": [x, y, z], "tex": "shirt_seam.png",
      "reach": 0.08}] - the top edge (the seam) runs between the palms, the cloth hangs down along `lean`."""
    import bmesh
    import bpy
    from mathutils import Matrix
    for n, it in enumerate(items):
        h = it.get("h", 0.3)
        bm = bmesh.new()
        uv = bm.loops.layers.uv.verify()
        # a few soft folds (zig-zag in depth) and a sag along the hem, so it reads as cloth, not a board
        cols, rows = 10, 3
        grid = []
        for j in range(rows + 1):
            row = []
            for i in range(cols + 1):
                u, v = i / cols, j / rows
                depth = it.get("folds", 0.007) * math.sin(i * 1.9 + j * 0.7) * (0.4 + v)
                sag = -0.25 * h * v * (4 * u * (1 - u)) * 0.3
                row.append(bm.verts.new((u - 0.5, depth, -h * v + sag)))
            grid.append(row)
        for j in range(rows):
            for i in range(cols):
                f_ = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
                for lp, (uu, vv) in zip(f_.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    lp[uv].uv = (uu / cols, 1 - vv / rows)
        me = bpy.data.meshes.new(f"span{n}")
        bm.to_mesh(me)
        bm.free()
        for poly in me.polygons:
            poly.use_smooth = True
        ob = bpy.data.objects.new(f"span{n}", me)
        L.col().objects.link(ob)
        c_ = tuple(it.get("color", (0.8, 0.8, 0.8)))
        me.materials.append(L.mat(f"span_{it.get('tex', 'canvas.png')}_{c_}", c_, tex=it.get("tex", "canvas.png"), uv_fixed=True, rough=1.0))
        ob.data.materials[0].use_backface_culling = False
        ob.rotation_mode = "QUATERNION"
        a_, b_ = it.get("bones", ("LeftHand", "RightHand"))
        Ma, Mb = MATS[a_], MATS[b_]
        reach = it.get("reach", 0.08)
        f0, f1 = it.get("from", 1), it.get("to", frames)
        lean = Vector(it.get("lean", (0, 0, 0)))
        SPANS[n] = []
        for f in range(1, frames + 1):
            on = f0 <= f <= f1
            ma, mb = Ma[f - 1], Mb[f - 1]
            pa = ma.translation + ma.to_3x3().normalized() @ Vector((0, reach, 0))
            pb = mb.translation + mb.to_3x3().normalized() @ Vector((0, reach, 0))
            x = (pb - pa)
            ln = max(0.05, x.length)
            x.normalize()
            down = (Vector((0, 0, -1)) + lean)
            down = (down - x * down.dot(x)).normalized()
            zl = -down
            yl = zl.cross(x)
            rot = Matrix((x, yl, zl)).transposed()
            ob.location = (pa + pb) / 2
            ob.rotation_quaternion = rot.to_quaternion()
            SPANS[n].append(((pa + pb) / 2, rot, ln + 0.08, h, on))
            ob.scale = (ln + 0.08, 1, 1) if on else (0, 0, 0)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
            ob.keyframe_insert("scale", frame=f)
        _constant_scale(ob)


def flare(items, frames):
    """A louse dropping off the seam into the candle: a grain falls `fall_frames` from `fall_from` to `at`, then the flame
    spits - a small bright flare that swells and dies over ~5 frames, with a matching light pulse.
    [{"frame": f, "at": [x, y, z], "fall_from": [x, y, z], "fall_frames": 6, "r": 0.003, "size": 0.012, "energy": 2.0}]"""
    for n, it in enumerate(items):
        f0 = it["frame"]
        at = Vector(it["at"])
        if it.get("fall_from"):
            a = Vector(it["fall_from"])
            ff = it.get("fall_frames", 6)
            lc = tuple(it.get("color", (0.34, 0.3, 0.24)))
            g = L.ball(f"flare_louse{n}", it.get("r", 0.003), (0, 0, 0), L.mat(f"held_louse_{lc}", lc, rough=1.0, spec=0.0), subdiv=1,
                       scale=(1.5, 1.0, 0.7))
            for f in range(1, frames + 1):
                u = (f - (f0 - ff)) / max(1, ff)
                vis = 1.0 if 0.0 <= u < 1.0 else 0.0
                uu = min(max(u, 0.0), 1.0)
                g.location = a.lerp(at, uu * uu)
                g.scale = (vis * 1.5, vis, vis * 0.7)
                g.keyframe_insert("location", frame=f)
                g.keyframe_insert("scale", frame=f)
            _constant_scale(g)
        fm = L.mat(f"flare_m{n}", (1, 0.9, 0.6), emit=(1.0, 0.8, 0.45), emit_strength=it.get("emit", 30.0))
        b = L.ball(f"flare{n}", 1.0, (at.x, at.y, at.z + 0.01), fm, subdiv=1, scale=(0.7, 0.7, 1.6))
        try:
            b.visible_shadow = False
        except AttributeError:
            pass
        lo = L.light(f"flare_l{n}", "POINT", (at.x, at.y, at.z + 0.02), (1.0, 0.75, 0.4), 0.0, size=0.02, shadow=False)
        size = it.get("size", 0.012)
        for f in range(0, frames + 2):
            k = f - f0
            shape = (0.5, 1.0, 0.95, 0.8, 0.6, 0.42, 0.28, 0.16, 0.08)
            amt = 0.0 if k < 0 or k >= len(shape) else shape[k]
            s_ = max(1e-4, size * amt)
            b.scale = (s_ * 0.7, s_ * 0.7, s_ * 1.6)
            b.keyframe_insert("scale", frame=f)
            lo.data.energy = it.get("energy", 2.0) * amt * L.LIGHT_SCALE
            lo.data.keyframe_insert("energy", frame=f)


def apply(props, anchors, bp, mouth, frames, spawn, night=False):
    if not props:
        return
    if props.get("rats"):
        rats(props["rats"], frames, night)
    if props.get("chickens"):
        chickens(props["chickens"], anchors, frames)
    if props.get("span"):
        span(props["span"], frames)
    if props.get("flare"):
        flare(props["flare"], frames)
    if props.get("swarm"):
        swarm(props["swarm"], frames, night, bp)
    if props.get("held"):
        held(props["held"], bp, mouth, frames, spawn, props.get("floor", anchors.get("floor", 0.0)))
    if props.get("stream"):
        stream(props["stream"], frames, spawn)
    if props.get("puff"):
        puff(props["puff"], bp, frames, spawn, props.get("floor", anchors.get("floor", 0.0)))
    if props.get("breath"):
        breath(props["breath"], mouth, frames, spawn)
    if props.get("drips"):
        drips(props["drips"], frames, anchors.get("water_z", 0.0))
    if props.get("feathers"):
        fm = L.mat("feather", (0.92, 0.9, 0.86), rough=0.9)
        floaters("feather", props["feathers"], frames, fm, (0.025, 0.06), 0.12, 0.12, 2.5)
    if props.get("dust"):
        dm = L.mat("dust", (1, 0.95, 0.8), emit=(1.0, 0.92, 0.75), emit_strength=3.0 * DUST_EMIT)
        floaters("dust", props["dust"], frames, dm, (0.006, 0.006), 0.02, 0.05, 1.0)
