"""The ten low-poly late-90s sets the symptom tapes are filmed in. Each builder returns a dict of anchors.

Conventions: metres, floor at z=0, the camera usually stands at -Y looking toward +Y, patients face -Y.
"""

import math
import random

import dress_modern as DM
import tape_lib as _TL
from tape_lib import (FLICKER, ball, box, cyl, fluoro, lamp, light, mat, pleated, quad, room, slab, world)

GREY = (0.62, 0.63, 0.64)
STEEL = dict(color=(0.75, 0.77, 0.8), rough=0.35, metal=0.8)


def M_steel():
    return mat("steel", tex="steel.png", tile=0.5, rough=0.35, metal=0.75)


# ------------------------------------------------------------------ furniture
def hospital_bed(cx, cy, yaw=0, top=0.62, length=2.0, width=0.95, rails=True, blanket=True):
    """Bed along Y (head at +Y) unless yaw=90 (head at -X)."""
    frame = mat("bedframe", (0.55, 0.57, 0.58), rough=0.4, metal=0.5)
    if yaw == 90:
        sx, sy = length, width
    else:
        sx, sy = width, length
    box("bed_base", (sx, sy, 0.18), (cx, cy, top - 0.3), frame)
    box("bed_mattress", (sx - 0.04, sy - 0.04, 0.16), (cx, cy, top - 0.08), mat("mattress", (0.6, 0.64, 0.66), rough=0.9))
    for dx in (-1, 1):
        for dy in (-1, 1):
            px = cx + dx * (sx / 2 - 0.08)
            py = cy + dy * (sy / 2 - 0.08)
            cyl("bed_leg", 0.025, top - 0.35, (px, py, (top - 0.35) / 2 + 0.06), frame, seg=6)
            ball("bed_wheel", 0.05, (px, py, 0.05), mat("rubber", (0.08, 0.08, 0.08), rough=0.7))
    # head / foot boards
    if yaw == 90:
        hb = (cx - sx / 2 + 0.02, cy)
        fb = (cx + sx / 2 - 0.02, cy)
        box("bed_head", (0.04, sy, 0.55), (hb[0], hb[1], top + 0.18), frame)
        box("bed_foot", (0.04, sy, 0.35), (fb[0], fb[1], top + 0.08), frame)
        pil = (cx - sx / 2 + 0.25, cy)
    else:
        box("bed_head", (sx, 0.04, 0.55), (cx, cy + sy / 2 - 0.02, top + 0.18), frame)
        box("bed_foot", (sx, 0.04, 0.35), (cx, cy - sy / 2 + 0.02, top + 0.08), frame)
        pil = (cx, cy + sy / 2 - 0.25)
    box("pillow", (0.55 if yaw != 90 else 0.32, 0.32 if yaw != 90 else 0.55, 0.1), (pil[0], pil[1], top + 0.04),
        mat("pillow", (0.74, 0.75, 0.77), rough=0.95))
    if rails:
        for d in (-1, 1):
            if yaw == 90:
                box("bed_rail", (0.9, 0.025, 0.22), (cx - 0.25, cy + d * (sy / 2 + 0.01), top + 0.1), frame)
            else:
                box("bed_rail", (0.025, 0.9, 0.22), (cx + d * (sx / 2 + 0.01), cy + 0.25, top + 0.1), frame)
    if blanket:
        if yaw == 90:
            box("blanket", (0.9, sy + 0.04, 0.06), (cx + sx / 2 - 0.5, cy, top + 0.02),
                mat("blanket_h", tex="blanket_hosp.png", tile=0.6, rough=0.95))
        else:
            box("blanket", (sx + 0.04, 0.9, 0.06), (cx, cy - sy / 2 + 0.5, top + 0.02),
                mat("blanket_h", tex="blanket_hosp.png", tile=0.6, rough=0.95))
    return top


def iv_pole(x, y):
    m = mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9)
    cyl("iv_pole", 0.012, 1.9, (x, y, 0.95), m, seg=6)
    for k in range(5):
        a = k * 2 * math.pi / 5
        box("iv_foot", (0.3, 0.02, 0.02), (x + 0.13 * math.cos(a), y + 0.13 * math.sin(a), 0.05), m, rot=(0, 0, math.degrees(a)))
    box("iv_bag", (0.14, 0.04, 0.22), (x + 0.08, y, 1.72), mat("ivbag", (0.85, 0.92, 0.95), rough=0.2, alpha=0.55))
    cyl("iv_line", 0.003, 0.9, (x + 0.1, y - 0.1, 1.18), mat("ivline", (0.9, 0.9, 0.9), rough=0.3), seg=4,
        rot=(18, 0, 0))


def monitor(x, y, z, yaw=0, mode="normal"):
    import bpy
    from tape_lib import image
    case = mat("monitor_case", (0.78, 0.76, 0.70), rough=0.6)
    box("mon_case", (0.36, 0.26, 0.28), (x, y, z), case, rot=(0, 0, yaw))
    m = bpy.data.materials.new(f"ecg_{mode}")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tn = nt.nodes.new("ShaderNodeTexImage")
    img = image(f"ecg_{mode}/0001.png")
    img.source = "SEQUENCE"
    tn.image = img
    tn.interpolation = "Closest"
    iu = tn.image_user
    iu.frame_duration = 180
    iu.frame_start = 1
    iu.frame_offset = 0
    iu.use_auto_refresh = True
    iu.use_cyclic = True
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 3.0
    bsdf.inputs["Roughness"].default_value = 0.2
    rr = math.radians(yaw)
    fx, fy = -math.sin(rr) * -0.131, math.cos(rr) * -0.131
    quad("mon_screen", 0.28, 0.2, (x + fx, y + fy, z + 0.02), m, rot=(90, 0, yaw))
    box("mon_arm", (0.05, 0.3, 0.05), (x, y + 0.15, z - 0.05), case, rot=(0, 0, yaw))
    light("mon_glow", "POINT", (x + fx * 2.5, y + fy * 2.5, z), (0.5, 1.0, 0.6), 2.5, size=0.1, shadow=False)


def plastic_chair(x, y, yaw=0, colr=(0.85, 0.42, 0.12)):
    pm = mat(f"plastic_{colr}", colr, rough=0.45)
    leg = mat("chair_leg", (0.25, 0.25, 0.27), rough=0.4, metal=0.6)
    rr = math.radians(yaw)

    def rot(dx, dy):
        return x + dx * math.cos(rr) - dy * math.sin(rr), y + dx * math.sin(rr) + dy * math.cos(rr)

    box("chair_seat", (0.44, 0.42, 0.04), (x, y, 0.45), pm, rot=(0, 0, yaw))
    bx, by = rot(0, 0.21)
    box("chair_back", (0.44, 0.04, 0.42), (bx, by, 0.7), pm, rot=(-8, 0, yaw))
    for dx in (-0.19, 0.19):
        for dy in (-0.17, 0.17):
            lx, ly = rot(dx, dy)
            cyl("chair_legs", 0.012, 0.45, (lx, ly, 0.225), leg, seg=5)


