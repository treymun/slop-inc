"""Set dressing + relighting for the ten modern (1997) symptom-tape sets. Called at the end of each set builder in
tape_sets.py (behind set_opts "dress", default on; "dress": false gives back the old bare sets and their old light).

Everything is low-poly everyday detail rather than story: coved skirting, scuffed low walls, outlets and switches,
radiators, smoke detectors and vents, cables and coiled phone cords; homes get a CRT + VCR blinking 12:00, coffee-table
clutter, framed photos, slippers, a kettle and toaster, fridge magnets and a child's drawing; hospitals get proper
beds (tubular rails, laminate head/foot boards, a chart on the foot), bedhead trunking with gas outlets, lockers with a
jug and cup, overbed tables, wheelchairs, sharps and clinical-waste bins, hand-gel, notices, wire-glass doors with kick
plates, trolleys, a wet-floor sign, a payphone; the office gets a CRT desktop, beige tower, binders and pinned papers;
the morgue a hose reel, hanging scale and a covered body with a toe tag. Text is made up (no brands, no emblems).

Lighting: lower world ambient so the practicals shape each room: warm tungsten lamps in homes at night, cool daylight
through windows by day (an area light at the glass), slightly green-white fluorescent tubes in hospitals and offices.
Time of day comes from set_opts "tod" (day / morning / dawn / dusk / night).
"""
import math
import random

import bpy
from mathutils import Vector

import tape_lib as _TL
from tape_lib import FLICKER, ball, box, cyl, light, mat, quad, slab

TUBE = (0.84, 1.0, 0.86)          # cool-white tube with the green cast of old phosphor
TUNGSTEN = (1.0, 0.66, 0.36)
DAYLIGHT = (0.80, 0.88, 1.0)
TOD_WINDOW = {"day": "window_day.png", "morning": "window_day.png", "dawn": "window_dusk.png", "dusk": "window_dusk.png",
              "night": "window_night.png"}
WALL_YAW = {"back": 0.0, "left": 90.0, "right": -90.0, "front": 180.0}


def tod_window(o, default="day"):
    return o.get("window") or TOD_WINDOW.get(o.get("tod", default), "window_day.png")


# ------------------------------------------------------------------ materials
def C(name, color, **k):
    return mat("dm_" + name, color, **k)


def M_chrome():
    return mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9)


def M_wood():
    return mat("wood", tex="wood.png", tile=0.6, rough=0.6)


def M_wood_light():
    return mat("wood_light", tex="wood_light.png", tile=0.6, rough=0.5)


def M_white():
    return C("white_pl", (0.80, 0.80, 0.78), rough=0.5)


def M_cream():
    return C("cream", (0.80, 0.77, 0.68), rough=0.45)


def M_beige():
    return mat("beige", (0.78, 0.74, 0.64), rough=0.5)


def M_black():
    return C("black_pl", (0.05, 0.05, 0.055), rough=0.4)


def M_grey():
    return C("grey", (0.42, 0.43, 0.44), rough=0.5)


def M_paper():
    return C("paper", (0.84, 0.84, 0.8), rough=0.9)


def M_cord():
    return C("cord", (0.07, 0.07, 0.07), rough=0.5)


def M_glass():
    return C("glass", (0.75, 0.86, 0.86), rough=0.05, spec=0.8, alpha=0.3)


def M_steel():
    return mat("steel", tex="steel.png", tile=0.5, rough=0.35, metal=0.75)


def M_tex(tex, rough=0.8, emit=0.0, alpha=False):
    return mat("dmt_" + tex, tex=tex, uv_fixed=True, rough=rough, tex_emit=emit > 0, emit_strength=emit,
               tex_alpha=alpha, clip=alpha)


# ------------------------------------------------------------------ frames + low-level helpers
class F:
    """Local frame at (x, y, z) turned by yaw; local -Y is the front (toward the room / the camera)."""

    def __init__(self, x, y, z=0.0, yaw=0.0):
        self.x, self.y, self.z, self.yaw = x, y, z, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def p(self, dx, dy, dz):
        return (self.x + dx * self.c - dy * self.s, self.y + dx * self.s + dy * self.c, self.z + dz)

    def box(self, name, size, dx, dy, dz, m, rot=(0, 0, 0)):
        return box(name, size, self.p(dx, dy, dz), m, rot=(rot[0], rot[1], rot[2] + self.yaw))

    def cyl(self, name, r, h, dx, dy, dz, m, seg=8, rot=(0, 0, 0), r2=None, caps=True):
        return cyl(name, r, h, self.p(dx, dy, dz), m, seg=seg, rot=(rot[0], rot[1], rot[2] + self.yaw), r2=r2, caps=caps)

    def ball(self, name, r, dx, dy, dz, m, scale=(1, 1, 1), subdiv=1):
        b = ball(name, r, self.p(dx, dy, dz), m, subdiv=subdiv, scale=scale)
        b.rotation_euler = (0, 0, math.radians(self.yaw))
        return b

    def front(self, name, w, h, dx, dy, dz, m):
        """Upright quad facing local -Y (readable from the front)."""
        return quad(name, w, h, self.p(dx, dy, dz), m, rot=(90, 0, self.yaw))

    def up(self, name, w, h, dx, dy, dz, m, extra=0.0):
        return quad(name, w, h, self.p(dx, dy, dz), m, rot=(0, 0, self.yaw + extra))


class Room:
    def __init__(self, x0, x1, y0, y1, h):
        self.x0, self.x1, self.y0, self.y1, self.h = x0, x1, y0, y1, h

    def wall(self, wall, u, z=0.0):
        """Frame on a wall: origin on the wall surface at u (x for back/front, y for left/right), facing the room."""
        if wall == "back":
            x, y = u, self.y1
        elif wall == "front":
            x, y = u, self.y0
        elif wall == "left":
            x, y = self.x0, u
        else:
            x, y = self.x1, u
        return F(x, y, z, WALL_YAW[wall])

    def span(self, wall):
        return (self.x0, self.x1) if wall in ("back", "front") else (self.y0, self.y1)


def uvquad(name, w, h, loc, m, rot, u0=0.0, u1=1.0, v0=0.0, v1=1.0):
    """Quad showing only the (u0..u1, v0..v1) window of its texture (atlas cells)."""
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.verify()
    for lp, (u, v) in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
        lp[uv].uv = (u, v)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    me.materials.append(m)
    return ob


