"""Sets for the real-history newsreel films of 1919-1922 (hi_* in tapes_hist_1919.json). Registered in tape_sets.py.

Same conventions as tape_sets.py: metres, floor at z=0, the camera usually at -Y looking toward +Y. Every builder
returns anchors with a "post" hook (tape_scene calls it once the people and the camera exist) that dresses the people
in period clothes (hats, frock-coat tails, long skirts, sashes, flying helmets, recoloured cloth), duplicates them into
crowds and columns (clones share the mesh and the baked action, optionally shifted in time), and adds the props that
follow them (banner poles, an axe, a candle). Cheap card-figures ("mannequins") fill the far crowd.

Per-person keys read here (spec / each "extras" entry, ignored by tape_scene): "outfit": {"hat": kind, "coat": [r,g,b],
"tails": rgb, "skirt": rgb, "sash": rgb, "helmet": 1, "scale": s, "hold": {...}}.
set_opts keys shared by all sets: "clones", "mannequins", "crowd_rows", "flags", "hats_fly".
"""

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import tape_lib as _TL
from tape_lib import FLICKER, ball, box, cyl, light, mat, quad, slab, world
import tape_sets_1919 as W1


def _frames():
    return _TL.FRAMES


def _constant(ob, path=None):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in _TL._fcurves(ad.action):
            if path is None or fc.data_path == path:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def _linear(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in _TL._fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def _empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    _TL.col().objects.link(e)
    e.location = loc
    return e


def _keyed(keys, f, default=0.0):
    if not keys:
        return default
    if f <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= f <= b:
            u = (f - a) / max(1e-6, b - a)
            u = u * u * (3 - 2 * u)
            if isinstance(va, (list, tuple)):
                return [x + (y - x) * u for x, y in zip(va, vb)]
            return va + (vb - va) * u
    return keys[-1][1]


# ------------------------------------------------------------------ meshes
def lathe(name, prof, m, seg=12, sy=1.0, a0=0.0, a1=360.0, loc=(0, 0, 0)):
    """Revolve a profile [(radius, z), ...] about Z (y squashed by `sy`; a partial sweep a0..a1 degrees leaves a gap)."""
    bm = bmesh.new()
    full = abs(a1 - a0) >= 359.9
    n = seg if full else seg + 1
    angs = [math.radians(a0 + (a1 - a0) * i / seg) for i in range(n)]
    rings = []
    for (r, z) in prof:
        if r < 1e-5:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(a), r * sy * math.sin(a), z)) for a in angs])
    uv = bm.loops.layers.uv.verify()
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for j in range(seg):
            k = (j + 1) % n if full else j + 1
            if len(A) == 1 and len(B) == 1:
                continue
            if len(A) == 1:
                f = bm.faces.new((A[0], B[k], B[j]))
            elif len(B) == 1:
                f = bm.faces.new((A[j], A[k], B[0]))
            else:
                f = bm.faces.new((A[j], A[k], B[k], B[j]))
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co.x + lp.vert.co.y, lp.vert.co.z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    ob.location = loc
    me.materials.append(m)
    return ob


def tube(name, pts, r, m, seg=6):
    """A thin round rod through a list of points (wire, cable, rope)."""
    obs = []
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b)
        ob = cyl(name, r, max(1e-4, (b - a).length), (a + b) / 2, m, seg=seg)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
        obs.append(ob)
    return obs


def join(obs, name, origin=None):
    """Merge parts into one mesh object without operators (bpy.ops.object.join gets slow in a full scene). Parts must
    be unparented; the result sits at `origin` (default the world origin) with no rotation, geometry baked in."""
    obs = [o for o in obs if o is not None]
    if not obs:
        return None
    o0 = Vector(origin) if origin is not None else Vector()
    bm = bmesh.new()
    mats = []
    for o in obs:
        me = o.data.copy()
        me.transform(Matrix.Translation(-o0) @ o.matrix_basis)
        idx = []
        for mt in o.data.materials:
            if mt not in mats:
                mats.append(mt)
            idx.append(mats.index(mt))
        nf = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[nf:]:
            f.material_index = idx[f.material_index] if f.material_index < len(idx) else 0
        bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for mt in mats:
        out.materials.append(mt)
    base = obs[0]
    old = base.data
    base.data = out
    base.name = name
    base.location = o0
    base.rotation_mode = "XYZ"
    base.rotation_euler = (0, 0, 0)
    base.scale = (1, 1, 1)
    for o in obs[1:]:
        od = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if od and od.users == 0:
            bpy.data.meshes.remove(od)
    if old and old.users == 0:
        bpy.data.meshes.remove(old)
    return base


def arch_panel(name, w, h, m, depth=0.0, seg=10):
    """A flat round-headed panel (a mirror or window) in the XZ plane facing -Y, bottom centre at the origin, 0..1 UVs."""
    bm = bmesh.new()
    r = w / 2
    pts = [(-r, 0.0), (r, 0.0)]
    for i in range(seg + 1):
        a = math.pi * i / seg
        pts.append((r * math.cos(a), h - r + r * math.sin(a)))
    pts = [(-r, 0.0), (r, 0.0)] + pts[2:]
    vs = [bm.verts.new((x, 0.0, z)) for x, z in pts]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.verify()
    for lp in f.loops:
        lp[uv].uv = ((lp.vert.co.x + r) / w, lp.vert.co.z / h)
    if f.normal.y > 0:
        f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    me.materials.append(m)
    return ob


# ------------------------------------------------------------------ materials
def M_felt(c=(0.035, 0.032, 0.03)):
    return mat(f"h19_felt_{c}", c, rough=0.95, spec=0.1)


def M_tex(name, tile=1.0, color=(0.8, 0.8, 0.8), rough=0.85, **k):
    return mat(f"h19m_{name}_{tile}_{color}", color, tex=name, tile=tile, rough=rough, **k)


def M_card(name, rough=0.85, **k):
    return mat(f"h19c_{name}", tex=name, uv_fixed=True, rough=rough, **k)


def mirror_mat(name="h19_mirror", dim=0.62):
    """Old silvered glass in gilt glazing bars: metallic and glossy where the mask is white, gilt where it is black."""
    if name in _TL._MATS:
        return _TL._MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = _TL.image("h19_mirror_mask.png", closest=False)
    tn.interpolation = "Linear"
    gl = nt.nodes.new("ShaderNodeTexImage")
    gl.image = _TL.image("h19_mirror_glass.png")
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(tn.outputs["Color"], _TL._sock(mix, "Factor", "VALUE"))
    _TL._sock(mix, "A", "RGBA").default_value = (0.62, 0.46, 0.2, 1.0)        # gilt bars
    sc = nt.nodes.new("ShaderNodeMix")
    sc.data_type = "RGBA"
    sc.blend_type = "MULTIPLY"
    _TL._sock(sc, "Factor", "VALUE").default_value = 1.0
    nt.links.new(gl.outputs["Color"], _TL._sock(sc, "A", "RGBA"))
    _TL._sock(sc, "B", "RGBA").default_value = (dim, dim, dim * 0.96, 1.0)
    nt.links.new(_TL._out(sc, "Result", "RGBA"), _TL._sock(mix, "B", "RGBA"))
    nt.links.new(_TL._out(mix, "Result", "RGBA"), _TL._sock(bsdf, "Base Color"))
    _TL._sock(bsdf, "Metallic").default_value = 1.0
    rr = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(tn.outputs["Color"], _TL._sock(rr, "Value", "VALUE"))
    _TL._sock(rr, "To Min", "VALUE").default_value = 0.42
    _TL._sock(rr, "To Max", "VALUE").default_value = 0.06
    nt.links.new(_TL._out(rr, "Result", "VALUE"), _TL._sock(bsdf, "Roughness"))
    _TL._MATS[name] = m
    return m


# ------------------------------------------------------------------ people: find, measure, dress
def characters():
    """{name: (root, armature, meshes)} for everyone tape_scene built: "patient", "extra0", ..."""
    out = {}
    for ob in bpy.data.objects:
        if ob.type == "EMPTY" and ob.name.endswith("_root") and not ob.name.endswith("_croot"):
            arm = next((c for c in ob.children if c.type == "ARMATURE"), None)
            if arm is not None:
                out[ob.name[:-5]] = (ob, arm, [c for c in arm.children if c.type == "MESH"])
    return out


def char_specs(spec):
    d = {"patient": spec}
    for i, ex in enumerate(spec.get("extras", [])):
        d[f"extra{i}"] = dict(ex, glb=ex.get("glb", spec["glb"]), char=ex.get("char", spec["char"]))
    return d


def _bone_world_rest(arm, bone):
    b = arm.data.bones[bone]
    return arm.matrix_world @ b.matrix_local


def _parent_bone(ob, arm, bone):
    """Parent `ob` to a bone keeping its current (rest-pose) world transform (as tape_scene.brodie_helmet does)."""
    b = arm.data.bones[bone]
    mat_bone = arm.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))
    wm = ob.matrix_world.copy()
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    ob.matrix_parent_inverse = mat_bone.inverted()
    ob.matrix_world = wm


def head_frame(arm, meshes):
    """Rest-pose crown of the head from the vertices weighted to "Head": top point, centre, radius, height span."""
    pts = []
    for m in meshes:
        gi = m.vertex_groups.find("Head")
        if gi < 0:
            continue
        mw = m.matrix_world
        for v in m.data.vertices:
            for g in v.groups:
                if g.group == gi and g.weight > 0.6:
                    pts.append(mw @ v.co)
                    break
    if not pts:
        h = _bone_world_rest(arm, "Head").translation
        return {"top": h + Vector((0, 0, 0.2)), "c": h, "r": 0.1, "span": 0.24, "zmin": h.z}
    zs = sorted(p.z for p in pts)
    top, span = zs[-1], max(0.12, zs[-1] - zs[0])
    crown = [p for p in pts if p.z > top - span * 0.3]
    cx = sum(p.x for p in crown) / len(crown)
    cy = sum(p.y for p in crown) / len(crown)
    r = max(max(math.hypot(p.x - cx, p.y - cy) for p in crown), 0.075)
    return {"top": Vector((cx, cy, top)), "c": Vector((cx, cy, top - span * 0.5)), "r": r, "span": span, "zmin": zs[0]}


HATS = {
    # profile in head radii (r) and head spans (z from the crown top; negative = down the head); colour; squash y
    "bowler": ([(1.62, -0.30), (1.58, -0.26), (1.12, -0.27), (1.12, -0.10), (1.05, 0.08), (0.82, 0.20), (0.0, 0.24)], (0.03, 0.028, 0.026)),
    "homburg": ([(1.7, -0.31), (1.66, -0.26), (1.1, -0.27), (1.1, 0.08), (0.95, 0.16), (0.5, 0.12), (0.0, 0.15)], (0.06, 0.055, 0.05)),
    "topper": ([(1.55, -0.30), (1.52, -0.26), (1.05, -0.27), (1.0, 0.0), (1.08, 0.38), (0.0, 0.38)], (0.02, 0.02, 0.02)),
    "boater": ([(1.85, -0.27), (1.85, -0.24), (1.08, -0.25), (1.08, 0.02), (0.0, 0.02)], (0.62, 0.55, 0.38)),
    "cap": ([(1.25, -0.22), (1.22, -0.16), (1.15, -0.05), (0.9, 0.04), (0.0, 0.06)], (0.16, 0.14, 0.11)),
    "wide": ([(2.35, -0.25), (2.25, -0.21), (1.15, -0.2), (1.12, 0.04), (0.9, 0.16), (0.0, 0.18)], (0.10, 0.09, 0.08)),
    "wide_pale": ([(2.35, -0.25), (2.25, -0.21), (1.15, -0.2), (1.12, 0.04), (0.9, 0.16), (0.0, 0.18)], (0.68, 0.64, 0.56)),
    "cloche": ([(1.24, -0.33), (1.17, -0.29), (1.14, -0.12), (1.02, 0.03), (0.72, 0.12), (0.0, 0.15)], (0.12, 0.1, 0.09)),
    "flying": ([(1.1, -0.26), (1.15, -0.15), (1.0, 0.04), (0.6, 0.13), (0.0, 0.15)], (0.07, 0.05, 0.035)),
    "peaked": ([(1.1, -0.24), (1.12, -0.05), (1.32, 0.05), (1.3, 0.1), (0.0, 0.1)], (0.06, 0.06, 0.07)),
}


def make_hat(kind, hf, yaw, color=None, name="hat"):
    prof, col = HATS[kind]
    r, span = hf["r"], hf["span"]
    pts = [(rr * r, z * span) for rr, z in prof]
    c = tuple(color) if color else col
    m = mat(f"h19_hat_{kind}_{c}", c, rough=0.9 if kind not in ("topper",) else 0.45, spec=0.15 if kind != "topper" else 0.5)
    sink = {"flying": 0.05, "cloche": 0.06, "cap": 0.04}.get(kind, 0.06) * span
    ob = lathe(name, pts, m, seg=12, sy=1.12, loc=hf["top"] + Vector((0, 0, -sink)))
    if kind not in ("boater", "topper"):
        _smooth(ob)                     # felt crowns read round, not as twelve flat facets
    parts = [ob]
    if kind == "cap" or kind == "peaked":
        # the peak, sticking out over the brow (the person faces -Y before yaw)
        pk = box(name + "_peak", (r * 1.7, r * 0.9, 0.012), hf["top"] + Vector((0, -r * 1.25, -span * (0.2 if kind == "cap" else 0.22))),
                 mat("h19_peak_black", (0.02, 0.02, 0.02), rough=0.4, spec=0.5), rot=(-12, 0, 0))
        parts.append(pk)
    if kind in ("bowler", "homburg", "topper", "boater", "wide", "wide_pale", "cloche"):
        band_c = (0.01, 0.01, 0.01) if kind != "boater" else (0.05, 0.04, 0.06)
        z0 = prof[2][1] * span + 0.012
        band = lathe(name + "_band", [(prof[2][0] * r * 1.02, z0), (prof[2][0] * r * 1.02, z0 + 0.025)],
                     mat(f"h19_band_{band_c}", band_c, rough=0.6), seg=12, sy=1.12, loc=ob.location)
        parts.append(band)
    if kind == "flying":
        # a close leather helmet: the crown above, flaps over the ears and down the back of the neck, the face left
        # open (a partial sweep with the gap at the front, -Y); goggles pushed up on the brow
        fl = lathe(name + "_flaps", [(1.12 * r, -0.2 * span), (1.13 * r, -0.45 * span), (1.06 * r, -0.66 * span)], m, seg=12, sy=1.12,
                   a0=-90 + 62, a1=270 - 62, loc=ob.location)
        parts.append(fl)
        strap = lathe(name + "_strap", [(1.13 * r, -0.13 * span), (1.13 * r, -0.07 * span)], m, seg=12, sy=1.12, loc=ob.location)
        parts.append(strap)
        gm = mat("h19_goggle", (0.75, 0.72, 0.6), rough=0.15, spec=0.9, metal=0.5)
        rim = mat("h19_goggle_rim", (0.1, 0.09, 0.08), rough=0.4, spec=0.4, metal=0.4)
        for s in (-1, 1):
            c = hf["top"] + Vector((s * r * 0.4, -r * 1.06, -span * 0.1))
            parts.append(cyl(name + "_gogrim", r * 0.27, 0.025, c, rim, seg=8, rot=(72, 0, 0)))
            parts.append(cyl(name + "_gog", r * 0.2, 0.03, c + Vector((0, -0.006, 0.002)), gm, seg=8, rot=(72, 0, 0)))
    piv = Vector(hf["top"])
    hat = join(parts, name, origin=piv)
    hat.rotation_euler.z = yaw          # turn with the person (about the crown)
    return hat


def _hips_frame(arm):
    hips = _bone_world_rest(arm, "Hips").translation
    knees = [_bone_world_rest(arm, b).translation for b in ("LeftLeg", "RightLeg") if b in arm.data.bones]
    feet = [_bone_world_rest(arm, b).translation for b in ("LeftFoot", "RightFoot") if b in arm.data.bones]
    kz = sum(k.z for k in knees) / len(knees) if knees else hips.z * 0.5
    fz = sum(k.z for k in feet) / len(feet) if feet else 0.08
    return hips, kz, fz


def make_skirt(arm, yaw, color, name="skirt", hem=None):
    """A long ankle-length skirt from the waist (1919 women's dress over the rig's trousers)."""
    hips, kz, fz = _hips_frame(arm)
    top = hips.z + 0.06
    bot = (hem if hem is not None else fz + 0.03)
    prof = [(0.155, top - hips.z), (0.2, (top + bot) / 2 + 0.1 - hips.z), (0.27, bot - hips.z), (0.0, bot - hips.z + 0.001)]
    prof = [(0.0, top - hips.z)] + prof[:3]
    m = mat(f"h19_skirt_{tuple(color)}", tuple(color), rough=0.95, spec=0.1)
    ob = lathe(name, prof, m, seg=12, sy=0.85, loc=hips)
    ob.rotation_euler.z = yaw
    return ob


def make_tails(arm, yaw, color, name="tails", gap=70.0, flare=0.205, r0=0.17, drop=-0.02):
    """Frock-coat skirts: a dark open-fronted cone from the waist to the knee (gap: the opening at the front, degrees;
    flare: the radius at the hem; drop: the hem below the knee)."""
    hips, kz, fz = _hips_frame(arm)
    top, bot = hips.z + 0.04, kz + drop
    m = mat(f"h19_tails_{tuple(color)}", tuple(color), rough=0.9, spec=0.15)
    # front is -Y (angle -90): leave the opening there
    h = gap / 2
    ob = lathe(name, [(r0, top - hips.z), ((r0 + flare) / 2 + 0.01, (top + bot) / 2 - hips.z), (flare, bot - hips.z)], m, seg=12, sy=0.8,
               a0=-90 + h, a1=270 - h, loc=hips)
    ob.rotation_euler.z = yaw
    return ob


# ---- body-region repaint and small head / neck props, built in the person's own frame (facing -Y)
REGION_BONES = {
    "legs": ("LeftUpLeg", "LeftLeg", "RightUpLeg", "RightLeg"),
    "arms": ("LeftArm", "LeftForeArm", "RightArm", "RightForeArm"),
    "torso": ("Hips", "Spine", "Spine01", "Spine02", "LeftShoulder", "RightShoulder"),
    "head": ("Head", "head_end", "headfront"),
    "neck": ("neck",),
    "feet": ("LeftFoot", "LeftToeBase", "RightFoot", "RightToeBase"),
}


def _local_verts(arm, meshes, groups, thr=0.5):
    """Rest-pose vertices weighted (> thr) to any of `groups`, in the person's root frame (facing -Y)."""
    root = arm.parent
    inv = root.matrix_world.inverted() if root else Matrix()
    out = []
    for m in meshes:
        idx = {m.vertex_groups[g].index for g in groups if g in m.vertex_groups}
        if not idx:
            continue
        mw = inv @ m.matrix_world
        for v in m.data.vertices:
            if any(g.group in idx and g.weight > thr for g in v.groups):
                out.append(mw @ v.co)
    return out


def _place_local(ob, arm, loc=(0, 0, 0)):
    """Move an object built round the origin in the person's frame to its place in the world."""
    root = arm.parent
    R = root.matrix_world if root else Matrix()
    ob.matrix_world = R @ Matrix.Translation(Vector(loc)) @ ob.matrix_basis
    return ob


def _image_of(mt):
    if not mt or not mt.use_nodes:
        return None
    for n in mt.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and any(l.to_socket.name == "Base Color" or l.to_node.type == "MIX" for l in n.outputs[0].links):
            return n.image
    return None