def sofa(x0, x1, y, depth=0.85, seat=0.45, m=None):
    m = m or mat("sofa", tex="fabric_sofa.png", tile=0.35, rough=0.95)
    slab("sofa_base", x0, x1, y - depth / 2, y + depth / 2, 0.08, seat - 0.12, m)
    w = (x1 - x0 - 0.3) / 2
    for k in range(2):
        cx = x0 + 0.15 + w * (k + 0.5)
        box("sofa_cushion", (w - 0.02, depth - 0.25, 0.14), (cx, y - 0.1, seat - 0.06), m)
        box("sofa_backc", (w - 0.02, 0.2, 0.45), (cx, y + depth / 2 - 0.14, seat + 0.2), m, rot=(-10, 0, 0))
    slab("sofa_arm_l", x0, x0 + 0.15, y - depth / 2, y + depth / 2, 0.08, seat + 0.18, m)
    slab("sofa_arm_r", x1 - 0.15, x1, y - depth / 2, y + depth / 2, 0.08, seat + 0.18, m)
    slab("sofa_backrest", x0, x1, y + depth / 2 - 0.06, y + depth / 2, 0.08, seat + 0.45, m)


def window(name, wall, c, z, w, h, tex, strength=1.2, blinds=False, curtains=None, frame_col=(0.9, 0.9, 0.88)):
    """Window on a wall ('back' at y=c[1], 'left'/'right' at x=c[0]): bright quad + frame (+ blinds / curtains)."""
    fm = mat("window_frame", frame_col, rough=0.6)
    gm = mat(f"{name}_view", tex=tex, uv_fixed=True, tex_emit=True, emit_strength=strength, rough=0.2)
    if wall == "back":
        quad(f"{name}_glass", w, h, (c[0], c[1] - 0.005, z), gm, rot=(90, 0, 0))
        for dz in (-h / 2, h / 2):
            box(f"{name}_fr", (w + 0.1, 0.08, 0.05), (c[0], c[1] - 0.02, z + dz), fm)
        for dx in (-w / 2, 0, w / 2):
            box(f"{name}_fr", (0.05, 0.08, h), (c[0] + dx, c[1] - 0.02, z), fm)
        if blinds:
            bm = mat("blind", (0.86, 0.84, 0.78), rough=0.7)
            n = int(h / 0.06)
            for k in range(n):
                box(f"{name}_slat", (w, 0.012, 0.045), (c[0], c[1] - 0.08, z - h / 2 + 0.03 + k * h / n), bm, rot=(35, 0, 0))
        if curtains:
            cm = mat(f"curtain_{curtains}", tex=curtains, tile=0.6, rough=0.95)
            pleated(f"{name}_cl", c[0] - w / 2 - 0.25, c[1] - 0.12, c[0] - w / 2 + 0.15, c[1] - 0.12, z - h / 2 - 0.35,
                    z + h / 2 + 0.25, 4, 0.08, cm)
            pleated(f"{name}_cr", c[0] + w / 2 - 0.15, c[1] - 0.12, c[0] + w / 2 + 0.25, c[1] - 0.12, z - h / 2 - 0.35,
                    z + h / 2 + 0.25, 4, 0.08, cm)
    else:
        s = 1 if wall == "right" else -1
        quad(f"{name}_glass", w, h, (c[0] - s * 0.005, c[1], z), gm, rot=(90, 0, -90 * s))
        for dz in (-h / 2, h / 2):
            box(f"{name}_fr", (0.08, w + 0.1, 0.05), (c[0] - s * 0.02, c[1], z + dz), fm)
        for dy in (-w / 2, 0, w / 2):
            box(f"{name}_fr", (0.08, 0.05, h), (c[0] - s * 0.02, c[1] + dy, z), fm)
        if blinds:
            bm = mat("blind", (0.86, 0.84, 0.78), rough=0.7)
            n = int(h / 0.06)
            for k in range(n):
                box(f"{name}_slat", (0.012, w, 0.045), (c[0] - s * 0.08, c[1], z - h / 2 + 0.03 + k * h / n), bm,
                    rot=(0, -35 * s, 0))
        if curtains:
            cm = mat(f"curtain_{curtains}", tex=curtains, tile=0.6, rough=0.95)
            pleated(f"{name}_cl", c[0] - s * 0.12, c[1] - w / 2 - 0.25, c[0] - s * 0.12, c[1] - w / 2 + 0.2,
                    z - h / 2 - 0.35, z + h / 2 + 0.25, 4, 0.08, cm)
            pleated(f"{name}_cr", c[0] - s * 0.12, c[1] + w / 2 - 0.2, c[0] - s * 0.12, c[1] + w / 2 + 0.25,
                    z - h / 2 - 0.35, z + h / 2 + 0.25, 4, 0.08, cm)


def sign(name, tex, w, h, loc, rot, emit=0.0):
    m = mat(f"sign_{tex}", tex=tex, uv_fixed=True, rough=0.7, tex_emit=emit > 0, emit_strength=emit)
    return quad(name, w, h, loc, m, rot=rot)


def on_back(name, tex, w, h, x, y, z, emit=0.0):
    return sign(name, tex, w, h, (x, y - 0.006, z), (90, 0, 0), emit)


def on_left(name, tex, w, h, x, y, z, emit=0.0):
    return sign(name, tex, w, h, (x + 0.006, y, z), (90, 0, 90), emit)


def on_right(name, tex, w, h, x, y, z, emit=0.0):
    return sign(name, tex, w, h, (x - 0.006, y, z), (90, 0, -90), emit)


def door_back(x, y, w=0.9, h=2.05, m=None, glass=True):
    m = m or mat("door", tex="wood_light.png", tile=0.8, rough=0.7)
    fm = mat("door_frame", (0.8, 0.8, 0.78), rough=0.5)
    box("door", (w, 0.05, h), (x, y - 0.03, h / 2), m)
    box("door_fl", (0.06, 0.08, h + 0.05), (x - w / 2 - 0.03, y - 0.03, h / 2), fm)
    box("door_fr", (0.06, 0.08, h + 0.05), (x + w / 2 + 0.03, y - 0.03, h / 2), fm)
    box("door_ft", (w + 0.12, 0.08, 0.06), (x, y - 0.03, h + 0.03), fm)
    box("door_handle", (0.12, 0.04, 0.025), (x + w / 2 - 0.12, y - 0.07, 1.0), mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9))
    if glass:
        quad("door_glass", 0.22, 0.5, (x, y - 0.057, 1.5), mat("dark_glass", (0.05, 0.06, 0.07), rough=0.1), rot=(90, 0, 0))


def door_side(x, y, side, w=0.95, h=2.05, m=None, glass=True, label=None):
    m = m or mat("door", tex="wood_light.png", tile=0.8, rough=0.7)
    fm = mat("door_frame", (0.8, 0.8, 0.78), rough=0.5)
    s = 1 if side == "right" else -1
    box("door", (0.05, w, h), (x - s * 0.03, y, h / 2), m)
    box("door_fl", (0.08, 0.06, h + 0.05), (x - s * 0.03, y - w / 2 - 0.03, h / 2), fm)
    box("door_fr", (0.08, 0.06, h + 0.05), (x - s * 0.03, y + w / 2 + 0.03, h / 2), fm)
    box("door_ft", (0.08, w + 0.12, 0.06), (x - s * 0.03, y, h + 0.03), fm)
    box("door_handle", (0.04, 0.12, 0.025), (x - s * 0.07, y + w / 2 - 0.12, 1.0), mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9))
    if glass:
        quad("door_glass", 0.22, 0.5, (x - s * 0.057, y, 1.5), mat("dark_glass", (0.05, 0.06, 0.07), rough=0.1),
             rot=(90, 0, -90 * s))
    if label:
        sign("door_sign", label, 0.3, 0.3, (x - s * 0.06, y, 1.62), (90, 0, -90 * s))


