"""Sets for the 1919 trench films: a front-line trench (day / dusk / night, rain, gas), a dugout, a regimental aid
post and no man's land at dusk.

Same conventions as tape_sets.py: metres, floor at z=0, camera at -Y looking toward +Y, the soldier faces -Y.
Weather and battle dressing (rain, drifting mist or gas, flares, distant shell flashes) are keyed over tape_lib.FRAMES.
"""

import math
import random

import bpy
import tape_lib as _TL
import dress_1919 as DR
from tape_lib import FLICKER, ball, box, cyl, light, mat, quad, slab, world


def _frames():
    return _TL.FRAMES


def _linear(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in _TL._fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


# ------------------------------------------------------------------ materials
def M_mud():
    return mat("w1_mud", tex="mud.png", tile=1.1, rough=0.35, spec=0.6)


def M_earth():
    return mat("w1_earth", tex="earth_wall.png", tile=1.2, rough=0.95)


def M_bags():
    return mat("w1_bags", tex="sandbag.png", tile=0.9, rough=0.95)


def M_planks():
    return mat("w1_revet", tex="revetment.png", tile=1.0, rough=0.85)


def M_duck():
    return mat("w1_duck", tex="duckboard.png", tile=0.6, rough=0.7)


def M_timber():
    return mat("w1_timber", tex="timber.png", tile=0.8, rough=0.85)


# ------------------------------------------------------------------ props
def sandbag(x, y, z, yaw=0.0, s=1.0):
    return box("bag", (0.52 * s, 0.30 * s, 0.17 * s), (x, y, z), M_bags(), rot=(random.uniform(-4, 4), random.uniform(-3, 3), yaw))


def bag_row(x0, x1, y, z, along="x", layers=2, jitter=0.03, s=1.0):
    r = random.Random(int(x0 * 100 + y * 37 + z * 11))
    for lay in range(layers):
        zz = z + lay * 0.16 * s
        off = 0.26 * s if lay % 2 else 0.0
        t = (x0 if along == "x" else y) + off
        end = x1
        while t < end:
            if along == "x":
                sandbag(t + 0.26 * s, y + r.uniform(-jitter, jitter), zz + 0.085 * s, r.uniform(-6, 6), s)
            else:
                sandbag(x0 + r.uniform(-jitter, jitter), t + 0.26 * s, zz + 0.085 * s, 90 + r.uniform(-6, 6), s)
            t += 0.5 * s


def crate(x, y, z=0.0, yaw=0.0, w=0.62, d=0.34, h=0.3):
    m = mat("w1_crate", tex="crate_saa.png", uv_fixed=False, tile=0.62, rough=0.8)
    return box("crate", (w, d, h), (x, y, z + h / 2), m, rot=(0, 0, yaw))


def rifle(x, y, lean=18.0, yaw=0.0):
    wood = mat("w1_stock", (0.32, 0.2, 0.1), rough=0.6)
    steel = mat("w1_gun", (0.12, 0.12, 0.13), rough=0.4, metal=0.7)
    piv = bpy.data.objects.new("rifle", None)
    _TL.col().objects.link(piv)
    piv.location = (x, y, 0.0)
    piv.rotation_euler = (math.radians(lean), 0, math.radians(yaw))
    parts = [box("stock", (0.05, 0.035, 0.75), (0, 0, 0.38), wood), box("barrel", (0.02, 0.02, 0.45), (0, 0, 0.98), steel),
             box("bolt", (0.06, 0.02, 0.02), (0.03, 0, 0.72), steel)]
    for p in parts:
        p.parent = piv
    return piv


def helmet(x, y, z, tilt=0.0, yaw=0.0):
    """A spare helmet like the soldier's own: a rounded, dark green-grey steel shell lying upside-down or on its side,
    matt so it never reads as a pale disc."""
    m = mat("w1_helmet", (0.065, 0.078, 0.055), rough=0.92, metal=0.0, spec=0.1)
    h = ball("helmet", 0.15, (x, y, z), m, subdiv=2, scale=(1.0, 1.12, 0.62))
    h.rotation_euler = (math.radians(tilt), 0, math.radians(yaw))
    # keep only the upper half: a shell, not a ball
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(h.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01], context="VERTS")
    bm.to_mesh(h.data)
    bm.free()
    h.data.update()
    return h


def lantern(name, loc, energy=40.0, flicker=0.35, seed=0, hang=0.0):
    """Hurricane lantern: tin base and cap, glowing glass, a warm point light."""
    tin = mat("w1_tin", (0.25, 0.24, 0.22), rough=0.5, metal=0.6)
    # an unlit lantern (energy 0) is dark glass, not a white-hot one that lights nothing
    glow = mat(f"{name}_glass", (1.0, 0.85, 0.6) if energy > 0 else (0.25, 0.22, 0.18), emit=(1.0, 0.72, 0.38),
               emit_strength=6.0 if energy > 0 else 0.0, rough=0.2)
    x, y, z = loc
    cyl(f"{name}_base", 0.06, 0.04, (x, y, z - 0.09), tin, seg=8)
    cyl(f"{name}_glass", 0.045, 0.13, (x, y, z), glow, seg=8)
    cyl(f"{name}_cap", 0.05, 0.05, (x, y, z + 0.09), tin, seg=8, r2=0.02)
    if hang:
        cyl(f"{name}_wire", 0.003, hang, (x, y, z + 0.11 + hang / 2), tin, seg=4)
    lo = light(name, "POINT", (x, y, z), (1.0, 0.72, 0.42), energy, size=0.05)
    FLICKER.append((lo, glow, energy * _TL.LIGHT_SCALE, "lamp", flicker, seed))
    return lo


def candle(name, loc, energy=6.0, seed=0, flicker=0.6):
    wax = mat("w1_wax", (0.85, 0.8, 0.68), rough=0.6)
    fl = mat(f"{name}_flame", (1, 0.8, 0.4), emit=(1.0, 0.7, 0.3), emit_strength=12.0)
    x, y, z = loc
    cyl(f"{name}_wax", 0.015, 0.09, (x, y, z + 0.045), wax, seg=6)
    ball(f"{name}_fl", 0.008, (x, y, z + 0.105), fl, subdiv=1, scale=(1, 1, 1.8))
    lo = light(name, "POINT", (x, y, z + 0.12), (1.0, 0.68, 0.34), energy, size=0.02)
    FLICKER.append((lo, fl, energy * _TL.LIGHT_SCALE, "lamp", flicker, seed))
    return lo


