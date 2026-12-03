"""Shared Blender helpers for the symptom-tape scenes: meshes with metre UVs, crunchy materials, lights, flicker.

Imported by tape_scene.py / tape_sets.py inside Blender (the tools/tapes folder is put on sys.path).
"""

import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

TEX_DIR = ""          # set by tape_scene.py
FRAMES = 150          # set by tape_scene.py (scene length, used for flicker keys)
_MATS = {}
_IMGS = {}
FLICKER = []          # (light or None, material or None, base, kind, amount, seed)
LIGHT_SCALE = 1.0     # global exposure trims set per tape (camcorder footage is underlit)
AMBIENT_SCALE = 1.0
TEX_SUB = {}          # texture name swaps for a whole spec file (set by tape_scene.py from "tex_sub")


def reset_cache():
    _MATS.clear()
    _IMGS.clear()
    FLICKER.clear()


def col():
    return bpy.context.scene.collection


def rad(v):
    return [math.radians(a) for a in v]


# ------------------------------------------------------------------ images / materials
def image(name, closest=True, size=None):
    name = TEX_SUB.get(name, name)
    key = (name, size)
    if key in _IMGS:
        return _IMGS[key]
    img = bpy.data.images.load(os.path.join(TEX_DIR, name), check_existing=True)
    if size and tuple(img.size) != tuple(size):
        img = img.copy()
        img.scale(*size)
    _IMGS[key] = img
    return img


def _sock(node, name, kind=None):
    for s in node.inputs:
        if s.name == name and (kind is None or s.type == kind):
            return s
    raise KeyError(f"{node.bl_idname} has no input {name}/{kind}")


def _out(node, name, kind=None):
    for s in node.outputs:
        if s.name == name and (kind is None or s.type == kind):
            return s
    raise KeyError(f"{node.bl_idname} has no output {name}/{kind}")


def mat(name, color=(0.8, 0.8, 0.8), tex=None, tile=1.0, rough=0.8, metal=0.0, spec=0.35, emit=None, emit_strength=0.0,
        tex_emit=False, alpha=None, tex_alpha=False, clip=False, uv_fixed=False):
    """Principled material. `tex` tiles every `tile` metres (box/quad UVs are in metres) unless uv_fixed."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    _sock(bsdf, "Roughness").default_value = rough
    _sock(bsdf, "Metallic").default_value = metal
    try:
        _sock(bsdf, "Specular IOR Level").default_value = spec
    except KeyError:
        pass
    base = _sock(bsdf, "Base Color")
    base.default_value = (*color, 1.0)
    if tex:
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = image(tex)
        tn.interpolation = "Closest"
        if not uv_fixed:
            mp = nt.nodes.new("ShaderNodeMapping")
            tc = nt.nodes.new("ShaderNodeTexCoord")
            s = 1.0 / tile
            _sock(mp, "Scale").default_value = (s, s, s)
            nt.links.new(_out(tc, "UV"), _sock(mp, "Vector"))
            nt.links.new(_out(mp, "Vector"), _sock(tn, "Vector"))
        if color != (0.8, 0.8, 0.8):
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            _sock(mix, "Factor", "VALUE").default_value = 1.0
            nt.links.new(_out(tn, "Color"), _sock(mix, "A", "RGBA"))
            _sock(mix, "B", "RGBA").default_value = (*color, 1.0)
            nt.links.new(_out(mix, "Result", "RGBA"), base)
        else:
            nt.links.new(_out(tn, "Color"), base)
        if tex_emit:
            nt.links.new(_out(tn, "Color"), _sock(bsdf, "Emission Color"))
        if tex_alpha:
            nt.links.new(_out(tn, "Alpha"), _sock(bsdf, "Alpha"))
    if emit is not None:
        _sock(bsdf, "Emission Color").default_value = (*emit, 1.0)
    if emit is not None or tex_emit:
        _sock(bsdf, "Emission Strength").default_value = emit_strength
    if alpha is not None:
        _sock(bsdf, "Alpha").default_value = alpha
    if alpha is not None or tex_alpha:
        try:
            m.surface_render_method = "BLENDED" if not clip else "DITHERED"
        except Exception:
            m.blend_method = "BLEND"
        m.use_backface_culling = False
    _MATS[name] = m
    return m


def emission_socket(m):
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    return _sock(bsdf, "Emission Strength")


# ------------------------------------------------------------------ meshes
def _finish(name, bm, m, loc, rot, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    col().objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rad(rot)
    if m:
        me.materials.append(m)
    return ob


def _metre_uvs(bm, off):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            c = lp.vert.co + off
            if ax == 0:
                lp[uv].uv = (c.y * (1 if n.x > 0 else -1), c.z)
            elif ax == 1:
                lp[uv].uv = (c.x * (-1 if n.y > 0 else 1), c.z)
            else:
                lp[uv].uv = (c.x, c.y)


def box(name, size, loc, m, rot=(0, 0, 0), world_uv=True):
    """Axis box of `size` (x, y, z) metres centred at `loc`."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.normal_update()
    _metre_uvs(bm, Vector(loc) if world_uv else Vector())
    return _finish(name, bm, m, loc, rot)