def plant(x, y, h=1.0):
    pot = mat("pot", (0.55, 0.3, 0.18), rough=0.8)
    leaf = mat("leaf", (0.18, 0.34, 0.14), rough=0.7)
    cyl("pot", 0.17, 0.3, (x, y, 0.15), pot, seg=8, r2=0.13)
    r = random.Random(int(x * 100 + y * 7))
    for k in range(9):
        a = k * 2.4
        rr = 0.1 + r.random() * 0.2
        ball("leaf", 0.12, (x + math.cos(a) * rr, y + math.sin(a) * rr, 0.35 + h * (0.3 + r.random() * 0.6)), leaf,
             scale=(1.4, 0.6, 0.35))
    cyl("stem", 0.015, h * 0.8, (x, y, 0.3 + h * 0.4), leaf, seg=5)


def crt_tv(x, y, z, yaw, mode="static", size=0.55):
    """Chunky CRT with an animated screen ('static', 'blue' or 'glow'); returns the glow light."""
    import bpy
    case = mat("tv_case", (0.12, 0.12, 0.13), rough=0.5)
    rr = math.radians(yaw)
    fx, fy = math.cos(rr - math.pi / 2), math.sin(rr - math.pi / 2)  # local -Y rotated
    box("tv_case", (size, size * 0.9, size * 0.8), (x, y, z), case, rot=(0, 0, yaw))
    m = bpy.data.materials.new(f"tv_{mode}")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.15
    if mode == "static":
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.noise_dimensions = "4D"
        nz.inputs["Scale"].default_value = 260.0
        nz.inputs["Detail"].default_value = 0.0
        w = nz.inputs["W"]
        w.default_value = 0.0
        w.keyframe_insert("default_value", frame=0)
        w.default_value = 400.0
        w.keyframe_insert("default_value", frame=400)
        for fc in _fc(m.node_tree):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.4
        ramp.color_ramp.elements[1].position = 0.6
        nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.2
        glow = (0.7, 0.75, 0.85)
    else:
        c = (0.08, 0.2, 0.95) if mode == "blue" else (0.6, 0.7, 1.0)
        bsdf.inputs["Emission Color"].default_value = (*c, 1)
        bsdf.inputs["Emission Strength"].default_value = 2.5
        glow = c
    quad("tv_screen", size * 0.78, size * 0.6, (x + fx * (size * 0.452), y + fy * (size * 0.452), z + 0.02), m,
         rot=(90, 0, yaw))
    lo = light("tv_glow", "AREA", (x + fx * (size * 0.6), y + fy * (size * 0.6), z), glow, 35.0, size=0.45,
               rot=(90, 0, yaw))
    FLICKER.append((lo, m, 35.0 * _TL.LIGHT_SCALE, "tv", 0.6, 5))
    return lo


def _fc(owner):
    from tape_lib import _fcurves
    ad = owner.animation_data
    return _fcurves(ad.action) if ad and ad.action else []


# ------------------------------------------------------------------ sets
def set_ward(o):
    """Hospital room: bed head against the back wall (y=2.2)."""
    world((0.55, 0.62, 0.58), 0.35)
    room(-2.2, 2.2, -3.0, 2.2, 2.7, mat("lino_ward", tex="lino_ward.png", tile=1.2, rough=0.35, spec=0.5),
         mat("wall_ward", tex="wall_ward.png", tile=1.5), mat("ceil", tex="ceiling_tile.png", tile=1.2),
         low_m=mat("wall_ward_low", tex="wall_ward_low.png", tile=1.5), low_h=1.0)
    rail = mat("handrail", (0.85, 0.85, 0.8), rough=0.4)
    slab("rail_l", -2.2, -2.15, -3.0, 2.2, 0.98, 1.03, rail)
    slab("rail_r", 2.15, 2.2, -3.0, 2.2, 0.98, 1.03, rail)
    bx, by = o.get("bed", (0.3, 1.15))
    dress = o.get("dress", True)
    if dress:
        top = DM.hospital_bed(bx, by, yaw=o.get("bed_yaw", 0), top=o.get("bed_top", 0.62), blanket=o.get("blanket", True),
                              front_down=o.get("bed_yaw", 0) == 90)
    else:
        top = hospital_bed(bx, by, yaw=o.get("bed_yaw", 0), top=o.get("bed_top", 0.62), blanket=o.get("blanket", True))
    iv_pole(bx - 0.75, by + 0.75)
    slab("cabinet", bx + 0.6, bx + 1.08, by + 0.55, by + 1.0, 0, 0.78, mat("cabinet", (0.86, 0.86, 0.82), rough=0.6))
    box("cup", (0.07, 0.07, 0.1), (bx + 0.78, by + 0.72, 0.83), mat("cup", (0.9, 0.9, 0.95), rough=0.3))
    monitor(bx + 0.95, 2.05, 1.5, yaw=-15, mode=o.get("ecg", "normal"))
    curtain = mat("curtain_ward", tex="curtain_ward.png", tile=0.7, rough=0.95)
    pleated("curtain", -1.55, 2.15, -1.45, o.get("curtain_to", 0.9), 0.25, 2.55, 7, 0.1, curtain)
    slab("curtain_rail", -1.53, -1.47, -2.0, 2.2, 2.58, 2.6, mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9))
    window("win", "right", (2.2, -0.6), 1.55, 1.3, 1.1, DM.tod_window(o) if dress else o.get("window", "window_day.png"),
           strength=o.get("win_emit", 1.4), blinds=True)
    on_back("clock", "clock.png", 0.3, 0.3, -1.0, 2.2, 2.05)
    on_left("poster", "poster_wash.png", 0.45, 0.6, -2.2, -0.6, 1.55)
    on_back("signw", "sign_ward.png", 0.5, 0.19, 1.7, 2.2, 2.25)
    plastic_chair(1.55, -0.4, yaw=200, colr=(0.35, 0.5, 0.65))
    fl = o.get("flicker", 0.25)
    fluoro("tube_a", (bx, by - 0.3, 2.66), energy=o.get("tube_e", 110), flicker=fl, seed=1, axis="y")
    fluoro("tube_b", (0.0, -1.7, 2.66), energy=o.get("tube_e", 110) * 0.8, flicker=0.0, seed=2, dead=o.get("dead_b", False))
    anchors = {"bed_top": top, "bed": (bx, by)}
    if dress:
        DM.dress_ward(o, anchors, DM.Room(-2.2, 2.2, -3.0, 2.2, 2.7))
    return anchors