def cable(points, r=0.004, m=None, name="cable"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 0
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for i, p in enumerate(points):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    ob = bpy.data.objects.new(name, cu)
    _TL.col().objects.link(ob)
    cu.materials.append(m or M_cord())
    return ob


def sag(a, b, s=0.05, n=8):
    out = []
    for i in range(n + 1):
        t = i / n
        p = Vector(a).lerp(Vector(b), t)
        p.z -= s * 4.0 * t * (1 - t)
        out.append(tuple(p))
    return out


def coil(a, b, turns=12, r=0.011, droop=0.12, m=None, name="coil"):
    """Coiled phone cord from a to b, drooping in the middle."""
    a, b = Vector(a), Vector(b)
    ax = b - a
    d = ax.normalized()
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = d.cross(ref).normalized()
    v = d.cross(u).normalized()
    n = int(turns * 6)
    pts = []
    for i in range(n + 1):
        t = i / n
        ang = t * turns * 2 * math.pi
        p = a + ax * t + (u * math.cos(ang) + v * math.sin(ang)) * r
        p.z -= droop * 4 * t * (1 - t)
        pts.append(tuple(p))
    return cable(pts, 0.0022, m, name)


def hide(*names):
    """Hide the old set's placeholder props that the dressing replaces."""
    for ob in bpy.data.objects:
        if ob.name.split(".")[0] in names:
            ob.hide_render = True
            ob.hide_viewport = True


def hide_near(names, x0, x1, y0, y1):
    """Hide placeholder objects of the given names whose origin lies inside an x/y box."""
    for ob in bpy.data.objects:
        if ob.name.split(".")[0] in names and x0 <= ob.location.x <= x1 and y0 <= ob.location.y <= y1:
            ob.hide_render = True
            ob.hide_viewport = True


def blink(m, period=30, duty=0.5, frames=None):
    """Blink an emissive material on/off (VCR clock flashing 12:00, a smoke detector LED)."""
    es = _TL.emission_socket(m)
    on = es.default_value
    frames = frames or _TL.FRAMES
    last = None
    for f in range(0, frames + 2):
        state = (f % period) < period * duty
        if state != last:
            es.default_value = on if state else 0.0
            es.keyframe_insert("default_value", frame=f)
            last = state
    ad = m.node_tree.animation_data
    if ad and ad.action:
        for fc in _TL._fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


# ------------------------------------------------------------------ relighting
def world_set(mult, color=None):
    w = bpy.context.scene.world
    if not w:
        return
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[1].default_value *= mult
    if color:
        bg.inputs[0].default_value = (*color, 1.0)


def retune(name, mult=1.0, color=None, emit=None, emit_mult=None):
    """Scale / recolour a set light (and keep its flicker base in step); optionally recolour its emissive tube."""
    ob = bpy.data.objects.get(name)
    if ob is None or ob.type != "LIGHT":
        return None
    ob.data.energy *= mult
    if color:
        ob.data.color = color
    for i, f in enumerate(FLICKER):
        if f[0] is ob:
            FLICKER[i] = (f[0], f[1], f[2] * mult) + tuple(f[3:])
    m = bpy.data.materials.get(f"{name}_tube")
    if m:
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if emit:
            bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        if emit_mult is not None:
            bsdf.inputs["Emission Strength"].default_value *= emit_mult
    return ob


def tubes(prefix, color=TUBE, mult=1.0):
    for ob in list(bpy.data.objects):
        if ob.type == "LIGHT" and ob.name.startswith(prefix):
            retune(ob.name, mult, color, emit=color, emit_mult=1.0 if mult > 0 else 0.0)


def area(name, loc, rot, size, size_y, color, energy, shadow=True):
    return light(name, "AREA", loc, color, energy, size=size, size_y=size_y, rot=rot, shadow=shadow)


def window_light(R, wall, u, z, w, h, color, energy, d=0.15):
    """Daylight through a window: an area light just inside the glass (behind any blinds), shining into the room."""
    rot = {"back": (-90, 0, 0), "front": (90, 0, 0), "left": (0, -90, 0), "right": (0, 90, 0)}[wall]
    fr = R.wall(wall, u, z)
    if wall in ("back", "front"):
        sx, sy = w, h
    else:
        sx, sy = h, w
    return area("win_light", fr.p(0, -d, 0), rot, sx, sy, color, energy)


# ------------------------------------------------------------------ room fittings
def skirting(R, walls, m, h=0.1, d=0.018):
    for wl in walls:
        a, b = R.span(wl)
        fr = R.wall(wl, (a + b) / 2)
        fr.box("dm_skirt", (b - a, d, h), 0, -d / 2, h / 2, m)


def bumper(R, walls, z=0.3, m=None, ranges=None):
    """Trolley bumper rail along hospital walls."""
    m = m or C("bumper", (0.62, 0.6, 0.55), rough=0.4)
    for wl in walls:
        a, b = (ranges or {}).get(wl, R.span(wl))
        fr = R.wall(wl, (a + b) / 2)
        fr.box("dm_bumper", (b - a, 0.03, 0.12), 0, -0.015, z, m)


def grime(R, wall, u0, u1, h=0.42, seed=0):
    """Scuffed, darkened low wall (shoes, mops, trolleys)."""
    m = M_tex("grime.png", alpha=True, rough=0.9)
    r = random.Random(seed)
    u = u0
    while u < u1 - 0.2:
        w = min(u1 - u, r.uniform(0.9, 1.6))
        fr = R.wall(wall, u + w / 2)
        fr.front("dm_grime", w, h * r.uniform(0.8, 1.15), 0, -0.004, h / 2, m)
        u += w


def stain(x, y, z, size, rot=(180, 0, 0)):
    quad("dm_stain", size, size * 0.8, (x, y, z), M_tex("stain_damp.png", alpha=True, rough=0.9), rot=rot)


def outlet(R, wall, u, z=0.3, plugs=0):
    fr = R.wall(wall, u, z)
    fr.box("dm_outlet", (0.15, 0.012, 0.085), 0, -0.006, 0, M_white())
    for k in (-1, 1):
        fr.box("dm_outlet_sw", (0.016, 0.006, 0.02), k * 0.05, -0.014, 0.018, M_white())
    for k in range(plugs):
        fr.box("dm_plug", (0.04, 0.03, 0.045), -0.035 + k * 0.07, -0.025, -0.005, M_black())
    return fr


def switch(R, wall, u, z=1.2):
    fr = R.wall(wall, u, z)
    fr.box("dm_switch", (0.085, 0.012, 0.085), 0, -0.006, 0, M_white())
    fr.box("dm_switch_r", (0.024, 0.01, 0.036), 0, -0.014, 0, M_white(), rot=(8, 0, 0))


def smoke_detector(x, y, h, seed=0):
    cyl("dm_smoke", 0.07, 0.035, (x, y, h - 0.0175), M_white(), seg=10)
    led = C("led_red", (1, 0.1, 0.05), emit=(1, 0.1, 0.05), emit_strength=6.0)
    ball("dm_smoke_led", 0.006, (x + 0.04, y, h - 0.037), led)
    blink(led, period=60, duty=0.1)


def vent(x, y, h, w=0.45, d=0.45):
    quad("dm_vent", w, d, (x, y, h - 0.004), M_tex("vent.png", rough=0.7), rot=(180, 0, 0))


def radiator(R, wall, u, length=1.0, z0=0.14, hgt=0.55, m=None):
    m = m or C("radiator", (0.84, 0.82, 0.76), rough=0.35)
    fr = R.wall(wall, u, 0)
    fr.box("dm_rad", (length, 0.05, hgt), 0, -0.07, z0 + hgt / 2, m)
    n = int(length / 0.07)
    for k in range(n):
        fr.box("dm_rad_fin", (0.018, 0.012, hgt - 0.04), -length / 2 + 0.04 + k * length / n, -0.1, z0 + hgt / 2, m)
    fr.box("dm_rad_top", (length, 0.07, 0.015), 0, -0.07, z0 + hgt, m)
    for k in (-1, 1):
        fr.box("dm_rad_bracket", (0.03, 0.06, 0.03), k * (length / 2 - 0.1), -0.03, z0 + hgt - 0.08, m)
    fr.cyl("dm_rad_pipe", 0.012, z0, length / 2 + 0.03, -0.07, z0 / 2, M_chrome(), seg=6)
    fr.cyl("dm_rad_valve", 0.02, 0.05, length / 2 + 0.03, -0.07, z0 + 0.02, C("valve", (0.75, 0.73, 0.68), rough=0.4), seg=6)


def picture(R, wall, u, z, w, h, tex, frame=None, d=0.0):
    fr = R.wall(wall, u, z)
    frame = frame or C("frame_dark", (0.12, 0.08, 0.05), rough=0.5)
    fr.box("dm_frame", (w + 0.04, 0.02, h + 0.04), 0, -0.01 - d, 0, frame)
    fr.front("dm_pic", w, h, 0, -0.0215 - d, 0, M_tex(tex, rough=0.4))
    return fr


def notice(R, wall, u, z, w, h, tex, d=0.004):
    fr = R.wall(wall, u, z)
    fr.front("dm_notice", w, h, 0, -d, 0, M_tex(tex, rough=0.85))
    return fr


def door(R, wall, u, w=0.86, h=2.02, kind="home", label=None, wire=True, m=None):
    """A door set into the wall: architrave, leaf, handle; hospital doors add a kick plate, push plate,
    wire-glass vision panel and an overhead closer."""
    fr = R.wall(wall, u, 0)
    trim = C("architrave", (0.84, 0.82, 0.76), rough=0.45) if kind == "home" else C("doorframe_h", (0.55, 0.58, 0.6), rough=0.4,
                                                                                    metal=0.3)
    leaf = m or (C("door_paint", (0.82, 0.8, 0.74), rough=0.5) if kind == "home" else mat("door", tex="wood_light.png", tile=0.8, rough=0.7))
    fr.box("dm_door_leaf", (w, 0.04, h), 0, -0.02, h / 2, leaf)
    for s in (-1, 1):
        fr.box("dm_door_arch", (0.07, 0.025, h + 0.07), s * (w / 2 + 0.035), -0.0125, (h + 0.07) / 2, trim)
    fr.box("dm_door_arch_t", (w + 0.14, 0.025, 0.07), 0, -0.0125, h + 0.035, trim)
    fr.box("dm_door_handle", (0.13, 0.05, 0.022), w / 2 - 0.12, -0.065, 1.0, M_chrome())
    fr.box("dm_door_rose", (0.05, 0.012, 0.05), w / 2 - 0.08, -0.045, 1.0, M_chrome())
    if kind == "home":
        pm = C("door_panel", (0.74, 0.72, 0.66), rough=0.5)
        for zz, hh in ((0.55, 0.75), (1.45, 0.75)):
            fr.box("dm_door_panel", (w - 0.26, 0.006, hh), 0, -0.043, zz, pm)
    else:
        fr.box("dm_kick", (w - 0.04, 0.006, 0.26), 0, -0.043, 0.15, M_steel())
        fr.box("dm_push", (0.1, 0.006, 0.3), w / 2 - 0.12, -0.043, 1.3, M_steel())
        fr.box("dm_closer", (0.32, 0.06, 0.06), -w / 4, -0.07, h - 0.08, C("closer", (0.5, 0.5, 0.52), rough=0.4, metal=0.4))
        fr.box("dm_closer_arm", (0.3, 0.02, 0.02), -w / 4 + 0.15, -0.1, h - 0.06, C("closer", (0.5, 0.5, 0.52)), rot=(0, 0, 25))
        if wire:
            fr.front("dm_door_wire", 0.24, 0.62, 0, -0.0425, 1.48, M_tex("wire_glass.png", rough=0.15))
            fr.box("dm_door_wire_fr", (0.28, 0.006, 0.66), 0, -0.041, 1.48, C("doorframe_h", (0.55, 0.58, 0.6)))
            fr.front("dm_door_wire", 0.24, 0.62, 0, -0.0445, 1.48, M_tex("wire_glass.png", rough=0.15))
    if label:
        fr.front("dm_door_sign", 0.3, 0.1, 0, -0.045, 1.82, M_tex(label, rough=0.7))
    return fr


# ------------------------------------------------------------------ small props
def mug(x, y, z, colr=(0.7, 0.2, 0.15), yaw=0.0, name="dm_mug"):
    m = C(f"mug_{colr}", colr, rough=0.35, spec=0.5)
    cyl(name, 0.04, 0.095, (x, y, z + 0.0475), m, seg=10)
    f = F(x, y, z, yaw)
    f.box(name + "_handle", (0.012, 0.035, 0.055), 0.048, 0, 0.05, m)
    cyl(name + "_tea", 0.036, 0.002, (x, y, z + 0.08), C("tea", (0.22, 0.12, 0.05), rough=0.1), seg=10)


def glass_water(x, y, z):
    cyl("dm_glass", 0.035, 0.115, (x, y, z + 0.0575), M_glass(), seg=10)
    cyl("dm_water", 0.031, 0.07, (x, y, z + 0.036), C("water", (0.6, 0.75, 0.8), rough=0.05, alpha=0.45), seg=10)


def pill_bottle(x, y, z, colr=(0.5, 0.22, 0.04), lying=False):
    if lying:
        cyl("dm_pills", 0.022, 0.07, (x, y, z + 0.022), C(f"pills_{colr}", colr, rough=0.2, spec=0.8), seg=8, rot=(90, 0, 30))
        return
    cyl("dm_pills", 0.022, 0.07, (x, y, z + 0.035), C(f"pills_{colr}", colr, rough=0.2, spec=0.8), seg=8)
    cyl("dm_pills_cap", 0.024, 0.02, (x, y, z + 0.08), M_white(), seg=8)
    quad("dm_pills_label", 0.03, 0.03, (x, y - 0.0225, z + 0.035), M_paper(), rot=(90, 0, 0))


def tissue_box(x, y, z, yaw=0.0):
    f = F(x, y, z, yaw)
    f.box("dm_tissues", (0.24, 0.12, 0.09), 0, 0, 0.045, mat("dmt_tissue_box.png", tex="tissue_box.png", tile=0.24, rough=0.8))
    f.box("dm_tissue", (0.07, 0.04, 0.05), 0, 0, 0.1, C("tissue", (0.9, 0.9, 0.9), rough=1.0), rot=(0, 15, 0))


def newspaper(x, y, z, yaw=0.0):
    f = F(x, y, z, yaw)
    f.box("dm_news_body", (0.3, 0.4, 0.012), 0, 0, 0.006, C("newsprint", (0.74, 0.72, 0.66), rough=0.95))
    f.up("dm_news", 0.3, 0.4, 0, 0, 0.0125, M_tex("newspaper.png", rough=0.95))


def magazine(x, y, z, yaw=0.0, k=0):
    f = F(x, y, z, yaw)
    f.box("dm_mag_body", (0.21, 0.28, 0.006), 0, 0, 0.003, M_paper())
    uvquad("dm_mag", 0.21, 0.28, f.p(0, 0, 0.0065), M_tex("magazines.png", rough=0.4), (0, 0, yaw),
           u0=k * 0.25, u1=(k + 1) * 0.25)


def book_stack(x, y, z, n=3, seed=0):
    r = random.Random(seed)
    zz = z
    for k in range(n):
        t = r.uniform(0.025, 0.045)
        c = r.choice([(0.5, 0.1, 0.1), (0.1, 0.2, 0.4), (0.15, 0.3, 0.15), (0.6, 0.5, 0.3), (0.2, 0.2, 0.2)])
        box("dm_book", (r.uniform(0.14, 0.2), r.uniform(0.2, 0.25), t), (x + r.uniform(-0.01, 0.01), y, zz + t / 2),
            C(f"book_{c}", c, rough=0.7), rot=(0, 0, r.uniform(-12, 12)))
        zz += t


def remote(x, y, z, yaw=0.0):
    f = F(x, y, z, yaw)
    f.box("dm_remote", (0.05, 0.18, 0.022), 0, 0, 0.011, M_black())
    f.box("dm_remote_btn", (0.012, 0.012, 0.004), 0, -0.065, 0.023, C("btn_red", (0.7, 0.05, 0.05), rough=0.4))
    f.box("dm_remote_pad", (0.035, 0.06, 0.003), 0, 0.02, 0.023, C("btn_grey", (0.35, 0.35, 0.36), rough=0.5))


def ashtray(x, y, z, butts=4, seed=0):
    cyl("dm_ashtray", 0.065, 0.025, (x, y, z + 0.0125), C("ashtray", (0.35, 0.3, 0.22), rough=0.1, spec=0.8, alpha=0.85), seg=10)
    cyl("dm_ash", 0.05, 0.003, (x, y, z + 0.02), C("ash", (0.3, 0.3, 0.29), rough=1.0), seg=10)
    r = random.Random(seed)
    for k in range(butts):
        a = r.uniform(0, 360)
        cyl("dm_butt", 0.004, 0.03, (x + math.cos(math.radians(a)) * 0.03, y + math.sin(math.radians(a)) * 0.03, z + 0.026),
            C("butt", (0.85, 0.6, 0.3), rough=0.9), seg=5, rot=(90, 0, a))


def phone_desk(x, y, z, yaw=0.0, colr=(0.78, 0.74, 0.64), cord_to=None):
    f = F(x, y, z, yaw)
    m = C(f"phone_{colr}", colr, rough=0.45)
    f.box("dm_phone_base", (0.2, 0.22, 0.06), 0, 0, 0.03, m)
    f.box("dm_phone_top", (0.18, 0.12, 0.03), 0, 0.03, 0.065, m, rot=(-12, 0, 0))
    f.box("dm_phone_keys", (0.1, 0.08, 0.004), 0, -0.06, 0.062, C("keys", (0.3, 0.3, 0.3), rough=0.5))
    f.box("dm_handset", (0.22, 0.055, 0.045), 0, 0.03, 0.1, m)
    for s in (-1, 1):
        f.box("dm_handset_end", (0.05, 0.06, 0.03), s * 0.09, 0.03, 0.085, m)
    a = f.p(-0.11, 0.03, 0.09)
    b = f.p(-0.1, -0.08, 0.02)
    coil(a, b, turns=9, r=0.009, droop=0.03, name="dm_phone_coil")
    if cord_to:
        cable(sag(f.p(0.1, 0.1, 0.01), cord_to, 0.02, 6), 0.0025, M_cord(), "dm_phone_line")


def wall_phone(R, wall, u, z=1.45, colr=(0.82, 0.8, 0.72)):
    fr = R.wall(wall, u, z)
    m = C(f"phone_{colr}", colr, rough=0.45)
    fr.box("dm_wphone", (0.1, 0.05, 0.22), 0, -0.025, 0, m)
    fr.box("dm_wphone_keys", (0.06, 0.006, 0.08), 0, -0.052, -0.04, C("keys", (0.3, 0.3, 0.3), rough=0.5))
    fr.box("dm_whandset", (0.05, 0.045, 0.22), 0, -0.075, 0.02, m)
    coil(fr.p(0, -0.08, -0.09), fr.p(0.02, -0.06, -0.12), turns=10, r=0.01, droop=0.55, name="dm_wphone_coil")


def lamp_table(x, y, z, energy, name="dm_tlamp", shade=(0.86, 0.76, 0.56), seed=0, flicker=0.0):
    cyl(name + "_base", 0.07, 0.04, (x, y, z + 0.02), C("lampbase2", (0.55, 0.42, 0.25), rough=0.3, metal=0.5), seg=10)
    cyl(name + "_stem", 0.012, 0.3, (x, y, z + 0.19), C("lampbase2", (0.55, 0.42, 0.25)), seg=6)
    lo = _TL.lamp(name, (x, y, z + 0.42), color=TUNGSTEN, energy=energy, shade_r=0.15, shade_h=0.18, shade_col=shade,
                  seed=seed, flicker=flicker)
    if energy <= 0:
        m = bpy.data.materials.get(f"{name}_shade")
        if m:
            _TL.emission_socket(m).default_value = 0.0
    return lo


def shoes(x, y, yaw=0.0, colr=(0.12, 0.08, 0.05), slipper=False):
    f = F(x, y, 0, yaw)
    m = C(f"shoe_{colr}", colr, rough=0.9 if slipper else 0.5)
    for s in (-1, 1):
        f.box("dm_shoe", (0.095, 0.26, 0.05 if slipper else 0.08), s * 0.065, s * 0.02, 0.025 if slipper else 0.04, m,
              rot=(0, 0, s * 6))


def cushion(x, y, z, colr, yaw=0.0, tilt=-15.0):
    m = C(f"cush_{colr}", colr, rough=0.95)
    b = box("dm_cushion", (0.38, 0.12, 0.36), (x, y, z), m, rot=(tilt, 0, yaw))
    box("dm_cushion_puff", (0.32, 0.16, 0.3), (x, y, z), m, rot=(tilt, 0, yaw))
    return b


def bin_pedal(x, y, colr=(0.75, 0.76, 0.78), h=0.38, r=0.13):
    m = C(f"bin_{colr}", colr, rough=0.3, metal=0.5)
    cyl("dm_bin", r, h, (x, y, h / 2), m, seg=10)
    cyl("dm_bin_lid", r + 0.005, 0.025, (x, y, h + 0.012), m, seg=10)
    box("dm_bin_pedal", (0.08, 0.06, 0.015), (x, y - r - 0.02, 0.02), M_black())


def paper_balls(x, y, z, n=4, seed=0):
    r = random.Random(seed)
    for k in range(n):
        ball("dm_paperball", 0.035, (x + r.uniform(-0.08, 0.08), y + r.uniform(-0.08, 0.08), z + 0.03), M_paper(),
             scale=(1, 0.9, 0.85))


# ------------------------------------------------------------------ hospital
def hospital_bed(cx, cy, yaw=0, top=0.62, length=2.0, width=0.95, rails=True, blanket=True, front_down=False,
                 blanket_col=(0.70, 0.80, 0.92)):
    """A 90s ward bed: same footprint and mattress top as tape_sets.hospital_bed, but a tubular frame, laminate
    head/foot boards, tubular cot-sides, casters, a turned-down sheet and a chart on the foot. Head at local +Y."""
    f = F(cx, cy, 0, 90 if yaw == 90 else 0)
    W, L = width, length
    frame = C("bedframe2", (0.6, 0.62, 0.64), rough=0.35, metal=0.6)
    lam = mat("bed_laminate", (0.9, 0.85, 0.78), tex="wood_light.png", tile=0.5, rough=0.45)
    sheet = C("sheet_bed", (0.66, 0.69, 0.72), rough=0.95)
    f.box("bed_platform", (W - 0.02, L - 0.02, 0.04), 0, 0, top - 0.18, frame)
    for s in (-1, 1):
        f.box("bed_chassis", (0.05, L - 0.3, 0.06), s * (W / 2 - 0.12), 0, top - 0.3, frame)
        f.box("bed_xmember", (W - 0.25, 0.05, 0.05), 0, s * (L / 2 - 0.25), top - 0.3, frame)
    f.box("bed_jack", (0.22, 0.5, max(0.04, top - 0.42)), 0, 0, 0.12 + max(0.04, top - 0.42) / 2,
          C("bedjack", (0.25, 0.26, 0.27), rough=0.5, metal=0.4))
    lh = max(0.06, top - 0.4)
    for dx in (-1, 1):
        for dy in (-1, 1):
            px, py = dx * (W / 2 - 0.08), dy * (L / 2 - 0.08)
            f.cyl("bed_leg", 0.022, lh, px, py, 0.1 + lh / 2, frame, seg=6)
            f.box("bed_fork", (0.03, 0.05, 0.06), px, py, 0.08, frame)
            f.cyl("bed_caster", 0.045, 0.03, px, py, 0.05, mat("rubber", (0.08, 0.08, 0.08), rough=0.7), seg=10, rot=(0, 90, 0))
    f.box("bed_brake", (0.12, 0.05, 0.02), W / 2 - 0.15, -L / 2 + 0.05, 0.14, C("brake_red", (0.6, 0.08, 0.06), rough=0.4))
    # mattress (same box as the old bed: top surface at `top`), pillow, blanket + turned-down sheet
    f.box("bed_mattress", (W - 0.04, L - 0.04, 0.16), 0, 0, top - 0.08, sheet)
    f.box("bed_mattress_band", (W - 0.035, L - 0.035, 0.04), 0, 0, top - 0.14, C("mattress_cover", (0.3, 0.42, 0.55), rough=0.4))
    f.box("pillow", (0.55, 0.32, 0.1), 0, L / 2 - 0.25, top + 0.04, C("pillow2", (0.78, 0.8, 0.84), rough=0.95))
    f.box("pillow_top", (0.5, 0.27, 0.03), 0, L / 2 - 0.25, top + 0.095, C("pillow2", (0.78, 0.8, 0.84)))
    if blanket:
        bm = mat("blanket_c", blanket_col, tex="blanket_hosp.png", tile=0.6, rough=0.95)
        f.box("blanket", (W + 0.04, 0.9, 0.06), 0, -L / 2 + 0.5, top + 0.02, bm)
        f.box("blanket_fold", (W + 0.05, 0.14, 0.065), 0, -L / 2 + 0.88, top + 0.025, sheet)
        for s in (-1, 1):
            f.box("blanket_side", (0.02, 0.9, 0.22), s * (W / 2 + 0.03), -L / 2 + 0.5, top - 0.08, bm)
    # head and foot boards: laminate panel in a tubular frame
    for end, ph, ztop in ((1, 0.4, 0.45), (-1, 0.26, 0.3)):
        yy = end * (L / 2 - 0.02)
        f.box("bed_board", (W - 0.1, 0.03, ph), 0, yy, top - 0.02 + ph / 2, lam)
        for s in (-1, 1):
            f.cyl("bed_post", 0.02, ztop + 0.3, s * (W / 2 - 0.03), yy, top - 0.3 + (ztop + 0.3) / 2, frame, seg=6)
        f.box("bed_board_bar", (W, 0.04, 0.04), 0, yy, top + ztop - 0.02, frame)
    # chart on the foot board
    f.box("bed_chart_board", (0.24, 0.012, 0.32), 0.18, -L / 2 - 0.012, top + 0.05, C("clipboard", (0.35, 0.25, 0.15), rough=0.6))
    f.front("bed_chart", 0.21, 0.28, 0.18, -L / 2 - 0.019, top + 0.04, M_tex("chart_clip.png", rough=0.8))
    f.box("bed_chart_clip", (0.08, 0.02, 0.03), 0.18, -L / 2 - 0.02, top + 0.2, M_chrome())
    # tubular cot-sides on the head half (the front one folded down for patients sitting on the edge)
    if rails:
        for s in (-1, 1):
            down = front_down and s == -1
            z0 = top - 0.32 if down else top + 0.02
            xx = s * (W / 2 + 0.03)
            for k in range(3):
                f.cyl("bed_rail", 0.011, 0.9, xx, 0.25, z0 + k * 0.1, M_chrome(), seg=6, rot=(90, 0, 0))
            for e in (-1, 1):
                f.box("bed_rail_post", (0.022, 0.022, 0.24), xx, 0.25 + e * 0.44, z0 + 0.1, M_chrome())
        # bed control handset hooked over the far cot-side, its cord trailing down
        hx = W / 2 + 0.05
        f.box("bed_handset", (0.03, 0.06, 0.14), hx, 0.0, top + 0.08, C("handset", (0.86, 0.84, 0.76), rough=0.5))
        cable(sag(f.p(hx, 0.0, top + 0.01), f.p(W / 2 - 0.2, -0.3, top - 0.3), 0.1, 6), 0.004, C("cord_grey", (0.6, 0.6, 0.58)),
              "bed_handset_cord")
    return top


def bedhead(x0, x1, wall_y, z=1.42, head_x=None, night=False, nbm=False):
    """Bedhead trunking on the back wall: gas outlets (O2 / air / vac), a flowmeter, a suction jar, a nurse-call unit
    and an angled reading light."""
    t = C("trunking", (0.83, 0.81, 0.74), rough=0.45)
    f = F((x0 + x1) / 2, wall_y, 0, 0)
    L = x1 - x0
    f.box("dm_trunk", (L, 0.07, 0.15), 0, -0.035, z, t)
    f.box("dm_trunk_lip", (L, 0.075, 0.02), 0, -0.0375, z + 0.085, t)
    hx = head_x if head_x is not None else x0 + 0.5
    g = F(hx - 0.3, wall_y, 0, 0)
    g.front("dm_gas", 0.36, 0.12, 0, -0.0705, z, M_tex("gas_panel.png", rough=0.5))
    g.cyl("dm_flow", 0.016, 0.11, -0.12, -0.1, z - 0.15, M_glass(), seg=8)
    g.ball("dm_flow_ball", 0.008, -0.12, -0.1, z - 0.13, C("flowball", (0.1, 0.7, 0.2), rough=0.3))
    g.cyl("dm_flow_nut", 0.02, 0.03, -0.12, -0.1, z - 0.08, M_chrome(), seg=8)
    g.cyl("dm_suction", 0.055, 0.15, 0.16, -0.12, z - 0.2, M_glass(), seg=10)
    g.cyl("dm_suction_lid", 0.058, 0.025, 0.16, -0.12, z - 0.115, C("lid_blue", (0.2, 0.35, 0.6), rough=0.4), seg=10)
    g.box("dm_suction_bracket", (0.05, 0.06, 0.03), 0.16, -0.08, z - 0.1, M_chrome())
    cable([g.p(0.16, -0.12, z - 0.1), g.p(0.2, -0.14, z - 0.35), g.p(0.25, -0.2, z - 0.5)], 0.006, C("tube_clear", (0.8, 0.85, 0.85), rough=0.2, alpha=0.6),
          "dm_suction_tube")
    c = F(hx + 0.35, wall_y, 0, 0)
    c.box("dm_call", (0.09, 0.035, 0.11), 0, -0.088, z, C("callunit", (0.9, 0.9, 0.86), rough=0.5))
    c.box("dm_call_btn", (0.03, 0.008, 0.03), 0, -0.108, z + 0.015, C("btn_red", (0.7, 0.05, 0.05), rough=0.4))
    # reading light on a short arm
    r = F(hx, wall_y, 0, 0)
    r.box("dm_rlight_arm", (0.04, 0.3, 0.04), 0, -0.15, z + 0.38, t)
    r.box("dm_rlight", (0.36, 0.14, 0.07), 0, -0.32, z + 0.38, t)
    em = C("rlight_face", (1, 1, 1), emit=(1.0, 0.9, 0.75), emit_strength=2.0 if night else 0.0)
    quad("dm_rlight_face", 0.3, 0.1, r.p(0, -0.32, z + 0.344), em, rot=(180, 0, 0))
    if nbm:
        r.front("dm_nbm", 0.2, 0.125, 0.45, -0.004, z + 0.3, M_tex("sign_nilmouth.png", rough=0.8))
    return c.p(0, -0.11, z - 0.05), r.p(0, -0.32, z + 0.33)


def locker_items(x, y, top, seed=0):
    """Jug, cup, tissues, a get-well card and grapes on the bedside locker (x, y = top centre)."""
    cyl("dm_jug", 0.055, 0.17, (x - 0.12, y + 0.06, top + 0.085), C("jug", (0.75, 0.86, 0.9), rough=0.15, alpha=0.55), seg=10)
    cyl("dm_jug_lid", 0.058, 0.025, (x - 0.12, y + 0.06, top + 0.18), C("lid_blue", (0.2, 0.35, 0.6), rough=0.4), seg=10)
    cyl("dm_cup", 0.035, 0.08, (x + 0.0, y - 0.08, top + 0.04), C("cup_pl", (0.85, 0.86, 0.9), rough=0.4), seg=10)
    tissue_box(x + 0.1, y + 0.08, top, yaw=10)
    card = C("card", (0.86, 0.6, 0.65), rough=0.7)
    quad("dm_card", 0.1, 0.13, (x + 0.12, y - 0.1, top + 0.06), card, rot=(70, 0, 20))
    quad("dm_card2", 0.1, 0.13, (x + 0.135, y - 0.06, top + 0.06), card, rot=(110, 0, 20))
    r = random.Random(seed)
    g = C("grape", (0.25, 0.08, 0.2), rough=0.3, spec=0.6)
    for k in range(7):
        ball("dm_grape", 0.016, (x - 0.05 + r.uniform(-0.03, 0.03), y - 0.1 + r.uniform(-0.03, 0.03), top + 0.016 + (k // 4) * 0.022),
             g)


def locker_front(x0, x1, y_front, top=0.78):
    """Drawer line and handles on the old cabinet's front face (y_front faces -Y)."""
    cx = (x0 + x1) / 2
    box("dm_locker_line", (x1 - x0 - 0.04, 0.004, 0.006), (cx, y_front - 0.002, top - 0.18), C("dark", (0.15, 0.1, 0.06)))
    box("dm_locker_line", (0.006, 0.004, top - 0.26), (cx, y_front - 0.002, (top - 0.2) / 2), C("dark", (0.15, 0.1, 0.06)))
    box("dm_locker_h", (0.1, 0.02, 0.02), (cx, y_front - 0.012, top - 0.1), M_chrome())
    box("dm_locker_h", (0.02, 0.02, 0.1), (cx - 0.04, y_front - 0.012, top - 0.35), M_chrome())


def overbed_table(x, y, yaw=0.0, items=True):
    f = F(x, y, 0, yaw)
    t = mat("dm_tray_top", (0.62, 0.5, 0.38), tex="wood_light.png", tile=0.4, rough=0.4)
    fr = C("bedframe2", (0.6, 0.62, 0.64), rough=0.35, metal=0.6)
    f.box("dm_obt_foot", (0.06, 0.5, 0.04), 0.3, 0, 0.04, fr)
    for s in (-1, 1):
        f.cyl("dm_obt_caster", 0.025, 0.02, 0.3, s * 0.23, 0.025, mat("rubber", (0.08, 0.08, 0.08)), seg=8, rot=(0, 90, 0))
    f.box("dm_obt_col", (0.045, 0.045, 0.82), 0.3, 0, 0.47, fr)
    f.box("dm_obt_top", (0.75, 0.4, 0.025), 0, 0, 0.89, t)
    if items:
        f.ball("dm_kidney", 0.1, -0.15, 0.02, 0.915, M_steel(), scale=(1.2, 0.55, 0.22))
        f.cyl("dm_obt_cup", 0.035, 0.08, 0.12, -0.08, 0.943, C("cup_pl", (0.85, 0.86, 0.9)), seg=10)
        f.box("dm_obt_menu", (0.15, 0.21, 0.004), 0.16, 0.08, 0.905, M_paper(), rot=(0, 0, 12))


def wheelchair(x, y, yaw=0.0):
    """Folding steel wheelchair: big rear wheels, casters, sling seat, footplates, push handles."""
    f = F(x, y, 0, yaw)
    tube = M_chrome()
    sling = C("sling", (0.08, 0.08, 0.1), rough=0.8)
    f.box("dm_wc_seat", (0.42, 0.42, 0.03), 0, 0, 0.5, sling)
    f.box("dm_wc_back", (0.42, 0.03, 0.42), 0, 0.22, 0.75, sling, rot=(-6, 0, 0))
    for s in (-1, 1):
        f.cyl("dm_wc_wheel", 0.3, 0.025, s * 0.26, 0.1, 0.3, C("wc_tyre", (0.06, 0.06, 0.06), rough=0.7), seg=14, rot=(0, 90, 0), caps=False)
        f.cyl("dm_wc_rim", 0.27, 0.01, s * 0.28, 0.1, 0.3, tube, seg=14, rot=(0, 90, 0), caps=False)
        f.cyl("dm_wc_hub", 0.03, 0.05, s * 0.26, 0.1, 0.3, tube, seg=6, rot=(0, 90, 0))
        f.box("dm_wc_side", (0.022, 0.5, 0.022), s * 0.22, 0.0, 0.5, tube)
        f.box("dm_wc_post", (0.022, 0.022, 0.5), s * 0.22, 0.22, 0.75, tube, rot=(-6, 0, 0))
        f.box("dm_wc_handle", (0.03, 0.12, 0.03), s * 0.22, 0.3, 1.0, M_black())
        f.box("dm_wc_arm", (0.05, 0.32, 0.03), s * 0.23, 0.02, 0.7, M_black())
        f.box("dm_wc_armpost", (0.02, 0.02, 0.2), s * 0.23, -0.12, 0.6, tube)
        f.box("dm_wc_front", (0.022, 0.022, 0.42), s * 0.2, -0.24, 0.3, tube, rot=(-20, 0, 0))
        f.cyl("dm_wc_caster", 0.055, 0.025, s * 0.2, -0.3, 0.055, mat("rubber", (0.08, 0.08, 0.08)), seg=8, rot=(0, 90, 0))
        f.box("dm_wc_foot", (0.14, 0.13, 0.015), s * 0.11, -0.36, 0.13, M_black())


def linen_trolley(x, y, yaw=0.0, colr=(0.2, 0.35, 0.6)):
    f = F(x, y, 0, yaw)
    tube = M_chrome()
    for dx in (-1, 1):
        for dy in (-1, 1):
            f.cyl("dm_lt_post", 0.012, 0.9, dx * 0.25, dy * 0.2, 0.5, tube, seg=6)
            f.cyl("dm_lt_caster", 0.035, 0.02, dx * 0.25, dy * 0.2, 0.035, mat("rubber", (0.08, 0.08, 0.08)), seg=8, rot=(0, 90, 0))
    for dy in (-1, 1):
        f.box("dm_lt_rail", (0.52, 0.02, 0.02), 0, dy * 0.2, 0.94, tube)
    for dx in (-1, 1):
        f.box("dm_lt_rail", (0.02, 0.42, 0.02), dx * 0.25, 0, 0.94, tube)
    bag = C(f"linenbag_{colr}", colr, rough=0.95)
    f.box("dm_lt_bag", (0.48, 0.38, 0.6), 0, 0, 0.62, bag)
    f.box("dm_lt_bag_top", (0.52, 0.42, 0.04), 0, 0, 0.93, bag)
    f.box("dm_lt_sheet", (0.3, 0.2, 0.08), 0.05, 0.02, 0.97, C("sheet_bed", (0.72, 0.75, 0.78)), rot=(0, 8, 20))


def gurney(x, y, yaw=0.0, load=None, top=0.8):
    """Patient trolley (head at local +Y). load: None / 'sheet' (folded) / 'body' (covered body, feet + toe tag)."""
    f = F(x, y, 0, yaw)
    fr = C("bedframe2", (0.6, 0.62, 0.64), rough=0.35, metal=0.6)
    f.box("dm_gur_base", (0.5, 1.6, 0.08), 0, 0, 0.3, fr)
    for dy in (-1, 1):
        f.box("dm_gur_col", (0.12, 0.12, top - 0.38), 0, dy * 0.55, 0.34 + (top - 0.38) / 2, fr)
        for dx in (-1, 1):
            f.cyl("dm_gur_caster", 0.06, 0.03, dx * 0.2, dy * 0.7, 0.07, mat("rubber", (0.08, 0.08, 0.08)), seg=10, rot=(0, 90, 0))
            f.box("dm_gur_fork", (0.03, 0.04, 0.2), dx * 0.2, dy * 0.7, 0.18, fr)
    f.box("dm_gur_deck", (0.62, 1.9, 0.04), 0, 0, top - 0.06, fr)
    f.box("dm_gur_mat", (0.6, 1.88, 0.08), 0, 0, top, C("vinyl_navy", (0.1, 0.15, 0.28), rough=0.35))
    for s in (-1, 1):
        f.box("dm_gur_rail", (0.02, 1.2, 0.02), s * 0.33, 0, top - 0.12, M_chrome())
    if load == "sheet":
        f.box("dm_gur_sheet", (0.5, 0.4, 0.06), 0, -0.6, top + 0.07, C("sheet_bed", (0.72, 0.75, 0.78)))
        f.box("dm_gur_pillow", (0.45, 0.28, 0.08), 0, 0.7, top + 0.08, C("pillow2", (0.78, 0.8, 0.84)))
    elif load == "body":
        sh = mat("sheet_morgue", tex="sheet_morgue.png", tile=0.7, rough=0.95)
        f.box("dm_body_torso", (0.46, 1.25, 0.2), 0, 0.15, top + 0.14, sh)
        f.box("dm_body_legs", (0.38, 0.5, 0.13), 0, -0.6, top + 0.1, sh)
        f.ball("dm_body_head", 0.13, 0, 0.82, top + 0.14, sh, scale=(1, 1.1, 0.85))
        f.box("dm_body_drape", (0.6, 1.7, 0.02), 0, 0.05, top + 0.02, sh)
        for s in (-1, 1):
            f.box("dm_body_hang", (0.015, 1.6, 0.2), s * 0.31, 0.05, top - 0.06, sh)
        skin = C("deadskin", (0.55, 0.52, 0.5), rough=0.7)
        for s in (-1, 1):
            f.box("dm_body_foot", (0.08, 0.1, 0.12), s * 0.08, -0.9, top + 0.1, skin, rot=(-15, 0, s * 8))
        f.front("dm_toe_tag", 0.05, 0.08, 0.08, -0.97, top + 0.04, C("tag", (0.82, 0.74, 0.5), rough=0.9))
        cable([f.p(0.08, -0.95, top + 0.12), f.p(0.08, -0.965, top + 0.08)], 0.0015, C("string", (0.8, 0.8, 0.75)), "dm_toe_string")


def fridge_drawer_body(cx, cz, wall_y, out=0.85):
    """Morgue: one body-fridge door on the drawer bank (cell cx, cz) swung open on its right hinge, the tray rolled
    out with a sheeted body feet first, and a buff toe tag on a string hanging off the big toe over the tray end
    (in front of the dark lower doors, facing the room)."""
    for ob in bpy.data.objects:
        if ob.name.split(".")[0] in ("drawer", "drawer_h", "drawer_tag", "dm_latch") and abs(ob.location.x - cx) < 0.3 \
                and abs(ob.location.z - cz) < 0.28:
            ob.hide_render = True
            ob.hide_viewport = True
    st = M_steel()
    yf = wall_y - 0.06                       # front face of the closed doors
    slab("dm_fridge_dark", cx - 0.28, cx + 0.28, yf - 0.005, yf + 0.03, cz - 0.28, cz + 0.28, C("fridge_dark", (0.015, 0.016, 0.018), rough=0.9))
    gasket = C("gasket", (0.18, 0.18, 0.19), rough=0.6)
    for s in (-1, 1):
        box("dm_gasket", (0.6, 0.02, 0.025), (cx, yf - 0.008, cz + s * 0.29), gasket)
        box("dm_gasket", (0.025, 0.02, 0.6), (cx + s * 0.29, yf - 0.008, cz), gasket)
    # door open ~100 degrees about its right-hand hinge, handle on its outer face
    th = math.radians(100)
    hx, hy = cx + 0.3, yf + 0.03
    rot = lambda dx, dy: (hx + dx * math.cos(th) - dy * math.sin(th), hy + dx * math.sin(th) + dy * math.cos(th))  # noqa: E731
    box("dm_fridge_door", (0.6, 0.06, 0.6), (*rot(-0.3, 0.0), cz), st, rot=(0, 0, 100))
    box("dm_fridge_door_in", (0.52, 0.006, 0.52), (*rot(-0.3, 0.033), cz), gasket, rot=(0, 0, 100))
    box("dm_fridge_door_h", (0.2, 0.04, 0.03), (*rot(-0.5, -0.045), cz + 0.2), M_chrome(), rot=(0, 0, 100))
    # tray on telescopic rails, running back into the fridge
    y0 = yf - out                             # tray front edge
    zt = cz - 0.24                            # tray top
    slab("dm_btray", cx - 0.27, cx + 0.27, y0, yf + 0.3, zt - 0.025, zt, st)
    slab("dm_btray_lip", cx - 0.28, cx + 0.28, y0 - 0.025, y0, zt - 0.055, zt + 0.015, st)
    for s in (-1, 1):
        slab("dm_btray_rail", cx + s * 0.28 - 0.012, cx + s * 0.28 + 0.012, y0 + 0.05, yf + 0.3, zt - 0.065, zt - 0.025, M_chrome())
    # sheeted body: shins and knees out on the tray, hips and torso back in the dark; bare feet, toes up and splayed
    sh = mat("sheet_morgue", tex="sheet_morgue.png", tile=0.7, rough=0.95)
    yfeet = y0 + 0.1
    box("dm_dbody_legs", (0.38, out + 0.2, 0.13), (cx, yfeet + 0.06 + (out + 0.2) / 2, zt + 0.065), sh)
    box("dm_dbody_knees", (0.36, 0.3, 0.06), (cx, yfeet + 0.45, zt + 0.15), sh)
    box("dm_dbody_hips", (0.5, 0.5, 0.2), (cx, yf + 0.05, zt + 0.1), sh)
    for s in (-1, 1):
        box("dm_dbody_drape", (0.015, out + 0.1, 0.12), (cx + s * 0.272, yfeet + (out + 0.1) / 2, zt - 0.03), sh)
    box("dm_dbody_hem", (0.4, 0.03, 0.11), (cx, yfeet + 0.06, zt + 0.06), sh)
    skin = C("deadskin_wax", (0.62, 0.53, 0.44), rough=0.6)
    for s in (-1, 1):
        box("dm_dbody_foot", (0.085, 0.075, 0.14), (cx + s * 0.075, yfeet, zt + 0.075), skin, rot=(15, s * 14, 0))
        box("dm_dbody_toes", (0.07, 0.05, 0.03), (cx + s * 0.085, yfeet - 0.03, zt + 0.15), skin, rot=(15, s * 14, 0))
    # toe tag: string from the right big toe over the tray end, tag dangling in front of the lip
    tx, ty, tz = cx + 0.09, y0 - 0.04, zt - 0.085
    cable([(cx + 0.09, yfeet - 0.05, zt + 0.15), (cx + 0.09, y0 - 0.03, zt + 0.02), (tx, ty, tz + 0.055)], 0.0018,
          C("string", (0.8, 0.8, 0.75)), "dm_toe_string")
    quad("dm_toe_tag", 0.08, 0.125, (tx, ty, tz), M_tex("toe_tag.png", rough=0.85), rot=(90, 0, 6))


def gel_dispenser(R, wall, u, z=1.2, sign=True):
    fr = R.wall(wall, u, z)
    fr.box("dm_gel", (0.11, 0.09, 0.22), 0, -0.045, 0, M_white())
    fr.box("dm_gel_window", (0.05, 0.004, 0.08), 0, -0.092, 0.03, C("gel", (0.7, 0.8, 0.9), rough=0.2))
    fr.box("dm_gel_push", (0.08, 0.03, 0.03), 0, -0.1, -0.08, C("btn_grey", (0.35, 0.35, 0.36)))
    if sign:
        fr.front("dm_gel_sign", 0.16, 0.16, 0, -0.004, 0.25, M_tex("sign_handgel.png"))


def sharps_bin(R, wall, u, z=1.1):
    fr = R.wall(wall, u, z)
    fr.box("dm_sharps_bracket", (0.22, 0.03, 0.08), 0, -0.015, -0.1, M_grey())
    fr.box("dm_sharps", (0.2, 0.15, 0.24), 0, -0.1, 0, C("yellow_pl", (0.85, 0.65, 0.05), rough=0.45))
    fr.box("dm_sharps_lid", (0.21, 0.16, 0.05), 0, -0.1, 0.14, C("red_pl", (0.6, 0.06, 0.05), rough=0.4))


def clinical_bin(x, y, yaw=0.0):
    f = F(x, y, 0, yaw)
    y_ = C("yellow_bin", (0.72, 0.55, 0.06), rough=0.5)
    f.box("dm_cbin", (0.34, 0.3, 0.55), 0, 0, 0.275, y_)
    f.box("dm_cbin_lid", (0.36, 0.32, 0.04), 0, 0, 0.57, y_, rot=(-4, 0, 0))
    f.box("dm_cbin_pedal", (0.12, 0.06, 0.02), 0, -0.17, 0.03, M_black())
    f.front("dm_cbin_label", 0.2, 0.1, 0, -0.151, 0.35, M_tex("label_waste.png"))


def extinguisher(R, wall, u, sign=True):
    fr = R.wall(wall, u, 0)
    red = C("ext_red", (0.6, 0.04, 0.03), rough=0.35)
    fr.box("dm_ext_bracket", (0.12, 0.03, 0.1), 0, -0.015, 0.8, M_grey())
    fr.cyl("dm_ext", 0.08, 0.5, 0, -0.1, 0.55, red, seg=10)
    fr.ball("dm_ext_dome", 0.08, 0, -0.1, 0.8, red, scale=(1, 1, 0.5))
    fr.box("dm_ext_valve", (0.05, 0.05, 0.07), 0, -0.1, 0.87, M_black())
    fr.box("dm_ext_lever", (0.14, 0.03, 0.015), 0.03, -0.1, 0.91, M_black(), rot=(0, -10, 0))
    fr.front("dm_ext_label", 0.1, 0.16, 0, -0.181, 0.55, M_paper())
    cable([fr.p(0.03, -0.12, 0.86), fr.p(0.1, -0.15, 0.75), fr.p(0.07, -0.18, 0.45), fr.p(0.04, -0.18, 0.4)], 0.008, M_black(),
          "dm_ext_hose")
    if sign:
        fr.front("dm_ext_sign", 0.18, 0.24, 0, -0.004, 1.35, M_tex("sign_extinguisher.png"))


def call_point(R, wall, u, z=1.4):
    fr = R.wall(wall, u, z)
    fr.box("dm_callpoint", (0.09, 0.05, 0.09), 0, -0.025, 0, C("red_pl", (0.6, 0.06, 0.05), rough=0.4))
    fr.front("dm_callpoint_face", 0.07, 0.07, 0, -0.0505, 0, M_tex("sign_callpoint.png", rough=0.3))


def wet_floor(x, y, yaw=0.0):
    f = F(x, y, 0, yaw)
    m = M_tex("sign_wetfloor.png", rough=0.4)
    yel = C("yellow_pl", (0.85, 0.65, 0.05), rough=0.45)
    for s in (-1, 1):
        f.box("dm_wet_board", (0.3, 0.015, 0.62), 0, s * 0.07, 0.31, yel, rot=(s * 12, 0, 0))
        quad("dm_wet_face", 0.28, 0.42, f.p(0, s * 0.0685, 0.361), m, rot=(78, 0, f.yaw + (0 if s < 0 else 180)))
    f.box("dm_wet_top", (0.3, 0.06, 0.03), 0, 0, 0.62, yel)


def hanging_sign(x, y, z, tex, w=1.0, h=0.2, ceiling=2.7, yaw=0.0):
    f = F(x, y, 0, yaw)
    m = M_tex(tex, rough=0.6)
    f.box("dm_hsign", (w, 0.03, h), 0, 0, z, C("signbody", (0.2, 0.3, 0.5), rough=0.5))
    f.front("dm_hsign_f", w - 0.02, h - 0.02, 0, -0.0155, z, m)
    q = quad("dm_hsign_b", w - 0.02, h - 0.02, f.p(0, 0.0155, z), m, rot=(90, 0, yaw + 180))
    for s in (-1, 1):
        cable([f.p(s * (w / 2 - 0.08), 0, z + h / 2), f.p(s * (w / 2 - 0.08), 0, ceiling)], 0.003, M_grey(), "dm_hsign_rod")
    return q


def payphone(R, wall, u, z=1.45):
    """Mid-90s coin payphone (made-up, no brand): blue backboard under a sloping canopy with a handset + PHONE fascia on
    its front and both ends, a steel body with a keypad face, coin slot plate and coin-return flap, a black handset
    hanging in its side cradle on a looped armoured cord, and a directory shelf. The handset and cord sit on local +x,
    the end the corridor cameras see side-on. z = centre of the phone body (shelf stays clear of the handrail)."""
    fr = R.wall(wall, u, 0)
    blue = C("pp_blue", (0.06, 0.17, 0.5), rough=0.4)
    body = C("pp_body", (0.6, 0.61, 0.64), rough=0.35, metal=0.35)
    blk = C("pp_black", (0.025, 0.025, 0.03), rough=0.3)
    band = M_tex("sign_phone.png", rough=0.5)
    # backboard + sloping canopy; the sign fascia hangs under its front edge and along both ends
    ztop = z + 0.5
    fr.box("dm_pp_board", (0.52, 0.02, 0.95), 0, -0.01, z + 0.025, blue)
    fr.box("dm_pp_canopy", (0.56, 0.34, 0.035), 0, -0.17, ztop, blue, rot=(6, 0, 0))
    zf = ztop - 0.07
    fr.box("dm_pp_fascia", (0.56, 0.015, 0.1), 0, -0.345, zf, blue)
    fr.front("dm_pp_fascia_sign", 0.5, 0.085, 0, -0.3535, zf, band)
    for s in (-1, 1):
        fr.box("dm_pp_fascia_end", (0.015, 0.34, 0.1), s * 0.2725, -0.17, zf, blue)
        quad("dm_pp_fascia_end_sign", 0.32, 0.085, fr.p(s * 0.2805, -0.17, zf), band, rot=(90, 0, fr.yaw + s * 90))
    # phone body: blue cap, face texture, coin slot plate, coin-return flap
    fr.box("dm_pp_body", (0.22, 0.15, 0.46), 0, -0.095, z, body)
    fr.box("dm_pp_cap", (0.23, 0.17, 0.035), 0, -0.1, z + 0.245, blue)
    fr.front("dm_pp_face", 0.2, 0.42, 0, -0.1705, z - 0.01, M_tex("payphone_face.png", rough=0.35))
    fr.box("dm_pp_coinplate", (0.045, 0.014, 0.08), 0.0625, -0.177, z + 0.039, M_chrome())
    fr.front("dm_pp_coinslot", 0.007, 0.055, 0.0625, -0.1845, z + 0.039, blk)
    fr.box("dm_pp_return", (0.085, 0.03, 0.05), 0, -0.185, z - 0.174, M_chrome(), rot=(-20, 0, 0))
    # side cradle + hanging handset (grip with earpiece and mouthpiece cups sticking out from the wall)
    fr.box("dm_pp_cradle", (0.035, 0.07, 0.12), 0.1275, -0.11, z + 0.1, blk)
    hx, hy = 0.165, -0.115
    fr.box("dm_pp_grip", (0.04, 0.035, 0.2), hx, hy, z, blk)
    for nm, dz in (("ear", 0.1), ("mouth", -0.1)):
        fr.cyl(f"dm_pp_{nm}", 0.033, 0.05, hx, hy - 0.035, z + dz, blk, seg=10, rot=(90, 0, 0))
    cable(sag(fr.p(hx, hy, z - 0.12), fr.p(0.07, -0.09, z - 0.235), 0.15, 10), 0.0065, M_chrome(), "dm_pp_cord")
    # directory shelf on two brackets, a dog-eared directory chained to it
    zs = z - 0.43
    fr.box("dm_pp_shelf", (0.5, 0.26, 0.025), 0, -0.13, zs, blue)
    for s in (-1, 1):
        fr.box("dm_pp_shelf_br", (0.02, 0.2, 0.05), s * 0.22, -0.1, zs - 0.0375, blue)
    fr.box("dm_pp_book", (0.21, 0.27, 0.055), -0.1, -0.14, zs + 0.04, C("pp_book", (0.72, 0.7, 0.62), rough=0.8), rot=(0, 0, 6))
    fr.box("dm_pp_book_spine", (0.014, 0.27, 0.057), -0.205, -0.13, zs + 0.04, C("pp_spine", (0.55, 0.1, 0.08), rough=0.6),
           rot=(0, 0, 6))
    cable(sag(fr.p(-0.2, -0.02, zs + 0.015), fr.p(-0.2, -0.12, zs + 0.06), 0.03, 6), 0.003, M_chrome(), "dm_pp_chain")


def corkboard(R, wall, u, z, w=0.9, h=0.6, tex="corkboard.png"):
    fr = R.wall(wall, u, z)
    fr.box("dm_cork_frame", (w + 0.04, 0.02, h + 0.04), 0, -0.01, 0, M_wood())
    fr.front("dm_cork", w, h, 0, -0.0205, 0, M_tex(tex, rough=0.95))
    return fr


def water_cooler(x, y, yaw=0.0):
    f = F(x, y, 0, yaw)
    body = C("cooler_body", (0.82, 0.82, 0.8), rough=0.45)
    f.box("dm_cool_body", (0.32, 0.32, 0.95), 0, 0, 0.475, body)
    f.box("dm_cool_recess", (0.2, 0.02, 0.2), 0, -0.155, 0.8, C("dark", (0.15, 0.1, 0.06)))
    f.box("dm_cool_tap_r", (0.03, 0.04, 0.04), -0.05, -0.17, 0.86, C("red_pl", (0.6, 0.06, 0.05)))
    f.box("dm_cool_tap_b", (0.03, 0.04, 0.04), 0.05, -0.17, 0.86, C("blue_pl", (0.12, 0.25, 0.55), rough=0.4))
    f.box("dm_cool_tray", (0.18, 0.08, 0.02), 0, -0.19, 0.71, M_grey())
    f.cyl("dm_cool_bottle", 0.13, 0.42, 0, 0, 1.18, C("btl", (0.5, 0.7, 0.95), rough=0.1, alpha=0.6), seg=12)
    f.cyl("dm_cool_neck", 0.05, 0.06, 0, 0, 0.98, C("btl", (0.5, 0.7, 0.95)), seg=8)
    f.cyl("dm_cool_cups", 0.04, 0.3, 0.2, 0, 0.75, M_white(), seg=8)


# ------------------------------------------------------------------ office
def crt_monitor(x, y, z, yaw=0.0, screen="crt_desktop.png", glow=2.0, existing=True):
    """Beige 15" CRT with a tapered back on a tilt base; existing=True dresses the old cube (only the back, base,
    bezel and screen are added)."""
    f = F(x, y, z, yaw)
    b = M_beige()
    if not existing:
        f.box("dm_crt", (0.42, 0.36, 0.38), 0, 0, 0.21, b)
    f.box("dm_crt_back", (0.32, 0.1, 0.26), 0, 0.25, 0.2, b)
    f.box("dm_crt_base", (0.26, 0.24, 0.03), 0, 0.02, 0.015, b)
    em = mat(f"dmt_{screen}", tex=screen, uv_fixed=True, rough=0.15, tex_emit=True, emit_strength=glow)
    f.front("dm_crt_scr", 0.31, 0.235, 0, -0.2135 if existing else -0.181, 0.23, em)
    f.ball("dm_crt_led", 0.006, 0.16, -0.214 if existing else -0.182, 0.06, C("led_green", (0.1, 1, 0.2), emit=(0.1, 1, 0.2), emit_strength=6.0))
    note = C("postit", (0.95, 0.9, 0.35), rough=0.9)
    f.front("dm_postit", 0.06, 0.06, 0.18, -0.215 if existing else -0.183, 0.38, note)
    q = f.front("dm_postit", 0.06, 0.06, -0.19, -0.215 if existing else -0.183, 0.1, note)
    q.rotation_euler.y = math.radians(8)
    return f


def bulge_quad(name, w, h, bulge, loc, m, rot, u0=0.0, u1=1.0, nx=6, ny=5):
    """quad() with a CRT-glass bulge toward its face (local +z), UVs u0..u1 across."""
    import bmesh
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    vs = [[bm.verts.new(((i / nx - 0.5) * w, (j / ny - 0.5) * h, bulge * (1 - (2 * i / nx - 1) ** 2) * (1 - (2 * j / ny - 1) ** 2)))
           for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uv].uv = (u0 + (u1 - u0) * a / nx, b / ny)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    me.materials.append(m)
    return ob


def tv_picture(tex, cut, emit, name="dm_tv_picture"):
    """Emissive screen material showing the left half of a two-cell texture, cutting to the right half at frame `cut`."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = _TL.image(tex)
    tn.interpolation = "Closest"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = emit
    bsdf.inputs["Roughness"].default_value = 0.12
    loc = mp.inputs["Location"]
    for f, x in ((0, 0.0), (cut, 0.5)):
        loc.default_value = (x, 0.0, 0.0)
        loc.keyframe_insert("default_value", frame=f)
    for fc in _TL._fcurves(nt.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    return m


def wall_tv(fr, z, size=0.42, tex="tv_news.png", cut=100, emit=1.5, glow=9.0):
    """Wall-shelf 14" CRT: charcoal case with a tapered back, black bezel, a light tube-mask lip, slightly bulged glass
    playing a made-up daytime news picture that cuts to the weather (tv_news.png), buttons and a green power LED, on a
    shelf + arm into the wall. fr = frame at the TV centre (local -y = screen side). The glow light faces the room."""
    case = C("tvcase2", (0.13, 0.13, 0.14), rough=0.45)
    bez = C("tvbezel", (0.035, 0.035, 0.04), rough=0.35)
    W, H, D = size, size * 0.8, size * 0.62
    fr.box("dm_tv_case", (W, D, H), 0, 0, z, case)
    fr.box("dm_tv_back", (W * 0.7, size * 0.38, H * 0.72), 0, D / 2 + size * 0.17, z + 0.01, case)
    yb = -D / 2 - 0.012
    fr.box("dm_tv_bezel", (W + 0.01, 0.024, H + 0.01), 0, yb, z, bez)
    sw, sh = W * 0.74, W * 0.555
    zc = z + H * 0.07
    lip = C("tvlip", (0.2, 0.2, 0.21), rough=0.4)
    for s in (-1, 1):
        fr.box("dm_tv_lip", (sw + 0.03, 0.01, 0.015), 0, yb - 0.015, zc + s * (sh / 2 + 0.0075), lip)
        fr.box("dm_tv_lip", (0.015, 0.01, sh), s * (sw / 2 + 0.0075), yb - 0.015, zc, lip)
    m = tv_picture(tex, cut, emit)
    bulge_quad("dm_tv_screen", sw, sh, 0.018, fr.p(0, yb - 0.013, zc), m, (90, 0, fr.yaw), 0.0, 0.5)
    zb = z - H / 2 + 0.03
    for k in range(4):
        fr.box("dm_tv_btn", (0.018, 0.008, 0.01), -0.06 + k * 0.026, yb - 0.014, zb, lip)
    fr.ball("dm_tv_led", 0.005, sw / 2 - 0.02, yb - 0.013, zb, C("led_green", (0.1, 1, 0.2), emit=(0.1, 1, 0.2), emit_strength=6.0))
    fr.box("dm_tv_shelf", (W + 0.04, D + 0.06, 0.02), 0, 0.02, z - H / 2 - 0.01, M_black())
    fr.box("dm_tv_arm", (0.05, 0.42, 0.04), 0, D / 2 + 0.14, z - H / 2 - 0.04, M_grey())
    lo = light("tv_glow", "AREA", fr.p(0, yb - 0.25, zc), (0.7, 0.78, 1.0), glow, size=0.35, rot=(-90, 0, fr.yaw), shadow=False)
    FLICKER.append((lo, m, glow * _TL.LIGHT_SCALE, "tv", 0.25, 5))
    return lo


def pc_tower(x, y, yaw=0.0):
    f = F(x, y, 0, yaw)
    f.box("dm_tower", (0.19, 0.45, 0.42), 0, 0, 0.21, M_beige())
    f.front("dm_tower_front", 0.18, 0.09, 0, -0.226, 0.33, M_tex("pc_front.png", rough=0.5))


def keyboard_top(x, y, z, yaw=0.0):
    f = F(x, y, z, yaw)
    f.up("dm_keys", 0.43, 0.14, 0, 0, 0.0005, M_tex("keyboard.png", rough=0.6))


def mouse_pad(x, y, z, yaw=0.0):
    f = F(x, y, z, yaw)
    f.box("dm_mousepad", (0.22, 0.18, 0.004), 0, 0, 0.002, C("mousepad", (0.15, 0.2, 0.45), rough=0.9))
    f.ball("dm_mouse", 0.03, 0.02, 0, 0.018, M_beige(), scale=(0.9, 1.6, 0.6))
    cable(sag(f.p(0.02, 0.05, 0.02), f.p(0.0, 0.3, 0.01), 0.0, 4), 0.002, M_beige(), "dm_mouse_cord")


def desk_lamp(x, y, z, yaw=0.0, energy=0.0, name="dm_dlamp"):
    f = F(x, y, z, yaw)
    m = C("dlamp", (0.15, 0.15, 0.16), rough=0.4)
    f.cyl(name + "_base", 0.07, 0.025, 0, 0, 0.0125, m, seg=10)
    f.box(name + "_arm1", (0.02, 0.02, 0.35), 0, 0.02, 0.18, m, rot=(-25, 0, 0))
    f.box(name + "_arm2", (0.02, 0.02, 0.3), 0, -0.1, 0.4, m, rot=(55, 0, 0))
    f.cyl(name + "_head", 0.07, 0.12, 0, -0.22, 0.42, m, seg=10, r2=0.04, rot=(-35, 0, 0))
    if energy > 0:
        em = C("dlamp_bulb", (1, 1, 1), emit=(1.0, 0.85, 0.6), emit_strength=4.0)
        f.ball(name + "_bulb", 0.03, 0, -0.25, 0.38, em)
        return light(name, "SPOT", f.p(0, -0.25, 0.37), (1.0, 0.82, 0.6), energy, size=0.04, spot=100)
    return None


def in_tray(x, y, z, yaw=0.0):
    f = F(x, y, z, yaw)
    m = C("tray_grey", (0.25, 0.26, 0.28), rough=0.5)
    for k in range(2):
        f.box("dm_tray", (0.27, 0.35, 0.012), 0, 0, 0.006 + k * 0.07, m)
        f.box("dm_tray_lip", (0.27, 0.012, 0.05), 0, -0.17, 0.03 + k * 0.07, m)
        f.box("dm_tray_paper", (0.21, 0.29, 0.02), 0.01, 0.01, 0.02 + k * 0.07, M_paper(), rot=(0, 0, 4 - k * 7))


def binder_row(x, y, z, n=6, yaw=0.0):
    f = F(x, y, z, yaw)
    cols = [(0.12, 0.2, 0.45), (0.55, 0.1, 0.1), (0.1, 0.35, 0.18), (0.13, 0.13, 0.14), (0.7, 0.58, 0.1), (0.35, 0.15, 0.4)]
    w = 0.065
    for k in range(n):
        c = cols[k % len(cols)]
        f.box("dm_binder", (w - 0.004, 0.28, 0.31), -n * w / 2 + w * (k + 0.5), 0, 0.155, C(f"binder_{c}", c, rough=0.45))
    uvquad("dm_binder_spines", n * w, 0.31, f.p(0, -0.141, 0.155), M_tex("binders.png", rough=0.5), (90, 0, yaw), 0, n / 8.0)


def coat_stand(x, y):
    cyl("dm_coatstand", 0.015, 1.75, (x, y, 0.875), M_wood(), seg=6)
    cyl("dm_coatstand_base", 0.2, 0.03, (x, y, 0.015), M_wood(), seg=8)
    box("dm_coat", (0.42, 0.18, 0.85), (x, y - 0.05, 1.2), C("coat_mac", (0.42, 0.36, 0.25), rough=0.9))
    box("dm_coat_collar", (0.3, 0.2, 0.08), (x, y - 0.05, 1.63), C("coat_mac", (0.42, 0.36, 0.25)))
    ball("dm_scarf", 0.07, (x + 0.12, y - 0.1, 1.55), C("scarf", (0.5, 0.1, 0.12), rough=0.95), scale=(0.6, 0.6, 1.8))


# ------------------------------------------------------------------ homes
def vcr(x, y, z, yaw=0.0, blink_clock=True):
    f = F(x, y, z, yaw)
    f.box("dm_vcr", (0.42, 0.3, 0.085), 0, 0, 0.0425, C("vcr", (0.09, 0.09, 0.1), rough=0.4))
    led = mat("dmt_vcr_led.png", tex="vcr_led.png", uv_fixed=True, rough=0.2, tex_emit=True, emit_strength=2.5)
    f.front("dm_vcr_led", 0.14, 0.035, 0.1, -0.151, 0.05, led)
    f.box("dm_vcr_slot", (0.2, 0.004, 0.02), -0.08, -0.151, 0.055, M_black())
    if blink_clock:
        blink(led, period=40, duty=0.5)


def vhs_stack(x, y, z, n=3, yaw=0.0, seed=0):
    r = random.Random(seed)
    lab = M_tex("vhs_label.png", rough=0.7)
    for k in range(n):
        f = F(x, y, z + k * 0.026, yaw + r.uniform(-8, 8))
        f.box("dm_vhs", (0.19, 0.105, 0.025), 0, 0, 0.0125, M_black())
        f.front("dm_vhs_label", 0.17, 0.018, 0, -0.0535, 0.0125, lab)


def frame_standing(x, y, z, tex, yaw=0.0, w=0.13, h=0.18):
    f = F(x, y, z, yaw)
    f.box("dm_sframe", (w + 0.03, 0.015, h + 0.03), 0, 0, (h + 0.03) / 2, C("frame_gilt", (0.55, 0.42, 0.2), rough=0.35, metal=0.6),
          rot=(-10, 0, 0))
    q = f.front("dm_sframe_pic", w, h, 0, -0.0105, (h + 0.03) / 2, M_tex(tex, rough=0.4))
    q.rotation_euler.x = math.radians(80)
    f.box("dm_sframe_leg", (0.02, 0.08, 0.12), 0, 0.05, 0.06, C("frame_gilt", (0.55, 0.42, 0.2)), rot=(30, 0, 0))


def net_curtain(R, wall, u, zc, w, h, d=0.07):
    fr = R.wall(wall, u, zc)
    fr.front("dm_net", w, h, 0, -d, 0, M_tex("net_curtain.png", rough=0.95, alpha=True))
    fr.cyl("dm_net_wire", 0.004, w, 0, -d, h / 2, M_white(), seg=4, rot=(0, 90, 0))


def sill(R, wall, u, z, w, depth=0.16):
    fr = R.wall(wall, u, z)
    fr.box("dm_sill", (w + 0.15, depth, 0.03), 0, -depth / 2 + 0.01, 0, C("sill", (0.85, 0.84, 0.8), rough=0.4))
    return fr


def chair_wood(x, y, yaw=0.0, clothes=None):
    f = F(x, y, 0, yaw)
    w = M_wood()
    f.box("dm_chair_seat", (0.42, 0.4, 0.035), 0, 0, 0.45, w)
    for dx in (-1, 1):
        for dy in (-1, 1):
            f.box("dm_chair_leg", (0.03, 0.03, 0.45), dx * 0.18, dy * 0.17, 0.225, w)
        f.box("dm_chair_post", (0.03, 0.03, 0.48), dx * 0.18, 0.18, 0.7, w)
    f.box("dm_chair_rail", (0.38, 0.025, 0.08), 0, 0.18, 0.88, w)
    f.box("dm_chair_rail", (0.38, 0.025, 0.05), 0, 0.18, 0.68, w)
    if clothes:
        c1 = C(f"cloth_{clothes[0]}", clothes[0], rough=1.0)
        f.box("dm_cloth_back", (0.46, 0.06, 0.42), 0, 0.2, 0.72, c1, rot=(4, 0, 0))
        f.box("dm_cloth_over", (0.44, 0.2, 0.04), 0, 0.12, 0.92, c1)
        f.box("dm_cloth_front", (0.42, 0.04, 0.3), 0.02, 0.05, 0.75, c1, rot=(-25, 0, 0))
        if len(clothes) > 1:
            f.box("dm_cloth_seat", (0.36, 0.3, 0.06), 0.02, -0.02, 0.5, C(f"cloth_{clothes[1]}", clothes[1], rough=1.0), rot=(0, 0, 12))


def laundry_pile(x, y, seed=0):
    r = random.Random(seed)
    cols = [(0.6, 0.6, 0.62), (0.2, 0.25, 0.45), (0.65, 0.3, 0.3), (0.85, 0.85, 0.8)]
    for k in range(5):
        c = cols[k % 4]
        ball("dm_laundry", 0.16, (x + r.uniform(-0.15, 0.15), y + r.uniform(-0.12, 0.12), 0.04 + k * 0.02),
             C(f"cloth_{c}", c, rough=1.0), scale=(r.uniform(1.0, 1.6), r.uniform(0.8, 1.3), 0.3))


def wardrobe(x0, x1, y0, y1, h=1.95):
    m = M_wood()
    slab("dm_wardrobe", x0, x1, y0, y1, 0, h, m)
    cx = (x0 + x1) / 2
    box("dm_ward_line", (0.006, 0.006, h - 0.15), (cx, y0 - 0.003, h / 2 + 0.05), C("dark", (0.15, 0.1, 0.06)))
    for s in (-1, 1):
        box("dm_ward_knob", (0.02, 0.03, 0.08), (cx + s * 0.05, y0 - 0.015, 1.05), C("brass", (0.7, 0.55, 0.3), rough=0.3, metal=0.8))
    box("dm_ward_top", (x1 - x0 + 0.04, y1 - y0 + 0.04, 0.04), (cx, (y0 + y1) / 2, h + 0.02), m)
    box("dm_suitcase", (x1 - x0 - 0.1, 0.4, 0.18), (cx, (y0 + y1) / 2, h + 0.13), C("suitcase", (0.3, 0.22, 0.15), rough=0.6))


def desk_fan(x, y, z, yaw=0.0):
    f = F(x, y, z, yaw)
    m = C("fan", (0.82, 0.8, 0.74), rough=0.45)
    f.cyl("dm_fan_base", 0.09, 0.03, 0, 0, 0.015, m, seg=10)
    f.box("dm_fan_stem", (0.03, 0.03, 0.2), 0, 0, 0.13, m)
    f.box("dm_fan_motor", (0.08, 0.1, 0.08), 0, 0.03, 0.25, m)
    f.cyl("dm_fan_cage", 0.13, 0.05, 0, -0.04, 0.27, C("fancage", (0.7, 0.7, 0.68), rough=0.4, metal=0.5, alpha=0.35), seg=12,
          rot=(90, 0, 0))


def bowl_flannel(x, y, z):
    cyl("dm_bowl", 0.11, 0.07, (x, y, z + 0.035), C("bowl_white", (0.86, 0.86, 0.84), rough=0.3), seg=10, r2=0.08)
    cyl("dm_bowl_water", 0.095, 0.004, (x, y, z + 0.06), C("water", (0.6, 0.75, 0.8), rough=0.05, alpha=0.45), seg=10)
    box("dm_flannel", (0.16, 0.12, 0.02), (x + 0.06, y - 0.04, z + 0.075), C("flannel", (0.55, 0.7, 0.85), rough=1.0), rot=(0, 20, 30))


def alarm_clock(x, y, z, yaw=0.0, tex="led_clock.png", size=1.0, emit=3.0):
    """LED alarm clock; size scales it, emit = digit glow (the NIGHTSHOT tape needs it brighter to read)."""
    f = F(x, y, z, yaw)
    s = size
    f.box("dm_alarm", (0.16 * s, 0.08 * s, 0.07 * s), 0, 0, 0.035 * s, C("alarm", (0.08, 0.07, 0.07), rough=0.4))
    led = mat(f"dmt_{tex}" + ("" if emit == 3.0 else f"_{emit}"), tex=tex, uv_fixed=True, rough=0.2, tex_emit=True,
              emit_strength=emit)
    q = f.front("dm_alarm_led", 0.13 * s, 0.05 * s, 0, -0.041 * s, 0.037 * s, led)
    light("dm_alarm_glow", "POINT", f.p(0, -0.1 * s, 0.05 * s), (1.0, 0.15, 0.08), 0.4 * (emit / 3.0) ** 0.5, size=0.05,
          shadow=False)
    return q


def kettle(x, y, z, yaw=0.0):
    f = F(x, y, z, yaw)
    m = C("kettle", (0.85, 0.84, 0.8), rough=0.35)
    f.cyl("dm_kettle_base", 0.09, 0.02, 0, 0, 0.01, M_black(), seg=10)
    f.cyl("dm_kettle", 0.085, 0.2, 0, 0, 0.12, m, seg=10, r2=0.065)
    f.box("dm_kettle_handle", (0.03, 0.12, 0.16), 0, 0.09, 0.15, m)
    f.box("dm_kettle_spout", (0.04, 0.07, 0.04), 0, -0.1, 0.17, m, rot=(-30, 0, 0))
    f.cyl("dm_kettle_lid", 0.05, 0.015, 0, -0.01, 0.225, m, seg=8)


def toaster(x, y, z, yaw=0.0):
    f = F(x, y, z, yaw)
    f.box("dm_toaster", (0.28, 0.17, 0.19), 0, 0, 0.095, M_chrome())
    for s in (-1, 1):
        f.box("dm_toaster_slot", (0.2, 0.025, 0.004), 0, s * 0.035, 0.1905, M_black())
    f.box("dm_toaster_lever", (0.03, 0.04, 0.02), 0.15, 0, 0.11, M_black())
    f.box("dm_toaster_foot", (0.26, 0.15, 0.015), 0, 0, 0.0075, M_black())


def dish_rack(x, y, z, yaw=0.0):
    f = F(x, y, z, yaw)
    w = C("rack_wire", (0.75, 0.75, 0.75), rough=0.4, metal=0.6)
    f.box("dm_rack_tray", (0.36, 0.28, 0.02), 0, 0, 0.01, C("rack_tray", (0.6, 0.75, 0.7), rough=0.4))
    for s in (-1, 1):
        f.box("dm_rack_side", (0.36, 0.01, 0.1), 0, s * 0.13, 0.07, w)
    plate = C("plate", (0.86, 0.86, 0.82), rough=0.3)
    for k in range(4):
        f.cyl("dm_plate", 0.1, 0.012, -0.12 + k * 0.05, 0.02, 0.11, plate, seg=12, rot=(0, 90 - 8, 0))
    f.cyl("dm_rack_mug", 0.04, 0.095, 0.12, -0.06, 0.05, C("mug_blue", (0.2, 0.3, 0.6), rough=0.35), seg=10, rot=(180, 0, 0))


def fruit_bowl(x, y, z):
    cyl("dm_fbowl", 0.13, 0.07, (x, y, z + 0.035), C("bowl_glass", (0.7, 0.8, 0.75), rough=0.1, alpha=0.6), seg=10, r2=0.09)
    for k, (dx, dy, c, r) in enumerate([(-0.04, 0.02, (0.6, 0.1, 0.05), 0.04), (0.04, 0.0, (0.75, 0.55, 0.1), 0.04),
                                         (0.0, -0.04, (0.3, 0.55, 0.15), 0.038), (0.02, 0.04, (0.9, 0.5, 0.1), 0.04)]):
        ball("dm_fruit", r, (x + dx, y + dy, z + 0.08), C(f"fruit_{c}", c, rough=0.35))
    ball("dm_banana", 0.04, (x, y, z + 0.11), C("banana", (0.85, 0.7, 0.15), rough=0.5), scale=(2.6, 0.7, 0.6))


def _hosp_shell(R, walls, seed=0, skirt=(0.22, 0.27, 0.24)):
    skirting(R, walls, C(f"cove_{skirt}", skirt, rough=0.4), h=0.1)
    for k, wl in enumerate(walls):
        a, b = R.span(wl)
        grime(R, wl, a, b, h=0.4, seed=seed + k)


def dress_ward(o, a, R):
    """a = anchors (bed, bed_top). Works for the plain ward and, with o['iso'], under the isolation tent."""
    tod = o.get("tod", "day")
    iso = o.get("iso", False)
    night = tod == "night"
    bx, by = a["bed"]
    yaw = o.get("bed_yaw", 0)
    top = a["bed_top"]
    _hosp_shell(R, ["back", "left", "right"], seed=3)
    # bedhead services on the back wall
    if yaw == 90:
        head_x, x0, x1 = bx - 0.75, bx - 1.35, bx + 0.6
    else:
        head_x, x0, x1 = bx, bx - 1.05, bx + 0.72
    call, rl = bedhead(x0, x1, R.y1, 1.42, head_x=head_x, night=night, nbm=o.get("ecg") == "fast")
    pil = (bx - 0.95 + 0.25, by) if yaw == 90 else (bx + 0.3, by + 0.75)
    cable(sag(call, (pil[0], pil[1] + (0.0 if yaw == 90 else 0.1), top + 0.12), 0.25, 8), 0.004, C("cord_grey", (0.6, 0.6, 0.58)),
          "dm_callcord")
    box("dm_callpendant", (0.04, 0.09, 0.025), (pil[0] + 0.05, pil[1] - 0.05, top + 0.13), C("callunit", (0.9, 0.9, 0.86)))
    # bedside locker: drawer + items (the old box cup is replaced)
    lx0, lx1, ly0 = bx + 0.6, bx + 1.08, by + 0.55
    if ly0 + 0.45 <= R.y1 + 0.01:
        locker_front(lx0, lx1, ly0)
        locker_items((lx0 + lx1) / 2, ly0 + 0.22, 0.78, seed=o.get("seed", 1))
        hide("cup")
    else:
        # the yaw-90 beds push the locker into the wall: replace it with a free locker beside the bed foot
        hide("cabinet", "cup")
        lx, ly = bx + 1.3, R.y1 - 0.3
        slab("dm_locker", lx - 0.24, lx + 0.24, ly - 0.22, ly + 0.22, 0, 0.78, mat("cabinet", (0.86, 0.86, 0.82), rough=0.6))
        locker_front(lx - 0.24, lx + 0.24, ly - 0.22)
        locker_items(lx, ly, 0.78, seed=o.get("seed", 1))
    if not iso:
        if yaw == 90:
            overbed_table(bx + 1.45, by - 0.75, yaw=90)
        else:
            overbed_table(bx + 0.95, by - 0.75, yaw=0)     # pushed aside at the foot of the bed
            wheelchair(1.75, by - 0.05, yaw=-90)
    outlet(R, "back", head_x - 0.65, 0.32, plugs=1)
    outlet(R, "right", -2.3, 0.32)
    # hand hygiene, sharps, waste
    gel_dispenser(R, "back", -1.25, 1.2)
    sharps_bin(R, "back", 1.85, 1.05)
    clinical_bin(-1.25 if iso else -1.2, R.y1 - 0.28)
    notice(R, "left", 0.25, 1.55, 0.36, 0.42, "notice_visiting.png")
    # window: radiator, sill; a damp stain in the cold corner
    radiator(R, "right", -0.6, 1.0, 0.14, 0.55)
    sill(R, "right", -0.6, 0.98, 1.3)
    stain(1.4, 0.3, R.h - 0.002, 0.7)
    smoke_detector(0.9, -0.6, R.h)
    vent(-1.2, -1.2, R.h)
    # light
    win = {"day": (DAYLIGHT, 170.0), "morning": ((0.78, 0.85, 1.0), 90.0), "dawn": ((0.65, 0.72, 1.0), 35.0),
           "dusk": ((1.0, 0.68, 0.45), 45.0), "night": ((0.35, 0.45, 0.8), 6.0)}[tod]
    window_light(R, "right", -0.6, 1.55, 1.3, 1.1, win[0], win[1], d=0.04)
    world_set({"day": 0.55, "morning": 0.5, "dawn": 0.42, "dusk": 0.45, "night": 0.28}[tod], (0.5, 0.58, 0.56))
    if iso:
        tubes("tube_", TUBE, 0.8 if tod == "day" else 0.55)
    elif tod == "night":
        # night on the ward: the main tubes are down, the bedhead light is on
        retune("tube_a", 0.3, TUBE, emit=TUBE, emit_mult=0.35)
        retune("tube_b", 0.0, TUBE, emit=TUBE, emit_mult=0.0)
    elif tod == "dawn":
        retune("tube_a", 0.85, TUBE, emit=TUBE)
        retune("tube_b", 0.45, TUBE, emit=TUBE, emit_mult=0.5)
    else:
        tubes("tube_", TUBE, 1.0)
    if night and not iso:
        # the bedhead reading light is on for night obs
        light("dm_rlight_l", "AREA", (rl[0], rl[1], rl[2] - 0.02), (1.0, 0.88, 0.7), 60.0, size=0.3, size_y=0.1)


def dress_isolation(o, a, R):
    """PPE station outside the tent."""
    tod = o.get("tod", "night")
    f = F(1.65, -1.05, 0, -90)
    f.box("dm_ppe_cart", (0.55, 0.42, 0.82), 0, 0, 0.41, M_white())
    f.box("dm_ppe_line", (0.5, 0.004, 0.006), 0, -0.212, 0.55, C("dark", (0.15, 0.1, 0.06)))
    for k in range(3):
        g = F(*f.p(-0.17 + k * 0.17, 0.0, 0.82)[:2], 0.82, -90)
        g.box("dm_gloves", (0.14, 0.24, 0.08), 0, 0, 0.04, M_white())
        g.front("dm_gloves_label", 0.12, 0.06, 0, -0.121, 0.04, M_tex("label_gloves.png"))
    f.cyl("dm_apron_roll", 0.06, 0.45, 0, 0.12, 0.95, C("apron", (0.85, 0.85, 0.9), rough=0.6), seg=10, rot=(0, 90, 0))
    clinical_bin(1.62, -1.75, yaw=-90)
    if tod == "day":
        light("dm_iso_spill", "AREA", (1.6, -0.2, 2.3), TUBE, 25.0, size=0.6)


def dress_corridor(o, R):
    night = o.get("night", False)
    y0, y1 = R.y0, R.y1
    _hosp_shell(R, ["left", "right", "back"], seed=11, skirt=(0.25, 0.22, 0.2))
    bumper(R, ["left", "right"], z=0.3)
    # wire glass, kick plates and closers on the old doors (door_side leaves at y = 1, 4, 7, 10; double doors at the end)
    for k, yy in enumerate((1.0, 4.0, 7.0, 10.0)):
        wl = "left" if k % 2 == 0 else "right"
        fr = R.wall(wl, yy, 0)
        fr.front("dm_door_wire", 0.22, 0.5, 0, -0.06, 1.5, M_tex("wire_glass.png", rough=0.15))
        fr.box("dm_kick", (0.9, 0.006, 0.26), 0, -0.058, 0.15, M_steel())
        fr.box("dm_closer", (0.32, 0.06, 0.06), -0.2, -0.085, 1.95, C("closer", (0.5, 0.5, 0.52), rough=0.4, metal=0.4))
        if not (yy == 10.0 and o.get("restroom")):
            lab = {1.0: "sign_staff.png", 4.0: "sign_linen.png", 7.0: "sign_sluice.png", 10.0: "sign_staff.png"}[yy]
            fr.front("dm_door_label", 0.3, 0.1, -0.7, -0.006, 1.6, M_tex(lab))
    for xx in (-0.47, 0.47):
        fr = F(xx, y1, 0, 0)
        fr.front("dm_door_wire", 0.22, 0.5, 0, -0.06, 1.5, M_tex("wire_glass.png", rough=0.15))
        fr.box("dm_kick", (0.86, 0.006, 0.26), 0, -0.058, 0.15, M_steel())
        fr.box("dm_push", (0.1, 0.006, 0.3), 0.3 if xx < 0 else -0.3, -0.058, 1.25, M_steel())
    # fire point: extinguisher on a bracket, sign, call point; hide the old floating red cylinder
    hide("extinguisher")
    extinguisher(R, "left", 5.5)
    call_point(R, "left", 5.95, 1.4)
    # notices, hand gel, clock, payphone
    corkboard(R, "left", 3.4, 1.55, 0.9, 0.6)
    notice(R, "right", 5.6, 1.6, 0.36, 0.42, "notice_visiting.png")
    notice(R, "right", 8.6, 1.6, 0.36, 0.42, "notice_fire.png")
    gel_dispenser(R, "left", -0.3, 1.2)
    picture(R, "left", 5.0, 2.15, 0.3, 0.3, "clock.png", frame=M_black())
    payphone(R, "right", 3.05, 1.45)
    # trolleys + the wheelchair (the old one is replaced), a wet floor sign
    hide("wc_seat", "wc_back", "wc_wheel")
    wheelchair(0.95, 5.6, yaw=-90)
    linen_trolley(0.95, 8.7, yaw=90)
    gurney(-0.92, 10.4, yaw=0, load="sheet")
    wet_floor(-0.75, 8.2 if not o.get("restroom") else 9.0, yaw=25)
    # ceiling: hanging direction sign, vents, smoke detectors, cable tray along the right wall
    hanging_sign(0.0, 3.75, 2.32, "sign_wards.png", w=1.1, h=0.22, ceiling=R.h)
    for yy in (1.25, 6.25, 11.25):
        vent(0.0, yy, R.h, 0.4, 0.4)
    for yy in (-1.2, 8.8):
        smoke_detector(0.6, yy, R.h)
    slab("dm_tray", R.x1 - 0.2, R.x1 - 0.02, y0, y1, R.h - 0.18, R.h - 0.15, C("tray_metal", (0.5, 0.52, 0.54), rough=0.5, metal=0.5))
    for k in range(3):
        cable([(R.x1 - 0.06 - k * 0.04, y0, R.h - 0.14), (R.x1 - 0.06 - k * 0.04, y1, R.h - 0.14)], 0.006,
              C(f"cablecol{k}", [(0.15, 0.15, 0.15), (0.55, 0.5, 0.42), (0.2, 0.3, 0.5)][k], rough=0.5), "dm_tray_cable")
    stain(-0.5, 7.4, R.h - 0.002, 0.9)
    stain(0.4, 12.0, R.h - 0.002, 0.7)
    # exit sign: light box + a faint green glow by day too
    box("dm_exit_box", (0.44, 0.06, 0.24), (0.0, y1 - 0.045, 2.4), M_white())
    if not night:
        light("dm_exit_glow", "POINT", (0.0, y1 - 0.4, 2.3), (0.3, 1.0, 0.4), 4.0, size=0.2, shadow=False)
    # light: tubes greener, lower ambient
    tubes("ctube", TUBE, 1.0)
    world_set(0.6 if not night else 0.7, (0.48, 0.5, 0.46))


def dress_morgue(o, a, R):
    tx, ty = a["table"]
    st = M_steel()
    # drawer bank surround + latch levers
    box("dm_bank", (2.05, 0.04, 2.1), (0.0, R.y1 - 0.01, 1.1), st)
    for cx in (-0.65, 0.0, 0.65):
        for cz in (0.45, 1.1, 1.75):
            box("dm_latch", (0.04, 0.05, 0.12), (cx + 0.22, R.y1 - 0.09, cz - 0.02), M_chrome())
    # floor drain grate, wet patches
    quad("dm_drain", 0.25, 0.25, (tx, ty - 0.6, 0.006), M_tex("grille.png", rough=0.5), rot=(0, 0, 0))
    for (px, py, w, h) in ((tx + 0.3, ty - 0.75, 0.5, 0.3), (tx - 0.5, ty - 0.5, 0.35, 0.25)):
        quad("dm_wet", w, h, (px, py, 0.004), C("wetfloor", (0.05, 0.06, 0.06), rough=0.03, spec=1.0, alpha=0.5), rot=(0, 0, 20))
    # hose reel on the right wall with the hose looping to the table end
    fr = R.wall("right", 1.2, 1.3)
    fr.cyl("dm_reel", 0.22, 0.12, 0, -0.08, 0, C("reel", (0.2, 0.3, 0.55), rough=0.4), seg=12, rot=(90, 0, 0))
    fr.cyl("dm_reel_hub", 0.08, 0.14, 0, -0.08, 0, M_chrome(), seg=8, rot=(90, 0, 0))
    hose = C("hose", (0.12, 0.28, 0.2), rough=0.5)
    cable([fr.p(0.0, -0.16, -0.18), fr.p(0.05, -0.4, -0.9), (tx + 1.25, ty + 0.25, 0.08), (tx + 1.0, ty + 0.2, 0.75),
           (tx + 0.95, ty + 0.2, 0.9)], 0.014, hose, "dm_hose")
    # hanging scale over the side counter, instrument trolley, specimen jars
    sx, sy = 1.6, 1.55
    cable([(sx, sy, R.h), (sx, sy, 1.75)], 0.004, M_steel(), "dm_scale_chain")
    cyl("dm_scale_dial", 0.12, 0.06, (sx, sy, 1.62), M_white(), seg=12, rot=(90, 0, 0))
    cyl("dm_scale_rim", 0.125, 0.04, (sx, sy + 0.005, 1.62), M_chrome(), seg=12, rot=(90, 0, 0))
    for k in range(3):
        cable([(sx, sy, 1.5), (sx + 0.15 * math.cos(k * 2.1), sy + 0.15 * math.sin(k * 2.1), 1.28)], 0.002, M_steel(), "dm_scale_wire")
    cyl("dm_scale_pan", 0.2, 0.05, (sx, sy, 1.26), st, seg=12, r2=0.14)
    tf = F(1.55, 0.55, 0, -90)
    for z in (0.3, 0.85):
        tf.box("dm_trolley_shelf", (0.7, 0.45, 0.02), 0, 0, z, st)
    for dx in (-1, 1):
        for dy in (-1, 1):
            tf.cyl("dm_trolley_post", 0.012, 0.86, dx * 0.33, dy * 0.2, 0.43, M_chrome(), seg=6)
    tf.box("dm_tray_tools", (0.45, 0.3, 0.02), 0, 0, 0.87, st)
    for k in range(5):
        tf.box("dm_tool", (0.015, 0.2, 0.008), -0.15 + k * 0.07, 0, 0.885, M_chrome(), rot=(0, 0, (k - 2) * 6))
    tf.ball("dm_kidney2", 0.1, 0.2, 0.1, 0.32, st, scale=(1.2, 0.55, 0.22))
    jar = C("formalin", (0.85, 0.8, 0.55), rough=0.1, alpha=0.5)
    for k in range(3):
        tf.cyl("dm_jar", 0.05, 0.14, -0.2 + k * 0.12, 0.05, 0.38, jar, seg=10)
        tf.cyl("dm_jar_lid", 0.052, 0.02, -0.2 + k * 0.12, 0.05, 0.46, M_white(), seg=10)
    # an open fridge drawer (right column, middle row) with a covered body, feet out and a toe tag; it stands clear of
    # the patient's head and is seen over her legs (the old covered trolley sat right behind her head)
    fridge_drawer_body(0.65, 1.1, R.y1, out=0.85)
    # wall clipboard, glove dispenser, phone
    fr = R.wall("right", -0.2, 1.45)
    fr.box("dm_clip", (0.24, 0.012, 0.32), 0, -0.006, 0, C("clipboard", (0.35, 0.25, 0.15)))
    fr.front("dm_clip_paper", 0.21, 0.28, 0, -0.013, -0.01, M_tex("chart_clip.png"))
    fr = R.wall("back", 1.55, 1.3)
    fr.box("dm_glovebox", (0.26, 0.1, 0.14), 0, -0.05, 0, M_white())
    fr.front("dm_glovebox_l", 0.22, 0.1, 0, -0.101, 0, M_tex("label_gloves.png"))
    wall_phone(R, "left", 0.9, 1.45, colr=(0.82, 0.8, 0.72))
    vent(0.9, -1.6, R.h)
    stain(-1.3, -1.9, R.h - 0.002, 0.8)
    # light: colder tube, the surgical lamp stays the key
    retune("mtube", 1.0, (0.78, 0.95, 1.0), emit=(0.78, 0.95, 1.0))
    world_set(0.6, (0.42, 0.52, 0.58))


def dress_living(o, R):
    """Night living room: tungsten lamps, TV glow, curtains drawn."""
    hide("mug", "magazine")
    # coffee table clutter (table x -1.0..0.2, y 0.3..0.85, top 0.42)
    t = 0.42
    mug(-0.62, 0.55, t, (0.7, 0.2, 0.15), yaw=30)
    mug(-0.15, 0.8, t, (0.85, 0.82, 0.7), yaw=-60)
    newspaper(-0.35, 0.6, t, yaw=8)
    magazine(-0.82, 0.68, t, yaw=-20, k=3)
    magazine(-0.78, 0.62, t + 0.007, yaw=-5, k=0)
    ashtray(0.05, 0.45, t, seed=2)
    remote(-0.75, 0.4, t, yaw=75)
    if o.get("pills", True):
        pill_bottle(-0.18, 0.4, t)
        pill_bottle(-0.24, 0.36, t, lying=True)
    tissue_box(0.05, 0.74, t, yaw=-15)
    # TV stand: VCR on the open shelf, tapes, remote, a photo on the TV
    vcr(-1.98, 0.3, 0.3, yaw=90)
    box("dm_tvshelf_dark", (0.02, 0.9, 0.12), (-1.875, 0.3, 0.35), C("shelf_dark", (0.05, 0.04, 0.03), rough=0.9))
    vhs_stack(-2.1, 0.68, 0.5, n=3, yaw=90, seed=4)
    vhs_stack(-2.1, -0.08, 0.5, n=2, yaw=85, seed=5)
    frame_standing(-2.1, 0.38, 1.0, "photo_family.png", yaw=90, w=0.11, h=0.14)
    outlet(R, "left", 0.95, 0.3, plugs=2)
    cable(sag((-2.36, 0.95, 0.3), (-2.3, 0.4, 0.55), 0.1, 6), 0.004, M_cord(), "dm_tv_lead")
    cable(sag((-2.36, 0.98, 0.3), (-2.0, 0.6, 0.35), 0.1, 6), 0.004, M_cord(), "dm_vcr_lead")
    # side table + table lamp + corded phone at the sofa's left end
    slab("dm_side", -2.0, -1.58, 1.55, 2.0, 0, 0.55, M_wood())
    lamp_table(-1.86, 1.86, 0.55, o.get("tlamp_e", 45.0), name="dm_tlamp", seed=6)
    phone_desk(-1.68, 1.66, 0.55, yaw=20, colr=(0.55, 0.12, 0.1))
    outlet(R, "back", -1.55, 0.3, plugs=1)
    cable(sag((-1.55, 2.17, 0.3), (-1.86, 1.9, 0.56), 0.05, 5), 0.003, M_cord(), "dm_lamp_lead")
    # sofa cushions and a throw
    cushion(-1.25, 1.85, 0.62, (0.55, 0.45, 0.2), yaw=10)
    cushion(0.42, 1.88, 0.62, (0.25, 0.32, 0.25), yaw=-12)
    # slippers and a bag by the armchair, framed photos on the back wall (no ceiling light: lamps only at night)
    shoes(-1.1, 1.0, yaw=20, colr=(0.5, 0.3, 0.45), slipper=True)
    box("dm_handbag", (0.3, 0.12, 0.22), (1.05, 1.55, 0.11), C("bag_leather", (0.25, 0.12, 0.08), rough=0.5))
    picture(R, "back", 0.42, 1.62, 0.18, 0.24, "photo_wedding.png")
    picture(R, "back", 0.68, 1.42, 0.14, 0.18, "photo_family.png")
    # door + light switch on the left wall front, radiator + net curtain at the window, ceiling rose
    door(R, "left", -2.05, kind="home")
    switch(R, "left", -1.42, 1.15)
    radiator(R, "right", -0.4, 0.95, 0.14, 0.5)
    net_curtain(R, "right", -0.4, 1.4, 1.2, 1.1)
    smoke_detector(0.9, -0.8, R.h)
    # light: warmer, darker ambient; the TV now actually throws its glow into the room
    world_set(0.6, (0.22, 0.24, 0.36))
    retune("flamp", 1.0, TUNGSTEN)
    retune("fill", o.get("fill_mult", 0.9), (1.0, 0.76, 0.52))
    tv = bpy.data.objects.get("tv_glow")
    if tv:
        tv.rotation_euler.z += math.pi


def dress_kitchen(o, a, R):
    tod = o.get("tod", "day")
    tx, ty = a["table"]
    # splashback tiles between the worktop and the wall cupboards
    tile = mat("splash", tex="tile_white.png", tile=0.3, rough=0.25, spec=0.6)
    slab("dm_splash", -1.9, -0.82, R.y1 - 0.012, R.y1, 0.93, 1.45, tile)
    slab("dm_splash", 0.22, 1.02, R.y1 - 0.012, R.y1, 0.93, 1.45, tile)
    # hob + oven under it, tea towel over the oven handle
    for (hx, hy) in ((-1.7, 1.48), (-1.45, 1.48), (-1.7, 1.72), (-1.45, 1.72)):
        cyl("dm_hob", 0.075, 0.012, (hx, hy, 0.936), C("hob", (0.06, 0.06, 0.06), rough=0.5), seg=12)
    hide_near(("cab_knob", "cab_door_line"), -1.9, -1.2, 1.2, 1.4)
    f = F(-1.55, 1.3, 0, 0)
    f.front("dm_oven", 0.5, 0.36, 0, -0.0065, 0.45, C("oven_glass", (0.04, 0.04, 0.05), rough=0.1, spec=0.8))
    f.box("dm_oven_frame", (0.6, 0.006, 0.66), 0, -0.002, 0.5, C("oven", (0.85, 0.84, 0.8), rough=0.35))
    f.box("dm_oven_handle", (0.5, 0.03, 0.02), 0, -0.03, 0.75, M_chrome())
    for k in range(4):
        f.cyl("dm_knob", 0.018, 0.02, -0.21 + k * 0.14, -0.012, 0.86, M_black(), seg=8, rot=(90, 0, 0))
    tt = M_tex("tea_towel.png", rough=1.0)
    f.front("dm_teatowel", 0.22, 0.4, 0.12, -0.04, 0.56, tt)
    f.box("dm_teatowel_top", (0.22, 0.04, 0.03), 0.12, -0.03, 0.765, tt)
    # worktop appliances and clutter
    toaster(-0.88, 1.5, 0.93, yaw=8)
    dish_rack(0.24, 1.58, 0.93)
    cyl("dm_washup", 0.03, 0.2, (-0.68, 1.8, 1.03), C("washup", (0.2, 0.6, 0.25), rough=0.2, alpha=0.85), seg=8)
    kettle(0.68, 1.6, 0.93, yaw=-20)
    outlet(R, "back", 0.62, 1.12, plugs=1)
    outlet(R, "back", -1.0, 1.12, plugs=1)
    cable(sag((0.6, R.y1 - 0.03, 1.1), (0.7, 1.65, 0.95), 0.05, 5), 0.003, M_white(), "dm_kettle_lead")
    box("dm_cereal", (0.2, 0.07, 0.29), (0.9, 1.8, 1.075), mat("dmt_cereal", tex="cereal_box.png", tile=0.2, rough=0.8))
    mug(0.88, 1.45, 0.93, (0.2, 0.3, 0.6), yaw=40)
    box("dm_breadbin", (0.26, 0.22, 0.2), (-1.22, 1.76, 1.03), C("breadbin", (0.7, 0.15, 0.1), rough=0.35))
    # fridge door: magnets, a child's drawing, a photo
    fz = 1.145
    quad("dm_drawing", 0.25, 0.19, (1.32, fz - 0.002, 1.28), M_tex("kid_drawing.png", rough=0.9), rot=(90, 0, 4))
    quad("dm_fphoto", 0.1, 0.13, (1.7, fz - 0.002, 1.25), M_tex("photo_family.png", rough=0.5), rot=(90, 0, -5))
    r = random.Random(5)
    for k in range(7):
        c = r.choice([(0.8, 0.1, 0.1), (0.1, 0.3, 0.8), (0.9, 0.7, 0.1), (0.1, 0.6, 0.2), (0.9, 0.4, 0.6)])
        box("dm_magnet", (0.035, 0.012, 0.03), (r.uniform(1.2, 1.78), fz - 0.008, r.uniform(1.0, 1.65)), C(f"mag_{c}", c, rough=0.4))
    box("dm_biscuit_tin", (0.28, 0.2, 0.12), (1.45, 1.5, 1.86), C("tin", (0.15, 0.25, 0.5), rough=0.3, metal=0.5))
    # wall phone with a long coiled cord on the right wall, pedal bin
    wall_phone(R, "right", -0.55, 1.45)
    bin_pedal(1.7, 0.85)
    # table: newspaper, mug, fruit bowl (the old box bowl is replaced), pills + water
    hide("fruitbowl")
    newspaper(tx - 0.25, ty + 0.15, 0.76, yaw=-12)
    fruit_bowl(tx + 0.18, ty + 0.12, 0.76)
    mug(tx + 0.3, ty - 0.2, 0.76, (0.85, 0.82, 0.7), yaw=-30)
    if o.get("pills"):
        pill_bottle(tx - 0.35, ty + 0.18, 0.76)
        glass_water(tx - 0.25, ty + 0.25, 0.76)
    # window: sill, cafe net curtain, a pot plant
    sill(R, "back", -0.3, 1.14, 1.0, depth=0.06)
    net_curtain(R, "back", -0.3, 1.38, 1.0, 0.42, d=0.065)
    smoke_detector(0.9, -0.9, R.h)
    switch(R, "right", -1.6, 1.2)
    # light
    win = {"day": (DAYLIGHT, 150.0), "morning": ((0.72, 0.8, 1.0), 70.0), "dawn": ((0.65, 0.72, 1.0), 40.0),
           "dusk": ((0.6, 0.55, 0.75), 12.0), "night": ((0.3, 0.4, 0.7), 4.0)}[tod]
    window_light(R, "back", -0.3, 1.55, 1.0, 0.8, win[0], win[1])
    world_set({"day": 0.6, "morning": 0.5, "dusk": 0.42, "night": 0.35, "dawn": 0.45}[tod],
              (0.55, 0.58, 0.6) if tod in ("day", "morning") else (0.35, 0.34, 0.42))
    ceil_c = (1.0, 0.86, 0.66) if tod in ("dusk", "night") else (1.0, 0.94, 0.86)
    retune("ceil", 1.0, ceil_c)


def dress_bathroom(o, a, R):
    tod = o.get("tod", "night")
    sx = o.get("sink_x", 0.0)
    tx = o.get("toilet_x", -0.8)
    # mirror cabinet frame + shaver light, glass shelf with toothbrush mug etc.
    cab = C("cabinet_w", (0.84, 0.84, 0.82), rough=0.4)
    for s in (-1, 1):
        box("dm_mcab_side", (0.04, 0.1, 0.86), (sx + s * 0.35, R.y1 - 0.05, 1.5), cab)
    box("dm_mcab_top", (0.74, 0.1, 0.05), (sx, R.y1 - 0.05, 1.94), cab)
    box("dm_shaver", (0.5, 0.06, 0.05), (sx, R.y1 - 0.07, 2.0), cab)
    box("dm_shaver_face", (0.44, 0.005, 0.03), (sx, R.y1 - 0.1, 2.0),
        C("shaver_glow", (1, 1, 1), emit=(1.0, 0.9, 0.75), emit_strength=1.6))
    box("dm_glass_shelf", (0.6, 0.12, 0.01), (sx, R.y1 - 0.07, 1.03), M_glass())
    cyl("dm_tb_mug", 0.035, 0.09, (sx - 0.18, R.y1 - 0.07, 1.08), C("tbmug", (0.3, 0.55, 0.6), rough=0.3), seg=8)
    for k, c in enumerate([(0.8, 0.15, 0.1), (0.1, 0.3, 0.75)]):
        box("dm_toothbrush", (0.012, 0.012, 0.17), (sx - 0.19 + k * 0.02, R.y1 - 0.07, 1.17), C(f"tb_{c}", c, rough=0.4), rot=(0, (k - 0.5) * 20, 0))
    box("dm_toothpaste", (0.15, 0.04, 0.03), (sx - 0.02, R.y1 - 0.08, 1.05), C("tpaste", (0.85, 0.85, 0.9), rough=0.4), rot=(0, 0, 10))
    cyl("dm_aftershave", 0.025, 0.12, (sx + 0.17, R.y1 - 0.07, 1.095), C("aftershave", (0.2, 0.35, 0.5), rough=0.1, alpha=0.8), seg=8)
    box("dm_soapdish", (0.11, 0.08, 0.015), (sx + 0.24, 1.33, 0.89), C("soapdish", (0.75, 0.82, 0.85), rough=0.2))
    box("dm_soap", (0.08, 0.05, 0.03), (sx + 0.24, 1.33, 0.91), C("soap", (0.9, 0.75, 0.6), rough=0.5))
    # toilet: seat + lid up, roll holder, pedestal mat, spare roll on the cistern
    por = mat("porcelain", (0.93, 0.94, 0.93), rough=0.2, spec=0.6)
    cyl("dm_seat", 0.2, 0.025, (tx, 0.83, 0.485), C("seat", (0.9, 0.88, 0.84), rough=0.3), seg=10)
    box("dm_lid", (0.38, 0.03, 0.42), (tx, 1.08, 0.72), C("seat", (0.9, 0.88, 0.84)), rot=(-12, 0, 0))
    fr = R.wall("left", 0.62, 0.72)
    fr.box("dm_roll_holder", (0.14, 0.06, 0.02), 0, -0.03, 0.06, M_chrome())
    fr.cyl("dm_roll", 0.055, 0.11, 0, -0.07, 0.0, C("loo_roll", (0.9, 0.9, 0.88), rough=0.9), seg=10, rot=(0, 90, 0))
    cyl("dm_roll_spare", 0.055, 0.11, (tx + 0.1, 1.29, 0.855), C("loo_roll", (0.9, 0.9, 0.88)), seg=10)
    cyl("dm_freshener", 0.03, 0.15, (tx - 0.12, 1.29, 0.875), C("freshener", (0.6, 0.3, 0.6), rough=0.3), seg=8)
    pm = C("pedmat", (0.45, 0.6, 0.55), rough=1.0)
    box("dm_pedmat", (0.5, 0.4, 0.015), (tx, 0.62, 0.0075), pm)
    # bath mat in front of the basin, shampoo bottles + duck on the bath, laundry basket, bin, scales
    box("dm_bathmat", (0.6, 0.42, 0.015), (sx, 0.65, 0.0075), C("bathmat", (0.35, 0.5, 0.65), rough=1.0))
    for k, c in enumerate([(0.8, 0.5, 0.1), (0.2, 0.5, 0.8), (0.9, 0.9, 0.9)]):
        cyl("dm_shampoo", 0.03, 0.18 - k * 0.02, (1.15, -0.3 - k * 0.08, 0.55 + (0.18 - k * 0.02) / 2), C(f"sh_{c}", c, rough=0.3), seg=8)
    ball("dm_duck", 0.035, (1.12, -0.6, 0.585), C("duck", (0.95, 0.8, 0.1), rough=0.3), scale=(1.3, 1, 0.9))
    box("dm_laundry", (0.34, 0.3, 0.5), (0.62, 1.15, 0.25), mat("wicker2", tex="wicker.png", tile=0.4, rough=1.0))
    box("dm_laundry_lid", (0.36, 0.32, 0.03), (0.62, 1.15, 0.515), mat("wicker2", tex="wicker.png", tile=0.4))
    bin_pedal(-0.46, 1.25, colr=(0.85, 0.85, 0.85), h=0.28, r=0.09)
    box("dm_scales", (0.3, 0.3, 0.05), (0.25, -0.35, 0.025), C("scales", (0.8, 0.8, 0.82), rough=0.4))
    # towel rail with two towels (the old towel stays), pull cord, extractor, frosted window above the toilet
    fr = R.wall("left", -0.4, 1.5)
    for s in (-1, 1):
        fr.box("dm_rail_bracket", (0.03, 0.08, 0.03), s * 0.3, -0.04, 0, M_chrome())
    fr.cyl("dm_towelrail", 0.012, 0.64, 0, -0.08, 0, M_chrome(), seg=6, rot=(0, 90, 0))
    fr.box("dm_towel2", (0.28, 0.05, 0.5), 0.15, -0.12, -0.26, C("towel2", (0.85, 0.82, 0.72), rough=1.0))
    cable([(-0.95, 1.3, R.h), (-0.95, 1.3, 1.6)], 0.002, M_white(), "dm_pullcord")
    ball("dm_pullbead", 0.012, (-0.95, 1.3, 1.59), M_white())
    fr = R.wall("back", 0.85, 2.15)
    fr.front("dm_extractor", 0.2, 0.2, 0, -0.004, 0, M_tex("vent.png"))
    wf = R.wall("back", tx + 0.05, 1.88)
    glass_c = {"morning": 0.85, "day": 1.1, "dawn": 0.5, "dusk": 0.35, "night": 0.12}[tod]
    gm = mat(f"dm_frosted_{tod}", (0.75, 0.82, 0.95) if tod == "night" else (1, 1, 1), tex="window_frosted.png", uv_fixed=True,
             tex_emit=True, emit_strength=glass_c, rough=0.2)
    wf.front("dm_frosted", 0.5, 0.45, 0, -0.005, 0, gm)
    for dz in (-0.25, 0.25):
        wf.box("dm_frosted_fr", (0.58, 0.06, 0.04), 0, -0.02, dz, M_white())
    for dx in (-0.27, 0.27):
        wf.box("dm_frosted_fr", (0.04, 0.06, 0.54), dx, -0.02, 0, M_white())
    # light
    retune("bulb", 1.0, (1.0, 0.78, 0.5))
    if tod in ("morning", "day"):
        area("dm_frost_light", wf.p(0, -0.15, 0), (-90, 0, 0), 0.5, 0.45, (0.78, 0.86, 1.0), 45.0 if tod == "morning" else 70.0)
        retune("bfill", 1.0, (0.85, 0.9, 1.0))
    else:
        retune("bfill", 0.9, (0.95, 0.82, 0.68))
    light("dm_shaver_l", "AREA", (sx, R.y1 - 0.12, 1.98), (1.0, 0.9, 0.75), 8.0, size=0.4, size_y=0.06, rot=(-70, 0, 0))
    world_set(0.55, (0.45, 0.5, 0.5))


def dress_bedroom(o, a, R):
    night = o.get("night", False)
    bx, by = a["bed"]
    # right nightstand (x bx+0.86..1.3, y by+0.62..1.02, top 0.55; lamp at the back): alarm clock, water, pills
    nx, ny, nt = bx + 1.08, by + 0.82, 0.55
    # set_opts clock_at / clock_yaw / clock_size / clock_emit move, turn, scale and brighten it (insomnia: toward the
    # camera, bigger and brighter so it reads in NIGHTSHOT)
    ca = o.get("clock_at", (-0.12, -0.1))
    alarm_clock(nx + ca[0], ny + ca[1], nt, yaw=o.get("clock_yaw", -35), tex=o.get("clock", "led_clock.png"),
                size=o.get("clock_size", 1.0), emit=o.get("clock_emit", 3.0))
    glass_water(nx + 0.13, ny - 0.1, nt)
    pill_bottle(nx + 0.04, ny - 0.15, nt)
    if o.get("fever_kit"):
        box("dm_thermometer", (0.12, 0.012, 0.008), (nx - 0.02, ny - 0.17, nt + 0.004), C("thermo", (0.9, 0.9, 0.95), rough=0.2),
            rot=(0, 0, 25))
        bowl_flannel(bx + 0.95, by - 0.45, 0.0)
    # left nightstand: water, reading glasses; books on the floor beside it
    lx = bx - 1.08
    glass_water(lx + 0.13, ny - 0.12, nt)
    box("dm_specs", (0.12, 0.04, 0.012), (lx - 0.1, ny - 0.13, nt + 0.006), C("specs", (0.1, 0.08, 0.06), rough=0.3))
    book_stack(lx, by + 0.35, 0.0, n=4, seed=9)
    # slippers, rug, a chair with clothes and a laundry pile, wardrobe, radiator, ceiling shade
    shoes(bx + 0.98, by - 0.35, yaw=-10, colr=(0.55, 0.25, 0.3), slipper=True)
    quad("dm_rug", 0.7, 1.1, (bx - 1.15, by - 0.3, 0.004), mat("rug2", (0.7, 0.6, 0.5), tex="carpet_rose.png", tile=0.4, rough=1.0))
    chair_wood(-1.55, 1.25, yaw=90, clothes=[(0.25, 0.3, 0.45), (0.65, 0.62, 0.58)])
    laundry_pile(-1.2, 0.7, seed=4)
    wardrobe(1.4, 1.98, 1.6, 2.18)
    radiator(R, "left", 0.0, 0.9, 0.14, 0.5)
    outlet(R, "back", lx - 0.3, 0.3, plugs=1)
    cable(sag((lx, by + 0.9, 0.68), (lx - 0.3, R.y1 - 0.02, 0.3), 0.1, 5), 0.003, M_cord(), "dm_lamp_lead")
    outlet(R, "back", bx + 0.82, 0.3, plugs=1)
    cable(sag((nx, by + 0.9, 0.68), (bx + 0.82, R.y1 - 0.02, 0.3), 0.1, 5), 0.003, M_cord(), "dm_lamp_lead")
    cable([(0.0, 0.0, R.h), (0.0, 0.0, 2.15)], 0.004, M_white(), "dm_pendant_flex")
    cyl("dm_pendant", 0.2, 0.16, (0.0, 0.0, 2.08), C("pendant2", (0.88, 0.8, 0.7), rough=0.9), seg=10, r2=0.1)
    smoke_detector(0.6, -1.4, R.h)
    door(R, "right", -1.9, kind="home")
    switch(R, "right", -1.3, 1.15)
    # dresser (x 1.5..1.98, y -1.2..0, top 0.85): mirror, perfume, jewellery box, hairbrush, a fan for the fever
    dt = 0.85
    box("dm_dmirror", (0.04, 0.42, 0.56), (1.92, -0.98, dt + 0.3), C("frame_dark", (0.12, 0.08, 0.05), rough=0.5))
    quad("dm_dmirror_g", 0.36, 0.5, (1.898, -0.98, dt + 0.3), mat("mirror", (0.95, 0.95, 0.95), rough=0.02, metal=1.0),
         rot=(90, 0, -90))
    for k, c in enumerate([(0.7, 0.5, 0.6), (0.4, 0.6, 0.7), (0.8, 0.7, 0.3)]):
        hh = 0.09 + k * 0.02
        cyl("dm_perfume", 0.025, hh, (1.66, -0.78 + k * 0.06, dt + hh / 2), C(f"perf_{c}", c, rough=0.1, alpha=0.8), seg=8)
    box("dm_jewel", (0.16, 0.1, 0.08), (1.7, -0.3, dt + 0.04), C("jewel", (0.4, 0.15, 0.2), rough=0.4))
    box("dm_brush", (0.05, 0.22, 0.03), (1.62, -0.52, dt + 0.015), C("brush", (0.3, 0.2, 0.12), rough=0.5), rot=(0, 0, 20))
    if o.get("fan"):
        desk_fan(1.72, -0.1, dt, yaw=-90)
    # light: tungsten lamps; by night only a trace of ambient
    if night:
        world_set(0.8)
    else:
        world_set(0.55, (0.3, 0.32, 0.45))
        retune("bfill", o.get("fill_mult", 1.0), (1.0, 0.74, 0.5))
    for nm in ("nlamp-1", "nlamp1"):
        retune(nm, 1.0, TUNGSTEN)
    if o.get("left_lamp_off"):
        retune("nlamp-1", 0.0)
        m = bpy.data.materials.get("nlamp-1_shade")
        if m:
            _TL.emission_socket(m).default_value = 0.0


def dress_waiting(o, R):
    _hosp_shell(R, ["back", "left", "right"], seed=21, skirt=(0.24, 0.26, 0.3))
    # the left row of chairs is bolted to a beam like the back row
    slab("dm_beam_l", -2.28, -2.22, -1.2, 0.6, 0.3, 0.34, mat("chair_leg", (0.25, 0.25, 0.27), rough=0.4, metal=0.6))
    # ticket "now serving" board above the reception hatch + a ticket dispenser on a post
    fr = R.wall("right", -1.0, 2.2)
    fr.box("dm_ticket_box", (0.5, 0.08, 0.2), 0, -0.04, 0, M_black())
    fr.front("dm_ticket", 0.46, 0.17, 0, -0.081, 0, mat("dmt_ticket_display.png", tex="ticket_display.png", uv_fixed=True, rough=0.2,
                                                        tex_emit=True, emit_strength=2.2))
    light("dm_ticket_glow", "POINT", fr.p(0, -0.3, -0.05), (1.0, 0.25, 0.15), 3.0, size=0.1, shadow=False)
    notice(R, "right", -0.1, 1.62, 0.3, 0.2, "poster_ticket.png")
    pf = F(2.15, 0.1, 0, -90)
    pf.cyl("dm_tpost", 0.025, 1.05, 0, 0, 0.525, M_grey(), seg=6)
    pf.cyl("dm_tpost_base", 0.15, 0.03, 0, 0, 0.015, M_grey(), seg=8)
    pf.box("dm_tdisp", (0.18, 0.14, 0.22), 0, 0, 1.15, C("red_pl", (0.6, 0.06, 0.05), rough=0.4))
    pf.front("dm_tdisp_tongue", 0.04, 0.05, 0, -0.072, 1.1, M_paper())
    # magazine rack on the right wall, a wall TV in the back-left corner, bead toy for the kids
    fr = R.wall("right", 1.0, 0.0)
    fr.box("dm_rack", (0.6, 0.12, 0.6), 0, -0.06, 0.85, M_wood_light())
    for k in range(3):
        uvquad("dm_rack_mag", 0.18, 0.24, fr.p(-0.2 + k * 0.2, -0.125, 0.95), M_tex("magazines.png", rough=0.4), (80, 0, -90),
               u0=k * 0.25, u1=(k + 1) * 0.25)
    for k in range(2):
        uvquad("dm_rack_mag", 0.18, 0.24, fr.p(-0.1 + k * 0.2, -0.125, 0.68), M_tex("magazines.png", rough=0.4), (80, 0, -90),
               u0=(k + 2) * 0.25, u1=(k + 3) * 0.25)
    import tape_sets as S
    tvf = F(-2.25, 2.25, 0, 45)
    if o.get("tv"):
        # old plain CRT ('blue' / 'static' / 'glow' screen) when a spec asks for one
        tvf.box("dm_tv_bracket", (0.06, 0.3, 0.06), 0, 0.3, 2.15, M_grey())
        S.crt_tv(tvf.x, tvf.y, 2.15, 45, mode=o["tv"], size=0.42)
        retune("tv_glow", 0.25)
        tg = bpy.data.objects.get("tv_glow")
        if tg:
            tg.rotation_euler.z += math.pi
    else:
        # daytime news on a proper wall-shelf CRT (cuts to the weather two-thirds in)
        wall_tv(tvf, 2.15, 0.42, "tv_news.png", cut=o.get("tv_cut", 100))
    bf = F(-2.05, 1.45, 0, 90)
    bf.box("dm_bead_base", (0.45, 0.3, 0.08), 0, 0, 0.04, M_wood_light())
    for k, c in enumerate([(0.8, 0.1, 0.1), (0.1, 0.3, 0.8), (0.9, 0.7, 0.1)]):
        pts = [bf.p(-0.18 + k * 0.03, -0.05 + k * 0.05, 0.08), bf.p(-0.1, -0.05 + k * 0.05, 0.45 - k * 0.06),
               bf.p(0.1, -0.05 + k * 0.05, 0.3 + k * 0.05), bf.p(0.18 - k * 0.03, -0.05 + k * 0.05, 0.08)]
        cable(pts, 0.005, C(f"wire_{c}", c, rough=0.3), "dm_bead_wire")
        for j in range(3):
            p = Vector(pts[1]).lerp(Vector(pts[2]), 0.2 + j * 0.25)
            ball("dm_bead", 0.025, tuple(p), C(f"bead_{j}", [(0.9, 0.5, 0.1), (0.2, 0.7, 0.3), (0.7, 0.2, 0.6)][j], rough=0.3))
    # magazines and a coat left on the chairs, a bin, the cooler dressed
    magazine(0.3, 2.15, 0.475, yaw=15, k=2)
    box("dm_coat_on_chair", (0.42, 0.2, 0.08), (-1.5, 2.18, 0.5), C("coat_navy", (0.12, 0.15, 0.25), rough=0.9), rot=(0, 0, 8))
    box("dm_coat_back", (0.4, 0.06, 0.4), (-1.5, 2.36, 0.72), C("coat_navy", (0.12, 0.15, 0.25)), rot=(-8, 0, 0))
    bin_pedal(0.72, 2.38, colr=(0.3, 0.32, 0.34), h=0.45, r=0.12)
    hide("cooler", "cooler_btl")
    water_cooler(1.1, 2.4)
    # notices, fire point, door with wire glass on the right, ceiling vents and speaker
    notice(R, "left", -0.3, 1.62, 0.36, 0.48, "poster_bp.png")
    gel_dispenser(R, "back", 1.35, 1.25)
    for (x, y) in ((0.0, 0.0), (-1.2, -2.0)):
        vent(x, y, R.h, 0.45, 0.45)
    quad("dm_speaker", 0.25, 0.25, (1.2, 0.0, R.h - 0.004), M_tex("grille.png"), rot=(180, 0, 0))
    smoke_detector(-0.6, 0.6, R.h)
    stain(1.6, 1.4, R.h - 0.002, 0.8)
    outlet(R, "back", 0.0, 0.3, plugs=1)
    switch(R, "left", -2.3, 1.2)
    # light: vending glow turned to face the room, tubes greener, less ambient
    vg = bpy.data.objects.get("vend_glow")
    if vg:
        vg.rotation_euler.x = math.radians(-90)
        retune("vend_glow", 0.6)
    tubes("wtube", TUBE, 1.0)
    world_set(0.55, (0.5, 0.52, 0.5))


def dress_office(o, a, R):
    tod = o.get("tod", "day")
    night = tod == "night"
    cx, cy = a["chair"]
    scrawl = o.get("scrawl")
    # CRT dressed (old cube at (-0.3, 1.55, 0.97)), keyboard keys, mouse, tower under the desk
    hide("crt_scr")
    crt_monitor(-0.3, 1.55, 0.76, screen="crt_night.png" if night else "crt_desktop.png", glow=1.6 if night else 2.0)
    keyboard_top(-0.3, 1.25, 0.79)
    mouse_pad(0.05, 1.3, 0.76)
    pc_tower(-0.85, 1.5, yaw=0)
    outlet(R, "back", -0.6, 0.3, plugs=2)
    cable(sag((-0.85, 1.73, 0.2), (-0.6, R.y1 - 0.03, 0.3), 0.05, 5), 0.004, M_cord(), "dm_pc_lead")
    cable(sag((-0.3, 1.82, 0.9), (-0.75, 1.75, 0.35), 0.1, 6), 0.004, M_cord(), "dm_crt_lead")
    # desk: binders, phone, in-tray, desk lamp, pen pot, stapler, a photo
    binder_row(-0.93, 1.7, 0.76, n=6)
    phone_desk(0.55, 1.6, 0.76, yaw=-15, colr=(0.78, 0.74, 0.64))
    in_tray(0.9, 1.45, 0.76, yaw=5)
    lamp_e = 30.0 if night else 0.0
    desk_lamp(1.0, 1.75, 0.76, yaw=200, energy=lamp_e)
    cyl("dm_penpot", 0.035, 0.1, (0.38, 1.76, 0.81), C("penpot", (0.15, 0.15, 0.16), rough=0.4), seg=8)
    for k in range(4):
        box("dm_pen", (0.008, 0.008, 0.15), (0.37 + k * 0.01, 1.76, 0.88), C(f"pen_{k}", [(0.1, 0.1, 0.6), (0.7, 0.1, 0.1), (0.1, 0.1, 0.1), (0.1, 0.5, 0.1)][k]),
            rot=(k * 6 - 9, k * 4 - 6, 0))
    box("dm_stapler", (0.16, 0.04, 0.05), (0.72, 1.28, 0.785), M_black(), rot=(0, 0, 20))
    frame_standing(-0.62, 1.72, 0.76, "photo_family.png", yaw=15)
    # pinned papers on the cubicle (unless the walls are scrawled)
    if not scrawl:
        for (u, z, w, h, tex) in ((-0.95, 1.22, 0.22, 0.29, "calendar.png"), (0.32, 1.17, 0.18, 0.22, "memo.png"),
                                  (1.06, 1.18, 0.2, 0.26, "chart_clip.png")):
            q = quad("dm_pinned", w, h, (u, 1.855, z), M_tex(tex, rough=0.9), rot=(90, 0, 0))
            ball("dm_pin", 0.008, (u, 1.85, z + h / 2 - 0.02), C("pin", (0.7, 0.05, 0.05), rough=0.3))
        quad("dm_pinned_photo", 0.14, 0.1, (-1.194, 1.2, 1.15), M_tex("photo_family.png", rough=0.4), rot=(90, 0, 90))
        quad("dm_pinned_list", 0.2, 0.27, (-1.194, 0.75, 1.1), M_tex("memo.png", rough=0.9), rot=(90, 0, 90))
    else:
        r = random.Random(3)
        for k in range(5):
            box("dm_desk_mess", (0.21, 0.29, 0.003), (r.uniform(-1.0, 1.0), r.uniform(1.2, 1.8), 0.764), M_paper(), rot=(0, 0, r.uniform(0, 180)))
    # under the desk: bin with screwed-up paper; water cooler + coat stand + plant in the room
    bin_pedal(0.3, 1.6, colr=(0.25, 0.25, 0.27), h=0.32, r=0.12)
    paper_balls(0.35, 1.3, 0.0, n=3, seed=2)
    water_cooler(-2.2, 2.2)
    coat_stand(-1.9, 1.4)
    import tape_sets as S
    S.plant(2.15, 0.6, 0.9)
    binder_row(1.775, 2.22, 1.3, n=6, yaw=0)
    # walls: clock, fire action notice, extinguisher by the filing cabinet, wall planner
    picture(R, "left", 0.5, 2.05, 0.28, 0.28, "clock.png", frame=M_black())
    notice(R, "right", 1.0, 1.55, 0.3, 0.36, "notice_fire.png")
    extinguisher(R, "back", 2.3)
    switch(R, "left", -1.0, 1.2)
    smoke_detector(0.0, -0.4, R.h)
    for (x, y) in ((0.0, 1.0), (0.0, -1.4)):
        vent(x, y, R.h, 0.45, 0.45)
    stain(-1.6, 1.9, R.h - 0.002, 0.9)
    # light
    world_set(0.55 if not night else 0.4, (0.52, 0.55, 0.58))
    tubes("otube", TUBE, 1.0)
    if not night:
        window_light(R, "back", 0.0, 1.9, 2.0, 0.9, DAYLIGHT, 160.0, d=0.04)
    else:
        light("dm_crt_glow", "POINT", (-0.3, 1.0, 1.0), (0.6, 0.7, 0.9), 3.0, size=0.2, shadow=False)