def slab(name, x0, x1, y0, y1, z0, z1, m, world_uv=True):
    return box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, world_uv=world_uv)


def quad(name, w, h, loc, m, rot=(90, 0, 0), flip_u=False):
    """Flat w x h quad with 0..1 UVs. Default rot stands it up facing -Y (readable from a camera at -Y)."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.verify()
    for lp, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = ((1 - u) if flip_u else u, v)
    return _finish(name, bm, m, loc, rot)


def cyl(name, r, h, loc, m, seg=8, rot=(0, 0, 0), r2=None, caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2,
                          depth=h)
    bm.normal_update()
    _metre_uvs(bm, Vector())
    return _finish(name, bm, m, loc, rot, smooth=seg >= 10)


def ball(name, r, loc, m, subdiv=1, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    bm.normal_update()
    _metre_uvs(bm, Vector())
    return _finish(name, bm, m, loc, (0, 0, 0), smooth=subdiv >= 2)


def pleated(name, x0, y0, x1, y1, z0, z1, folds, depth, m):
    """Hanging curtain between two floor points: a zig-zag strip."""
    bm = bmesh.new()
    n = folds * 2
    top, bot = [], []
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    for i in range(n + 1):
        t = i / n
        o = depth * (1 if i % 2 else -1) * 0.5
        x, y = x0 + dx * t + nx * o, y0 + dy * t + ny * o
        bot.append(bm.verts.new((x, y, z0)))
        top.append(bm.verts.new((x, y, z1)))
    uv = bm.loops.layers.uv.verify()
    for i in range(n):
        f = bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
        for lp, (u, v) in zip(f.loops, ((i, z0), (i + 1, z0), (i + 1, z1), (i, z1))):
            lp[uv].uv = (u * L / n, v)
    bm.normal_update()
    return _finish(name, bm, m, (0, 0, 0), (0, 0, 0))


# ------------------------------------------------------------------ room shell
def room(x0, x1, y0, y1, h, floor_m, wall_m, ceil_m, low_m=None, low_h=1.0, skirting=None, open_walls=()):
    slab("floor", x0, x1, y0, y1, -0.05, 0.0, floor_m)
    slab("ceiling", x0, x1, y0, y1, h, h + 0.05, ceil_m)
    t = 0.05
    walls = {"back": (x0, x1, y1, y1 + t), "front": (x0, x1, y0 - t, y0), "left": (x0 - t, x0, y0, y1),
             "right": (x1, x1 + t, y0, y1)}
    for k, (a, b, c, d) in walls.items():
        if k in open_walls:
            continue
        if low_m:
            slab(f"wall_{k}_low", a, b, c, d, 0, low_h, low_m)
            slab(f"wall_{k}", a, b, c, d, low_h, h, wall_m)
        else:
            slab(f"wall_{k}", a, b, c, d, 0, h, wall_m)
        if skirting:
            e = 0.02
            if k == "back":
                slab(f"skirt_{k}", a, b, c - e, c, 0, 0.1, skirting)
            elif k == "front":
                slab(f"skirt_{k}", a, b, d, d + e, 0, 0.1, skirting)
            elif k == "left":
                slab(f"skirt_{k}", b, b + e, c, d, 0, 0.1, skirting)
            else:
                slab(f"skirt_{k}", a - e, a, c, d, 0, 0.1, skirting)


# ------------------------------------------------------------------ lights
def light(name, kind, loc, color, energy, size=0.1, size_y=None, rot=(0, 0, 0), spot=None, shadow=True):
    ld = bpy.data.lights.new(name, kind)
    ld.color = color
    energy = energy * LIGHT_SCALE
    ld.energy = energy
    if kind == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = size
        ld.size_y = size_y if size_y is not None else size
    elif kind in ("POINT", "SPOT"):
        ld.shadow_soft_size = size
    if kind == "SPOT" and spot:
        ld.spot_size = math.radians(spot)
        ld.spot_blend = 0.6
    try:
        ld.use_shadow = shadow
    except Exception:
        pass
    ob = bpy.data.objects.new(name, ld)
    col().objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rad(rot)
    return ob


def fluoro(name, loc, length=1.2, width=0.3, energy=90.0, color=(0.92, 1.0, 0.96), flicker=0.0, dead=False, seed=0,
           axis="x"):
    """Ceiling tube fixture: emissive panel + downward area light. flicker 0..1 = how sick the tube is."""
    em = mat(f"{name}_tube", color=(0.9, 0.9, 0.9), emit=color, emit_strength=0.0 if dead else 6.0, rough=0.4)
    sx, sy = (length, width) if axis == "x" else (width, length)
    box(f"{name}_panel", (sx, sy, 0.04), loc, em)
    box(f"{name}_rim", (sx + 0.06, sy + 0.06, 0.02), (loc[0], loc[1], loc[2] + 0.025), mat("fixture", (0.75, 0.75, 0.72)))
    lo = light(name, "AREA", (loc[0], loc[1], loc[2] - 0.03), color, 0.0 if dead else energy, size=sx, size_y=sy)
    if flicker > 0 and not dead:
        FLICKER.append((lo, em, energy * LIGHT_SCALE, "tube", flicker, seed))
    return lo


def lamp(name, loc, color=(1.0, 0.72, 0.42), energy=60.0, shade_r=0.18, shade_h=0.22, shade_col=(0.9, 0.8, 0.6), seed=0,
         flicker=0.0):
    sm = mat(f"{name}_shade", color=shade_col, emit=color, emit_strength=2.2, rough=0.9)
    cyl(f"{name}_shade", shade_r, shade_h, loc, sm, seg=10, r2=shade_r * 0.62)
    lo = light(name, "POINT", loc, color, energy, size=0.12)
    if flicker > 0:
        FLICKER.append((lo, sm, energy * LIGHT_SCALE, "lamp", flicker, seed))
    return lo


def apply_flicker(frames):
    """Key light energy + emissive strength per frame. 'tube': stutters with dropouts; 'lamp': gentle wobble;
    'tv': fast random brightness (CRT glow)."""
    for lo, m, base, kind, amt, seed in FLICKER:
        r = random.Random(seed * 7919 + 13)
        es = emission_socket(m) if m else None
        e_base = es.default_value if es else 0.0
        out_burst = 0
        for f in range(0, frames + 2):
            if kind == "tube":
                if out_burst > 0:
                    k = r.choice((0.05, 0.25, 0.1, 0.6))
                    out_burst -= 1
                else:
                    k = 1.0 - amt * 0.08 * r.random()
                    if r.random() < 0.035 * amt:
                        out_burst = r.randint(2, 7)
            elif kind == "tv":
                k = 0.65 + 0.35 * r.random() if r.random() < 0.9 else 0.3 + r.random() * 0.3
                k = 1.0 - amt + amt * k
            else:
                k = 1.0 - amt * (0.15 * (0.5 + 0.5 * math.sin(f * 0.31 + seed)) + 0.1 * r.random())
            if lo:
                lo.data.energy = base * k
                lo.data.keyframe_insert("energy", frame=f)
            if es:
                es.default_value = e_base * k
                es.keyframe_insert("default_value", frame=f)
        for fc_owner in ([lo.data] if lo else []) + ([m.node_tree] if m else []):
            ad = fc_owner.animation_data
            if ad and ad.action:
                for fc in _fcurves(ad.action):
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"


def _fcurves(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
        return out


def world(color, strength):
    w = bpy.data.worlds.new("world")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (*color, 1.0)
    bg.inputs[1].default_value = strength * AMBIENT_SCALE
    return w