def paint_regions(arm, meshes, paint):
    """Repaint the rig's texture by body region (which bones the faces follow), keeping its shading: "legs", "arms"
    (sleeves right down to the wrist: no bare forearms), "torso", "feet" (shoes or boots): [r, g, b]; "bald": 1 paints
    the hair on the crown the colour of the face."""
    import numpy as np
    root = arm.parent
    inv = root.matrix_world.inverted() if root else Matrix()
    breg = {b: r for r, bones in REGION_BONES.items() for b in bones}
    want = {k for k in ("legs", "arms", "torso", "feet") if paint.get(k)}
    if paint.get("bald"):
        want.add("head")
    hz = None
    if paint.get("bald"):
        hv = _local_verts(arm, meshes, ("Head",), 0.6)
        if hv:
            zs = sorted(p.z for p in hv)
            hz = zs[-1] - (zs[-1] - zs[0]) * 0.36          # the hairline, roughly: paint the crown above it
    masks = {}
    for m in meshes:
        me = m.data
        uvl = me.uv_layers.active
        if uvl is None:
            continue
        gname = {g.index: g.name for g in m.vertex_groups}
        mw = inv @ m.matrix_world
        vreg, vz = [], []
        for v in me.vertices:
            acc = {}
            for g in v.groups:
                r = breg.get(gname.get(g.group))
                if r:
                    acc[r] = acc.get(r, 0.0) + g.weight
            vreg.append(max(acc, key=acc.get) if acc else None)
            vz.append((mw @ v.co).z)
        for poly in me.polygons:
            regs = [vreg[i] for i in poly.vertices]
            r = max(set(regs), key=regs.count)
            if r not in want:
                continue
            if r == "head" and (hz is None or sum(vz[i] for i in poly.vertices) / len(poly.vertices) < hz):
                continue
            mt = me.materials[poly.material_index] if poly.material_index < len(me.materials) else None
            im = _image_of(mt)
            if im is None:
                continue
            W, H = im.size
            key = (im.name, r)
            if key not in masks:
                masks[key] = (im, np.zeros((H, W), bool))
            pts = [(uvl.data[li].uv[0] * W - 0.5, uvl.data[li].uv[1] * H - 0.5) for li in poly.loop_indices]
            _raster_poly(masks[key][1], pts)
    by_img = {}
    for (iname, r), (im, mk) in masks.items():
        by_img.setdefault(iname, (im, []))[1].append((r, mk))
    for iname, (im, lst) in by_img.items():
        W, H = im.size
        px = np.empty(W * H * 4, np.float32)
        im.pixels.foreach_get(px)
        px = px.reshape(H, W, 4)
        r_, g_, b_ = px[..., 0], px[..., 1], px[..., 2]
        mx = np.maximum(np.maximum(r_, g_), b_)
        mn = np.minimum(np.minimum(r_, g_), b_)
        sat = (mx - mn) / np.maximum(mx, 1e-4)
        skin = (r_ >= g_) & (g_ >= b_ * 0.85) & (sat > 0.12) & (sat < 0.75) & (mx > 0.2) & ((r_ - b_) > 0.08)
        lum = 0.3 * r_ + 0.59 * g_ + 0.11 * b_
        for r, mk in lst:
            sel = mk.copy()          # grow the mask a pixel so the island edges don't bleed the old colour
            sel[1:, :] |= mk[:-1, :]
            sel[:-1, :] |= mk[1:, :]
            sel[:, 1:] |= mk[:, :-1]
            sel[:, :-1] |= mk[:, 1:]
            if r == "head":
                tone = px[sel & skin][:, :3]
                if not len(tone):
                    continue
                c = np.median(tone, axis=0)
                hair = sel & ~skin
                k = np.clip(lum[hair] / max(1e-3, float(np.median(lum[sel & skin]))), 0.8, 1.1)
                for ci in range(3):
                    px[..., ci][hair] = c[ci] * k
                continue
            c = paint[r]
            if not sel.any():
                continue
            k = np.clip(lum[sel] / max(1e-3, float(lum[sel].mean())), 0.7, 1.3)
            for ci in range(3):
                px[..., ci][sel] = c[ci] * k
        im.pixels.foreach_set(px.ravel())
        im.update()


def _raster_poly(mask, pts):
    """Fill a convex-ish polygon (pixel coords, a triangle fan) into a boolean mask, numpy only (no PIL in Blender)."""
    import numpy as np
    H, W = mask.shape
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[0], pts[i], pts[i + 1]
        xa, xb = int(max(0, math.floor(min(x0, x1, x2)))), int(min(W - 1, math.ceil(max(x0, x1, x2))))
        ya, yb = int(max(0, math.floor(min(y0, y1, y2)))), int(min(H - 1, math.ceil(max(y0, y1, y2))))
        if xb < xa or yb < ya:
            continue
        yy, xx = np.mgrid[ya:yb + 1, xa:xb + 1].astype(np.float32)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(d) < 1e-9:
            continue
        a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
        b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
        c = 1.0 - a - b
        e = -0.02
        mask[ya:yb + 1, xa:xb + 1] |= (a >= e) & (b >= e) & (c >= e)


def make_collar(arm, meshes, color=(0.92, 0.9, 0.86), name="collar", tie=(0.02, 0.02, 0.02)):
    """A stiff white wing collar round the neck and the white shirt front showing at the top of the coat, a dark tie.
    Returns [(object, bone)]."""
    nv = _local_verts(arm, meshes, ("neck",), 0.5)
    tv = _local_verts(arm, meshes, ("Spine",), 0.5)
    if not nv or not tv:
        return []
    cx = sum(p.x for p in nv) / len(nv)
    cy = sum(p.y for p in nv) / len(nv)
    zs = sorted(p.z for p in nv)
    z0 = zs[int(len(zs) * 0.15)]
    rr = sorted(math.hypot(p.x - cx, p.y - cy) for p in nv)
    r = rr[int(len(rr) * 0.6)]
    white = mat(f"h19_collar_{tuple(color)}", tuple(color), rough=0.55, spec=0.3)
    col = lathe(name, [(r + 0.006, -0.012), (r + 0.012, 0.042)], white, seg=12, sy=0.92)
    _place_local(col, arm, (cx, cy, z0))
    out = [(col, "neck")]
    front = [p for p in tv if abs(p.x - cx) < 0.05 and z0 - 0.22 < p.z < z0 - 0.02]
    if front:
        fy = min(p.y for p in front)
        sh = box(name + "_shirt", (0.085, 0.01, 0.17), (0, 0, 0), white)
        tie_ob = box(name + "_tie", (0.03, 0.012, 0.08), (0, -0.004, 0.035), mat(f"h19_tie_{tuple(tie)}", tuple(tie), rough=0.6))
        s = join([sh, tie_ob], name + "_shirt", origin=Vector((0, 0, 0)))
        _place_local(s, arm, (cx, fy - 0.004, z0 - 0.085))
        out.append((s, "Spine"))
    return out


def make_moustache(arm, meshes, color=(0.035, 0.03, 0.025), name="moustache"):
    hv = _local_verts(arm, meshes, ("Head",), 0.6)
    if not hv:
        return []
    zs = sorted(p.z for p in hv)
    top, span = zs[-1], zs[-1] - zs[0]
    cx = sum(p.x for p in hv) / len(hv)
    face = [p for p in hv if abs(p.x - cx) < 0.03 and top - span * 0.75 < p.z < top - span * 0.4]
    if not face:
        return []
    nose = min(face, key=lambda p: p.y)
    m = mat(f"h19_tash_{tuple(color)}", tuple(color), rough=0.9)
    ob = box(name, (0.062, 0.022, 0.02), (0, 0, 0), m)
    _place_local(ob, arm, (cx, nose.y + 0.016, nose.z - 0.03))
    return [(ob, "Head")]


def _smooth(ob):
    me = ob.data
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return ob


def statue_dress(arm, meshes, o, nm):
    """Turn a person into a guardian statue: glossy black all over, a gold headdress with lappets down to the shoulders,
    a broad gold collar, a gold kilt to the knee. Returns [(object, bone)]."""
    sc_ = tuple(o.get("statue", (0.02, 0.018, 0.016)))
    body = mat(f"h19_statue_{sc_}_{o.get('statue_rough', 0.34)}", sc_, rough=o.get("statue_rough", 0.34), spec=o.get("statue_spec", 0.5))
    for m in meshes:
        for i in range(len(m.data.materials)):
            m.data.materials[i] = body
    g = gold_mat()
    out = []
    hv = _local_verts(arm, meshes, ("Head",), 0.6)
    nv = _local_verts(arm, meshes, ("neck",), 0.5)
    if hv:
        zs = sorted(p.z for p in hv)
        top, span = zs[-1], zs[-1] - zs[0]
        cx = sum(p.x for p in hv) / len(hv)
        crown = [p for p in hv if p.z > top - span * 0.3]
        cy = sum(p.y for p in crown) / len(crown)
        r = max(max(math.hypot(p.x - cx, p.y - cy) for p in crown), 0.08)
        cap = lathe(nm + "_nemes_cap", [(0.0, 0.03), (r * 0.95, 0.02), (r * 1.18, -span * 0.22), (r * 1.2, -span * 0.32)], g, seg=12, sy=1.08)
        lap = lathe(nm + "_nemes", [(r * 1.2, -span * 0.3), (r * 1.25, -span * 0.62), (r * 1.7, -span * 1.0), (r * 2.15, -span * 1.25)],
                    g, seg=12, sy=0.85, a0=-38, a1=218)
        brow = lathe(nm + "_brow", [(r * 1.2, -span * 0.3), (r * 1.22, -span * 0.22)], g, seg=12, sy=1.08)
        n = join([_smooth(cap), _smooth(lap), brow], nm + "_nemes", origin=Vector((0, 0, 0)))
        _place_local(n, arm, (cx, cy, top))
        out.append((n, "Head"))
    if nv:
        cxn = sum(p.x for p in nv) / len(nv)
        cyn = sum(p.y for p in nv) / len(nv)
        z0 = sorted(p.z for p in nv)[int(len(nv) * 0.1)]
        c = lathe(nm + "_broadcollar", [(0.07, 0.01), (0.15, -0.035), (0.215, -0.085), (0.2, -0.1), (0.07, -0.02)], g, seg=14, sy=0.7)
        _place_local(_smooth(c), arm, (cxn, cyn, z0))
        out.append((c, "Spine"))
    hips, kz, fz = _hips_frame(arm)
    root = arm.parent
    hl = (root.matrix_world.inverted() if root else Matrix()) @ hips
    kg = g
    if o.get("kilt_gold"):
        # a deeper, more mirror-like gold for the big kilt: dark until the flame catches it, so the figure stays black-and-gold
        kc, kr, km = o["kilt_gold"]
        kg = mat(f"h19_kilt_gold_{tuple(kc)}_{kr}_{km}", tuple(kc), rough=kr, metal=km, spec=0.9)
    k = lathe(nm + "_kilt", [(0.0, 0.06), (0.165, 0.06), (0.2, (kz - hips.z) * 0.5), (0.25, kz - hips.z + 0.06)], kg, seg=12, sy=0.78)
    apron = box(nm + "_apron", (0.16, 0.02, (hips.z - kz) * 0.9), (0, -0.2, (kz - hips.z) * 0.45 + 0.04), kg)
    apron.rotation_euler.x = math.radians(-8)
    kk = join([_smooth(k), apron], nm + "_kilt", origin=Vector((0, 0, 0)))
    _place_local(kk, arm, hl)
    out.append((kk, "Hips"))
    return out


def make_sash(arm, yaw, color, name="sash", w=0.075):
    """A suffrage sash from the right shoulder to the left hip, across the front and back of the torso."""
    sh = _bone_world_rest(arm, "RightArm").translation if "RightArm" in arm.data.bones else _bone_world_rest(arm, "Spine02").translation
    hp = _bone_world_rest(arm, "LeftUpLeg").translation if "LeftUpLeg" in arm.data.bones else _bone_world_rest(arm, "Hips").translation
    sp = _bone_world_rest(arm, "Spine02").translation
    m = mat(f"h19_sash_{tuple(color)}", tuple(color), rough=0.8, spec=0.2)
    parts = []
    for side, depth in ((-1, 0.115), (1, 0.105)):          # front (-Y) and back
        a = Vector((sh.x * 0.85 + sp.x * 0.15, sp.y + side * depth, sh.z - 0.02))
        b = Vector((hp.x * 1.1 - sp.x * 0.1, sp.y + side * (depth - 0.01), hp.z + 0.06))
        d = b - a
        ob = box(name, (w, 0.012, d.length), (a + b) / 2, m)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = d.to_track_quat("Z", "Y")
        parts.append(ob)
    s = join(parts, name, origin=sp)
    s.rotation_euler.z = yaw
    return s


def make_phones(hf, yaw, name="phones"):
    """Wireless headphones: a thin band over the crown and two black earpieces."""
    c, r = hf["c"], hf["r"]
    band = mat("h19_phones_band", (0.15, 0.15, 0.15), rough=0.4, metal=0.6)
    ear = mat("h19_phones_ear", (0.03, 0.03, 0.03), rough=0.3, spec=0.6)
    parts = []
    pts = []
    for i in range(9):
        a = math.pi * i / 8
        pts.append(Vector((math.cos(a) * r * 1.12, 0.0, math.sin(a) * r * 1.12 + (hf["top"].z - c.z) * 0.15)))
    parts += tube(name + "_band", pts, 0.008, band, seg=4)
    for sx in (-1, 1):
        parts.append(cyl(name + "_ear", 0.045, 0.035, (sx * r * 1.12, 0.0, 0.0), ear, seg=10, rot=(0, 90, 0)))
    ob = join(parts, name, origin=Vector((0, 0, 0)))
    ob.rotation_euler.z = yaw
    ob.location = c
    return ob


def make_rifle(arm, yaw, name="rifle"):
    """A rifle at the slope on the left shoulder (butt in front at elbow height, muzzle up and back), on Spine02. Pair it
    with an IK reach holding the left wrist at the butt."""
    sp = _bone_world_rest(arm, "Spine02").translation
    wood = mat("h19_rifle_wood", (0.3, 0.19, 0.1), rough=0.55)
    steel = mat("h19_rifle_steel", (0.1, 0.1, 0.11), rough=0.4, metal=0.7)
    b = Vector((0.13, -0.17, -0.08))
    d = Vector((0.04, 0.55, 0.9)).normalized()
    parts = tube(name + "_stock", [b, b + d * 0.82], 0.022, wood, seg=5)
    parts += tube(name + "_barrel", [b + d * 0.8, b + d * 1.13], 0.009, steel, seg=4)
    parts.append(box(name + "_butt", (0.04, 0.05, 0.12), b + d * 0.04, wood))
    r = join(parts, name)
    r.data.transform(Matrix.Rotation(yaw, 4, "Z"))
    r.location = sp
    return r


def recolor(meshes, coat=None, keep_warm=True, light_only=True, dark_k=None):
    """Repaint the rig's cloth in its texture: pale, unsaturated cloth (a shirt, a cardigan) becomes `coat`; skin and
    warm tones are kept. dark_k: multiply everything that is not skin by this (a darker suit overall)."""
    import numpy as np
    done = set()
    for m in meshes:
        for ms in m.material_slots:
            mt = ms.material
            if not mt or not mt.use_nodes:
                continue
            for n in mt.node_tree.nodes:
                if n.type != "TEX_IMAGE" or not n.image or n.image.name in done:
                    continue
                if not any(l.to_socket.name == "Base Color" or l.to_node.type == "MIX" for l in n.outputs[0].links):
                    continue
                im = n.image
                done.add(im.name)
                W, H = im.size
                px = np.empty(W * H * 4, np.float32)
                im.pixels.foreach_get(px)
                px = px.reshape(-1, 4)
                r, g, b = px[:, 0], px[:, 1], px[:, 2]
                mx = np.maximum(np.maximum(r, g), b)
                mn = np.minimum(np.minimum(r, g), b)
                sat = (mx - mn) / np.maximum(mx, 1e-4)
                skin = (r >= g) & (g >= b * 0.85) & (sat > 0.12) & (sat < 0.75) & (mx > 0.2) & ((r - b) > 0.08)
                if coat is not None:
                    pale = (~skin) & (sat < 0.28) & ((mx > 0.42) if light_only else (mx > 0.0))
                    lum = (0.3 * r + 0.59 * g + 0.11 * b)
                    k = np.clip(lum / 0.75, 0.5, 1.2)
                    for c in range(3):
                        px[pale, c] = coat[c] * k[pale]
                if dark_k is not None:
                    for c in range(3):
                        px[~skin, c] *= dark_k
                im.pixels.foreach_set(px.ravel())
                im.update()


def tinted_copy(meshes_src, objs, rgb):
    """Give clone objects their own materials multiplied by `rgb` (a crowd that isn't all one coat)."""
    for o in objs:
        for i, ms in enumerate(o.material_slots):
            mt = ms.material
            if not mt:
                continue
            key = f"{mt.name}_t{tuple(round(c, 2) for c in rgb)}"
            nm = bpy.data.materials.get(key)
            if nm is None:
                nm = mt.copy()
                nm.name = key
                nt = nm.node_tree
                bsdf = nt.nodes.get("Principled BSDF")
                base = _TL._sock(bsdf, "Base Color")
                if base.links:
                    src = base.links[0].from_socket
                    mix = nt.nodes.new("ShaderNodeMix")
                    mix.data_type = "RGBA"
                    mix.blend_type = "MULTIPLY"
                    _TL._sock(mix, "Factor", "VALUE").default_value = 1.0
                    nt.links.new(src, _TL._sock(mix, "A", "RGBA"))
                    _TL._sock(mix, "B", "RGBA").default_value = (*rgb, 1.0)
                    nt.links.new(_TL._out(mix, "Result", "RGBA"), base)
            ms.link = "OBJECT"
            ms.material = nm


def dress_people(spec):
    """Hats, coats, skirts and sashes from each person's "outfit"."""
    sc = bpy.context.scene
    sc.frame_set(1)
    people = characters()
    specs = char_specs(spec)
    for nm, (root, arm, meshes) in people.items():
        o = specs.get(nm, {}).get("outfit")
        if not o:
            continue
        if o.get("coat") or o.get("dark"):
            recolor(meshes, tuple(o["coat"]) if o.get("coat") else None, light_only=o.get("light_only", True), dark_k=o.get("dark"))
        arm.data.pose_position = "REST"
        bpy.context.view_layer.update()
        if o.get("paint"):
            paint_regions(arm, meshes, o["paint"])
        yaw = root.matrix_world.to_euler().z
        made = []
        if o.get("statue"):
            made += statue_dress(arm, meshes, o, nm)
        if o.get("collar"):
            made += make_collar(arm, meshes, tuple(o["collar"]), name=f"{nm}_collar")
        if o.get("moustache"):
            made += make_moustache(arm, meshes, tuple(o["moustache"]), name=f"{nm}_tash")
        if o.get("hat"):
            made.append((make_hat(o["hat"], head_frame(arm, meshes), yaw, o.get("hat_color"), name=f"{nm}_hat"), "Head"))
        if o.get("skirt"):
            made.append((make_skirt(arm, yaw, o["skirt"], name=f"{nm}_skirt", hem=o.get("hem")), "Hips"))
        if o.get("frock"):
            # a full frock coat's skirts: nearly closed round the front, flared to just below the knee
            made.append((make_tails(arm, yaw, o["frock"], name=f"{nm}_frock", gap=o.get("frock_gap", 34.0), flare=0.235, r0=0.175,
                                    drop=0.03), "Hips"))
        if o.get("tails"):
            made.append((make_tails(arm, yaw, o["tails"], name=f"{nm}_tails"), "Hips"))
        if o.get("sash"):
            made.append((make_sash(arm, yaw, o["sash"], name=f"{nm}_sash", w=o.get("sash_w", 0.075)), "Spine02"))
        if o.get("rifle"):
            made.append((make_rifle(arm, yaw, name=f"{nm}_rifle"), "Spine02"))
        if o.get("phones"):
            made.append((make_phones(head_frame(arm, meshes), yaw, name=f"{nm}_phones"), "Head"))
        bpy.context.view_layer.update()
        for ob, bone in made:
            _parent_bone(ob, arm, bone)
        arm.data.pose_position = "POSE"
        bpy.context.view_layer.update()
        if o.get("hold"):
            for k, h in enumerate(o["hold"] if isinstance(o["hold"], list) else [o["hold"]]):
                hold_prop(arm, h, nm if k == 0 else f"{nm}_h{k}")


