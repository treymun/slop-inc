"""Set dressing for the 1919 trench films: the everyday clutter of a Western Front line, kept low-poly (the films are
320x240 through an old-film pass). Called at the end of each set builder in tape_sets_1919.py.

Everything here is period detail rather than story: telephone cable stapled along the revetment, a box periscope on the
parapet, a stoneware rum jar, ration tins and a dixie, a smouldering brazier, picks and shovels, a gas gong (a hanging
shell case), picket posts and wire against the sky, fallen sandbags, puddles on the trench floor and mud splashed up the
walls. Dugouts get a candle in a bottle, a greatcoat on a nail, playing cards and pinned postcards; the aid post gets
wicker panniers, splints, used dressings and an enamel bucket; no man's land gets knife rests, corkscrew pickets and
debris. Signs are plain text (no protected emblems).
"""
import math
import random

import bpy
from mathutils import Vector

import tape_lib as _TL
from tape_lib import FLICKER, ball, box, cyl, light, mat, quad, slab

# ------------------------------------------------------------------ materials (shared, created once)


def _m(name, *a, **k):
    return bpy.data.materials.get(name) or mat(name, *a, **k)


def M_iron():
    return _m("d1_iron", (0.10, 0.09, 0.08), rough=0.75, metal=0.6)


def M_rust():
    return _m("d1_rust", (0.26, 0.13, 0.07), rough=0.9, metal=0.2)


def M_wood():
    return _m("d1_wood", tex="timber.png", tile=0.6, rough=0.9)


def M_canvas_dark():
    return _m("d1_canvas", (0.20, 0.18, 0.13), rough=1.0)


def M_tin():
    return _m("d1_tin", tex="label_tin.png", uv_fixed=True, rough=0.6, metal=0.3)


def M_brass():
    return _m("d1_brass", (0.45, 0.32, 0.12), rough=0.45, metal=0.8)


def M_bag():
    return _m("d1_bag", tex="sandbag.png", tile=0.5, rough=1.0)


def M_cable():
    return _m("d1_cable", (0.05, 0.05, 0.05), rough=0.6)


# ------------------------------------------------------------------ small props