def set_isolation(o):
    day = o.get("tod") in ("day", "morning")
    a = set_ward(dict(o, bed=o.get("bed", (0.0, 1.0)), curtain_to=1.6, iso=True,
                      window=o.get("window", "window_day.png" if day else "window_night.png"),
                      win_emit=o.get("win_emit", 1.2 if day else 0.4), tube_e=o.get("tube_e", 70), ecg=o.get("ecg", "slow")))
    pm = mat("plastic", (0.85, 0.92, 0.95), tex="plastic.png", tile=1.0, rough=0.12, alpha=0.13, spec=0.9)
    fr = mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9)
    x0, x1, y0, y1, h = -1.05, 1.05, -0.45, 2.15, 2.4
    for (px, py) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        cyl("iso_post", 0.02, h, (px, py, h / 2), fr, seg=6)
    slab("iso_top_f", x0, x1, y0 - 0.02, y0 + 0.02, h - 0.02, h + 0.02, fr)
    slab("iso_top_l", x0 - 0.02, x0 + 0.02, y0, y1, h - 0.02, h + 0.02, fr)
    slab("iso_top_r", x1 - 0.02, x1 + 0.02, y0, y1, h - 0.02, h + 0.02, fr)
    gap = o.get("iso_gap", 0.0)
    pleated("iso_front_l", x0, y0, -0.02 - gap, y0, 0.02, h, 3, 0.05, pm)
    pleated("iso_front_r", 0.04 + gap, y0 - 0.03, x1, y0 - 0.03, 0.02, h, 3, 0.05, pm)
    pleated("iso_left", x0, y0, x0, y1, 0.02, h, 5, 0.05, pm)
    pleated("iso_right", x1, y0, x1, y1, 0.02, h, 5, 0.05, pm)
    sign("biosign", "sign_bio.png", 0.42, 0.32, (0.55, y0 - 0.06, 1.95), (90, 0, 0))
    cyl("o2", 0.09, 1.1, (1.45, 1.6, 0.55), mat("o2", (0.2, 0.5, 0.3), rough=0.4, metal=0.3), seg=10)
    light("iso_key", "AREA", (0.0, 0.9, 2.35), (0.85, 1.0, 0.92), 90, size=1.0, size_y=1.6)
    if o.get("dress", True):
        DM.dress_isolation(o, a, DM.Room(-2.2, 2.2, -3.0, 2.2, 2.7))
    return a


def set_corridor(o):
    night = o.get("night", False)
    world((0.5, 0.5, 0.45), 0.08 if night else 0.3)
    y0, y1 = -4.0, 14.0
    room(-1.3, 1.3, y0, y1, 2.7, mat("lino_corr", tex="lino_corridor.png", tile=1.0, rough=0.18, spec=0.6),
         mat("wall_corr", tex="wall_corridor.png", tile=1.5), mat("ceil", tex="ceiling_tile.png", tile=1.2),
         low_m=mat("wall_corr_low", (0.55, 0.6, 0.62), tex="wall_corridor.png", tile=1.5), low_h=0.9)
    rail = mat("handrail_wood", tex="wood.png", tile=0.5, rough=0.5)
    slab("rail_l", -1.3, -1.24, y0, y1, 0.88, 0.94, rail)
    slab("rail_r", 1.24, 1.3, y0, y1, 0.88, 0.94, rail)
    for k, yy in enumerate((1.0, 4.0, 7.0, 10.0)):
        side = "left" if k % 2 == 0 else "right"
        label = "sign_restroom.png" if (yy == 10.0 and o.get("restroom")) else None
        door_side(-1.3 if side == "left" else 1.3, yy, side, label=label)
    door_back(-0.47, y1, w=0.9)
    door_back(0.47, y1, w=0.9)
    sign("exit", "sign_exit.png", 0.4, 0.2, (0.0, y1 - 0.08, 2.4), (90, 0, 0), emit=3.0)
    on_right("radio", "sign_radiology.png", 0.6, 0.15, 1.3, 2.4, 1.85)
    on_left("wardsign", "sign_ward.png", 0.5, 0.19, -1.3, 8.4, 1.9)
    on_left("poster_c", "poster_nosmoke.png", 0.35, 0.35, -1.3, 2.4, 1.5)
    cyl("extinguisher", 0.08, 0.5, (-1.18, 5.5, 0.5), mat("red", (0.75, 0.06, 0.05), rough=0.4), seg=8)
    # wheelchair
    wc = mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9)
    seat = mat("wc_seat", (0.12, 0.12, 0.14), rough=0.8)
    box("wc_seat", (0.45, 0.45, 0.05), (0.95, 5.6, 0.5), seat)
    box("wc_back", (0.45, 0.05, 0.45), (0.95, 5.85, 0.75), seat)
    for dx in (-0.26, 0.26):
        cyl("wc_wheel", 0.3, 0.03, (0.95 + dx, 5.7, 0.3), wc, seg=12, rot=(0, 90, 0), caps=False)
    lights = []
    dead = set(o.get("dead", [3]))
    for k, yy in enumerate((-2.5, 0.0, 2.5, 5.0, 7.5, 10.0, 12.5)):
        fl = o.get("flicker", {}).get(str(k), 0.0) if isinstance(o.get("flicker"), dict) else (0.6 if k == 2 else 0.0)
        e = 35.0 if night else 100.0
        if night and k not in o.get("lit", [1, 4]):
            e = 0.0
        lights.append(fluoro(f"ctube{k}", (0.0, yy, 2.66), length=1.2, width=0.3, energy=e, flicker=fl, seed=10 + k,
                             dead=(k in dead) or e == 0.0, axis="y"))
    if night:
        light("exit_glow", "POINT", (0.0, y1 - 0.4, 2.3), (0.3, 1.0, 0.4), 15.0, size=0.2)
    if o.get("dress", True):
        DM.dress_corridor(o, DM.Room(-1.3, 1.3, y0, y1, 2.7))
    return {}


def set_morgue(o):
    world((0.45, 0.55, 0.6), 0.18)
    room(-2.0, 2.0, -2.6, 2.5, 2.6, mat("morgue_floor", tex="tile_morgue.png", tile=0.6, rough=0.3, spec=0.6),
         mat("morgue_wall", tex="tile_white.png", tile=0.6, rough=0.3), mat("ceil", tex="ceiling_tile.png", tile=1.2))
    st = M_steel()
    for cx in (-0.65, 0.0, 0.65):
        for cz in (0.45, 1.1, 1.75):
            box("drawer", (0.6, 0.06, 0.6), (cx, 2.47, cz), st)
            box("drawer_h", (0.2, 0.04, 0.03), (cx, 2.42, cz + 0.2), mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9))
            on_back("drawer_tag", "memo.png", 0.08, 0.06, cx - 0.18, 2.43, cz + 0.2)
    tx, ty = o.get("table", (0.0, 0.55))
    top = 0.88
    box("slab_top", (2.0, 0.75, 0.06), (tx, ty, top - 0.03), st)
    box("slab_lip", (2.02, 0.77, 0.04), (tx, ty, top - 0.01), st)
    cyl("slab_ped", 0.12, top - 0.06, (tx - 0.6, ty, (top - 0.06) / 2), st, seg=8)
    cyl("slab_ped", 0.12, top - 0.06, (tx + 0.6, ty, (top - 0.06) / 2), st, seg=8)
    cyl("drain", 0.08, 0.004, (tx, ty - 0.6, 0.002), mat("drain", (0.1, 0.1, 0.1), rough=0.5), seg=10)
    sh = mat("sheet_morgue", tex="sheet_morgue.png", tile=0.7, rough=0.95)
    if o.get("sheet", True):
        box("sheet_fold", (0.3, 0.8, 0.06), (tx + 0.88, ty, top + 0.03), sh)
    # surgical lamp
    lm = mat("lamp_body", (0.85, 0.86, 0.86), rough=0.4)
    cyl("lamp_arm", 0.015, 0.7, (tx, ty, 2.25), lm, seg=6)
    cyl("lamp_head", 0.28, 0.12, (tx, ty, 1.85), lm, seg=12, r2=0.18)
    quad("lamp_face", 0.4, 0.4, (tx, ty, 1.785), mat("lamp_face", (1, 1, 1), emit=(1, 0.98, 0.92), emit_strength=8.0),
         rot=(180, 0, 0))
    light("lamp", "SPOT", (tx, ty, 1.78), (0.92, 0.97, 1.0), o.get("lamp_e", 260.0), size=0.25, spot=60, rot=(0, 0, 0))
    slab("sink_m", -1.98, -1.5, -0.9, -0.2, 0.75, 0.9, st)
    sign("morg_sign", "sign_morgue.png", 0.6, 0.15, (1.99, -1.0, 2.0), (90, 0, -90))
    fluoro("mtube", (0.0, -1.4, 2.56), energy=50, flicker=o.get("flicker", 0.5), seed=31, axis="x")
    anchors = {"table_top": top, "table": (tx, ty)}
    if o.get("dress", True):
        DM.dress_morgue(o, anchors, DM.Room(-2.0, 2.0, -2.6, 2.5, 2.6))
    return anchors