def hold_prop(arm, h, nm):
    """A prop in a hand, parented to the hand bone at the pose of frame `at` (default 1): a raised hat, an axe, a candle.
    h: {"kind": "hat"|"axe"|"candle"|"pole"|"paper", "bone": "RightHand", "off": [x, y, z] world offset from the wrist,
        "rot": [x, y, z] degrees, "hat": kind}"""
    sc = bpy.context.scene
    sc.frame_set(h.get("at", 1))
    bpy.context.view_layer.update()
    bone = h.get("bone", "RightHand")
    pb = arm.pose.bones[bone]
    wrist = arm.matrix_world @ pb.head
    kind = h.get("kind", "hat")
    loc = wrist + Vector(h.get("off", (0, 0, 0.08)))
    if kind == "hat":
        hf = {"top": loc, "r": 0.095, "span": 0.24}
        ob = make_hat(h.get("hat", "bowler"), hf, 0.0, h.get("hat_color"), name=f"{nm}_held")
    elif kind == "axe":
        wood = mat("h19_axe_haft", (0.42, 0.3, 0.16), rough=0.6)
        steel = mat("h19_axe_head", (0.22, 0.22, 0.23), rough=0.35, metal=0.8)
        a = box(f"{nm}_haft", (0.04, 0.04, 0.95), loc + Vector((0, 0, 0.28)), wood)
        b = box(f"{nm}_axehead", (0.26, 0.04, 0.14), loc + Vector((0.09, 0, 0.7)), steel)
        ob = join([a, b], f"{nm}_held", origin=loc)
    elif kind == "candle":
        ob = W1.candle(f"{nm}_candle", (loc.x, loc.y, loc.z), energy=h.get("energy", 30.0), seed=5, flicker=h.get("flicker", 0.7))
        if h.get("spec") is not None or h.get("diffuse") is not None:
            # light the room dimly but let polished gold flash: Eevee's per-light specular / diffuse multipliers
            for k_, v_ in (("specular_factor", h.get("spec")), ("diffuse_factor", h.get("diffuse"))):
                if v_ is not None:
                    try:
                        setattr(ob.data, k_, v_)
                    except Exception as e:
                        print("candle", k_, e)
            if h.get("soft") is not None:
                ob.data.shadow_soft_size = h["soft"]
        if h.get("spot"):
            # throw the flame's light forward only (a wide cone), so the broken edge of a hole it is pushed through stays dim
            deg, blend, rot = h["spot"]
            ob.data.type = "SPOT"
            ob.data.spot_size = math.radians(deg)
            ob.data.spot_blend = blend
            ob.rotation_euler = [math.radians(a) for a in rot]
        if h.get("glow"):
            # a faint all-round glow from the same flame (no highlights), so what is behind the cone isn't pitch black
            gl = light(f"{nm}_candle_glow", "POINT", (loc.x, loc.y, loc.z + 0.12), (1.0, 0.68, 0.34), h["glow"], size=0.05, shadow=True)
            try:
                gl.data.specular_factor = 0.0
            except Exception:
                pass
            FLICKER.append((gl, None, h["glow"] * _TL.LIGHT_SCALE, "lamp", h.get("flicker", 0.7), 5))
        if h.get("wax"):
            wx = bpy.data.objects.get(f"{nm}_candle_wax")
            if wx is not None:
                wx.data.materials[0] = mat(f"h19_wax_{tuple(h['wax'])}", tuple(h["wax"]), rough=0.7)
        if h.get("flame"):
            fl = bpy.data.objects.get(f"{nm}_candle_fl")
            if fl is not None:
                fl.scale = (h["flame"], h["flame"], h["flame"] * 1.8)
                # the bigger flame now wraps the light: it must not shadow it (nor the wick and wax below it)
                for o_ in [fl, bpy.data.objects.get(f"{nm}_candle_wax")]:
                    if o_ is not None:
                        try:
                            o_.visible_shadow = False
                        except Exception:
                            pass
        ob = bpy.data.objects.get(f"{nm}_candle")
        parts = [o for o in bpy.data.objects if o.name.startswith(f"{nm}_candle")]
        piv = _empty(f"{nm}_held", loc)
        for p in parts:
            p.parent = piv
            p.matrix_parent_inverse = Matrix.Translation(-Vector(loc))
        ob = piv
    elif kind == "paper":
        ob = quad(f"{nm}_held", 0.22, 0.28, loc, M_card(h.get("tex", "h19_treaty.png")), rot=(70, 0, 0))
    elif kind == "placard":
        # a card on a stick, held up: the stick runs up from the fist, the card on top
        ln = h.get("len", 1.5)
        stick = cyl(f"{nm}_stick", 0.016, ln, loc + Vector((0, 0, ln / 2 - 0.25)), mat("h19_pole", (0.36, 0.26, 0.15), rough=0.7), seg=5)
        card = quad(f"{nm}_card", h.get("w", 0.7), h.get("h", 0.5), loc + Vector((0, -0.02, ln - 0.25 + h.get("h", 0.5) / 2 - 0.05)),
                    M_card(h.get("tex", "h19_placard_won.png")), rot=(90, 0, h.get("card_yaw", 0.0)))
        ob = join([stick, card], f"{nm}_held", origin=loc)
    elif kind == "pen":
        ob = cyl(f"{nm}_held", h.get("r", 0.006), h.get("len", 0.16), loc, mat("h19_pen_matt", (0.03, 0.025, 0.02), rough=0.65, spec=0.2), seg=6)
    else:   # pole ("bottom": the world height of its foot; "gold": a gilded staff)
        ln = h.get("len", 2.2)
        pm = gold_mat() if h.get("gold") else mat("h19_pole", (0.36, 0.26, 0.15), rough=0.7)
        cz = (h["bottom"] + ln / 2) if h.get("bottom") is not None else loc.z + ln * 0.3
        ob = cyl(f"{nm}_held", h.get("r", 0.018), ln, (loc.x, loc.y, cz), pm, seg=8)
        if h.get("gold"):
            _smooth(ob)
            if h.get("knob"):
                kb = ball(f"{nm}_knob", h["knob"], (loc.x, loc.y, cz + ln / 2), pm, subdiv=2)
                ob = join([ob, _smooth(kb)], f"{nm}_held", origin=loc)
    if h.get("rot"):
        ob.rotation_euler = [math.radians(a) for a in h["rot"]]
    bpy.context.view_layer.update()
    wm = ob.matrix_world.copy()
    mb = arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    ob.matrix_parent_inverse = mb.inverted()
    ob.matrix_world = wm
    return ob


# ------------------------------------------------------------------ crowds
def bake_pose(arm, frames):
    """Bake a person's IK reaches (pose constraints) into a fresh action, so clones (which drop constraints) keep
    the raised arms."""
    from mathutils import Quaternion  # noqa: F401
    sc = bpy.context.scene
    if not any(pb.constraints for pb in arm.pose.bones):
        return
    vals = {pb.name: [] for pb in arm.pose.bones}
    for f in range(1, frames + 1):
        sc.frame_set(f)
        for pb in arm.pose.bones:
            vals[pb.name].append(arm.convert_space(pose_bone=pb, matrix=pb.matrix, from_space="POSE", to_space="LOCAL").copy())
    for pb in arm.pose.bones:
        for c in list(pb.constraints):
            pb.constraints.remove(c)
    act = bpy.data.actions.new(arm.name + "_baked")
    slot = act.slots.new(id_type="OBJECT", name=arm.name)
    cb = act.layers.new("bake").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
    for name, ms in vals.items():
        locs, rots, scls = [], [], []
        prev = None
        for m in ms:
            l, q, s_ = m.decompose()
            if prev is not None and prev.dot(q) < 0:
                q.negate()
            prev = q
            locs.append(l)
            rots.append(q)
            scls.append(s_)
        for dp, arr, n in (("location", locs, 3), ("rotation_quaternion", rots, 4), ("scale", scls, 3)):
            for i in range(n):
                fc = cb.fcurves.new(f'pose.bones["{name}"].{dp}', index=i)
                fc.keyframe_points.add(frames)
                co = []
                for f in range(frames):
                    co += [f + 1, arr[f][i]]
                fc.keyframe_points.foreach_set("co", co)
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
                fc.update()
    arm.animation_data.action = act
    try:
        arm.animation_data.action_slot = slot
    except Exception:
        pass


_LIGHT = {}      # (mesh object name, ratio) -> the decimated rest mesh its clones share (reset per film)
_CSRC = {}       # source person name -> clone context (reset per film)
_CN = [0]        # clone counter (unique root names across "clones" and "crowd")


def _light_mesh(m, ratio=1.0):
    """The source mesh's decimated rest shape baked to plain mesh data (vertex groups kept), shared by its clones: a
    crowd no longer re-runs the low-poly Decimate on every clone every frame. ratio < 1 decimates it further (far crowd)."""
    key = (m.name, round(ratio, 3))
    if key in _LIGHT:
        return _LIGHT[key]
    arms = [md for md in m.modifiers if md.type == "ARMATURE"]
    st = [(md.show_viewport, md.show_render) for md in arms]
    for md in arms:
        md.show_viewport = md.show_render = False
    far = None
    if ratio < 0.999:
        far = m.modifiers.new("far", "DECIMATE")
        far.decimate_type = "COLLAPSE"
        far.ratio = ratio
        far.use_collapse_triangulate = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(m.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    me.name = f"{m.name}_light{key[1]}"
    if far is not None:
        m.modifiers.remove(far)
    for md, (a, b) in zip(arms, st):
        md.show_viewport, md.show_render = a, b
    bpy.context.view_layer.update()
    _LIGHT[key] = me
    return me


def _clone_src(nm, people=None):
    """Everything needed to clone person `nm` (baked once per film)."""
    if nm in _CSRC:
        return _CSRC[nm]
    people = people or characters()
    src = people.get(nm)
    if not src:
        print("clone: no", nm)
        return None
    sc = bpy.context.scene
    root, arm, meshes = src
    bake_pose(arm, _frames())
    sc.frame_set(1)
    bpy.context.view_layer.update()
    ctx = {"nm": nm, "root": root, "arm": arm, "meshes": meshes, "R0": root.matrix_world.copy(), "acts": {}, "hatv": {},
           "attached": [o for o in bpy.data.objects if o.parent == arm and o.parent_type == "BONE"]}
    _CSRC[nm] = ctx
    return ctx


def _hat_variant(ctx, kind):
    """A hidden hat of `kind` fitted to the source's head (parented to its Head bone), for clones to wear instead of
    the source's own: one rig, many hats."""
    if kind in ctx["hatv"]:
        return ctx["hatv"][kind]
    arm, meshes, root = ctx["arm"], ctx["meshes"], ctx["root"]
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    h = make_hat(kind, head_frame(arm, meshes), root.matrix_world.to_euler().z, name=f"{ctx['nm']}_hatv_{kind}")
    bpy.context.view_layer.update()
    _parent_bone(h, arm, "Head")
    arm.data.pose_position = "POSE"
    bpy.context.view_layer.update()
    h.hide_render = True
    ctx["hatv"][kind] = h
    return h


def _clone_one(ctx, x, y, yaw=0.0, shift=0, s=1.0, tint=None, hat=False, ratio=1.0):
    """One clone of ctx's person standing at (x, y) (world, frame 1), turned `yaw` degrees from the source, its action
    delayed `shift` frames, scaled `s`, its materials multiplied by `tint`. hat: False keeps the source's own hat, None
    takes it off, a kind ("bowler", ...) swaps it. ratio < 1: a lighter mesh (far away)."""
    root, arm, R0 = ctx["root"], ctx["arm"], ctx["R0"]
    k = _CN[0]
    _CN[0] += 1
    cr = _empty(f"c{k}_croot")
    cr.parent = root
    want = Matrix.Translation(Vector((x, y, R0.translation.z))) @ Matrix.Rotation(R0.to_euler().z + math.radians(yaw), 4, "Z") @ \
        Matrix.Diagonal((s, s, s, 1.0))
    cr.matrix_parent_inverse = Matrix()
    cr.matrix_basis = R0.inverted() @ want
    a2 = arm.copy()
    _TL.col().objects.link(a2)
    a2.parent = cr
    a2.matrix_parent_inverse = arm.matrix_parent_inverse.copy()
    a2.matrix_basis = arm.matrix_basis.copy()
    for pb in a2.pose.bones:
        for c in list(pb.constraints):
            pb.constraints.remove(c)
    if shift:
        acts = ctx["acts"]
        if shift not in acts:
            act = arm.animation_data.action.copy()
            for fc in _TL._fcurves(act):
                for kp in fc.keyframe_points:
                    kp.co.x += shift
                    kp.handle_left.x += shift
                    kp.handle_right.x += shift
                fc.update()
            acts[shift] = act
        a2.animation_data.action = acts[shift]
        try:
            a2.animation_data.action_slot = acts[shift].slots[0]
        except Exception:
            pass
    objs = []
    for m in ctx["meshes"]:
        m2 = m.copy()
        _TL.col().objects.link(m2)
        m2.data = _light_mesh(m, ratio)
        for md in list(m2.modifiers):
            if md.type == "ARMATURE":
                md.object = a2
            else:
                m2.modifiers.remove(md)        # the low-poly Decimate is baked into the shared mesh
        m2.parent = a2
        m2.matrix_parent_inverse = m.matrix_parent_inverse.copy()
        objs.append(m2)
    own_hat = f"{ctx['nm']}_hat"
    extra = []
    if hat:
        extra.append(_hat_variant(ctx, hat))
    for o in ctx["attached"] + extra:
        if o.name.startswith(f"{ctx['nm']}_hatv_") and o not in extra:
            continue
        if hat is not False and o.name == own_hat:
            continue
        o2 = o.copy()
        o2.hide_render = False
        _TL.col().objects.link(o2)
        o2.parent = a2
        o2.parent_type = "BONE"
        o2.parent_bone = o.parent_bone
        o2.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for ch in o.children:     # candle flames etc.
            c2 = ch.copy()
            if ch.data is not None and ch.type == "LIGHT":
                c2.data = ch.data.copy()
            _TL.col().objects.link(c2)
            c2.parent = o2
    if tint:
        tinted_copy(ctx["meshes"], objs, tint)
    return cr


def _far_ratio(cam_pos, x, y, far=None):
    """Lighter meshes for clones far from the camera: [[distance, ratio], ...] (the last distance passed wins)."""
    if cam_pos is None:
        return 1.0
    d = math.hypot(x - cam_pos.x, y - cam_pos.y)
    ratio = 1.0
    for dist, rt in (far or [[18.0, 0.55], [30.0, 0.3]]):
        if d >= dist:
            ratio = rt
    return ratio


def clone_people(items, cam_pos=None):
    """Duplicate a person (armature + meshes + everything parented to their bones) at other places:
    [{"of": "extra2", "at": [[x, y, yaw_deg, shift_frames, scale], ...], "tints": [[r, g, b], ...], "hats": [kind|null, ...]}]
    Positions are world positions at frame 1; a clone follows its source's root motion (a column marching in step).
    `shift` delays its copy of the baked action (crowds that don't wave in unison); "hats" (cycled like the tints)
    swaps the hat each clone wears."""
    sc = bpy.context.scene
    sc.frame_set(1)
    bpy.context.view_layer.update()
    people = characters()
    n = 0
    for it in items:
        ctx = _clone_src(it["of"], people)
        if ctx is None:
            continue
        tints = it.get("tints") or []
        hats = it.get("hats")
        for k, at in enumerate(it["at"]):
            x, y = at[0], at[1]
            _clone_one(ctx, x, y, at[2] if len(at) > 2 else 0.0, int(at[3]) if len(at) > 3 else 0, at[4] if len(at) > 4 else 1.0,
                       tints[k % len(tints)] if tints else None, hats[k % len(hats)] if hats else False,
                       _far_ratio(cam_pos, x, y, it.get("far")))
            n += 1
    print(f"clone_people: {n} clones")


def _people_spots():
    """Where everyone (people and clones) stands at frame 1, so a crowd doesn't put a clone inside anyone."""
    out = []
    for ob in bpy.data.objects:
        if ob.type == "EMPTY" and (ob.name.endswith("_root") or ob.name.endswith("_croot")) and \
                any(c.type == "ARMATURE" for c in ob.children):
            p = ob.matrix_world.translation
            out.append((p.x, p.y))
    return out


def crowd(items, cam_pos=None):
    """set_opts "crowd": rows of rigged people cloned from the cast (spectators lining a street, delegates down a hall):
    [{"mix": [["extra2", weight, [hat kinds; null = bare-headed; omit to keep the source's own]], ...],
      "from": [x, y], "to": [x, y], "n": 20, "rows": 2, "gap": 0.55, "yaw": 90, "yaw_jit": 12, "jitter": 0.12,
      "skip": 0.0, "shift": [-30, 30], "scale": [0.95, 1.05], "tints": [[r, g, b], ...], "seed": 3, "min_d": 0.45,
      "far": [[dist, ratio], ...], "face": [x, y] (everyone turned toward that point, then yaw_jit)}]
    Each spot picks a source by weight (and one of its hats), a time shift so the waving and fidgeting are never in
    unison, a size and a tint; spots too close to anyone already standing are left empty."""
    sc = bpy.context.scene
    sc.frame_set(1)
    bpy.context.view_layer.update()
    people = characters()
    spots = _people_spots()
    total = 0
    for it in items:
        r = random.Random(it.get("seed", 3))
        mix = []
        for e in it["mix"]:
            ctx = _clone_src(e[0], people)
            if ctx is None:
                continue
            mix.append((ctx, e[1] if len(e) > 1 else 1.0, e[2] if len(e) > 2 and e[2] is not None else [False]))
        if not mix:
            continue
        wsum = sum(w for _, w, _ in mix)
        a, b = Vector((*it["from"], 0.0)), Vector((*it["to"], 0.0))
        d = b - a
        dn = d.normalized()
        nrm = Vector((-d.y, d.x, 0)).normalized()
        n = it.get("n", 10)
        jit = it.get("jitter", 0.12)
        yj = it.get("yaw_jit", 12.0)
        md = it.get("min_d", 0.45)
        tints = it.get("tints") or []
        sh = it.get("shift", (-30, 30))
        scl = it.get("scale", (0.95, 1.05))
        for row in range(it.get("rows", 1)):
            for i in range(n):
                u = (i + 0.5 + r.uniform(-0.25, 0.25) + (0.5 if row % 2 else 0)) / n
                pick = r.random() * wsum
                yaw_j = r.uniform(-yj, yj)
                jx, jy = r.uniform(-jit, jit), r.uniform(-jit, jit) * 0.5
                shift = r.randint(int(sh[0]), int(sh[1]))
                s = r.uniform(*scl)
                tint = r.choice(tints) if tints else None
                hr = r.random()
                sk = r.random()
                if u > 1.0 or (it.get("skip") and sk < it["skip"]):
                    continue
                p = a + d * u + nrm * (row * it.get("gap", 0.55) + jx) + dn * jy
                if any(math.hypot(p.x - qx, p.y - qy) < md for qx, qy in spots):
                    continue
                acc = 0.0
                for ctx, w, hats in mix:
                    acc += w
                    if pick <= acc:
                        break
                hat = hats[min(len(hats) - 1, int(hr * len(hats)))]
                src_yaw = math.degrees(ctx["R0"].to_euler().z)
                base = it.get("yaw", 0.0)
                if it.get("face"):          # turn toward a point (the table, the parade), people face -Y at yaw 0
                    base = math.degrees(math.atan2(it["face"][0] - p.x, -(it["face"][1] - p.y)))
                _clone_one(ctx, p.x, p.y, base + yaw_j - src_yaw, shift, s, tint, hat,
                           _far_ratio(cam_pos, p.x, p.y, it.get("far")))
                spots.append((p.x, p.y))
                total += 1
    print(f"crowd: {total} clones")


def mannequin(name, at, yaw=0.0, kind="man", hat="bowler", coat=(0.06, 0.055, 0.05), seed=0, wave=0.0, frames=None,
              toss=None, h=1.72, cheer=None):
    """A cheap far-crowd figure: coat (or skirt), head, hat and two arms on shoulder pivots, bobbing on its heels and
    (wave > 0) waving an arm over its head. Faces -Y before yaw. cheer: [[frame, 0..1], ...] scales the excitement;
    toss: the frame it throws its hat in the air."""
    frames = frames or _frames()
    r = random.Random(seed)
    skin = mat("h19_mq_skin", (0.62, 0.5, 0.42), rough=0.8)
    cm = mat(f"h19_mq_coat_{tuple(round(c, 3) for c in coat)}", tuple(coat), rough=0.92, spec=0.1)
    root = _empty(name, at)
    root.rotation_euler.z = math.radians(yaw)
    sc = h / 1.72
    parts = []
    if kind == "woman":
        parts.append(lathe(name + "_skirt", [(0.0, 0.9 * sc), (0.17 * sc, 0.9 * sc), (0.25 * sc, 0.02)], cm, seg=8, sy=0.8))
        parts.append(lathe(name + "_body", [(0.15 * sc, 0.88 * sc), (0.17 * sc, 1.18 * sc), (0.12 * sc, 1.38 * sc), (0.0, 1.42 * sc)], cm, seg=8, sy=0.7))
    else:
        legs = mat("h19_mq_trousers", (0.05, 0.05, 0.05), rough=0.9)
        for s in (-1, 1):
            parts.append(box(name + "_leg", (0.13 * sc, 0.14 * sc, 0.82 * sc), (s * 0.08 * sc, 0, 0.41 * sc), legs))
        parts.append(lathe(name + "_body", [(0.0, 0.62 * sc), (0.2 * sc, 0.62 * sc), (0.21 * sc, 1.18 * sc), (0.15 * sc, 1.4 * sc), (0.0, 1.43 * sc)],
                           cm, seg=8, sy=0.65))
    parts.append(ball(name + "_head", 0.105 * sc, (0, -0.01, 1.55 * sc), skin, subdiv=1, scale=(0.9, 1.0, 1.15)))
    body = join(parts, name + "_fig")
    body.parent = root
    ht = None
    if hat:
        ht = make_hat(hat, {"top": Vector((0, -0.01, 1.67 * sc)), "r": 0.095 * sc, "span": 0.24 * sc}, 0.0, name=name + "_hat")
        ht.parent = body
    arms = []
    for s in (-1, 1):
        piv = _empty(f"{name}_sh{s}", (s * 0.2 * sc, 0, 1.36 * sc))
        piv.parent = body
        a = box(f"{name}_arm{s}", (0.09 * sc, 0.1 * sc, 0.62 * sc), (0, 0, -0.29 * sc), cm)
        hd = ball(f"{name}_hand{s}", 0.05 * sc, (0, 0, -0.62 * sc), skin, subdiv=1)
        arm = join([a, hd], f"{name}_arm{s}")      # built about the shoulder pivot (local origin)
        arm.parent = piv
        arms.append(piv)
    ph = r.uniform(0, 6.28)
    hz = r.uniform(1.6, 2.6)
    side = r.choice((0, 1))
    both = wave > 0.7 and r.random() < 0.4
    for f in range(1, frames + 1):
        t = f / 30.0
        k = _keyed(cheer, f, 1.0) if cheer else 1.0
        body.location = (0, 0, 0.03 * abs(math.sin(t * hz * math.pi + ph)) * k * (0.4 + wave))
        body.keyframe_insert("location", frame=f)
        if wave > 0:
            for j, piv in enumerate(arms):
                if j == side or both:
                    up = wave * k * (2.2 + 0.45 * math.sin(t * hz * 2.0 * math.pi + ph + j))
                else:
                    up = 0.25 * wave * k
                piv.rotation_euler = (-0.3 * wave * k, up if j == 0 else -up, 0.0)
                piv.keyframe_insert("rotation_euler", frame=f)
    if ht is not None and toss:
        wm = ht.matrix_basis.copy()           # relative to the body, which sits at the root
        ht.parent = None
        ht.matrix_basis = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ wm
        p0 = ht.location.copy()
        vx, vy = r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4)
        for f in range(1, frames + 1):
            u = max(0.0, (f - toss) / 30.0)
            ht.location = p0 + Vector((vx * u, vy * u, 4.2 * u - 4.9 * u * u)) if u * 4.2 - 4.9 * u * u > -0.05 or u < 0.5 else p0 + Vector((vx * u, vy * u, -0.05))
            ht.rotation_euler = (u * 7.0, u * 3.0, 0)
            ht.keyframe_insert("location", frame=f)
            ht.keyframe_insert("rotation_euler", frame=f)
    return root