def stretcher(cx, cy, top, yaw=0.0, legs=True):
    pole = mat("w1_pole", (0.36, 0.25, 0.14), rough=0.7)
    cv = mat("w1_stretch", tex="canvas_stretcher.png", tile=0.8, rough=0.95)
    L, W = 2.2, 0.58
    sx, sy = (W, L) if yaw == 0 else (L, W)
    box("str_canvas", (sx - 0.08, sy - 0.25, 0.02), (cx, cy, top), cv)
    for s in (-1, 1):
        if yaw == 0:
            box("str_pole", (0.04, L, 0.04), (cx + s * W / 2, cy, top), pole)
        else:
            box("str_pole", (L, 0.04, 0.04), (cx, cy + s * W / 2, top), pole)
    if legs:
        # two light trestles: a thin cross bar on four slim legs each, so they don't wall off the shot
        trestle = mat("w1_trestle", (0.32, 0.24, 0.15), rough=0.8)
        for e in (-1, 1):
            for sd in (-1, 1):
                if yaw == 0:
                    box("trestle_leg", (0.035, 0.035, top), (cx + sd * (W / 2 + 0.02), cy + e * (L / 2 - 0.3), top / 2), trestle)
                else:
                    box("trestle_leg", (0.035, 0.035, top), (cx + e * (L / 2 - 0.3), cy + sd * (W / 2 + 0.02), top / 2), trestle)
            if yaw == 0:
                box("trestle_bar", (W + 0.08, 0.035, 0.035), (cx, cy + e * (L / 2 - 0.3), top - 0.05), trestle)
            else:
                box("trestle_bar", (0.035, W + 0.08, 0.035), (cx + e * (L / 2 - 0.3), cy, top - 0.05), trestle)


def wire_fence(y, x0, x1, z0, h=0.7):
    wm = mat("w1_wire", tex="barbed.png", uv_fixed=True, tex_alpha=True, clip=True, rough=0.6)
    post = mat("w1_post", (0.22, 0.18, 0.13), rough=0.9)
    x = x0
    while x < x1:
        cyl("picket", 0.02, h + 0.2, (x, y, z0 + (h + 0.2) / 2 - 0.1), post, seg=5, rot=(random.uniform(-10, 10), random.uniform(-10, 10), 0))
        x += 1.3
    quad("wire", x1 - x0, h * 0.8, ((x0 + x1) / 2, y, z0 + h * 0.5), wm, rot=(90, 0, 0))


# ------------------------------------------------------------------ weather and battle
def sky(tex, emit, y=14.0, z=4.0, w=40.0, h=16.0):
    quad("sky", w, h, (0.0, y, z), mat(f"w1_{tex}", tex=tex, uv_fixed=True, tex_emit=True, emit_strength=emit, rough=1.0),
         rot=(90, 0, 0))
    # a ceiling of sky for shots that look up out of the trench
    quad("sky_top", w, 30.0, (0.0, 0.0, 9.0), mat(f"w1_{tex}_top", tex=tex, uv_fixed=True, tex_emit=True, emit_strength=emit * 0.9, rough=1.0),
         rot=(180, 0, 0))


def horizon(tex, y=10.0, z=2.6, w=30.0, h=4.0):
    quad("horizon", w, h, (0.0, y, z), mat(f"w1_{tex}", tex=tex, uv_fixed=True, tex_alpha=True, clip=True, rough=1.0), rot=(90, 0, 0))


def rain(area=(-2.5, 2.5, -3.0, 6.0), z=4.0, count=2200, speed=7.0, frames=None):
    """Falling rain streaks (a particle emitter rendering thin bright streaks aligned to their velocity)."""
    frames = frames or _frames()
    x0, x1, y0, y1 = area
    streak_m = mat("w1_rain", (0.8, 0.82, 0.85), rough=0.1, emit=(0.7, 0.72, 0.75), emit_strength=0.5, alpha=0.55)
    streak = box("rain_streak", (0.16, 0.004, 0.004), (0, 0, -50), streak_m)
    em = quad("rain_emitter", x1 - x0, y1 - y0, ((x0 + x1) / 2, (y0 + y1) / 2, z), mat("w1_emit", (0, 0, 0)), rot=(0, 0, 0))
    mod = em.modifiers.new("rain", "PARTICLE_SYSTEM")
    ps = em.particle_systems[0].settings
    ps.count = count
    ps.frame_start = -40
    ps.frame_end = frames + 2
    ps.lifetime = 50
    ps.emit_from = "FACE"
    ps.normal_factor = -speed
    ps.factor_random = 0.6
    ps.render_type = "OBJECT"
    ps.instance_object = streak
    ps.particle_size = 1.0
    ps.size_random = 0.4
    ps.use_rotations = True
    ps.rotation_mode = "VEL"
    try:
        ps.use_render_emitter = False
    except AttributeError:
        em.show_instancer_for_render = False
    ps.effector_weights.gravity = 0.4
    return em