def set_living(o):
    world((0.4, 0.32, 0.28), 0.14)
    room(-2.4, 2.4, -2.6, 2.2, 2.5, mat("carpet_brown", tex="carpet_brown.png", tile=0.8, rough=1.0),
         mat("wallpaper_stripe", tex="wallpaper_stripe.png", tile=0.9), mat("plaster", (0.86, 0.84, 0.8), rough=0.9),
         skirting=mat("skirt", tex="wood.png", tile=0.5))
    if o.get("scrawl"):
        on_back("scrawl", "wall_scrawl.png", 2.4, 1.5, 0.6, 2.2, 1.5)
    quad("rug", 2.2, 1.5, (-0.3, 0.6, 0.004), mat("rug", tex="carpet_rose.png", tile=0.6, rough=1.0), rot=(0, 0, 0))
    sofa(-1.5, 0.7, 1.75)
    wood = mat("wood", tex="wood.png", tile=0.6, rough=0.6)
    slab("ctable", -1.0, 0.2, 0.3, 0.85, 0.36, 0.42, wood)
    for dx, dy in ((-0.95, 0.35), (0.15, 0.35), (-0.95, 0.8), (0.15, 0.8)):
        slab("ctable_leg", dx, dx + 0.05, dy, dy + 0.05, 0, 0.36, wood)
    box("mug", (0.08, 0.08, 0.09), (-0.6, 0.55, 0.47), mat("mug", (0.7, 0.2, 0.15), rough=0.4))
    box("magazine", (0.22, 0.3, 0.01), (-0.2, 0.6, 0.425), mat("mag", tex="poster_flu.png", uv_fixed=False, tile=0.3))
    # TV on a stand against the left wall, facing +X
    slab("tv_stand", -2.38, -1.88, -0.2, 0.8, 0, 0.5, wood)
    tvl = crt_tv(-2.1, 0.3, 0.78, 90, mode=o.get("tv", "static"))
    if o.get("tv_off"):
        tvl.data.energy = 0
    # armchair
    ac = mat("sofa", tex="fabric_sofa.png", tile=0.35, rough=0.95)
    slab("arm_base", 1.15, 2.0, 0.6, 1.4, 0.08, 0.36, ac)
    slab("arm_back", 1.15, 2.0, 1.25, 1.45, 0.08, 0.95, ac)
    slab("arm_l", 1.05, 1.2, 0.6, 1.45, 0.08, 0.62, ac)
    slab("arm_r", 1.95, 2.1, 0.6, 1.45, 0.08, 0.62, ac)
    box("arm_cush", (0.75, 0.62, 0.12), (1.57, 0.92, 0.42), ac)
    # floor lamp + side lamp
    cyl("flamp_pole", 0.015, 1.5, (1.0, 1.95, 0.75), mat("brass", (0.7, 0.55, 0.3), rough=0.3, metal=0.8), seg=6)
    lamp("flamp", (1.0, 1.95, 1.55), energy=o.get("lamp_e", 70.0), flicker=o.get("lamp_flicker", 0.0), seed=3)
    window("lwin", "right", (2.4, -0.4), 1.4, 1.2, 1.1, "window_night.png", strength=0.5, curtains="curtain_home.png")
    on_back("painting", "painting.png", 0.9, 0.6, -0.4, 2.2, 1.55)
    on_left("photo", "photo.png", 0.3, 0.4, -2.4, 1.4, 1.55)
    on_left("photo2", "calendar.png", 0.3, 0.4, -2.4, -1.2, 1.5)
    plant(2.0, 2.0)
    light("fill", "POINT", (0.0, -1.0, 2.2), (1.0, 0.85, 0.7), o.get("fill", 30.0), size=0.5, shadow=False)
    if o.get("dress", True):
        DM.dress_living(o, DM.Room(-2.4, 2.4, -2.6, 2.2, 2.5))
    return {"sofa_seat": 0.45, "sofa": (-0.4, 1.55), "armchair": (1.57, 0.92, 0.42)}


def set_kitchen(o):
    world((0.6, 0.55, 0.45), 0.25)
    room(-1.9, 1.9, -2.4, 1.9, 2.5, mat("lino_check", tex="lino_check.png", tile=0.6, rough=0.4, spec=0.5),
         mat("plaster_k", tex="plaster_kitchen.png", tile=1.2), mat("plaster", (0.86, 0.84, 0.8), rough=0.9),
         skirting=mat("skirt", tex="wood.png", tile=0.5))
    wood = mat("wood", tex="wood.png", tile=0.6, rough=0.6)
    counter = mat("counter", (0.82, 0.8, 0.74), rough=0.35)
    slab("cab_low", -1.9, 1.0, 1.3, 1.9, 0, 0.88, wood)
    slab("counter", -1.9, 1.02, 1.26, 1.9, 0.88, 0.93, counter)
    for k in range(5):
        x = -1.85 + k * 0.58
        box("cab_door_line", (0.01, 0.01, 0.75), (x + 0.57, 1.295, 0.45), mat("dark", (0.15, 0.1, 0.06)))
        box("cab_knob", (0.04, 0.03, 0.04), (x + 0.48, 1.285, 0.75), mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9))
    st = M_steel()
    slab("sink", -0.6, 0.0, 1.38, 1.8, 0.8, 0.935, st)
    cyl("tap", 0.015, 0.25, (-0.3, 1.82, 1.05), mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9), seg=6)
    window("kwin", "back", (-0.3, 1.9), 1.55, 1.0, 0.8, DM.tod_window(o) if o.get("dress", True) else "window_day.png",
           strength=o.get("win_emit", 1.6))
    slab("cab_up", -1.9, -0.95, 1.55, 1.9, 1.45, 2.15, wood)
    slab("cab_up2", 0.35, 1.0, 1.55, 1.9, 1.45, 2.15, wood)
    fr = mat("fridge", (0.92, 0.91, 0.86), rough=0.35)
    slab("fridge", 1.1, 1.85, 1.15, 1.85, 0, 1.8, fr)
    box("fridge_line", (0.74, 0.01, 0.01), (1.475, 1.145, 1.2), mat("dark", (0.15, 0.1, 0.06)))
    box("fridge_h", (0.03, 0.04, 0.35), (1.18, 1.12, 1.0), mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9))
    on_back("fridge_note", "memo.png", 0.12, 0.15, 1.5, 1.145, 1.45)
    # table + chairs
    tw = mat("wood_light", tex="wood_light.png", tile=0.6, rough=0.5)
    tx, ty = o.get("table", (-1.0, -0.4))
    slab("ktable", tx - 0.5, tx + 0.5, ty - 0.4, ty + 0.4, 0.72, 0.76, tw)
    for dx, dy in ((-0.45, -0.35), (0.42, -0.35), (-0.45, 0.32), (0.42, 0.32)):
        slab("kt_leg", tx + dx, tx + dx + 0.04, ty + dy, ty + dy + 0.04, 0, 0.72, tw)
    plastic_chair(tx - 0.2, ty - 0.65, yaw=180, colr=(0.7, 0.62, 0.45))
    plastic_chair(tx + 0.7, ty + 0.1, yaw=90, colr=(0.7, 0.62, 0.45))
    box("fruitbowl", (0.25, 0.25, 0.07), (tx + 0.1, ty, 0.8), mat("bowl", (0.85, 0.85, 0.8), rough=0.3))
    on_right("calendar", "calendar.png", 0.36, 0.48, 1.9, 0.0, 1.5)
    on_back("kclock", "clock.png", 0.26, 0.26, 0.6, 1.9, 2.25)
    # ring light + fill
    cyl("ceil_light", 0.25, 0.06, (0.0, 0.0, 2.47), mat("ring", (1, 1, 1), emit=(1.0, 0.92, 0.78), emit_strength=5.0), seg=12)
    lo = light("ceil", "AREA", (0.0, 0.0, 2.43), (1.0, 0.93, 0.8), o.get("light_e", 120.0), size=0.5)
    if o.get("flicker"):
        FLICKER.append((lo, None, o.get("light_e", 120.0) * _TL.LIGHT_SCALE, "tube", o["flicker"], 41))
    anchors = {"counter_top": 0.93, "table": (tx, ty)}
    if o.get("dress", True):
        DM.dress_kitchen(o, anchors, DM.Room(-1.9, 1.9, -2.4, 1.9, 2.5))
    return anchors