def mannequins(items, frames=None):
    """set_opts "mannequins": [{"at": [x, y, z], "yaw": d, "kind", "hat", "coat", "wave", "toss", "h"}] and/or
    "crowd_rows": [{"from": [x, y], "to": [x, y], "n": 12, "rows": 2, "gap": 0.6, "yaw": d, "wave": 0.6, "seed": 3,
                    "women": 0.3, "hats": [...], "coats": [[r,g,b], ...], "cheer": [[f, k], ...]}]"""
    for i, it in enumerate(items):
        mannequin(f"mq{i}", it["at"], it.get("yaw", 0.0), it.get("kind", "man"), it.get("hat", "bowler"),
                  tuple(it.get("coat", (0.06, 0.055, 0.05))), seed=it.get("seed", i), wave=it.get("wave", 0.0),
                  frames=frames, toss=it.get("toss"), h=it.get("h", 1.72), cheer=it.get("cheer"))


def crowd_rows(rows, frames=None):
    k = 0
    for rw in rows:
        r = random.Random(rw.get("seed", 3))
        a, b = Vector((*rw["from"], 0.0)), Vector((*rw["to"], 0.0))
        d = (b - a)
        nrm = Vector((-d.y, d.x, 0)).normalized()
        n = rw.get("n", 10)
        hats_m = rw.get("hats", ["bowler", "bowler", "cap", "boater", "homburg", "cap"])
        hats_w = rw.get("hats_w", ["wide", "wide_pale", "cloche"])
        coats = rw.get("coats", [(0.05, 0.045, 0.04), (0.09, 0.085, 0.075), (0.14, 0.13, 0.11), (0.035, 0.035, 0.04)])
        for row in range(rw.get("rows", 1)):
            for i in range(n):
                u = (i + 0.5 + r.uniform(-0.3, 0.3) + (0.5 if row % 2 else 0)) / n
                if u > 1.0:
                    continue
                if rw.get("skip") and r.random() < rw["skip"]:
                    continue
                jit = rw.get("jitter", 0.1)
                p = a + d * u + nrm * (row * rw.get("gap", 0.6) + r.uniform(-jit, jit))
                if "jitter" in rw:        # stagger along the row too (no police line-up)
                    p = p + d.normalized() * r.uniform(-jit, jit) * 0.5
                woman = r.random() < rw.get("women", 0.25)
                yj = rw.get("yaw_jit", 15.0)
                mannequin(f"mqr{k}", (p.x, p.y, rw.get("z", 0.0)), rw.get("yaw", 0.0) + r.uniform(-yj, yj),
                          "woman" if woman else "man", r.choice(hats_w if woman else hats_m), r.choice(coats),
                          seed=rw.get("seed", 3) * 100 + k, wave=rw.get("wave", 0.0) * (r.random() ** 0.5),
                          frames=frames, h=r.uniform(*rw.get("h", (1.6, 1.78))) if not woman else r.uniform(1.52, 1.66), cheer=rw.get("cheer"),
                          toss=(r.randint(*rw["toss"]) if rw.get("toss") and r.random() < rw.get("toss_p", 0.08) else None))
                k += 1


# ------------------------------------------------------------------ flags, bunting
def flag(name, tex, at, w=1.6, h=0.8, pole=None, yaw=0.0, droop=0.0, speed=0.35, amp=0.07, seed=0, hang=False):
    """A cloth flag rippling in the wind (a Wave modifier on a grid, pinned at the hoist). Built in local XY (x along the
    fly, y down the drop) so the wave pushes along local Z; turned upright it stands in XZ facing -Y, then `yaw`.
    `pole`: a staff from `at` along this vector, the flag flying from its tip. hang=True: a banner hanging down from a
    cross-bar, rippling downwards."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    cols, rows = 10, 5
    grid = []
    for j in range(rows + 1):
        row = []
        for i in range(cols + 1):
            u, v = i / cols, j / rows
            row.append(bm.verts.new((((u - 0.5) if hang else u) * w, -v * h, 0.0)))
        grid.append(row)
    uv = bm.loops.layers.uv.verify()
    for j in range(rows):
        for i in range(cols):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for lp, (uu, vv) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uv].uv = (uu / cols, 1 - vv / rows)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    m = mat(f"h19_flag_{tex}", tex=tex, uv_fixed=True, rough=0.95, spec=0.1)
    m.use_backface_culling = False
    me.materials.append(m)
    vg = ob.vertex_groups.new(name="fly")
    for v in me.vertices:
        wgt = (-v.co.y / h) if hang else (v.co.x / w)
        vg.add([v.index], max(0.0, min(1.0, wgt)) ** 1.2, "REPLACE")
    wv = ob.modifiers.new("wind", "WAVE")
    wv.use_x, wv.use_y = (False, True) if hang else (True, False)
    wv.use_normal = False
    wv.height = amp
    wv.width = 0.6
    wv.narrowness = 1.0
    wv.speed = speed * 0.1
    wv.time_offset = -seed * 7.0
    wv.vertex_group = "fly"
    wv.use_cyclic = True
    loc = Vector(at)
    if pole:
        tube(name + "_pole", [loc, loc + Vector(pole)], 0.02, mat("h19_flagpole", (0.75, 0.72, 0.66), rough=0.5))
        loc = loc + Vector(pole)
    ob.location = loc
    ob.rotation_euler = (math.radians(90 + droop), 0, math.radians(yaw))
    return ob


def bunting(name, a, b, sag=0.6, n=18, tex="h19_bunting.png"):
    """A string of pennants across the street, along a sagging curve from a to b."""
    a, b = Vector(a), Vector(b)
    m = mat(f"h19_bunt_{tex}", tex=tex, uv_fixed=True, tex_alpha=True, clip=True, rough=0.95)
    m.use_backface_culling = False
    pts = []
    for i in range(n + 1):
        u = i / n
        p = a.lerp(b, u)
        p.z -= sag * 4 * u * (1 - u)
        pts.append(p)
    tube(name + "_cord", pts, 0.006, mat("h19_cord", (0.2, 0.18, 0.15), rough=0.9), seg=4)
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        d = q - p
        ob = quad(f"{name}_{i}", d.length, 0.28, (p + q) / 2 + Vector((0, 0, -0.13)), m, rot=(90, 0, 0))
        ob.rotation_mode = "XYZ"
        ob.rotation_euler = (math.radians(90), math.atan2(-d.z, math.hypot(d.x, d.y)), math.atan2(d.y, d.x))


# ------------------------------------------------------------------ city street (London or an American city)
def facade(side, x, y0, y1, h, tex, win="h19_sash.png", floors=4, ground=None, cornice=True, seed=0, flags=None,
           win_w=1.1, win_h=1.9, bay=2.6, depth=0.5, ground_h=4.2):
    """A building front facing the street. side -1: on the left (faces +X), +1: on the right (faces -X)."""
    r = random.Random(seed)
    face = x - side * 0.0
    stone = M_tex(tex, tile=2.4)
    slab(f"bld{seed}", min(face, face + side * depth), max(face, face + side * depth), y0, y1, 0, h, stone)
    rot = (90, 0, 90) if side < 0 else (90, 0, -90)
    fx = face - side * 0.012
    wm = M_card(win)
    nb = max(1, int((y1 - y0) / bay))
    fl_h = (h - ground_h) / max(1, floors - 1)
    for fl in range(1, floors):
        z = ground_h + (fl - 0.5) * fl_h
        for k in range(nb):
            yy = y0 + (k + 0.5) * (y1 - y0) / nb
            quad(f"win{seed}", win_w, win_h * (1.1 if fl == 1 else 1.0), (fx, yy, z), wm, rot=rot)
        # string course
        slab("course", min(fx, fx - side * 0.12), max(fx, fx - side * 0.12), y0, y1, ground_h + (fl - 1) * fl_h - 0.08,
             ground_h + (fl - 1) * fl_h + 0.08, stone)
    if cornice:
        slab("cornice", min(fx, fx - side * 0.45), max(fx, fx - side * 0.45), y0, y1, h - 0.5, h - 0.2, stone)
        slab("parapet", min(face, face + side * 0.3), max(face, face + side * 0.3), y0, y1, h, h + 0.7, stone)
    if ground == "shop":
        dark = mat("h19_shopglass", (0.05, 0.05, 0.05), rough=0.15, spec=0.8)
        for k in range(nb):
            yy = y0 + (k + 0.5) * (y1 - y0) / nb
            quad(f"shopwin{seed}", (y1 - y0) / nb * 0.8, 2.4, (fx, yy, 1.6), dark, rot=rot)
    elif ground == "rusticated":
        for k in range(nb):
            yy = y0 + (k + 0.5) * (y1 - y0) / nb
            quad(f"gwin{seed}", win_w * 0.9, 1.7, (fx, yy, 2.3), wm, rot=rot)
    elif ground == "door":
        quad(f"door{seed}", 1.5, 2.8, (fx, (y0 + y1) / 2, 1.4), mat("h19_door", (0.08, 0.06, 0.05), rough=0.6), rot=rot)
    for fdef in (flags or []):
        # [y, z, tex]: a flag on a pole leaning out over the street from a window
        yy, zz, tx = fdef[:3]
        flag(f"wflag{seed}_{yy}", tx, (fx, yy, zz), w=1.5, h=0.75, pole=(-side * 1.6, 0.0, 0.9), yaw=-25 if side < 0 else 205,
             seed=seed + int(yy * 3), speed=0.5)


def set_street(o):
    """A straight city street running away from the camera (+Y): roadway, kerbs, pavements, building fronts on both
    sides, sky beyond. o["style"]: "london" (Portland stone, sash windows) or "us" (brick and brownstone, shops)."""
    random.seed(o.get("seed", 7))
    style = o.get("style", "london")
    hw = o.get("road", 5.0)           # half width of the roadway
    pav = o.get("pavement", 3.2)
    y0, y1 = o.get("y0", -14.0), o.get("y1", 70.0)
    snow = o.get("snow", False)
    world(tuple(o.get("world", (0.62, 0.62, 0.6))), o.get("ambient", 0.8))
    road_m = M_tex("h19_setts.png", tile=1.6, color=tuple(o.get("road_c", (0.8, 0.8, 0.8)))) if style == "london" or o.get("setts")         else M_tex("h19_setts.png", tile=1.2, color=tuple(o.get("road_c", (0.75, 0.74, 0.72))))
    slab("road", -hw, hw, y0, y1, -0.05, 0.0, road_m)
    pv = M_tex("h19_flagstones.png", tile=1.6)
    for s in (-1, 1):
        slab("pavement", min(s * hw, s * (hw + pav)), max(s * hw, s * (hw + pav)), y0, y1, 0.0, 0.14, pv)
        slab("kerb", min(s * hw, s * (hw + 0.22)), max(s * hw, s * (hw + 0.22)), y0, y1, 0.0, 0.15,
             mat("h19_kerb", (0.55, 0.54, 0.5), rough=0.8))
    fx = hw + pav
    if style == "london":
        plan = o.get("buildings") or [(-1, y0, 6.0, 16.0, 4, "rusticated"), (-1, 6.0, 24.0, 17.5, 4, "door"), (-1, 24.0, y1, 15.0, 4, "rusticated"),
                                       (1, y0, 2.0, 16.5, 4, "rusticated"), (1, 2.0, 30.0, 18.0, 5, "rusticated"), (1, 30.0, y1, 15.5, 4, "door")]
        for i, (side, a, b, h, floors, ground) in enumerate(plan):
            fl = [f for f in o.get("window_flags", []) if f[0] == side and a <= f[1] < b]
            facade(side, side * fx, a, b, h, "h19_portland.png", floors=floors, ground=ground, seed=11 + i,
                   flags=[f[1:] for f in fl], bay=3.0)
    else:
        plan = o.get("buildings") or [(-1, y0, 4.0, 11.0, 4, "shop", "h19_brick.png"), (-1, 4.0, 18.0, 13.0, 4, "shop", "h19_brownstone.png"),
                                       (-1, 18.0, y1, 10.0, 3, "shop", "h19_brick.png"), (1, y0, 6.0, 12.0, 4, "shop", "h19_brownstone.png"),
                                       (1, 6.0, 22.0, 9.5, 3, "shop", "h19_brick.png"), (1, 22.0, y1, 14.0, 5, "door", "h19_brick.png")]
        for i, (side, a, b, h, floors, ground, tx) in enumerate(plan):
            fl = [f for f in o.get("window_flags", []) if f[0] == side and a <= f[1] < b]
            facade(side, side * fx, a, b, h, tx, floors=floors, ground=ground, seed=21 + i, flags=[f[1:] for f in fl],
                   bay=2.4, ground_h=3.8, win_h=1.7)
    # the far end of the street: a hazy building across it, so the view up the road never ends in empty sky
    slab("street_end", -hw - pav - 2, hw + pav + 2, y1, y1 + 1.0, 0, o.get("end_h", 18.0), M_tex("h19_portland.png" if style == "london" else "h19_brick.png", tile=3.0))
    W1.sky(o.get("sky_tex", "sky_overcast.png"), o.get("sky_e", 1.6), y=y1 + 6, z=10.0, w=80.0, h=30.0)
    sun = light("sun", "SUN", (0, 0, 20), tuple(o.get("sun_c", (1.0, 0.96, 0.88))), o.get("sun", 3.0), rot=tuple(o.get("sun_rot", (50, 0, -35))))
    sun.data.angle = math.radians(o.get("sun_soft", 3.0))
    light("street_fill", "AREA", (0, 4.0, 14.0), (0.85, 0.88, 0.95), o.get("fill", 900.0), size=10.0, size_y=30.0, shadow=False)
    # lamp posts along the kerb
    iron = mat("h19_iron", (0.06, 0.06, 0.06), rough=0.5, metal=0.6)
    for s in (-1, 1):
        for yy in o.get("lamps", (6.0, 22.0, 38.0)):
            x = s * (hw + 0.5)
            cyl("lamppost", 0.06, 3.6, (x, yy, 1.8), iron, seg=8)
            box("lamp_head", (0.32, 0.32, 0.42), (x, yy, 3.85), mat("h19_lampglass", (0.7, 0.68, 0.6), rough=0.2, spec=0.6))
            cyl("lamp_cap", 0.22, 0.14, (x, yy, 4.13), iron, seg=8, r2=0.03)
    for i, bdef in enumerate(o.get("bunting", [])):
        bunting(f"bunt{i}", bdef[0], bdef[1], sag=bdef[2] if len(bdef) > 2 else 0.6)
    for i, fd in enumerate(o.get("flags", [])):
        flag(f"flag{i}", fd["tex"], fd["at"], w=fd.get("w", 1.6), h=fd.get("h", 0.8), pole=fd.get("pole"), yaw=fd.get("yaw", 0.0),
             seed=i, speed=fd.get("speed", 0.4), amp=fd.get("amp", 0.07), hang=fd.get("hang", False))
    for i, bn in enumerate(o.get("banners", [])):
        # a cloth banner stretched across the street between two buildings
        tex, yy, zz, bw, bh = bn
        quad(f"xbanner{i}", bw, bh, (0.0, yy, zz), M_card(tex, rough=0.95), rot=(90, 0, 0))
        tube(f"xbanner_rope{i}", [(-fx, yy, zz + bh / 2), (fx, yy, zz + bh / 2)], 0.01, mat("h19_cord", (0.2, 0.18, 0.15), rough=0.9))
    if o.get("cenotaph"):
        cenotaph(*o["cenotaph"])
    if snow:
        snowy_street(hw, pav, y0, y1, o.get("snow_gaps"))
    if o.get("signs"):
        for sg in o["signs"]:
            tex, side, yy, zz, sw, sh = sg
            quad(f"sign_{tex}", sw, sh, (side * (fx - 0.06), yy, zz), M_card(tex, rough=0.7), rot=(90, 0, 90) if side < 0 else (90, 0, -90))
    if o.get("mist"):
        m = o["mist"]
        W1.mist((-fx, fx, y0 + 4, y1, 0.0, m.get("h", 8.0)), m.get("d", 0.01), tuple(m.get("c", (0.85, 0.85, 0.82))))
    return {"floor": 0.0, "post": _post_people}


def cenotaph(x=0.0, y=40.0, s=1.0):
    """The temporary wood-and-plaster Cenotaph of July 1919: three steps, a tall pylon narrowing as it rises, the
    tomb on top, a wreath on each end, flags hung down its long sides."""
    pl = mat("h19_plaster", (0.82, 0.8, 0.74), rough=0.9)
    for k in range(3):
        box("ceno_step", ((4.6 - k * 0.6) * s, (3.0 - k * 0.5) * s, 0.25 * s), (x, y, (0.125 + 0.25 * k) * s), pl)
    pyl = lathe("ceno_pylon", [(0.0, 0.0), (1.0, 0.0), (0.86, 1.0), (0.0, 1.0)], pl, seg=4, a0=45, a1=405)
    pyl.scale = (1.55 * s, 1.0 * s, 8.6 * s)
    pyl.location = (x, y, 0.75 * s)
    for zz, w in ((3.2, 1.0), (5.4, 0.95), (7.6, 0.9)):
        box("ceno_band", (w * 2.2 * s, w * 1.5 * s, 0.12 * s), (x, y, zz * s), pl)
    box("ceno_tomb", (1.9 * s, 1.15 * s, 0.6 * s), (x, y, 9.65 * s), pl)
    box("ceno_lid", (2.0 * s, 1.2 * s, 0.18 * s), (x, y, 10.02 * s), pl)
    wr = mat("h19_wreath", (0.06, 0.08, 0.05), rough=0.95)
    for sy in (-1, 1):
        ob = cyl("ceno_wreath", 0.55 * s, 0.12 * s, (x, y + sy * 0.95 * s, 5.0 * s), wr, seg=12, rot=(90, 0, 0))
    for sx, tex in ((-1, "h19_union_flag.png"), (1, "h19_union_flag.png")):
        quad("ceno_flag", 1.1 * s, 2.4 * s, (x + sx * 1.5 * s, y, 4.6 * s), mat("h19_cenoflag", tex=tex, uv_fixed=True, rough=0.95),
             rot=(90, 0, 90 * sx))


def snowy_street(hw, pav, y0, y1, gaps=None):
    """January: dirty snow banked along the kerbs and on the window sills, slush in the gutters.
    gaps: [[side, y0, y1], ...] stretches of gutter kept clear."""
    sn = mat("h19_snow", (0.82, 0.82, 0.8), rough=0.9)
    r = random.Random(4)
    for s in (-1, 1):
        y = y0
        while y < y1:
            ln = r.uniform(1.0, 3.0)
            if not any(g[0] == s and y + ln > g[1] and y < g[2] for g in (gaps or [])):
                ball("snowbank", 1.0, (s * (hw - 0.05), y + ln / 2, 0.0), sn, subdiv=1, scale=(0.32, ln / 2, 0.18))
            y += ln + r.uniform(0.0, 1.5)
    # old snow lying along the foot of the house fronts
    for s in (-1, 1):
        for k in range(int((y1 - y0) / 2.5)):
            yy = y0 + k * 2.5 + r.uniform(0, 1.5)
            ball("snowdrift", 1.0, (s * (hw + pav - 0.15), yy, 0.14), sn, subdiv=1, scale=(0.35, r.uniform(0.6, 1.4), 0.16))


def _post_people(spec, bp, mats, mouth, frames, cam):
    o = spec.get("set_opts", {})
    _LIGHT.clear()
    _CSRC.clear()
    _CN[0] = 0
    dress_people(spec)
    bpy.context.scene.frame_set(1)
    cam_pos = cam.matrix_world.translation.copy() if cam is not None else None
    # bake every source first, while the scene is still light (each bake steps through all the frames)
    people = characters()
    for nm in [c["of"] for c in o.get("clones", [])] + [e[0] for it in o.get("crowd", []) for e in it["mix"]]:
        _clone_src(nm, people)
    if o.get("clones"):
        clone_people(o["clones"], cam_pos)
    if o.get("crowd"):
        crowd(o["crowd"], cam_pos)
    if o.get("mannequins"):
        mannequins(o["mannequins"], frames)
    if o.get("crowd_rows"):
        crowd_rows(o["crowd_rows"], frames)
    if o.get("hats_fly"):
        hats_fly(o["hats_fly"], frames)
    if o.get("carried"):
        carried_banners(o["carried"])
    for fn in POST_EXTRA.get(spec.get("set"), []):
        fn(spec, bp, mats, mouth, frames, cam)


POST_EXTRA = {}


def carried_banners(items):
    """A cloth banner on two poles carried at the head of a march: [{"of": "patient", "tex": ..., "a": [x, y], "b": [x, y],
    "z0": 1.0, "z1": 2.6, "h": 0.8}] — positions at frame 1; it moves with that person's root (walkers on one path)."""
    sc = bpy.context.scene
    sc.frame_set(1)
    bpy.context.view_layer.update()
    people = characters()
    for i, it in enumerate(items):
        src = people.get(it.get("of", "patient"))
        if not src:
            continue
        root = src[0]
        a = Vector((*it["a"], 0.0))
        b = Vector((*it["b"], 0.0))
        z0, z1, hh = it.get("z0", 0.95), it.get("z1", 2.65), it.get("h", 0.8)
        pm = mat("h19_pole", (0.36, 0.26, 0.15), rough=0.7)
        parts = []
        for p in (a, b):
            parts.append(cyl(f"cb{i}_pole", 0.022, z1 - z0, (p.x, p.y, (z0 + z1) / 2), pm, seg=6))
            parts.append(ball(f"cb{i}_knob", 0.04, (p.x, p.y, z1 + 0.02), mat("h19_gilt_plain", (0.62, 0.46, 0.2), rough=0.3, metal=0.9), subdiv=1))
        mid = (a + b) / 2
        d = b - a
        w = d.length - 0.06
        cl = quad(f"cb{i}_cloth", w, hh, (mid.x, mid.y, z1 - 0.1 - hh / 2), M_card(it["tex"], rough=0.95),
                  rot=(90, 0, math.degrees(math.atan2(d.y, d.x))))
        cl.data.materials[0].use_backface_culling = False
        parts.append(cl)
        parts += tube(f"cb{i}_cord", [Vector((a.x, a.y, z1 - 0.1)), Vector((b.x, b.y, z1 - 0.1))], 0.008, pm, seg=3)
        ob = join(parts, f"carried{i}", origin=mid)
        bpy.context.view_layer.update()
        wm = ob.matrix_world.copy()
        ob.parent = root
        ob.matrix_parent_inverse = root.matrix_world.inverted()
        ob.matrix_world = wm