def mist(box_=(-2.5, 2.5, -2.5, 8.0, 0.0, 1.6), density=0.05, color=(0.85, 0.85, 0.8), anis=0.3):
    """A low bank of mist (or gas) as a volume: gives the trench depth and lets lantern light glow."""
    x0, x1, y0, y1, z0, z1 = box_
    m = bpy.data.materials.new(f"w1_mist_{density}_{color}")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = (*color, 1.0)
    vol.inputs["Anisotropy"].default_value = anis
    # thicker near the ground, patchy
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    grad = nt.nodes.new("ShaderNodeMath")
    grad.operation = "SUBTRACT"
    grad.inputs[0].default_value = 1.0
    nt.links.new(sep.outputs["Z"], grad.inputs[1])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(grad.outputs[0], mul.inputs[0])
    nt.links.new(nz.outputs["Fac"], mul.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    mul2.inputs[1].default_value = density * 2.4
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    nt.links.new(mul2.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    ob = box("mist", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m)
    # drift the noise slowly
    for f in (1, _frames() + 1):
        ob.location.x = (x0 + x1) / 2 + (0.0 if f == 1 else 0.35)
        ob.keyframe_insert("location", frame=f)
    _linear(ob)
    return ob


def flare(start=10, x=1.5, y=9.0, z0=9.0, fall=2.6, energy=9000.0):
    """A Very-light flare drifting down beyond the parapet: hard white light swinging the shadows."""
    fm = mat("w1_flare", (1, 1, 1), emit=(1.0, 0.97, 0.9), emit_strength=60.0)
    b = ball("flare", 0.06, (x, y, z0), fm, subdiv=1)
    try:
        b.visible_shadow = False   # the light sits inside the ball: don't let the ball shadow its own light
    except AttributeError:
        pass
    lo = light("flare_l", "POINT", (x, y, z0), (1.0, 0.96, 0.88), energy, size=0.1)
    n = _frames()
    for f in range(1, n + 1):
        t = max(0, f - start) / 30.0
        zz = z0 - fall * t * 0.1   # drifting down slowly under its little parachute
        xx = x + 0.12 * math.sin(t * 1.3)
        on = 1.0 if f >= start else 0.0
        b.location = (xx, y, zz)
        lo.location = (xx, y, zz)
        b.scale = (on, on, on)
        lo.data.energy = energy * _TL.LIGHT_SCALE * on * (0.85 + 0.15 * math.sin(f * 2.7))
        for o, k in ((b, "location"), (lo, "location"), (b, "scale")):
            o.keyframe_insert(k, frame=f)
        lo.data.keyframe_insert("energy", frame=f)
    return lo


def shell_flashes(count=3, seed=5, energy=2600.0, y=16.0, every=None):
    """Distant artillery: brief orange-white flashes lighting the sky beyond the parapet."""
    r = random.Random(seed)
    n = _frames()
    lo = light("shellflash", "AREA", (r.uniform(-6, 6), y, 2.5), (1.0, 0.82, 0.6), 0.0, size=12.0, size_y=4.0,
               rot=(90, 0, 0), shadow=False)
    hits = sorted(r.sample(range(8, max(9, n - 8)), min(count, max(1, n - 16))))
    for f in range(0, n + 2):
        e = 0.0
        for h in hits:
            if h <= f < h + 6:
                e = max(e, energy * (1.0 - (f - h) / 6.0) ** 1.5)
        lo.data.energy = e * _TL.LIGHT_SCALE
        lo.data.keyframe_insert("energy", frame=f)
    return lo


# ------------------------------------------------------------------ the trench
def set_trench(o):
    """Front-line trench running away from the camera (+Y). Walls at x = +-half, duckboards down the middle, a fire
    step on the right, sandbag parapets, wire and a ruined horizon beyond, sky above."""
    random.seed(o.get("seed", 3))
    tod = o.get("time", "day")          # day | dusk | night
    reskin(o.get("skin"))
    half = o.get("half", 0.9)
    depth = o.get("depth", 2.0)
    y0, y1 = -4.0, o.get("length", 5.0)
    if tod == "night":
        world((0.16, 0.18, 0.26), 0.55)
        light("moon", "SUN", (0, 0, 10), (0.7, 0.78, 1.0), o.get("moon", 0.35), rot=(35, 0, 160))
    elif tod == "dusk":
        world((0.55, 0.45, 0.38), 0.55)
    else:
        world((0.62, 0.63, 0.64), 0.9)
    # floor: mud, duckboards down the middle
    slab("mud", -half - 0.2, half + 0.2, y0, y1 + 1.5, -0.08, 0.0, M_mud())
    slab("duckboard", -0.36, 0.36, y0, y1, 0.0, 0.05, M_duck())
    # walls: revetted planks low and earth/bags high on the left, corrugated iron + wicker on the right
    slab("wall_l_low", -half - 0.08, -half, y0, y1, 0.0, 1.25, M_planks())
    slab("wall_l_high", -half - 0.3, -half - 0.05, y0, y1, 1.2, depth, M_earth())
    wright = mat("w1_corr", tex="corrugated.png", tile=1.0, rough=0.6, metal=0.3) if o.get("iron", True) else mat("w1_wicker", tex="wicker.png", tile=1.0)
    slab("wall_r_low", half, half + 0.08, y0, y1, 0.0, 1.5, wright)
    slab("wall_r_high", half + 0.05, half + 0.3, y0, y1, 1.45, depth, M_earth())
    # fire step on the right
    fs = o.get("firestep", True)
    if fs:
        slab("firestep", half - 0.42, half, y0, y1, 0.0, 0.45, M_bags())
        slab("firestep_top", half - 0.44, half, y0, y1, 0.45, 0.48, M_timber())
    # revetment posts
    post = M_timber()
    y = y0
    while y < y1:
        slab("post_l", -half - 0.02, -half + 0.06, y, y + 0.1, 0, 1.3, post)
        slab("post_r", half - 0.06, half + 0.02, y + 0.6, y + 0.7, 0, 1.55, post)
        y += 1.4
    # parapet and parados of sandbags
    bag_row(-half - 0.6, -half + 0.1, 0, depth, along="y", layers=0)
    for side in (-1, 1):
        xx = side * (half + 0.15)
        yy = y0
        r = random.Random(7 + side)
        while yy < y1:
            for lay in range(3):
                sandbag(xx + r.uniform(-0.05, 0.05), yy + (0.25 if lay % 2 else 0.0) + 0.25, depth + 0.085 + lay * 0.16,
                        90 + r.uniform(-8, 8))
            yy += 0.5
    # traverse at the far end and a sign
    slab("traverse", -half - 0.3, half + 0.3, y1, y1 + 0.6, 0, depth + 0.3, M_earth())
    yy = -half
    while yy < half:
        sandbag(yy + 0.25, y1 - 0.02, 0.6, 0)
        yy += 0.52
    sign_tex = o.get("sign", "sign_alley.png")
    if sign_tex:
        quad("trench_sign", 0.5, 0.25, (o.get("sign_x", -0.3), y1 - 0.06, 1.55), mat(f"w1_{sign_tex}", tex=sign_tex, uv_fixed=True, rough=0.8),
             rot=(90, 0, 0))
    # beyond the top: wire, ruined horizon, sky
    wire_fence(y1 + 3.0, -6, 6, depth + 0.1)
    wire_fence(-half - 2.5, -6, 6, depth + 0.1) if o.get("wire_near") else None
    horizon(o.get("horizon_tex") or ("horizon_night.png" if tod == "night" else "horizon.png"), y=12.0, z=depth + 0.9)
    sky(o.get("sky_tex") or {"day": "sky_overcast.png", "dusk": "sky_dusk.png", "night": "sky_night.png"}[tod],
        {"day": 1.6, "dusk": 1.4, "night": 0.5}[tod] * o.get("sky_e", 1.0), y=16.0, z=depth + 4.0)
    # light from above: the sky through the slot of the trench
    if tod != "night":
        light("skyslot", "AREA", (0.0, (y0 + y1) / 2, depth + 1.2), (0.92, 0.94, 1.0) if tod == "day" else (1.0, 0.82, 0.62),
              o.get("sky_light", 260.0), size=2.2, size_y=y1 - y0)
        light("sun", "SUN", (0, 0, 10), (1.0, 0.95, 0.88) if tod == "day" else (1.0, 0.7, 0.45), o.get("sun", 1.2),
              rot=(40, 0, 25 if tod == "day" else -70))
    # set dressing along the trench
    r = random.Random(o.get("seed", 3))
    crate(-half + 0.35, y1 - 1.0, 0.05, 8)
    crate(-half + 0.36, y1 - 1.0, 0.35, -5)
    rifle(-half + 0.08, 0.8, lean=-14, yaw=0)
    rifle(half - 0.5, 2.6, lean=12, yaw=180)
    if fs:
        helmet(half - 0.22, 1.8, 0.52)
    cyl("bucket", 0.13, 0.26, (-half + 0.3, -1.6, 0.13), mat("w1_bucket", (0.3, 0.3, 0.29), rough=0.5, metal=0.5), seg=10, r2=0.11)
    if o.get("lantern"):
        lantern("trench_lantern", o["lantern"], energy=o.get("lantern_e", 70.0), seed=3, hang=0.15)
    if tod == "night":
        # the flare drifts down over the middle of the shot, just beyond the right-hand parapet
        flare(start=o.get("flare_at", 12), x=o.get("flare_x", 0.35), y=o.get("flare_y", min(y1 - 1.0, 3.0)), z0=o.get("flare_z", 7.5),
              energy=o.get("flare_e", 9000.0))
    if o.get("shells", 0):
        shell_flashes(o["shells"], seed=o.get("seed", 3) + 11)
    if o.get("rain"):
        rain(area=(-half - 0.4, half + 0.4, -3.0, y1), z=depth + 1.5, count=int(o.get("rain_n", 1800)))
    if o.get("mist"):
        m = o["mist"]
        mist((-half - 0.2, half + 0.2, y0, y1 + 0.5, 0.0, m.get("h", 1.2)), m.get("d", 0.05), tuple(m.get("c", (0.85, 0.85, 0.8))))
    if o.get("snowfall"):
        snow(area=(-half - 0.6, half + 0.6, -3.0, y1), z=depth + 1.6, count=int(o["snowfall"]))
    if o.get("barrel"):
        water_butt(*o["barrel"])
    for b in o.get("boards", []):
        tex, bx, by, bz, bw, bh, brz = b
        quad("board", bw, bh, (bx, by, bz), mat(f"w1_{tex}", tex=tex, uv_fixed=True, rough=0.8), rot=(90, 0, brz))
    if o.get("dress", True):
        DR.dress_trench(o, half, depth, y0, y1, tod, fs)
    return {"floor": 0.0, "step": (half - 0.22, 0.48), "half": half}


# ------------------------------------------------------------------ the dugout
def set_dugout(o):
    """A low timber-lined dugout: bunk against the back wall, a table with a candle, a hanging lantern, steps up to a
    gas curtain at the left, earth showing between the boards. Shells overhead shake dust down."""
    random.seed(o.get("seed", 5))
    world((0.35, 0.3, 0.26), o.get("ambient", 0.22))
    x0, x1, y0, y1, h = -2.0, 2.0, -2.6, 2.0, 2.05
    slab("floor", x0, x1, y0, y1, -0.05, 0.0, M_duck())
    slab("ceiling", x0, x1, y0, y1, h, h + 0.05, M_timber())
    for name, (a, b, c, d) in {"back": (x0, x1, y1, y1 + 0.06), "left": (x0 - 0.06, x0, y0, y1), "right": (x1, x1 + 0.06, y0, y1),
                               "front": (x0, x1, y0 - 0.06, y0)}.items():
        slab(f"dwall_{name}", a, b, c, d, 0, h, M_planks() if name != "right" else M_earth())
    for x in (-1.3, 0.0, 1.3):   # ceiling beams and props
        slab("beam", x - 0.08, x + 0.08, y0, y1, h - 0.16, h, M_timber())
        slab("prop_post", x - 0.07, x + 0.07, y1 - 0.14, y1, 0, h, M_timber())
    # bunk: timber frame with chicken-wire bed and a blanket
    bx, by = o.get("bunk", (0.4, 1.45))
    top = 0.55
    slab("bunk_frame", bx - 1.05, bx + 1.05, by - 0.42, by + 0.42, top - 0.12, top - 0.04, M_timber())
    for dx in (-1.0, 1.0):
        for dy in (-0.38, 0.38):
            slab("bunk_leg", bx + dx - 0.04, bx + dx + 0.04, by + dy - 0.04, by + dy + 0.04, 0, top - 0.04, M_timber())
    slab("bunk_blanket", bx - 1.0, bx + 0.9, by - 0.4, by + 0.4, top - 0.04, top + 0.03, mat("w1_blanket", tex="blanket_army.png", tile=0.9))
    if o.get("pack", True):
        box("bunk_pack", (0.4, 0.3, 0.18), (bx - 0.8, by + 0.05, top + 0.12), mat("w1_pack", (0.17, 0.155, 0.11), rough=0.95))
    # table, candle, letter, photo
    tx, ty = o.get("table", (-1.15, 0.6))
    slab("table_top", tx - 0.45, tx + 0.45, ty - 0.3, ty + 0.3, 0.72, 0.76, M_timber())
    for dx in (-0.4, 0.4):
        for dy in (-0.25, 0.25):
            slab("table_leg", tx + dx - 0.03, tx + dx + 0.03, ty + dy - 0.03, ty + dy + 0.03, 0, 0.72, M_timber())
    candle("dug_candle", (tx + 0.15, ty, 0.76), energy=o.get("candle_e", 22.0), seed=21, flicker=o.get("candle_flicker", 0.6))
    quad("letter", 0.2, 0.26, (tx - 0.12, ty - 0.05, 0.765), mat("w1_letter", tex="letter.png", uv_fixed=True, rough=0.9), rot=(0, 0, 12))
    crate(tx + 0.1, ty - 0.7, 0.0, 10, h=0.42)
    # map on the wall, photo pinned, helmet on a nail
    quad("trench_map", 0.5, 0.38, (bx + 0.2, y1 - 0.01, 1.45), mat("w1_map", tex="map_trench.png", uv_fixed=True, rough=0.9), rot=(90, 0, 0))
    quad("photo", 0.1, 0.13, (bx - 0.45, y1 - 0.01, 1.3), mat("w1_photo", tex="photo_sweetheart.png", uv_fixed=True, rough=0.9), rot=(90, 0, 0))
    helmet(x1 - 0.18, 0.4, 1.55, tilt=80)
    rifle(x1 - 0.12, -0.6, lean=-10, yaw=90)
    # steps up to the gas curtain (left), a cold grey daylight spilling down
    for k in range(5):
        slab("step", x0 + 0.0, x0 + 0.9, -1.9 + k * 0.3, -1.6 + k * 0.3, 0, 0.2 + k * 0.2, M_timber())
    # the gas curtain: a damp, dark army blanket (a light texture here read as a glowing grey slab on camera)
    quad("gas_curtain", 0.9, 1.0, (x0 + 0.45, -0.3, 1.5), mat("w1_curtain", (0.16, 0.14, 0.11), rough=1.0), rot=(90, 0, 0))
    # a little cold daylight spilling down the steps (kept low: close to the curtain it blew it out to white)
    light("daylight_in", "AREA", (x0 + 0.45, -1.7, 1.75), (0.8, 0.85, 0.95), o.get("day_e", 12.0), size=0.6, size_y=0.4)
    lantern("dug_lantern", o.get("lantern", (0.3, 0.2, 1.65)), energy=o.get("lantern_e", 140.0), seed=4, hang=0.22)
    light("dug_fill", "POINT", (0.0, -1.8, 1.7), (0.85, 0.75, 0.6), o.get("fill", 35.0), size=0.6, shadow=False)
    if o.get("shells", 2):
        # each shell overhead: the lantern dips and dust falls (dust props are added in the spec)
        r = random.Random(o.get("seed", 5))
        n = _frames()
        hits = sorted(r.sample(range(15, max(16, n - 10)), min(o.get("shells", 2), max(1, n - 25))))
        lo = bpy.data.objects.get("dug_lantern")
        if lo is not None:
            base = lo.data.energy
            for f in range(0, n + 2):
                k = 1.0
                for hh in hits:
                    if hh <= f < hh + 8:
                        k = min(k, 0.25 + 0.75 * (f - hh) / 8.0)
                lo.data.energy = base * k
                lo.data.keyframe_insert("energy", frame=f)
    if o.get("mould"):
        mouldy(o["mould"], x0, x1, y0, y1, h)
    extra_lights(o.get("lights", []))
    if o.get("upper_bunk", False):
        # a second tier above the bunk, on four tall posts
        ut = top + 0.75
        for dx in (-1.0, 1.0):
            for dy in (-0.38, 0.38):
                slab("ubunk_post", bx + dx - 0.04, bx + dx + 0.04, by + dy - 0.04, by + dy + 0.04, 0, ut, M_timber())
        slab("ubunk_frame", bx - 1.05, bx + 1.05, by - 0.42, by + 0.42, ut - 0.08, ut, M_timber())
        slab("ubunk_blanket", bx - 1.0, bx + 0.9, by - 0.4, by + 0.4, ut, ut + 0.06, mat("w1_blanket", tex="blanket_army.png", tile=0.9))
    if o.get("groundsheet"):
        gx, gy = o["groundsheet"]
        quad("groundsheet", 0.9, 2.0, (gx, gy, 0.006), mat("w1_groundsheet", (0.16, 0.15, 0.12), rough=0.6, spec=0.3), rot=(0, 0, 90))
    if o.get("door_flash"):
        # shells landing up top: the light at the head of the steps flares orange-white through the gas curtain's edges
        fl = light("door_flash", "AREA", (x0 + 0.45, -1.75, 1.95), (1.0, 0.82, 0.6), 0.0, size=0.9, size_y=0.6)
        n = _frames()
        for f in range(0, n + 2):
            e = 0.0
            for hf in o["door_flash"]:
                if hf <= f < hf + 10:
                    e = max(e, o.get("door_flash_e", 900.0) * (1.0 - (f - hf) / 10.0) ** 1.6)
            fl.data.energy = e * _TL.LIGHT_SCALE
            fl.data.keyframe_insert("energy", frame=f)
    if o.get("dress", True):
        DR.dress_dugout(o, x0, x1, y0, y1, h, (tx, ty), (bx, by))
    return {"floor": 0.0, "bed_top": top, "bed": (bx, by), "seat": (tx + 0.1, ty - 0.7, 0.42), "upper_top": top + 0.75}


# ------------------------------------------------------------------ regimental aid post
def set_aidpost(o):
    """A deep aid post under a corrugated-iron roof: stretchers on trestles, a lantern, a dressing table, a canvas screen."""
    random.seed(o.get("seed", 9))
    world((0.4, 0.36, 0.3), o.get("ambient", 0.25))
    x0, x1, y0, y1, h = -2.2, 2.2, -2.8, 2.2, 2.25
    slab("floor", x0, x1, y0, y1, -0.05, 0.0, M_duck())
    corr = mat("w1_corr_roof", tex="corrugated.png", tile=0.9, rough=0.6, metal=0.3)
    # arched roof from tilted iron panels
    for k in range(7):
        a = math.radians(-60 + k * 20)
        cx, cz = math.sin(a) * 2.25, 0.25 + math.cos(a) * 2.0
        box("roof", (0.8, 5.2, 0.03), (cx, -0.3, cz), corr, rot=(0, math.degrees(a), 0))
    slab("back", x0, x1, y1, y1 + 0.06, 0, h + 0.3, M_bags())
    slab("left", x0 - 0.06, x0, y0, y1, 0, 1.0, M_planks())
    slab("right", x1, x1 + 0.06, y0, y1, 0, 1.0, M_planks())
    bx, by = o.get("bed", (0.35, 0.8))
    top = 0.62
    stretcher(bx, by, top)
    stretcher(-1.45, 0.6, 0.3, legs=False)
    slab("blanket_on", bx - 0.25, bx + 0.25, by - 0.3, by + 0.85, top + 0.01, top + 0.07, mat("w1_blanket", tex="blanket_army.png", tile=0.9))
    # dressing table: bottles, a basin, bandages
    slab("dress_table", 1.35, 2.1, 1.3, 2.1, 0.8, 0.84, M_timber())
    for dx in (1.4, 2.05):
        for dy in (1.35, 2.05):
            slab("dt_leg", dx - 0.03, dx + 0.03, dy - 0.03, dy + 0.03, 0, 0.8, M_timber())
    glass = mat("w1_bottle", (0.3, 0.35, 0.3), rough=0.1, spec=0.8, alpha=0.6)
    for k in range(4):
        cyl("bottle", 0.035, 0.18, (1.5 + k * 0.13, 1.85, 0.93), glass, seg=8)
    cyl("basin", 0.16, 0.06, (1.85, 1.5, 0.87), mat("w1_enamel", (0.86, 0.86, 0.82), rough=0.3), seg=12, r2=0.12)
    box("bandages", (0.2, 0.12, 0.06), (1.55, 1.5, 0.87), mat("w1_bandage", (0.9, 0.88, 0.82), rough=0.95))
    quad("rap_sign", 0.5, 0.25, (-0.8, y1 - 0.01, 1.7), mat("w1_rap", tex="sign_aidpost.png", uv_fixed=True, rough=0.8), rot=(90, 0, 0))
    # canvas screen on a timber frame, tucked in the back-left corner (it sat at the camera's near edge, too bright)
    scr = mat("w1_canvas", tex="canvas.png", tile=0.8, rough=1.0)
    quad("screen", 1.1, 1.3, (-1.75, 1.7, 0.8), scr, rot=(90, 0, -35))
    for dx in (-0.45, 0.45):
        px_ = -1.75 + dx * math.cos(math.radians(-35))
        py_ = 1.7 + dx * math.sin(math.radians(-35))
        slab("screen_post", px_ - 0.025, px_ + 0.025, py_ - 0.025, py_ + 0.025, 0.0, 1.48, M_timber())
    if o.get("crate_seat"):
        sx_, sy_ = o["crate_seat"]
        crate(sx_, sy_, 0.0, 4, w=0.56, d=0.42, h=o.get("seat_h", 0.46))
    lantern("rap_lantern", o.get("lantern", (0.3, 0.6, 1.95)), energy=o.get("lantern_e", 170.0), seed=6, hang=0.25)
    lantern("rap_lantern2", (1.7, 1.7, 1.2), energy=o.get("lantern2_e", 45.0), seed=7)
    light("rap_fill", "POINT", (0.0, -1.8, 1.8), (0.85, 0.78, 0.65), o.get("fill", 45.0), size=0.6, shadow=False)
    extra_lights(o.get("lights", []))
    if o.get("backdrop"):
        # a pale sheet hung on the back wall: the dark bottle and tube stand out against it
        bx_, by_, bz_, bw_, bh_ = o["backdrop"]
        quad("sheet_backdrop", bw_, bh_, (bx_, by_, bz_), mat("w1_canvas", tex="canvas.png", tile=0.8, rough=1.0), rot=(90, 0, 0))
    if o.get("transfusion"):
        transfusion(*o["transfusion"])
    if o.get("lab"):
        field_lab(*o["lab"])
        # the canvas screen in the back corner would stand in front of the serum chart
        for ob in bpy.data.objects:
            if ob.name.split(".")[0] in ("screen", "screen_post"):
                ob.hide_render = True
                ob.hide_viewport = True
    if o.get("quinine"):
        quinine(*o["quinine"])
    if o.get("dress", True):
        DR.dress_aidpost(o, x0, x1, y0, y1, (bx, by))
    return {"floor": 0.0, "bed_top": top, "bed": (bx, by)}


# ------------------------------------------------------------------ no man's land
def set_nomansland(o):
    """Open, shell-torn ground at dusk: mud, crater rims, wire pickets, shattered stumps, a low mist."""
    random.seed(o.get("seed", 13))
    tod = o.get("time", "dusk")
    world((0.5, 0.42, 0.36) if tod == "dusk" else (0.12, 0.13, 0.18), 0.6 if tod == "dusk" else 0.25)
    slab("ground", -12, 12, -6, 20, -0.1, 0.0, M_mud())
    r = random.Random(o.get("seed", 13))
    earth = M_earth()
    for k in range(9):   # crater rims: flattened rings of mounds
        cx, cy, rr = r.uniform(-5, 5), r.uniform(1.5, 14), r.uniform(0.8, 1.8)
        for j in range(10):
            a = j / 10 * math.tau
            ball("rim", rr * 0.35, (cx + math.cos(a) * rr, cy + math.sin(a) * rr, -0.05), earth, subdiv=1, scale=(1.3, 1.3, 0.35))
        quad("crater_water", rr * 1.4, rr * 1.4, (cx, cy, -0.04), mat("w1_pool", (0.12, 0.12, 0.11), rough=0.05, spec=1.0), rot=(0, 0, 0))
    for k in range(6):   # stumps
        sx, sy = r.uniform(-6, 6), r.uniform(4, 16)
        cyl("stump", r.uniform(0.08, 0.16), r.uniform(0.6, 2.6), (sx, sy, 0.6), mat("w1_stump", (0.2, 0.16, 0.12), rough=0.95), seg=6,
            rot=(r.uniform(-12, 12), r.uniform(-12, 12), 0))
    wire_fence(3.2, -5, 5, 0.0)
    wire_fence(9.0, -7, 7, 0.0)
    # wide enough that a camera turning to follow the soldier never runs off the end of the sky
    horizon("horizon.png" if tod == "dusk" else "horizon_night.png", y=18.0, z=1.2, w=150.0)
    sky("sky_dusk.png" if tod == "dusk" else "sky_night.png", 1.4 if tod == "dusk" else 0.5, y=22.0, z=4.5, w=220.0, h=16.0)
    light("low_sun", "SUN", (0, 0, 10), (1.0, 0.68, 0.42), o.get("sun", 2.0), rot=(78, 0, 180))
    light("nml_fill", "AREA", (0.0, -2.0, 4.0), (0.8, 0.8, 0.9), o.get("fill", 80.0), size=6.0)
    if tod == "night":
        flare(start=o.get("flare_at", 10), y=6.0, z0=10.0, energy=o.get("flare_e", 9000.0))
    if o.get("shells", 0):
        shell_flashes(o["shells"], seed=o.get("seed", 13) + 3, y=22.0)
    if o.get("mist", True):
        m = o.get("mist") if isinstance(o.get("mist"), dict) else {}
        mist((-8, 8, -2, 18, 0.0, m.get("h", 0.9)), m.get("d", 0.04), tuple(m.get("c", (0.85, 0.85, 0.82))))
    if o.get("rain"):
        rain(area=(-4, 4, -2.5, 8.0), z=4.0, count=int(o.get("rain_n", 2200)))
    if o.get("dress", True):
        DR.dress_nomansland(o, o.get("seed", 13))
    return {"floor": 0.0}


# ------------------------------------------------------------------ v6.1: Transmission / Abilities films
def reskin(kind):
    """Winter or desert trench: register the trench materials under their usual names before the set asks for them."""
    if kind == "snow":
        mat("w1_mud", tex="snow_ground.png", tile=1.1, rough=0.75, spec=0.3)
        mat("w1_earth", tex="earth_snow.png", tile=1.2, rough=0.9)
        mat("w1_bags", tex="sandbag_snow.png", tile=0.9, rough=0.9)
        mat("w1_duck", tex="duckboard_snow.png", tile=0.6, rough=0.75)
        mat("w1_revet", tex="revetment_frost.png", tile=1.0, rough=0.85)
    elif kind == "sand":
        mat("w1_mud", tex="sand.png", tile=1.1, rough=0.95, spec=0.2)
        mat("w1_earth", tex="sand_wall.png", tile=1.2, rough=0.95)
        mat("w1_bags", tex="sandbag_dry.png", tile=0.9, rough=0.95)
        mat("w1_revet", tex="revetment_dry.png", tile=1.0, rough=0.9)
        mat("w1_duck", (1.15, 1.08, 0.95), tex="duckboard.png", tile=0.6, rough=0.8)


def snow(area=(-2.5, 2.5, -3.0, 6.0), z=4.0, count=900, frames=None):
    """Big slow flakes drifting down (a particle emitter like the rain, with brownian wander)."""
    frames = frames or _frames()
    x0, x1, y0, y1 = area
    fm = mat("w1_flake", (0.95, 0.95, 0.97), rough=0.9, emit=(0.85, 0.86, 0.9), emit_strength=0.5)
    flake = ball("flake", 0.011, (0, 0, -50), fm, subdiv=1, scale=(1, 1, 0.6))
    em = quad("snow_emitter", x1 - x0, y1 - y0, ((x0 + x1) / 2, (y0 + y1) / 2, z), mat("w1_emit", (0, 0, 0)), rot=(0, 0, 0))
    em.modifiers.new("snow", "PARTICLE_SYSTEM")
    ps = em.particle_systems[0].settings
    ps.count = count
    ps.frame_start = -260
    ps.frame_end = frames + 2
    ps.lifetime = 300
    ps.emit_from = "FACE"
    ps.normal_factor = -0.55
    ps.factor_random = 0.25
    ps.brownian_factor = 0.35
    ps.render_type = "OBJECT"
    ps.instance_object = flake
    ps.particle_size = 1.0
    ps.size_random = 0.5
    try:
        ps.use_render_emitter = False
    except AttributeError:
        em.show_instancer_for_render = False
    ps.effector_weights.gravity = 0.02
    return em


def water_butt(x, y, r=0.3, h=0.85, board=True):
    """A rain barrel by the trench wall, brim-full of brown standing water, a board saying what it is."""
    staves = mat("w1_staves", (0.42, 0.3, 0.18), tex="timber.png", tile=0.5, rough=0.85)
    hoop = mat("w1_hoop", (0.14, 0.13, 0.12), rough=0.5, metal=0.6)
    cyl("butt", r, h, (x, y, h / 2), staves, seg=12, r2=r * 0.92, caps=False)
    cyl("butt_bottom", r * 0.95, 0.03, (x, y, 0.03), staves, seg=12)
    for z in (0.12, h * 0.5, h - 0.08):
        cyl("butt_hoop", r * (1.01 - 0.08 * z / h) + 0.008, 0.035, (x, y, z), hoop, seg=12, caps=False)
    cyl("butt_water", r * 0.9, 0.01, (x, y, h - 0.07), mat("w1_brown_water", (0.06, 0.05, 0.035), rough=0.85, spec=0.08), seg=12)
    scum = mat("w1_scum", (0.2, 0.19, 0.13), rough=0.95, spec=0.1)
    rr = random.Random(int(x * 100 + y * 10))
    for k in range(9):
        a, d = rr.uniform(0, 6.28), rr.uniform(0, r * 0.75)
        box("scum", (0.05, 0.03, 0.004), (x + math.cos(a) * d, y + math.sin(a) * d, h - 0.063), scum, rot=(0, 0, rr.uniform(0, 180)))
    if board:
        stake = mat("w1_post", (0.22, 0.18, 0.13), rough=0.9)
        slab("board_stake", x - 0.02, x + 0.02, y + r + 0.05, y + r + 0.09, 0, 1.45, stake)
        quad("board_water", 0.46, 0.23, (x + 0.06, y + r + 0.03, 1.3), mat("w1_board_water", tex="board_water.png", uv_fixed=True, rough=0.8),
             rot=(90, 0, 25))


def mouldy(spots, x0, x1, y0, y1, h):
    """Fungus blooming on the dugout's timbers: furry pale patches and bracket fungi on the props."""
    fm = mat("w1_fungus", (1, 1, 1), tex="fungus_timber.png", uv_fixed=True, tex_alpha=True, clip=True, rough=0.95)
    br = mat("w1_bracket", (0.36, 0.33, 0.26), rough=0.95, spec=0.1)
    rr = random.Random(77)
    for k, (wall, u, z, sz) in enumerate(spots):
        if wall == "back":
            quad(f"fungus{k}", sz, sz * rr.uniform(0.7, 1.1), (u, y1 - 0.004 - k * 0.0004, z), fm, rot=(90, rr.uniform(-30, 30), 0))
        elif wall == "left":
            quad(f"fungus{k}", sz, sz * rr.uniform(0.7, 1.1), (x0 + 0.004 + k * 0.0004, u, z), fm, rot=(90, rr.uniform(-30, 30), 90))
        elif wall == "right":
            quad(f"fungus{k}", sz, sz * rr.uniform(0.7, 1.1), (x1 - 0.004 - k * 0.0004, u, z), fm, rot=(90, rr.uniform(-30, 30), -90))
        elif wall == "ceil":
            quad(f"fungus{k}", sz, sz, (u, z, h - 0.165), fm, rot=(180, 0, rr.uniform(0, 180)))
        elif wall == "bracket":
            # a shelf of bracket fungi stepping up a prop post: u = x of the post, z = height
            for j in range(3):
                ball("bracket", 0.05 + 0.015 * j, (u + rr.uniform(-0.03, 0.03), y1 - 0.15, z + j * 0.09), br, subdiv=1, scale=(1.2, 0.8, 0.28))


def extra_lights(lights):
    """Soft unshadowed fills for dark sets: [[x, y, z, energy], ...] (warm, like lantern bounce)."""
    for k, l in enumerate(lights):
        light(f"extra_fill{k}", "POINT", tuple(l[:3]), tuple(l[4]) if len(l) > 4 else (1.0, 0.82, 0.6), l[3], size=0.5, shadow=False)


def transfusion(x, y, z, tx, ty, tz, big=1.0):
    """An early transfusion: a glass bottle of blood hung upside down from a timber stand, a rubber tube down to the
    arm, drops falling in the glass drip chamber."""
    post = M_timber()
    slab("tr_post", x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0, z + 0.2, post)
    slab("tr_arm", x - 0.03, x + 0.25, y - 0.02, y + 0.02, z + 0.15, z + 0.2, post)
    slab("tr_foot", x - 0.25, x + 0.25, y - 0.04, y + 0.04, 0, 0.04, post)
    glass = mat("w1_tr_glass", (0.8, 0.86, 0.85), rough=0.3, spec=0.15, alpha=0.12)
    blood = mat("w1_tr_blood", (0.12, 0.0, 0.008), rough=0.3, spec=0.4)
    bx = x + 0.2
    cyl("tr_bottle", 0.085 * big, 0.27 * big, (bx, y, z - 0.02), glass, seg=12)
    cyl("tr_blood", 0.08 * big, 0.23 * big, (bx, y, z - 0.04 * big), blood, seg=12)
    cyl("tr_neck", 0.025 * big, 0.07, (bx, y, z - 0.19 * big), glass, seg=8)
    cyl("tr_wire", 0.003, 0.17, (bx, y, z + 0.16), mat("w1_tin", (0.25, 0.24, 0.22), rough=0.5, metal=0.6), seg=4)
    cyl("tr_chamber", 0.014 * big, 0.07 * big, (bx, y, z - 0.24 * big), glass, seg=8)
    from mathutils import Vector
    rub = mat("w1_rubber", (0.18, 0.1, 0.06), rough=0.5)
    p0, p2 = Vector((bx, y, z - 0.28 * big)), Vector((tx, ty, tz))
    p1 = (p0 + p2) / 2 + Vector((0, 0, -0.3))
    pts = [p0 * (1 - t) ** 2 + p1 * 2 * (1 - t) * t + p2 * t * t for t in [i / 10 for i in range(11)]]
    for a, b in zip(pts, pts[1:]):
        ob = cyl("tr_tube", 0.011 * big, (b - a).length, (a + b) / 2, rub, seg=6)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    box("tr_bandage", (0.09, 0.09, 0.06), (tx, ty, tz), mat("w1_bandage", (0.9, 0.88, 0.82), rough=0.95))
    drop = mat("w1_tr_drop", (0.3, 0.01, 0.02), rough=0.1, spec=0.8)
    n = _frames()
    for k in range(3):
        d = ball(f"tr_drip{k}", 0.005 * big, (bx, y, z - 0.21 * big), drop, subdiv=1)
        for f in range(1, n + 1):
            ph = ((f + k * 16) % 48) / 16.0
            d.location.z = z - 0.21 * big - (0.05 * big * ph * ph if ph < 1.0 else 0.055 * big)
            d.scale = (1, 1, 1) if ph < 1.0 else (0, 0, 0)
            d.keyframe_insert("location", frame=f)
            d.keyframe_insert("scale", frame=f)


def field_lab(tx, ty, yaw=0.0, chart=None):
    """An R.A.M.C. field laboratory bench: a brass microscope, slides, culture dishes, a rack of tubes, stain bottles,
    a spirit lamp and an open notebook; the serum-trials board on the wall. The bench is built along X at the origin and
    turned by `yaw` about (tx, ty) (-90: its long side against the left wall, the microscope toward the room)."""
    before = set(bpy.data.objects)
    _bench(0.0, 0.0)
    piv = bpy.data.objects.new("lab_pivot", None)
    _TL.col().objects.link(piv)
    piv.location = (tx, ty, 0.0)
    piv.rotation_euler = (0, 0, math.radians(yaw))
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not piv:
            ob.parent = piv
    if chart:
        cx, cy, cz, crz = chart
        quad("serum_chart", 0.8, 0.7, (cx, cy, cz), mat("w1_chart_serum", tex="chart_serum.png", uv_fixed=True, rough=0.85), rot=(90, 0, crz))


def _bench(tx, ty):
    top = 0.82
    slab("lab_top", tx - 0.65, tx + 0.65, ty - 0.32, ty + 0.32, top - 0.04, top, M_timber())
    for dx in (-0.6, 0.6):
        for dy in (-0.27, 0.27):
            slab("lab_leg", tx + dx - 0.03, tx + dx + 0.03, ty + dy - 0.03, ty + dy + 0.03, 0, top - 0.04, M_timber())
    brass = mat("w1_brass", (0.62, 0.46, 0.2), rough=0.3, metal=0.8)
    black = mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    mx, my = tx + 0.15, ty + 0.05
    box("mic_foot", (0.16, 0.12, 0.03), (mx, my, top + 0.015), black)
    box("mic_pillar", (0.03, 0.03, 0.2), (mx, my + 0.04, top + 0.13), black)
    cyl("mic_tube", 0.024, 0.2, (mx + 0.03, my, top + 0.27), brass, seg=10, rot=(0, 25, 0))
    cyl("mic_stage", 0.06, 0.01, (mx, my, top + 0.1), black, seg=10)
    glass = mat("w1_lab_glass", (0.8, 0.86, 0.85), rough=0.05, spec=0.9, alpha=0.35)
    for k in range(4):
        cyl("dish", 0.05, 0.015, (tx - 0.4 + (k % 2) * 0.11, ty - 0.12 + (k // 2) * 0.11, top + 0.008), glass, seg=10)
        cyl("culture", 0.045, 0.004, (tx - 0.4 + (k % 2) * 0.11, ty - 0.12 + (k // 2) * 0.11, top + 0.004),
            mat("w1_agar", (0.55, 0.45, 0.3), rough=0.6), seg=10)
    box("tube_rack", (0.28, 0.07, 0.06), (tx - 0.1, ty + 0.2, top + 0.03), M_timber())
    for k in range(6):
        cyl("lab_tube", 0.01, 0.12, (tx - 0.22 + k * 0.048, ty + 0.2, top + 0.09), glass, seg=6)
    for k, c in enumerate([(0.12, 0.1, 0.2), (0.2, 0.08, 0.06), (0.1, 0.12, 0.1)]):
        cyl("stain", 0.025, 0.1, (tx + 0.45 + k * 0.06, ty + 0.18, top + 0.05), mat(f"w1_stain{k}", c, rough=0.1, spec=0.8), seg=8)
    cyl("spirit_lamp", 0.035, 0.06, (tx + 0.5, ty - 0.12, top + 0.03), glass, seg=8)
    candle("spirit_flame", (tx + 0.5, ty - 0.12, top + 0.02), energy=4.0, seed=31)
    quad("notebook", 0.22, 0.28, (tx - 0.05, ty - 0.12, top + 0.004), mat("w1_letter", tex="letter.png", uv_fixed=True, rough=0.9), rot=(0, 0, -8))


def quinine(x, y, label_yaw=0.0):
    """A crate by the stretcher: the quinine bottle (label turned to the camera), a medicine glass, a spoon."""
    box("quin_crate", (0.5, 0.4, 0.42), (x, y, 0.21), mat("w1_plain_crate", (0.5, 0.4, 0.28), tex="timber.png", tile=0.6, rough=0.85), rot=(0, 0, 6))
    dark = mat("w1_dark_glass", (0.12, 0.09, 0.05), rough=0.1, spec=0.8)
    cyl("quin_bottle", 0.065, 0.24, (x - 0.08, y, 0.42 + 0.12), dark, seg=12)
    cyl("quin_neck", 0.022, 0.06, (x - 0.08, y, 0.42 + 0.27), dark, seg=8)
    ly = math.radians(label_yaw)
    quad("quin_label", 0.12, 0.09, (x - 0.08 + 0.066 * math.sin(ly), y - 0.066 * math.cos(ly), 0.42 + 0.12),
         mat("w1_label_quinine", tex="label_quinine.png", uv_fixed=True, rough=0.85), rot=(90, 0, label_yaw))
    cyl("quin_glass", 0.022, 0.05, (x + 0.1, y - 0.05, 0.445), mat("w1_lab_glass", (0.8, 0.86, 0.85), rough=0.05, spec=0.9, alpha=0.35), seg=8)
    box("quin_spoon", (0.12, 0.012, 0.004), (x + 0.08, y + 0.1, 0.424), mat("w1_tin", (0.25, 0.24, 0.22), rough=0.5, metal=0.6), rot=(0, 0, 30))


def set_loft(o):
    """A pigeon loft behind the lines: the barn set with its 1997 notice and electric lamp taken out, pigeon holes on
    the back wall, a lantern, the PIGEON LOFT board."""
    import tape_sets_tx as TX
    a = TX.set_barn(dict(o, poster=False, lamp=False))
    wood = M_timber()
    # pigeon holes: a grid of boxes on the back wall
    hx0 = o.get("holes_x", 1.3)
    for row in range(3):
        for col in range(5):
            x, z = hx0 + col * 0.34, 1.35 + row * 0.3
            slab("hole_shelf", x - 0.17, x + 0.17, 2.6, 2.98, z - 0.02, z, wood)
            slab("hole_div", x - 0.17, x - 0.15, 2.6, 2.98, z, z + 0.28, wood)
    quad("hole_back", 1.8, 0.95, (hx0 + 0.65, 2.97, 1.75), mat("w1_hole_dark", (0.05, 0.045, 0.04), rough=1.0), rot=(90, 0, 0))
    light("loft_fill", "POINT", (0.2, -1.2, 2.2), (1.0, 0.86, 0.66), o.get("fill", 60.0), size=0.6, shadow=False)
    quad("loft_board", 0.6, 0.3, (1.075, 0.592, 1.6), mat("w1_board_loft", tex="board_loft.png", uv_fixed=True, rough=0.8), rot=(90, 0, 0))
    lantern("loft_lantern", o.get("lantern", (-0.4, 0.3, 2.2)), energy=o.get("lantern_e", 60.0), seed=8, hang=0.3)
    if o.get("door_leaf", True):
        # the door is pulled most of the way to: a slit of daylight instead of a white wall
        planks = mat("w1_door_planks", (0.42, 0.32, 0.2), tex="planks.png", tile=0.6, rough=0.9)
        box("loft_door", (0.95, 0.05, 2.2), (0.47, 2.94, 1.1), planks, rot=(0, 0, -6))
        for z in (0.4, 1.8):
            box("loft_door_brace", (0.95, 0.03, 0.1), (0.47, 2.9, z), mat("w1_timber", tex="timber.png", tile=0.8, rough=0.85), rot=(0, 0, -6))
    if o.get("basket"):
        # a wicker carrier basket on a crate, the kind the birds went up the line in
        kx, ky = o["basket"]
        crate(kx, ky, 0.0, 10, w=0.55, d=0.42, h=0.42)
        box("pigeon_basket", (0.5, 0.36, 0.3), (kx, ky, 0.57), mat("w1_wicker", tex="wicker.png", tile=0.35, rough=0.95), rot=(0, 0, 10))
        box("pigeon_basket_lid", (0.52, 0.38, 0.03), (kx, ky, 0.735), mat("w1_wicker", tex="wicker.png", tile=0.35, rough=0.95), rot=(0, 0, 10))
    perches = []
    for col in range(5):
        for row in range(3):
            if (col + row) % 2 == 0:
                perches.append((hx0 + col * 0.34, 2.75, 1.35 + row * 0.3))
    return dict(a, perches=perches)


SETS = {"trench": set_trench, "dugout": set_dugout, "aidpost": set_aidpost, "nomansland": set_nomansland, "loft": set_loft}