def set_bathroom(o):
    world((0.5, 0.6, 0.6), 0.2)
    room(-1.2, 1.2, -1.8, 1.4, 2.45, mat("tile_small", tex="tile_small.png", tile=0.5, rough=0.3, spec=0.6),
         mat("plaster_b", (0.86, 0.88, 0.84), tex="wall_isolation.png", tile=1.0),
         mat("plaster", (0.86, 0.84, 0.8), rough=0.9), low_m=mat("tile_mint", tex="tile_mint.png", tile=0.6, rough=0.25,
                                                               spec=0.6), low_h=1.5)
    por = mat("porcelain", (0.93, 0.94, 0.93), rough=0.2, spec=0.6)
    sx = o.get("sink_x", 0.0)
    cyl("sink_ped", 0.09, 0.75, (sx, 1.2, 0.375), por, seg=8)
    slab("sink_basin", sx - 0.3, sx + 0.3, 0.98, 1.4, 0.75, 0.88, por)
    slab("sink_bowl", sx - 0.22, sx + 0.22, 1.04, 1.32, 0.86, 0.885, mat("basin_in", (0.75, 0.78, 0.78), rough=0.2))
    cyl("btap", 0.012, 0.15, (sx, 1.34, 0.95), mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9), seg=6)
    # mirror (planar probe gives a real reflection in Eevee)
    mm = mat("mirror", (0.95, 0.95, 0.95), rough=0.02, metal=1.0)
    quad("mirror", 0.62, 0.78, (sx, 1.39, 1.5), mm, rot=(90, 0, 0))
    slab("mirror_frame", sx - 0.34, sx + 0.34, 1.385, 1.4, 1.09, 1.11, mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9))
    try:
        import bpy
        pd = bpy.data.lightprobes.new("mirror_probe", "PLANE")
        po = bpy.data.objects.new("mirror_probe", pd)
        bpy.context.scene.collection.objects.link(po)
        po.location = (sx, 1.385, 1.5)
        po.rotation_euler = (math.radians(90), 0, 0)
        po.scale = (0.35, 0.45, 1)
    except Exception as e:  # pragma: no cover
        print("planar probe unavailable:", e)
    # toilet
    tx = o.get("toilet_x", -0.8)
    slab("toilet_base", tx - 0.18, tx + 0.18, 0.75, 1.15, 0, 0.4, por)
    cyl("toilet_bowl", 0.21, 0.1, (tx, 0.82, 0.42), por, seg=10)
    slab("toilet_tank", tx - 0.22, tx + 0.22, 1.2, 1.38, 0.4, 0.8, por)
    # bathtub + curtain on the right
    slab("tub", 0.55, 1.2, -1.8, -0.1, 0, 0.55, por)
    slab("tub_in", 0.62, 1.13, -1.72, -0.18, 0.4, 0.56, mat("basin_in", (0.75, 0.78, 0.78), rough=0.2))
    cyl("rod", 0.012, 1.7, (0.55, -0.95, 2.0), mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9), seg=6, rot=(90, 0, 0))
    pleated("shower_curtain", 0.55, -1.75, 0.55, o.get("curtain_to", -0.9), 0.5, 1.99, 6, 0.07,
            mat("shower_c", (0.75, 0.85, 0.85), tex="curtain_ward.png", tile=0.5, rough=0.6, alpha=0.85))
    box("towel", (0.06, 0.5, 0.6), (-1.15, -0.4, 1.2), mat("towel", (0.7, 0.55, 0.6), rough=1.0))
    cyl("bulb_base", 0.05, 0.08, (sx, 1.3, 2.2), mat("fixture", (0.75, 0.75, 0.72)), seg=8)
    ball("bulb", 0.05, (sx, 1.3, 2.12), mat("bulb", (1, 1, 1), emit=(1.0, 0.88, 0.7), emit_strength=4.0), subdiv=2)
    lo = light("bulb", "POINT", (sx, 1.15, 2.0), (1.0, 0.86, 0.66), o.get("bulb_e", 110.0), size=0.06)
    if o.get("flicker"):
        FLICKER.append((lo, None, o.get("bulb_e", 110.0) * _TL.LIGHT_SCALE, "tube", o["flicker"], 51))
    light("bfill", "POINT", (0.0, -1.2, 2.2), (0.9, 0.95, 1.0), 18.0, size=0.4, shadow=False)
    anchors = {"sink": (sx, 1.0), "sink_top": 0.88}
    if o.get("dress", True):
        DM.dress_bathroom(o, anchors, DM.Room(-1.2, 1.2, -1.8, 1.4, 2.45))
    return anchors


