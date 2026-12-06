"""Trait icons v3: every evolution trait as a small 3D object rendered in Blender (Cycles).

Usage: blender -b -P tools/render_trait_icons.py -- <work_dir> [icon ...]
Writes <work_dir>/<icon>.png (320x320 RGBA). Then run tools/finish_trait_icons.py to make
assets/icons/node_<icon>.png. Objects are modelled from metaballs, bevelled curves and simple
meshes on a 100x100 design grid (x right, y down, like the 2D icons) and shot top-down with a slight
tilt, in one glossy ivory material, so the whole set reads as a family of specimen models.
"""

import math
import os
import sys

import bpy
from mathutils import Vector

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
WORK = ARGV[0] if ARGV else os.path.join(os.getcwd(), "icon_work")
ONLY = set(ARGV[1:])
os.makedirs(WORK, exist_ok=True)


def W(x, y, z=0.0):
    """Design grid (0..100, y down) to world (about -1..1, y up)."""
    return Vector(((x - 50.0) / 50.0, (50.0 - y) / 50.0, z / 50.0))  # z in design units too


def S(d):
    return d / 50.0


# ---------------------------------------------------------------- scene
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            if any(d.type == dev_type for d in prefs.devices):
                for d in prefs.devices:
                    d.use = True
                sc.cycles.device = "GPU"
                break
        except Exception:
            continue
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = 320
    sc.render.resolution_y = 320
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    world = bpy.data.worlds.new("W")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.05, 0.05, 0.055, 1.0)
    bg.inputs[1].default_value = 0.6
    # Camera: orthographic, looking down with a slight tilt so objects show their volume
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.45
    cam = bpy.data.objects.new("Cam", cam_data)
    sc.collection.objects.link(cam)
    tilt = math.radians(16)
    cam.location = (0.0, -6.0 * math.sin(tilt), 6.0 * math.cos(tilt))
    cam.rotation_euler = (tilt, 0.0, 0.0)
    sc.camera = cam
    # Lights: soft key from the upper left, cool fill from the right, strong rim from behind
    def area(name, loc, energy, size, color, target=(0, 0, 0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        d = Vector(target) - Vector(loc)
        lo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lo)
    area("Key", (-3.0, 2.5, 5.0), 520, 3.0, (1.0, 0.96, 0.9))
    area("Fill", (4.0, -1.0, 3.0), 160, 4.0, (0.75, 0.85, 1.0))
    area("Rim", (0.5, 5.0, -0.5), 700, 2.0, (1.0, 0.92, 0.85))


def make_materials():
    m = bpy.data.materials.new("Ivory")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.86, 0.82, 0.76, 1.0)
    b.inputs["Roughness"].default_value = 0.32
    for k, v in (("Subsurface Weight", 0.25), ("Coat Weight", 0.55), ("Coat Roughness", 0.12)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if "Subsurface Radius" in b.inputs:
        b.inputs["Subsurface Radius"].default_value = (0.25, 0.12, 0.08)
    d = bpy.data.materials.new("Dark")
    d.use_nodes = True
    bd = d.node_tree.nodes["Principled BSDF"]
    bd.inputs["Base Color"].default_value = (0.10, 0.09, 0.09, 1.0)
    bd.inputs["Roughness"].default_value = 0.35
    g = bpy.data.materials.new("Glass")
    g.use_nodes = True
    bg = g.node_tree.nodes["Principled BSDF"]
    bg.inputs["Base Color"].default_value = (0.92, 0.95, 1.0, 1.0)
    bg.inputs["Roughness"].default_value = 0.08
    if "Transmission Weight" in bg.inputs:
        bg.inputs["Transmission Weight"].default_value = 0.85
    bg.inputs["Alpha"].default_value = 0.55
    return m, d, g


MAT = {}


def link(obj, mat="Ivory"):
    bpy.context.scene.collection.objects.link(obj)
    if obj.data is not None and hasattr(obj.data, "materials"):
        obj.data.materials.append(MAT[mat])
    return obj


# ---------------------------------------------------------------- primitives
MB_K = 1.74  # metaball surface sits at ~0.575 of the element radius (threshold 0.6, stiffness 2)


class Meta:
    """A metaball group: balls, ellipsoids and capsules blending into one smooth surface."""
    _n = 0

    def __init__(self, mat="Ivory", res=0.018):
        # Each group needs its own name family, or Blender merges every metaball named "MB" into one
        Meta._n += 1
        fam = "MB%dx" % Meta._n
        self.mb = bpy.data.metaballs.new(fam)
        self.mb.resolution = res
        self.mb.render_resolution = res * 0.6
        self.mb.threshold = 0.6
        self.obj = link(bpy.data.objects.new(fam, self.mb), mat)

    def ball(self, x, y, r, z=0.0, stiff=2.0, neg=False):
        e = self.mb.elements.new(type="BALL")
        e.co = W(x, y, z)
        e.radius = S(r) * MB_K
        e.stiffness = stiff
        e.use_negative = neg
        return e

    def ell(self, x, y, rx, ry, rz, z=0.0, rot=0.0, stiff=2.0, neg=False):
        e = self.mb.elements.new(type="ELLIPSOID")
        e.co = W(x, y, z)
        e.radius = MB_K
        e.size_x, e.size_y, e.size_z = S(rx), S(ry), S(rz)
        e.rotation = (math.cos(math.radians(rot) / 2), 0.0, 0.0, -math.sin(math.radians(rot) / 2))
        e.stiffness = stiff
        e.use_negative = neg
        return e

    def capsule(self, x0, y0, x1, y1, r, z=0.0, stiff=2.0):
        e = self.mb.elements.new(type="CAPSULE")
        a, b = W(x0, y0, z), W(x1, y1, z)
        e.co = (a + b) / 2
        e.radius = S(r) * MB_K
        e.size_x = (b - a).length / 2
        ang = math.atan2((b - a).y, (b - a).x)
        e.rotation = (math.cos(ang / 2), 0.0, 0.0, math.sin(ang / 2))
        e.stiffness = stiff
        return e


def tube(pts, r, mat="Ivory", taper=None, closed=False, z=0.0, res=6):
    """Smooth bevelled curve through design points; `taper` gives a radius factor per point."""
    cu = bpy.data.curves.new("T", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = S(r)
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp = sp.bezier_points[i]
        zz = p[2] if len(p) > 2 else z
        bp.co = W(p[0], p[1], zz)
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = taper[i] if taper else 1.0
    sp.use_cyclic_u = closed
    return link(bpy.data.objects.new("T", cu), mat)


def mesh_obj(verts, faces, mat="Ivory", smooth=True, bevel=0.0, solid=0.0):
    me = bpy.data.meshes.new("M")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ob = link(bpy.data.objects.new("M", me), mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if solid:
        m = ob.modifiers.new("S", "SOLIDIFY")
        m.thickness = S(solid)
        m.offset = 0.0
    if bevel:
        m = ob.modifiers.new("B", "BEVEL")
        m.width = S(bevel)
        m.segments = 4
        m.limit_method = "ANGLE"
    return ob


def prism(pts, depth, mat="Ivory", bevel=1.2, z=0.0):
    """Extrude a 2D outline (design points) into a bevelled slab."""
    n = len(pts)
    h = S(depth) / 2
    verts = [W(x, y, z - h) for x, y in pts] + [W(x, y, z + h) for x, y in pts]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
    ob = mesh_obj(verts, faces, mat, smooth=False, bevel=bevel)
    return ob


def sphere(x, y, r, z=0.0, mat="Ivory", sx=1.0, sy=1.0, sz=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=S(r), location=W(x, y, z))
    ob = bpy.context.active_object
    ob.scale = (sx, sy, sz)
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(MAT[mat])
    return ob


def drop(x, y, s, z=0.0, mat="Ivory"):
    """Teardrop: a sphere whose upper half is drawn up into a point."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.0, location=(0, 0, 0))
    ob = bpy.context.active_object
    for v in ob.data.vertices:
        # Classic teardrop profile: radius = sin(t) * sin(t/2)^1.3 with y = cos(t), point at the top
        yy = max(-1.0, min(1.0, v.co.y))
        f = ((1.0 - yy) / 2.0) ** 0.65 * 1.45
        v.co.x *= f
        v.co.z *= f
        v.co.y = yy * 1.15
    ob.scale = (S(s) * 0.62, S(s) * 0.62, S(s) * 0.62)
    ob.location = W(x, y, z)
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(MAT[mat])
    return ob


def torus_arc(cx, cy, R, r, a0, a1, mat="Ivory", z=0.0):
    pts = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a)), z) for a in [a0 + (a1 - a0) * i / 16 for i in range(17)]]
    return tube(pts, r, mat)


def ring(cx, cy, R, r, mat="Ivory", z=0.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=S(R), minor_radius=S(r), major_segments=64, minor_segments=16, location=W(cx, cy, z))
    ob = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(MAT[mat])
    return ob


def text3d(s, x, y, size, mat="Ivory", z=0.0, depth=4.0):
    cu = bpy.data.curves.new("TX", "FONT")
    cu.body = s
    cu.size = S(size)
    cu.extrude = S(depth) / 2
    cu.bevel_depth = S(0.8)
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    ob = link(bpy.data.objects.new("TX", cu), mat)
    ob.location = W(x, y, z)
    return ob


# ---------------------------------------------------------------- reusable models
def lungs(extra=None):
    m = Meta()
    for sg in (-1, 1):
        m.ell(50 + sg * 17, 56, 13, 22, 9, rot=sg * 8)
        m.ell(50 + sg * 14, 40, 9, 12, 8)
    tube([(50, 14), (50, 36)], 3.4)
    tube([(50, 34), (44, 40), (38, 46)], 2.4)
    tube([(50, 34), (56, 40), (62, 46)], 2.4)
    return m


def head_bust():
    m = Meta()
    m.ell(46, 38, 20, 22, 18)
    m.ell(58, 50, 9, 8, 9)       # jaw / face forward
    m.ell(62, 42, 6, 5, 6)       # nose
    m.capsule(42, 60, 42, 84, 10)
    m.ell(42, 88, 26, 8, 12)
    return m


def heart(x, y, s, mat="Ivory"):
    # Two lobes and two capsules converging to a point at the bottom
    m = Meta(mat)
    m.ball(x - s * 0.40, y - s * 0.22, s * 0.48)
    m.ball(x + s * 0.40, y - s * 0.22, s * 0.48)
    m.capsule(x - s * 0.55, y - s * 0.10, x - s * 0.02, y + s * 0.80, s * 0.26)
    m.capsule(x + s * 0.55, y - s * 0.10, x + s * 0.02, y + s * 0.80, s * 0.26)
    m.ball(x, y + s * 0.18, s * 0.42)
    return m


def eye(x, y, s, open_=True):
    if open_:
        m = Meta()
        m.ell(x, y, s, s * 0.48, s * 0.30)
        sphere(x, y, s * 0.34, z=S(s) * 0.12 * 50, mat="Dark")
        sphere(x + s * 0.10, y - s * 0.10, s * 0.10, z=S(s) * 0.30 * 50, mat="Ivory")
    else:
        tube([(x - s, y), (x, y + s * 0.35), (x + s, y)], 3.0)
        for k in (-0.55, 0.0, 0.55):
            tube([(x + s * k, y + s * 0.30), (x + s * k * 1.1, y + s * 0.55)], 1.8)


def virus(x, y, r, spikes=14, mat="Ivory"):
    sphere(x, y, r, mat=mat)
    for i in range(spikes):
        a = i * 2.399963
        zz = (i / max(1, spikes - 1)) * 2 - 1
        rr = math.sqrt(max(0.0, 1 - zz * zz))
        d = Vector((math.cos(a) * rr, math.sin(a) * rr, zz))
        if d.z < -0.4:
            continue
        base = W(x, y) + d * S(r)
        tip = W(x, y) + d * S(r + 9)
        cu = bpy.data.curves.new("SP", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = S(1.4)
        sp = cu.splines.new("POLY")
        sp.points.add(1)
        sp.points[0].co = (*base, 1)
        sp.points[1].co = (*tip, 1)
        link(bpy.data.objects.new("SP", cu), mat)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=S(3.0), location=tip)
        bpy.context.active_object.data.materials.append(MAT[mat])
        bpy.ops.object.shade_smooth()


def rod_bacterium(x, y, length, r, ang, mat="Ivory", z=0.0):
    a = math.radians(ang)
    dx, dy = math.cos(a) * length / 2, math.sin(a) * length / 2
    m = Meta(mat)
    m.capsule(x - dx, y - dy, x + dx, y + dy, r, z=z)
    return m


def shield(cx, cy, s, depth=6.0, mat="Ivory"):
    pts = []
    for i in range(24):
        t = i / 23
        pts.append((cx - s * 0.85 + s * 1.7 * t, cy - s + s * 0.18 * math.sin(t * math.pi)))
    pts += [(cx + s * 0.80, cy + s * 0.05), (cx + s * 0.45, cy + s * 0.65), (cx, cy + s), (cx - s * 0.45, cy + s * 0.65), (cx - s * 0.80, cy + s * 0.05)]
    return prism(pts, depth, mat, bevel=1.6)


def helix(x0, x1, cy, amp, r=3.0, rungs=True):
    for ph in (0.0, math.pi):
        pts = [(x0 + (x1 - x0) * i / 24, cy + amp * math.sin(i / 24 * math.pi * 2 + ph), amp * 0.6 * math.cos(i / 24 * math.pi * 2 + ph)) for i in range(25)]
        tube(pts, r)
    if rungs:
        for i in range(1, 12):
            t = i / 12
            x = x0 + (x1 - x0) * t
            tube([(x, cy + amp * math.sin(t * math.pi * 2)), (x, cy + amp * math.sin(t * math.pi * 2 + math.pi))], 1.5, "Dark")


def snowflake(cx, cy, r, w=3.2):
    for i in range(6):
        a = math.radians(60 * i + 90)
        ex, ey = cx + math.cos(a) * r, cy + math.sin(a) * r
        tube([(cx, cy), (ex, ey)], w)
        bx, by = cx + math.cos(a) * r * 0.6, cy + math.sin(a) * r * 0.6
        for sg in (-1, 1):
            a2 = a + sg * math.radians(45)
            tube([(bx, by), (bx + math.cos(a2) * r * 0.3, by + math.sin(a2) * r * 0.3)], w * 0.8)
    sphere(cx, cy, w * 1.6)


def sun(cx, cy, r):
    sphere(cx, cy, r)
    for i in range(10):
        a = math.radians(36 * i)
        tube([(cx + math.cos(a) * (r + 5), cy + math.sin(a) * (r + 5)), (cx + math.cos(a) * (r + 15), cy + math.sin(a) * (r + 15))], 3.2, taper=[1.0, 0.35])


def pill(cx, cy, length, r, ang):
    a = math.radians(ang)
    dx, dy = math.cos(a) * length / 4, math.sin(a) * length / 4
    m1 = Meta("Ivory")
    m1.capsule(cx - dx * 2, cy - dy * 2, cx, cy, r, stiff=4.0)
    m2 = Meta("Dark")
    m2.capsule(cx, cy, cx + dx * 2, cy + dy * 2, r, stiff=4.0)


def hex_prism(cx, cy, R, depth=8.0, hole=0.0, mat="Ivory"):
    outer = [(cx + R * math.cos(math.radians(60 * i - 90)), cy + R * math.sin(math.radians(60 * i - 90))) for i in range(6)]
    if not hole:
        return prism(outer, depth, mat)
    inner = [(cx + hole * math.cos(math.radians(60 * i - 90)), cy + hole * math.sin(math.radians(60 * i - 90))) for i in range(6)]
    h = S(depth) / 2
    verts = [W(x, y, -h) for x, y in outer] + [W(x, y, h) for x, y in outer] + [W(x, y, -h) for x, y in inner] + [W(x, y, h) for x, y in inner]
    faces = []
    for i in range(6):
        j = (i + 1) % 6
        faces.append([6 + i, 6 + j, 18 + j, 18 + i])       # top ring
        faces.append([j, i, 12 + i, 12 + j])               # bottom ring
        faces.append([i, j, 6 + j, 6 + i])                 # outer wall
        faces.append([12 + j, 12 + i, 18 + i, 18 + j])     # inner wall
    return mesh_obj(verts, faces, mat, smooth=False, bevel=1.0)


def spore(cx, cy, r):
    m = Meta()
    m.ball(cx, cy, r)
    for i in range(9):
        a = math.radians(40 * i)
        m.ball(cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75, r * 0.38, z=S(r) * 0.2 * 50)


def tier_marks(n):
    for i in range(n):
        sphere(86 - i * 8, 90, 2.8, mat="Ivory")


# ---------------------------------------------------------------- icons
R = {}


def icon(name):
    def deco(fn):
        R[name] = fn
        return fn
    return deco


def wind(y, x0=14, x1=80, curl=True):
    pts = [(x0 + (x1 - x0) * i / 8, y + 6 * math.sin(i / 8 * math.pi * 1.3)) for i in range(9)]
    if curl:
        ex, ey = pts[-1]
        pts += [(ex + 6, ey - 4), (ex + 4, ey - 11), (ex - 2, ey - 9)]
    tube(pts, 3.4, taper=[0.6 + 0.4 * min(1, i / 3) for i in range(len(pts))])


@icon("air_1")
def _():
    wind(32); wind(52, 22, 86); wind(72, 14, 70, curl=False)


@icon("air_2")
def _():
    wind(28); wind(48, 22, 86); wind(68, 14, 66, curl=False)
    for (x, y, r) in ((76, 76, 5), (88, 66, 4), (88, 84, 3.4)):
        drop(x, y, r * 2.4)


@icon("bio_wave")
def _():
    m = Meta()
    for (x, y, r) in ((32, 50, 14), (50, 40, 18), (68, 48, 14), (42, 58, 12), (60, 58, 12)):
        m.ball(x, y, r)
    for (x, y, s) in ((30, 80, 9), (46, 88, 8), (62, 80, 9), (76, 90, 7)):
        drop(x, y, s)


@icon("water_1")
def _():
    drop(50, 46, 40)


@icon("water_2")
def _():
    drop(50, 36, 30)
    for y in (76, 88):
        tube([(14 + i * 9, y + 4 * math.sin(i * 1.3)) for i in range(9)], 3.0)


def gull(x, y, s):
    for sg in (-1, 1):
        tube([(x, y), (x + sg * s * 0.45, y - s * 0.45), (x + sg * s, y - s * 0.12)], 3.4 * s / 36,
             taper=[1.0, 0.8, 0.25])
    m = Meta()
    m.ell(x, y + s * 0.05, s * 0.14, s * 0.24, s * 0.12)
    m.ball(x, y - s * 0.12, s * 0.10)


@icon("bird_1")
def _():
    gull(50, 54, 40)


@icon("bird_2")
def _():
    gull(40, 64, 30); gull(72, 34, 20)


def cow(x, y, s):
    m = Meta()
    m.ell(x, y, s * 0.42, s * 0.50, s * 0.32)
    m.ell(x, y + s * 0.40, s * 0.36, s * 0.24, s * 0.30)
    for sg in (-1, 1):
        m.ell(x + sg * s * 0.52, y - s * 0.20, s * 0.20, s * 0.10, s * 0.10, rot=sg * 20)
        tube([(x + sg * s * 0.30, y - s * 0.36), (x + sg * s * 0.62, y - s * 0.52), (x + sg * s * 0.58, y - s * 0.80)], s * 0.07, taper=[1.0, 0.8, 0.35])
        sphere(x + sg * s * 0.14, y + s * 0.46, s * 0.06, z=S(s) * 0.3 * 50, mat="Dark")
        sphere(x + sg * s * 0.18, y - s * 0.05, s * 0.06, z=S(s) * 0.3 * 50, mat="Dark")


@icon("livestock_1")
def _():
    cow(50, 52, 56)


@icon("livestock_2")
def _():
    cow(38, 60, 42); cow(72, 34, 30)


def rat(x, y, s):
    m = Meta()
    m.ell(x, y, s * 0.40, s * 0.24, s * 0.24)
    m.ell(x + s * 0.40, y - s * 0.04, s * 0.20, s * 0.14, s * 0.14, rot=-10)
    m.ball(x + s * 0.58, y + s * 0.0, s * 0.06)
    m.ell(x + s * 0.30, y - s * 0.24, s * 0.10, s * 0.12, s * 0.04)
    sphere(x + s * 0.47, y - s * 0.08, s * 0.035, z=S(s) * 0.15 * 50, mat="Dark")
    tube([(x - s * 0.38, y + s * 0.04), (x - s * 0.62, y + s * 0.16), (x - s * 0.70, y + s * 0.40), (x - s * 0.52, y + s * 0.52)], s * 0.035, taper=[1.0, 0.8, 0.6, 0.3])


@icon("rodent_1")
def _():
    rat(46, 52, 70)


@icon("rodent_2")
def _():
    rat(42, 42, 58)
    for (x, y) in ((62, 82), (78, 74)):
        m = Meta()
        m.ball(x, y, 4.0)
        for d in (-1, 0, 1):
            m.ball(x + d * 4.2, y - 6.0, 2.0)


@icon("zoonosis")
def _():
    m = Meta()
    m.ell(50, 60, 15, 12, 8)
    for (x, y) in ((30, 42), (42, 30), (58, 30), (70, 42)):
        m.ell(x, y, 7, 8, 6)
    for i in range(10):
        a = math.radians(36 * i + 18)
        x, y = 50 + math.cos(a) * 40, 50 + math.sin(a) * 40
        sphere(x, y, 3.0)


def mosquito(x, y, s):
    m = Meta()
    m.capsule(x, y - s * 0.32, x, y + s * 0.55, s * 0.10)
    m.ball(x, y - s * 0.42, s * 0.11)
    tube([(x, y - s * 0.50), (x, y - s * 0.90)], s * 0.02)
    for sg in (-1, 1):
        mb = Meta("Glass")
        mb.ell(x + sg * s * 0.42, y - s * 0.12, s * 0.42, s * 0.14, s * 0.02, rot=sg * -18)
        for k in (-0.2, 0.05, 0.3):
            tube([(x, y + s * k), (x + sg * s * 0.45, y + s * (k + 0.25)), (x + sg * s * 0.60, y + s * (k + 0.65))], s * 0.018)


@icon("insect_1")
def _():
    mosquito(50, 50, 72)


@icon("insect_2")
def _():
    mosquito(40, 56, 54)
    mosquito(76, 28, 30)


@icon("blood_1")
def _():
    drop(50, 46, 40)
    sphere(40, 58, 4, z=S(10) * 50, mat="Ivory")


@icon("blood_2")
def _():
    drop(38, 52, 30); drop(70, 34, 20)


@icon("hematophagy")
def _():
    tube([(12, 26), (50, 40), (88, 26)], 4.0)
    for x in (34, 66):
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=S(7), depth=S(24), location=W(x, 46))
        ob = bpy.context.active_object
        ob.rotation_euler = (math.radians(-90), 0, 0)
        ob.data.materials.append(MAT["Ivory"])
        bpy.ops.object.shade_smooth()
    drop(50, 74, 18)


# --- symptoms
@icon("nausea")
def _():
    pts = []
    for i in range(70):
        a = i / 70 * math.pi * 4.2
        r = 4 + i * 0.52
        pts.append((50 + math.cos(a) * r, 50 + math.sin(a) * r))
    tube(pts, 3.6, taper=[0.5 + 0.5 * i / 69 for i in range(70)])


@icon("coughing")
def _():
    head_bust()
    for (x, y, r) in ((80, 42, 3.4), (88, 50, 2.8), (82, 56, 2.4), (92, 40, 2.2)):
        sphere(x, y, r)


@icon("rash")
def _():
    m = Meta()
    m.ell(50, 52, 38, 34, 10)
    for (x, y, r) in ((38, 42, 5), (58, 38, 4), (62, 58, 6), (42, 62, 4.5), (52, 50, 4), (30, 54, 3.4), (68, 46, 3.4)):
        sphere(x, y, r, z=9, mat="Ivory").scale = (1, 1, 0.6)


@icon("insomnia")
def _():
    eye(44, 60, 30)
    torus_arc(78, 26, 12, 3.2, 100, 330)


@icon("symptom_mild")  # cysts
def _():
    for (x, y, r) in ((40, 58, 17), (64, 44, 12), (66, 72, 9), (32, 32, 8)):
        sphere(x, y, r)
        sphere(x - r * 0.3, y - r * 0.3, r * 0.28, z=S(r) * 0.75 * 50, mat="Glass")


@icon("anaemia")
def _():
    drop(50, 44, 40, mat="Glass")
    m = Meta()
    m.ell(50, 66, 17, 7, 13)


@icon("vomiting")
def _():
    head_bust()
    tube([(66, 50), (78, 58), (82, 74), (78, 92)], 4.0, taper=[0.6, 1.0, 1.1, 0.7])


@icon("pneumonia")
def _():
    lungs()
    for (x, y) in ((34, 58), (66, 62), (38, 72), (62, 46)):
        sphere(x, y, 3.0, z=10, mat="Dark")


@icon("sneezing")
def _():
    head_bust()
    for (x, y, r) in ((80, 36, 2.8), (88, 44, 3.4), (82, 52, 2.6), (94, 54, 2.0), (90, 32, 2.0), (96, 40, 1.8)):
        sphere(x, y, r)


@icon("sweating")
def _():
    m = Meta()
    m.ell(50, 34, 36, 12, 14)
    for (x, y, s) in ((30, 60, 13), (52, 70, 15), (72, 58, 12)):
        drop(x, y, s)


@icon("skin_lesions")
def _():
    m = Meta()
    m.ell(50, 64, 42, 22, 10)
    for (x, y, r) in ((34, 62, 6), (56, 70, 7), (70, 58, 5)):
        m.ball(x, y, r, z=S(5) * 50, neg=True)
    sphere(50, 26, 9)


@icon("paranoia")
def _():
    eye(50, 54, 32)
    for a in (-150, -120, -90, -60, -30):
        r = math.radians(a)
        tube([(50 + math.cos(r) * 36, 54 + math.sin(r) * 36), (50 + math.cos(r) * 46, 54 + math.sin(r) * 46)], 3.0)


@icon("seizures")
def _():
    prism([(58, 8), (32, 52), (50, 52), (38, 92), (70, 42), (52, 42), (66, 8)], 8)


@icon("symptom_mid")  # hyper sensitivity
def _():
    sphere(50, 50, 7)
    for R in (18, 30, 42):
        torus_arc(50, 50, R, 2.8, -55, 55)
        torus_arc(50, 50, R, 2.8, 125, 235)


@icon("abscesses")
def _():
    m = Meta()
    m.ell(50, 74, 44, 8, 8)
    m.ball(50, 62, 18)
    sphere(50, 54, 6, z=14, mat="Glass")


@icon("haemophilia")
def _():
    drop(44, 46, 38)
    prism([(70, 62), (78, 62), (78, 70), (86, 70), (86, 78), (78, 78), (78, 86), (70, 86), (70, 78), (62, 78), (62, 70), (70, 70)], 6)


@icon("tumours")
def _():
    m = Meta(res=0.015)
    for (x, y, r) in ((44, 56, 18), (62, 42, 14), (66, 64, 12), (36, 36, 10), (54, 72, 9), (30, 58, 8)):
        m.ball(x, y, r)
    for (x, y, r) in ((50, 48, 5), (40, 62, 4), (60, 58, 4)):
        m.ball(x, y, r, z=S(14) * 50, neg=True)


@icon("fever")
def _():
    m = Meta()
    m.capsule(46, 14, 46, 66, 8)
    m.ball(46, 74, 14)
    tube([(46, 36), (46, 72)], 3.6, "Dark", z=8)
    for y in (24, 34, 44, 54):
        tube([(60, y), (68, y)], 2.0)


@icon("pulm_fibrosis")
def _():
    lungs()
    for k in range(4):
        tube([(26 + k * 4, 48 + k * 8, 9), (38 + k * 4, 42 + k * 8, 9)], 1.6, "Dark")
        tube([(62 + k * 4, 42 + k * 8, 9), (74 + k * 4, 48 + k * 8, 9)], 1.6, "Dark")


@icon("pulm_oedema")
def _():
    lungs()
    for sg in (-1, 1):
        m = Meta("Glass")
        m.ell(50 + sg * 17, 68, 12, 8, 10)


@icon("diarrhoea")
def _():
    pts = []
    for i in range(40):
        t = i / 39
        pts.append((50 + 28 * math.sin(t * math.pi * 3) * (1 - t * 0.25), 12 + t * 74))
    tube(pts, 4.6)


@icon("immune_supp")
def _():
    shield(42, 46, 28)
    shield(64, 58, 22).rotation_euler = (0, 0, math.radians(-14))


@icon("insanity")
def _():
    m = Meta(res=0.015)
    for (x, y, r) in ((36, 46, 14), (50, 38, 15), (64, 46, 14), (42, 58, 13), (58, 58, 13), (30, 56, 10), (70, 56, 10), (50, 50, 12)):
        m.ball(x, y, r)
    tube([(50, 26), (50, 70)], 1.8, "Dark", z=14)
    for (x0, y0, x1, y1) in ((36, 38, 42, 52), (64, 38, 58, 52), (32, 58, 44, 66), (68, 58, 56, 66)):
        tube([(x0, y0, 13), ((x0 + x1) / 2 + 4, (y0 + y1) / 2, 14), (x1, y1, 13)], 1.4, "Dark")
    m2 = Meta()
    m2.capsule(50, 66, 54, 86, 5)


@icon("paralysis")
def _():
    for k in range(6):
        m = Meta()
        y = 14 + k * 13 + (6 if k >= 3 else 0)
        x = 50 + (6 if k >= 3 else 0)
        m.ell(x, y, 12, 5, 6)
    tube([(24, 50), (76, 60)], 2.4, "Dark", z=8)


@icon("internal_haem")
def _():
    m = Meta()
    m.ball(50, 18, 9)
    m.capsule(50, 34, 50, 74, 16)
    drop(50, 56, 16, z=15, mat="Dark")


@icon("systemic_inf")
def _():
    nodes = [(50, 50), (22, 26), (80, 24), (18, 74), (82, 76), (50, 12), (50, 90)]
    for n in nodes[1:]:
        tube([nodes[0], n], 2.0)
    tube([nodes[1], nodes[5]], 1.6); tube([nodes[2], nodes[4]], 1.6); tube([nodes[3], nodes[6]], 1.6)
    for i, n in enumerate(nodes):
        sphere(n[0], n[1], 8 if i == 0 else 5.5)


@icon("skull")  # necrosis
def _():
    m = Meta(res=0.015)
    m.ell(50, 42, 30, 28, 24)
    m.ell(50, 66, 18, 12, 16)
    for x in (38, 62):
        m.ell(x, 46, 9, 8, 12, z=S(18) * 50, neg=True)
    m.ell(50, 60, 4, 5, 8, z=S(18) * 50, neg=True)
    for x in (42, 50, 58):
        m.ell(x, 76, 2.4, 5, 6, z=S(14) * 50, neg=True)


@icon("haem_shock")
def _():
    heart(50, 44, 30)
    drop(50, 80, 14)


@icon("coma")
def _():
    eye(40, 64, 28, open_=False)
    text3d("Z", 70, 36, 22)
    text3d("z", 84, 20, 14)


@icon("apex")  # total organ failure
def _():
    heart(50, 38, 28)
    tube([(6, 82, 6), (34, 82, 6), (40, 68, 6), (48, 94, 6), (56, 82, 6), (94, 82, 6)], 2.6)


# --- abilities
@icon("cold_1")
def _():
    snowflake(50, 48, 36); tier_marks(1)


@icon("cold_2")
def _():
    shield(50, 48, 40, depth=5)
    snowflake(50, 46, 22, w=2.6); tier_marks(2)


@icon("heat_1")
def _():
    sun(50, 48, 18); tier_marks(1)


@icon("heat_2")
def _():
    shield(50, 48, 40, depth=5)
    sphere(50, 46, 12)
    for i in range(8):
        a = math.radians(45 * i)
        sphere(50 + math.cos(a) * 20, 46 + math.sin(a) * 20, 3.0)
    tier_marks(2)


@icon("drug_1")
def _():
    pill(50, 48, 64, 14, -40); tier_marks(1)


@icon("drug_2")
def _():
    pill(42, 54, 50, 11, -40)
    ring(72, 28, 14, 2.8)
    tube([(62, 38), (82, 18)], 2.8)
    tier_marks(2)


@icon("hardening_1")
def _():
    hex_prism(50, 48, 40, depth=7, hole=30)
    helix(34, 66, 48, 9, 2.4); tier_marks(1)


@icon("hardening_2")
def _():
    hex_prism(50, 48, 42, depth=7, hole=35)
    hex_prism(50, 48, 30, depth=5, hole=25)
    helix(38, 62, 48, 7, 2.0); tier_marks(2)


def reshuffle(n):
    helix(14, 86, 48, 15, 3.0)
    torus_arc(50, 48, 38, 2.4, 200, 248)
    torus_arc(50, 48, 38, 2.4, 20, 68)
    tier_marks(n)


@icon("reshuffle_1")
def _():
    reshuffle(1)


@icon("reshuffle_2")
def _():
    reshuffle(2)


@icon("reshuffle_3")
def _():
    reshuffle(3)


def bac_shell(n):
    rod_bacterium(50, 48, 44, 13, -30)
    for k in range(1, n):
        mb = Meta("Glass")
        a = math.radians(-30)
        L = 44 + k * 8
        mb.capsule(50 - math.cos(a) * L / 2, 48 - math.sin(a) * L / 2, 50 + math.cos(a) * L / 2, 48 + math.sin(a) * L / 2, 13 + k * 7)
    tier_marks(n)


@icon("bac_shell_1")
def _():
    bac_shell(1)


@icon("bac_shell_2")
def _():
    bac_shell(2)


@icon("bac_shell_3")
def _():
    bac_shell(3)


def vir_flux(n):
    virus(50, 48, 18, spikes=14)
    for k in range(n):
        R = 38 + k * 6
        torus_arc(50, 48, R, 2.2, 200 + k * 25, 250 + k * 25)
        torus_arc(50, 48, R, 2.2, 20 + k * 25, 70 + k * 25)
    tier_marks(n)


@icon("vir_flux_1")
def _():
    vir_flux(1)


@icon("vir_flux_2")
def _():
    vir_flux(2)


@icon("vir_flux_3")
def _():
    vir_flux(3)


@icon("fun_spore_1")
def _():
    spore(42, 58, 20)
    for (x, y, r) in ((72, 30, 4.5), (82, 44, 3.4), (64, 18, 3)):
        sphere(x, y, r)
    tier_marks(1)


@icon("fun_spore_2")
def _():
    spore(38, 62, 18)
    for (x, y, r) in ((68, 34, 5.5), (82, 46, 4.4), (60, 18, 3.8), (84, 22, 3.4), (74, 60, 3)):
        sphere(x, y, r)
    tier_marks(2)


@icon("fun_eruption")
def _():
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=S(38), radius2=S(12), depth=S(30), location=W(50, 72, 0))
    ob = bpy.context.active_object
    ob.rotation_euler = (math.radians(-90 + 16), 0, 0)
    ob.data.materials.append(MAT["Ivory"])
    bpy.ops.object.shade_smooth()
    for (x, y, r) in ((50, 40, 7), (38, 26, 5), (62, 24, 5), (50, 12, 4), (28, 40, 3.4), (72, 40, 3.4)):
        sphere(x, y, r)


@icon("fun_hardening")
def _():
    shield(50, 50, 40, depth=5)
    spore(50, 48, 15)


# --- parasite and prion
def worm(cx, cy, s, turns=1.0, mat="Ivory"):
    pts = []
    n = 14
    for i in range(n):
        t = i / (n - 1)
        a = t * math.pi * 2 * turns
        r = s * (0.55 - 0.25 * t)
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * 0.8, 0))
    tube(pts, s * 0.10, mat, taper=[1.0 - 0.6 * (i / (n - 1)) for i in range(n)])
    hx, hy = pts[0][0], pts[0][1]
    m = Meta(mat)
    m.ball(hx, hy, s * 0.13)
    for k in (-1, 1):
        tube([(hx + s * 0.05, hy + k * s * 0.06), (hx + s * 0.18, hy + k * s * 0.14), (hx + s * 0.16, hy + k * s * 0.22)], s * 0.025)


@icon("par_hook_1")
def _():
    worm(50, 50, 70); tier_marks(1)


@icon("par_hook_2")
def _():
    worm(46, 52, 62)
    m = Meta()
    m.ell(72, 28, 12, 9, 8)
    tube([(64, 36), (54, 44)], 2.0, "Dark")
    tier_marks(2)


@icon("par_hive")
def _():
    for (x, y, s) in ((36, 40, 34), (64, 40, 34), (50, 66, 34)):
        worm(x, y, s)


def fibril(x0, y0, x1, y1, w=11, twists=2.5, mat="Ivory"):
    n = 30
    for ph in (0.0, math.pi):
        pts = []
        for i in range(n):
            t = i / (n - 1)
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            dx, dy = -(y1 - y0), (x1 - x0)
            L = math.hypot(dx, dy) or 1
            o = math.sin(t * math.pi * 2 * twists + ph) * w
            pts.append((x + dx / L * o, y + dy / L * o, math.cos(t * math.pi * 2 * twists + ph) * w * 0.6))
        tube(pts, 4.4, mat)


@icon("pri_fold_1")
def _():
    fibril(16, 70, 84, 30); tier_marks(1)


@icon("pri_fold_2")
def _():
    fibril(10, 58, 66, 22, w=9)
    fibril(30, 86, 88, 50, w=9)
    tier_marks(2)


@icon("pri_shell")
def _():
    shield(50, 50, 40, depth=5)
    fibril(32, 62, 68, 34, w=7, twists=2)


# ---------------------------------------------------------------- Revenant (Undeath tree)
def jaws(cx, cy, w=30, gap=10, teeth=7, mat="Ivory"):
    """An open bite: upper and lower gum arcs lined with teeth."""
    for sg in (-1, 1):
        pts = [(cx - w + 2 * w * i / 10, cy + sg * (gap + 6 * math.sin(i / 10 * math.pi)) * 0.9) for i in range(11)]
        tube(pts, 5.0, mat)
        for i in range(teeth):
            t = (i + 0.5) / teeth
            x = cx - w * 0.92 + 2 * w * 0.92 * t
            y = cy + sg * (gap + 6 * math.sin(t * math.pi)) * 0.9
            sharp = 1.35 if i in (1, teeth - 2) else 1.0
            m = Meta()
            m.ell(x, y - sg * 5.5 * sharp, 2.6, 4.2 * sharp, 2.6)


def hand_up(cx, cy, s=1.0, mat="Ivory"):
    """A hand clawing upward, fingers splayed."""
    m = Meta(mat)
    m.ell(cx, cy, 10 * s, 11 * s, 6 * s)
    m.capsule(cx, cy + 8 * s, cx, cy + 30 * s, 6.5 * s)
    for ang, ln in ((-38, 14), (-14, 19), (6, 20), (26, 17)):
        a = math.radians(ang - 90)
        x0, y0 = cx + math.cos(a) * 7 * s, cy + math.sin(a) * 8 * s
        x1, y1 = cx + math.cos(a) * (8 + ln) * s, cy + math.sin(a) * (8 + ln) * s
        m.capsule(x0, y0, x1, y1, 2.8 * s)
        m.ball(x1 + math.cos(a + 0.5) * 3 * s, y1 + math.sin(a + 0.5) * 3 * s, 2.3 * s)
    m.capsule(cx - 9 * s, cy + 2 * s, cx - 19 * s, cy - 6 * s, 3.0 * s)


def gravestone(cx, cy, w=22, h=30, tilt=0.0, z=0.0):
    pts = []
    for i in range(11):
        a = math.pi * i / 10
        pts.append((cx + math.cos(a) * w / 2, cy - h / 2 + w / 2 - math.sin(a) * w / 2))
    pts += [(cx - w / 2, cy + h / 2), (cx + w / 2, cy + h / 2)]
    ob = prism(pts[::-1] if False else pts, 7, z=z)
    ob.rotation_euler[2] = math.radians(tilt)
    tube([(cx - w * 0.22, cy - h * 0.1, 4.5 + z), (cx + w * 0.22, cy - h * 0.1, 4.5 + z)], 1.4, "Dark")
    tube([(cx, cy - h * 0.28, 4.5 + z), (cx, cy + h * 0.12, 4.5 + z)], 1.4, "Dark")
    return ob


def bone(x0, y0, x1, y1, r=5.0, mat="Ivory"):
    m = Meta(mat)
    m.capsule(x0, y0, x1, y1, r)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    for (x, y) in ((x0, y0), (x1, y1)):
        m.ball(x + nx * r * 0.9, y + ny * r * 0.9, r * 1.15)
        m.ball(x - nx * r * 0.9, y - ny * r * 0.9, r * 1.15)


def skull(cx, cy, s=1.0, jaw=True):
    m = Meta()
    m.ell(cx, cy - 4 * s, 20 * s, 19 * s, 17 * s)
    m.ell(cx, cy + 12 * s, 13 * s, 9 * s, 12 * s)
    if jaw:
        m.ell(cx, cy + 22 * s, 10 * s, 5 * s, 9 * s)
    for sg in (-1, 1):
        sphere(cx + sg * 8 * s, cy + 4 * s, 5.4 * s, z=12 * s, mat="Dark", sz=0.6)
    sphere(cx, cy + 13 * s, 2.6 * s, z=12 * s, mat="Dark", sy=1.4, sz=0.6)


def walker(cx, cy, s=1.0, lean=6.0, mat="Ivory"):
    """A shambling figure: hunched body, arms reaching forward."""
    sphere(cx + lean * s * 0.7, cy - 21 * s, 6.2 * s, z=2 * s, mat=mat)
    m = Meta(mat)
    m.capsule(cx + lean * s * 0.4, cy - 12 * s, cx, cy + 6 * s, 6 * s)
    m.capsule(cx, cy + 6 * s, cx - 5 * s, cy + 22 * s, 3.4 * s)
    m.capsule(cx, cy + 6 * s, cx + 5 * s, cy + 22 * s, 3.4 * s)
    m.capsule(cx + lean * s * 0.3, cy - 9 * s, cx + 15 * s, cy - 10 * s, 2.8 * s)
    m.capsule(cx + lean * s * 0.3, cy - 6 * s, cx + 14 * s, cy - 4 * s, 2.8 * s)


@icon("rev_hunger_1")
def _():
    jaws(50, 46); tier_marks(1)


@icon("rev_hunger_2")
def _():
    jaws(50, 46, w=33, gap=12, teeth=8); tier_marks(2)


@icon("rev_frenzy")
def _():
    jaws(42, 54, w=26, gap=9, teeth=6)
    for i in range(3):
        tube([(56 + i * 9, 14), (66 + i * 9, 34), (72 + i * 9, 50)], 2.6, taper=[0.3, 1.0, 0.25])


@icon("rev_carrier_bite")
def _():
    m = Meta()
    m.capsule(12, 66, 84, 40, 13)
    for i in range(8):
        a = math.radians(i * 45)
        sphere(48 + math.cos(a) * 12, 53 + math.sin(a) * 7, 2.6, z=11, mat="Dark", sz=0.6)
    drop(62, 76, 14)


@icon("rev_restless")
def _():
    prism([(12, 74), (88, 74), (92, 90), (8, 90)], 10)
    hand_up(50, 52, 1.0)


@icon("rev_quickening")
def _():
    prism([(12, 76), (88, 76), (92, 90), (8, 90)], 10)
    hand_up(42, 54, 0.9)
    for i, R in enumerate((28, 36)):
        torus_arc(42, 44, R, 1.8, -70, 10, z=4)


@icon("rev_unquiet_graves")
def _():
    prism([(8, 76), (92, 76), (94, 90), (6, 90)], 10)
    gravestone(40, 50, 30, 40, tilt=8)
    hand_up(72, 58, 0.7)


@icon("rev_mass_graves")
def _():
    prism([(4, 74), (96, 74), (98, 90), (2, 90)], 10)
    for (x, y, t) in ((22, 54, 10), (50, 46, -4), (78, 54, -12)):
        gravestone(x, y, 20, 28, tilt=t)


@icon("rev_rigor")
def _():
    bone(22, 72, 78, 28, r=6.0)


@icon("rev_ironbone")
def _():
    shield(50, 50, 40, depth=5)
    bone(28, 66, 72, 34, r=5.0)


@icon("rev_embalmed")
def _():
    m = Meta()
    m.capsule(50, 14, 50, 86, 14)
    pts = []
    for i in range(60):
        t = i / 59
        a = t * math.pi * 2 * 6.5
        pts.append((50 + math.cos(a) * 14.5, 16 + 68 * t, math.sin(a) * 14.5))
    tube(pts, 2.3)


@icon("rev_lazarus")
def _():
    heart(50, 44, 30)
    tube([(6, 80), (30, 80), (36, 72), (40, 86), (44, 80), (94, 80)], 2.4, "Dark", z=20)


@icon("rev_horde")
def _():
    for (x, y, s) in ((24, 46, 0.7), (48, 40, 0.75), (72, 46, 0.7), (36, 66, 0.8), (62, 66, 0.8)):
        walker(x, y, s)


@icon("rev_pack")
def _():
    for (x, y, s) in ((26, 58, 0.9), (50, 50, 1.0), (74, 58, 0.9)):
        walker(x, y, s, lean=9)
    eye(50, 16, 9)


@icon("rev_ghost_ships")
def _():
    prism([(12, 58), (88, 58), (76, 76), (24, 76)], 14)
    tube([(50, 58), (50, 14)], 2.4)
    prism([(52, 18), (76, 30), (52, 44)], 3, z=2)
    skull(34, 44, 0.45)
    for i in range(3):
        tube([(6 + i * 30, 86), (16 + i * 30, 82), (26 + i * 30, 86)], 2.0)


@icon("rev_silent")
def _():
    skull(50, 46, 1.25, jaw=False)


@icon("rev_dead_tide")
def _():
    pts = [(6, 82), (24, 74), (44, 56), (60, 34), (74, 26), (86, 32), (82, 42)]
    tube(pts, 6.0, taper=[1.0, 1.4, 1.6, 1.4, 1.1, 0.8, 0.5])
    for (x, y) in ((22, 64), (36, 54), (48, 42), (60, 30), (72, 20)):
        sphere(x, y - 4, 5.0, z=10)
        tube([(x + 3, y - 2, 10), (x + 10, y - 9, 12)], 1.8)


def main():
    import json
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    nodes = json.load(open(os.path.join(root, "data/upgrades/evolution_tree.json"), encoding="utf-8"))["nodes"]
    names = sorted({n["icon"] for n in nodes if n.get("icon")})
    done = 0
    for nm in names:
        if ONLY and nm not in ONLY:
            continue
        reset_scene()
        m, d, g = make_materials()
        MAT["Ivory"], MAT["Dark"], MAT["Glass"] = m, d, g
        if nm in R:
            R[nm]()
        else:
            virus(50, 50, 22)
        bpy.context.scene.render.filepath = os.path.join(WORK, nm + ".png")
        bpy.ops.render.render(write_still=True)
        done += 1
        print("rendered", nm, flush=True)
    print("icons rendered:", done)


main()