def cable(points, r=0.006, name="tel_cable"):
    """A sagging cable through `points` (world coords): a bevelled poly curve."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 0
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for i, p in enumerate(points):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(M_cable())
    return ob


def sag_line(a, b, sag=0.05, n=8):
    pts = []
    for i in range(n + 1):
        t = i / n
        p = Vector(a).lerp(Vector(b), t)
        p.z -= sag * 4.0 * t * (1 - t)
        pts.append(tuple(p))
    return pts


def rum_jar(x, y, z=0.0, yaw=0.0):
    """Stoneware rum jar: buff shoulder over a brown body, a short neck with a cork."""
    m = _m("d1_jar", tex="label_srd.png", uv_fixed=True, rough=0.4, spec=0.5)
    body = cyl("rum_jar", 0.11, 0.26, (x, y, z + 0.13), m, seg=10, r2=0.09)
    body.rotation_euler = (0, 0, math.radians(yaw))
    cyl("rum_neck", 0.035, 0.06, (x, y, z + 0.29), m, seg=8)
    cyl("rum_cork", 0.03, 0.03, (x, y, z + 0.335), _m("d1_cork", (0.42, 0.30, 0.18), rough=1.0), seg=6)
    return body


def ration_tins(x, y, z=0.0, n=3, seed=0):
    r = random.Random(seed)
    for k in range(n):
        tx, ty = x + r.uniform(-0.12, 0.12), y + r.uniform(-0.12, 0.12)
        lying = r.random() < 0.4
        t = cyl("ration_tin", 0.045, 0.09, (tx, ty, z + (0.045 if lying else 0.045)), M_tin(), seg=8,
                rot=(90 if lying else 0, 0, r.uniform(0, 360)))
        t.location.z = z + 0.045


def dixie(x, y, z=0.0):
    """A field kitchen dixie (oval cooking pot) with its lid."""
    d = cyl("dixie", 0.17, 0.2, (x, y, z + 0.1), M_iron(), seg=10)
    d.scale = (1.0, 0.7, 1.0)
    lid = cyl("dixie_lid", 0.175, 0.02, (x, y, z + 0.21), M_iron(), seg=10)
    lid.scale = (1.0, 0.7, 1.0)
    return d


def mess_tin(x, y, z, yaw=0.0):
    # a dull, dented D-shaped mess tin with its folding handle
    m = _m("d1_alu", (0.10, 0.10, 0.095), rough=0.7, metal=0.4)
    t = cyl("mess_tin", 0.065, 0.045, (x, y, z + 0.022), m, seg=8, rot=(0, 0, yaw))
    t.scale = (1.0, 0.65, 1.0)
    box("mess_tin_handle", (0.14, 0.012, 0.008), (x + 0.09 * math.cos(math.radians(yaw)), y + 0.09 * math.sin(math.radians(yaw)), z + 0.04),
        m, rot=(0, 0, yaw))


def brazier(x, y, z=0.0, energy=25.0, seed=0):
    """A pierced bucket on three legs with glowing coke: a small warm light and a flicker."""
    b = cyl("brazier", 0.16, 0.3, (x, y, z + 0.38), M_rust(), seg=8, r2=0.13)
    for k in range(3):
        a = k / 3 * math.tau
        box("brazier_leg", (0.025, 0.025, 0.26), (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, z + 0.13), M_iron())
    coal = _m("d1_coal", (0.05, 0.03, 0.02), rough=1.0, emit=(1.0, 0.35, 0.08), emit_strength=3.0)
    ball("brazier_coals", 0.13, (x, y, z + 0.52), coal, subdiv=1, scale=(1, 1, 0.4))
    lg = light("brazier_glow", "POINT", (x, y, z + 0.7), (1.0, 0.55, 0.25), energy, size=0.15)
    FLICKER.append((lg, coal, energy * _TL.LIGHT_SCALE, "lamp", 0.3, seed))
    return b


def pick_and_shovel(x, y, wall_side=-1):
    """A GS shovel and a pick leaning against the wall at x."""
    lean = 14 * (-wall_side)
    box("shovel_haft", (0.03, 0.03, 0.95), (x, y, 0.5), M_wood(), rot=(0, lean, 0))
    box("shovel_blade", (0.2, 0.02, 0.26), (x + wall_side * -0.12, y, 0.12), M_iron(), rot=(0, lean, 0))
    box("pick_haft", (0.03, 0.03, 0.9), (x, y + 0.3, 0.46), M_wood(), rot=(0, lean - 4, 0))
    box("pick_head", (0.5, 0.03, 0.04), (x + wall_side * 0.06, y + 0.3, 0.9), M_iron(), rot=(0, lean - 4, 0))


def periscope(x, y, z):
    """A box periscope propped on the parapet: a slim wooden box with a dark mirror slot at each end."""
    box("periscope", (0.07, 0.07, 0.7), (x, y, z + 0.35), M_wood(), rot=(0, 0, 10))
    box("peri_glass_top", (0.072, 0.01, 0.06), (x, y + 0.03, z + 0.65), _m("d1_glass", (0.05, 0.06, 0.07), rough=0.05, spec=1.0))
    box("peri_glass_low", (0.072, 0.01, 0.06), (x, y - 0.03, z + 0.08), _m("d1_glass", (0.05, 0.06, 0.07), rough=0.05, spec=1.0))


def gas_gong(x, y, z):
    """A spent shell case hung from a bracket, with the iron bar used to beat the alarm."""
    box("gong_bracket", (0.04, 0.3, 0.04), (x, y, z + 0.32), M_wood())
    cable([(x, y + 0.12, z + 0.3), (x, y + 0.12, z + 0.18)], r=0.004, name="gong_wire")
    cyl("gas_gong", 0.05, 0.3, (x, y + 0.12, z + 0.02), M_brass(), seg=10)
    box("gong_bar", (0.015, 0.015, 0.3), (x, y + 0.2, z + 0.02), M_iron(), rot=(10, 0, 0))


def picket(x, y, base, h=1.1, lean=0.0):
    box("picket", (0.03, 0.03, h), (x, y, base + h / 2), M_iron(), rot=(lean, 0, 0))


def wire_strand(a, b, sag=0.08):
    cable(sag_line(a, b, sag, 10), r=0.004, name="wire_strand")


def fallen_bag(x, y, yaw=0.0, burst=False):
    b = box("fallen_bag", (0.5, 0.28, 0.14 if not burst else 0.09), (x, y, 0.06), M_bag(), rot=(0, 0, yaw))
    return b


def puddle(x, y, w, h, yaw=0.0):
    quad("puddle", w, h, (x, y, 0.008), _m("d1_puddle", (0.07, 0.065, 0.06), rough=0.04, spec=1.0), rot=(0, 0, yaw))


def mud_splash(x, y, z, w, h, rot):
    quad("mud_splash", w, h, (x, y, z), _m("d1_mudsplash", tex="decal_mud.png", uv_fixed=True, rough=1.0, tex_alpha=True, clip=True), rot=rot)


def hanging_coat(x, y, z, facing_rot=(90, 0, 0)):
    """A greatcoat on a nail: a dark khaki slab, slightly bunched."""
    m = _m("d1_coat", (0.20, 0.18, 0.11), rough=1.0)
    box("greatcoat", (0.45, 0.06, 0.95), (x, y, z - 0.47), m)
    box("greatcoat_collar", (0.3, 0.08, 0.1), (x, y, z - 0.02), m)


def water_bottle(x, y, z):
    ball("water_bottle", 0.07, (x, y, z), _m("d1_bottlecloth", (0.25, 0.22, 0.14), rough=1.0), subdiv=1, scale=(1.0, 0.45, 1.25))


# ------------------------------------------------------------------ per set


def dress_trench(o, half, depth, y0, y1, tod, fs):
    r = random.Random(o.get("seed", 3) + 101)
    # telephone cable stapled along the left revetment, sagging between staples
    pts = []
    yy = y0
    while yy < y1:
        pts += sag_line((-half + 0.02, yy, 1.12), (-half + 0.02, yy + 1.4, 1.12), 0.06, 6)[:-1]
        yy += 1.4
    pts.append((-half + 0.02, y1, 1.12))
    cable(pts)
    # a second, lower cable on the right
    cable([(half - 0.03, y0, 0.95), (half - 0.03, (y0 + y1) / 2, 0.88), (half - 0.03, y1, 0.95)], name="tel_cable2")
    # mud thrown up the walls, low down
    for k in range(6):
        side = -1 if k % 2 == 0 else 1
        y_ = r.uniform(y0 + 1.0, y1 - 0.5)
        mud_splash(side * (half - 0.01 if side < 0 else half - 0.01) + (0.005 if side < 0 else -0.005), y_, 0.32,
                   r.uniform(0.6, 1.1), r.uniform(0.4, 0.6), (90, 0, 90 if side < 0 else -90))
    # puddles on the floor beside the duckboards
    for k in range(4):
        px = r.choice([-1, 1]) * r.uniform(0.42, half - 0.12)
        puddle(px, r.uniform(y0 + 0.5, y1 - 0.5), r.uniform(0.2, 0.35), r.uniform(0.4, 0.9), r.uniform(-15, 15))
    # fallen sandbags at the foot of the left wall
    for k in range(3):
        fallen_bag(-half + 0.25, r.uniform(y0 + 1.0, y1 - 1.0), r.uniform(-30, 30), burst=k == 1)
    # tools, rum jar, ration tins and a dixie
    if not o.get("no_clutter"):
        pick_and_shovel(-half + 0.1, r.uniform(1.6, 2.4), wall_side=-1)
        rum_jar(-half + 0.3, y1 - 1.55, 0.05)
        ration_tins(-half + 0.35, y1 - 1.8, 0.05, n=3, seed=o.get("seed", 3))
        if fs:
            mess_tin(half - 0.25, 1.15, 0.48, yaw=20)
            dixie(half - 0.22, 3.3, 0.48)
        if o.get("brazier", tod != "day"):
            brazier(-half + 0.35, y1 - 0.6, 0.05, energy=o.get("brazier_e", 18.0 if tod != "night" else 30.0), seed=4)
    # a gas gong near the camera end, standing orders pinned to a post
    gas_gong(half - 0.08, -1.2, 1.5)
    quad("orders", 0.24, 0.3, (-half + 0.07, 0.15, 1.45), _m("d1_orders", (0.62, 0.60, 0.55), tex="notice_orders.png", uv_fixed=True, rough=0.9),
         rot=(90, 0, -90))
    # a box periscope on the right-hand parapet
    periscope(half + 0.05, 1.0, depth - 0.15)
    # picket posts and slack wire above the parados, against the sky
    for k in range(5):
        px, py = -half - 0.55, y0 + 1.0 + k * 1.6
        picket(px, py, depth + 0.1, h=r.uniform(0.7, 1.0), lean=r.uniform(-8, 8))
        if k:
            wire_strand((px, py - 1.6, depth + 0.65), (px, py, depth + 0.7), 0.1)
            wire_strand((px, py - 1.6, depth + 0.35), (px, py, depth + 0.4), 0.08)


def dress_dugout(o, x0, x1, y0, y1, h, table, bunk):
    tx, ty = table
    bx, by = bunk
    # candle stuck in a bottle, playing cards, a mess tin, a rum jar under the table
    cyl("candle_bottle", 0.035, 0.18, (tx - 0.3, ty + 0.15, 0.85), _m("d1_greenglass", (0.08, 0.16, 0.10), rough=0.1, spec=0.9), seg=8)
    for k in range(5):
        quad("card", 0.055, 0.08, (tx + 0.05 + k * 0.03, ty + 0.12 - k * 0.01, 0.763 + k * 0.0005),
             _m("d1_card", (0.86, 0.84, 0.78), rough=0.8), rot=(0, 0, k * 17))
    mess_tin(tx + 0.25, ty - 0.12, 0.76, yaw=-12)
    rum_jar(tx - 0.35, ty - 0.1, 0.0, yaw=30)
    ration_tins(tx + 0.3, ty + 0.45, 0.0, n=4, seed=7)
    # greatcoat and water bottle on nails, postcards pinned by the bunk
    hanging_coat(x1 - 0.06, by - 0.6, 1.75)
    water_bottle(x1 - 0.06, by - 0.95, 1.35)
    for k, (dx, dz) in enumerate([(0.0, 0.0), (0.14, 0.05), (0.06, -0.12)]):
        quad("postcard", 0.1, 0.07, (bx - 0.75 + dx, y1 - 0.012, 1.2 + dz),
             _m("d1_postcard%d" % k, (0.80 - k * 0.05, 0.74, 0.62), rough=0.9), rot=(90, 0, k * 6 - 4))
    # boots under the bunk, a corrugated sheet patching the ceiling
    for k in range(2):
        box("boot", (0.11, 0.28, 0.13), (bx - 0.4 + k * 0.14, by - 0.2, 0.065), _m("d1_boot", (0.12, 0.08, 0.05), rough=0.7))
    box("ceiling_iron", (2.4, 1.2, 0.02), ((x0 + x1) / 2, (y0 + y1) / 2 + 0.3, h - 0.17),
        _m("d1_corr", tex="corrugated.png", tile=0.9, rough=0.6, metal=0.3))
    cable([(x0 + 0.2, y1 - 0.1, h - 0.2), ((x0 + x1) / 2, y1 - 0.15, h - 0.35), (x1 - 0.2, y1 - 0.1, h - 0.2)], name="dug_wire")


def dress_aidpost(o, x0, x1, y0, y1, bed):
    bx, by = bed
    # wicker medical panniers, splints and an enamel bucket by the dressing table
    for k in range(2):
        box("pannier", (0.6, 0.38, 0.4), (1.7 - k * 0.0, 0.4 - k * 0.45, 0.2 + k * 0.4),
            _m("d1_wicker", tex="wicker.png", tile=0.4, rough=1.0))
    for k in range(3):
        box("splint", (0.06, 0.9, 0.015), (x1 - 0.1 - k * 0.05, -0.6, 0.45), _m("d1_splint", (0.55, 0.45, 0.32), rough=0.9), rot=(70, 0, 0))
    cyl("bucket_enamel", 0.14, 0.26, (bx + 0.6, by - 0.6, 0.13), _m("d1_enamel", (0.80, 0.80, 0.76), rough=0.35), seg=10, r2=0.11)
    # used dressings: a pile on the floor and one on the stretcher rail
    dm = _m("d1_dressing", tex="dressing_stained.png", uv_fixed=True, rough=1.0)
    r = random.Random(17)
    for k in range(6):
        box("used_dressing", (r.uniform(0.08, 0.16), r.uniform(0.06, 0.12), 0.025),
            (bx + 0.55 + r.uniform(-0.12, 0.12), by - 0.65 + r.uniform(-0.12, 0.12), 0.015 + k * 0.004), dm, rot=(0, 0, r.uniform(0, 180)))
    # an amber iodine bottle and a basin of water on the table
    cyl("iodine", 0.03, 0.12, (1.45, 1.6, 0.9), _m("d1_amber", (0.40, 0.18, 0.04), rough=0.1, spec=0.9), seg=8)
    # a stretcher stood on end against the left wall, a groundsheet on a nail
    box("stretcher_pole", (0.04, 0.04, 2.0), (x0 + 0.12, -1.8, 1.0), M_wood(), rot=(0, -6, 0))
    box("stretcher_pole2", (0.04, 0.04, 2.0), (x0 + 0.12, -1.25, 1.0), M_wood(), rot=(0, -6, 0))
    box("stretcher_canvas_up", (0.02, 0.5, 1.6), (x0 + 0.12, -1.52, 1.0), _m("d1_canvas_s", tex="canvas_stretcher.png", tile=0.8, rough=1.0),
        rot=(0, -6, 0))
    box("groundsheet", (0.02, 0.7, 1.1), (x1 - 0.06, 0.2, 1.1), _m("d1_rubber", (0.06, 0.06, 0.05), rough=0.4))
    # a cable for the lantern hook
    cable([(-1.0, y1 - 0.2, 2.1), (0.3, 0.6, 2.05), (1.5, y1 - 0.3, 2.1)], name="rap_wire")


def dress_nomansland(o, seed=13):
    r = random.Random(seed + 77)
    # knife rests: X-frame trestles wound with wire
    for k in range(4):
        cx, cy = r.uniform(-4, 4), r.uniform(2.0, 10.0)
        yaw = r.uniform(-30, 30)
        for end in (-0.7, 0.7):
            ex = cx + math.cos(math.radians(yaw)) * end
            ey = cy + math.sin(math.radians(yaw)) * end
            box("kr_leg", (0.04, 0.04, 1.1), (ex, ey, 0.45), M_wood(), rot=(0, 30, yaw))
            box("kr_leg", (0.04, 0.04, 1.1), (ex, ey, 0.45), M_wood(), rot=(0, -30, yaw))
        a = (cx - math.cos(math.radians(yaw)) * 0.7, cy - math.sin(math.radians(yaw)) * 0.7)
        b = (cx + math.cos(math.radians(yaw)) * 0.7, cy + math.sin(math.radians(yaw)) * 0.7)
        box("kr_bar", (1.4, 0.04, 0.04), (cx, cy, 0.85), M_wood(), rot=(0, 0, yaw))
        for zz in (0.3, 0.55, 0.8):
            wire_strand((a[0], a[1], zz), (b[0], b[1], zz), 0.05)
    # corkscrew pickets with sagging strands
    prev = None
    for k in range(7):
        px, py = -6 + k * 2.0 + r.uniform(-0.3, 0.3), 5.5 + r.uniform(-0.4, 0.4)
        picket(px, py, 0.0, h=r.uniform(0.9, 1.3), lean=r.uniform(-12, 12))
        if prev:
            wire_strand((prev[0], prev[1], 0.85), (px, py, 0.85), 0.15)
            wire_strand((prev[0], prev[1], 0.45), (px, py, 0.45), 0.1)
        prev = (px, py)
    # debris: a broken rifle, a sunken helmet, a corrugated sheet half buried, a wheel from a limber
    box("broken_rifle", (0.9, 0.04, 0.03), (r.uniform(-1.5, 1.5), r.uniform(1.0, 2.0), 0.02), M_wood(), rot=(0, 3, r.uniform(0, 180)))
    h = ball("sunk_helmet", 0.15, (r.uniform(-2, 2), r.uniform(2.0, 4.0), -0.02), _m("d1_helmet_rust", (0.18, 0.12, 0.07), rough=0.9),
             subdiv=2, scale=(1.0, 1.12, 0.6))
    box("buried_sheet", (1.2, 0.02, 0.6), (r.uniform(-3, 3), r.uniform(3, 6), 0.1), _m("d1_corr2", tex="corrugated.png", tile=0.9, rough=0.7, metal=0.2),
        rot=(70, 0, r.uniform(0, 180)))
    wheel_m = M_wood()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.04, major_segments=12, minor_segments=4,
                                     location=(r.uniform(2, 4), r.uniform(4, 7), 0.15), rotation=(math.radians(75), 0, 0))
    wh = bpy.context.active_object
    wh.name = "limber_wheel"
    wh.data.materials.append(wheel_m)
    for k in range(6):
        a = k / 6 * math.pi
        box("spoke", (1.05, 0.03, 0.03), wh.location, wheel_m, rot=(75, 0, math.degrees(a)))