def set_bedroom(o):
    night = o.get("night", False)
    world((0.3, 0.32, 0.45) if night else (0.45, 0.4, 0.38), 0.05 if night else 0.15)
    room(-2.0, 2.0, -2.4, 2.2, 2.5, mat("carpet_rose", tex="carpet_rose.png", tile=0.8, rough=1.0),
         mat("wallpaper_floral", tex="wallpaper_floral.png", tile=0.7), mat("plaster", (0.86, 0.84, 0.8), rough=0.9),
         skirting=mat("skirt", tex="wood.png", tile=0.5))
    wood = mat("wood", tex="wood.png", tile=0.6, rough=0.6)
    bx, by = o.get("bed", (0.0, 1.2))
    top = o.get("bed_top", 0.55)
    slab("dbed_base", bx - 0.78, bx + 0.78, by - 1.0, by + 1.0, 0.1, top - 0.18, wood)
    slab("dbed_mattress", bx - 0.75, bx + 0.75, by - 0.98, by + 0.98, top - 0.18, top, mat("mattress_h", (0.9, 0.88, 0.84), rough=0.9))
    slab("dbed_head", bx - 0.8, bx + 0.8, by + 0.98, by + 1.04, 0.1, 1.1, wood)
    for dx in (-0.38, 0.38):
        box("dpillow", (0.6, 0.35, 0.12), (bx + dx, by + 0.75, top + 0.05), mat("pillow_h", (0.92, 0.9, 0.86), rough=0.95))
    if o.get("duvet", True):
        dl = o.get("duvet_len", 1.2)
        # a plain quilted duvet: the old diamond print turned into a chessboard in NIGHTSHOT
        dtex = o.get("duvet_tex", "duvet_plain.png")
        slab("duvet", bx - 0.8, bx + 0.8, by - 1.02, by - 1.02 + dl, top - 0.02, top + 0.09,
             mat(f"duvet_{dtex}", tex=dtex, tile=0.9, rough=0.95))
    for s in (-1, 1):
        nx = bx + s * 1.08
        slab("nstand", nx - 0.22, nx + 0.22, by + 0.62, by + 1.02, 0, 0.55, wood)
        cyl("nlamp_base", 0.06, 0.25, (nx, by + 0.82, 0.68), mat("lampbase", (0.8, 0.75, 0.6), rough=0.4), seg=8)
        e = 0.0 if (night and s > 0) else (o.get("lamp_e", 35.0) if not night else 4.0)
        if o.get("lamps_off"):
            e = 0.0
        lamp(f"nlamp{s}", (nx, by + 0.82, 0.93), energy=e, shade_r=0.14, shade_h=0.18, seed=s + 7)
        if o.get("lamps_off"):
            # a lit shade burns out NIGHTSHOT: switched off, the room is lit only by the camera's infrared lamp
            import tape_lib as _tl
            _tl.emission_socket(mat(f"nlamp{s}_shade")).default_value = 0.0
    window("bwin", "left", (-2.0, 0.0), 1.45, 1.2, 1.1, "window_night.png", strength=0.6 if not night else 0.25,
           curtains="curtain_home.png")
    slab("dresser", 1.5, 1.98, -1.2, 0.0, 0, 0.85, wood)
    on_right("bmirror", "photo.png", 0.3, 0.4, 2.0, -0.6, 1.4)
    on_back("bpaint", "painting.png", 0.8, 0.5, bx, 2.2, 1.7)
    if not night:
        light("bfill", "POINT", (0.0, -1.0, 2.2), (1.0, 0.88, 0.75), o.get("fill", 25.0), size=0.5, shadow=False)
    anchors = {"bed_top": top, "bed": (bx, by)}
    if o.get("dress", True):
        DM.dress_bedroom(o, anchors, DM.Room(-2.0, 2.0, -2.4, 2.2, 2.5))
    if o.get("led_seq"):
        led_clock_seq(o["led_seq"], bx + 1.08, by + 0.82, top)
    return anchors