def hats_fly(items, frames):
    """Hats thrown in the air over the crowd: [[frame, [x, y, z], [vx, vy, vz], kind], ...]"""
    for i, (f0, p0, v0, kind) in enumerate(items):
        hf = {"top": Vector(p0), "r": 0.095, "span": 0.24}
        ht = make_hat(kind, hf, 0.0, name=f"flyhat{i}")
        base = ht.location.copy()
        p, v = Vector(p0), Vector(v0)
        for f in range(1, frames + 1):
            if f < f0:
                ht.scale = (0, 0, 0)
            else:
                t = (f - f0) / 30.0
                ht.scale = (1, 1, 1)
                ht.location = base + v * t + Vector((0, 0, -4.9 * t * t))
                ht.rotation_euler = (t * 6.0, t * 2.0, t * 4.0)
            ht.keyframe_insert("location", frame=f)
            ht.keyframe_insert("rotation_euler", frame=f)
            ht.keyframe_insert("scale", frame=f)
        _constant(ht, "scale")


# ------------------------------------------------------------------ the bog near Clifden, June 1919
def loft(name, stations, m):
    """A tapering box body through rectangular stations [(y, half_width, z_bottom, z_top), ...] (an aircraft fuselage)."""
    bm = bmesh.new()
    rings = []
    for (y, hw, zb, zt) in stations:
        rings.append([bm.verts.new(v) for v in ((-hw, y, zb), (hw, y, zb), (hw, y, zt), (-hw, y, zt))])
    for A, B in zip(rings, rings[1:]):
        for j in range(4):
            k = (j + 1) % 4
            bm.faces.new((A[j], A[k], B[k], B[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    _TL._metre_uvs(bm, Vector())
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    me.materials.append(m)
    return ob


def vimy(at=(0, 0, 0), pitch=-30.0, roll=-4.0, yaw=0.0, broken_prop=True):
    """A big twin-engined biplane bomber of 1919 (a low-poly Vickers-type: 20.7 m span, 13 m long, two engines between
    the wings on four-wheeled undercarriage, a biplane tail with twin rudders), built nose at the origin pointing +Y and
    pitched nose-down about the nose into the peat. Returns the root empty."""
    lin = mat("h19_dope", tex="h19_linen.png", tile=1.2, rough=0.75, spec=0.25)
    wood = mat("h19_strut", (0.3, 0.22, 0.14), rough=0.6)
    steel = mat("h19_ac_steel", (0.2, 0.2, 0.21), rough=0.4, metal=0.7)
    dark = mat("h19_ac_dark", (0.05, 0.05, 0.05), rough=0.6)
    tyre = mat("h19_tyre", (0.04, 0.04, 0.04), rough=0.8)
    obs = []
    # fuselage: blunt nose, cockpit just behind it, tapering to a thin tail
    obs.append(loft("vimy_fuse", [(0.0, 0.5, 0.75, 1.75), (-0.6, 0.62, 0.62, 1.95), (-3.0, 0.62, 0.62, 2.0),
                                  (-7.0, 0.42, 0.95, 1.95), (-12.6, 0.14, 1.45, 1.85)], lin))
    obs.append(box("vimy_cockpit", (1.0, 0.9, 0.05), (0, -1.55, 2.0), dark))
    obs.append(box("vimy_coaming", (1.1, 0.06, 0.12), (0, -1.05, 2.04), mat("h19_leather", (0.12, 0.08, 0.05), rough=0.7)))
    # wings (upper and lower) with a little stagger
    yw = -3.6
    for z, span in ((0.95, 20.0), (3.95, 20.7)):
        obs.append(box("vimy_wing", (span, 3.2, 0.13), (0, yw + (0.15 if z > 2 else 0.0), z), lin))
        obs.append(box("vimy_le", (span, 0.12, 0.16), (0, yw + 1.6 + (0.15 if z > 2 else 0.0), z), lin))
    # interplane struts and the crossed rigging wires in each bay
    xs = [1.0, 3.3, 6.4, 9.3]
    for sx in (-1, 1):
        for x in xs:
            for yy in (yw + 1.0, yw - 1.0):
                obs.append(cyl("vimy_strut", 0.05, 3.0, (sx * x, yy, 2.45), wood, seg=6))
        for a, b in zip([0.0] + xs, xs):
            for yy in (yw + 1.0, yw - 1.0):
                obs += tube("vimy_wire", [(sx * a, yy, 1.0), (sx * b, yy, 3.9)], 0.008, steel, seg=3)
                obs += tube("vimy_wire", [(sx * a, yy, 3.9), (sx * b, yy, 1.0)], 0.008, steel, seg=3)
    # engines in nacelles between the wings, radiators at the front, four-bladed propellers
    for sx in (-1, 1):
        x = sx * 3.3
        obs.append(loft("vimy_nacelle", [(-1.25, 0.32, 1.95, 2.85), (-2.0, 0.42, 1.85, 2.95), (-4.6, 0.3, 2.1, 2.7), (-5.4, 0.08, 2.35, 2.5)], lin))
        obs[-1].location.x = x
        obs.append(box("vimy_radiator", (0.7, 0.12, 0.95), (x, -1.2, 2.4), dark))
        obs.append(cyl("vimy_hub", 0.11, 0.25, (x, -1.0, 2.4), steel, seg=8, rot=(90, 0, 0)))
        blades = [(0, 1.55), (90, 1.55), (180, 1.55 if not (broken_prop and sx > 0) else 0.6), (270, 1.55)]
        for ang, ln in blades:
            a = math.radians(ang + (20 if sx > 0 else 0))
            c = Vector((x + math.cos(a) * ln / 2, -0.95, 2.4 + math.sin(a) * ln / 2))
            bl = box("vimy_blade", (ln, 0.05, 0.2), c, mat("h19_prop", (0.36, 0.24, 0.12), rough=0.4, spec=0.5))
            bl.rotation_euler = (0, -a, 0)
            obs.append(bl)
        # undercarriage: V struts to an axle, two wheels
        for dx in (-0.35, 0.35):
            obs += tube("vimy_uc", [(x + dx * 0.6, -2.4, 1.0), (x + dx, -2.6, 0.48)], 0.035, steel)
            obs += tube("vimy_uc", [(x + dx * 0.6, -3.4, 1.0), (x + dx, -2.6, 0.48)], 0.035, steel)
            obs.append(cyl("vimy_wheel", 0.5, 0.16, (x + dx, -2.6, 0.48), tyre, seg=12, rot=(0, 90, 0)))
    obs.append(box("vimy_skid", (0.12, 1.6, 0.12), (0, -0.5, 0.55), wood))
    # biplane tail, twin rudders
    for z in (1.5, 2.65):
        obs.append(box("vimy_tailplane", (4.8, 1.25, 0.09), (0, -12.2, z), lin))
    for sx in (-1, 1):
        obs.append(box("vimy_rudder", (0.08, 1.15, 1.35), (sx * 1.1, -12.45, 2.08), lin))
    obs.append(box("vimy_tailskid", (0.08, 0.6, 0.45), (0, -12.4, 1.2), wood))
    body = join(obs, "vimy")
    root = _empty("vimy_root", at)
    root.rotation_euler = (math.radians(pitch), math.radians(roll), math.radians(yaw))
    body.parent = root
    return root


def marconi_masts(xs, y, h=24.0):
    """The wireless station's tall lattice masts on the skyline (thin dark rods with a cross-arm and stays)."""
    m = mat("h19_mast", (0.06, 0.06, 0.06), rough=0.7)
    for x in xs:
        cyl("mast", 0.5, h, (x, y, h / 2), m, seg=4)
        box("mast_arm", (5.0, 0.3, 0.3), (x, y, h - 0.6), m)
        for dx in (-6.0, 6.0):
            tube("mast_stay", [(x, y, h * 0.8), (x + dx, y + 2.0, 0.0)], 0.03, m, seg=3)
    tube("aerial", [(xs[0], y, h - 0.6)] + [(x, y, h - 0.6 - (1.4 if i % 2 else 0)) for i, x in enumerate(xs[1:])], 0.03, m, seg=3)


def sky_card(tex, emit, y=120.0, z=20.0, w=400.0, h=90.0):
    """A big emissive sky backdrop (no ceiling, unlike W1.sky)."""
    return quad("sky", w, h, (0.0, y, z), mat(f"h19_sky_{tex}_{emit}", tex=tex, uv_fixed=True, tex_emit=True, emit_strength=emit,
                                              rough=1.0), rot=(90, 0, 0))


def set_bog(o):
    """A wide flat peat bog under a grey Connemara sky: tussocks and heather, black pools, far hills and the wireless
    station's masts on the skyline; the biplane nosed into the peat in the middle distance."""
    random.seed(o.get("seed", 15))
    world(tuple(o.get("world", (0.62, 0.63, 0.64))), o.get("ambient", 0.9))
    # ground: a big gently heaving sheet of peat
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=120.0, location=(0, 30.0, 0))
    g = bpy.context.active_object
    g.name = "bog_ground"
    me = g.data
    r = random.Random(3)
    for v in me.vertices:
        x, y = v.co.x, v.co.y
        v.co.z = 0.18 * math.sin(x * 0.31 + 1.2) * math.sin(y * 0.27) + 0.1 * math.sin(x * 0.9 + y * 0.6) - 0.05
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (co.x / 1.6, co.y / 1.6)
    me.materials.append(mat("h19_peat_m", tuple(o.get("ground_c", (0.8, 0.8, 0.8))), tex="h19_peat.png", tile=1.0, rough=0.9, spec=0.2))
    for p in me.polygons:
        p.use_smooth = True
    # pools of black water
    pool = mat("h19_bogpool", (0.05, 0.05, 0.05), rough=0.06, spec=1.0)
    for (px, py, sx, sy) in o.get("pools", [(-6.5, 6.0, 2.4, 1.0), (5.5, 3.5, 1.6, 0.7), (-2.0, 16.0, 3.0, 1.2), (9.0, 13.0, 2.2, 0.9),
                                              (-11.0, 20.0, 4.0, 1.4), (2.5, 26.0, 3.5, 1.0)]):
        ob = ball("pool", 1.0, (px, py, 0.02), pool, subdiv=2, scale=(sx, sy, 0.01))
    # tussocks: crossed grass cards scattered over the bog, denser near the camera
    tm = mat("h19_tuft_m", tex="h19_tuft.png", uv_fixed=True, tex_alpha=True, clip=True, rough=0.9)
    tm2 = mat("h19_tuft_m2", tex="h19_tuft_dark.png", uv_fixed=True, tex_alpha=True, clip=True, rough=0.9)
    tm.use_backface_culling = False
    tm2.use_backface_culling = False
    n = o.get("tufts", 700)
    for i in range(n):
        y = -6.0 + (r.random() ** 1.6) * 50.0
        x = r.uniform(-14 - y * 0.6, 14 + y * 0.6)
        s = r.uniform(0.35, 0.8)
        z = 0.18 * math.sin(x * 0.31 + 1.2) * math.sin((y - 30.0) * 0.27 + 30.0 * 0.27) * 0 + 0.0
        mm = tm if r.random() < 0.6 else tm2
        for k in range(2):
            quad("tuft", s * 1.2, s, (x, y, s / 2 - 0.06), mm, rot=(90, 0, r.uniform(0, 180) + k * 90))
    # far hills, mist, the wireless masts, sky
    W1.horizon("h19_hills.png", y=o.get("hills_y", 90.0), z=o.get("hills_z", 5.0), w=260.0, h=24.0)
    if o.get("masts"):
        marconi_masts(*o["masts"])
    sky_card(o.get("sky_tex", "sky_overcast.png"), o.get("sky_e", 1.7), y=125.0, z=22.0, w=420.0, h=100.0)
    sun = light("sun", "SUN", (0, 0, 20), (1.0, 0.97, 0.92), o.get("sun", 1.6), rot=tuple(o.get("sun_rot", (55, 0, 30))))
    sun.data.angle = math.radians(o.get("sun_soft", 25.0))
    light("bog_fill", "AREA", (0, 0, 16.0), (0.86, 0.88, 0.94), o.get("fill", 1200.0), size=30.0, size_y=40.0, shadow=False)
    if o.get("plane"):
        p = o["plane"]
        proot = vimy(tuple(p["at"]), p.get("pitch", -30.0), p.get("roll", -4.0), p.get("yaw", 0.0))
        if p.get("churn"):
            # churned, wet black peat: a heaped mound round the buried nose, ridges and clods thrown up along the lower wing's
            # leading edge where it has dug into the bog, and torn turf strewn ahead of it
            bpy.context.view_layer.update()
            M = proot.matrix_world
            wet = mat("h19_wetpeat", (0.035, 0.03, 0.025), rough=0.35, spec=0.6)
            turf = mat("h19_turf", (0.16, 0.13, 0.08), rough=0.9)
            r3 = random.Random(21)
            nz = M @ Vector((0.0, 0.2, 1.0))
            ball("nose_mound", 1.0, (nz.x, nz.y, -0.25), wet, subdiv=2, scale=(2.6, 2.2, 0.75))
            for k in range(26):
                x = -10.2 + k * 0.8
                q = M @ Vector((x, -2.0, 0.9))
                if q.z > 0.55:
                    continue
                ball("le_mud", r3.uniform(0.35, 0.6), (q.x + r3.uniform(-0.15, 0.15), q.y + r3.uniform(-0.15, 0.15), r3.uniform(-0.12, 0.02)),
                     wet, subdiv=1, scale=(1.4, 1.0, 0.55))
            fwd = (M.to_3x3() @ Vector((0.0, 1.0, 0.0)))
            fwd.z = 0
            fwd.normalize()
            for k in range(16):
                d = r3.uniform(1.2, 4.5)
                side = r3.uniform(-3.5, 3.5)
                c = Vector((nz.x, nz.y, 0.0)) + fwd * d + Vector((-fwd.y, fwd.x, 0.0)) * side
                ball("mud_clod", r3.uniform(0.12, 0.32), (c.x, c.y, 0.0), wet if k % 3 else turf, subdiv=1, scale=(1.0, 0.8, 0.45))
        elif p.get("mud", True):
            # churned black peat heaped round the buried nose
            wet = mat("h19_wetpeat", (0.035, 0.03, 0.025), rough=0.35, spec=0.6)
            ball("nose_mud", 1.0, (p["at"][0], p["at"][1], -0.12), wet, subdiv=2, scale=(2.1, 1.9, 0.5))
            r2 = random.Random(9)
            for k in range(7):
                a = r2.uniform(0, 2 * math.pi)
                d = r2.uniform(1.6, 3.2)
                ball("mud_clod", r2.uniform(0.15, 0.35), (p["at"][0] + math.cos(a) * d, p["at"][1] + math.sin(a) * d, 0.0), wet, subdiv=1,
                     scale=(1.0, 0.8, 0.5))
    if o.get("mist", True):
        m = o.get("mist") if isinstance(o.get("mist"), dict) else {}
        W1.mist((-60, 60, 8, 95, 0.0, m.get("h", 7.0)), m.get("d", 0.012), tuple(m.get("c", (0.86, 0.86, 0.84))))
    return {"floor": 0.0, "post": _post_people}


# ------------------------------------------------------------------ Prohibition: barrels, the drain, the liquor
BARREL_PROF = [(0.0, 0.0), (0.25, 0.0), (0.29, 0.14), (0.32, 0.45), (0.29, 0.76), (0.25, 0.9), (0.0, 0.9)]


def barrel(name, at=(0, 0, 0), lid=True):
    """A whiskey barrel standing on its end, bottom centre at the origin (staves, four iron hoops, a head on top)."""
    staves = M_tex("h19_staves.png", tile=0.5, rough=0.7)
    iron = mat("h19_hoop", (0.07, 0.07, 0.07), rough=0.5, metal=0.6)
    head = mat("h19_barrel_head", (0.42, 0.3, 0.17), rough=0.75)
    prof = [p for p in BARREL_PROF if p[0] > 0]
    parts = [lathe(name + "_body", prof, staves, seg=12)]
    for z in (0.07, 0.26, 0.64, 0.83):
        r = 0.25 + 0.07 * math.sin(math.pi * z / 0.9) + 0.012
        parts.append(lathe(name + "_hoop", [(r, z - 0.025), (r, z + 0.025)], iron, seg=12))
    parts.append(lathe(name + "_bottom", [(0.0, 0.03), (0.25, 0.03)], head, seg=12))
    ob = join(parts, name, origin=Vector((0, 0, 0)))
    ob.location = at
    lid_ob = None
    if lid:
        lid_ob = cyl(name + "_lid", 0.245, 0.03, (at[0], at[1], at[2] + 0.86), head, seg=12)
    return ob, lid_ob


def _vis(ob, f_on=None, f_off=None, frames=None):
    """Key an object's render visibility: shown from f_on (or from the start), hidden from f_off."""
    frames = frames or _frames()
    for f in range(0, frames + 2):
        v = (f_on is None or f >= f_on) and (f_off is None or f < f_off)
        for o in [ob] + list(ob.children_recursive):
            o.hide_render = not v
            o.keyframe_insert("hide_render", frame=f)


def liquor_mat():
    return mat("h19_liquor", (0.05, 0.035, 0.018), rough=0.14, spec=0.32)


def stream(name, pts, r, f0, frames, wob=0.25, seed=0):
    """A pouring stream along pts (a tube), appearing at f0 and wobbling."""
    parts = tube(name, [Vector(p) for p in pts], r, liquor_mat(), seg=6)
    ob = join(parts, name, origin=Vector(pts[0]))
    rr = random.Random(seed)
    for f in range(1, frames + 1):
        k = 0.0 if f < f0 else min(1.0, (f - f0 + 1) / 3.0)
        ob.scale = (k * (1.0 + wob * rr.uniform(-1, 1)), k * (1.0 + wob * rr.uniform(-1, 1)), max(0.001, k))
        ob.keyframe_insert("scale", frame=f)
    return ob


def gush(name, lip, to, r0, r1, f0, frames, n=9, out=(-1.0, 0.0), seed=0, drops=7):
    """Liquor pouring off a barrel's lip: a tapered, wobbling stream that leaves the lip moving outwards and curls down
    as it falls (not a straight rod), splashing where it lands."""
    p0, p1 = Vector(lip), Vector(to)
    pts = []
    for i in range(n):
        u = i / (n - 1)
        h = p0.lerp(p1, u)
        # out first, then down: the horizontal run front-loaded, the fall back-loaded (a ballistic curl)
        hz = 1.0 - (1.0 - u) ** 2
        x = p0.x + (p1.x - p0.x) * hz
        y = p0.y + (p1.y - p0.y) * hz
        z = p0.z + (p1.z - p0.z) * (u ** 1.7)
        pts.append(Vector((x, y, z)))
    bm = bmesh.new()
    seg = 8
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        q = d.to_track_quat("Z", "Y")
        r = r0 + (r1 - r0) * (i / (n - 1)) ** 0.7
        rings.append([bm.verts.new(p + q @ Vector((math.cos(a) * r, math.sin(a) * r * 0.75, 0.0)))
                      for a in [2 * math.pi * k / seg for k in range(seg)]])
    for A, B in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    me.materials.append(mat("h19_liquor_pour", (0.16, 0.09, 0.035), rough=0.08, spec=0.7))
    rr = random.Random(seed)
    piv = _empty(name + "_piv", tuple(p0))
    ob.parent = piv
    ob.matrix_parent_inverse = Matrix.Translation(-p0)
    for f in range(1, frames + 1):
        k = 0.0 if f < f0 else min(1.0, (f - f0 + 1) / 3.0)
        piv.scale = (max(0.001, k * (1.0 + 0.12 * rr.uniform(-1, 1))), max(0.001, k * (1.0 + 0.12 * rr.uniform(-1, 1))), max(0.001, k))
        piv.keyframe_insert("scale", frame=f)
    # the splash: droplets jumping up and falling round the landing point, over and over
    dm = mat("h19_liquor_pour", (0.16, 0.09, 0.035), rough=0.08, spec=0.7)
    for j in range(drops):
        b = ball(f"{name}_drop{j}", rr.uniform(0.012, 0.022), tuple(p1), dm, subdiv=1)
        per = rr.randint(9, 15)
        ph = rr.randint(0, per)
        ang = rr.uniform(0, 2 * math.pi)
        sp = rr.uniform(0.6, 1.1)
        for f in range(1, frames + 1):
            if f < f0:
                b.location = p1
                b.scale = (0.001, 0.001, 0.001)
            else:
                t = ((f + ph) % per) / 30.0
                b.location = p1 + Vector((math.cos(ang) * sp * 0.25 * t * 3, math.sin(ang) * sp * 0.25 * t * 3, max(0.0, 1.3 * t - 4.9 * t * t)))
                b.scale = (1, 1, 1)
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("scale", frame=f)
    return ob


def pool(name, at, r0, r1, f0, f1, frames, sx=1.0):
    """A spreading puddle of liquor on the ground: a flat, ragged-edged blob (not a round disc)."""
    rg = random.Random(sum(map(ord, name)))
    bm = bmesh.new()
    n = 28
    rad = [1.0] * n
    for _ in range(4):           # a few lobes, smoothed round the rim
        c, w, a = rg.randrange(n), rg.uniform(2, 5), rg.uniform(-0.25, 0.3)
        for k in range(n):
            d = min(abs(k - c), n - abs(k - c))
            rad[k] += a * math.exp(-(d / w) ** 2)
    vs = [bm.verts.new((math.cos(2 * math.pi * k / n) * rad[k] * rg.uniform(0.95, 1.05),
                        math.sin(2 * math.pi * k / n) * rad[k] * rg.uniform(0.95, 1.05), 0.0)) for k in range(n)]
    bm.faces.new(vs)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    me.materials.append(liquor_mat())
    ob.location = (at[0], at[1], at[2] + 0.004)
    for f in range(1, frames + 1):
        u = 0.0 if f < f0 else min(1.0, (f - f0) / max(1, f1 - f0))
        rr = 0.001 if f < f0 else r0 + (r1 - r0) * (1 - (1 - u) ** 2)
        ob.scale = (rr * sx, rr, 1.0)
        ob.keyframe_insert("scale", frame=f)
    return ob


def splinters(name, at, f0, frames, n=7, seed=0, floor=0.0):
    """Bits of stave and spray flying from an axe blow."""
    rr = random.Random(seed)
    wood = mat("h19_splinter", (0.5, 0.36, 0.2), rough=0.8)
    for i in range(n):
        ob = box(f"{name}{i}", (rr.uniform(0.03, 0.08), 0.015, rr.uniform(0.08, 0.2)), (0, 0, 0), wood if i % 3 else liquor_mat())
        v = Vector((rr.uniform(-1.2, 1.2), rr.uniform(-1.2, 1.2), rr.uniform(1.0, 2.6)))
        p0 = Vector(at)
        for f in range(1, frames + 1):
            t = (f - f0) / 30.0
            if t < 0:
                p = p0
                sc = 0.001
            else:
                p = p0 + v * t + Vector((0, 0, -4.9 * t * t))
                if p.z < floor + 0.01:
                    p.z = floor + 0.01
                    v = Vector((0, 0, 0)) if t > 0.3 else v
                sc = 1.0
            ob.location = p
            ob.scale = (sc, sc, sc)
            ob.rotation_euler = (t * 9.0 * (i % 2 * 2 - 1), t * 5.0, 0)
            for path in ("location", "scale", "rotation_euler"):
                ob.keyframe_insert(path, frame=f)


def drain(at, yaw=0.0):
    """A cast-iron gutter grating."""
    iron = mat("h19_grate", (0.05, 0.05, 0.05), rough=0.45, metal=0.6)
    hole = mat("h19_drainhole", (0.0, 0.0, 0.0), rough=1.0)
    parts = [box("drain_hole", (0.5, 0.75, 0.01), (0, 0, 0.003), hole)]
    for k in range(7):
        parts.append(box("drain_bar", (0.04, 0.75, 0.03), (-0.21 + k * 0.07, 0, 0.015), iron))
    parts.append(box("drain_frame", (0.56, 0.06, 0.035), (0, -0.39, 0.017), iron))
    parts.append(box("drain_frame", (0.56, 0.06, 0.035), (0, 0.39, 0.017), iron))
    ob = join(parts, "drain", origin=Vector((0, 0, 0)))
    ob.location = at
    ob.rotation_euler.z = math.radians(yaw)
    return ob


def street_props(spec, bp, mats, mouth, frames, cam):
    """set_opts for h19_street: "barrels": [[x, y, z], ...] standing (or [x, y, z, rx, ry, rz] lying), "drain": [x, y, z],
    "smash": {"at": [x, y, z], "hits": [f, ...]}: the barrel the axe goes into (its head breaks at the first hit, liquor
    gushes out over `run` to a pool), "tip": {"at": [x, y, z], "pivot": [x, y, z], "keys": [[f, deg], ...], "axis": "Y",
    "stream": [[x, y, z], ...], "f0": f}: a barrel tipped over the gutter, "pools": [[x, y, z, r0, r1, f0, f1], ...]."""
    o = spec.get("set_opts", {})
    if o.get("drain"):
        drain(o["drain"], o.get("drain_yaw", 0.0))
    for i, b in enumerate(o.get("barrels", [])):
        ob, lid = barrel(f"barrel{i}", tuple(b[:3]), lid=True)
        if len(b) > 3:
            for x in (ob, lid):
                if x is None:
                    continue
                piv = Vector(b[:3])
                rot = Matrix.Rotation(math.radians(b[3]), 4, "X") @ Matrix.Rotation(math.radians(b[4]), 4, "Y") @ Matrix.Rotation(math.radians(b[5]), 4, "Z")
                x.matrix_world = Matrix.Translation(piv) @ rot @ Matrix.Translation(-piv) @ x.matrix_world
    sm = o.get("smash")
    if sm:
        at = tuple(sm["at"])
        ob, lid = barrel("smash_barrel", at, lid=True)
        hits = sm.get("hits", [40])
        _vis(lid, None, hits[0], frames)
        # the broken head: a few boards hanging askew, shown after the first blow
        head = mat("h19_barrel_head", (0.42, 0.3, 0.17), rough=0.75)
        bits = []
        for k, (dx, ang) in enumerate(((-0.14, 25), (0.0, -35), (0.14, 50))):
            bb = box(f"smash_board{k}", (0.09, 0.42, 0.025), (at[0] + dx, at[1], at[2] + 0.87), head)
            bb.rotation_euler = (math.radians(ang), math.radians(ang * 0.4), 0)
            bits.append(bb)
        brk = join(bits, "smash_broken", origin=Vector((at[0], at[1], at[2] + 0.87)))
        _vis(brk, hits[0], None, frames)
        # liquor brimming in the open top, then gushing over the side and running to the gutter
        surf = cyl("smash_surface", 0.24, 0.01, (at[0], at[1], at[2] + 0.8), liquor_mat(), seg=12)
        _vis(surf, hits[0], None, frames)
        for k, f in enumerate(hits):
            splinters(f"smash_spl{k}_", (at[0], at[1], at[2] + 0.92), f, frames, n=8, seed=k + 3, floor=at[2])
        if sm.get("run"):
            stream("smash_gush", sm["run"], sm.get("r", 0.035), hits[0] + 2, frames, wob=0.3, seed=5)
    tp = o.get("tip")
    if tp:
        ob, lid = barrel("tip_barrel", (0, 0, 0), lid=False)
        piv_e = _empty("tip_pivot", tuple(tp["pivot"]))
        off = Vector(tp["at"]) - Vector(tp["pivot"])
        ob.parent = piv_e
        ob.location = off
        surf = cyl("tip_surface", 0.245, 0.01, (0, 0, 0.87), liquor_mat(), seg=12)
        surf.parent = ob
        ax = {"X": 0, "Y": 1, "Z": 2}[tp.get("axis", "Y")]
        for f in range(1, frames + 1):
            r = [0.0, 0.0, 0.0]
            r[ax] = math.radians(_keyed(tp["keys"], f, 0.0))
            piv_e.rotation_euler = r
            piv_e.keyframe_insert("rotation_euler", frame=f)
        if tp.get("gush"):
            gg = tp["gush"]
            gush("tip_gush", gg["lip"], gg["to"], gg.get("r0", 0.05), gg.get("r1", 0.022), tp.get("f0", 1), frames, seed=7)
        elif tp.get("stream"):
            stream("tip_stream", tp["stream"], tp.get("r", 0.05), tp.get("f0", 60), frames, wob=0.3, seed=7)
    for i, pl in enumerate(o.get("pools", [])):
        x, y, z, r0, r1, f0, f1 = pl[:7]
        pool(f"pool{i}", (x, y, z), r0, r1, f0, f1, frames, sx=pl[7] if len(pl) > 7 else 1.0)


POST_EXTRA["h19_street"] = [street_props]


# ------------------------------------------------------------------ the Hall of Mirrors
def chandelier(name, at, s=1.0):
    """A crystal chandelier: tiers of glittering drops round a gilt stem, on a chain from the vault."""
    glass = mat("h19_crystal", (0.8, 0.78, 0.72), rough=0.08, metal=0.5, spec=1.0, emit=(1.0, 0.9, 0.7), emit_strength=0.35)
    gilt = mat("h19_gilt_plain", (0.62, 0.46, 0.2), rough=0.3, metal=0.9)
    x, y, z = at
    parts = [lathe(name + "_body", [(0.0, -0.95), (0.18, -0.85), (0.55, -0.45), (0.72, -0.1), (0.62, 0.05), (0.38, 0.35),
                                    (0.5, 0.6), (0.3, 0.85), (0.0, 1.0)], glass, seg=10)]
    parts.append(lathe(name + "_ring", [(0.78, -0.12), (0.8, -0.04), (0.74, 0.0), (0.72, -0.1)], gilt, seg=12))
    parts.append(cyl(name + "_stem", 0.05, 1.9, (0, 0, 0.0), gilt, seg=5))
    for i in range(10):
        a = i / 10 * 2 * math.pi
        parts.append(ball(name + "_drop", 0.07, (math.cos(a) * 0.8, math.sin(a) * 0.8, -0.28), glass, subdiv=1, scale=(1, 1, 1.8)))
    ob = join(parts, name)
    ob.scale = (s, s, s)
    ob.location = (x, y, z)
    top = z + 1.0 * s
    cyl(name + "_chain", 0.025, 12.5 - top, (x, y, (top + 12.5) / 2), gilt, seg=4)
    return ob


def set_hall(o):
    """The Hall of Mirrors: a long gallery, seventeen arched mirrors down one side facing seventeen arched windows down
    the other, red marble pilasters with gilt capitals, a painted barrel vault, crystal chandeliers in a line, a parquet
    floor; a long baize-covered table down the middle with the paper on it."""
    random.seed(o.get("seed", 28))
    W = o.get("width", 10.5) / 2
    y0, y1 = o.get("y0", -10.0), o.get("y1", 62.0)
    L_ = y1 - y0
    yc = (y0 + y1) / 2
    world(tuple(o.get("world", (0.5, 0.48, 0.44))), o.get("ambient", 0.6))
    box("hall_floor", (2 * W, L_, 0.1), (0, yc, -0.05), M_tex(o.get("floor_tex", "h19_parquet.png"), tile=o.get("floor_tile", 1.6),
                                                         color=tuple(o.get("floor_c", (0.8, 0.8, 0.8))), rough=o.get("floor_rough", 0.3)))
    wall = M_tex("h19_marble_green.png", tile=3.0, color=(0.9, 0.95, 0.9), rough=0.35)
    pale = M_tex("h19_portland.png", tile=4.0, color=(0.95, 0.92, 0.86), rough=0.5)
    red = M_tex("h19_marble_red.png", tile=2.0, rough=0.25)
    gilt = M_tex("h19_gilt.png", tile=1.0, rough=0.3, metal=0.85)
    mir = mirror_mat("h19_mirror", o.get("mirror_dim", 0.62))
    win = mat("h19_hall_win", tex="h19_arch_window.png", uv_fixed=True, tex_emit=True, emit_strength=o.get("win_e", 3.0), rough=1.0)
    H = o.get("wall_h", 9.0)
    bay = o.get("bay", 4.3)
    n = int(L_ / bay)
    for side in (-1, 1):
        x = side * W
        box(f"hall_wall{side}", (0.2, L_, H), (x + side * 0.1, yc, H / 2), pale)
        box(f"hall_dado{side}", (0.12, L_, 0.9), (x - side * 0.02, yc, 0.45), wall)
        box(f"hall_cornice{side}", (0.5, L_, 0.45), (x - side * 0.2, yc, H - 0.2), gilt)
        box(f"hall_frieze{side}", (0.25, L_, 0.6), (x - side * 0.1, yc, H - 0.75), pale)
        for i in range(n + 1):
            y = y0 + i * bay
            # pilaster between bays
            box(f"hall_pil{side}", (0.25, 0.8, H - 1.9), (x - side * 0.14, y, 0.9 + (H - 1.9) / 2), red)
            box(f"hall_cap{side}", (0.32, 1.0, 0.45), (x - side * 0.17, y, H - 1.2), gilt)
            box(f"hall_base{side}", (0.3, 0.95, 0.25), (x - side * 0.16, y, 1.0), gilt)
            if i == n:
                continue
            yb = y + bay / 2
            pn = arch_panel(f"hall_arch{side}", o.get("arch_w", 2.7), o.get("arch_h", 5.9), mir if side < 0 else win)
            pn.rotation_euler = (0, 0, math.radians(-90 if side < 0 else 90))
            pn.location = (x - side * 0.03, yb, 1.0)
            if side < 0 and o.get("mirror_frame"):
                # a heavy gilt moulding standing proud round the mirror's arch, so it reads as a framed glass
                aw, ah = o.get("arch_w", 2.7), o.get("arch_h", 5.9)
                rr_ = aw / 2 + 0.06
                outline = [(-rr_, -0.05), (-rr_, ah - aw / 2)]
                for k_ in range(1, 12):
                    a_ = math.pi - math.pi * k_ / 12
                    outline.append((rr_ * math.cos(a_), ah - aw / 2 + rr_ * math.sin(a_)))
                outline += [(rr_, ah - aw / 2), (rr_, -0.05)]
                fr = [Vector((x + 0.11 * side * -1, yb + u_, 1.0 + v_)) for (u_, v_) in outline]
                tube(f"hall_mframe", fr, o.get("mirror_frame", 0.09), gilt, seg=6)
                box("hall_msill", (0.3, aw + 0.4, 0.16), (x + 0.12, yb, 0.95), gilt)
            # gilt frame band round the arch top and a trophy panel above it
            box(f"hall_trophy{side}", (0.1, 1.5, 0.9), (x - side * 0.06, yb, 7.5), gilt)
            if side > 0:
                lt = light(f"hall_winlight{i}", "AREA", (x - 0.3, yb, 4.0), tuple(o.get("win_c", (0.92, 0.95, 1.0))),
                           o.get("win_light", 420.0), size=2.4, size_y=5.0, rot=(0, 90, 0))
    # painted barrel vault
    vault = M_tex("h19_vault.png", tile=3.2, rough=0.6)
    bm = bmesh.new()
    seg = 14
    rows = []
    for j in range(seg + 1):
        a = math.pi * j / seg
        rows.append([bm.verts.new((-W * math.cos(a), yy, H + o.get("vault_rise", 3.3) * math.sin(a))) for yy in (y0, y1)])
    uv = bm.loops.layers.uv.verify()
    for j in range(seg):
        f = bm.faces.new((rows[j][0], rows[j][1], rows[j + 1][1], rows[j + 1][0]))
        for lp in f.loops:
            co = lp.vert.co
            arc = (j + (1 if lp.vert in (rows[j + 1][0], rows[j + 1][1]) else 0)) / seg * math.pi * W
            lp[uv].uv = (arc / 3.2, co.y / 3.2)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z > 0:
            f.normal_flip()
    me = bpy.data.meshes.new("hall_vault")
    bm.to_mesh(me)
    bm.free()
    vo = bpy.data.objects.new("hall_vault", me)
    _TL.col().objects.link(vo)
    me.materials.append(vault)
    # end walls
    for yy in (y0, y1):
        box("hall_end", (2 * W, 0.2, H + 3.4), (0, yy, (H + 3.4) / 2), pale)
    # chandeliers down the middle
    for i, y in enumerate(o.get("chandeliers", [4.0, 12.6, 21.2, 29.8, 38.4, 47.0])):
        chandelier(f"chand{i}", (0.0, y, o.get("chand_z", 6.4)), o.get("chand_s", 1.0))
        if o.get("chand_light", 60.0):
            light(f"chand_l{i}", "POINT", (0.0, y, o.get("chand_z", 6.4) - 0.3), (1.0, 0.85, 0.62), o.get("chand_light", 60.0), size=0.6, shadow=False)
    # the long table, its chairs, the paper and the inkstand. "axis": "x" lays it across the hall (the camera's foreground)
    if o.get("table"):
        t = o["table"]
        baize = mat(f"h19_baize_{tuple(t.get('c', (0.03, 0.05, 0.03)))}", tuple(t.get("c", (0.03, 0.05, 0.03))), rough=0.95, spec=0.05)
        chair = mat("h19_chair", (0.3, 0.12, 0.08), rough=0.6)
        if t.get("axis") == "x":
            cx_, cy_, ln_, tw = t["x"], t["y"], t.get("len", 4.4), t.get("w", 1.0)
            th = t.get("h", 0.78)
            box("table_top", (ln_, tw, 0.05), (cx_, cy_, th - 0.025), baize)
            # the baize hangs to the floor all round, with a gilt-fringed edge
            box("table_cloth", (ln_ - 0.02, tw - 0.02, th - 0.05), (cx_, cy_, (th - 0.05) / 2), baize)
            box("table_fringe", (ln_ + 0.01, tw + 0.01, 0.05), (cx_, cy_, th - 0.08), gilt)
            paper = M_card("h19_treaty.png", rough=0.7)
            white = mat("h19_paper_white", (0.86, 0.84, 0.78), rough=0.8)
            for pp in t.get("papers", []):
                # [x, y, w, d, yaw, "treaty"|"white"]
                px, py, pw, pd = pp[:4]
                tr = len(pp) > 5 and pp[5] == "treaty"
                quad("paper", pw, pd, (px, py, th + (0.016 if tr else 0.003 + 0.001 * random.random())), paper if tr else white,
                     rot=(0, 0, pp[4] if len(pp) > 4 else 0))
            if t.get("blotter"):
                bx, by = t["blotter"]
                box("blotter", (0.62, 0.42, 0.012), (bx, by, th + 0.006), mat("h19_blotter", (0.22, 0.16, 0.12), rough=0.9))
            if t.get("inkstand"):
                ix, iy = t["inkstand"]
                ink = mat("h19_inkstand", (0.62, 0.46, 0.2), rough=0.22, metal=0.9)
                box("inkstand", (0.34, 0.2, 0.04), (ix, iy, th + 0.02), ink)
                for dx_ in (-0.09, 0.09):
                    cyl("inkpot", 0.045, 0.08, (ix + dx_, iy, th + 0.08), mat("h19_inkglass", (0.06, 0.06, 0.07), rough=0.08, spec=0.9), seg=8)
                    ball("inkcap", 0.03, (ix + dx_, iy, th + 0.13), ink, subdiv=1)
                cyl("pen_rest", 0.006, 0.2, (ix, iy - 0.06, th + 0.05), mat("h19_pen", (0.05, 0.04, 0.03), rough=0.3), seg=4, rot=(0, 90, 0))
            for ch in t.get("chairs", []):
                # [x, y, yaw]: a gilt armchair
                ch_ob = [box("chair_seat", (0.5, 0.5, 0.08), (0, 0, 0.46), chair), box("chair_back", (0.5, 0.07, 0.62), (0, 0.24, 0.82), chair)]
                for sx_ in (-1, 1):
                    for sy_ in (-1, 1):
                        ch_ob.append(box("chair_leg", (0.05, 0.05, 0.44), (sx_ * 0.21, sy_ * 0.21, 0.22), gilt))
                    ch_ob.append(box("chair_arm", (0.05, 0.45, 0.05), (sx_ * 0.24, 0.0, 0.66), gilt))
                ch_ob.append(box("chair_crest", (0.56, 0.09, 0.08), (0, 0.24, 1.15), gilt))
                cj = join(ch_ob, "chair", origin=Vector((0, 0, 0)))
                cj.rotation_euler.z = math.radians(ch[2] if len(ch) > 2 else 0)
                cj.location = (ch[0], ch[1], 0.0)
        else:
            tx, ty0, ty1 = t["x"], t["y0"], t["y1"]
            tw = t.get("w", 1.3)
            box("table_top", (tw, ty1 - ty0, 0.06), (tx, (ty0 + ty1) / 2, 0.77), baize)
            box("table_cloth", (tw - 0.04, ty1 - ty0 - 0.04, 0.72), (tx, (ty0 + ty1) / 2, 0.38), baize)
            for cy in t.get("chairs", []):
                box("chair_seat", (0.48, 0.48, 0.08), (tx - tw / 2 - 0.4, cy, 0.46), chair)
                box("chair_back", (0.08, 0.48, 0.6), (tx - tw / 2 - 0.62, cy, 0.8), gilt)
            if t.get("paper"):
                px, py = t["paper"]
                quad("treaty", 0.36, 0.48, (px, py, 0.805), M_card("h19_treaty.png", rough=0.7), rot=(0, 0, 90))
                ink = mat("h19_inkstand", (0.55, 0.42, 0.18), rough=0.3, metal=0.8)
                box("inkstand", (0.18, 0.3, 0.05), (px + 0.05, py + 0.38, 0.83), ink)
                cyl("inkpot", 0.04, 0.07, (px + 0.05, py + 0.33, 0.88), mat("h19_inkglass", (0.05, 0.05, 0.06), rough=0.1), seg=8)
    if o.get("fill"):
        # a soft warm fill from behind the camera (the newsreel men's lamps), so faces toward the lens read
        fx_, fy_, fz_, fe_, fs_ = o["fill"]
        light("hall_fill", "AREA", (fx_, fy_, fz_), (1.0, 0.93, 0.82), fe_, size=fs_, rot=(o.get("fill_tilt", 75), 0, 0), shadow=False)
    if o.get("planar", True):
        try:
            pd = bpy.data.lightprobes.new("hall_mirror_probe", "PLANE")
            po = bpy.data.objects.new("hall_mirror_probe", pd)
            _TL.col().objects.link(po)
            po.location = (-W + 0.035, yc, 3.95)
            po.rotation_euler = (0, math.radians(90), 0)
            po.scale = (3.1, L_ / 2, 1.0)
            try:
                pd.influence_distance = 0.12
            except Exception:
                pass
        except Exception as e:
            print("planar probe:", e)
    return {"floor": 0.0, "post": _post_people}


# ------------------------------------------------------------------ the parlour with the wireless set
def wireless_set(at, yaw=0.0):
    """A 1920 home-built receiver: a wooden cabinet with a dial panel, valves glowing on top, a horn loudspeaker."""
    x, y, z = at
    wood = mat("h19_cab_wood", (0.3, 0.18, 0.09), rough=0.45, spec=0.5)
    panel = mat("h19_wl_panel", tex="h19_wireless_panel.png", uv_fixed=True, rough=0.4)
    brass = mat("h19_brass", (0.6, 0.45, 0.2), rough=0.3, metal=0.85)
    horn_m = mat("h19_horn", (0.05, 0.045, 0.04), rough=0.35, spec=0.6)
    valve = mat("h19_valve", (1.0, 0.75, 0.45), emit=(1.0, 0.6, 0.25), emit_strength=3.0, rough=0.1)
    parts = [box("wl_cab", (0.62, 0.34, 0.28), (0, 0, 0.14), wood)]
    pn = quad("wl_panel", 0.58, 0.24, (0, -0.172, 0.14), panel, rot=(90, 0, 0))
    parts.append(pn)
    for k, dx in enumerate((-0.18, 0.0, 0.18)):
        parts.append(cyl("wl_valve", 0.025, 0.09, (dx, 0.05, 0.325), valve, seg=6))
    for dx in (-0.16, 0.16):
        parts.append(cyl("wl_knob", 0.03, 0.03, (dx, -0.19, 0.1), brass, seg=8, rot=(90, 0, 0)))
    # the horn: a gooseneck rising from the back and flaring out towards the room
    parts.append(cyl("wl_hornbase", 0.06, 0.05, (0.2, 0.08, 0.3), brass, seg=8))
    parts += tube("wl_neck", [Vector((0.2, 0.08, 0.32)), Vector((0.2, 0.1, 0.5)), Vector((0.2, 0.02, 0.62))], 0.025, horn_m, seg=6)
    hn = lathe("wl_horn", [(0.03, 0.0), (0.06, 0.12), (0.12, 0.22), (0.21, 0.28)], horn_m, seg=12)
    hn.rotation_euler = (math.radians(100), 0, 0)
    hn.location = (0.2, 0.0, 0.63)
    parts.append(hn)
    ob = join(parts, "wireless", origin=Vector((0, 0, 0)))
    ob.rotation_euler.z = math.radians(yaw)
    ob.location = (x, y, z)
    light("wl_valveglow", "POINT", (x, y + 0.05, z + 0.38), (1.0, 0.6, 0.3), 2.5, size=0.05, shadow=False)
    return ob


def set_parlour(o):
    """A small parlour at night: patterned wallpaper, picture rail, a coal fire under a mantelpiece with a clock and a
    picture, a curtained window onto the dark, a rug, an armchair, a table with the wireless set and a lamp."""
    random.seed(o.get("seed", 20))
    world(tuple(o.get("world", (0.25, 0.22, 0.2))), o.get("ambient", 0.35))
    W, D, H = o.get("w", 5.0) / 2, o.get("d", 5.4), o.get("h", 3.0)
    paper = M_tex("h19_wallpaper.png", tile=1.2, rough=0.85)
    wood = mat("h19_skirting", (0.22, 0.13, 0.07), rough=0.5)
    floor_m = M_tex("h19_parquet.png", tile=1.0, color=(0.55, 0.45, 0.35), rough=0.4)
    box("par_floor", (2 * W, D + 1.0, 0.1), (0, D / 2 - 0.5, -0.05), floor_m)
    box("par_ceiling", (2 * W, D + 1.0, 0.1), (0, D / 2 - 0.5, H + 0.05), mat("h19_ceiling", (0.62, 0.58, 0.5), rough=0.9))
    box("par_back", (2 * W, 0.1, H), (0, D + 0.05, H / 2), paper)
    for sx in (-1, 1):
        box("par_side", (0.1, D + 1.0, H), (sx * (W + 0.05), D / 2 - 0.5, H / 2), paper)
        box("par_skirt", (0.04, D + 1.0, 0.18), (sx * (W - 0.02), D / 2 - 0.5, 0.09), wood)
        box("par_rail", (0.04, D + 1.0, 0.05), (sx * (W - 0.02), D / 2 - 0.5, 2.2), wood)
    box("par_skirt_b", (2 * W, 0.04, 0.18), (0, D - 0.02, 0.09), wood)
    box("par_rail_b", (2 * W, 0.04, 0.05), (0, D - 0.02, 2.2), wood)
    quad("par_rug", 2.6, 1.9, (o.get("rug_x", -0.3), o.get("rug_y", 2.9), 0.006), M_card("h19_rug.png", rough=0.95), rot=(0, 0, 0))
    # fireplace on the back wall
    fx = o.get("fire_x", 1.2)
    marble = M_tex("h19_marble_green.png", tile=1.0, color=(0.5, 0.5, 0.48), rough=0.3)
    box("fire_l", (0.22, 0.25, 1.05), (fx - 0.62, D - 0.12, 0.525), marble)
    box("fire_r", (0.22, 0.25, 1.05), (fx + 0.62, D - 0.12, 0.525), marble)
    box("fire_mantel", (1.6, 0.34, 0.08), (fx, D - 0.15, 1.09), marble)
    box("fire_back", (1.02, 0.1, 0.9), (fx, D - 0.02, 0.45), mat("h19_soot", (0.02, 0.02, 0.02), rough=0.95))
    coals = mat("h19_coals", (0.1, 0.05, 0.03), emit=(1.0, 0.35, 0.08), emit_strength=o.get("fire_e", 4.0), rough=0.9)
    for k in range(9):
        ball("coal", 0.06, (fx + random.uniform(-0.3, 0.3), D - 0.12 + random.uniform(-0.06, 0.06), 0.22 + random.uniform(0, 0.12)),
             coals, subdiv=1, scale=(1.2, 1.0, 0.8))
    box("fire_grate", (0.7, 0.2, 0.05), (fx, D - 0.12, 0.18), mat("h19_iron", (0.06, 0.06, 0.06), rough=0.5, metal=0.6))
    fl = light("fire_glow", "POINT", (fx, D - 0.35, 0.4), (1.0, 0.45, 0.15), o.get("fire_light", 60.0), size=0.3)
    FLICKER.append((fl, coals, o.get("fire_light", 60.0) * _TL.LIGHT_SCALE, "lamp", 0.35, 3))
    # the clock and a picture above
    clock = mat("h19_clock", (0.2, 0.12, 0.06), rough=0.4)
    box("clock", (0.26, 0.12, 0.3), (fx, D - 0.18, 1.28), clock)
    cyl("clock_face", 0.08, 0.01, (fx, D - 0.245, 1.3), mat("h19_clockface", (0.85, 0.82, 0.72), rough=0.6), seg=12, rot=(90, 0, 0))
    quad("picture", 0.9, 0.62, (fx, D - 0.02, 1.85), M_card("h19_picture.png", rough=0.6), rot=(90, 0, 180))
    # the window on the left wall: night outside, curtains
    wy = o.get("win_y", 2.2)
    night = mat("h19_night", (0.02, 0.025, 0.04), emit=(0.05, 0.06, 0.1), emit_strength=1.0, rough=0.2, spec=0.8)
    quad("par_night", 1.1, 1.5, (-W + 0.01, wy, 1.55), night, rot=(90, 0, 90))
    quad("par_sash", 1.1, 1.5, (-W + 0.02, wy, 1.55), M_card("h19_sash.png", rough=0.5, tex_alpha=False), rot=(90, 0, 90))
    cur = mat("h19_curtain", (0.25, 0.06, 0.05), rough=0.95)
    for dy in (-0.75, 0.75):
        box("curtain", (0.08, 0.4, 2.3), (-W + 0.08, wy + dy, 1.2), cur)
    # furniture
    t = o.get("table", [-0.6, 3.05])
    tw = mat("h19_table_wood", (0.25, 0.14, 0.07), rough=0.4, spec=0.5)
    box("table_top", (1.0, 0.7, 0.04), (t[0], t[1], 0.74), tw)
    for dx in (-0.44, 0.44):
        for dy in (-0.3, 0.3):
            box("table_leg", (0.05, 0.05, 0.72), (t[0] + dx, t[1] + dy, 0.36), tw)
    quad("table_cloth", 1.05, 0.75, (t[0], t[1], 0.763), mat("h19_tablecloth", (0.7, 0.66, 0.58), rough=0.9), rot=(0, 0, 0))
    wireless_set((t[0] + o.get("set_dx", 0.0), t[1] + 0.05, 0.765), o.get("set_yaw", 0.0))
    if o.get("paper_on_table", True):
        quad("table_paper", 0.42, 0.56, (t[0] - 0.33, t[1] - 0.12, 0.77), M_card("h19_newspaper.png", rough=0.8), rot=(0, 0, 18))
    lx, ly = o.get("lamp", [t[0] + 0.42, t[1] + 0.2])
    cyl("lamp_stem", 0.02, 0.4, (lx, ly, 0.97), mat("h19_brass", (0.6, 0.45, 0.2), rough=0.3, metal=0.85), seg=6)
    _TL.lamp("par_lamp", (lx, ly, 1.25), energy=o.get("lamp_e", 90.0), shade_r=0.17, shade_h=0.2, seed=2)
    chair_m = mat("h19_armchair", tuple(o.get("chair_c", (0.22, 0.12, 0.08))), rough=0.85)
    for (cx, cy, cyaw) in o.get("chairs", []):
        parts = [box("ch_seat", (0.7, 0.65, 0.42), (0, 0, 0.21), chair_m), box("ch_back", (0.7, 0.18, 0.95), (0, 0.3, 0.48), chair_m)]
        for sx in (-1, 1):
            parts.append(box("ch_arm", (0.14, 0.62, 0.62), (sx * 0.3, 0.0, 0.31), chair_m))
        ch = join(parts, "armchair", origin=Vector((0, 0, 0)))
        ch.rotation_euler.z = math.radians(cyaw)
        ch.location = (cx, cy, 0)
    light("par_fill", "AREA", (0.5, 0.5, 2.8), (0.95, 0.85, 0.72), o.get("fill", 40.0), size=2.0, rot=(0, 0, 0), shadow=False)
    return {"floor": 0.0, "post": _post_people}


# ------------------------------------------------------------------ the sealed doorway
GOLD_ROUGH = [0.13]
GOLD_METAL = [1.0]


def gold_mat():
    r, mt = GOLD_ROUGH[0], GOLD_METAL[0]
    return mat("h19_gold" if (r, mt) == (0.13, 1.0) else f"h19_gold_{r}_{mt}", (1.0, 0.76, 0.34), rough=r, metal=mt, spec=0.9)


def gold_leaf_mat():
    return mat(f"h19_gold_leafm_{GOLD_ROUGH[0]}_{GOLD_METAL[0]}", (1.0, 1.0, 1.0), tex="h19_gold_leaf.png", tile=0.45, rough=GOLD_ROUGH[0] + 0.04,
               metal=GOLD_METAL[0], spec=0.9)


def guardian(name, at, yaw=0.0):
    """A life-size black guardian statue with a gilded kilt, collar and headdress, a staff in its hand."""
    blk = mat("h19_ebony", (0.025, 0.022, 0.02), rough=0.3, spec=0.7)
    g = gold_mat()
    parts = [box(name + "_base", (0.55, 0.9, 0.12), (0, 0, 0.06), blk)]
    for sx in (-1, 1):
        parts.append(box(name + "_leg", (0.14, 0.16, 0.8), (sx * 0.1, -0.08 if sx > 0 else 0.08, 0.52), blk))
    parts.append(lathe(name + "_kilt", [(0.0, 0.92), (0.2, 0.92), (0.26, 0.62), (0.0, 0.62)], g, seg=8, sy=0.75))
    parts.append(lathe(name + "_torso", [(0.0, 0.92), (0.17, 0.92), (0.22, 1.38), (0.12, 1.46), (0.0, 1.46)], blk, seg=8, sy=0.65))
    parts.append(lathe(name + "_collar", [(0.13, 1.4), (0.24, 1.36), (0.25, 1.33), (0.12, 1.38)], g, seg=10, sy=0.7))
    parts.append(ball(name + "_head", 0.11, (0, -0.01, 1.58), blk, subdiv=1, scale=(0.9, 1.0, 1.15)))
    parts.append(lathe(name + "_nemes", [(0.0, 1.73), (0.14, 1.7), (0.16, 1.56), (0.2, 1.36), (0.0, 1.36)], g, seg=8, sy=0.7))
    for sx in (-1, 1):
        parts.append(box(name + "_arm", (0.09, 0.1, 0.55), (sx * 0.25, 0, 1.12), blk))
    parts.append(cyl(name + "_staff", 0.02, 1.7, (-0.3, -0.12, 0.95), g, seg=5))
    ob = join(parts, name, origin=Vector((0, 0, 0)))
    ob.rotation_euler.z = math.radians(yaw)
    ob.location = at
    return ob


def gilded_couch(name, at, yaw=0.0, length=1.8):
    """A ritual couch: a long gilded frame on animal legs, beast heads rearing at the front."""
    g = gold_mat()
    parts = [box(name + "_bed", (length, 0.6, 0.12), (0, 0, 0.7), g)]
    for sx in (-1, 1):
        parts.append(box(name + "_rail", (length, 0.06, 0.18), (0, sx * 0.3, 0.62), g))
        for ex in (-length / 2 + 0.1, length / 2 - 0.1):
            parts.append(cyl(name + "_leg", 0.05, 0.62, (ex, sx * 0.25, 0.31), g, seg=6))
        # a tall neck and a beast's head at the front corners
        parts.append(box(name + "_neck", (0.12, 0.1, 0.55), (length / 2 - 0.05, sx * 0.27, 1.0), g))
        parts.append(ball(name + "_bhead", 0.13, (length / 2 + 0.02, sx * 0.27, 1.3), g, subdiv=1, scale=(1.4, 0.8, 0.9)))
        parts.append(box(name + "_tail", (0.08, 0.06, 0.35), (-length / 2 + 0.03, sx * 0.27, 0.9), g))
    ob = join(parts, name, origin=Vector((0, 0, 0)))
    ob.rotation_euler.z = math.radians(yaw)
    ob.location = at
    return ob


def lion_couch(name, at, yaw=0.0, length=1.9):
    """A ritual couch side-on: a gilded bed on lion legs, two tall lion heads rearing at the front with round muzzles and
    ears (smooth gold, so the candle runs over them), the tails curling up at the back."""
    g = gold_mat()
    parts = [box(name + "_bed", (length, 0.62, 0.1), (0, 0, 0.72), gold_leaf_mat())]
    for sx in (-1, 1):
        parts.append(box(name + "_rail", (length, 0.05, 0.16), (0, sx * 0.31, 0.62), g))
        for ex in (-length / 2 + 0.1, length / 2 - 0.1):
            parts.append(_smooth(lathe(name + "_leg", [(0.0, 0.0), (0.08, 0.0), (0.07, 0.06), (0.045, 0.12), (0.055, 0.45), (0.035, 0.67),
                                                       (0.0, 0.67)], g, seg=8, loc=(ex, sx * 0.25, 0.0))))
        hx_ = length / 2 - 0.02
        parts.append(_smooth(lathe(name + "_neck", [(0.075, 0.0), (0.09, 0.3), (0.085, 0.52)], g, seg=8, loc=(hx_, sx * 0.25, 0.72))))
        parts.append(_smooth(ball(name + "_lhead", 0.15, (hx_ + 0.03, sx * 0.25, 1.36), g, subdiv=2, scale=(1.05, 0.95, 1.0))))
        parts.append(_smooth(ball(name + "_muzzle", 0.085, (hx_ + 0.16, sx * 0.25, 1.31), g, subdiv=2, scale=(1.0, 0.9, 0.8))))
        for ey in (-1, 1):
            parts.append(_smooth(ball(name + "_ear", 0.045, (hx_ - 0.02, sx * 0.25 + ey * 0.1, 1.5), g, subdiv=1, scale=(0.6, 1.0, 1.0))))
        parts.append(_smooth(ball(name + "_mane", 0.2, (hx_ - 0.04, sx * 0.25, 1.18), g, subdiv=2, scale=(0.7, 1.0, 1.1))))
        parts += tube(name + "_tail", [(-hx_, sx * 0.25, 0.7), (-hx_ - 0.08, sx * 0.25, 0.9), (-hx_ - 0.02, sx * 0.25, 1.08)], 0.025, g, seg=6)
    ob = join(parts, name, origin=Vector((0, 0, 0)))
    ob.rotation_euler.z = math.radians(yaw)
    ob.location = at
    return ob


def gold_chest(name, at, yaw=0.0, w=0.8, d=0.5, h=0.5, lid="round"):
    """A gilded chest on short legs; its lid rounded (a long smooth curve the candle's highlight slides along) or gabled."""
    g = gold_mat()
    gl = gold_leaf_mat()
    parts = [box(name + "_body", (w, d, h - 0.1), (0, 0, 0.1 + (h - 0.1) / 2), gl)]
    parts.append(box(name + "_band", (w + 0.02, d + 0.02, 0.04), (0, 0, h - 0.02), g))
    parts.append(box(name + "_foot", (w + 0.03, d + 0.03, 0.04), (0, 0, 0.12), g))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(box(name + "_leg", (0.06, 0.06, 0.1), (sx * (w / 2 - 0.04), sy * (d / 2 - 0.04), 0.05), g))
    if lid == "round":
        # a half cylinder along X, the curve on top (the lathe's -X side turns up when its axis is laid along X)
        lo = lathe(name + "_lid", [(0.0, -w / 2), (d / 2, -w / 2), (d / 2, w / 2), (0.0, w / 2)], g, seg=10, a0=90, a1=270)
        lo.scale = (0.55, 1.0, 1.0)
        lo.rotation_euler = (0, math.radians(90), 0)
        lo.location = (0, 0, h)
        parts.append(_smooth(lo))
    else:
        for sy in (-1, 1):
            pl = box(name + "_roof", (w + 0.02, d * 0.56, 0.03), (0, sy * d * 0.24, h + 0.08), g)
            pl.rotation_euler.x = math.radians(sy * 22)
            parts.append(pl)
    ob = join(parts, name, origin=Vector((0, 0, 0)))
    ob.rotation_euler.z = math.radians(yaw)
    ob.location = at
    return ob


def gold_wheel(name, at, rot=(78, 0, 0), r=0.48, spokes=6):
    g = gold_mat()
    parts = [_smooth(lathe(name + "_rim", [(r - 0.04, -0.03), (r, -0.03), (r, 0.03), (r - 0.04, 0.03), (r - 0.04, -0.03)], g, seg=20))]
    parts.append(_smooth(lathe(name + "_hub", [(0.0, -0.1), (0.07, -0.1), (0.1, 0.0), (0.07, 0.1), (0.0, 0.1)], g, seg=10)))
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        parts += tube(name + "_spoke", [(math.cos(a) * 0.08, math.sin(a) * 0.08, 0), (math.cos(a) * (r - 0.03), math.sin(a) * (r - 0.03), 0)],
                      0.015, g, seg=5)
    ob = join(parts, name, origin=Vector((0, 0, 0)))
    ob.rotation_euler = [math.radians(v) for v in rot]
    ob.location = at
    return ob


def set_tomb(o):
    """The antechamber beyond the sealed doorway. The camera may stand outside, in the passage, behind the excavator
    ("cam_side": "passage"): the ragged hole in the plastered doorway framing the dark room, his candle pushed through
    it, and the gold - guardian statues (people from the cast, dressed by statue_dress), lion couches, chests, a chariot
    wheel - flashing in its light. Walls are rough plain plaster and dressed limestone, no repeating motif."""
    random.seed(o.get("seed", 22))
    GOLD_ROUGH[0] = o.get("gold_rough", 0.13)
    GOLD_METAL[0] = o.get("gold_metal", 1.0)
    world(tuple(o.get("world", (0.03, 0.025, 0.02))), o.get("ambient", 0.1))
    W, D, H = o.get("w", 3.2), o.get("d", 5.2), o.get("h", 2.9)
    back = o.get("back", -1.1)
    L = D - back
    rock = M_tex(o.get("rock_tex", "h19_limestone.png"), tile=o.get("rock_tile", 1.6), color=tuple(o.get("rock_c", (0.62, 0.55, 0.45))), rough=0.95)
    floor = M_tex(o.get("rock_tex", "h19_limestone.png"), tile=o.get("rock_tile", 1.2), color=tuple(o.get("floor_c", (0.45, 0.4, 0.33))), rough=0.95)
    box("tomb_floor", (2 * W, L + 0.2, 0.1), (0, back + L / 2, -0.05), floor)
    box("tomb_ceiling", (2 * W, L + 0.2, 0.1), (0, back + L / 2, H + 0.05), rock)
    for sx in (-1, 1):
        box("tomb_side", (0.2, L + 0.2, H), (sx * (W + 0.1), back + L / 2, H / 2), rock)
    box("tomb_back", (2 * W, 0.2, H), (0, back - 0.1, H / 2), rock)
    # the blocked doorway at y = D: rough plaster with a ragged hole broken through it
    seal = M_tex(o.get("seal_tex", "h19_plaster_seal.png"), tile=o.get("seal_tile", 1.0), color=tuple(o.get("seal_c", (0.72, 0.68, 0.6))), rough=0.95)
    hx, hz, hw, hh = o.get("hole", (0.3, 1.55, 0.36, 0.3))
    t = o.get("seal_t", 0.3)
    wall = box("seal_wall", (2 * W, t, H), (0, D + t / 2, H / 2), seal)
    bm = bmesh.new()
    rr = random.Random(o.get("seed", 22) + 1)
    # "hole_n": points round the break; "hole_jag": extra chipping (each point pushed in or out); "hole_flare": the
    # passage side of the break wider than the room side (plaster spalls off the face it was struck from)
    n = o.get("hole_n", 15)
    jag = o.get("hole_jag", 0.0)
    flare = o.get("hole_flare", 1.0)
    loops = []
    rad = [(rr.uniform(0.8, 1.1), rr.uniform(0.8, 1.12)) for _ in range(n)]
    chip = [(1.0 + rr.uniform(-jag, jag) * (1.6 if k % 3 == 0 else 1.0)) for k in range(n)] if jag else [1.0] * n
    chip2 = [c * (1.0 + rr.uniform(-jag, jag) * 0.6) for c in chip] if jag else chip
    for yy, ch, fl in ((D - 0.3, chip, 1.0), (D + t + 0.3, chip2, flare)):
        loops.append([bm.verts.new((hx + math.cos(2 * math.pi * k / n) * hw / 2 * rad[k][0] * ch[k] * fl, yy,
                                    hz + math.sin(2 * math.pi * k / n) * hh / 2 * rad[k][1] * ch[k] * fl)) for k in range(n)])
    bm.faces.new(loops[0])
    bm.faces.new(list(reversed(loops[1])))
    for k in range(n):
        bm.faces.new((loops[0][k], loops[0][(k + 1) % n], loops[1][(k + 1) % n], loops[1][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cme = bpy.data.meshes.new("hole_cutter")
    bm.to_mesh(cme)
    bm.free()
    # the broken edge shows the wall's dark mud-and-rubble core, not the smooth plaster face
    cme.materials.append(mat("h19_hole_core", tuple(o.get("core_c", (0.2, 0.17, 0.13))), rough=1.0, spec=0.1) if o.get("core_c") else seal)
    cutter = bpy.data.objects.new("hole_cutter", cme)
    _TL.col().objects.link(cutter)
    cutter.hide_render = True
    cutter.display_type = "WIRE"
    md = wall.modifiers.new("hole", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = cutter
    try:
        md.solver = "EXACT"
        md.material_mode = "TRANSFER"
    except Exception as e:
        print("hole boolean:", e)
    # broken plaster lumps on the lip of the hole and fallen on the passage floor
    for k in range(o.get("lumps", 7)):
        a = rr.uniform(math.pi * 1.1, math.pi * 1.9)
        ball("seal_lump", rr.uniform(0.03, 0.06), (hx + math.cos(a) * hw * 0.45, D + rr.uniform(0.02, t - 0.02), hz + math.sin(a) * hh * 0.5 + 0.02),
             seal, subdiv=1, scale=(1.3, 1.0, 0.7))
    for k in range(o.get("rubble", 10)):
        ball("seal_rubble", rr.uniform(0.04, 0.1), (hx + rr.uniform(-0.6, 0.6), D + t + rr.uniform(0.05, 0.5), 0.02), seal, subdiv=1,
             scale=(1.3, 1.0, 0.6))
    # the passage behind (where the camera may stand)
    pw = o.get("passage_w", 2.6)
    box("passage_back", (pw, 0.2, H), (hx, D + t + 3.0, H / 2), rock)
    for sx in (-1, 1):
        box("passage_side", (0.2, 3.0, H), (hx + sx * pw / 2, D + t + 1.5, H / 2), rock)
    box("passage_floor", (pw, 3.0, 0.1), (hx, D + t + 1.5, -0.05), floor)
    box("passage_roof", (pw, 3.0, 0.1), (hx, D + t + 1.5, H + 0.05), rock)
    pl = o.get("passage_at", [hx - 0.6, D + 1.8, 1.7])
    light("passage_glow", "POINT", tuple(pl), (1.0, 0.7, 0.4), o.get("passage_light", 6.0), size=0.3)
    if o.get("glow"):
        gx, gy, gz, ge = o["glow"]
        gl = light("tomb_spill", "POINT", (gx, gy, gz), (1.0, 0.66, 0.32), ge, size=0.25)
        FLICKER.append((gl, None, ge * _TL.LIGHT_SCALE, "lamp", 0.4, 8))
    # a second blocked doorway in the far wall, between the guardians: plaster a shade paler than the rock
    if o.get("doorway"):
        dx, dw, dh = o["doorway"]
        box("inner_seal", (dw, 0.08, dh), (dx, back + 0.04, dh / 2), M_tex(o.get("seal_tex", "h19_plaster_seal.png"), tile=o.get("seal_tile", 1.0),
                                                                            color=tuple(o.get("door_c", (0.62, 0.58, 0.5))), rough=0.95))
    # the statues' plinths (the statues themselves are people in the cast)
    blk = mat("h19_statue_plinth", (0.03, 0.026, 0.022), rough=0.35, spec=0.6)
    for pp in o.get("plinths", []):
        px, py = pp[:2]
        box("plinth", (0.56, 0.78, pp[2] if len(pp) > 2 else 0.1), (px, py, (pp[2] if len(pp) > 2 else 0.1) / 2), blk)
    # the gold
    for c in o.get("couches", []):
        lion_couch("couch", (c[0], c[1], 0.0), c[2], c[3] if len(c) > 3 else 1.9)
    for gd in o.get("guardians", []):
        guardian("guardian", (gd[0], gd[1], 0.0), gd[2])
    for k, ch in enumerate(o.get("chests", [])):
        x, y, yaw = ch[:3]
        dims = ch[3] if len(ch) > 3 else (0.8, 0.5, 0.5)
        gold_chest(f"chest{k}", (x, y, ch[5] if len(ch) > 5 else 0.0), yaw, *dims, lid=ch[4] if len(ch) > 4 else "round")
    for k, wh in enumerate(o.get("wheels", [])):
        gold_wheel(f"wheel{k}", (wh[0], wh[1], wh[2] if len(wh) > 2 else 0.47), rot=tuple(wh[3]) if len(wh) > 3 else (78, 0, 0))
    for k, bx in enumerate(o.get("boxes", [])):
        ball(f"oval_box{k}", 0.3, (bx[0], bx[1], 0.25), mat("h19_whitebox", (0.75, 0.72, 0.64), rough=0.6), subdiv=2, scale=(1.3, 0.8, 0.8))
    for k, va in enumerate(o.get("vases", [])):
        _smooth(lathe(f"vase{k}", [(0.0, 0.0), (0.12, 0.0), (0.16, 0.25), (0.08, 0.45), (0.11, 0.55), (0.0, 0.55)],
                      mat("h19_alabaster", (0.8, 0.76, 0.66), rough=0.3, spec=0.6), seg=12, loc=(va[0], va[1], 0.0)))
    return {"floor": 0.0, "post": _post_people}


SETS = {"h19_street": set_street, "h19_bog": set_bog, "h19_hall": set_hall, "h19_parlour": set_parlour, "h19_tomb": set_tomb}