def led_clock_seq(spec, nx, ny, top):
    """A big bedside LED clock whose face changes on cue (a night in a time-lapse: 3:12, 3:31, 3:47 -> 3:48).
    spec: {"at": [dx, dy], "yaw": deg, "size": s, "emit": e, "faces": [[frame, "led_347.png"], ...]}. Hides the dressing's
    small alarm clock."""
    import bpy
    import dress_modern as DM2
    DM2.hide("dm_alarm", "dm_alarm_led", "dm_alarm_glow")
    s = spec.get("size", 1.0)
    dx, dy = spec.get("at", (-0.1, -0.1))
    yaw = spec.get("yaw", 0.0)
    rr = math.radians(yaw)
    x, y = nx + dx, ny + dy
    if spec.get("pos"):
        # absolute placement (on the dresser, where she can see it from the end of the bed)
        x, y, top = spec["pos"]
    box("led_body", (0.24 * s, 0.1 * s, 0.11 * s), (x, y, top + 0.055 * s), mat("led_body", (0.06, 0.055, 0.055), rough=0.4), rot=(0, 0, yaw))
    fx, fy = math.sin(rr) * 0.051 * s, -math.cos(rr) * 0.051 * s
    faces = spec["faces"]
    quads = []
    for k, (f0, tex) in enumerate(faces):
        q = quad(f"led_face{k}", 0.21 * s, 0.092 * s, (x + fx, y + fy, top + 0.058 * s),
                 mat(f"led_{tex}", tex=tex, uv_fixed=True, rough=0.2, tex_emit=True, emit_strength=spec.get("emit", 4.0)), rot=(90, 0, yaw))
        quads.append((f0, q))
    n = _TL.FRAMES
    for k, (f0, q) in enumerate(quads):
        f1 = quads[k + 1][0] if k + 1 < len(quads) else n + 10
        for f in range(0, n + 2):
            q.scale = (1, 1, 1) if f0 <= f < f1 or (k == 0 and f < f0) else (0, 0, 0)
            q.keyframe_insert("scale", frame=f)
        for fc in _TL._fcurves(q.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    light("led_glow", "POINT", (x + fx * 3, y + fy * 3, top + 0.06 * s), (1.0, 0.15, 0.08), spec.get("glow", 0.8), size=0.05, shadow=False)


def set_waiting(o):
    world((0.55, 0.55, 0.5), 0.3)
    room(-2.6, 2.6, -2.8, 2.6, 2.7, mat("lino_wait", tex="lino_waiting.png", tile=1.0, rough=0.3, spec=0.5),
         mat("wall_corr", tex="wall_corridor.png", tile=1.5), mat("ceil", tex="ceiling_tile.png", tile=1.2),
         low_m=mat("wall_wait_low", (0.45, 0.55, 0.62), tex="wall_corridor.png", tile=1.5), low_h=0.9)
    beam = mat("chair_leg", (0.25, 0.25, 0.27), rough=0.4, metal=0.6)
    for x in (-1.5, -0.9, -0.3, 0.3):
        plastic_chair(x, 2.2, yaw=180 + 180)
    slab("beam_b", -1.8, 0.6, 2.18, 2.24, 0.3, 0.34, beam)
    for y in (-0.9, -0.3, 0.3):
        plastic_chair(-2.25, y, yaw=90 + 180)
    plastic_chair(1.5, -0.6, yaw=200, colr=(0.2, 0.45, 0.7))
    vm = mat("vending", tex="vending.png", uv_fixed=True, tex_emit=True, emit_strength=1.2, rough=0.3)
    slab("vend_body", 1.55, 2.4, 2.0, 2.58, 0, 1.85, mat("vend_side", (0.65, 0.08, 0.08), rough=0.4))
    quad("vend_front", 0.85, 1.75, (1.975, 1.995, 0.93), vm, rot=(90, 0, 0))
    light("vend_glow", "AREA", (1.975, 1.6, 1.0), (1.0, 0.85, 0.85), 30.0, size=0.8, size_y=1.5, rot=(90, 0, 0), shadow=False)
    cyl("cooler", 0.16, 1.0, (1.1, 2.35, 0.5), mat("cooler", (0.9, 0.9, 0.88), rough=0.5), seg=8)
    cyl("cooler_btl", 0.14, 0.4, (1.1, 2.35, 1.2), mat("btl", (0.5, 0.7, 0.95), rough=0.1, alpha=0.6), seg=10)
    on_back("cork", "corkboard.png", 0.9, 0.65, -0.6, 2.6, 1.6)
    on_back("flu", "poster_flu.png", 0.45, 0.6, 0.55, 2.6, 1.55)
    on_back("wclock", "clock.png", 0.3, 0.3, -1.7, 2.6, 2.15)
    on_right("nosmoke", "poster_nosmoke.png", 0.4, 0.4, 2.6, 1.2, 1.55)
    on_left("wash", "poster_wash.png", 0.45, 0.6, -2.6, 1.3, 1.55)
    # reception hatch on the right wall
    slab("recep_dark", 2.56, 2.6, -1.6, -0.4, 1.0, 1.9, mat("dark_glass", (0.05, 0.06, 0.07), rough=0.1))
    slab("recep_counter", 2.3, 2.6, -1.7, -0.3, 0.95, 1.0, mat("counter", (0.82, 0.8, 0.74), rough=0.35))
    slab("recep_frame", 2.55, 2.6, -1.7, -0.3, 1.9, 1.98, mat("door_frame", (0.8, 0.8, 0.78), rough=0.5))
    plant(-2.2, 2.2, 1.1)
    for k, (x, y) in enumerate(((-1.2, 1.2), (1.2, 1.2), (-1.2, -1.2), (1.2, -1.2))):
        fluoro(f"wtube{k}", (x, y, 2.66), energy=95.0, flicker=o.get("flicker", 0.3) if k == 1 else 0.0, seed=60 + k)
    if o.get("dress", True):
        DM.dress_waiting(o, DM.Room(-2.6, 2.6, -2.8, 2.6, 2.7))
    return {"chair_seat": 0.47}


def set_office(o):
    world((0.55, 0.57, 0.6), 0.3)
    room(-2.6, 2.6, -2.6, 2.6, 2.6, mat("carpet_office", tex="carpet_office.png", tile=1.0, rough=1.0),
         mat("wall_office", tex="wall_office.png", tile=1.5), mat("ceil", tex="ceiling_tile.png", tile=1.2),
         skirting=mat("skirt_b", (0.3, 0.3, 0.32), rough=0.6))
    fab = mat("cubicle", tex="fabric_cubicle.png", tile=0.5, rough=1.0)
    trim = mat("cub_trim", (0.6, 0.6, 0.58), rough=0.5)
    scrawl = o.get("scrawl")
    pm = mat("scrawl_p", tex="wall_scrawl.png", uv_fixed=True, rough=0.9) if scrawl else None
    for (x0, x1, y0, y1) in ((-1.2, 1.2, 1.86, 1.92), (-1.26, -1.2, 0.3, 1.92), (1.2, 1.26, 0.3, 1.92)):
        slab("cub", x0, x1, y0, y1, 0, 1.4, fab)
        slab("cub_cap", x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, 1.4, 1.43, trim)
    if pm:
        quad("cub_scrawl", 2.3, 1.3, (0.0, 1.855, 0.72), pm, rot=(90, 0, 0))
    for (x0, x1, y0, y1) in ((-2.6, -1.5, 0.0, 0.06), (1.5, 2.6, -0.6, -0.54)):
        slab("cub2", x0, x1, y0, y1, 0, 1.4, fab)
    desk = mat("desk", tex="wood_light.png", tile=0.8, rough=0.5)
    slab("desk", -1.18, 1.18, 1.15, 1.85, 0.72, 0.76, desk)
    slab("desk_ped", 0.6, 1.15, 1.2, 1.82, 0, 0.72, mat("ped", (0.55, 0.55, 0.55), rough=0.5))
    beige = mat("beige", (0.78, 0.74, 0.64), rough=0.5)
    box("crt", (0.42, 0.42, 0.38), (-0.3, 1.55, 0.97), beige)
    scr = mat("crt_screen", (0.1, 0.2, 0.4), emit=(0.25, 0.45, 0.8), emit_strength=2.0, rough=0.1)
    quad("crt_scr", 0.32, 0.25, (-0.3, 1.338, 0.99), scr, rot=(90, 0, 0))
    box("keyboard", (0.45, 0.16, 0.03), (-0.3, 1.25, 0.775), beige)
    for k in range(5):
        box("paper", (0.21, 0.29, 0.004), (0.25 + k * 0.03, 1.4 + k * 0.01, 0.762 + k * 0.004),
            mat("paper", (0.95, 0.95, 0.92), rough=0.9), rot=(0, 0, k * 7))
    cyl("omug", 0.04, 0.1, (0.15, 1.75, 0.81), mat("mug", (0.7, 0.2, 0.15), rough=0.4), seg=8)
    on_back("memo_c", "memo.png", 0.25, 0.32, 0.8, 1.86, 1.15)
    # office chair
    ch = mat("ochair", (0.15, 0.15, 0.17), rough=0.8)
    cx, cy = o.get("chair", (-0.3, 0.7))
    box("och_seat", (0.48, 0.46, 0.08), (cx, cy, 0.48), ch)
    box("och_back", (0.44, 0.06, 0.5), (cx, cy - 0.24, 0.85), ch, rot=(8, 0, 0))
    cyl("och_pole", 0.03, 0.4, (cx, cy, 0.25), beam_m(), seg=6)
    for k in range(5):
        a = k * 72
        box("och_foot", (0.3, 0.04, 0.03), (cx + 0.14 * math.cos(math.radians(a)), cy + 0.14 * math.sin(math.radians(a)), 0.05),
            beam_m(), rot=(0, 0, a))
    slab("filing", 1.55, 2.0, 1.9, 2.55, 0, 1.3, mat("filing", (0.55, 0.57, 0.55), rough=0.5, metal=0.3))
    window("owin", "back", (0.0, 2.6), 1.9, 2.0, 0.9, DM.tod_window(o) if o.get("dress", True) else "window_day.png",
           strength=o.get("win_emit", 1.5), blinds=True)
    if scrawl:
        r = random.Random(77)
        for k in range(26):
            box("floorpaper", (0.21, 0.29, 0.003), (r.uniform(-2.0, 2.0), r.uniform(-1.5, 1.0), 0.003),
                mat("paper", (0.95, 0.95, 0.92), rough=0.9), rot=(0, 0, r.uniform(0, 180)))
    for k, (x, y) in enumerate(((-1.2, 1.0), (1.2, 1.0), (-1.2, -1.4), (1.2, -1.4))):
        fluoro(f"otube{k}", (x, y, 2.56), energy=o.get("tube_e", 90.0), flicker=o.get("flicker", 0.0) if k == 0 else 0.0,
               seed=70 + k, dead=(k in o.get("dead", [])))
    anchors = {"desk_top": 0.76, "chair": (cx, cy)}
    if o.get("dress", True):
        DM.dress_office(o, anchors, DM.Room(-2.6, 2.6, -2.6, 2.6, 2.6))
    return anchors


def beam_m():
    return mat("chair_leg", (0.25, 0.25, 0.27), rough=0.4, metal=0.6)


SETS = {"ward": set_ward, "isolation": set_isolation, "corridor": set_corridor, "morgue": set_morgue,
        "living": set_living, "kitchen": set_kitchen, "bathroom": set_bathroom, "bedroom": set_bedroom,
        "waiting": set_waiting, "office": set_office}

# Transmission / Abilities tape sets (tape_sets_tx.py builds on the helpers above)
import tape_sets_tx as _TX  # noqa: E402
SETS.update(_TX.SETS)

# 1919 trench films (tape_sets_1919.py)
import tape_sets_1919 as _W1  # noqa: E402
SETS.update(_W1.SETS)

# Event tapes (news and plague events, 1997 camcorder): tape_sets_ev.py
import tape_sets_ev as _EV  # noqa: E402
SETS.update(_EV.SETS)

# Event films (news and plague events, 1919): tape_sets_ev_1919.py
import tape_sets_ev_1919 as _EV19  # noqa: E402
SETS.update(_EV19.SETS)

# Real historical events of each era (2019 and today, 1997 camcorder look): tape_sets_hist.py
import tape_sets_hist as _HI  # noqa: E402
SETS.update(_HI.SETS)

# Real historical events of 1919-1922 (old film): tape_sets_hist_1919.py
import tape_sets_hist_1919 as _HI19  # noqa: E402
SETS.update(_HI19.SETS)
