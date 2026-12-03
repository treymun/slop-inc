"""Sets for the 1919 event films: news and plague events. Registered in tape_sets.py.

Ten places beyond the trench line, same conventions as tape_sets_1919.py (metres, floor at z=0, the camera at -Y looking
toward +Y, the soldier faces -Y): a troopship's troop deck rolling in a swell, a field laboratory tent by lamplight, a
harbour quarantine checkpoint in the mist, a serum laboratory, a church turned emergency hospital, a demobilisation camp
riot at night, an abandoned headquarters, a field of new graves in the rain, an inoculation queue at an aid post and the
last trench at dawn.

Each builder returns its anchors with a "post" callable that tape_scene runs once the characters and the camera exist:
props that follow the soldier's bones (gauze mask, syringe, slide, pen, shovel, lantern, slung rifle) and rigs that need
the camera (it rides the rolling hull of the troopship). Animated set pieces (swinging hammocks, a flapping flag, fires,
a clicking telegraph key, a ringing telephone, a gramophone winding down) are keyed per frame over tape_lib.FRAMES.
Every sign and name is made up or period-generic. Textures: make_textures_ev_1919.py (evf_*.png).
"""

import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

import dress_1919 as DR
import tape_lib as _TL
import tape_sets_1919 as W1
from tape_lib import FLICKER, ball, box, cyl, light, mat, quad, slab, world

DEBUG = bool(os.environ.get("TAPE_EVDBG"))


def _frames():
    return _TL.FRAMES


def _interp(ob, kind="LINEAR", path=None):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in _TL._fcurves(ad.action):
            if path is None or fc.data_path == path:
                for kp in fc.keyframe_points:
                    kp.interpolation = kind


def _empty(name, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    _TL.col().objects.link(ob)
    ob.location = loc
    return ob


def _group(objs, pivot):
    """Parent loose objects to `pivot` keeping their world transforms (pivot unrotated when called)."""
    inv = pivot.matrix_world.inverted()
    for ob in objs:
        if ob.parent is None and ob is not pivot:
            ob.parent = pivot
            ob.matrix_parent_inverse = inv


def _new_objects(fn, *a, **k):
    before = set(bpy.data.objects)
    out = fn(*a, **k)
    return out, [o for o in bpy.data.objects if o not in before]


def keyed(keys, f, default=0.0):
    """Smoothstep between [frame, value] keys (value a number or a list)."""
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


def soften(obs, w=0.03, seg=2, smooth=True):
    """Round off hand-built boxes (a bevel modifier, smooth-shaded with sharp edges kept) so props stop reading as raw
    cubes next to the rigged characters (as tape_sets_ev.soften)."""
    for ob in (obs if isinstance(obs, (list, tuple)) else [obs]):
        if ob is None or ob.type != "MESH":
            continue
        md = ob.modifiers.new("soften", "BEVEL")
        md.width = w
        md.segments = seg
        md.limit_method = "ANGLE"
        if smooth:
            for p_ in ob.data.polygons:
                p_.use_smooth = True
            try:
                ob.data.set_sharp_from_angle(angle=math.radians(50))
            except Exception:
                pass
    return obs


def emissive(name, color, strength, base=None):
    return mat(name, base or color, emit=color, emit_strength=strength, rough=0.6)


def tube(name, a, b, r, m, seg=6):
    """A cylinder from point a to point b."""
    a, b = Vector(a), Vector(b)
    ob = cyl(name, r, max(1e-4, (b - a).length), (a + b) / 2, m, seg=seg)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    return ob


def mesh_from(name, verts, faces, m, smooth=False, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if uvs:
        uv = me.uv_layers.new()
        for poly in me.polygons:
            for li in poly.loop_indices:
                uv.data[li].uv = uvs[me.loops[li].vertex_index]
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    if m:
        me.materials.append(m)
    return ob


def volume_box(name, box_, density, color=(0.85, 0.85, 0.8), anis=0.2, noise_scale=1.4, drift=(0.3, 0.0, 0.0), emit=None,
               rise=None):
    """A soft volume (haze, smoke): density broken up by noise, thicker low down; the noise drifts over the shot."""
    x0, x1, y0, y1, z0, z1 = box_
    m = bpy.data.materials.new(f"evf_vol_{name}")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*color, 1.0)
    vol.inputs["Anisotropy"].default_value = anis
    if emit:
        vol.inputs["Emission Color"].default_value = (*emit[0], 1.0)
        vol.inputs["Emission Strength"].default_value = emit[1]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = noise_scale
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    grad = nt.nodes.new("ShaderNodeMath")
    grad.operation = "SUBTRACT"
    grad.inputs[0].default_value = 1.15
    nt.links.new(sep.outputs["Z"], grad.inputs[1])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(grad.outputs[0], mul.inputs[0])
    nt.links.new(nz.outputs["Fac"], mul.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    mul2.inputs[1].default_value = density * 2.2
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    nt.links.new(mul2.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    ob = box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m)
    # drift the noise through the box over the shot (the box stays put)
    n = _frames()
    sock = mp.inputs["Location"]
    for f, k in ((1, 0.0), (n + 1, 1.0)):
        sock.default_value = (drift[0] * k, drift[1] * k, (rise or drift[2]) * k * -1.0)
        sock.keyframe_insert("default_value", frame=f)
    if nt.animation_data and nt.animation_data.action:
        for fc in _TL._fcurves(nt.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    return ob, mul2


def follow(ob, M, off=(0, 0, 0), rot=None, frames=None, vis=None):
    """Key `ob` to a bone: M = per-frame world matrices, off in bone axes, rot a local Quaternion. vis(f) -> 0/1."""
    frames = frames or len(M)
    ob.rotation_mode = "QUATERNION"
    s0 = Vector(ob.scale)
    q0 = rot or Quaternion()
    for f in range(1, frames + 1):
        m = M[f - 1]
        R = m.to_3x3().normalized()
        ob.location = m.translation + R @ Vector(off)
        ob.rotation_quaternion = R.to_quaternion() @ q0
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_quaternion", frame=f)
        if vis is not None:
            v = vis(f)
            ob.scale = s0 * v
            ob.keyframe_insert("scale", frame=f)
    if vis is not None:
        _interp(ob, "CONSTANT", "scale")


def key_points(ob, frames, fn, rot_fn=None, scale_fn=None):
    """Key an object per frame: fn(f) -> location, rot_fn(f) -> Quaternion, scale_fn(f) -> scale vector/number."""
    ob.rotation_mode = "QUATERNION"
    for f in range(1, frames + 1):
        ob.location = fn(f)
        ob.keyframe_insert("location", frame=f)
        if rot_fn:
            ob.rotation_quaternion = rot_fn(f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        if scale_fn:
            s = scale_fn(f)
            ob.scale = (s, s, s) if isinstance(s, (int, float)) else s
            ob.keyframe_insert("scale", frame=f)


def body_frame(bp, f):
    """The soldier's own axes at frame f from his bones: right (toward his right hand side), forward, up."""
    la, ra = bp["LeftArm"][f - 1], bp["RightArm"][f - 1]
    right = (ra - la)
    right.z = 0
    right = right.normalized() if right.length > 1e-5 else Vector((1, 0, 0))
    up = Vector((0, 0, 1))
    fwd = up.cross(right)
    return right, fwd.normalized(), up


# ------------------------------------------------------------------ small props shared by several films
def gauze_mask(name, mouth, frames, vis=None, size=(0.15, 0.11)):
    """A 1918 gauze mask over nose and mouth: a pale padded square, slightly curved, with two dark tapes."""
    gm = mat("evf_gauze", (0.86, 0.85, 0.8), rough=1.0, spec=0.05)
    tape = mat("evf_tape_dark", (0.3, 0.28, 0.24), rough=1.0)
    root = _empty(name)
    w, h = size
    verts, faces = [], []
    cols, rows = 4, 2
    for j in range(rows + 1):
        for i in range(cols + 1):
            u, v = i / cols - 0.5, j / rows - 0.5
            verts.append((u * w, -0.022 * (1 - (2 * u) ** 2) - 0.006 * (1 - (2 * v) ** 2), v * h))
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i
            faces.append((a, a + 1, a + cols + 2, a + cols + 1))
    pad = mesh_from(f"{name}_pad", verts, faces, gm, smooth=True)
    sol = pad.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.008
    pad.parent = root
    for sz in (-1, 1):
        t = box(f"{name}_tie{sz}", (0.012, 0.09, 0.008), (sz * w * 0.5, 0.045, sz * h * 0.28), tape)
        t.parent = root
    root.rotation_mode = "QUATERNION"
    for f in range(1, frames + 1):
        mp, fwd, up = mouth[f - 1]
        side = up.cross(fwd)            # right-handed, as in tied_mask (fwd x up mirrored the pad sideways)
        root.location = mp + fwd * 0.012 + up * 0.028
        root.rotation_quaternion = Matrix((side, -fwd, up)).transposed().to_quaternion()
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)
        if vis is not None:
            v = vis(f)
            root.scale = (v, v, v)
            root.keyframe_insert("scale", frame=f)
    if vis is not None:
        _interp(root, "CONSTANT", "scale")
    return root


def tied_mask(name, mouth, frames, w_ang=58.0, h=0.09, lift=0.025, front=0.069, a=0.09, b=0.098, pad_col=(0.5, 0.485, 0.44),
              tape_col=(0.34, 0.31, 0.26), vis=None):
    """A 1918 surgeon's gauze mask: a flat pad of folded gauze wrapped round nose and mouth, hemmed top and bottom,
    tied behind the head with four tapes (the upper pair over the ears, the lower pair under them to the nape) knotted
    at the back. Local frame: x across the face, +y back into the head, z up; the head is an ellipse a across and b
    deep, the pad's front `front` ahead of the mouth point, its middle `lift` above it. The defaults fit the soldier
    mesh as measured (tape_scene's mouth point sits inside the face, at chin height: the face surface is ~0.15 ahead of
    the Head bone, mouth +0.06 and eyes +0.13 above it)."""
    gm = mat("evf_gauze_pad", pad_col, rough=1.0, spec=0.05)
    hem = mat("evf_gauze_hem", tuple(c * 0.82 for c in pad_col), rough=1.0, spec=0.05)
    tape = mat("evf_mask_tape", tape_col, rough=1.0)
    root = _empty(name)
    t0 = math.radians(w_ang)
    ra, rb = a + 0.006, b + 0.006
    cy = rb - front
    cols, rows = 8, 3
    verts, faces = [], []
    for j in range(rows + 1):
        z = (j / rows - 0.5) * h
        for i in range(cols + 1):
            t = -t0 + 2 * t0 * i / cols
            # the folded gauze stands a little proud over the nose, flatter toward the cheeks and the chin
            bulge = 0.006 * math.cos(t / t0 * math.pi / 2) * (1 - abs(2 * j / rows - 1) * 0.6)
            verts.append(((ra + bulge) * math.sin(t), cy - (rb + bulge) * math.cos(t), z))
    for j in range(rows):
        for i in range(cols):
            k = j * (cols + 1) + i
            faces.append((k, k + 1, k + cols + 2, k + cols + 1))
    pad = mesh_from(f"{name}_pad", verts, faces, gm, smooth=True)
    pad.parent = root
    for zz in (-h / 2, h / 2):
        hv = []
        for i in range(cols + 1):
            t = -t0 + 2 * t0 * i / cols
            for dz in (-0.006, 0.006):
                hv.append(((ra + 0.003) * math.sin(t), cy - (rb + 0.003) * math.cos(t), zz + dz))
        mesh_from(f"{name}_hem", hv, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(cols)], hem).parent = root
    # the tapes: ribbons from the pad's corners round the head to the knots at the back
    for zc, zb in ((h * 0.42, 0.05), (-h * 0.42, -0.035)):
        for s in (-1, 1):
            tv = []
            n_ = 12
            for i in range(n_ + 1):
                u = i / n_
                t = t0 + (math.pi - t0) * u
                z = zc + (zb - zc) * (3 * u * u - 2 * u ** 3)
                p = (s * (ra + 0.004) * math.sin(t), cy - (rb + 0.004) * math.cos(t), z)
                tv.append((p[0], p[1], p[2] - 0.0055))
                tv.append((p[0], p[1], p[2] + 0.0055))
            mesh_from(f"{name}_tape", tv, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n_)], tape).parent = root
        ball(f"{name}_knot", 0.011, (0, cy + rb + 0.008, zb), tape, subdiv=1).parent = root
        for s in (-1, 1):
            box(f"{name}_tail", (0.008, 0.004, 0.06), (s * 0.01, cy + rb + 0.012, zb - 0.03), tape, rot=(0, s * 12, 0)).parent = root
    for m_ in (gm, hem, tape):
        m_.use_backface_culling = False
    root.rotation_mode = "QUATERNION"
    for f in range(1, frames + 1):
        mp, fwd, up = mouth[f - 1]
        side = up.cross(fwd)            # right-handed: x across, y = -fwd (back into the head), z up
        root.location = mp + up * lift
        root.rotation_quaternion = Matrix((side, -fwd, up)).transposed().to_quaternion()
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)
        if vis is not None:
            v = vis(f)
            root.scale = (v, v, v)
            root.keyframe_insert("scale", frame=f)
    if vis is not None:
        _interp(root, "CONSTANT", "scale")
    return root


def hurricane_lamp(name, loc, energy, flicker=0.3, seed=0, glass=None):
    """W1.lantern without a hanging wire, returning (light, [parts]) so it can be carried or parented."""
    lo, parts = _new_objects(W1.lantern, name, loc, energy=energy, flicker=flicker, seed=seed)
    return lo, parts


# ------------------------------------------------------------------ 1. troopship troop deck
def roll_angle(o, f):
    r = o.get("roll", {})
    t = (f - 1) / 30.0
    return math.radians(r.get("amp", 4.5)) * math.sin(2 * math.pi * t / r.get("period", 6.5) + r.get("phase", 0.0))


def hull_matrix(o, f):
    pz = o.get("roll", {}).get("pivot_z", -2.0)
    return Matrix.Translation((0, 0, pz)) @ Matrix.Rotation(roll_angle(o, f), 4, "Y") @ Matrix.Translation((0, 0, -pz))


def hammock(name, cx, cy, z_hook, z_bed, length=1.95, width=0.92, sag=0.26, m=None, ropes=True):
    """A canvas hammock slung fore and aft: a sagging trough, its clews and lanyards up to the two beam hooks.
    Built round its own origin (the midpoint between the hooks) so it can swing as one piece."""
    m = m or mat("evf_hammock", (1.0, 0.96, 0.84), tex="canvas.png", tile=0.7, rough=1.0)
    rope = mat("evf_rope", (0.2, 0.17, 0.12), rough=1.0)
    root = _empty(name, (cx, cy, z_hook))
    cols, rows = 10, 6
    verts = []
    drop = z_hook - z_bed
    for j in range(rows + 1):
        for i in range(cols + 1):
            u, v = i / cols - 0.5, j / rows - 0.5
            along = 1 - (2 * u) ** 2
            across = 1 - (2 * v) ** 2
            # the canvas gathers toward the clews at each end
            wv = width * (0.35 + 0.65 * along ** 0.5)
            verts.append((v * wv, u * length, -drop - sag * along * across + 0.04 * (1 - along)))
    faces = []
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i
            faces.append((a, a + 1, a + cols + 2, a + cols + 1))
    uvs = [((k % (cols + 1)) / cols * 1.6, (k // (cols + 1)) / rows * 0.6) for k in range(len(verts))]
    ob = mesh_from(f"{name}_canvas", verts, faces, m, smooth=True, uvs=uvs)
    ob.data.materials[0].use_backface_culling = False
    ob.parent = root
    if ropes:
        for e in (-1, 1):
            end = Vector((0, e * length / 2, -drop + 0.04))
            hook = Vector((0, e * (length / 2 + 0.55), 0))
            for s in (-1, 0, 1):
                tube(f"{name}_clew", end + Vector((s * 0.07, 0, 0)), hook, 0.004, rope, seg=4).parent = root
    return root


def kitbag(name, loc, h=0.75, r=0.17, m=None):
    m = m or mat("evf_kitbag", (0.42, 0.38, 0.28), rough=1.0)
    b = cyl(name, r, h, loc, m, seg=8, r2=r * 0.8)
    cyl(f"{name}_neck", r * 0.45, 0.08, (loc[0], loc[1], loc[2] + h / 2 + 0.03), m, seg=6)
    return b


def set_ev_hold(o):
    """A troopship's troop deck seen along its length: riveted cream-painted plating, ribs and deck beams, portholes on
    both sides, hammocks slung fore and aft from the beams over mess tables, kitbags and lifebelts, a ladder up to a
    bright hatch at the far end, a haze of tobacco smoke. The whole hull rolls about an axis under the deck
    (o["roll"]); the camera rides the hull (post), so the hammocks, the men in them and the hanging lamps swing while
    the sun patches from the portholes slide across the deck."""
    random.seed(o.get("seed", 21))
    n = _frames()
    world((0.42, 0.4, 0.36), o.get("ambient", 0.18))
    x0, x1, y0, y1, h = -2.3, 2.3, -3.6, 6.6, 2.45
    hull_objs = []
    before = set(bpy.data.objects)
    plate = mat("evf_hull", tex="evf_hull.png", tile=1.2, rough=0.55, spec=0.35)
    iron = mat("evf_iron", (0.62, 0.6, 0.54), tex="evf_hull.png", tile=0.4, rough=0.5, metal=0.2)
    deckm = mat("evf_deckm", tex="evf_deck.png", tile=1.3, rough=0.7)
    slab("deck", x0, x1, y0, y1, -0.05, 0.0, deckm)
    slab("deckhead", x0, x1, y0, y1, h, h + 0.05, plate)
    slab("side_l", x0 - 0.08, x0, y0, y1, 0, h, plate)
    slab("side_r", x1, x1 + 0.08, y0, y1, 0, h, plate)
    slab("bulkhead_aft", x0, x1, y1, y1 + 0.08, 0, h, plate)
    slab("bulkhead_fwd", x0, x1, y0 - 0.08, y0, 0, h, plate)
    # frames (ribs) up the sides, a stringer along them, deck beams overhead
    y = y0 + 0.3
    k = 0
    while y < y1:
        for sx in (x0, x1):
            d = 1 if sx == x0 else -1
            slab("rib", min(sx, sx + d * 0.1), max(sx, sx + d * 0.1), y - 0.03, y + 0.03, 0, h, iron)
        if k % 2 == 0:
            slab("beam", x0, x1, y - 0.04, y + 0.04, h - 0.2, h, iron)
            slab("beam_flange", x0, x1, y - 0.07, y + 0.07, h - 0.215, h - 0.2, iron)
        y += 0.6
        k += 1
    for sx in (x0, x1):
        d = 1 if sx == x0 else -1
        slab("stringer", min(sx, sx + d * 0.14), max(sx, sx + d * 0.14), y0, y1, 1.05, 1.1, iron)
    # a pillar down the middle line
    for yy in (0.9, 4.5):
        cyl("pillar", 0.06, h, (0.0, yy, h / 2), iron, seg=8)
    # stencilled bulkhead and a no-smoking board
    quad("stencil_deck", 1.5, 0.56, (-0.6, y1 - 0.01, 1.75), mat("evf_stencil", tex="evf_stencil_deck.png", uv_fixed=True, rough=0.6),
         rot=(90, 0, 0))
    # ladder to the hatch at the far end, the hatch a hard white square of daylight
    lx, ly = 1.15, y1 - 0.55
    wood = mat("evf_ladder", (0.5, 0.4, 0.28), tex="timber.png", tile=0.6, rough=0.8)
    for sx in (-0.28, 0.28):
        box("ladder_side", (0.05, 0.08, 3.0), (lx + sx, ly - 0.4, 1.3), wood, rot=(-22, 0, 0))
    for kk in range(9):
        z = 0.2 + kk * 0.27
        box("ladder_rung", (0.56, 0.18, 0.03), (lx, ly - 0.95 + kk * 0.11 + z * 0.0, z), wood, rot=(-22, 0, 0))
    slab("hatch_coaming", lx - 0.55, lx + 0.55, ly - 0.75, ly + 0.45, h - 0.02, h + 0.06, iron)
    hatch_e = o.get("hatch_e", 3.0)
    quad("hatch_sky", 1.0, 1.1, (lx, ly - 0.15, h + 0.07), emissive("evf_hatch_sky", (1.0, 0.98, 0.94), hatch_e), rot=(180, 0, 0))
    # portholes: brass rims, glass that shows sky and sea (the horizon slides as the ship rolls)
    rim = mat("evf_brass", (0.55, 0.42, 0.2), rough=0.35, metal=0.8)
    holes = []
    for side, sx in (("l", x0), ("r", x1)):
        pm = mat(f"evf_port_{side}", tex="evf_porthole.png", uv_fixed=True, tex_emit=True, emit_strength=o.get("port_e", 2.6), rough=0.3)
        # slide the horizon: the material's mapping offset follows the roll (port up when starboard down)
        nt = pm.node_tree
        tn = next(nd for nd in nt.nodes if nd.type == "TEX_IMAGE")
        mp = nt.nodes.new("ShaderNodeMapping")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
        tn.extension = "EXTEND"
        sgn = 1.0 if side == "l" else -1.0
        for f in range(1, n + 1):
            mp.inputs["Location"].default_value = (0.0, 0.25 + sgn * math.degrees(roll_angle(o, f)) * 0.035, 0.0)
            mp.inputs["Location"].keyframe_insert("default_value", frame=f)
        mp.inputs["Scale"].default_value = (1.0, 0.5, 1.0)
        for yy in o.get("ports", (-1.2, 1.2, 3.6, 6.0)):
            d = 1 if sx == x0 else -1
            px = sx + d * 0.012
            bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.035, major_segments=14, minor_segments=4,
                                             location=(px + d * 0.02, yy, 1.55), rotation=(0, math.radians(90), 0))
            tor = bpy.context.active_object
            tor.name = "port_rim"
            tor.data.materials.append(rim)
            g = cyl("port_glass", 0.15, 0.01, (px, yy, 1.55), pm, seg=14, rot=(0, 90, 0))
            g.visible_shadow = False
            holes.append((px, yy, 1.55, d))
    # mess tables and benches down each side under the hammocks
    tablem = mat("evf_table", (0.46, 0.36, 0.24), tex="timber.png", tile=0.8, rough=0.75)
    for tx in o.get("tables", (-1.45, 1.45)):
        slab("mess_table", tx - 0.38, tx + 0.38, -1.0, 4.4, 0.72, 0.76, tablem)
        for yy in (-0.8, 1.6, 4.2):
            slab("table_leg", tx - 0.04, tx + 0.04, yy - 0.04, yy + 0.04, 0, 0.72, tablem)
        for bx in (tx - 0.62, tx + 0.62):
            slab("bench", bx - 0.13, bx + 0.13, -1.0, 4.4, 0.42, 0.46, tablem)
            for yy in (-0.8, 1.6, 4.2):
                slab("bench_leg", bx - 0.03, bx + 0.03, yy - 0.03, yy + 0.03, 0, 0.42, tablem)
        # mess tins, a fanny of tea, a loaf, playing cards on the tables
        for yy in (-0.5, 0.6, 2.1, 3.5):
            DR.mess_tin(tx + random.uniform(-0.2, 0.2), yy, 0.76, yaw=random.uniform(0, 180))
        DR.dixie(tx, 1.3, 0.76)
    # lifebelts (cork jackets) hung on the ribs, rifles racked against the side, kitbags stacked
    belt = mat("evf_lifebelt", (0.72, 0.66, 0.52), rough=0.95)
    for (bx, by) in ((x0 + 0.13, -0.3), (x0 + 0.13, 2.1), (x1 - 0.13, 0.3), (x1 - 0.13, 3.9)):
        box("lifejacket", (0.08, 0.38, 0.5), (bx, by, 1.5), belt)
        box("lifejacket_band", (0.085, 0.385, 0.05), (bx, by, 1.42), mat("evf_band", (0.3, 0.26, 0.2), rough=1.0))
    for kk in range(5):
        W1.rifle(x1 - 0.18, -2.6 + kk * 0.16, lean=-12, yaw=90)
    for kk in range(7):
        kitbag("kitbag", (x0 + 0.3 + (kk % 3) * 0.3, -2.9 + (kk // 3) * 0.35, 0.38 + (0.0 if kk < 6 else 0.7)), m=None)
    hull_objs = [ob for ob in bpy.data.objects if ob not in before]
    pivot = _empty("hull_pivot", (0, 0, 0))
    _group(hull_objs, pivot)
    for f in range(1, n + 1):
        pivot.matrix_world = hull_matrix(o, f)
        pivot.keyframe_insert("location", frame=f)
        pivot.keyframe_insert("rotation_euler", frame=f)
    _interp(pivot)
    pivot.matrix_world = hull_matrix(o, 1)

    # --- things that hang: hammocks, lamps, kitbags on hooks - they stay plumb while the hull rolls round them
    sw = o.get("roll", {}).get("swing") or {}

    def plumb(ob, hook, n=n, lag=0.0, swing=None):
        """swing = (k, lag): it also swings about its hook (the fore-and-aft axis), k x the hull's roll `lag` frames late:
        a pendulum overshooting the roll, so the hammocks and lamps sway against the hull (and the camera on it)."""
        hook = Vector(hook)
        base = ob.location.copy()
        for f in range(1, n + 1):
            hw = hull_matrix(o, f) @ hook
            ob.location = base + (hw - hook)
            ob.keyframe_insert("location", frame=f)
            if swing:
                ob.rotation_euler = (0.0, swing[0] * roll_angle(o, f - swing[1]), 0.0)
                ob.keyframe_insert("rotation_euler", frame=f)
        _interp(ob)

    sw_h = (sw["k"], sw["lag"]) if sw else None
    sw_l = (sw.get("lamp_k", sw.get("k")), sw.get("lamp_lag", sw.get("lag"))) if sw else None
    for (hx, hy, zb) in o.get("hammocks", []):
        hm = hammock("hammock", hx, hy, h - 0.2, zb)
        plumb(hm, (hx, hy, h - 0.2), swing=sw_h)
    lamps = []
    for k, (lx_, ly_, le, drop_) in enumerate(o.get("lamps", [(-1.3, -0.35, 70.0, 0.2), (0.45, 2.3, 45.0, 0.42), (-0.4, 4.9, 35.0, 0.42)])):
        bulb = emissive(f"evf_bulb{k}", (1.0, 0.8, 0.5), 9.0)
        cage = mat("evf_cage", (0.15, 0.14, 0.12), rough=0.6, metal=0.5)
        lr = _empty(f"lamp{k}", (lx_, ly_, h - 0.2))
        tube(f"lamp{k}_flex", (0, 0, 0), (0, 0, -drop_), 0.006, cage).parent = lr
        ball(f"lamp{k}_bulb", 0.045, (0, 0, -drop_ - 0.08), bulb, subdiv=1).parent = lr
        cyl(f"lamp{k}_shade", 0.11, 0.06, (0, 0, -drop_ - 0.01), cage, seg=10, r2=0.04).parent = lr
        lo = light(f"lamp{k}_l", "POINT", (0, 0, -drop_ - 0.1), (1.0, 0.78, 0.5), le, size=0.06)
        lo.parent = lr
        plumb(lr, (lx_, ly_, h - 0.2), swing=sw_l)
        lamps.append(lr)
    for (kx, ky) in o.get("hung_bags", []):
        kb = kitbag("hung_bag", (kx, ky, h - 0.75), h=0.6)
        plumb(kb, (kx, ky, h - 0.2), swing=sw_h)
    # sun through the portholes: lights ride with each porthole but keep the sun's direction, so the patches slide
    sun_dir = Vector(o.get("sun_dir", (0.9, 0.25, -0.55))).normalized()
    for k, (px, py, pz, d) in enumerate(holes):
        if (d > 0) != (o.get("sun_side", "l") == "l"):
            continue
        sp = light(f"port_sun{k}", "SPOT", (px, py, pz), (1.0, 0.95, 0.85), o.get("port_sun", 650.0), size=0.05, spot=12)
        sp.data.spot_blend = 0.25
        sp.rotation_mode = "QUATERNION"
        sp.rotation_quaternion = (sun_dir * -1.0).to_track_quat("Z", "Y")
        plumb(sp, (px, py, pz))
    light("hatch_shaft", "SPOT", (lx, ly - 0.15, h + 1.0), (1.0, 0.97, 0.9), o.get("hatch_spot", 600.0), size=0.4, spot=40,
          rot=(0, 0, 0))
    light("hold_fill", "POINT", (0.4, -2.4, 1.9), (0.9, 0.84, 0.72), o.get("fill", 30.0), size=0.8, shadow=False)
    W1.extra_lights(o.get("lights", []))
    # tobacco haze so the porthole sun and the hatch show as shafts
    volume_box("hold_haze", (x0, x1, y0, y1, 0.0, h), o.get("haze", 0.022), color=(0.9, 0.88, 0.82), anis=0.45, noise_scale=0.9,
               drift=(0.0, 0.4, 0.1))

    def post(spec, bp, mats, mouth, frames, cam):
        # the camera is bolted to the hull: it rolls with the ship
        cam.parent = pivot
        cam.matrix_parent_inverse = Matrix.Identity(4)
        bpy.context.scene.frame_set(1)
        # men sitting at the tables ride with the hull too
        for i, ex in enumerate(spec.get("extras", [])):
            if ex.get("ride"):
                rt = bpy.data.objects.get(f"extra{i}_root")
                if rt:
                    rt.parent = pivot
                    rt.matrix_parent_inverse = Matrix.Identity(4)

    return {"floor": 0.0, "post": post}


# ------------------------------------------------------------------ shared furniture for the later films
def oil_lamp(name, loc, energy=70.0, seed=0, flicker=0.25, chimney=0.16):
    """A paraffin table lamp: brass font, glass chimney glowing round the flame, a warm point light."""
    x, y, z = loc
    brass = mat("evf_brass", (0.55, 0.42, 0.2), rough=0.35, metal=0.8)
    cyl(f"{name}_foot", 0.06, 0.02, (x, y, z + 0.01), brass, seg=10)
    cyl(f"{name}_stem", 0.018, 0.08, (x, y, z + 0.06), brass, seg=8)
    ball(f"{name}_font", 0.06, (x, y, z + 0.13), brass, subdiv=2, scale=(1, 1, 0.7))
    cyl(f"{name}_collar", 0.03, 0.03, (x, y, z + 0.18), brass, seg=8)
    glow = mat(f"{name}_chimney", (0.9, 0.85, 0.75), emit=(1.0, 0.74, 0.4), emit_strength=1.1, rough=0.1, alpha=0.55)
    cyl(f"{name}_chim", 0.028, chimney, (x, y, z + 0.2 + chimney / 2), glow, seg=10, r2=0.02)
    fl = mat(f"{name}_flame", (1, 0.8, 0.4), emit=(1.0, 0.75, 0.35), emit_strength=18.0)
    ball(f"{name}_fl", 0.009, (x, y, z + 0.235), fl, subdiv=1, scale=(1.6, 1.0, 2.2))
    lo = light(name, "POINT", (x, y, z + 0.25), (1.0, 0.72, 0.42), energy, size=0.04)
    FLICKER.append((lo, glow, energy * _TL.LIGHT_SCALE, "lamp", flicker, seed))
    return lo


def trestle_table(name, x0, x1, y0, y1, top, m=None, legs_in=0.12):
    m = m or mat("evf_table", (0.46, 0.36, 0.24), tex="timber.png", tile=0.8, rough=0.75)
    slab(f"{name}_top", x0, x1, y0, y1, top - 0.035, top, m)
    for xx in (x0 + legs_in, x1 - legs_in):
        for s in (-1, 1):
            # splayed trestle legs
            box(f"{name}_leg", (0.05, 0.05, top / math.cos(math.radians(12))), (xx, (y0 + y1) / 2 + s * (y1 - y0) * 0.28, top / 2 - 0.02), m,
                rot=(s * 12, 0, 0))
        slab(f"{name}_bar", xx - 0.03, xx + 0.03, y0 + 0.05, y1 - 0.05, top - 0.1, top - 0.06, m)


def camp_bed(name, cx, cy, yaw=0.0, top=0.42, length=1.9, width=0.7, blanket=True):
    """A folding camp bed: canvas on two side poles with X legs; a grey blanket over most of it."""
    pole = mat("w1_pole", (0.36, 0.25, 0.14), rough=0.7)
    cv = mat("evf_bedcanvas", (0.62, 0.58, 0.48), tex="canvas.png", tile=0.7, rough=1.0)
    before = set(bpy.data.objects)
    for s in (-1, 1):
        box(f"{name}_pole", (0.04, length, 0.04), (s * width / 2, 0, top - 0.02), pole)
    box(f"{name}_canvas", (width, length * 0.96, 0.015), (0, 0, top - 0.005), cv)
    for e in (-1, 1):
        for s in (-1, 1):
            box(f"{name}_xleg", (0.03, 0.03, top * 1.25), (s * width * 0.3, e * length * 0.38, top / 2), pole, rot=(0, s * 32, 0))
    if blanket:
        bl = mat("w1_blanket", tex="blanket_army.png", tile=0.9)
        box(f"{name}_blanket", (width + 0.08, length * 0.62, 0.05), (0, -length * 0.12, top + 0.03), bl)
        for s in (-1, 1):
            box(f"{name}_drape", (0.02, length * 0.62, 0.22), (s * (width / 2 + 0.05), -length * 0.12, top - 0.07), bl)
    piv = _empty(f"{name}_piv", (0, 0, 0))
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (cx, cy, 0)
    piv.rotation_euler = (0, 0, math.radians(yaw))
    return piv


def microscope(name, x, y, top, yaw=0.0, s=1.0, body=None):
    """A brass monocular microscope: black horseshoe foot, pillar, curved arm, the tube tilted back toward the
    observer, a round stage and a mirror below it. Built facing -Y (eyepiece toward +Y, the doctor's side)."""
    brass = mat("evf_brass", (0.55, 0.42, 0.2), rough=0.35, metal=0.8)
    black = mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    before = set(bpy.data.objects)
    box(f"{name}_foot", (0.13 * s, 0.11 * s, 0.025 * s), (0, -0.01 * s, 0.0125 * s), black)
    box(f"{name}_pillar", (0.035 * s, 0.035 * s, 0.11 * s), (0, 0.03 * s, 0.08 * s), black)
    # body="black": a black-lacquered arm and tube, brass only on the fittings (reads as an instrument, not a pale shape)
    bodym = black if body == "black" else brass
    box(f"{name}_arm", (0.03 * s, 0.03 * s, 0.17 * s), (0, 0.045 * s, 0.2 * s), bodym, rot=(-25, 0, 0))
    cyl(f"{name}_stage", 0.05 * s, 0.01 * s, (0, -0.02 * s, 0.14 * s), black, seg=12)
    tube_ = cyl(f"{name}_tube", 0.022 * s, 0.2 * s, (0, -0.005 * s, 0.25 * s), bodym, seg=12, rot=(-25, 0, 0))
    cyl(f"{name}_eye", 0.017 * s, 0.05 * s, (0, 0.045 * s, 0.355 * s), black, seg=10, rot=(-25, 0, 0))
    cyl(f"{name}_nose", 0.016 * s, 0.04 * s, (0, -0.045 * s, 0.165 * s), brass, seg=8, rot=(-25, 0, 0))
    cyl(f"{name}_knob", 0.022 * s, 0.012 * s, (0.035 * s, 0.05 * s, 0.22 * s), brass, seg=10, rot=(0, 90, 0))
    cyl(f"{name}_knob2", 0.022 * s, 0.012 * s, (-0.035 * s, 0.05 * s, 0.22 * s), brass, seg=10, rot=(0, 90, 0))
    cyl(f"{name}_mirror", 0.026 * s, 0.006 * s, (0, -0.02 * s, 0.07 * s), mat("evf_mirror", (0.8, 0.8, 0.78), rough=0.05, metal=1.0), seg=10,
        rot=(35, 0, 0))
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (x, y, top)
    piv.rotation_euler = (0, 0, math.radians(yaw))
    return piv


def open_book(name, cx, cy, top, page_tex, left_tex=None, yaw=0.0, w=0.24, h=0.18):
    """An open ledger lying on a table: dark board covers, two pages; the right-hand page carries `page_tex`.
    Built for a reader at +Y facing -Y when yaw=180 (text upright for him)."""
    cover = mat("evf_ledger_cover", (0.22, 0.1, 0.07), rough=0.6)
    before = set(bpy.data.objects)
    box(f"{name}_cover", (2 * w + 0.03, h + 0.02, 0.012), (0, 0, 0.006), cover)
    pm = mat(f"evf_page_{page_tex}", tex=page_tex, uv_fixed=True, rough=0.9)
    lm = mat(f"evf_page_{left_tex or 'plain'}", (0.86, 0.82, 0.7), tex=left_tex, uv_fixed=True, rough=0.9) if left_tex else \
        mat("evf_page_plain", (0.84, 0.8, 0.68), rough=0.95)
    quad(f"{name}_right", w, h, (w / 2 + 0.004, 0, 0.0135), pm, rot=(0, 0, 0))
    quad(f"{name}_left", w, h, (-w / 2 - 0.004, 0, 0.0135), lm, rot=(0, 0, 0))
    box(f"{name}_spine", (0.012, h, 0.004), (0, 0, 0.012), cover)
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (cx, cy, top)
    piv.rotation_euler = (0, 0, math.radians(yaw))
    return piv


def follow_pos(ob, M, off=(0, 0, 0), frames=None, rot=None, vis=None, world_off=(0, 0, 0)):
    """Key `ob` to a bone's position (bone-axis offset `off` plus a world offset) with a fixed world rotation."""
    frames = frames or len(M)
    if rot is not None:
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = rot
    s0 = Vector(ob.scale)
    for f in range(1, frames + 1):
        m = M[f - 1]
        ob.location = m.translation + m.to_3x3().normalized() @ Vector(off) + Vector(world_off)
        ob.keyframe_insert("location", frame=f)
        if vis is not None:
            ob.scale = s0 * vis(f)
            ob.keyframe_insert("scale", frame=f)
    if vis is not None:
        _interp(ob, "CONSTANT", "scale")


def _char_parts(who):
    """(armature, meshes) of "patient" or "extra{i}" (tape_scene names their roots <who>_root)."""
    root = bpy.data.objects.get(f"{who}_root")
    if root is None:
        return None, []
    arm = next((c for c in root.children if c.type == "ARMATURE"), None)
    if arm is None:
        return None, []
    return arm, [c for c in arm.children_recursive if c.type == "MESH"]


def soft_cap(who, color=(0.13, 0.115, 0.075), peak=True, scale=1.0, drop=0.0, dome=False, tag="cap"):
    """A soft khaki trench cap with a leather peak, worn over the generated steel helmet (sized from the head the way
    tape_scene.brodie_helmet is, but a wide flat crown pulled down to the brim): an officer, an orderly, a doctor."""
    arm, meshes = _char_parts(who)
    if arm is None or arm.data.bones.get("Head") is None:
        return None
    head = arm.data.bones["Head"]
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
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
        arm.data.pose_position = "POSE"
        return None
    zs = sorted(p.z for p in pts)
    top = zs[-1]
    span = max(0.12, top - zs[0])
    crown = [p for p in pts if p.z > top - span * 0.3]
    cx = sum(p.x for p in crown) / len(crown)
    cy = sum(p.y for p in crown) / len(crown)
    r_head = max(max(math.hypot(p.x - cx, p.y - cy) for p in crown), 0.08)
    r_band = r_head * 1.04 * scale
    r_top = r_head * 1.16 * scale
    h_cap = span * 0.17 * scale
    seg = 14
    verts, faces = [], []
    # dome: close-cropped hair instead of a cap (rounded crown, no flare), for a man who has taken his cap off
    rings = ((r_band, 0.0), (r_band * 1.02, h_cap * 0.35), (r_top, h_cap * 0.8), (r_top * 0.96, h_cap)) if not dome else         ((r_band, 0.0), (r_band * 1.01, h_cap * 0.45), (r_band * 0.86, h_cap * 0.95), (r_band * 0.5, h_cap * 1.25))
    for k, (r, z) in enumerate(rings):
        for i in range(seg):
            a = 2 * math.pi * i / seg
            # the crown sags a little at the back and sides, as the soft caps did
            verts.append((r * math.cos(a), r * math.sin(a) * (1.0 if k < 2 else 1.04), z - (0.012 * (1 + math.sin(a)) if k >= 2 and not dome else 0.0)))
    verts.append((0.0, 0.0, h_cap * (1.32 if dome else 1.0) - 0.006))
    c_i = len(verts) - 1
    for k in range(3):
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((k * seg + i, k * seg + j, (k + 1) * seg + j, (k + 1) * seg + i))
    for i in range(seg):
        faces.append((3 * seg + i, 3 * seg + (i + 1) % seg, c_i))
    if peak:
        # a peak at the front (the soldier faces -Y in rest): half an ellipse turned down
        b0 = len(verts)
        n_p = 7
        for i in range(n_p + 1):
            a = math.pi + math.pi * i / n_p
            verts.append((r_band * math.cos(a), r_band * math.sin(a), 0.004))
        for i in range(n_p + 1):
            a = math.pi + math.pi * i / n_p
            verts.append((r_band * 1.05 * math.cos(a), r_band * math.sin(a) - r_band * 0.55 * abs(math.sin(a)), -0.025 * abs(math.sin(a))))
        for i in range(n_p):
            faces.append((b0 + i, b0 + i + 1, b0 + n_p + 2 + i, b0 + n_p + 1 + i))
    me = bpy.data.meshes.new(f"{tag}_{who}")
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(f"{tag}_{who}", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new("solid", "SOLIDIFY").thickness = 0.008
    me.materials.append(mat(f"evf_cap_{color}", color, rough=0.95, spec=0.05))
    ob.location = (cx, cy, top - h_cap * 0.62 + drop)
    bpy.context.view_layer.update()
    mb = arm.matrix_world @ head.matrix_local @ Matrix.Translation((0, head.length, 0))
    wm = ob.matrix_world.copy()
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = "Head"
    ob.matrix_parent_inverse = mb.inverted()
    ob.matrix_world = wm
    arm.data.pose_position = "POSE"
    bpy.context.view_layer.update()
    return ob


def dress_people(spec):
    """Spec keys read by the event sets' post hooks: "ev_caps": {"patient": {...}, "extra0": {...}} soft caps;
    "ev_hair": [who, ...] bareheaded (the generated helmet repainted as hair); "ev_coat": {who: rgb} a long coat
    (a doctor's white coat) painted over the tunic."""
    for who, opts in (spec.get("ev_caps") or {}).items():
        opts = dict(opts or {})
        # the cap used to sit over the generated steel helmet (a tall blob with the helmet's rim showing under it):
        # pull the helmet in onto a cropped head first, so the cap is sized to a head, not to a helmet
        if not opts.pop("keep_helmet", False):
            helmet_to_hair(who, frac=opts.pop("hair_frac", 0.6), wmin=0.25, reshape=True)
        soft_cap(who, **opts)
    for who in spec.get("ev_hair") or []:
        helmet_to_hair(who, **(spec.get("ev_hair_opts") or {}))
    for who, col in (spec.get("ev_coat") or {}).items():
        coat_recolor(who, tuple(col))


def coat_recolor(who, color, groups=("Hips", "Spine", "Spine01", "Spine02", "LeftShoulder", "RightShoulder", "LeftArm", "RightArm",
                                     "LeftForeArm", "RightForeArm", "LeftUpLeg", "RightUpLeg"), thresh=0.6):
    """Paint the faces weighted to the body, arms and thighs one colour: a long coat over the uniform."""
    arm, meshes = _char_parts(who)
    if arm is None:
        return
    cm = mat(f"evf_coat_{color}", color, rough=0.85, spec=0.2)
    for m in meshes:
        gis = {m.vertex_groups.find(g) for g in groups} - {-1}
        if not gis:
            continue
        me = m.data
        w = [sum(g.weight for g in v.groups if g.group in gis) for v in me.vertices]
        me.materials.append(cm)
        slot = len(me.materials) - 1
        for poly in me.polygons:
            if sum(w[k] for k in poly.vertices) / len(poly.vertices) > thresh:
                poly.material_index = slot


def steps(keys):
    """vis(f) from [[frame, 0|1], ...] (holds the last value reached)."""
    def v(f):
        out = keys[0][1] if keys else 1
        for kf, kv in keys:
            if f >= kf:
                out = kv
        return out
    return v


# ------------------------------------------------------------------ 2. field laboratory tent
def set_ev_tentlab(o):
    """A marquee at a base hospital turned into a laboratory, at night: canvas walls and roof glowing in lamplight, a
    trestle bench with a brass microscope, a paraffin lamp, an open case ledger, slide boxes and stain bottles; the
    case chart pinned to the tent pole behind; a patient asleep on a camp bed at the back; the door flap open on the
    dark camp. post: the glass slide the doctor holds up to the lamp, the pen in his right hand, the underline he
    draws under NOT INFLUENZA (the insert shot)."""
    random.seed(o.get("seed", 22))
    n = _frames()
    world((0.3, 0.3, 0.36), o.get("ambient", 0.2))
    x0, x1, y0, y1 = -2.3, 2.3, -3.0, 3.2
    wall_h, ridge = 1.45, 2.9
    canvas = mat("evf_tent_canvas", (0.95, 0.86, 0.68), tex="canvas.png", tile=0.9, rough=1.0)
    canvas.use_backface_culling = False
    ground = mat("evf_groundsheet", (0.36, 0.33, 0.26), tex="canvas.png", tile=0.6, rough=1.0)
    slab("ground", x0 - 1, x1 + 1, y0, y1 + 3, -0.05, 0.0, W1.M_earth())
    slab("groundsheet", x0 + 0.1, x1 - 0.1, y0, y1 - 0.1, 0.0, 0.006, ground)
    for sx in (x0, x1):
        quad("tent_wall", y1 - y0, wall_h, (sx, (y0 + y1) / 2, wall_h / 2), canvas, rot=(90, 0, 90))
    half = (x1 - x0) / 2
    slope = math.hypot(half, ridge - wall_h)
    ang = math.degrees(math.atan2(ridge - wall_h, half))
    for s in (-1, 1):
        quad("tent_roof", slope, y1 - y0, (s * half / 2, (y0 + y1) / 2, (wall_h + ridge) / 2), canvas, rot=(0, s * ang, 0))
    # back gable: two canvas panels with the door flap between them tied back on the dark camp outside
    door_w = 0.8
    gx = door_w / 2
    verts = [(x0, y1, 0), (-gx, y1, 0), (-gx * 0.3, y1, ridge - 0.05), (0, y1, ridge), (x0, y1, wall_h)]
    mesh_from("gable_l", verts, [(0, 1, 2, 3, 4)], canvas, uvs=[(v[0] * 0.7, v[2] * 0.7) for v in verts])
    verts = [(gx, y1, 0), (x1, y1, 0), (x1, y1, wall_h), (0, y1, ridge), (gx * 0.3, y1, ridge - 0.05)]
    mesh_from("gable_r", verts, [(0, 1, 2, 3, 4)], canvas, uvs=[(v[0] * 0.7, v[2] * 0.7) for v in verts])
    flap = mesh_from("door_flap", [(gx, y1 - 0.01, 0.0), (gx + 0.45, y1 - 0.12, 0.0), (gx + 0.2, y1 - 0.05, 2.2), (gx * 0.3, y1 - 0.01, ridge - 0.1)],
                     [(0, 1, 2, 3)], canvas, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # outside: night, the next marquee's wall faintly lit, a lantern far off
    quad("night_sky", 9.0, 5.0, (0, y1 + 4.0, 2.0), emissive("evf_night_sky", (0.16, 0.2, 0.32), 0.22), rot=(90, 0, 0))
    quad("next_tent", 3.0, 2.0, (0.6, y1 + 2.4, 1.0), mat("evf_tent_out", (0.3, 0.3, 0.33), tex="canvas.png", tile=0.9, rough=1.0), rot=(90, 0, 0))
    W1.lantern("camp_lantern", (-0.15, y1 + 2.0, 1.1), energy=o.get("camp_lantern", 25.0), seed=4)
    # poles and ridge
    pole = mat("w1_pole", (0.36, 0.25, 0.14), rough=0.7)
    for py in (y0 + 0.3, 0.9, y1 - 0.15):
        cyl("tent_pole", 0.04, ridge, (0, py, ridge / 2), pole, seg=8)
    box("ridge_pole", (0.06, y1 - y0, 0.06), (0, (y0 + y1) / 2, ridge - 0.03), pole)
    # the case chart pinned to the middle pole, a greatcoat and a water bottle hung on it
    quad("case_chart", 0.34, 0.44, (0.0, 0.9 - 0.045, 1.62), mat("evf_casechart_m", tex="evf_casechart.png", uv_fixed=True, rough=0.85),
         rot=(90, 0, 0))
    DR.hanging_coat(0.05, 0.94, 1.45, facing_rot=(90, 0, 60))
    # the bench
    bx0, bx1, by0, by1, top = -0.95, 0.95, -0.74, -0.16, o.get("top", 0.72)
    trestle_table("bench", bx0, bx1, by0, by1, top)
    mx, my = o.get("mic", (0.04, -0.36))
    microscope("mic", mx, my, top, yaw=0, s=o.get("mic_s", 1.0), body=o.get("mic_body"))
    lx, ly = o.get("lamp", (0.72, -0.55))
    oil_lamp("bench_lamp", (lx, ly, top), energy=o.get("lamp_e", 130.0), seed=3)
    kx, ky = o.get("ledger", (-0.42, -0.38))
    open_book("ledger", kx, ky, top, "evf_ledger.png", yaw=180)
    glass = mat("w1_lab_glass", (0.8, 0.86, 0.85), rough=0.05, spec=0.9, alpha=0.35)
    box("slide_box", (0.12, 0.08, 0.035), (0.3, -0.24, top + 0.018), mat("evf_slidebox", (0.3, 0.2, 0.12), rough=0.6))
    for k in range(5):
        box("slide_spare", (0.075, 0.025, 0.002), (0.27 + k * 0.002, -0.62 + k * 0.012, top + 0.002), glass, rot=(0, 0, 8 + k * 3))
    for k, c in enumerate([(0.18, 0.05, 0.25), (0.25, 0.06, 0.08), (0.1, 0.12, 0.1), (0.3, 0.22, 0.08)]):
        cyl("stain", 0.025, 0.11, (0.72 + (k % 2) * 0.07, -0.2 - (k // 2) * 0.08, top + 0.055), mat(f"w1_stain{k}", c, rough=0.1, spec=0.8), seg=8)
    for k in range(4):
        cyl("dish", 0.045, 0.014, (-0.75 + (k % 2) * 0.1, -0.62 + (k // 2) * 0.1, top + 0.007), glass, seg=10)
        cyl("culture", 0.04, 0.004, (-0.75 + (k % 2) * 0.1, -0.62 + (k // 2) * 0.1, top + 0.004), mat("w1_agar", (0.55, 0.45, 0.3), rough=0.6),
            seg=10)
    box("tube_rack", (0.24, 0.06, 0.06), (-0.12, -0.2, top + 0.03), mat("evf_table", (0.46, 0.36, 0.24), tex="timber.png", tile=0.8, rough=0.75))
    for k in range(5):
        cyl("lab_tube", 0.01, 0.12, (-0.22 + k * 0.05, -0.2, top + 0.08), glass, seg=6)
    cyl("inkwell", 0.025, 0.035, (-0.16, -0.5, top + 0.018), mat("evf_ink", (0.05, 0.05, 0.08), rough=0.15, spec=0.8), seg=8)
    # a camp stool under the doctor, a medical chest and crates of stores along the right wall, the patient's camp bed
    sx_, sy_ = o.get("stool", (0.0, 0.16))
    st_h = o.get("stool_h", 0.48)
    slab("stool_seat", sx_ - 0.2, sx_ + 0.2, sy_ - 0.17, sy_ + 0.17, st_h - 0.03, st_h, mat("evf_bedcanvas", (0.62, 0.58, 0.48), tex="canvas.png", tile=0.7, rough=1.0))
    for s in (-1, 1):
        box("stool_leg", (0.03, 0.03, st_h * 1.13), (sx_ + s * 0.16, sy_, st_h / 2 - 0.02), pole, rot=(28, 0, 0))
        box("stool_leg", (0.03, 0.03, st_h * 1.13), (sx_ + s * 0.16, sy_, st_h / 2 - 0.02), pole, rot=(-28, 0, 0))
    chest = mat("evf_medchest", (0.42, 0.3, 0.18), tex="timber.png", tile=0.6, rough=0.7)
    box("med_chest", (0.7, 0.42, 0.45), (x1 - 0.45, 1.6, 0.225), chest)
    quad("med_cross", 0.16, 0.16, (x1 - 0.45, 1.6 - 0.212, 0.3), mat("evf_redcross", (0.5, 0.06, 0.05), rough=0.8), rot=(90, 0, 0))
    W1.crate(x1 - 0.5, 2.4, 0.0, 6)
    W1.crate(x1 - 0.48, 2.4, 0.3, -4, h=0.28)
    DR.ration_tins(x1 - 0.55, 2.35, 0.58, n=3, seed=2)
    DR.water_bottle(-0.62, -0.25, top)
    DR.dixie(x0 + 0.5, -1.4, 0.0)
    for k in range(3):
        cyl("bottle_shelf", 0.035, 0.2, (x1 - 0.65 + k * 0.1, 1.6, 0.55), mat("w1_bottle", (0.3, 0.35, 0.3), rough=0.1, spec=0.8, alpha=0.6), seg=8)
    bxy = o.get("cot", (-1.35, 1.7))
    camp_bed("cot", bxy[0], bxy[1], yaw=0, blanket=False)
    camp_bed("cot2", -1.35, -1.25, yaw=0, blanket=True)
    lantern_hang = o.get("hang_lantern", (-0.9, 1.9, 2.0))
    W1.lantern("tent_lantern", lantern_hang, energy=o.get("hang_e", 30.0), seed=5, hang=0.5)
    light("tent_fill", "POINT", (0.6, -1.6, 1.6), (1.0, 0.82, 0.6), o.get("fill", 38.0), size=0.8, shadow=False)
    W1.extra_lights(o.get("lights", []))
    volume_box("tent_haze", (x0, x1, y0, y1, 0.0, ridge), o.get("haze", 0.012), color=(0.95, 0.9, 0.82), anis=0.4, noise_scale=1.1,
               drift=(0.2, 0.1, 0.05))
    # the underline: dark ink growing under NOT INFLUENZA on the right-hand page (page turned 180: text runs +X -> -X)
    ink = mat("evf_ink_line", (0.04, 0.04, 0.1), rough=0.4)
    u0, u1, uy = o.get("underline", (-0.087, 0.113, -0.048))
    w_page = 0.24
    lx0 = kx - (w_page / 2 + 0.004 + u0)
    lx1 = kx - (w_page / 2 + 0.004 + u1)
    ul_y = ky - uy
    line = box("underline", (1.0, 0.0035, 0.0008), (0, 0, 0), ink)
    for v in line.data.vertices:
        v.co.x = -(v.co.x + 0.5)            # from 0 at the origin out to -1 (toward -X)
    line.location = (lx0, ul_y, top + 0.0142)
    f0u, f1u = o.get("underline_frames", (178, 190))

    def post(spec, bp, mats, mouth, frames, cam):
        dress_people(spec)
        if o.get("mask"):
            tied_mask("doctor_mask", mouth, frames, **(o.get("mask_opts") or {}))
        # the slide he holds to the lamp (left hand), the pen (right hand)
        sl = box("held_slide", (0.075, 0.025, 0.002), (0, 0, 0), mat("evf_slide_glass", (0.85, 0.9, 0.9), rough=0.05, spec=0.9, alpha=0.4,
                                                                     emit=(0.8, 0.8, 0.75), emit_strength=0.15))
        sm = ball("held_smear", 0.008, (0, 0, 0), mat("evf_smear", (0.55, 0.12, 0.3), rough=0.6, emit=(0.5, 0.1, 0.25), emit_strength=0.4),
                  subdiv=1, scale=(1.8, 1.0, 0.15))
        sm.parent = sl
        sl.rotation_mode = "QUATERNION"
        sv = o.get("slide_show", [[1, 0], [62, 1], [128, 0]])
        q = Quaternion((1, 0, 0), math.radians(80)) @ Quaternion((0, 0, 1), math.radians(-20))
        follow_pos(sl, mats["LeftHand"], off=(0, 0.075, 0.0), frames=frames, rot=q, vis=steps(sv))
        pen = _empty("held_pen")
        pm = mat("evf_pen", (0.08, 0.06, 0.05), rough=0.4)
        tube("pen_body", (0, 0, 0), (0, 0.04, 0.13), 0.005, pm, seg=6).parent = pen
        tube("pen_nib", (0, 0, 0), (0, 0.006, 0.02), 0.002, mat("evf_nib", (0.7, 0.7, 0.68), rough=0.3, metal=0.9), seg=4).parent = pen
        pv = o.get("pen_show", [[1, 0], [132, 1]])
        follow_pos(pen, mats["RightHand"], off=o.get("pen_off", (0.0, 0.085, 0.0)), frames=frames, vis=steps(pv),
                   world_off=o.get("pen_woff", (0, 0, -0.02)))
        # the underline ends wherever the nib is (it only grows, and only while the pen is down on the line)
        reach_ = 0.0
        for f in range(1, frames + 1):
            m = mats["RightHand"][f - 1]
            nib = m.translation + m.to_3x3().normalized() @ Vector(o.get("pen_off", (0.0, 0.085, 0.0))) + Vector(o.get("pen_woff", (0, 0, -0.02)))
            if f0u <= f <= f1u:
                reach_ = max(reach_, min(lx0 - lx1, lx0 - nib.x))
            line.scale = (max(1e-4, reach_), 1, 1)
            line.keyframe_insert("scale", frame=f)
            if DEBUG and f % 6 == 0 and f > 130:
                print("NIBDBG", f, tuple(round(v, 3) for v in nib), "line", round(lx0, 3), round(lx1, 3), round(ul_y, 3), round(top + 0.014, 3))

    return {"floor": 0.0, "post": post}

def slung_rifle(name, bp, frames, side="Right", tilt=12.0, drop=0.86, back=0.15, out=0.07):
    """A rifle slung muzzle-up behind the shoulder of a walking man, keyed to his shoulder and body axes."""
    piv = W1.rifle(0.0, 0.0, lean=0.0, yaw=0.0)
    piv.name = name
    piv.rotation_mode = "QUATERNION"
    sh = bp[f"{side}Arm"]
    sgn = -1.0 if side == "Right" else 1.0
    for f in range(1, frames + 1):
        right, fwd, up = body_frame(bp, f)
        axis = (up * math.cos(math.radians(tilt)) - fwd * math.sin(math.radians(tilt))).normalized()
        x = right.cross(axis).normalized() * -1.0
        y = axis.cross(x).normalized()
        piv.location = sh[f - 1] - up * drop - fwd * back - right * (out * sgn)
        piv.rotation_quaternion = Matrix((x, y, axis)).transposed().to_quaternion()
        piv.keyframe_insert("location", frame=f)
        piv.keyframe_insert("rotation_quaternion", frame=f)
    return piv


def waving_flag(name, loc, w, h, m, rot=(90, 0, 0), height=0.07, waves=1.6, period=1.1, droop=0.05):
    """A flag on its staff: a subdivided sheet with a wave travelling out from the hoist. Two shape keys hold the
    sin and cos halves of the wave; keying their values cos(wt) / -sin(wt) gives an exact travelling ripple whose
    amplitude grows toward the fly. The sheet starts at the hoist (local x = 0)."""
    cols, rows = 14, 6
    verts = [(i / cols * w, (j / rows - 0.5) * h, 0.0) for j in range(rows + 1) for i in range(cols + 1)]
    faces = [(j * (cols + 1) + i, j * (cols + 1) + i + 1, (j + 1) * (cols + 1) + i + 1, (j + 1) * (cols + 1) + i)
             for j in range(rows) for i in range(cols)]
    uvs = [((k % (cols + 1)) / cols, (k // (cols + 1)) / rows) for k in range(len(verts))]
    ob = mesh_from(name, verts, faces, m, smooth=True, uvs=uvs)
    m.use_backface_culling = False
    ob.shape_key_add(name="basis")
    ka = ob.shape_key_add(name="wave_sin")
    kb = ob.shape_key_add(name="wave_cos")
    kw = 2 * math.pi * waves / w
    for k, v in enumerate(ob.data.vertices):
        x, y, _ = v.co
        amp = height * (0.25 + x / w)
        sag = -droop * (x / w) ** 2
        ka.data[k].co = (x, y + sag, amp * math.sin(kw * x))
        kb.data[k].co = (x, y + sag, amp * math.cos(kw * x))
    for kk in (ka, kb):
        kk.slider_min = -1.0
    for f in range(1, _frames() + 1):
        t = (f - 1) / 30.0
        ka.value = math.cos(2 * math.pi * t / period)
        kb.value = -math.sin(2 * math.pi * t / period)
        ka.keyframe_insert("value", frame=f)
        kb.keyframe_insert("value", frame=f)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


# ------------------------------------------------------------------ 3. harbour quarantine checkpoint
def set_ev_checkpoint(o):
    """The road down to a harbour, closed: a striped barrier pole across the cobbles, a sentry box, a QUARANTINE - NO
    ADMITTANCE - BY ORDER board, a yellow quarantine flag on its staff, a gas lamp still burning in the morning mist;
    beyond, the quay, bollards and crates, the warehouses and a steamer at anchor as grey shapes in the fog."""
    random.seed(o.get("seed", 23))
    n = _frames()
    world((0.78, 0.78, 0.74), o.get("ambient", 0.9))
    cob = mat("evf_cobbles_m", tex="evf_cobbles.png", tile=1.1, rough=0.7, spec=0.4)
    flag_m = mat("evf_flagstones", tex="evf_flags.png", tile=1.6, rough=0.85)
    slab("road", -2.2, 2.2, -4.0, 9.0, -0.05, 0.0, cob)
    slab("pavement_l", -4.2, -2.2, -4.0, 9.0, -0.05, 0.12, flag_m)
    slab("pavement_r", 2.2, 4.0, -4.0, 9.0, -0.05, 0.12, flag_m)
    stone = mat("evf_kerb", (0.6, 0.58, 0.54), tex="evf_stone.png", tile=0.8, rough=0.8)
    for sx in (-2.2, 2.2):
        slab("kerb", sx - 0.08, sx + 0.08, -4.0, 9.0, -0.05, 0.13, stone)
    # the quay edge and the water beyond
    slab("quay", -8.0, 8.0, 9.0, 10.0, -0.05, 0.12, stone)
    water = mat("evf_water", (0.18, 0.2, 0.2), rough=0.08, spec=0.7)
    slab("water", -30.0, 30.0, 10.0, 60.0, -0.6, -0.5, water)
    harbour = mat("evf_harbour_m", tex="evf_harbour.png", uv_fixed=True, tex_alpha=True, clip=True, rough=1.0)
    quad("harbour_far", 26.0, 8.1, (1.5, 26.0, 3.5), harbour, rot=(90, 0, 0))
    quad("fog_sky", 80.0, 30.0, (0.0, 40.0, 8.0), emissive("evf_fog_sky", (0.85, 0.85, 0.82), 1.0), rot=(90, 0, 0))
    # warehouse walls down the left side, a shed on the right, all fading into the fog
    brick = mat("evf_wh_wall", (0.5, 0.47, 0.43), tex="evf_stone.png", tile=1.2, rough=0.9)
    for (x0, x1, y0, y1, hh) in ((-7.5, -4.2, -1.0, 4.0, 4.5), (-7.5, -4.4, 4.6, 8.5, 5.5), (4.0, 7.0, 3.0, 8.5, 3.8)):
        slab("warehouse", x0, x1, y0, y1, 0.0, hh, brick)
        roof = mat("evf_wh_roof", (0.3, 0.3, 0.3), tex="corrugated.png", tile=0.9, rough=0.6, metal=0.3)
        slab("warehouse_roof", x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, hh, hh + 0.12, roof)
        side = x1 if x1 < 0 else x0
        for k in range(int((y1 - y0) / 1.6)):
            yy = y0 + 0.8 + k * 1.6
            box("wh_door", (0.06, 1.0, 2.2), (side + (0.03 if x1 < 0 else -0.03), yy, 1.1), mat("evf_wh_door", (0.2, 0.18, 0.15), rough=0.9))
    # bollards, rope, crates and barrels along the quay
    iron = mat("evf_bollard", (0.12, 0.12, 0.12), rough=0.5, metal=0.6)
    for bx in (-3.0, -0.8, 1.6, 3.6):
        cyl("bollard", 0.16, 0.5, (bx, 9.4, 0.37), iron, seg=10, r2=0.12)
    for k in range(5):
        W1.crate(2.6 + (k % 2) * 0.66, 5.4 + (k // 2) * 0.4, 0.12 + (0.3 if k == 4 else 0.0), random.uniform(-8, 8))
    barrel = mat("evf_barrel", (0.36, 0.27, 0.17), tex="timber.png", tile=0.5, rough=0.8)
    for (bx, by) in ((-3.1, 6.0), (-2.7, 6.4), (-3.3, 6.6)):
        cyl("barrel", 0.28, 0.85, (bx, by, 0.12 + 0.425), barrel, seg=12, r2=0.24)
    # the barrier: a striped pole hinged on a counterweighted post, resting in a fork on the far side
    by = o.get("barrier_y", 1.7)
    post = mat("evf_post", (0.25, 0.2, 0.15), tex="timber.png", tile=0.6, rough=0.8)
    white = mat("evf_pole_white", (0.85, 0.83, 0.78), rough=0.6)
    dark = mat("evf_pole_dark", (0.3, 0.06, 0.05), rough=0.6)
    box("barrier_post", (0.2, 0.2, 1.1), (-1.95, by, 0.55), post)
    box("barrier_weight", (0.45, 0.22, 0.25), (-2.35, by, 1.02), post)
    box("barrier_fork", (0.14, 0.14, 0.95), (2.0, by, 0.475), post)
    seg_l = 0.4
    xx = -1.95
    k = 0
    while xx < 2.05:
        box("barrier_pole", (min(seg_l, 2.05 - xx), 0.09, 0.09), (xx + min(seg_l, 2.05 - xx) / 2, by, 1.0), white if k % 2 == 0 else dark)
        xx += seg_l
        k += 1
    # the sentry box
    sx, sy = o.get("box", (-2.85, 1.2))
    sb = mat("evf_sentry_box", (0.52, 0.48, 0.4), tex="evf_weatherboard.png", tile=0.8, rough=0.85)
    slab("sb_back", sx - 0.45, sx + 0.45, sy + 0.4, sy + 0.45, 0.12, 2.15, sb)
    for d in (-1, 1):
        slab("sb_side", sx + d * 0.45 - 0.025, sx + d * 0.45 + 0.025, sy - 0.45, sy + 0.45, 0.12, 2.15, sb)
    for d in (-1, 1):
        box("sb_roof", (0.62, 1.05, 0.04), (sx + d * 0.27, sy, 2.3), mat("evf_wh_roof", (0.3, 0.3, 0.3), tex="corrugated.png", tile=0.9, rough=0.6,
                                                                       metal=0.3), rot=(0, d * 28, 0))
    slab("sb_floor", sx - 0.45, sx + 0.45, sy - 0.45, sy + 0.45, 0.12, 0.16, post)
    # the board
    gx, gy = o.get("sign", (1.35, 0.55))
    for d in (-0.48, 0.48):
        box("sign_post", (0.07, 0.07, 1.9), (gx + d, gy + 0.11, 0.95), post)     # behind the board (it is turned -6 deg)
    quad("sign_quarantine", 1.12, 0.77, (gx, gy, 1.45), mat("evf_sign_q", tex="evf_sign_quarantine.png", uv_fixed=True, rough=0.8), rot=(90, 0, -6))
    # the yellow flag
    fx, fy = o.get("flag", (-1.2, 2.6))
    cyl("flagstaff", 0.03, 2.9, (fx, fy, 1.45), post, seg=6)
    ball("flagstaff_knob", 0.05, (fx, fy, 2.92), post)
    waving_flag("quarantine_flag", (fx + 0.02, fy, 2.55), 0.95, 0.62, mat("evf_qflag", (0.85, 0.7, 0.16), rough=0.9), rot=(90, 0, 0))
    # a gas lamp still lit
    lx, ly = o.get("gaslamp", (2.6, 3.6))
    cyl("lamp_post", 0.05, 3.0, (lx, ly, 1.62), iron, seg=8)
    box("lamp_lantern", (0.26, 0.26, 0.34), (lx, ly, 3.25), emissive("evf_gaslamp", (1.0, 0.85, 0.6), 3.0))
    box("lamp_cap", (0.34, 0.34, 0.06), (lx, ly, 3.45), iron)
    light("gaslamp_l", "POINT", (lx, ly, 3.2), (1.0, 0.8, 0.55), o.get("gaslamp_e", 60.0), size=0.1)
    # cold light through the fog, from behind
    light("fog_sun", "SUN", (0, 0, 10), (0.95, 0.94, 0.9), o.get("sun", 2.2), rot=(-55, 0, 160))
    light("fog_fill", "AREA", (0.0, -3.5, 3.0), (0.9, 0.9, 0.88), o.get("fill", 220.0), size=6.0, rot=(60, 0, 0))
    W1.extra_lights(o.get("lights", []))
    volume_box("harbour_fog", (-12, 12, -3, 30, 0.0, 8.0), o.get("fog", 0.035), color=(0.9, 0.9, 0.88), anis=0.25, noise_scale=0.45,
               drift=(0.6, 0.0, 0.0))

    def post(spec, bp, mats, mouth, frames, cam):
        dress_people(spec)
        if o.get("rifle", True):
            slung_rifle("sentry_rifle", bp, frames)

    return {"floor": 0.0, "post": post}

def flask(name, loc, r=0.06, h=0.16, liquid=(0.55, 0.38, 0.12), fill=0.45, conical=True, parent=None):
    """A glass flask (conical or round-bottomed) with coloured liquid; origin at the base."""
    glass = mat("evf_flask_glass", (0.85, 0.92, 0.95), rough=0.05, spec=0.9, alpha=0.25, emit=(0.6, 0.65, 0.65), emit_strength=0.12)
    liq = mat(f"evf_liquid_{liquid}", liquid, rough=0.15, spec=0.6, alpha=0.85, emit=liquid, emit_strength=0.4)
    x, y, z = loc
    parts = []
    if conical:
        parts.append(cyl(f"{name}_body", r, h * 0.7, (x, y, z + h * 0.35), glass, seg=12, r2=r * 0.3))
        parts.append(cyl(f"{name}_liq", r * 0.95, h * 0.7 * fill, (x, y, z + h * 0.35 * fill), liq, seg=12, r2=r * (1 - 0.7 * fill) * 0.95))
        parts.append(cyl(f"{name}_neck", r * 0.28, h * 0.32, (x, y, z + h * 0.84), glass, seg=10))
    else:
        parts.append(ball(f"{name}_body", r, (x, y, z + r), glass, subdiv=2))
        parts.append(ball(f"{name}_liq", r * 0.92, (x, y, z + r * 0.8), liq, subdiv=2, scale=(1, 1, 0.65)))
        parts.append(cyl(f"{name}_neck", r * 0.3, h * 0.6, (x, y, z + 2 * r + h * 0.25), glass, seg=10))
    if parent is not None:
        for p in parts:
            p.parent = parent
            p.location = Vector(p.location) - Vector(loc)
    return parts


def bunsen(name, loc, energy=4.0, seed=0):
    x, y, z = loc
    brass = mat("evf_brass", (0.55, 0.42, 0.2), rough=0.35, metal=0.8)
    cyl(f"{name}_base", 0.05, 0.015, (x, y, z + 0.0075), mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5), seg=10)
    cyl(f"{name}_tube", 0.011, 0.14, (x, y, z + 0.085), brass, seg=8)
    fl = mat(f"{name}_flame", (0.6, 0.7, 1.0), emit=(0.65, 0.75, 1.0), emit_strength=9.0, alpha=0.7)
    fo = cyl(f"{name}_flame", 0.012, 0.07, (x, y, z + 0.19), fl, seg=8, r2=0.001)
    fo.visible_shadow = False
    lo = light(name, "POINT", (x, y, z + 0.2), (0.75, 0.8, 1.0), energy, size=0.02, shadow=False)
    FLICKER.append((lo, fl, energy * _TL.LIGHT_SCALE, "lamp", 0.25, seed))
    return lo


def mice_cage(name, x, y, top, frames, n_mice=3, seed=4):
    """A wire mouse cage on the bench with white mice scurrying (keyed paths inside the cage)."""
    wire = mat("evf_wire", (0.4, 0.4, 0.38), rough=0.4, metal=0.7)
    w, d, h = 0.36, 0.24, 0.2
    slab(f"{name}_tray", x - w / 2, x + w / 2, y - d / 2, y + d / 2, top, top + 0.02, mat("evf_tin_tray", (0.35, 0.33, 0.3), rough=0.5, metal=0.5))
    for k in range(10):
        xx = x - w / 2 + k * w / 9
        for yy in (y - d / 2, y + d / 2):
            cyl(f"{name}_bar", 0.0025, h, (xx, yy, top + 0.02 + h / 2), wire, seg=4)
    for k in range(7):
        yy = y - d / 2 + k * d / 6
        for xx in (x - w / 2, x + w / 2):
            cyl(f"{name}_bar", 0.0025, h, (xx, yy, top + 0.02 + h / 2), wire, seg=4)
    for k in range(6):
        cyl(f"{name}_top", 0.0025, w, (x, y - d / 2 + k * d / 5, top + 0.02 + h), wire, seg=4, rot=(0, 90, 0))
    straw = mat("evf_straw", (0.7, 0.6, 0.38), rough=1.0)
    slab(f"{name}_straw", x - w / 2 + 0.01, x + w / 2 - 0.01, y - d / 2 + 0.01, y + d / 2 - 0.01, top + 0.02, top + 0.03, straw)
    fur = mat("evf_mouse", (0.92, 0.9, 0.86), rough=1.0)
    eye = mat("evf_mouse_eye", (0.4, 0.05, 0.05), rough=0.3)
    r = random.Random(seed)
    for i in range(n_mice):
        root = _empty(f"{name}_mouse{i}")
        ball(f"{name}_m{i}_b", 0.022, (0, 0, 0.016), fur, subdiv=2, scale=(1.6, 1.0, 0.8)).parent = root
        ball(f"{name}_m{i}_h", 0.012, (0.032, 0, 0.02), fur, subdiv=1, scale=(1.3, 1.0, 1.0)).parent = root
        ball(f"{name}_m{i}_e", 0.003, (0.042, 0.007, 0.026), eye, subdiv=1).parent = root
        tube(f"{name}_m{i}_t", (-0.03, 0, 0.01), (-0.09, 0.01, 0.004), 0.002, mat("evf_mouse_tail", (0.85, 0.7, 0.65), rough=0.8), seg=4).parent = root
        root.rotation_mode = "XYZ"
        px, py, ang = r.uniform(-0.1, 0.1), r.uniform(-0.06, 0.06), r.uniform(0, 6.28)
        tx, ty = px, py
        for f in range(1, frames + 1):
            if f % r.randint(14, 30) == 0:
                tx, ty = r.uniform(-0.12, 0.12), r.uniform(-0.07, 0.07)
            dx, dy = tx - px, ty - py
            dist = math.hypot(dx, dy)
            if dist > 0.004:
                ang = math.atan2(dy, dx)
                step = min(dist, 0.012)
                px += math.cos(ang) * step
                py += math.sin(ang) * step
            root.location = (x + px, y + py, top + 0.03)
            root.rotation_euler = (0, 0, ang)
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------------ 4. serum laboratory
def set_ev_serumlab(o):
    """A university laboratory given over to the serum, by day: white-tiled walls, a tall window throwing a hard
    shaft of daylight across a long bench of flasks and culture dishes, a Bunsen burner, a rack of tubes, white mice in
    a wire cage, shelves of reagent bottles, the chalkboard (SERUM No. 9 / B. INFLUENZAE ?), a sink and an incubator.
    post: the flask the doctor holds up to the window light."""
    random.seed(o.get("seed", 24))
    n = _frames()
    world((0.8, 0.8, 0.78), o.get("ambient", 0.45))
    x0, x1, y0, y1, h = -2.6, 2.6, -3.2, 2.4, 3.4
    tiles = mat("evf_tiles_m", tex="evf_tiles.png", tile=0.9, rough=0.35, spec=0.5)
    floor_m = mat("evf_lab_floor", (0.55, 0.5, 0.45), tex="evf_flags.png", tile=1.0, rough=0.6)
    plaster = mat("evf_plaster", (0.78, 0.76, 0.7), rough=0.9)
    slab("floor", x0, x1, y0, y1, -0.05, 0.0, floor_m)
    slab("ceiling", x0, x1, y0, y1, h, h + 0.05, plaster)
    slab("back", x0, x1, y1, y1 + 0.1, 0, h, tiles)
    slab("right", x1, x1 + 0.1, y0, y1, 0, h, tiles)
    # the left wall with a tall window (opening y 0.0..1.3, z 0.95..3.15)
    wy0, wy1, wz0, wz1 = o.get("window", (-0.2, 1.2, 0.95, 3.15))
    slab("left_a", x0 - 0.25, x0, y0, wy0, 0, h, tiles)
    slab("left_b", x0 - 0.25, x0, wy1, y1, 0, h, tiles)
    slab("left_c", x0 - 0.25, x0, wy0, wy1, 0, wz0, tiles)
    slab("left_d", x0 - 0.25, x0, wy0, wy1, wz1, h, tiles)
    quad("window_glass", wy1 - wy0, wz1 - wz0, (x0 - 0.2, (wy0 + wy1) / 2, (wz0 + wz1) / 2),
         mat("evf_labwin", tex="evf_lab_window.png", uv_fixed=True, tex_emit=True, emit_strength=o.get("win_e", 3.2), rough=0.5), rot=(90, 0, 90))
    frame_m = mat("evf_winframe", (0.85, 0.83, 0.78), rough=0.6)
    slab("sill", x0 - 0.05, x0 + 0.18, wy0 - 0.05, wy1 + 0.05, wz0 - 0.04, wz0, frame_m)
    # daylight: a hard sun through the window, a soft skylight from it
    light("win_sun", "SPOT", (x0 - 2.5, (wy0 + wy1) / 2 + 0.6, wz1 + 1.6), (1.0, 0.96, 0.88), o.get("sun", 2600.0), size=0.15, spot=24,
          rot=(0, 0, 0))
    sun = bpy.data.objects["win_sun"]
    sun.rotation_mode = "QUATERNION"
    sun.rotation_quaternion = (Vector(o.get("sun_to", (0.2, 0.0, 0.9))) - sun.location).to_track_quat("-Z", "Y")
    light("win_sky", "AREA", (x0 + 0.05, (wy0 + wy1) / 2, (wz0 + wz1) / 2), (0.92, 0.94, 1.0), o.get("sky", 260.0), size=wy1 - wy0,
          size_y=wz1 - wz0, rot=(0, 90, 0))
    light("lab_fill", "POINT", (0.8, -2.2, 2.4), (1.0, 0.95, 0.88), o.get("fill", 60.0), size=1.0, shadow=False)
    # the long bench: oak top on cupboards
    bx0, bx1, by0, by1, top = -1.6, 1.5, -0.62, -0.02, o.get("top", 0.9)
    oak = mat("evf_oak", (0.45, 0.32, 0.2), tex="timber.png", tile=0.7, rough=0.5, spec=0.5)
    slab("bench_top", bx0, bx1, by0, by1, top - 0.05, top, oak)
    slab("bench_body", bx0 + 0.05, bx1 - 0.05, by0 + 0.05, by1 - 0.02, 0.0, top - 0.05, mat("evf_cupboard", (0.36, 0.26, 0.17), tex="timber.png",
                                                                                               tile=0.7, rough=0.7))
    for k in range(5):
        xx = bx0 + 0.35 + k * 0.62
        box("cupboard_line", (0.01, 0.01, top - 0.15), (xx, by0 + 0.045, (top - 0.05) / 2), mat("evf_dark_line", (0.1, 0.07, 0.05), rough=0.8))
    # on the bench: flasks, a retort stand, culture dishes, a rack of tubes, the Bunsen, the mice
    flask("flask_a", (-1.25, -0.35, top), r=0.07, h=0.2, liquid=(0.6, 0.42, 0.14), fill=0.5)
    flask("flask_b", (-1.05, -0.2, top), r=0.05, h=0.15, liquid=(0.5, 0.2, 0.15), fill=0.6)
    flask("flask_c", (0.95, -0.25, top), r=0.06, h=0.12, liquid=(0.75, 0.68, 0.4), fill=0.6, conical=False)
    flask("flask_d", (0.65, -0.18, top), r=0.045, h=0.13, liquid=(0.4, 0.3, 0.1), fill=0.4)
    iron = mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    box("retort_base", (0.2, 0.12, 0.015), (0.95, -0.25, top + 0.0075), iron)
    cyl("retort_rod", 0.006, 0.55, (1.02, -0.2, top + 0.28), iron, seg=6)
    cyl("retort_clamp", 0.005, 0.1, (0.98, -0.22, top + 0.33), iron, seg=6, rot=(0, 90, 0))
    bunsen("bunsen", (0.3, -0.3, top), energy=o.get("bunsen_e", 5.0), seed=8)
    glass = mat("w1_lab_glass", (0.8, 0.86, 0.85), rough=0.05, spec=0.9, alpha=0.35)
    for k in range(6):
        for j in range(2 if k < 3 else 1):
            cyl("dish", 0.045, 0.014, (-0.55 + (k % 3) * 0.1, -0.45 + (k // 3) * 0.1, top + 0.007 + j * 0.015), glass, seg=10)
            cyl("culture", 0.04, 0.004, (-0.55 + (k % 3) * 0.1, -0.45 + (k // 3) * 0.1, top + 0.004 + j * 0.015), mat("w1_agar", (0.55, 0.45, 0.3), rough=0.6),
                seg=10)
    box("tube_rack", (0.3, 0.07, 0.07), (-0.3, -0.12, top + 0.035), oak)
    for k in range(7):
        cyl("lab_tube", 0.01, 0.13, (-0.43 + k * 0.045, -0.12, top + 0.09), glass, seg=6)
        cyl("tube_liq", 0.009, 0.05, (-0.43 + k * 0.045, -0.12, top + 0.05), mat("evf_tube_liq", (0.6, 0.45, 0.2), rough=0.2, alpha=0.8), seg=6)
    mice_cage("cage", 1.15, -0.4, top, n, seed=4)
    box("notebook_lab", (0.2, 0.26, 0.01), (-0.75, -0.45, top + 0.005), mat("w1_letter", tex="letter.png", uv_fixed=True, rough=0.9), rot=(0, 0, 12))
    # back wall: the chalkboard, shelves of reagents, the sink and incubator on the right
    quad("chalkboard", 1.5, 0.9, (0.55, y1 - 0.02, 1.85), mat("evf_chalk_m", tex="evf_chalkboard.png", uv_fixed=True, rough=0.9), rot=(90, 0, 0))
    slab("board_frame", 0.55 - 0.78, 0.55 + 0.78, y1 - 0.04, y1 - 0.01, 1.85 - 0.48, 1.85 - 0.44, oak)
    for sz in (1.5, 1.9, 2.3):
        slab("shelf", -2.2, -0.6, y1 - 0.28, y1, sz - 0.03, sz, oak)
        for k in range(8):
            c = random.choice([(0.12, 0.09, 0.05), (0.3, 0.25, 0.15), (0.2, 0.22, 0.18), (0.7, 0.68, 0.62)])
            hh = random.uniform(0.12, 0.24)
            cyl("reagent", random.uniform(0.03, 0.045), hh, (-2.1 + k * 0.19, y1 - 0.14, sz + hh / 2), mat(f"evf_reagent_{c}", c, rough=0.15, spec=0.7),
                seg=8)
    porcelain = mat("evf_porcelain", (0.88, 0.87, 0.84), rough=0.25, spec=0.6)
    slab("sink", 1.5, 2.3, y1 - 0.55, y1 - 0.05, 0.75, 0.9, porcelain)
    cyl("tap", 0.012, 0.25, (1.9, y1 - 0.1, 1.05), mat("evf_brass", (0.55, 0.42, 0.2), rough=0.35, metal=0.8), seg=6)
    copper = mat("evf_copper", (0.55, 0.3, 0.18), rough=0.35, metal=0.8)
    box("incubator", (0.7, 0.55, 1.1), (x1 - 0.4, 0.5, 0.55), copper)
    box("incubator_door", (0.02, 0.4, 0.6), (x1 - 0.76, 0.5, 0.65), mat("evf_incub_glass", (0.3, 0.32, 0.3), rough=0.1, spec=0.8))
    cyl("incubator_therm", 0.008, 0.25, (x1 - 0.5, 0.5, 1.22), glass, seg=6)
    box("stool_lab", (0.36, 0.36, 0.03), (-1.9, -0.9, 0.65), oak)
    for d in ((-0.14, -0.14), (0.14, -0.14), (-0.14, 0.14), (0.14, 0.14)):
        box("stool_leg", (0.03, 0.03, 0.65), (-1.9 + d[0], -0.9 + d[1], 0.32), oak)
    W1.extra_lights(o.get("lights", []))
    volume_box("lab_haze", (x0, x1, y0, y1, 0.0, h), o.get("haze", 0.012), color=(0.95, 0.95, 0.92), anis=0.55, noise_scale=0.8,
               drift=(0.0, 0.2, 0.1))

    def post(spec, bp, mats, mouth, frames, cam):
        dress_people(spec)
        held = _empty("held_flask")
        flask("hflask", (0, 0, 0), r=0.065, h=0.19, liquid=(0.65, 0.48, 0.16), fill=0.55, parent=held)
        follow_pos(held, mats["RightHand"], off=o.get("flask_off", (0.0, 0.07, 0.0)), frames=frames,
                   world_off=o.get("flask_woff", (0.0, 0.0, -0.17)), vis=steps(o.get("flask_show", [[1, 1]])))

    return {"floor": 0.0, "post": post}

def blanket_lump(name, cx, cy, top, yaw=0.0, length=1.7):
    """A man asleep (or dead) under a grey blanket on a cot: a long soft lump and a head on the pillow."""
    bl = mat("w1_blanket", tex="blanket_army.png", tile=0.9)
    before = set(bpy.data.objects)
    ball(f"{name}_body", 1.0, (0, -0.1, top + 0.06), bl, subdiv=2, scale=(0.3, length * 0.5, 0.13))
    box(f"{name}_pillow", (0.5, 0.25, 0.08), (0, length * 0.42, top + 0.04), mat("evf_pillow", (0.82, 0.8, 0.74), rough=1.0))
    ball(f"{name}_head", 0.1, (0, length * 0.42, top + 0.12), mat("evf_hair", (0.12, 0.09, 0.07), rough=1.0), subdiv=1, scale=(1.0, 1.1, 0.9))
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (cx, cy, 0)
    piv.rotation_euler = (0, 0, math.radians(yaw))
    return piv


def carried_lamp(name, M, frames, energy=40.0, seed=0, drop=0.17, vis=None):
    """A hurricane lantern hanging from a hand (keyed to the hand bone's position, kept upright)."""
    root = _empty(name)
    tin = mat("w1_tin", (0.25, 0.24, 0.22), rough=0.5, metal=0.6)
    glow = mat(f"{name}_glass", (1.0, 0.85, 0.6), emit=(1.0, 0.72, 0.38), emit_strength=6.0, rough=0.2)
    for nm, r, hh, z, m, r2 in (("base", 0.06, 0.04, -0.09, tin, None), ("glass", 0.045, 0.13, 0.0, glow, None), ("cap", 0.05, 0.05, 0.09, tin, 0.02)):
        cyl(f"{name}_{nm}", r, hh, (0, 0, z), m, seg=8, r2=r2).parent = root
    tube(f"{name}_bail", (-0.05, 0, 0.1), (0, 0, 0.17), 0.003, tin, seg=4).parent = root
    tube(f"{name}_bail2", (0.05, 0, 0.1), (0, 0, 0.17), 0.003, tin, seg=4).parent = root
    lo = light(f"{name}_l", "POINT", (0, 0, 0), (1.0, 0.72, 0.42), energy, size=0.05)
    lo.parent = root
    FLICKER.append((lo, glow, energy * _TL.LIGHT_SCALE, "lamp", 0.3, seed))
    follow_pos(root, M, off=(0, 0.04, 0), frames=frames, world_off=(0, 0, -drop), vis=vis)
    return root


# ------------------------------------------------------------------ 5. church emergency hospital
def set_ev_church(o):
    """A parish church taken over as an emergency hospital: the nave filled with camp beds in two rows either side of
    the aisle, men coughing under grey blankets, the pews stacked against the walls, stone columns, the hymn board
    still showing Sunday's numbers, tall leaded lancet windows letting in a grey afternoon, the altar and its cross at
    the east end against a bright triple window, lanterns on stands; a haze of breath and lamp smoke. post: the gauze
    mask on the orderly walking down the aisle, the lantern in his hand."""
    random.seed(o.get("seed", 25))
    n = _frames()
    world((0.62, 0.64, 0.66), o.get("ambient", 0.3))
    x0, x1, y0, y1, h = -3.4, 3.4, -2.0, 11.5, 6.5
    stone = mat("evf_stone_m", tex="evf_stone.png", tile=1.6, rough=0.85)
    floor_m = mat("evf_church_floor", (0.6, 0.57, 0.52), tex="evf_flags.png", tile=1.4, rough=0.7)
    slab("floor", x0, x1, y0, y1, -0.05, 0.0, floor_m)
    slab("back_w", x0, x1, y0 - 0.3, y0, 0, h, stone)
    beam = mat("evf_roof_timber", (0.22, 0.16, 0.11), tex="timber.png", tile=0.9, rough=0.8)
    for s in (-1, 1):
        quad("church_roof", 4.0, y1 - y0, (s * 1.7, (y0 + y1) / 2, h + 1.1), beam, rot=(0, s * 33, 0))
    for yy in range(int(y0), int(y1), 2):
        box("roof_tie", (x1 - x0, 0.18, 0.22), (0, yy + 0.5, h - 0.1), beam)
    # side walls with lancet windows
    wins = o.get("windows", (1.2, 4.4, 7.6))
    lw, lz0, lz1 = 0.85, 1.9, 4.6
    lanc = mat("evf_lancet_m", tex="evf_lancet.png", uv_fixed=True, tex_emit=True, emit_strength=o.get("win_e", 2.2), tex_alpha=True, clip=True,
               rough=0.5)
    for sx in (x0, x1):
        d = 1 if sx == x0 else -1
        edges = [y0] + [v for wy in wins for v in (wy - lw / 2, wy + lw / 2)] + [y1]
        for a, b in zip(edges[0::2], edges[1::2]):
            slab("side_w", min(sx, sx - d * 0.4), max(sx, sx - d * 0.4), a, b, 0, h, stone)
        for wy in wins:
            slab("side_w_lo", min(sx, sx - d * 0.4), max(sx, sx - d * 0.4), wy - lw / 2, wy + lw / 2, 0, lz0, stone)
            slab("side_w_hi", min(sx, sx - d * 0.4), max(sx, sx - d * 0.4), wy - lw / 2, wy + lw / 2, lz1, h, stone)
            quad("lancet", lw, lz1 - lz0, (sx - d * 0.08, wy, (lz0 + lz1) / 2), lanc, rot=(90, 0, 90 * d))
            # a dark reveal behind the glass where the arch is cut away
            quad("lancet_back", lw, lz1 - lz0, (sx - d * 0.2, wy, (lz0 + lz1) / 2), mat("evf_reveal", (0.2, 0.2, 0.2), rough=1.0), rot=(90, 0, 90 * d))
            sp = light(f"lancet_sun_{sx}_{wy}", "SPOT", (sx + d * 0.05, wy, lz1 - 0.3), (0.9, 0.92, 1.0), o.get("win_spot", 500.0), size=0.3, spot=34)
            sp.rotation_mode = "QUATERNION"
            sp.rotation_quaternion = Vector((d * 1.4, 0.3, -1.6)).to_track_quat("-Z", "Y")
    # east end: the altar step, the altar, cross and candles, the triple window above
    slab("east_w", x0, x1, y1, y1 + 0.3, 0, h, stone)
    slab("altar_step", -2.0, 2.0, y1 - 1.6, y1, 0, 0.18, stone)
    slab("altar", -0.9, 0.9, y1 - 0.75, y1 - 0.15, 0.18, 1.18, mat("evf_altar_cloth", (0.82, 0.8, 0.74), rough=0.9))
    brass = mat("evf_brass", (0.55, 0.42, 0.2), rough=0.35, metal=0.8)
    box("cross_v", (0.06, 0.04, 0.6), (0, y1 - 0.45, 1.5), brass)
    box("cross_h", (0.34, 0.04, 0.06), (0, y1 - 0.45, 1.62), brass)
    for cxp in (-0.6, 0.6):
        W1.candle(f"altar_candle{cxp}", (cxp, y1 - 0.45, 1.18), energy=5.0, seed=int(cxp * 10) + 50)
    for k, ex in enumerate((-1.1, 0.0, 1.1)):
        hh = 3.0 if k == 1 else 2.4
        quad("east_lancet", 0.8, hh, (ex, y1 - 0.02, 2.4 + hh / 2), lanc, rot=(90, 0, 180))
    light("east_glow", "AREA", (0, y1 - 0.4, 3.6), (0.92, 0.94, 1.0), o.get("east_e", 500.0), size=3.0, size_y=3.0, rot=(-90, 0, 0))
    # columns
    for cxp in (-2.15, 2.15):
        for cy in (0.0, 3.0, 6.0, 9.0):
            cyl("column", 0.24, h - 0.4, (cxp, cy, (h - 0.4) / 2), stone, seg=12)
            box("column_cap", (0.6, 0.6, 0.2), (cxp, cy, h - 0.4), stone)
    hx, hy = o.get("hymn", (-2.15, -0.25))
    quad("hymn_board", 0.42, 0.7, (hx, hy - 0.01, 2.0), mat("evf_hymn_m", tex="evf_hymn.png", uv_fixed=True, rough=0.8), rot=(90, 0, 0))
    # pews stacked against the walls
    pew = mat("evf_pew", (0.32, 0.22, 0.14), tex="timber.png", tile=0.8, rough=0.6)
    for sx in (-2.95, 2.95):
        for py in (-1.2, 9.6):
            for k in range(3):
                slab("pew", sx - 0.25, sx + 0.25, py - 1.0, py + 1.0, 0.45 + k * 0.5, 0.5 + k * 0.5, pew)
                slab("pew_back", sx + 0.2, sx + 0.25, py - 1.0, py + 1.0, 0.5 + k * 0.5, 0.95 + k * 0.5, pew)
    # the beds: occupied ones get extras from the spec; the rest get copies of those men (post), every man under a
    # blanket that follows his shape (the far beds used to hold hand-built lumps with a ball for a head)
    for (cx, cy, yaw, occupied) in o.get("beds", []):
        camp_bed("ward_bed", cx, cy, yaw=yaw, blanket=False)
    for k, (lx, ly) in enumerate(o.get("stands", [(-1.0, 2.4), (1.0, 5.2), (-1.0, 8.0)])):
        cyl("lamp_stand", 0.02, 1.6, (lx, ly, 0.8), mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5), seg=6)
        W1.lantern(f"ward_lantern{k}", (lx, ly, 1.72), energy=o.get("lantern_e", 40.0), seed=20 + k)
    light("nave_fill", "POINT", (0.0, -1.2, 2.6), (0.95, 0.92, 0.88), o.get("fill", 70.0), size=1.5, shadow=False)
    W1.extra_lights(o.get("lights", []))
    volume_box("nave_haze", (x0, x1, y0, y1, 0.0, h), o.get("haze", 0.014), color=(0.92, 0.92, 0.9), anis=0.5, noise_scale=0.6,
               drift=(0.2, 0.3, 0.1))

    def post(spec, bp, mats, mouth, frames, cam):
        dress_people(spec)
        if o.get("mask", True):
            # the tied surgeon's mask the doctor wears in ev_discovered: gauze_mask sat inside the face, turned sideways
            tied_mask("orderly_mask", mouth, frames, pad_col=(0.62, 0.6, 0.55))
        if o.get("carry_lamp", True):
            carried_lamp("orderly_lamp", mats["RightHand"], frames, energy=o.get("carry_e", 45.0), seed=31)
        ward_beds(spec, o.get("beds", []), frames)

    return {"floor": 0.0, "post": post}


def clone_person(who, name, delta):
    """A copy of a person (armature and meshes sharing the source's mesh data and baked action) moved by the world
    matrix `delta` (applied to the source's root): cheap extra sleepers. Returns the copied meshes."""
    root = bpy.data.objects.get(f"{who}_root")
    arm, meshes = _char_parts(who)
    if root is None or arm is None:
        return []
    cr = _empty(f"{name}_root")
    cr.matrix_world = delta @ root.matrix_world
    a2 = arm.copy()
    _TL.col().objects.link(a2)
    a2.parent = cr
    a2.matrix_parent_inverse = arm.matrix_parent_inverse.copy()
    a2.matrix_basis = arm.matrix_basis.copy()
    out = []
    for m in meshes:
        m2 = m.copy()
        _TL.col().objects.link(m2)
        m2.parent = a2
        m2.matrix_parent_inverse = m.matrix_parent_inverse.copy()
        for md in m2.modifiers:
            if md.type == "ARMATURE":
                md.object = a2
        out.append(m2)
    for o_ in [c for c in arm.children if c.parent_type == "BONE"]:
        o2 = o_.copy()
        _TL.col().objects.link(o2)
        o2.parent = a2
    return out


def ward_beds(spec, beds, frames, length=1.9):
    """Every bed in the ward gets a man under a blanket: the spec's extras lie on the first beds; each empty bed gets
    a copy of the man on the nearest occupied bed facing the same way. The blanket comes up to his chest."""
    sc = bpy.context.scene
    sc.frame_set(1)
    bpy.context.view_layer.update()
    people = {}
    for i in range(len(spec.get("extras", []))):
        arm, meshes = _char_parts(f"extra{i}")
        if arm is not None:
            people[f"extra{i}"] = (arm, meshes)
    taken = {}
    for k, (cx, cy, yaw, occ) in enumerate(beds):
        best = None
        for who, (arm, _m) in people.items():
            hp = arm.matrix_world @ arm.pose.bones["Hips"].head
            d = math.hypot(hp.x - cx, hp.y - cy)
            if d < 0.7 and (best is None or d < best[0]):
                best = (d, who)
        if best:
            taken[k] = best[1]
    sample = (1, frames // 2)
    for k, (cx, cy, yaw, occ) in enumerate(beds):
        ax = Vector((-math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0))
        ends = (Vector((cx, cy, 0)) + ax * length / 2, Vector((cx, cy, 0)) - ax * length / 2)
        if k in taken:
            who = taken[k]
            arm, meshes = people[who]
            objs = meshes
            head = arm.matrix_world @ arm.pose.bones["Head"].head
        else:
            # the nearest occupied bed with the same yaw lends its man
            cands = [(abs(beds[j][1] - cy), j) for j in taken if beds[j][2] == yaw]
            if not cands:
                continue
            j = min(cands)[1]
            who = taken[j]
            sx, sy = beds[j][0], beds[j][1]
            delta = Matrix.Translation((cx - sx, cy - sy, 0))
            objs = clone_person(who, f"ward_sleeper{k}", delta)
            arm, _m = people[who]
            head = delta @ (arm.matrix_world @ arm.pose.bones["Head"].head)
        hd = min(ends, key=lambda e: (Vector((head.x, head.y, 0)) - e).length)
        ft = ends[1] if hd is ends[0] else ends[0]
        u_head = (Vector((head.x, head.y, 0)) - ft).dot((hd - ft).normalized())
        drape_blanket(f"ward_blanket{k}", objs, (ft.x, ft.y), (hd.x, hd.y), 0.42, width=0.7, edges=[[1, u_head - 0.36]],
                      frames=frames, sample=sample, hang=0.2)

def fire(name, loc, size=1.0, energy=900.0, seed=0, tongues=7, smoke=True, smoke_h=5.0, embers=30, spread=(0.8, 0.5)):
    """A fire: flickering emissive flame tongues (keyed scale and sway per frame), a strong orange light that breathes
    and stutters with them, a column of smoke rising above (a dark volume lit from below) and embers drifting up."""
    n = _frames()
    r = random.Random(seed)
    x, y, z = loc
    hot = mat(f"evf_flame_hot", (1.0, 0.75, 0.35), emit=(1.0, 0.62, 0.22), emit_strength=22.0, rough=1.0)
    core = mat(f"evf_flame_core", (1.0, 0.92, 0.7), emit=(1.0, 0.86, 0.55), emit_strength=40.0, rough=1.0)
    for k in range(tongues):
        ox, oy = r.uniform(-spread[0], spread[0]) * size, r.uniform(-spread[1], spread[1]) * size
        hh = r.uniform(0.6, 1.3) * size
        t = cyl(f"{name}_tongue{k}", 0.22 * size, hh, (0, 0, hh / 2), hot if k % 3 else core, seg=6, r2=0.01)
        t.visible_shadow = False
        root = _empty(f"{name}_t{k}", (x + ox, y + oy, z))
        t.parent = root
        ph, fr = r.uniform(0, 6.28), r.uniform(0.25, 0.45)
        for f in range(1, n + 1):
            s_ = 0.65 + 0.35 * math.sin(f * fr + ph) + 0.25 * r.random()
            root.scale = (0.8 + 0.3 * r.random(), 0.8 + 0.3 * r.random(), max(0.2, s_))
            root.rotation_euler = (0.15 * math.sin(f * 0.21 + ph), 0.15 * math.cos(f * 0.17 + ph), 0)
            root.keyframe_insert("scale", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)
    lo = light(f"{name}_l", "POINT", (x, y, z + 0.8 * size), (1.0, 0.55, 0.22), energy, size=0.5 * size)
    for f in range(0, n + 2):
        k = 0.75 + 0.2 * math.sin(f * 0.37 + seed) + 0.15 * r.random()
        lo.data.energy = energy * _TL.LIGHT_SCALE * k
        lo.data.keyframe_insert("energy", frame=f)
    if smoke:
        volume_box(f"{name}_smoke", (x - 1.2 * size, x + 1.2 * size, y - 1.0 * size, y + 1.0 * size, z + 0.6 * size, z + smoke_h), 1.6,
                   color=(0.03, 0.025, 0.02), anis=0.0, noise_scale=1.3, drift=(0.15, 0.0, 0.0), rise=-1.2,
                   emit=((1.0, 0.45, 0.15), 0.04))
    em = mat("evf_ember", (1, 0.6, 0.2), emit=(1.0, 0.55, 0.2), emit_strength=30.0)
    for k in range(embers):
        e = ball(f"{name}_ember{k}", 0.012, (x, y, z), em, subdiv=1)
        e.visible_shadow = False
        ox, oy = r.uniform(-0.7, 0.7) * size, r.uniform(-0.5, 0.5) * size
        life, off, vz = r.randint(30, 60), r.randint(0, 60), r.uniform(0.04, 0.08)
        for f in range(1, n + 1):
            u = ((f + off) % life) / life
            e.location = (x + ox + 0.4 * u * math.sin(k + f * 0.05), y + oy + 0.2 * u * math.cos(k), z + 0.5 * size + vz * life * u)
            e.scale = (1, 1, 1) if u < 0.9 else (0.01, 0.01, 0.01)
            e.keyframe_insert("location", frame=f)
            e.keyframe_insert("scale", frame=f)
    return lo


# ------------------------------------------------------------------ fire made of flame cards (camera-facing sheets)
_FACE_CAM = []          # cards that turn to face the camera (a set's post() hands them to face_camera)


def face_camera(cam, obs=None):
    """Keep flame and smoke cards turned to the camera about their upright axis."""
    for ob in (obs if obs is not None else _FACE_CAM):
        c = ob.constraints.new("LOCKED_TRACK")
        c.target = cam
        c.track_axis = "TRACK_NEGATIVE_Y"
        c.lock_axis = "LOCK_Z"


def _shader_kit(nt, frames):
    """Math helpers for a node tree: M(op, a, b) -> socket, S(x, a, b) smoothstep, T shot time in seconds (keyed)."""
    def M(op, a, b=None, clamp=False):
        nd = nt.nodes.new("ShaderNodeMath")
        nd.operation = op
        nd.use_clamp = clamp
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                nd.inputs[i].default_value = x
            else:
                nt.links.new(x, nd.inputs[i])
        return nd.outputs[0]

    def S(x, a, b):
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.clamp = True
        nt.links.new(x, mr.inputs["Value"])
        mr.inputs["From Min"].default_value = a
        mr.inputs["From Max"].default_value = b
        return mr.outputs["Result"]

    tv = nt.nodes.new("ShaderNodeValue")
    for f, v in ((1, 0.0), (frames + 1, frames / 30.0)):
        tv.outputs[0].default_value = v
        tv.outputs[0].keyframe_insert("default_value", frame=f)
    if nt.animation_data and nt.animation_data.action:
        for fc in _TL._fcurves(nt.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    return M, S, tv.outputs[0]


def _noise4(nt, M, coord_xy, seed, t, wrate, scale, detail, rough):
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(coord_xy[0], cmb.inputs[0])
    nt.links.new(coord_xy[1], cmb.inputs[1])
    nt.links.new(seed, cmb.inputs[2])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nz.inputs["Roughness"].default_value = rough
    nt.links.new(cmb.outputs[0], nz.inputs["Vector"])
    nt.links.new(M("ADD", M("MULTIPLY", t, wrate), seed), nz.inputs["W"])
    return nz


def _fresh_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(nd)
    return m, nt, next(nd for nd in nt.nodes if nd.type == "OUTPUT_MATERIAL")


_CARD_MATS = {}


def flame_card_mat(strength=9.0):
    """A sheet of flame: a teardrop outline torn by two scrolling 4D noises (the shape boils and changes every frame,
    tongues licking up and breaking off), coloured by heat from deep red at the edges to white-yellow at the root."""
    key = ("flame", strength)
    if key in _CARD_MATS:
        return _CARD_MATS[key]
    frames = _frames()
    m, nt, out = _fresh_material(f"evf_flame_card_{strength}")
    M, S, t = _shader_kit(nt, frames)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    seed = M("MULTIPLY", oi.outputs["Random"], 97.0)
    n1 = _noise4(nt, M, (M("ADD", M("MULTIPLY", u, 1.4), seed), M("SUBTRACT", M("MULTIPLY", v, 1.1), M("MULTIPLY", t, 1.5))), seed, t, 0.5, 2.0, 2.0, 0.5)
    sc = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(n1.outputs["Color"], sc.inputs[0])
    u2 = M("ADD", u, M("MULTIPLY", M("SUBTRACT", sc.outputs[0], 0.5), M("ADD", 0.12, M("MULTIPLY", v, 0.6))))
    v2 = M("ADD", v, M("MULTIPLY", M("SUBTRACT", sc.outputs[1], 0.5), M("MULTIPLY", v, 0.3)))
    n2 = _noise4(nt, M, (M("ADD", M("MULTIPLY", u, 3.2), seed), M("SUBTRACT", M("MULTIPLY", v, 2.0), M("MULTIPLY", t, 3.0))), seed, t, 1.0, 2.4, 4.0, 0.6)
    # the outline: round at the root, drawn up to a point
    wv = M("MAXIMUM", M("MULTIPLY", M("MULTIPLY", M("POWER", M("MULTIPLY", v2, 3.5, clamp=True), 0.5),
                                      M("POWER", M("SUBTRACT", 1.0, v2, clamp=True), 0.85)), 0.5), 0.01)
    fld = M("SUBTRACT", 1.0, M("DIVIDE", M("ABSOLUTE", M("SUBTRACT", u2, 0.5)), wv))
    fld = M("ADD", fld, M("MULTIPLY", M("SUBTRACT", n2.outputs["Fac"], 0.5), M("ADD", 0.7, M("MULTIPLY", v2, 1.3))))
    fld = M("SUBTRACT", fld, M("MULTIPLY", v2, 0.2))
    alpha = M("MULTIPLY", S(fld, 0.0, 0.28), S(v, 0.0, 0.12))
    heat = M("MULTIPLY", M("MULTIPLY", fld, 1.4, clamp=True), M("SUBTRACT", 1.0, M("MULTIPLY", v2, 0.5)))
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0.3, 0.03, 0.0, 1.0)
    els[1].position, els[1].color = 1.0, (1.0, 0.95, 0.82, 1.0)
    for p_, c_ in ((0.25, (0.85, 0.18, 0.02)), (0.5, (1.0, 0.48, 0.08)), (0.75, (1.0, 0.75, 0.35))):
        e_ = els.new(p_)
        e_.color = (*c_, 1.0)
    nt.links.new(heat, ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(M("MULTIPLY", M("ADD", 0.3, M("MULTIPLY", heat, 1.3)), strength), em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(alpha, mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    _CARD_MATS[key] = m
    return m


def smoke_card_mat(col=(0.045, 0.04, 0.035)):
    """A puff of dark smoke: a soft disc torn by slow 4D noise; the object's colour alpha fades it in and out, its red
    channel is the orange glow of the fire underneath it."""
    key = ("smoke", tuple(col))
    if key in _CARD_MATS:
        return _CARD_MATS[key]
    frames = _frames()
    m, nt, out = _fresh_material(f"evf_smoke_card_{col}")
    M, S, t = _shader_kit(nt, frames)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    seed = M("MULTIPLY", oi.outputs["Random"], 53.0)
    du, dv = M("SUBTRACT", u, 0.5), M("SUBTRACT", v, 0.5)
    r_ = M("MULTIPLY", M("SQRT", M("ADD", M("MULTIPLY", du, du), M("MULTIPLY", dv, dv))), 2.0)
    radial = S(M("SUBTRACT", 1.0, r_), 0.0, 0.6)
    nz = _noise4(nt, M, (M("ADD", M("MULTIPLY", u, 1.8), seed), M("ADD", M("MULTIPLY", v, 1.8), seed)), seed, t, 0.25, 1.6, 5.0, 0.6)
    dens = S(M("SUBTRACT", M("ADD", radial, M("MULTIPLY", M("SUBTRACT", nz.outputs["Fac"], 0.5), 1.1)), 0.15), 0.0, 0.5)
    alpha = M("MULTIPLY", M("MULTIPLY", dens, oi.outputs["Alpha"]), 0.92)
    scol = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(oi.outputs["Color"], scol.inputs[0])
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (*col, 1.0)
    bs.inputs["Roughness"].default_value = 1.0
    try:
        bs.inputs["Specular IOR Level"].default_value = 0.0
    except KeyError:
        pass
    bs.inputs["Emission Color"].default_value = (1.0, 0.42, 0.12, 1.0)
    nt.links.new(M("MULTIPLY", M("MULTIPLY", scol.outputs[0], M("SUBTRACT", 1.0, v, clamp=True)), 1.0), bs.inputs["Emission Strength"])
    nt.links.new(alpha, bs.inputs["Alpha"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    _CARD_MATS[key] = m
    return m


def _card(name, w, h, m, base=True):
    z0, z1 = (0.0, h) if base else (-h / 2, h / 2)
    ob = mesh_from(name, [(-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, z1), (-w / 2, 0, z1)], [(0, 1, 2, 3)], m,
                   uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    ob.visible_shadow = False
    _FACE_CAM.append(ob)
    return ob


def flicker_keys(n, seed, base=0.78, amp=0.34):
    """Per-frame multipliers for firelight: two beating sines and a jittery random walk, never below 0.3."""
    r = random.Random(seed)
    out, w = [], 0.0
    for f in range(n + 2):
        w = (w + r.uniform(-0.3, 0.3)) * 0.78
        out.append(max(0.3, base + amp * (0.5 * math.sin(f * 0.37 + seed) + 0.3 * math.sin(f * 1.13 + 2 * seed) + w)))
    return out


def key_flicker(lo, energy, n, seed, **kw):
    for f, k in enumerate(flicker_keys(n, seed, **kw)):
        lo.data.energy = energy * _TL.LIGHT_SCALE * k
        lo.data.keyframe_insert("energy", frame=f)


def smoke_column(name, loc, frames, n=9, life=130, rise=1.2, drift=(0.5, 0.15), size0=1.2, size1=5.0, seed=0, glow=1.0, col=(0.045, 0.04, 0.035)):
    """Dark smoke rolling up off a fire: puffs born at `loc` that rise, swell, drift downwind and fade, staggered so the
    column is full from the first frame."""
    m = smoke_card_mat(col)
    r = random.Random(seed)
    for k in range(n):
        ob = _card(f"{name}{k}", 1.0, 1.0, m, base=False)
        off = k * life / n + r.uniform(-4, 4)
        jx, jy = r.uniform(-0.3, 0.3), r.uniform(-0.2, 0.2)
        for f in range(0, frames + 2):
            age = ((f + off) % life) / life
            secs = age * life / 30.0
            s = size0 + (size1 - size0) * age ** 0.7
            ob.location = (loc[0] + jx + drift[0] * secs * (0.4 + age), loc[1] + jy + drift[1] * secs, loc[2] + rise * secs + s * 0.3)
            ob.scale = (s, s, s)
            a = min(1.0, age / 0.12) * (1.0 - max(0.0, (age - 0.5) / 0.5))
            ob.color = (glow * max(0.0, 1.0 - age * 2.5), 0.0, 0.0, a)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
            ob.keyframe_insert("color", frame=f)
        _interp(ob, "LINEAR")


def fire_cards(name, loc, w, h, n_cards=4, energy=900.0, seed=0, smoke=True, smoke_kw=None, embers=16, spread=0.4, strength=9.0,
               light_z=0.5):
    """A fire of flame cards: overlapping sheets of boiling flame (each its own size and flicker), an orange light that
    breathes and stutters, sparks drifting up, and (smoke=True) a column of dark smoke rising off the top."""
    n = _frames()
    r = random.Random(seed)
    m = flame_card_mat(strength)
    x, y, z = loc
    for k in range(n_cards):
        ww, hh = w * r.uniform(0.55, 1.0), h * r.uniform(0.6, 1.0)
        ob = _card(f"{name}_card{k}", ww, hh, m)
        ob.location = (x + r.uniform(-spread, spread) * w, y + r.uniform(-0.3, 0.3) * w, z + r.uniform(-0.05, 0.08) * h)
        ph = r.uniform(0, 6.28)
        for f in range(1, n + 1):
            sz = 1.0 + 0.16 * (0.6 * math.sin(f * 0.53 + ph) + 0.4 * math.sin(f * 1.31 + 2 * ph)) + 0.07 * r.uniform(-1, 1)
            ob.scale = (1.0 + 0.06 * math.sin(f * 0.41 + 1.3 * ph), 1.0, sz)
            ob.keyframe_insert("scale", frame=f)
    lo = light(f"{name}_l", "POINT", (x, y, z + light_z * h), (1.0, 0.5, 0.18), energy, size=0.3 * w)
    key_flicker(lo, energy, n, seed)
    if smoke:
        smoke_column(f"{name}_smoke", (x, y, z + h * 0.75), n, seed=seed + 5, **(smoke_kw or {}))
    em = mat("evf_ember", (1, 0.6, 0.2), emit=(1.0, 0.55, 0.2), emit_strength=30.0)
    for k in range(embers):
        e = ball(f"{name}_ember{k}", 0.012, (x, y, z), em, subdiv=1)
        e.visible_shadow = False
        ox, oy = r.uniform(-0.5, 0.5) * w, r.uniform(-0.3, 0.3) * w
        life, off, vz = r.randint(30, 60), r.randint(0, 60), r.uniform(0.05, 0.1)
        for f in range(1, n + 1):
            u = ((f + off) % life) / life
            e.location = (x + ox + 0.5 * u * math.sin(k + f * 0.05), y + oy + 0.2 * u * math.cos(k), z + h * 0.5 + vz * life * u)
            e.scale = (1, 1, 1) if u < 0.9 else (0.01, 0.01, 0.01)
            e.keyframe_insert("location", frame=f)
            e.keyframe_insert("scale", frame=f)
    return lo


def riot_fires_cards(o, fires, huts):
    """The burning huts of the riot (polish pass): flame cards boiling out of each fallen roof and its road-side
    windows, dark smoke rolling up and away downwind, sparks, and orange light flickering hard on the walls and men."""
    n = _frames()
    for k, (fx, fy, fs, fe) in enumerate(fires):
        fe = fe * o.get("fire_scale", 1.0)
        side = -1.0 if fx > 0 else 1.0                       # toward the road
        hut = min(huts, key=lambda hh: (hh[0] - fx) ** 2 + (hh[1] - fy) ** 2)
        rx = fx + side * 1.0
        inner = light(f"fire{k}_inner", "POINT", (fx, fy, 1.2), (1.0, 0.5, 0.18), fe * 0.6, size=0.8)
        key_flicker(inner, fe * 0.6, n, 40 + k)
        fire_cards(f"fire{k}_roof", (rx, fy + 0.3, 1.3), w=2.2 * fs, h=3.4 * fs, n_cards=o.get("cards_n", 5), energy=fe * 0.55, seed=50 + k,
                   strength=o.get("flame_e", 9.0),
                   smoke_kw={"size0": 1.4 * fs, "size1": 5.5 * fs, "rise": 1.3, "drift": tuple(o.get("wind", (0.55, 0.15))), "n": 10,
                             "glow": o.get("smoke_glow", 0.25), "col": tuple(o.get("smoke_col", (0.03, 0.027, 0.024)))})
        glow = light(f"fire{k}_road", "POINT", (rx + side * 1.4, fy, 3.2), (1.0, 0.55, 0.22), fe * 0.5 * o.get("road_glow", 1.0), size=1.0)
        key_flicker(glow, fe * 0.5 * o.get("road_glow", 1.0), n, 70 + k)
        wx = hut[0] + side * 2.12
        for j, dy in enumerate((-2.0, 2.0)):
            fire_cards(f"fire{k}_win{j}", (wx, hut[1] + dy, 1.02), w=0.75, h=1.3, n_cards=2, energy=fe * 0.07, seed=60 + k * 3 + j, smoke=False,
                       embers=4, spread=0.15, strength=o.get("flame_e", 9.0))
    # (the last two: firelight from off-screen behind the camera on the men's faces and the near walls)
    for j, (lx, ly, lz, le) in enumerate(o.get("fire_fill", [(1.3, 3.3, 2.4, 260.0), (-1.6, 5.6, 2.6, 160.0), (0.9, -0.4, 1.8, 150.0),
                                                             (-2.2, 2.2, 2.4, 110.0)])):
        lo = light(f"fire_fill{j}", "POINT", (lx, ly, lz), (1.0, 0.5, 0.18), le, size=0.6, shadow=False)
        key_flicker(lo, le, n, 90 + j)


def army_hut(name, cx, cy, length=6.0, width=4.0, wall_h=2.3, ridge=3.4, burnt=0.0, door_side=1, windows=True, yaw=0.0, fallen_side=1):
    """A wooden army hut: weatherboarded walls, a felt-covered pitched roof, windows down the long sides, a door in the
    gable end facing the road. burnt > 0: charred boards, a roof panel fallen in, the windows glowing."""
    wb = mat("evf_wb_m", (0.6, 0.55, 0.48), tex="evf_weatherboard.png", tile=1.0, rough=0.85)
    charred = mat("evf_charred", (0.08, 0.07, 0.06), tex="evf_weatherboard.png", tile=1.0, rough=1.0)
    felt = mat("evf_felt", (0.15, 0.15, 0.15), tex="corrugated.png", tile=0.7, rough=0.9)
    before = set(bpy.data.objects)
    hl, hw = length / 2, width / 2
    m_wall = charred if burnt > 0.5 else wb
    slab(f"{name}_wall_l", -hw - 0.05, -hw, -hl, hl, 0.25, wall_h, m_wall)
    slab(f"{name}_wall_r", hw, hw + 0.05, -hl, hl, 0.25, wall_h, m_wall)
    slab(f"{name}_end_a", -hw, hw, -hl - 0.05, -hl, 0.25, wall_h, m_wall)
    slab(f"{name}_end_b", -hw, hw, hl, hl + 0.05, 0.25, wall_h, m_wall)
    for e, yy in ((0, -hl - 0.05), (1, hl + 0.05)):
        verts = [(-hw, yy, wall_h), (hw, yy, wall_h), (0, yy, ridge)]
        mesh_from(f"{name}_gable{e}", verts, [(0, 1, 2)], m_wall, uvs=[(0, 0), (1, 0), (0.5, 0.5)])
    slab(f"{name}_base", -hw - 0.1, hw + 0.1, -hl - 0.1, hl + 0.1, 0.0, 0.25, mat("evf_hut_base", (0.3, 0.28, 0.25), tex="evf_stone.png", tile=0.8,
                                                                                     rough=0.9))
    slope = math.hypot(hw + 0.2, ridge - wall_h)
    ang = math.degrees(math.atan2(ridge - wall_h, hw + 0.2))
    for s in (-1, 1):
        if burnt > 0.5 and s == fallen_side:
            # the right roof slope has fallen in: a tilted, broken panel inside
            box(f"{name}_roof_fallen", (slope * 0.7, length * 0.5, 0.05), (s * hw * 0.4, -hl * 0.2, wall_h * 0.6), felt, rot=(14, s * ang * 2.2, 0))
            continue
        box(f"{name}_roof", (slope, length + 0.4, 0.05), (s * (hw + 0.2) / 2, 0, (wall_h + ridge) / 2), felt, rot=(0, s * ang, 0))
    if windows:
        glow = emissive("evf_hut_win_fire", (1.0, 0.55, 0.2), 6.0) if burnt > 0 else mat("evf_hut_win_dark", (0.05, 0.05, 0.06), rough=0.2, spec=0.8)
        for s in (-1, 1):
            for k in range(3):
                wy = -hl + 1.0 + k * (length - 2.0) / 2
                quad(f"{name}_win", 0.7, 0.8, (s * (hw + 0.06), wy, 1.45), glow, rot=(90, 0, 90 * s))
    door = mat("evf_hut_door", (0.2, 0.15, 0.1), tex="timber.png", tile=0.6, rough=0.8)
    dy = door_side * (hl + 0.06)
    quad(f"{name}_door", 0.9, 1.9, (0, dy, 1.2), door, rot=(90, 0, 0 if door_side < 0 else 180))
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (cx, cy, 0)
    piv.rotation_euler = (0, 0, math.radians(yaw))
    return piv


# ------------------------------------------------------------------ 6. demobilisation camp riot
def set_ev_riot(o):
    """A demobilisation camp at night in March 1919, the men rioting over the delay in shipping them home: rows of
    wooden huts along a churned mud road, two of them burning (flames out of the windows, a roof fallen in, smoke and
    embers), the CANTEEN hut with WHEN DO WE SAIL? chalked on its wall, an overturned handcart, barrels; a flare
    floating down over it all."""
    random.seed(o.get("seed", 26))
    n = _frames()
    world((0.05, 0.06, 0.1), o.get("ambient", 0.35))
    mud = mat("evf_camp_mud", (0.32, 0.27, 0.21), tex="mud.png", tile=1.2, rough=0.6, spec=0.5)
    slab("ground", -14.0, 14.0, -6.0, 26.0, -0.05, 0.0, mud)
    # huts: (x, y, burning, yaw); a burning hut's roof has fallen in on the road side
    for k, (hx, hy, burn, yaw) in enumerate(o.get("huts", [(3.6, 5.5, 1.0, 0), (-3.8, 1.0, 0.0, 0), (-3.8, 8.5, 1.0, 0), (3.6, 13.5, 0.0, 0),
                                                           (-3.8, 16.0, 0.0, 0)])):
        army_hut(f"hut{k}", hx, hy, burnt=burn, door_side=-1, yaw=yaw, fallen_side=-1 if hx > 0 else 1)
    # the canteen hut near the camera: its sign and the chalked question on the road side
    cx, cy = o.get("canteen", (-3.8, 1.0))
    quad("canteen_sign", 1.2, 0.4, (cx + 2.07, cy - 1.6, 2.0), mat("evf_canteen_m", tex="evf_sign_canteen.png", uv_fixed=True, rough=0.8), rot=(90, 0, 90))
    # a plank fence by the road, turned toward the camera, with the men's question chalked on it
    fx_, fy_, fyaw = o.get("fence", (-0.95, 3.1, 20))
    planks = mat("evf_fence", (0.3, 0.24, 0.17), tex="planks.png", tile=0.6, rough=0.9)
    box("chalk_fence", (2.2, 0.05, 1.5), (fx_, fy_, 0.85), planks, rot=(0, 0, fyaw))
    a_ = math.radians(fyaw)
    quad("chalk_sail", 1.8, 1.12, (fx_ - 0.03 * math.sin(a_) * -1, fy_ - 0.03 * math.cos(a_), 0.95),
         mat("evf_chalksail_m", tex="evf_chalk_sail.png", uv_fixed=True, tex_alpha=True, clip=True, rough=1.0, tex_emit=True, emit_strength=0.25),
         rot=(90, 0, fyaw))
    for d_ in (-1.0, 1.0):
        box("fence_post", (0.1, 0.1, 1.8), (fx_ + d_ * math.cos(a_), fy_ + d_ * math.sin(a_) + 0.05, 0.9), planks, rot=(0, 0, fyaw))
    fires_ = o.get("fires", [(3.4, 5.0, 1.3, 1400.0), (-3.6, 8.2, 1.0, 900.0)])
    if o.get("cards"):
        _FACE_CAM.clear()
        burning = [(hx, hy) for (hx, hy, burn, _y) in o.get("huts", [(3.6, 5.5, 1.0, 0), (-3.8, 1.0, 0.0, 0), (-3.8, 8.5, 1.0, 0),
                                                                      (3.6, 13.5, 0.0, 0), (-3.8, 16.0, 0.0, 0)]) if burn > 0.5]
        riot_fires_cards(o, fires_, burning)
        fires_ = []
    # fires in the burning huts (inside, out of the windows and the fallen roof)
    for k, (fx, fy, fs, fe) in enumerate(fires_):
        fire(f"fire{k}", (fx, fy, 0.3), size=fs, energy=fe * o.get("fire_scale", 1.0), seed=40 + k, smoke_h=8.0, spread=(0.9, 1.6))
        # flames leaping out where the roof has fallen in (road side), and out of the road-side windows
        rx = fx - 1.0 if fx > 0 else fx + 1.0
        fire(f"fire{k}_roof", (rx, fy + 0.3, 1.9), size=fs * 1.5, energy=fe * 0.45, seed=50 + k, smoke=False, embers=20, spread=(0.5, 1.4))
        # the glow thrown across the road from the open roof
        glow_l = light(f"fire{k}_road", "POINT", (rx - (1.4 if fx > 0 else -1.4), fy, 3.2), (1.0, 0.55, 0.22), fe * 0.5 * o.get("road_glow", 1.0), size=1.0)
        r_ = random.Random(70 + k)
        for f in range(0, n + 2):
            glow_l.data.energy = fe * 0.5 * o.get("road_glow", 1.0) * _TL.LIGHT_SCALE * (0.75 + 0.2 * math.sin(f * 0.41 + k) + 0.12 * r_.random())
            glow_l.data.keyframe_insert("energy", frame=f)
        wx = fx - 1.85 if fx > 0 else fx + 1.85
        for j, wy in enumerate((fy - 1.9, fy + 1.1)):
            fire(f"fire{k}_win{j}", (wx, wy, 1.05), size=0.38, energy=fe * 0.06, seed=60 + k * 3 + j, smoke=False, embers=4, tongues=4,
                 spread=(0.3, 0.6))
    # debris in the road: an overturned handcart, barrels, a smashed door
    wood = mat("evf_cart_wood", (0.35, 0.26, 0.17), tex="timber.png", tile=0.6, rough=0.8)
    ux, uy = o.get("cart", (1.2, 3.2))
    box("cart_bed", (1.3, 0.8, 0.08), (ux, uy, 0.45), wood, rot=(70, 0, 25))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.04, major_segments=16, minor_segments=4, location=(ux - 0.5, uy - 0.4, 0.42),
                                     rotation=(math.radians(90), 0, math.radians(25)))
    tor = bpy.context.active_object
    tor.name = "cart_wheel"
    tor.data.materials.append(wood)
    barrel = mat("evf_barrel", (0.36, 0.27, 0.17), tex="timber.png", tile=0.5, rough=0.8)
    cyl("barrel_down", 0.28, 0.85, (-1.0, 6.4, 0.28), barrel, seg=12, r2=0.24, rot=(90, 0, 60))
    cyl("barrel_up", 0.28, 0.85, (-1.6, 6.0, 0.425), barrel, seg=12, r2=0.24)
    box("smashed_door", (0.9, 1.9, 0.05), (0.6, 9.0, 0.03), mat("evf_hut_door", (0.2, 0.15, 0.1), tex="timber.png", tile=0.6, rough=0.8), rot=(0, 0, 20))
    # telegraph poles and a wire fence at the back, a flare drifting down
    for k in range(4):
        cyl("tel_pole", 0.08, 6.0, (6.5, -2.0 + k * 7.0, 3.0), wood, seg=6)
    if o.get("flare", True):
        W1.flare(start=o.get("flare_at", 8), x=1.5, y=12.0, z0=11.0, fall=3.0, energy=o.get("flare_e", 1800.0))
    light("riot_moon", "SUN", (0, 0, 10), (0.55, 0.62, 0.85), o.get("moon", 0.06), rot=(-40, 0, 30))
    W1.extra_lights(o.get("lights", []))
    volume_box("camp_smoke_haze", (-14, 14, -6, 26, 0.0, 6.0), o.get("haze", 0.01), color=(0.6, 0.55, 0.5), anis=0.3, noise_scale=0.4,
               drift=(0.4, 0.0, 0.1))

    def post(spec, bp, mats, mouth, frames, cam):
        dress_people(spec)
        if o.get("cards"):
            face_camera(cam)

    return {"floor": 0.0, "post": post}

def morse_presses(text, start, dot=3, unit=3):
    """[(down_frame, up_frame), ...] for a Morse string of '.', '-' and ' ' (gaps), `unit` frames per element."""
    out, f = [], start
    for ch in text:
        if ch == ".":
            out.append((f, f + dot))
            f += dot + unit
        elif ch == "-":
            out.append((f, f + 3 * unit))
            f += 3 * unit + unit
        else:
            f += 3 * unit
    return out


def telegraph_key(name, x, y, top, presses, yaw=0.0, s=1.0):
    """A brass Morse key on its wooden base, the lever keyed down for each press (nobody's hand on it)."""
    wood = mat("evf_key_base2", (0.5, 0.36, 0.22), tex="timber.png", tile=0.4, rough=0.45)
    brass = mat("evf_brass_key", (0.8, 0.62, 0.3), rough=0.3, metal=0.8)
    black = mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    before = set(bpy.data.objects)
    box(f"{name}_base", (0.1, 0.18, 0.025), (0, 0, 0.0125), wood)
    box(f"{name}_pillar", (0.03, 0.02, 0.03), (0, 0.02, 0.04), brass)
    lever_piv = _empty(f"{name}_lever_piv", (0, 0.02, 0.055))
    lv = box(f"{name}_lever", (0.018, 0.15, 0.012), (0, -0.045, 0.055), brass)
    knob = cyl(f"{name}_knob", 0.016, 0.016, (0, -0.11, 0.07), black, seg=10)
    cyl(f"{name}_contact", 0.006, 0.012, (0, -0.07, 0.03), brass, seg=6)
    for ob in (lv, knob):
        ob.parent = lever_piv
        ob.matrix_parent_inverse = Matrix.Translation((0, 0.02, 0.055)).inverted()
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (x, y, top)
    piv.rotation_euler = (0, 0, math.radians(yaw))
    piv.scale = (s, s, s)
    n = _frames()
    for f in range(1, n + 1):
        down = any(a <= f < b for a, b in presses)
        lever_piv.rotation_euler = (math.radians(-6.0 if down else 0.0), 0, 0)
        lever_piv.keyframe_insert("rotation_euler", frame=f)
    _interp(lever_piv, "CONSTANT")
    return piv


def field_telephone(name, x, y, top, rings, yaw=0.0):
    """A field telephone in its wooden case, the handset in its cradle; it jumps and rattles on the table while it
    rings (rings: [(f0, f1), ...])."""
    case = mat("evf_phone_case", (0.32, 0.22, 0.13), tex="timber.png", tile=0.4, rough=0.6)
    black = mat("evf_bakelite", (0.04, 0.04, 0.04), rough=0.3, spec=0.6)
    brass = mat("evf_brass", (0.55, 0.42, 0.2), rough=0.35, metal=0.8)
    before = set(bpy.data.objects)
    box(f"{name}_case", (0.26, 0.2, 0.17), (0, 0, 0.085), case)
    box(f"{name}_lid", (0.26, 0.02, 0.15), (0, 0.11, 0.24), case, rot=(-20, 0, 0))
    cyl(f"{name}_crank", 0.008, 0.07, (0.15, 0, 0.1), brass, seg=6, rot=(0, 90, 0))
    box(f"{name}_crank_h", (0.012, 0.012, 0.05), (0.19, 0, 0.08), black)
    tube(f"{name}_handset", (-0.09, -0.02, 0.19), (0.09, -0.02, 0.19), 0.016, black, seg=8)
    for e in (-1, 1):
        ball(f"{name}_cup{e}", 0.028, (e * 0.1, -0.02, 0.2), black, subdiv=1, scale=(1, 1, 0.7))
    cyl(f"{name}_bell", 0.03, 0.02, (0.0, -0.1, 0.12), brass, seg=10, rot=(90, 0, 0))
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (x, y, top)
    piv.rotation_euler = (0, 0, math.radians(yaw))
    base = Vector((x, y, top))
    r = random.Random(13)
    for f in range(1, _frames() + 1):
        ringing = any(a <= f < b for a, b in rings)
        if ringing:
            piv.location = base + Vector((r.uniform(-0.004, 0.004), r.uniform(-0.004, 0.004), abs(r.uniform(0, 0.006))))
            piv.rotation_euler = (0, 0, math.radians(yaw + r.uniform(-1.5, 1.5)))
        else:
            piv.location = base
            piv.rotation_euler = (0, 0, math.radians(yaw))
        piv.keyframe_insert("location", frame=f)
        piv.keyframe_insert("rotation_euler", frame=f)
    return piv


def chair(name, x, y, yaw=0.0, tip=0.0, seat=0.46):
    """A plain wooden chair (tip: degrees knocked over backward about its back legs)."""
    wood = mat("evf_chair", (0.3, 0.2, 0.12), tex="timber.png", tile=0.5, rough=0.6)
    before = set(bpy.data.objects)
    box(f"{name}_seat", (0.42, 0.4, 0.04), (0, 0, seat), wood)
    for dx in (-0.18, 0.18):
        for dy in (-0.17, 0.17):
            box(f"{name}_leg", (0.035, 0.035, seat), (dx, dy, seat / 2), wood)
        box(f"{name}_back_post", (0.035, 0.035, 0.5), (dx, 0.17, seat + 0.25), wood)
    box(f"{name}_back", (0.4, 0.025, 0.14), (0, 0.17, seat + 0.42), wood)
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (x, y, 0.0)
    piv.rotation_euler = (math.radians(-tip), 0, math.radians(yaw))
    if tip:
        piv.location = (x, y, 0.05 + 0.3 * math.sin(math.radians(tip)) * 0.0)
    return piv


# ------------------------------------------------------------------ 7. abandoned headquarters
def set_ev_hq(o):
    """A brigade headquarters in a requisitioned chateau, abandoned: faded wallpaper and panelling, the staff map
    with its pins on the wall, a long table of maps and signal forms, papers blown across the parquet, a chair knocked
    over, a greatcoat left behind; a French window with a torn curtain lifting in the wind; a candle guttering in a
    bottle; the field telephone ringing unanswered and the Morse key clicking by itself."""
    random.seed(o.get("seed", 27))
    n = _frames()
    world((0.62, 0.64, 0.68), o.get("ambient", 0.35))
    x0, x1, y0, y1, h = -2.8, 2.8, -2.6, 3.0, 3.6
    paper_w = mat("evf_wallpaper_m", tex="evf_wallpaper.png", tile=1.0, rough=0.9)
    panel = mat("evf_panel", (0.36, 0.27, 0.18), tex="timber.png", tile=0.8, rough=0.6)
    parquet = mat("evf_parquet", (0.42, 0.3, 0.18), tex="planks.png", tile=0.7, rough=0.5, spec=0.5)
    slab("floor", x0, x1, y0, y1, -0.05, 0.0, parquet)
    slab("ceiling", x0, x1, y0, y1, h, h + 0.05, mat("evf_plaster", (0.78, 0.76, 0.7), rough=0.9))
    slab("back", x0, x1, y1, y1 + 0.1, 0.9, h, paper_w)
    slab("back_dado", x0, x1, y1 - 0.03, y1 + 0.1, 0.0, 0.9, panel)
    slab("right", x1, x1 + 0.1, y0, y1, 0.9, h, paper_w)
    slab("right_dado", x1 - 0.03, x1 + 0.1, y0, y1, 0.0, 0.9, panel)
    # the left wall with a French window (y wy0..wy1, floor to 2.7)
    wy0, wy1, wz1 = o.get("window", (0.2, 1.5, 2.7))
    slab("left_a", x0 - 0.2, x0, y0, wy0, 0, h, paper_w)
    slab("left_b", x0 - 0.2, x0, wy1, y1, 0, h, paper_w)
    slab("left_c", x0 - 0.2, x0, wy0, wy1, wz1, h, paper_w)
    quad("french_sky", wy1 - wy0, wz1, (x0 - 0.18, (wy0 + wy1) / 2, wz1 / 2), emissive("evf_grey_sky", (0.86, 0.87, 0.88), o.get("win_e", 1.8)),
         rot=(90, 0, 90))
    fm = mat("evf_winframe", (0.85, 0.83, 0.78), rough=0.6)
    for yy in (wy0, (wy0 + wy1) / 2, wy1):
        slab("french_bar", x0 - 0.15, x0 - 0.1, yy - 0.03, yy + 0.03, 0, wz1, fm)
    for zz in (0.9, 1.8):
        slab("french_rail", x0 - 0.15, x0 - 0.1, wy0, wy1, zz - 0.02, zz + 0.02, fm)
    # one leaf blown open into the room
    box("french_leaf", (0.04, (wy1 - wy0) / 2, wz1 - 0.05), (x0 + 0.25, wy0 + 0.2, wz1 / 2), fm, rot=(0, 0, -55))
    curtain = mat("evf_curtain", (0.5, 0.42, 0.34), tex="canvas.png", tile=0.6, rough=1.0)
    waving_flag("curtain", (x0 + 0.08, wy1 - 0.25, wz1 + 0.2), wz1 + 0.1, 0.55, curtain, rot=(0, 90, 0), height=0.1, waves=0.7, period=2.6,
                droop=0.0)
    slab("curtain_rail", x0 + 0.04, x0 + 0.1, wy0 - 0.4, wy1 + 0.4, wz1 + 0.18, wz1 + 0.22, mat("evf_brass", (0.55, 0.42, 0.2), rough=0.35, metal=0.8))
    light("french_light", "AREA", (x0 + 0.1, (wy0 + wy1) / 2, wz1 / 2 + 0.2), (0.9, 0.92, 0.96), o.get("win_light", 380.0), size=wy1 - wy0,
          size_y=wz1, rot=(0, 90, 0))
    # fireplace on the right wall, a gilt mirror over it
    stone = mat("evf_mantel", (0.7, 0.68, 0.62), tex="evf_stone.png", tile=0.6, rough=0.6)
    slab("mantel", x1 - 0.3, x1, 1.0, 2.4, 1.1, 1.18, stone)
    slab("hearth_l", x1 - 0.25, x1, 1.0, 1.2, 0, 1.1, stone)
    slab("hearth_r", x1 - 0.25, x1, 2.2, 2.4, 0, 1.1, stone)
    slab("firebox", x1 - 0.05, x1, 1.2, 2.2, 0, 1.0, mat("evf_soot", (0.03, 0.03, 0.03), rough=1.0))
    quad("mirror", 0.9, 0.7, (x1 - 0.02, 1.7, 1.75), mat("evf_mirror_dim", (0.35, 0.36, 0.36), rough=0.15, metal=0.9), rot=(90, 0, -90))
    # the staff map on the back wall, pins in it
    mx, mz = o.get("map", (0.45, 1.85))
    quad("staff_map", 1.7, 1.25, (mx, y1 - 0.02, mz), mat("evf_wallmap_m", tex="evf_wallmap.png", uv_fixed=True, rough=0.85), rot=(90, 0, 0))
    pin_r = mat("evf_pin_red", (0.5, 0.06, 0.05), rough=0.4)
    pin_b = mat("evf_pin_black", (0.05, 0.05, 0.05), rough=0.4)
    for k in range(16):
        ball("map_pin", 0.012, (mx + random.uniform(-0.7, 0.6), y1 - 0.035, mz + random.uniform(-0.45, 0.5)), pin_r if k % 3 else pin_b, subdiv=1)
    # the table: maps, signal forms, the key and sounder, the telephone, a candle in a bottle
    tx0, tx1, ty0, ty1, top = -0.75, 1.35, 0.35, 1.45, o.get("top", 0.78)
    oak = mat("evf_oak", (0.45, 0.32, 0.2), tex="timber.png", tile=0.7, rough=0.5, spec=0.5)
    slab("hq_table", tx0, tx1, ty0, ty1, top - 0.05, top, oak)
    for xx in (tx0 + 0.08, tx1 - 0.08):
        for yy in (ty0 + 0.08, ty1 - 0.08):
            slab("hq_leg", xx - 0.04, xx + 0.04, yy - 0.04, yy + 0.04, 0, top - 0.05, oak)
    quad("table_map", 0.9, 0.68, (0.0, 1.0, top + 0.002), mat("evf_wallmap_m", tex="evf_wallmap.png", uv_fixed=True, rough=0.85), rot=(0, 0, 8))
    sig = mat("evf_paper_sig", tex="evf_paper_signal.png", uv_fixed=True, rough=0.9)
    ords = mat("evf_paper_ord", tex="evf_paper_orders.png", uv_fixed=True, rough=0.9)
    for k in range(6):
        quad("table_paper", 0.21, 0.28, (random.uniform(tx0 + 0.2, tx1 - 0.2), random.uniform(ty0 + 0.15, ty1 - 0.2), top + 0.004 + k * 0.001),
             sig if k % 2 else ords, rot=(0, 0, random.uniform(-40, 40)))
    presses = [tuple(p) for p in o.get("presses", [])]
    kx, ky = o.get("key", (0.55, 0.62))
    telegraph_key("morse_key", kx, ky, top, presses, yaw=o.get("key_yaw", 20), s=o.get("key_s", 1.0))
    # the sounder and the inker beside it, a ribbon of tape running off the table onto the floor
    brass = mat("evf_brass", (0.55, 0.42, 0.2), rough=0.35, metal=0.8)
    box("sounder_base", (0.14, 0.1, 0.02), (kx + 0.25, ky + 0.12, top + 0.01), mat("evf_key_base", (0.3, 0.2, 0.12), tex="timber.png", tile=0.4, rough=0.5))
    for d_ in (-0.04, 0.04):
        cyl("sounder_coil", 0.018, 0.05, (kx + 0.25 + d_, ky + 0.12, top + 0.045), mat("evf_coil", (0.25, 0.12, 0.06), rough=0.5), seg=8)
    box("inker", (0.22, 0.12, 0.12), (kx + 0.5, ky + 0.25, top + 0.06), mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5))
    tape_m = mat("evf_tape_m", tex="evf_tape.png", uv_fixed=True, rough=0.9)
    tape_m.use_backface_culling = False
    pts = [Vector((kx + 0.62, ky + 0.25, top + 0.04)), Vector((tx1 + 0.02, ky + 0.2, top - 0.01)), Vector((tx1 + 0.1, ky + 0.1, 0.4)),
           Vector((tx1 + 0.2, ky - 0.1, 0.01)), Vector((tx1 + 0.5, ky - 0.4, 0.01)), Vector((tx1 + 0.4, ky - 0.8, 0.012))]
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        d = (b - a)
        mid = (a + b) / 2
        seg = quad(f"tape_seg{k}", 0.02, d.length, mid, tape_m, rot=(0, 0, 0))
        seg.rotation_mode = "QUATERNION"
        seg.rotation_quaternion = d.to_track_quat("Y", "Z")
    rings = [tuple(r_) for r_ in o.get("rings", [])]
    px, py = o.get("phone", (-0.35, 0.75))
    field_telephone("field_phone", px, py, top, rings, yaw=-15)
    cbx, cby = o.get("candle", (0.1, 1.05))
    W1.candle("hq_candle_l", (cbx, cby, top + 0.17), energy=o.get("candle_e", 12.0), seed=33, flicker=0.95)
    cyl("candle_bottle", 0.035, 0.2, (cbx, cby, top + 0.1), mat("w1_bottle", (0.3, 0.35, 0.3), rough=0.1, spec=0.8, alpha=0.6), seg=8)
    cyl("inkwell", 0.025, 0.035, (-0.05, 0.6, top + 0.018), mat("evf_ink", (0.05, 0.05, 0.08), rough=0.15, spec=0.8), seg=8)
    W1.helmet(1.2, 0.6, top + 0.06, tilt=180)
    # chairs: one pulled out, one knocked over, a greatcoat over the back of the first
    chair("hq_chair", 1.55, 0.25, yaw=215)
    chair("hq_chair_down", -1.15, 0.0, yaw=60, tip=88)
    # papers across the floor, the ones by the window lifting in the draught
    for k in range(14):
        px_, py_ = random.uniform(-2.4, 1.8), random.uniform(-1.6, 2.6)
        pq = quad("floor_paper", 0.21, 0.28, (px_, py_, 0.004 + k * 0.0005), sig if k % 2 else ords, rot=(0, 0, random.uniform(0, 360)))
        if px_ < -1.2 and k % 2 == 0:
            ph = random.uniform(0, 6.28)
            pq.rotation_mode = "XYZ"
            base_rot = pq.rotation_euler.copy()
            for f in range(1, n + 1):
                pq.rotation_euler = (base_rot.x + math.radians(10 * max(0, math.sin(f * 0.11 + ph))), base_rot.y, base_rot.z)
                pq.location = (px_ + 0.002 * f * math.sin(ph), py_, 0.004 + 0.03 * max(0, math.sin(f * 0.11 + ph)))
                pq.keyframe_insert("rotation_euler", frame=f)
                pq.keyframe_insert("location", frame=f)
    light("hq_fill", "POINT", (0.6, -1.4, 2.0), (0.95, 0.93, 0.9), o.get("fill", 70.0), size=1.0, shadow=False)
    W1.extra_lights(o.get("lights", []))
    volume_box("hq_dust", (x0, x1, y0, y1, 0.0, h), o.get("haze", 0.01), color=(0.95, 0.93, 0.9), anis=0.5, noise_scale=0.9, drift=(0.3, 0.1, 0.05))

    def post(spec, bp, mats, mouth, frames, cam):
        dress_people(spec)

    return {"floor": 0.0, "post": post}

def coffin(name, x, y, z, yaw=0.0, length=1.9, w=0.56, h=0.36):
    """A plain deal coffin: the tapered six-sided outline, a lid, rope handles."""
    wood = mat("evf_coffin_m", tex="evf_coffin.png", tile=0.8, rough=0.85)
    hw, sh, ft = w / 2, length * 0.22, length / 2
    outline = [(-hw * 0.62, -ft), (hw * 0.62, -ft), (hw, -ft + length * 0.72), (hw * 0.78, ft), (-hw * 0.78, ft), (-hw, -ft + length * 0.72)]
    verts = [(px, py, 0.0) for px, py in outline] + [(px, py, h) for px, py in outline]
    faces = [(5, 4, 3, 2, 1, 0), (6, 7, 8, 9, 10, 11)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]
    ob = mesh_from(name, verts, faces, wood, uvs=[(v[0] + 0.5, v[1] * 0.5 + v[2]) for v in verts])
    ob.location = (x, y, z)
    ob.rotation_euler = (0, 0, math.radians(yaw))
    return ob


def wooden_cross(name, x, y, mound=True, lean=0.0, h=1.05, yaw=0.0, dark=False):
    # dark: rain-soaked wood (and wet earth on the mound) that reads as a silhouette against the mist
    wood = mat("evf_cross_wet", (0.3, 0.27, 0.24), tex="evf_cross.png", tile=0.5, rough=0.5, spec=0.5) if dark else \
        mat("evf_cross_m", tex="evf_cross.png", tile=0.5, rough=0.85)
    before = set(bpy.data.objects)
    box(f"{name}_v", (0.07, 0.04, h), (0, 0, h / 2 - 0.15), wood)
    box(f"{name}_h", (0.42, 0.04, 0.07), (0, 0, h * 0.7), wood)
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (x, y, 0.0)
    piv.rotation_euler = (math.radians(lean), 0, math.radians(yaw))
    if mound:
        em_ = mat("evf_grave_earth_wet", (0.14, 0.11, 0.085), tex="mud.png", tile=0.8, rough=0.4, spec=0.6) if dark else \
            mat("evf_grave_earth", (0.3, 0.25, 0.19), tex="mud.png", tile=0.8, rough=0.9)
        ball(f"{name}_mound", 1.0, (x, y + 1.0, 0.0), em_, subdiv=2, scale=(0.45, 0.95, 0.16))
    return piv


def shovel_between(name, M_top, M_low, frames, length=1.05, blade=(0.2, 0.27), wood_col=None, steel_col=None):
    """A spade held in two hands: the shaft runs from the top hand (D-grip) through the lower hand on to the blade.
    Returns a per-frame list of blade-tip positions (for the earth thrown off it). wood_col / steel_col: a dark wet
    ash handle and a dark iron blade instead of the defaults."""
    wood = mat("evf_shaft_dark", tuple(wood_col), rough=0.55, spec=0.4) if wood_col else mat("evf_shaft", (0.45, 0.33, 0.2), rough=0.6)
    steel = mat("evf_spade_iron", tuple(steel_col), rough=0.5, metal=0.6) if steel_col else mat("evf_spade", (0.22, 0.22, 0.22), rough=0.45, metal=0.7)
    root = _empty(name)
    shaft = tube(f"{name}_shaft", (0, 0, 0), (0, 0, length), 0.016, wood, seg=6)
    shaft.parent = root
    box(f"{name}_grip", (0.12, 0.025, 0.025), (0, 0, -0.03), wood).parent = root
    b = box(f"{name}_blade", (blade[0], 0.012, blade[1]), (0, 0, length + blade[1] / 2), steel)
    b.parent = root
    root.rotation_mode = "QUATERNION"
    tips = []
    for f in range(1, frames + 1):
        a, c = M_top[f - 1].translation, M_low[f - 1].translation
        u = (c - a)
        u = u.normalized() if u.length > 1e-4 else Vector((0, 0, -1))
        root.location = a - u * 0.06
        root.rotation_quaternion = u.to_track_quat("Z", "Y")
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)
        tips.append(a - u * 0.06 + u * (length + blade[1]))
    return tips


def thrown_earth(name, tips, toss_frames, land, frames, n=6, seed=3):
    """Clods of wet earth flung off the spade at each toss, arcing over onto the spoil heap."""
    earth = mat("evf_clod", (0.2, 0.16, 0.12), rough=1.0)
    r = random.Random(seed)
    for t, f0 in enumerate(toss_frames):
        for k in range(n):
            c = ball(f"{name}{t}_{k}", r.uniform(0.025, 0.05), (0, 0, -50), earth, subdiv=1, scale=(1.2, 1.0, 0.8))
            p0 = tips[min(len(tips) - 1, f0 - 1)]
            p1 = Vector(land) + Vector((r.uniform(-0.3, 0.3), r.uniform(-0.4, 0.4), 0))
            dur = r.randint(9, 14)
            for f in range(1, frames + 1):
                u = (f - f0) / dur
                if 0 <= u <= 1:
                    p = p0.lerp(p1, u) + Vector((0, 0, 0.5 * 4 * u * (1 - u)))
                    s = 1.0
                elif u > 1:
                    p, s = p1, 1.0
                else:
                    p, s = Vector((0, 0, -50)), 0.0
                c.location = p
                c.scale = (s * 1.2, s, s * 0.8)
                c.keyframe_insert("location", frame=f)
                c.keyframe_insert("scale", frame=f)


# ------------------------------------------------------------------ 8. field of graves
def set_ev_graves(o):
    """A new cemetery in the rain: rows of fresh wooden crosses on their mounds running back into the mist, poplars on
    the skyline, a stack of plain coffins under a dripping tarpaulin, an open grave with a soldier digging in it, the
    spoil heap growing beside him. post: the spade in his hands, the earth thrown off it."""
    random.seed(o.get("seed", 28))
    n = _frames()
    world((0.7, 0.72, 0.74), o.get("ambient", 0.8))
    # o["wet"] (polish pass): dark rain-soaked earth with a sheen, dark crosses and planks that read against the mist
    wet = o.get("wet", False)
    mud = mat("evf_field_mud_wet", (0.15, 0.125, 0.1), tex="mud.png", tile=1.4, rough=0.3, spec=0.7) if wet else \
        mat("evf_field_mud", (0.36, 0.31, 0.25), tex="mud.png", tile=1.4, rough=0.55, spec=0.5)
    gx, gy, gw, gl, gd = o.get("pit", (0.4, 2.0, 1.0, 2.1, 1.15))
    px0, px1, py0, py1 = gx - gw / 2, gx + gw / 2, gy - gl / 2, gy + gl / 2
    # the ground with the grave cut out of it (wet: wider and deeper, so the camera's raised view meets the mist on
    # the skyline and not the field's far corner against the bright sky)
    gxw, gyn = (90, 44) if wet else (20, 40)
    slab("ground_s", -gxw, gxw, -8, py0, -0.3, 0.0, mud)
    slab("ground_n", -gxw, gxw, py1, gyn, -0.3, 0.0, mud)
    slab("ground_w", -gxw, px0, py0, py1, -0.3, 0.0, mud)
    slab("ground_e", px1, gxw, py0, py1, -0.3, 0.0, mud)
    pit_m = mat("evf_pit_earth_wet", (0.11, 0.09, 0.07), tex="mud.png", tile=0.7, rough=0.45, spec=0.6) if wet else \
        mat("evf_pit_earth", (0.26, 0.21, 0.16), tex="mud.png", tile=0.7, rough=0.8)
    slab("pit_floor", px0, px1, py0, py1, -gd - 0.05, -gd, pit_m)
    slab("pit_w", px0 - 0.05, px0, py0, py1, -gd, 0.0, pit_m)
    slab("pit_e", px1, px1 + 0.05, py0, py1, -gd, 0.0, pit_m)
    slab("pit_s", px0, px1, py0 - 0.05, py0, -gd, 0.0, pit_m)
    slab("pit_n", px0, px1, py1, py1 + 0.05, -gd, 0.0, pit_m)
    # shoring planks across the pit ends, the spoil heap on the east side
    planks = mat("evf_shoring_wet", (0.2, 0.16, 0.12), tex="planks.png", tile=0.6, rough=0.5, spec=0.5) if wet else \
        mat("evf_shoring", (0.4, 0.32, 0.22), tex="planks.png", tile=0.6, rough=0.9)
    for yy in (py0 - 0.15, py1 + 0.15):
        box("shoring", (gw + 0.6, 0.25, 0.04), (gx, yy, 0.02), planks)
    heap_m = mat("evf_heap_wet", (0.16, 0.13, 0.1), tex="mud.png", tile=0.8, rough=0.8, spec=0.3) if wet else \
        mat("evf_grave_earth", (0.3, 0.25, 0.19), tex="mud.png", tile=0.8, rough=0.9)
    hx_, hs_ = o.get("heap", (0.75, (0.6, 1.2, 0.45)))
    heap = ball("spoil_heap", 1.0, (px1 + hx_, gy, 0.0), heap_m, subdiv=3 if wet else 2, scale=tuple(hs_))
    if wet:
        # a lumpy heap of thrown spoil, not a smooth mound
        tx_ = bpy.data.textures.new("evf_heap_lumps", "CLOUDS")
        tx_.noise_scale = 0.3
        dm_ = heap.modifiers.new("lumps", "DISPLACE")
        dm_.texture = tx_
        dm_.strength = 0.2
        dm_.mid_level = 0.5
    # rows of crosses back into the mist
    rows = o.get("rows", 6)
    for r_ in range(rows):
        for c in range(-6, 7):
            x = c * 1.15 + (0.25 if r_ % 2 else 0.0)
            y = 4.2 + r_ * 2.3
            if abs(x - gx) < 0.8 and r_ == 0:
                continue
            wooden_cross("cross", x + random.uniform(-0.08, 0.08), y, lean=random.uniform(-4, 4), yaw=random.uniform(-3, 3), dark=wet)
    # the stack of coffins under a tarpaulin, a handcart beside it
    cx, cy = o.get("coffins", (-1.7, 2.3))
    for k, (dx, dz, yaw) in enumerate(((0.0, 0.0, 90), (0.0, 0.37, 92), (0.05, 0.74, 88), (0.62, 0.0, 90), (0.6, 0.37, 91))):
        coffin(f"coffin{k}", cx + dz * 0.0, cy + dx, dz, yaw=yaw)
    tarp = mat("evf_tarp", (0.2, 0.2, 0.18), tex="canvas.png", tile=0.8, rough=0.4, spec=0.6)
    box("tarp", (2.2, 1.5, 0.03), (cx, cy + 0.3, 1.18), tarp, rot=(0, 6, 0))
    for d_ in ((-1.0, -0.4), (1.0, -0.4), (-1.0, 1.0), (1.0, 1.0)):
        cyl("tarp_pole", 0.03, 1.2, (cx + d_[0], cy + 0.3 + d_[1] * 0.75, 0.6), planks, seg=6)
    # the skyline: poplars along a road, a grey sky
    quad("poplars", 60.0, 9.0, (0.0, 34.0, 3.2), mat("evf_poplars_m", tex="evf_poplars.png", uv_fixed=True, tex_alpha=True, clip=True, rough=1.0),
         rot=(90, 0, 0))
    quad("rain_sky", 240.0 if wet else 120.0, 50.0, (0.0, 45.0, 16.0), emissive(f"evf_rain_sky_{o.get('sky_e', 1.0)}", (0.8, 0.81, 0.82), o.get("sky_e", 1.0)),
         rot=(90, 0, 0))
    light("grave_sun", "SUN", (0, 0, 10), (0.9, 0.9, 0.92), o.get("sun", 1.3), rot=(-50, 0, -30))
    light("grave_fill", "AREA", (0.0, -3.0, 3.0), (0.9, 0.9, 0.9), o.get("fill", 180.0), size=5.0, rot=(55, 0, 0))
    W1.extra_lights(o.get("lights", []))
    if o.get("rain", True):
        W1.rain(area=tuple(o.get("rain_area", (-5.0, 5.0, 0.4, 9.0))), z=4.5, count=o.get("rain_n", 2600), speed=7.5, frames=n)
        rs = o.get("rain_style")
        st_ = bpy.data.objects.get("rain_streak")
        if rs and st_ is not None:
            # mid-grey streaks: lighter than the wet earth, darker than the sky, so they show against both
            st_.data.materials.clear()
            st_.data.materials.append(mat("evf_rain_grey", tuple(rs.get("col", (0.42, 0.43, 0.45))), rough=0.3, alpha=rs.get("alpha", 0.75)))
            # stood upright (the length down z, slanting a little with the wind) and not turned by the particles
            sl_ = math.tan(math.radians(rs.get("slant", 8.0)))
            for v_ in st_.data.vertices:
                x_, y_, z_ = v_.co
                zz_ = x_ * rs.get("len", 2.0)
                v_.co = (z_ * rs.get("thick", 2.0) + zz_ * sl_, y_ * rs.get("thick", 2.0), zz_)
            em_ = bpy.data.objects.get("rain_emitter")
            if em_ is not None and em_.particle_systems:
                em_.particle_systems[0].settings.use_rotations = False
    mx_ = gxw if wet else 20
    volume_box("grave_mist", (-mx_, mx_, -3, 40, -1.2, 6.0), o.get("mist", 0.03), color=(0.88, 0.89, 0.9), anis=0.2, noise_scale=0.35,
               drift=(0.5, 0.0, 0.0))
    if o.get("far_mist"):
        # a thicker bank behind the first rows: the field goes pale toward the skyline and the crosses stand dark
        # against it, row after row fading into it
        fy_, fd_ = o["far_mist"]
        volume_box("grave_far_mist", (-mx_, mx_, fy_, 60, -1.2, 8.0), fd_, color=(0.9, 0.9, 0.91), anis=0.2, noise_scale=0.2,
                   drift=(0.4, 0.0, 0.0))

    def post(spec, bp, mats, mouth, frames, cam):
        dress_people(spec)
        tips = shovel_between("spade", mats["RightHand"], mats["LeftHand"], frames, **(o.get("spade") or {}))
        thrown_earth("clod", tips, o.get("tosses", []), (px1 + 0.7, gy, 0.35), frames)

    return {"floor": 0.0, "post": post}

# ------------------------------------------------------------------ 9. inoculation at a camp aid post
def bell_tent(name, x, y, r=1.9, h=3.0, wall=0.35, m=None, door=True):
    """A bell tent: a low wall and a cone of canvas on a centre pole, the door flap tied back."""
    m = m or mat("evf_tent_canvas", (0.9, 0.87, 0.78), tex="canvas.png", tile=1.0, rough=1.0)
    cyl(f"{name}_wall", r, wall, (x, y, wall / 2), m, seg=14, caps=False)
    cyl(f"{name}_cone", r, h - wall, (x, y, wall + (h - wall) / 2), m, seg=14, r2=0.06)
    cyl(f"{name}_pole", 0.03, 0.3, (x, y, h + 0.12), mat("w1_pole", (0.36, 0.25, 0.14), rough=0.7), seg=6)
    if door:
        quad(f"{name}_door", 0.55, 1.1, (x, y - r - 0.005, 0.55), mat("evf_tent_door", (0.06, 0.05, 0.04), rough=1.0), rot=(90, 0, 0))


def marquee(name, x0, x1, y0, y1, eave=2.1, ridge=3.0, m=None, back_wall=True, left_wall=True):
    """A hospital marquee: pitched canvas roof (ridge along x), scalloped valance, poles, back and left walls."""
    m = m or mat("evf_marquee", (0.78, 0.74, 0.64), tex="canvas.png", tile=1.2, rough=1.0)
    m.use_backface_culling = False
    yc = (y0 + y1) / 2
    half = (y1 - y0) / 2
    slope = math.degrees(math.atan2(ridge - eave, half))
    ln = math.hypot(half, ridge - eave)
    for s in (-1, 1):
        quad(f"{name}_roof", x1 - x0 + 0.3, ln, ((x0 + x1) / 2, yc + s * half / 2, (eave + ridge) / 2), m, rot=(-s * slope, 0, 0))
    quad(f"{name}_valance", x1 - x0 + 0.3, 0.28, ((x0 + x1) / 2, y0 - 0.02, eave - 0.12), m, rot=(90, 0, 0))
    pole = mat("w1_pole", (0.36, 0.25, 0.14), rough=0.7)
    xx = x0
    while xx <= x1 + 1e-3:
        cyl(f"{name}_pole_f", 0.035, eave, (xx, y0, eave / 2), pole, seg=6)
        cyl(f"{name}_pole_b", 0.035, eave, (xx, y1, eave / 2), pole, seg=6)
        xx += (x1 - x0) / max(1, round((x1 - x0) / 2.2))
    cyl(f"{name}_pole_r0", 0.045, ridge, (x0 + 0.05, yc, ridge / 2), pole, seg=6)
    cyl(f"{name}_pole_r1", 0.045, ridge, (x1 - 0.05, yc, ridge / 2), pole, seg=6)
    if back_wall:
        quad(f"{name}_back", x1 - x0, eave, ((x0 + x1) / 2, y1, eave / 2), m, rot=(90, 0, 0))
    if left_wall:
        quad(f"{name}_left", y1 - y0, eave, (x0, yc, eave / 2), m, rot=(90, 0, 90))
        mesh_from(f"{name}_gable", [(x0, y0, eave), (x0, y1, eave), (x0, yc, ridge)], [(0, 1, 2)], m)
    # guy ropes out to pegs
    rope = mat("evf_rope", (0.6, 0.55, 0.45), rough=1.0)
    xx = x0
    while xx <= x1 + 1e-3:
        tube(f"{name}_guy", (xx, y1, eave), (xx, y1 + 1.2, 0.0), 0.006, rope, seg=4)
        xx += (x1 - x0) / max(1, round((x1 - x0) / 2.2))


def enamel_tray(name, x, y, top, w=0.36, d=0.24, n_vials=8, yaw=0.0, seed=9):
    """A white enamel tray with a blue rim, a row of corked serum vials in a wooden rack, cotton wool, a kidney dish."""
    rr = random.Random(seed)
    en = mat("evf_enamel", (0.9, 0.9, 0.87), rough=0.25, spec=0.6)
    rim = mat("evf_enamel_rim", (0.12, 0.16, 0.3), rough=0.3)
    glass = mat("evf_vial_glass", (0.85, 0.88, 0.86), rough=0.1, spec=0.8, alpha=0.55)
    serum = mat("evf_serum", (0.86, 0.66, 0.3), emit=(0.5, 0.36, 0.14), emit_strength=0.25, rough=0.3)
    cork = mat("evf_cork", (0.5, 0.36, 0.22), rough=0.9)
    before = set(bpy.data.objects)
    box(f"{name}_base", (w, d, 0.008), (0, 0, 0.004), en)
    for s in (-1, 1):
        box(f"{name}_lip_x", (w, 0.012, 0.03), (0, s * d / 2, 0.015), en)
        box(f"{name}_rim_x", (w + 0.004, 0.016, 0.006), (0, s * d / 2, 0.031), rim)
        box(f"{name}_lip_y", (0.012, d, 0.03), (s * w / 2, 0, 0.015), en)
        box(f"{name}_rim_y", (0.016, d + 0.004, 0.006), (s * w / 2, 0, 0.031), rim)
    box(f"{name}_rack", (w * 0.8, 0.05, 0.03), (0, d * 0.22, 0.023), mat("evf_rack", (0.5, 0.36, 0.22), tex="timber.png", tile=0.3, rough=0.7))
    for k in range(n_vials):
        vx = -w * 0.36 + k * (w * 0.72 / max(1, n_vials - 1))
        hh = 0.075
        cyl(f"{name}_vial", 0.011, hh, (vx, d * 0.22, 0.008 + hh / 2), glass, seg=8)
        fill_ = rr.uniform(0.45, 0.8)
        cyl(f"{name}_serum", 0.009, hh * fill_, (vx, d * 0.22, 0.01 + hh * fill_ / 2), serum, seg=8)
        cyl(f"{name}_cork", 0.008, 0.016, (vx, d * 0.22, 0.008 + hh + 0.006), cork, seg=6)
    ball(f"{name}_cotton", 0.035, (w * 0.28, -d * 0.18, 0.03), mat("evf_cotton", (0.95, 0.95, 0.93), rough=1.0), subdiv=1, scale=(1.3, 1.0, 0.6))
    # two vials lying used in the tray
    for k in range(2):
        cyl(f"{name}_used", 0.011, 0.075, (-w * 0.2 + k * 0.06, -d * 0.2, 0.019), glass, seg=8, rot=(0, 90, rr.uniform(-20, 20)))
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (x, y, top)
    piv.rotation_euler = (0, 0, math.radians(yaw))
    return piv


def syringe(name, M, frames, aim, plunge=(60, 86), grip=0.075, s=1.0):
    """A big glass syringe held in a hand: grip point on the hand bone (wrist + `grip` along the hand), pointing along
    the keyed world direction `aim` ([[frame, [x, y, z]], ...]); the plunger is pushed home between the plunge frames.
    The needle tip is 0.17*s ahead of the grip point (the spec puts the reach target on that line)."""
    root = _empty(name)
    glass = mat("evf_syr_glass", (0.9, 0.93, 0.94), rough=0.08, spec=0.9, alpha=0.5)
    steel = mat("evf_steel", (0.7, 0.7, 0.72), rough=0.25, metal=0.9)
    serum = mat("evf_serum", (0.86, 0.66, 0.3), emit=(0.5, 0.36, 0.14), emit_strength=0.25, rough=0.3)
    cyl(f"{name}_barrel", 0.019 * s, 0.16 * s, (0, 0, 0.03 * s), glass, seg=10)
    cyl(f"{name}_nozzle", 0.019 * s, 0.025 * s, (0, 0, 0.1225 * s), steel, seg=10, r2=0.004 * s)
    cyl(f"{name}_needle", 0.0018 * s, 0.045 * s, (0, 0, 0.1575 * s), steel, seg=4)
    box(f"{name}_flange", (0.07 * s, 0.016 * s, 0.007 * s), (0, 0, -0.05 * s), steel)
    liq = cyl(f"{name}_serum", 0.015 * s, 0.14 * s, (0, 0, 0.0), serum, seg=8)
    liq_piv = _empty(f"{name}_liq_piv", (0, 0, 0.105 * s))       # the serum column shrinks toward the nozzle
    liq.location = (0, 0, -0.07 * s)
    liq.parent = liq_piv
    plunger = _empty(f"{name}_plunger", (0, 0, 0))
    rod = cyl(f"{name}_rod", 0.004 * s, 0.14 * s, (0, 0, -0.1 * s), steel, seg=6)
    ring = cyl(f"{name}_thumb", 0.016 * s, 0.006 * s, (0, 0, -0.17 * s), steel, seg=10)
    head = cyl(f"{name}_head", 0.016 * s, 0.01 * s, (0, 0, -0.035 * s), mat("evf_rubber", (0.12, 0.1, 0.09), rough=0.8), seg=10)
    for ob in (rod, ring, head):
        ob.parent = plunger
    for ob in bpy.data.objects:
        if ob.name.startswith(f"{name}_") and ob.parent is None:
            ob.parent = root
    p0, p1 = plunge
    for f in range(1, frames + 1):
        u = min(1.0, max(0.0, (f - p0) / max(1, p1 - p0)))
        k = 1.0 - 0.85 * u
        liq_piv.scale = (1, 1, k)
        liq_piv.keyframe_insert("scale", frame=f)
        plunger.location = (0, 0, 0.14 * s * (1.0 - k))
        plunger.keyframe_insert("location", frame=f)
    root.rotation_mode = "QUATERNION"
    for f in range(1, frames + 1):
        m = M[f - 1]
        r3 = m.to_3x3().normalized()
        d = Vector(keyed(aim, f, [0, 0, 1])).normalized()
        root.location = m.translation + r3 @ Vector((0, grip, 0))
        root.rotation_quaternion = d.to_track_quat("Z", "Y")
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_quaternion", frame=f)
    return root


def bare_arm(who, side="Right", skin=(0.55, 0.4, 0.31), roll=(0.3, 0.27, 0.19), thresh=0.5):
    """Shirt sleeve rolled up to the shoulder: the faces of the arm weighted to the upper arm and forearm get a skin
    material (the arm keeps its own shape and skinning), and a rolled khaki band sits round the top of the arm."""
    arm, meshes = _char_parts(who)
    if arm is None:
        return []
    sk = mat("evf_skin_arm", skin, rough=0.7, spec=0.2)
    groups = (f"{side}Arm", f"{side}ForeArm")
    for m in meshes:
        gis = {m.vertex_groups.find(g) for g in groups} - {-1}
        if not gis:
            continue
        me = m.data
        w = [sum(g.weight for g in v.groups if g.group in gis) for v in me.vertices]
        me.materials.append(sk)
        slot = len(me.materials) - 1
        for poly in me.polygons:
            if sum(w[k] for k in poly.vertices) / len(poly.vertices) > thresh:
                poly.material_index = slot
    # the rolled sleeve: a short khaki band round the upper arm near the shoulder, parented to the arm bone
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    b, c = arm.data.bones.get(groups[0]), arm.data.bones.get(groups[1])
    out = []
    if b is not None and c is not None:
        a = arm.matrix_world @ b.head_local
        e = arm.matrix_world @ c.head_local
        u = (e - a).normalized()
        L = (e - a).length
        rs = []
        for m in meshes:
            gi = m.vertex_groups.find(groups[0])
            if gi < 0:
                continue
            for v in m.data.vertices:
                for g in v.groups:
                    if g.group == gi and g.weight > 0.7:
                        p = m.matrix_world @ v.co
                        t = (p - a).dot(u)
                        if 0.15 * L < t < 0.35 * L:
                            rs.append((p - a - u * t).length)
                        break
        rs.sort()
        r = rs[len(rs) // 2] if rs else 0.04
        band = cyl(f"roll_{who}", r * 1.25, 0.06, (0, 0, 0), mat("evf_sleeve_roll", roll, rough=0.95), seg=10)
        band.rotation_mode = "QUATERNION"
        band.rotation_quaternion = u.to_track_quat("Z", "Y")
        band.location = a + u * (L * 0.2)
        bpy.context.view_layer.update()
        mb = arm.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))
        wm = band.matrix_world.copy()
        band.parent = arm
        band.parent_type = "BONE"
        band.parent_bone = groups[0]
        band.matrix_parent_inverse = mb.inverted()
        band.matrix_world = wm
        out.append(band)
        if DEBUG:
            print("DBG bare_arm", who, "r", round(r, 3), "L", round(L, 3), "n", len(rs))
    arm.data.pose_position = "POSE"
    bpy.context.view_layer.update()
    return out


def jab_contact(syr, who, o, frames):
    """The needle really goes into the seated man's arm: over the contact window ("contact": [in, hold0, hold1, out]
    frames) the syringe swings from the hand's own aim onto the deltoid of `who` (40% down his bared upper arm, on its
    outside, followed per frame), its tip just in the skin. Outside the window the hand's aim is left alone."""
    arm, _m = _char_parts(who)
    if arm is None:
        return
    side = o.get("bare_side", "Right")
    c0, h0, h1, c1 = o.get("contact", (40, 52, 92, 104))
    s = o.get("syr_s", 1.25)
    tip = 0.18 * s - o.get("needle_in", 0.012)
    sc = bpy.context.scene
    for f in range(1, frames + 1):
        if f <= c0 or f >= c1:
            continue
        w = (f - c0) / max(1, h0 - c0) if f < h0 else ((c1 - f) / max(1, c1 - h1) if f > h1 else 1.0)
        w = w * w * (3 - 2 * w)
        sc.frame_set(f)
        a_ = arm.matrix_world @ arm.pose.bones[f"{side}Arm"].head
        b_ = arm.matrix_world @ arm.pose.bones[f"{side}ForeArm"].head
        c_ = arm.matrix_world @ arm.pose.bones["Spine02"].head
        p_ = a_.lerp(b_, o.get("arm_t", 0.4))
        out = p_ - c_
        out.z = 0.0
        tgt = p_ + out.normalized() * o.get("arm_r", 0.05)
        loc0 = Vector(syr.animation_data.action and [fc.evaluate(f) for fc in _TL._fcurves(syr.animation_data.action)
                                                      if fc.data_path == "location"] or syr.location)
        d = (tgt - loc0)
        if d.length < 1e-4:
            continue
        d.normalize()
        loc1 = tgt - d * tip
        syr.location = loc0.lerp(loc1, w)
        q0 = Quaternion([fc.evaluate(f) for fc in _TL._fcurves(syr.animation_data.action) if fc.data_path == "rotation_quaternion"])
        syr.rotation_quaternion = q0.slerp(d.to_track_quat("Z", "Y"), w)
        syr.keyframe_insert("location", frame=f)
        syr.keyframe_insert("rotation_quaternion", frame=f)
    sc.frame_set(1)


def set_ev_inoculation(o):
    """Inoculation at a camp aid post on a fine late-summer morning: a hospital marquee with its walls rolled up, a
    trestle table with a white cloth, an enamel tray of serum vials, the INOCULATION sign, a queue of men in
    shirtsleeves waiting in the sun, bell tents across the field and poplars on the skyline. post: the big glass
    syringe in the orderly's hand, the seated man's bared arm."""
    random.seed(o.get("seed", 29))
    n = _frames()
    world((0.66, 0.7, 0.76), o.get("ambient", 1.25))
    grass = mat("evf_grass", (0.64, 0.64, 0.46), tex="mud.png", tile=1.6, rough=0.95)
    slab("field", -30, 30, -10, 60, -0.1, 0.0, grass)
    path = mat("evf_path", (0.56, 0.5, 0.4), tex="mud.png", tile=0.9, rough=0.9)
    quad("trodden", 2.2, 9.0, (1.3, 5.2, 0.004), path, rot=(0, 0, 18))
    # the marquee behind the table (walls rolled up at the front), a second one beyond
    mx0, mx1, my0, my1 = o.get("marquee", (-4.2, 0.6, 2.7, 6.2))
    marquee("marquee", mx0, mx1, my0, my1, eave=2.15, ridge=3.1)
    for k, (bx, by) in enumerate(o.get("bell_tents", [(4.0, 9.5), (7.2, 12.0), (2.6, 14.0), (-3.0, 13.5), (10.5, 16.0), (-7.5, 11.0)])):
        bell_tent(f"bell{k}", bx, by)
    # the table: white cloth, the enamel tray of vials, a bowl, iodine, the register
    tx0, tx1, ty0, ty1, top = o.get("table", (-1.95, -0.7, 2.05, 2.6, 0.78))
    trestle_table("inoc_table", tx0, tx1, ty0, ty1, top)
    cloth = mat("evf_tablecloth", (0.88, 0.87, 0.82), rough=0.9)
    slab("cloth", tx0 - 0.03, tx1 + 0.03, ty0 - 0.03, ty1 + 0.03, top, top + 0.006, cloth)
    slab("cloth_front", tx0 - 0.03, tx1 + 0.03, ty0 - 0.035, ty0 - 0.03, top - 0.22, top + 0.006, cloth)
    trx, tr_y = o.get("tray", (-1.05, 2.3))
    enamel_tray("tray", trx, tr_y, top + 0.006, yaw=o.get("tray_yaw", -6))
    cyl("bowl", 0.09, 0.05, (-1.5, 2.32, top + 0.03), mat("evf_enamel", (0.9, 0.9, 0.87), rough=0.25, spec=0.6), seg=12, r2=0.11)
    cyl("iodine", 0.025, 0.1, (-1.3, 2.47, top + 0.056), mat("evf_iodine", (0.18, 0.09, 0.04), rough=0.2, spec=0.7), seg=8)
    cyl("spirit_bottle", 0.03, 0.14, (-1.78, 2.45, top + 0.076), mat("evf_vial_glass", (0.85, 0.88, 0.86), rough=0.1, spec=0.8, alpha=0.55), seg=8)
    open_book("register", -1.6, 2.2, top + 0.006, "evf_ledger_trial.png", yaw=180, w=0.2, h=0.15)
    # the sign: hung from the marquee's valance over the table (or on two posts with "sign_posts")
    sx, sy, syaw = o.get("sign", (-0.95, my0 - 0.05, 0))
    sw, sz = o.get("sign_w", 1.3), o.get("sign_z", 2.26)
    piv = _empty("inoc_sign_piv")
    parts = [quad("inoc_sign", sw, sw * 0.375, (0, 0, sz), mat("evf_sign_inoc_m", tex="evf_sign_inoculation.png", uv_fixed=True, rough=0.8),
                  rot=(90, 0, 0))]
    if o.get("sign_posts"):
        for s_ in (-1, 1):
            parts.append(box("inoc_sign_post", (0.06, 0.06, sz + 0.2), (s_ * sw * 0.42, 0.04, (sz + 0.2) / 2), mat("w1_pole", (0.36, 0.25, 0.14), rough=0.7)))
    _group(parts, piv)
    piv.location = (sx, sy, 0)
    piv.rotation_euler = (0, 0, math.radians(syaw))
    # the seated man's stool
    stx, sty = o.get("stool", (0.16, 1.62))
    sh = o.get("stool_h", 0.47)
    wood = mat("evf_chair", (0.3, 0.2, 0.12), tex="timber.png", tile=0.5, rough=0.6)
    cyl("stool_top", 0.17, 0.04, (stx, sty, sh - 0.02), wood, seg=12)
    for k in range(3):
        a = math.radians(90 + k * 120)
        box("stool_leg", (0.035, 0.035, sh), (stx + 0.11 * math.cos(a), sty + 0.11 * math.sin(a), sh / 2 - 0.02), wood)
    # camp dressing: crates of stores, a water cart barrel, a bucket, tins
    W1.crate(-2.6, 2.4, 0.0, 10)
    W1.crate(-2.6, 2.4, 0.3, -6)
    W1.crate(-3.3, 3.4, 0.0, 80)
    W1.water_butt(-2.75, 1.5, r=0.28, h=0.8)
    pail = mat("evf_pail", (0.2, 0.2, 0.19), rough=0.7, metal=0.3)
    soften(cyl("bucket", 0.13, 0.26, (-0.5, 2.62, 0.13), pail, seg=14, r2=0.11), w=0.01)
    tube("bucket_bail", (-0.63, 2.62, 0.26), (-0.5, 2.62, 0.4), 0.004, pail, seg=4)
    tube("bucket_bail2", (-0.37, 2.62, 0.26), (-0.5, 2.62, 0.4), 0.004, pail, seg=4)
    DR.ration_tins(-2.6, 2.4, 0.6, n=3, seed=4)
    DR.water_bottle(-1.78, 2.55, top + 0.095)
    # skyline and sky
    quad("poplars", 70.0, 10.0, (0.0, 38.0, 3.6), mat("evf_poplars_sun", (0.75, 0.78, 0.72), tex="evf_poplars.png", uv_fixed=True, tex_alpha=True,
                                                        clip=True, rough=1.0), rot=(90, 0, 0))
    quad("summer_sky", 140.0, 60.0, (0.0, 50.0, 22.0), mat("evf_sky_summer_m", tex="evf_sky_summer.png", uv_fixed=True, tex_emit=True,
                                                             emit_strength=o.get("sky_e", 0.8), rough=1.0), rot=(90, 0, 0))
    light("sun", "SUN", (0, 0, 10), (1.0, 0.95, 0.85), o.get("sun", 4.4), rot=(52, 0, 38))
    light("fill", "AREA", (0.0, -2.5, 2.5), (0.9, 0.92, 0.96), o.get("fill", 120.0), size=4.0, rot=(60, 0, 0), shadow=False)
    # daylight bounced in under the marquee roof
    light("marquee_bounce", "AREA", ((mx0 + mx1) / 2, (my0 + my1) / 2, 1.9), (1.0, 0.96, 0.88), o.get("bounce", 160.0), size=mx1 - mx0,
          size_y=my1 - my0, rot=(0, 0, 0), shadow=False)
    W1.extra_lights(o.get("lights", []))
    volume_box("summer_haze", (-30, 30, -2, 60, 0.0, 8.0), o.get("haze", 0.006), color=(0.95, 0.94, 0.9), anis=0.4, noise_scale=0.3,
               drift=(0.2, 0.0, 0.0))

    def post(spec, bp, mats, mouth, frames, cam):
        dress_people(spec)
        for who in o.get("bare", ["extra0"]):
            bare_arm(who, side=o.get("bare_side", "Right"))
        syr = syringe("syringe", mats["RightHand"], frames, o.get("aim", [[1, [0.1, 0, 1]]]), plunge=tuple(o.get("plunge", (60, 86))),
                      s=o.get("syr_s", 1.25))
        jab_contact(syr, "extra0", o, frames)
        if DEBUG:
            arm, _ = _char_parts("extra0")
            sc = bpy.context.scene
            for f in (1, 40, 60):
                sc.frame_set(f)
                for b in ("RightShoulder", "RightArm", "RightForeArm", "Head"):
                    pb = arm.pose.bones.get(b)
                    if pb:
                        print("DBG x0", f, b, tuple(round(v, 3) for v in (arm.matrix_world @ pb.head)))
            for f in (1, 40, 60):
                print("DBG main", f, "RightHand", tuple(round(v, 3) for v in bp["RightHand"][f - 1]))

    return {"floor": 0.0, "post": post}


# ------------------------------------------------------------------ 10. the last trench at dawn
def gramophone(name, x, y, z, frames, full_until, stop_at, yaw=0.0, rpm=78.0, horn_dir=(-0.3, -0.55, 0.78)):
    """A wind-up gramophone: oak cabinet, the record turning (full speed until `full_until`, then slowing to a stop at
    `stop_at`), the tone arm on the record, a big flared horn."""
    oak = mat("evf_gram_oak", (0.42, 0.26, 0.14), tex="timber.png", tile=0.4, rough=0.45, spec=0.5)
    brass = mat("evf_brass_key", (0.8, 0.62, 0.3), rough=0.3, metal=0.8)
    black = mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    before = set(bpy.data.objects)
    box(f"{name}_cab", (0.32, 0.32, 0.15), (0, 0, 0.075), oak)
    box(f"{name}_crank", (0.012, 0.012, 0.08), (0.17, 0.0, 0.08), black, rot=(0, 90, 0))
    ball(f"{name}_crank_knob", 0.012, (0.21, 0.0, 0.11), black, subdiv=1)
    tt = _empty(f"{name}_tt", (0, 0, 0.155))
    disc = cyl(f"{name}_record", 0.13, 0.006, (0, 0, 0.155), mat("evf_record_m", tex="evf_record.png", uv_fixed=True, rough=0.25, spec=0.6), seg=20)
    # map the record texture onto the top cap: planar UVs from x, y
    me = disc.data
    uv = me.uv_layers.active or me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co.x / 0.26 + 0.5, co.y / 0.26 + 0.5)
    disc.parent = tt
    disc.matrix_parent_inverse = Matrix.Translation((0, 0, 0.155)).inverted()
    # tone arm from the back corner onto the record, the horn rising from behind
    tube(f"{name}_arm", (0.12, 0.12, 0.17), (0.04, -0.06, 0.168), 0.008, brass, seg=6)
    cyl(f"{name}_sound_box", 0.025, 0.02, (0.04, -0.06, 0.172), brass, seg=10)
    tube(f"{name}_neck", (0.12, 0.12, 0.17), (0.1, 0.16, 0.3), 0.014, brass, seg=8)
    horn = cyl(f"{name}_horn", 0.02, 0.46, (0, 0, 0), brass, seg=16, r2=0.25, caps=False)
    horn.data.materials.clear()
    horn.data.materials.append(mat("evf_horn", (0.62, 0.42, 0.2), rough=0.35, metal=0.7))
    hd = Vector(horn_dir).normalized()
    horn.rotation_mode = "QUATERNION"
    horn.rotation_quaternion = hd.to_track_quat("Z", "Y")
    horn.location = Vector((0.1, 0.16, 0.3)) + hd * 0.23
    inner = cyl(f"{name}_horn_in", 0.018, 0.44, (0, 0, 0), mat("evf_horn_in", (0.08, 0.06, 0.04), rough=0.8), seg=16, r2=0.24, caps=False)
    inner.rotation_mode = "QUATERNION"
    inner.rotation_quaternion = hd.to_track_quat("Z", "Y")
    inner.location = Vector((0.1, 0.16, 0.3)) + hd * 0.23
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (x, y, z)
    piv.rotation_euler = (0, 0, math.radians(yaw))
    w0 = rpm / 60.0 * math.tau / 30.0          # radians per render frame at full speed
    ang = 0.0
    for f in range(1, frames + 1):
        if f > full_until:
            u = min(1.0, (f - full_until) / max(1, stop_at - full_until))
            w = w0 * (1.0 - u) ** 1.4
        else:
            w = w0
        ang += w
        tt.rotation_euler = (0, 0, -ang)
        tt.keyframe_insert("rotation_euler", frame=f)
    _interp(tt, "LINEAR")
    return piv


def set_ev_lasttrench(o):
    """The last trench at dawn, months after the war: nobody left in it. A gramophone on the fire step playing to no one
    and winding down, letters and envelopes trodden into the mud of the duckboards, a helmet, rifles left leaning, a
    greatcoat on a nail, mist lying low, the dawn sky over the parapet. A rat runs along the boards to the letters."""
    n = _frames()
    opts = dict({"time": "dusk", "sky_tex": "evf_sky_dawn.png", "sky_e": 1.15, "length": 6.5, "mist": {"h": 0.9, "d": 0.04, "c": [0.86, 0.8, 0.74]},
                 "sign": None, "seed": 31}, **o.get("trench", {}))
    anchors = W1.set_trench(opts)
    half = anchors.get("half", 0.9)
    gx, gy = o.get("gram", (half - 0.24, 2.2))
    W1.crate(gx, gy, 0.48, 4, w=0.5, d=0.36, h=0.26)
    gramophone("gramophone", gx, gy, 0.74, n, o.get("full_until", 68), o.get("stop_at", 176), yaw=o.get("gram_yaw", 0))
    # letters and envelopes in the mud along the duckboards, a photograph, the helmet and a mess tin
    env = mat("evf_envelope_m", tex="evf_envelope.png", uv_fixed=True, rough=0.9)
    let = mat("evf_letter_m", tex="evf_letter.png", uv_fixed=True, rough=0.9)
    for k, (lx, ly, rz, kind) in enumerate(o.get("letters", [(-0.12, 0.9, 20, 1), (0.18, 1.25, -35, 0), (-0.3, 1.6, 70, 0), (0.05, 2.05, 5, 1),
                                                              (0.22, 2.7, -60, 0), (-0.2, 3.3, 30, 1), (0.1, 3.9, -10, 0)])):
        w_, h_, m_ = (0.2, 0.27, let) if kind else (0.21, 0.14, env)
        quad(f"letter{k}", w_, h_, (lx, ly, 0.056 + 0.001 * k), m_, rot=(random.uniform(-3, 3), random.uniform(-3, 3), rz))
    W1.helmet(-half + 0.35, 2.6, 0.05, tilt=25, yaw=40)
    DR.mess_tin(0.3, 0.5, 0.05, yaw=30)
    coat = mat("evf_coat", (0.2, 0.18, 0.11), rough=1.0)
    box("greatcoat", (0.07, 0.45, 0.95), (-half + 0.05, 1.6, 1.13), coat)
    box("greatcoat_collar", (0.09, 0.3, 0.1), (-half + 0.06, 1.6, 1.58), coat)
    W1.rifle(half - 0.05, 3.4, lean=10, yaw=180)
    W1.rifle(half - 0.08, 3.65, lean=14, yaw=170)
    # low dawn light raking along the trench from the far end, a cool fill from the sky
    light("dawn_rake", "SPOT", (0.2, opts["length"] + 2.0, 3.2), (1.0, 0.78, 0.55), o.get("rake", 900.0), size=0.6, spot=50,
          rot=(-62, 0, 0))
    light("dawn_fill", "AREA", (0.0, 1.5, 3.0), (0.8, 0.84, 0.95), o.get("fill", 90.0), size=2.0, size_y=8.0, shadow=False)
    return anchors


# ------------------------------------------------------------------ 11. the first death: a farmhouse aid post at night
def drawn_blanket(name, foot_x, cy, top, keys, width=0.8, thick=0.3, frames=None):
    """The grey blanket over a man on a cot (head toward -X): a soft slab from the foot end; its head-end edge is keyed
    ([[frame, x_edge], ...]) so it can be drawn up over his face. Side drapes hang down to the cot rails."""
    frames = frames or _frames()
    bl = mat("w1_blanket", tex="blanket_army.png", tile=0.9)
    piv = _empty(f"{name}_piv", (foot_x, cy, top))
    body = box(f"{name}_body", (1.0, width, thick), (foot_x - 0.5, cy, top + thick / 2 - 0.02), bl, world_uv=False)
    bev = body.modifiers.new("soft", "BEVEL")
    bev.width = min(0.1, thick * 0.45)
    bev.segments = 4
    drapes = [box(f"{name}_drape", (1.0, 0.02, 0.24), (foot_x - 0.5, cy + s * (width / 2 + 0.01), top - 0.06), bl, world_uv=False) for s in (-1, 1)]
    for ob in [body] + drapes:
        ob.parent = piv
        ob.matrix_parent_inverse = Matrix.Translation((foot_x, cy, top)).inverted()
    for f in range(1, frames + 1):
        L = max(0.2, foot_x - keyed(keys, f))
        piv.scale = (L, 1.0, 1.0)
        piv.keyframe_insert("scale", frame=f)
    if DEBUG:
        print("DBG blanket", [tuple(round(v, 2) for v in ob.matrix_world.translation) for ob in [body] + drapes], body.dimensions[:])
    return piv


def _world_verts(objs, frames_at):
    """World-space vertices (numpy Nx3) of the evaluated (posed, deformed) meshes, over the given frames."""
    import numpy as np
    sc = bpy.context.scene
    out = []
    for f in frames_at:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for ob in objs:
            if ob is None or ob.type != "MESH":
                continue
            oe = ob.evaluated_get(dg)
            me = oe.to_mesh()
            co = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            M = np.array(oe.matrix_world, np.float32)
            out.append(co @ M[:3, :3].T + M[:3, 3])
            oe.to_mesh_clear()
    sc.frame_set(1)
    return np.concatenate(out) if out else np.zeros((0, 3), np.float32)


def drape_blanket(name, objs, foot, head, top, width=0.72, edges=None, frames=None, sample=(1,), over=0.03, hang=0.24,
                  nu=40, nv=20, extra_len=0.12, m=None, max_h=0.3):
    """A grey army blanket laid over whoever lies on a cot, following the body underneath (a height field taken from the
    posed meshes `objs` at the `sample` frames, softened like cloth), hanging down over the cot's side rails. `foot` and
    `head` are world (x, y) points on the bed's long axis. The blanket runs from just past the foot to its top edge:
    `edges` = [[frame, u], ...] with u the edge's distance from `foot` along the axis (keyed: a blanket drawn up over
    a face, done with shape keys that fold the cloth beyond the edge into its hem)."""
    import numpy as np
    frames = frames or _frames()
    m = m or mat("w1_blanket", tex="blanket_army.png", tile=0.9)
    F, Hd = Vector((foot[0], foot[1], 0)), Vector((head[0], head[1], 0))
    ax = (Hd - F)
    ax.z = 0
    L_ = ax.length
    ax.normalize()
    side = Vector((-ax.y, ax.x, 0))
    u0, u1 = -extra_len, L_ + 0.1
    half = width / 2 + hang
    pts = _world_verts(objs, sample)
    du, dv = (u1 - u0) / nu, 2 * half / nv
    hf = np.full((nu + 1, nv + 1), top, np.float32)
    if len(pts):
        rel = pts[:, :2] - np.array([F.x, F.y], np.float32)
        pu = rel @ np.array([ax.x, ax.y], np.float32)
        pv = rel @ np.array([side.x, side.y], np.float32)
        iu = np.round((pu - u0) / du).astype(int)
        iv = np.round((pv + half) / dv).astype(int)
        ok = (iu >= 0) & (iu <= nu) & (iv >= 0) & (iv <= nv) & (pts[:, 2] > top - 0.05)
        np.maximum.at(hf, (iu[ok], iv[ok]), pts[ok, 2])
    # dilate (cloth bridges the gaps between limbs) then blur
    hf = np.minimum(hf, top + max_h)
    raw = hf.copy()
    p = np.pad(hf, 1, mode="edge")
    hf = np.maximum.reduce([p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
    for _ in range(3):
        p = np.pad(hf, 1, mode="edge")
        hf = (p[1:-1, 1:-1] * 2 + p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 6.0
    hf = np.maximum(hf, raw) + over

    def surf(i, j):
        u = u0 + i * du
        v = -half + j * dv
        z = float(hf[i, j])
        out = abs(v) - width / 2
        if out > 0:     # over the rail and down the side, in a soft curve
            z = top + over * 0.6 - hang * (out / hang) ** 1.3
            z = min(z, float(hf[i, min(nv, max(0, int(round((np.sign(v) * width / 2 + half) / dv))))]))
        return u, v, z

    base = [[surf(i, j) for j in range(nv + 1)] for i in range(nu + 1)]

    def world_of(u, v, z):
        p = F + ax * u + side * v
        return (p.x, p.y, z)

    def shape_for(e):
        vs = []
        ie = (e - u0) / du
        for i in range(nu + 1):
            for j in range(nv + 1):
                u, v, z = base[i][j]
                if u > e:   # folded back into a hem lying along the edge
                    i0 = int(min(nu, max(0, math.floor(ie))))
                    _, _, ze = base[i0][j]
                    u, z = e - min(0.04, (u - e) * 0.15), ze + 0.012 + min(0.02, (u - e) * 0.05)
                vs.append(world_of(u, v, z))
        return vs

    es = [k[1] for k in (edges or [[1, L_ + 0.1]])]
    lev = sorted(set(round(e, 4) for e in es))
    verts = shape_for(lev[0])
    faces = [(i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j) for i in range(nu) for j in range(nv)]
    uvs = [(base[i][j][0] / 0.9 * 0.9, base[i][j][1]) for i in range(nu + 1) for j in range(nv + 1)]
    ob = mesh_from(name, verts, faces, m, smooth=True, uvs=uvs)
    ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.012
    m.use_backface_culling = False
    if len(lev) > 1:
        ob.shape_key_add(name="basis")
        keys = []
        for e in lev[1:]:
            kb = ob.shape_key_add(name=f"edge_{e}")
            for k, co in enumerate(shape_for(e)):
                kb.data[k].co = co
            keys.append(kb)
        # piecewise: the edge goes from lev[0] through each level in turn
        for f in range(1, frames + 1):
            e = keyed(edges, f)
            for n_, kb in enumerate(keys):
                a, b = lev[n_], lev[n_ + 1]
                kb.value = min(1.0, max(0.0, (e - a) / max(1e-6, b - a)))
                kb.keyframe_insert("value", frame=f)
        # sequential shape keys must be relative to the previous one, so each adds its own step
        for n_, kb in enumerate(keys):
            kb.relative_key = ob.data.shape_keys.key_blocks[n_]
    return ob


def _hair_reshape(m, zs, cut, top, top_k=0.75, band_h=0.06):
    """Pull the generated helmet's vertices (rest pose, above `cut`) in onto a skull-sized dome: width and depth taken
    from the head just under the cut, the crown `top_k` of the helmet's height above it. Only ever pulls inward."""
    me = m.data
    mw = m.matrix_world
    inv = mw.inverted()
    band = [mw @ me.vertices[k].co for k, z in zs.items() if cut - band_h < z <= cut]
    if len(band) < 8:
        return 0
    cx = sum(p.x for p in band) / len(band)
    cy = sum(p.y for p in band) / len(band)
    dx = sorted(abs(p.x - cx) for p in band)
    dy = sorted(abs(p.y - cy) for p in band)
    rx = max(0.04, dx[int(len(dx) * 0.85)] * 1.04)
    ry = max(0.04, dy[int(len(dy) * 0.85)] * 1.04)
    cz = cut - 0.01
    rz = max(0.035, (top - cut) * top_k)
    kb = list(me.shape_keys.key_blocks) if me.shape_keys else []
    moved = 0
    for k, z in zs.items():
        if z <= cut:
            continue
        p = mw @ me.vertices[k].co
        d = p - Vector((cx, cy, cz))
        nq = Vector((d.x / rx, d.y / ry, max(0.0, d.z) / rz)).length
        if nq <= 1.0:
            continue
        co = inv @ Vector((cx + d.x / nq, cy + d.y / nq, cz + max(0.0, d.z) / nq))
        me.vertices[k].co = co
        for b_ in kb:
            b_.data[k].co = co
        moved += 1
    me.update()
    if DEBUG:
        print("DBG hair_reshape", m.name, "moved", moved, "r", round(rx, 3), round(ry, 3), round(rz, 3), "cut", round(cut, 3), "top", round(top, 3))
    return moved


def helmet_to_hair(who, color=(0.1, 0.07, 0.045), frac=0.42, wmin=0.5, reshape=False, top_k=0.75):
    """Repaint the top of the head mesh (where the generated steel helmet is) as cropped dark hair: faces weighted to
    Head whose rest-pose height is in the top `frac` of the head."""
    arm, meshes = _char_parts(who)
    if arm is None or arm.get("ev_bare"):
        return
    arm["ev_bare"] = 1
    hm = mat("evf_hair_crop", color, rough=0.9, spec=0.1)
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    for m in meshes:
        gis = {m.vertex_groups.find(g) for g in ("Head", "head_end", "headfront")} - {-1}
        if not gis:
            continue
        me = m.data
        mw = m.matrix_world
        zs = {}
        for v in me.vertices:
            if sum(g.weight for g in v.groups if g.group in gis) > wmin:
                zs[v.index] = (mw @ v.co).z
        if not zs:
            continue
        top, bot = max(zs.values()), min(zs.values())
        cut = top - (top - bot) * frac
        if reshape:
            _hair_reshape(m, zs, cut, top, top_k)
        me.materials.append(hm)
        slot = len(me.materials) - 1
        cnt = 0
        for poly in me.polygons:
            if all(k in zs and zs[k] > cut for k in poly.vertices):
                poly.material_index = slot
                cnt += 1
        if DEBUG:
            print("DBG hair", m.name, "verts", len(zs), "polys", cnt, "of", len(me.polygons), "mats", [x.name if x else None for x in me.materials],
                  "groups", [g.name for g in m.vertex_groups][:60], "top", round(top, 3), "bot", round(bot, 3), "mods", [md.type for md in m.modifiers])
    arm.data.pose_position = "POSE"
    bpy.context.view_layer.update()


def take_off_cap(spec, mats, frames, f_off, hand="RightHand"):
    """At frame `f_off` the soft cap leaves the head: the head-parented cap is hidden and a copy rides the hand from
    there (offset taken at f_off, so the hand must be at the cap then)."""
    cap = bpy.data.objects.get("cap_patient")
    if cap is None:
        return None
    sc = bpy.context.scene
    sc.frame_set(f_off)
    bpy.context.view_layer.update()
    rel = mats[hand][f_off - 1].inverted() @ cap.matrix_world
    held = cap.copy()
    held.data = cap.data
    held.parent = None
    held.modifiers.clear()
    held.modifiers.new("solid", "SOLIDIFY").thickness = 0.008
    sc.collection.objects.link(held)
    held.rotation_mode = "QUATERNION"
    # under the cap: the generated steel helmet's faces are repainted as cropped hair (hidden by the cap until f_off)
    sc.frame_set(1)
    helmet_to_hair("patient")
    hair = None
    for f in range(0, frames + 2):
        cap.hide_render = f >= f_off
        cap.keyframe_insert("hide_render", frame=f)
        held.hide_render = f < f_off
        held.keyframe_insert("hide_render", frame=f)
        if hair is not None:
            hair.hide_render = f < f_off
            hair.keyframe_insert("hide_render", frame=f)
    for f in range(1, frames + 1):
        w = mats[hand][max(f, f_off) - 1] @ rel
        loc, rot, _s = w.decompose()
        held.location = loc
        held.rotation_quaternion = rot
        held.keyframe_insert("location", frame=f)
        held.keyframe_insert("rotation_quaternion", frame=f)
    sc.frame_set(1)
    return held


def set_ev_farmhouse(o):
    """A farmhouse kitchen taken over as a regimental aid post, at night: rough stone walls and a low beamed ceiling, the
    fire burnt down to embers in the big hearth, a lantern on the scrubbed table among the bottles and bandages, the
    family's calendar and crucifix still on the wall, a dresser of plates, shutters closed on the dark. One cot in the
    middle of the flags. post: the blanket the orderly draws up over the dead man's face, the cap he takes off."""
    random.seed(o.get("seed", 32))
    n = _frames()
    world((0.2, 0.22, 0.3), o.get("ambient", 0.35))
    x0, x1, y0, y1, h = -2.8, 2.8, -2.4, 3.4, 2.7
    stone = mat("evf_stone_m", tex="evf_stone.png", tile=1.6, rough=0.85)
    plaster = mat("evf_limewash", (0.72, 0.68, 0.6), tex="evf_stone.png", tile=2.4, rough=0.95)
    slab("floor", x0, x1, y0, y1, -0.05, 0.0, mat("evf_church_floor", (0.6, 0.57, 0.52), tex="evf_flags.png", tile=1.4, rough=0.7))
    slab("ceiling", x0, x1, y0, y1, h, h + 0.05, plaster)
    beam = mat("evf_roof_timber", (0.22, 0.16, 0.11), tex="timber.png", tile=0.9, rough=0.8)
    for xx in (-1.8, -0.6, 0.6, 1.8):
        slab("beam", xx - 0.1, xx + 0.1, y0, y1, h - 0.2, h, beam)
    slab("back", x0, x1, y1, y1 + 0.3, 0, h, plaster)
    slab("left", x0 - 0.3, x0, y0, y1, 0, h, stone)
    # the right wall with a shuttered window
    wy0, wy1, wz0, wz1 = 0.4, 1.3, 1.0, 2.0
    slab("right_a", x1, x1 + 0.3, y0, wy0, 0, h, stone)
    slab("right_b", x1, x1 + 0.3, wy1, y1, 0, h, stone)
    slab("right_c", x1, x1 + 0.3, wy0, wy1, 0, wz0, stone)
    slab("right_d", x1, x1 + 0.3, wy0, wy1, wz1, h, stone)
    quad("night_glass", wy1 - wy0, wz1 - wz0, (x1 + 0.2, (wy0 + wy1) / 2, (wz0 + wz1) / 2), emissive("evf_night_win", (0.32, 0.38, 0.55), 0.35),
         rot=(90, 0, -90))
    shutter = mat("evf_shutter", (0.3, 0.33, 0.3), tex="planks.png", tile=0.5, rough=0.8)
    box("shutter_l", (0.04, (wy1 - wy0) / 2, wz1 - wz0), (x1 - 0.12, wy0 + 0.05, (wz0 + wz1) / 2), shutter, rot=(0, 0, 70))
    light("moon_in", "SPOT", (x1 + 0.6, (wy0 + wy1) / 2, wz1 + 0.3), (0.55, 0.65, 0.95), o.get("moon", 120.0), size=0.3, spot=40,
          rot=(0, -60, 0))
    # the hearth on the back wall: stone surround, embers, a pot on the crane, the mantel shelf
    hx = o.get("hearth_x", -2.0)
    slab("hearth_l", hx - 0.9, hx - 0.65, y1 - 0.5, y1, 0, 1.5, stone)
    slab("hearth_r", hx + 0.65, hx + 0.9, y1 - 0.5, y1, 0, 1.5, stone)
    slab("hearth_lintel", hx - 0.9, hx + 0.9, y1 - 0.55, y1, 1.35, 1.6, mat("evf_lintel", (0.32, 0.22, 0.14), tex="timber.png", tile=0.7, rough=0.8))
    slab("hearth_back", hx - 0.65, hx + 0.65, y1 - 0.05, y1, 0, 1.35, mat("evf_soot", (0.03, 0.03, 0.03), rough=1.0))
    slab("mantel", hx - 1.0, hx + 1.0, y1 - 0.62, y1, 1.6, 1.66, mat("evf_lintel", (0.32, 0.22, 0.14), tex="timber.png", tile=0.7, rough=0.8))
    ember = mat("evf_embers", (0.3, 0.08, 0.02), emit=(1.0, 0.32, 0.08), emit_strength=o.get("ember_e", 2.0), rough=1.0)
    for k in range(9):
        ball("ember", random.uniform(0.04, 0.08), (hx + random.uniform(-0.35, 0.35), y1 - 0.25 + random.uniform(-0.12, 0.12), 0.04), ember, subdiv=1,
             scale=(1.4, 1.0, 0.5))
    fire_l = light("embers", "POINT", (hx, y1 - 0.35, 0.25), (1.0, 0.42, 0.14), o.get("ember_light", 35.0), size=0.3)
    FLICKER.append((fire_l, ember, o.get("ember_light", 35.0) * _TL.LIGHT_SCALE, "lamp", 0.35, 7))
    iron = mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    cyl("pot", 0.16, 0.2, (hx + 0.1, y1 - 0.25, 0.55), iron, seg=10, r2=0.13)
    tube("pot_chain", (hx + 0.1, y1 - 0.25, 0.65), (hx + 0.1, y1 - 0.25, 1.3), 0.008, iron, seg=4)
    for k, cxp in enumerate((-0.7, 0.7)):
        cyl("candlestick", 0.03, 0.22, (hx + cxp, y1 - 0.3, 1.77), mat("evf_brass", (0.55, 0.42, 0.2), rough=0.35, metal=0.8), seg=8)
    # the family's things: calendar and crucifix on the wall, a dresser with plates, a coat on a peg
    quad("calendar", 0.3, 0.4, (0.55, y1 - 0.01, 1.65), mat("evf2_calendar_m", tex="evf2_calendar.png", uv_fixed=True, rough=0.9), rot=(90, 0, 0))
    wood = mat("evf_chair", (0.3, 0.2, 0.12), tex="timber.png", tile=0.5, rough=0.6)
    crx = o.get("crucifix_x", -0.3)
    box("crucifix_v", (0.05, 0.03, 0.4), (crx, y1 - 0.02, 2.05), wood)
    box("crucifix_h", (0.24, 0.03, 0.05), (crx, y1 - 0.02, 2.14), wood)
    dx0 = o.get("dresser_x", 1.6)
    slab("dresser_base", dx0 - 0.6, dx0 + 0.6, y1 - 0.45, y1, 0, 0.9, wood)
    slab("dresser_back", dx0 - 0.6, dx0 + 0.6, y1 - 0.06, y1, 0.9, 1.9, wood)
    plate = mat("evf_plate_dim", (0.5, 0.48, 0.44), rough=0.4, spec=0.4)
    for sz in (1.2, 1.55):
        slab("dresser_shelf", dx0 - 0.6, dx0 + 0.6, y1 - 0.2, y1 - 0.06, sz - 0.02, sz, wood)
        for k in range(5):
            cyl("plate", 0.1, 0.012, (dx0 - 0.44 + k * 0.22, y1 - 0.1, sz + 0.1), plate, seg=12, rot=(80, 0, 0))
    # the scrubbed table with the lantern, bottles, a bowl and bandages; two chairs
    tx0, tx1, ty0, ty1, top = o.get("table", (-2.55, -1.45, -0.2, 1.3, 0.78))
    slab("table_top", tx0, tx1, ty0, ty1, top - 0.05, top, mat("evf_scrubbed", (0.62, 0.52, 0.38), tex="planks.png", tile=0.7, rough=0.8))
    for xx in (tx0 + 0.07, tx1 - 0.07):
        for yy in (ty0 + 0.07, ty1 - 0.07):
            slab("table_leg", xx - 0.04, xx + 0.04, yy - 0.04, yy + 0.04, 0, top - 0.05, wood)
    lx, ly = o.get("lantern", (-1.75, 0.95))
    W1.lantern("table_lantern", (lx, ly, top + 0.1), energy=o.get("lantern_e", 55.0), seed=33)
    # a second lantern hung from the beam over the cot
    hlx, hly, hlz = o.get("hang_lantern", (-0.45, 0.45, 1.9))
    W1.lantern("hung_lantern", (hlx, hly, hlz), energy=o.get("hang_e", 220.0), seed=34, hang=h - 0.2 - hlz - 0.11)
    for k in range(4):
        cyl("med_bottle", 0.03, 0.14, (tx0 + 0.2 + k * 0.1, ty0 + 0.25, top + 0.07), mat("evf_iodine", (0.18, 0.09, 0.04), rough=0.2, spec=0.7), seg=8)
    cyl("bowl", 0.11, 0.06, (-2.1, 0.45, top + 0.03), mat("evf_enamel", (0.9, 0.9, 0.87), rough=0.25, spec=0.6), seg=12, r2=0.13)
    for k in range(3):
        cyl("bandage", 0.03, 0.06, (-2.35 + k * 0.08, 0.1, top + 0.03), mat("evf_cotton", (0.95, 0.95, 0.93), rough=1.0), seg=8, rot=(90, 0, 0))
    chair("farm_chair", -1.3, 1.7, yaw=200)
    chair("farm_chair2", -2.0, -0.6, yaw=10)
    # the cot in the middle of the room (head toward -X), the dead man's boots under it, a stretcher against the wall
    cx, cy = o.get("cot", (0.0, 1.0))
    camp_bed("farm_cot", cx, cy, yaw=90, blanket=False)
    soften(box("pillow", (0.25, 0.5, 0.08), (cx - 0.82, cy, 0.46), mat("evf_pillow", (0.6, 0.58, 0.53), rough=1.0)), w=0.035, seg=3)
    leather = mat("evf_boot", (0.12, 0.08, 0.05), rough=0.6)
    for k in range(2):
        soften(box("boot", (0.28, 0.1, 0.12), (cx + 0.5 + k * 0.05, cy - 0.5 - k * 0.13, 0.06), leather, rot=(0, 0, 10 + k * 20)), w=0.03)
    if o.get("stretcher", True):
        W1.stretcher(2.3, -1.0, 0.03, yaw=0, legs=False)
    W1.extra_lights(o.get("lights", []))
    volume_box("kitchen_smoke", (x0, x1, y0, y1, 0.0, h), o.get("haze", 0.012), color=(0.9, 0.85, 0.78), anis=0.4, noise_scale=0.8,
               drift=(0.1, 0.05, 0.05))

    def post(spec, bp, mats, mouth, frames, cam):
        dress_people(spec)
        # the blanket follows the dead man's shape (the old soft slab read as a box, and his hand came up through it)
        _a0, dead = _char_parts("extra0")
        foot_x = cx + 0.95
        draw = [[k[0], foot_x - k[1]] for k in o.get("draw", [[1, cx - 0.35]])]
        drape_blanket("shroud", dead, (foot_x, cy), (cx - 0.95, cy), 0.42, width=0.7, edges=draw, frames=frames, hang=0.2)
        if DEBUG:
            arm, _ = _char_parts("extra0")
            bpy.context.scene.frame_set(1)
            for b in ("Head", "Hips", "Spine02", "LeftHand", "RightHand", "LeftFoot"):
                pb = arm.pose.bones.get(b)
                if pb:
                    print("DBG x0", b, tuple(round(v, 3) for v in (arm.matrix_world @ pb.head)))
        if o.get("cap_off"):
            take_off_cap(spec, mats, frames, o["cap_off"])

    return {"floor": 0.0, "post": post}


# ------------------------------------------------------------------ 12. last port: a lighthouse lamp room in fog
def steamer(name, path, frames, scale=1.0, lights_keys=None, z=0.0):
    """A small coastal steamer far out in the fog: a dark hull, bridge and funnel, a white masthead light, a red side
    light and a row of lit portholes; it moves along `path` ([[frame, [x, y]], ...]) heading toward its lights' side,
    and its lights grow as it comes in (lights_keys: [[frame, strength]])."""
    hull = mat("evf_steamer_hull", (0.05, 0.05, 0.05), rough=0.8)
    root = _empty(name)
    parts = [box(f"{name}_hull", (9.0, 1.6, 1.2), (0, 0, 0.6), hull),
             box(f"{name}_bridge", (2.2, 1.2, 1.4), (-0.8, 0, 1.9), hull),
             cyl(f"{name}_funnel", 0.35, 1.8, (0.8, 0, 2.6), hull, seg=8),
             box(f"{name}_mast", (0.12, 0.12, 4.0), (-3.2, 0, 3.0), hull)]
    white = mat(f"{name}_white", (1, 0.95, 0.85), emit=(1.0, 0.92, 0.75), emit_strength=0.0)
    red = mat(f"{name}_red", (1, 0.3, 0.2), emit=(1.0, 0.25, 0.15), emit_strength=0.0)
    port = mat(f"{name}_port", (1, 0.85, 0.6), emit=(1.0, 0.75, 0.45), emit_strength=0.0)
    parts.append(ball(f"{name}_mast_light", 0.18, (-3.2, -0.85, 5.0), white, subdiv=1))
    parts.append(ball(f"{name}_side_light", 0.16, (-1.0, -0.85, 2.3), red, subdiv=1))
    for k in range(7):
        parts.append(ball(f"{name}_port{k}", 0.09, (-3.6 + k * 1.1, -0.82, 0.85), port, subdiv=1))
    for p in parts:
        p.parent = root
    lo = light(f"{name}_glow", "POINT", (-3.2, -1.4, 5.0), (1.0, 0.9, 0.75), 0.0, size=0.5, shadow=False)
    lo.parent = root
    root.scale = (scale, scale, scale)
    lights_keys = lights_keys or [[1, 1.0]]
    for f in range(1, frames + 1):
        p = keyed(path, f, path[0][1])
        p2 = keyed(path, min(frames, f + 5), path[-1][1])
        root.location = (p[0], p[1], z)
        d = Vector((p2[0] - p[0], p2[1] - p[1], 0.0))
        if d.length > 1e-5:
            root.rotation_euler = (0, 0, math.atan2(d.y, d.x))
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        k = keyed(lights_keys, f, 1.0)
        for m_, base in ((white, 90.0), (red, 60.0), (port, 25.0)):
            _TL._sock(m_.node_tree.nodes.get("Principled BSDF"), "Emission Strength").default_value = base * k
            _TL._sock(m_.node_tree.nodes.get("Principled BSDF"), "Emission Strength").keyframe_insert("default_value", frame=f)
        lo.data.energy = 15000.0 * k * _TL.LIGHT_SCALE
        lo.data.keyframe_insert("energy", frame=f)
    return root


def frustum(name, cx, cy, z0, z1, r0, r1, m, seg=16, u_rep=2.0, off=0.0):
    """An open truncated cone (radius r0 at z0, r1 at z1) with UVs running round it (u) and up it (v)."""
    verts, uvs = [], []
    for j, (z, r) in enumerate(((z0, r0), (z1, r1))):
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg + off
            verts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
            uvs.append((i / seg * u_rep, float(j)))
    faces = [(i, i + 1, seg + 2 + i, seg + 1 + i) for i in range(seg)]
    return mesh_from(name, verts, faces, m, smooth=True, uvs=uvs)


def fresnel_lens(name, lx, ly, brass, o):
    """A Fresnel lens as glass panels: an octagonal drum of bullseye panels (concentric prism rings round a central
    lens, a glint on each ring's edge) between domes of prism rings above and below, in a brass frame; the lamp glows
    through the half-clear glass. Returns the parts (the caller parents them to the turning pivot)."""
    e = o.get("lens_e", 0.7)
    panel = mat("evf_fresnel_panel", tex="evf_fresnel.png", uv_fixed=True, tex_alpha=True, tex_emit=True, emit_strength=e, rough=0.05, spec=0.9)
    prism = mat("evf_fresnel_prism", tex="evf_prism.png", uv_fixed=True, tex_alpha=True, tex_emit=True, emit_strength=e * 0.8, rough=0.05, spec=0.9)
    parts = []
    sides, r, z0, z1 = 8, 0.44, 1.22, 1.78
    R = r / math.cos(math.pi / sides)
    pw = 2 * r * math.tan(math.pi / sides)
    for k in range(sides):
        a = 2 * math.pi * k / sides
        parts.append(quad(f"{name}_panel", pw, z1 - z0, (lx + r * math.cos(a), ly + r * math.sin(a), (z0 + z1) / 2), panel,
                          rot=(90, 0, math.degrees(a) + 90)))
    parts.append(frustum(f"{name}_dome_top", lx, ly, z1, z1 + 0.42, R, 0.22, prism, seg=sides, off=math.pi / sides))
    parts.append(frustum(f"{name}_dome_bot", lx, ly, z0 - 0.36, z0, 0.26, R, prism, seg=sides, off=math.pi / sides))
    for k in range(sides):
        a = 2 * math.pi * (k + 0.5) / sides
        ca, sa = math.cos(a), math.sin(a)
        parts.append(box(f"{name}_upright", (0.022, 0.022, z1 - z0 + 0.04), (lx + R * ca, ly + R * sa, (z0 + z1) / 2), brass))
        parts.append(tube(f"{name}_rib_t", (lx + R * ca, ly + R * sa, z1), (lx + 0.22 * ca, ly + 0.22 * sa, z1 + 0.42), 0.01, brass, seg=4))
        parts.append(tube(f"{name}_rib_b", (lx + R * ca, ly + R * sa, z0), (lx + 0.26 * ca, ly + 0.26 * sa, z0 - 0.36), 0.01, brass, seg=4))
    for zz, rr in ((z0, R), (z1, R), (z1 + 0.42, 0.22), (z0 - 0.36, 0.26)):
        parts.append(cyl(f"{name}_ring", rr + 0.012, 0.03, (lx, ly, zz), brass, seg=sides, caps=False, rot=(0, 0, 180.0 / sides)))
    return parts


def steamer2(name, path, frames, scale=1.0, lights_keys=None, z=0.0, glow=12000.0):
    """A small coastal steamer side-on in the fog, built to read as a silhouette: a long low black hull with a raked
    bow, forecastle and poop, the bridge house amidships, a raked funnel, fore and main masts with their stays; a white
    masthead light, a green starboard light, a lit wheelhouse window and a row of portholes on the side toward the
    lighthouse (-y). Moves bow first along `path`; lights_keys scale the lights as it comes in."""
    hull = mat("evf_steamer_hull2", (0.03, 0.03, 0.03), rough=0.9)
    root = _empty(name)
    L, B = 11.0, 1.8
    x0 = L * 0.35
    parts = [box(f"{name}_hull", (L * 0.8, B, 1.15), (-L * 0.05, 0, 0.575), hull),
             mesh_from(f"{name}_bow", [(x0, -B / 2, 0), (x0, B / 2, 0), (L * 0.5, 0, 0.1), (x0, -B / 2, 1.6), (x0, B / 2, 1.6), (L * 0.53, 0, 1.75)],
                       [(0, 2, 5, 3), (1, 4, 5, 2), (3, 5, 4), (0, 1, 2)], hull),
             box(f"{name}_forecastle", (2.2, B, 0.5), (L * 0.25, 0, 1.4), hull),
             box(f"{name}_poop", (1.8, B, 0.4), (-L * 0.38, 0, 1.35), hull),
             box(f"{name}_house", (2.6, B * 0.75, 0.9), (-0.6, 0, 1.6), hull),
             box(f"{name}_bridge", (1.2, B * 0.95, 0.7), (0.2, 0, 2.4), hull),
             cyl(f"{name}_funnel", 0.38, 2.0, (-1.4, 0, 3.0), hull, seg=8, rot=(0, -8, 0))]
    for mx, mh in ((L * 0.3, 6.0), (-L * 0.3, 5.2)):
        parts.append(box(f"{name}_mast", (0.12, 0.12, mh), (mx, 0, 1.1 + mh / 2), hull))
    for a, b in (((L * 0.3, 0, 7.1), (L * 0.53, 0, 1.8)), ((L * 0.3, 0, 7.1), (-L * 0.3, 0, 6.3)), ((-L * 0.3, 0, 6.3), (-L * 0.45, 0, 1.6))):
        parts.append(tube(f"{name}_stay", a, b, 0.03, hull, seg=4))
    white = mat(f"{name}_white", (1, 0.95, 0.85), emit=(1.0, 0.92, 0.75), emit_strength=0.0)
    green = mat(f"{name}_green", (0.3, 1.0, 0.45), emit=(0.3, 1.0, 0.45), emit_strength=0.0)
    port = mat(f"{name}_port", (1, 0.85, 0.6), emit=(1.0, 0.75, 0.45), emit_strength=0.0)
    parts.append(ball(f"{name}_mast_light", 0.22, (L * 0.3, -0.1, 7.3), white, subdiv=1))
    parts.append(ball(f"{name}_side_light", 0.2, (0.3, -B * 0.5 - 0.08, 2.45), green, subdiv=1))
    parts.append(quad(f"{name}_wheelhouse", 0.9, 0.28, (0.2, -B * 0.475 - 0.01, 2.55), port, rot=(90, 0, 0)))
    for k in range(8):
        parts.append(ball(f"{name}_port{k}", 0.12, (-3.8 + k * 0.95, -B * 0.5 - 0.02, 0.85), port, subdiv=1))
    for p in parts:
        p.parent = root
    lo = light(f"{name}_glow", "POINT", (L * 0.3, -0.6, 7.3), (1.0, 0.9, 0.75), 0.0, size=0.5, shadow=False)
    lg = light(f"{name}_glow_g", "POINT", (0.3, -B * 0.5 - 0.6, 2.45), (0.4, 1.0, 0.5), 0.0, size=0.4, shadow=False)
    for l_ in (lo, lg):
        l_.parent = root
    root.scale = (scale, scale, scale)
    lights_keys = lights_keys or [[1, 1.0]]
    for f in range(1, frames + 1):
        p = keyed(path, f, path[0][1])
        p2 = keyed(path, min(frames, f + 5), path[-1][1])
        root.location = (p[0], p[1], z)
        d = Vector((p2[0] - p[0], p2[1] - p[1], 0.0))
        if d.length > 1e-5:
            root.rotation_euler = (0, 0, math.atan2(d.y, d.x))
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        k = keyed(lights_keys, f, 1.0)
        for m_, base in ((white, 60.0), (green, 40.0), (port, 16.0)):
            _TL._sock(m_.node_tree.nodes.get("Principled BSDF"), "Emission Strength").default_value = base * k
            _TL._sock(m_.node_tree.nodes.get("Principled BSDF"), "Emission Strength").keyframe_insert("default_value", frame=f)
        lo.data.energy = glow * k * _TL.LIGHT_SCALE
        lo.data.keyframe_insert("energy", frame=f)
        lg.data.energy = glow * 0.3 * k * _TL.LIGHT_SCALE
        lg.data.keyframe_insert("energy", frame=f)
    return root


def set_ev_lighthouse(o):
    """The lamp room at the top of a lighthouse on a bare island, at night in thick fog: the great glass lens turning
    on its pedestal, its beams sweeping out through the fog, the iron-framed glazing all round, the keeper's log on a
    small table, a paraffin can, his coat on a hook. Far out in the fog a steamer's lights come in toward the island."""
    random.seed(o.get("seed", 33))
    n = _frames()
    world((0.12, 0.14, 0.18), o.get("ambient", 0.35))
    # finer volume tiles for this film only (the beams through the fog band into blocks at the default 8 px)
    try:
        bpy.context.scene.eevee.volumetric_tile_size = str(o.get("vol_tile", 2))
        bpy.context.scene.eevee.volumetric_end = 120.0
    except Exception:
        pass
    R, sides, z0, z1, zr = o.get("radius", 1.8), 12, 0.95, 2.7, 3.6
    iron = mat("evf_lh_iron", (0.16, 0.17, 0.17), rough=0.55, metal=0.6)
    paint = mat("evf_lh_paint", (0.62, 0.6, 0.55), rough=0.7)
    slab("lh_floor", -R - 0.2, R + 0.2, -R - 0.2, R + 0.2, -0.05, 0.0, mat("evf_lh_floor", (0.25, 0.25, 0.24), tex="planks.png", tile=0.5, rough=0.6))
    for k in range(sides):
        a0, a1 = 2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides
        p0 = Vector((R * math.cos(a0), R * math.sin(a0), 0))
        p1 = Vector((R * math.cos(a1), R * math.sin(a1), 0))
        mid = (p0 + p1) / 2
        w = (p1 - p0).length
        ang = math.degrees(math.atan2(p1.y - p0.y, p1.x - p0.x))
        box("lh_wall", (w + 0.02, 0.12, z0), (mid.x, mid.y, z0 / 2), paint, rot=(0, 0, ang))
        box("lh_sill", (w + 0.04, 0.2, 0.05), (mid.x, mid.y, z0 + 0.025), iron, rot=(0, 0, ang))
        box("lh_head", (w + 0.04, 0.2, 0.08), (mid.x, mid.y, z1), iron, rot=(0, 0, ang))
        box("lh_mid_bar", (w, 0.04, 0.04), (mid.x, mid.y, (z0 + z1) / 2), iron, rot=(0, 0, ang))
        cyl("lh_astragal", 0.03, z1 - z0, (p0.x, p0.y, (z0 + z1) / 2), iron, seg=6)
    # the roof: a dark iron cone over the glazing, the vent ball above
    cyl("lh_roof", R + 0.15, zr - z1, (0, 0, (z1 + zr) / 2 + 0.04), iron, seg=sides, r2=0.25)
    slab("lh_ceiling", -R, R, -R, R, z1 + 0.04, z1 + 0.06, mat("evf_lh_ceiling", (0.1, 0.1, 0.1), rough=0.9))
    # the lens on its pedestal: glass bands round a glowing core, brass frame; it turns (beams keyed with it)
    lx, ly = o.get("lens", (0.0, 0.0))
    cyl("lens_pedestal", 0.3, 0.9, (lx, ly, 0.45), iron, seg=10)
    lens_piv = _empty("lens_piv", (lx, ly, 0.0))
    brass = mat("evf_brass_key", (0.8, 0.62, 0.3), rough=0.3, metal=0.8)
    glass = mat("evf_lens_glass", (0.85, 0.9, 0.9), emit=(1.0, 0.86, 0.6), emit_strength=o.get("lens_e", 0.7), rough=0.1, alpha=0.75)
    core = mat("evf_lens_core", (1, 0.9, 0.7), emit=(1.0, 0.85, 0.55), emit_strength=o.get("core_e", 14.0))
    lparts = [cyl("lens_core", 0.08, 0.3, (lx, ly, 1.5), core, seg=10)]
    if o.get("fresnel"):
        lparts += fresnel_lens("lens", lx, ly, brass, o)
    else:
        for k in range(7):
            zz = 1.0 + k * 0.15
            rr = 0.5 - abs(k - 3) * 0.05
            lparts.append(cyl("lens_band", rr, 0.11, (lx, ly, zz), glass, seg=16, caps=False))
            lparts.append(cyl("lens_ring", rr + 0.01, 0.025, (lx, ly, zz + 0.07), brass, seg=16, caps=False))
        for k in range(8):
            a = 2 * math.pi * k / 8
            lparts.append(box("lens_frame", (0.03, 0.03, 1.1), (lx + 0.48 * math.cos(a), ly + 0.48 * math.sin(a), 1.45), brass))
    for p in lparts:
        p.parent = lens_piv
        p.matrix_parent_inverse = Matrix.Translation((lx, ly, 0.0)).inverted()
    lamp = light("lens_lamp", "POINT", (lx, ly, 1.5), (1.0, 0.85, 0.6), o.get("lamp_e", 90.0), size=0.12, shadow=False)
    beams = []
    for k in range(2):
        b = light(f"lens_beam{k}", "SPOT", (lx, ly, o.get("beam_z", 2.05)), (1.0, 0.92, 0.75), o.get("beam_e", 25000.0), size=0.25, spot=o.get("beam_deg", 12),
                  shadow=False)
        b.data.spot_blend = 0.35
        beams.append(b)
    period = o.get("period", 7.0)
    a0 = math.radians(o.get("beam_phase", 0.0))
    for f in range(1, n + 1):
        ang = a0 + 2 * math.pi * ((f - 1) / 30.0) / period
        lens_piv.rotation_euler = (0, 0, ang)
        lens_piv.keyframe_insert("rotation_euler", frame=f)
        for k, b in enumerate(beams):
            # a spot points down its -Z: tip it to the horizon and turn it with the lens
            b.rotation_euler = (math.radians(90 - o.get("beam_tilt", 0.0)), 0, ang + k * math.pi - math.pi / 2)
            b.keyframe_insert("rotation_euler", frame=f)
            if o.get("beam_out"):
                # start the beam outside the glazing so it does not blaze on the window bars beside the lens
                d_ = ang + k * math.pi
                b.location = (lx + o["beam_out"] * math.cos(d_), ly + o["beam_out"] * math.sin(d_), o.get("beam_z", 2.05))
                b.keyframe_insert("location", frame=f)
    _interp(lens_piv, "LINEAR")
    for b in beams:
        _interp(b, "LINEAR")
    rail = mat("evf_brass", (0.55, 0.42, 0.2), rough=0.35, metal=0.8)
    cyl("lens_rail", 0.8, 0.03, (lx, ly, 0.95), rail, seg=16, caps=False)
    for k in range(6):
        a = 2 * math.pi * k / 6
        cyl("rail_post", 0.012, 0.95, (lx + 0.8 * math.cos(a), ly + 0.8 * math.sin(a), 0.47), rail, seg=4)
    # the keeper's things: a small table with the log and a mug, a paraffin can, his oilskin on a hook, a telescope
    tbx, tby = o.get("table", (-0.95, 1.15))
    slab("keeper_table", tbx - 0.3, tbx + 0.3, tby - 0.22, tby + 0.22, 0.72, 0.76, mat("evf_chair", (0.3, 0.2, 0.12), tex="timber.png", tile=0.5, rough=0.6))
    for dx in (-0.25, 0.25):
        for dy in (-0.18, 0.18):
            box("keeper_table_leg", (0.035, 0.035, 0.72), (tbx + dx, tby + dy, 0.36), iron)
    open_book("logbook", tbx, tby, 0.76, "evf_logbook.png", yaw=o.get("log_yaw", 200), w=0.2, h=0.15)
    cyl("mug", 0.04, 0.09, (tbx + 0.2, tby - 0.1, 0.805), mat("evf_enamel", (0.9, 0.9, 0.87), rough=0.25, spec=0.6), seg=10)
    cyl("paraffin_can", 0.12, 0.38, (-1.25, -0.6, 0.19), mat("evf_can_red", (0.45, 0.12, 0.08), rough=0.5, metal=0.3), seg=10)
    box("oilskin", (0.08, 0.42, 0.9), (1.35, -0.9, 1.25), mat("evf_oilskin", (0.36, 0.3, 0.12), rough=0.3, spec=0.6), rot=(0, 0, 40))
    tube("telescope", (-0.6, 1.5, 1.02), (0.0, 1.62, 1.04), 0.03, brass, seg=8)
    # outside: the fog-bound sea all round, thick fog the beams cut through, and the steamer coming in
    fog = mat("evf_sea_fog_m", tex="evf_sea_fog.png", uv_fixed=True, tex_emit=True, emit_strength=o.get("sea_e", 0.12), rough=1.0)
    fog.use_backface_culling = False
    sz = o.get("sea_z", -14.0)
    sea = cyl("sea_ring", 60.0, 40.0, (0, 0, sz), fog, seg=24, caps=False)
    me = sea.data
    uv = me.uv_layers.active or me.uv_layers.new()
    for poly in me.polygons:
        us = {li: (math.atan2(me.vertices[me.loops[li].vertex_index].co.y, me.vertices[me.loops[li].vertex_index].co.x) / (2 * math.pi)) % 1.0
              for li in poly.loop_indices}
        if max(us.values()) - min(us.values()) > 0.5:
            # the facet across the seam: carry its low side past 1 so its u runs on instead of back through the texture
            us = {li: (u + 1.0 if u < 0.5 else u) for li, u in us.items()}
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (us[li] * 3.0, 0.5 + co.z / 40.0)
    # sea_col: a calm sea reflecting the fog, pale grey (a dark hull shows against it); default the old dark sea
    sea_m = mat("evf_sea_pale", tuple(o["sea_col"]), rough=0.25, spec=0.5) if o.get("sea_col") else \
        mat("evf_sea_dark", (0.05, 0.06, 0.07), rough=0.3, spec=0.6)
    slab("sea_plane", -80, 80, -80, 80, sz - 0.2, sz, sea_m)
    # fog_box [half, top]: a box big enough to hold the backdrop ring (60 m), so no view out of the windows leaves the fog
    # short of it (the default 50 m box shows its edges as a dark wedge in the fog)
    fb, ft = o.get("fog_box", (50.0, 14.0))
    volume_box("sea_fog", (-fb, fb, -fb, fb, sz, ft), o.get("fog", 0.022), color=(0.86, 0.88, 0.9), anis=0.55, noise_scale=0.08,
               drift=(1.2, 0.4, 0.0))
    if o.get("steamer"):
        st = o["steamer"]
        if st.get("v2"):
            steamer2("steamer", st["path"], n, scale=st.get("scale", 1.0), lights_keys=st.get("lights"), z=sz, glow=st.get("glow", 12000.0))
        else:
            steamer("steamer", st["path"], n, scale=st.get("scale", 1.0), lights_keys=st.get("lights"), z=sz)
    W1.extra_lights(o.get("lights", []))
    if o.get("haze", 0.01) > 0:
        volume_box("lamp_room_air", (-R * 0.7, R * 0.7, -R * 0.7, R * 0.7, 0.0, z1), o.get("haze", 0.01), color=(0.9, 0.88, 0.84), anis=0.4,
                   noise_scale=1.0, drift=(0.1, 0.1, 0.05))

    def post(spec, bp, mats, mouth, frames, cam):
        dress_people(spec)
        if o.get("clip_end"):
            # the camera's default 60 m far clip cut the nearest facet of the 60 m backdrop ring, leaving a dark wedge
            cam.data.clip_end = o["clip_end"]

    return {"floor": 0.0, "post": post}


# ------------------------------------------------------------------ 13. volunteers: a village schoolroom trial
def school_desk(name, x, y, yaw=0.0, z=0.0, flip=False):
    """A two-seat school desk (sloped lid, bench fixed to the iron frame); `flip` lays it on its back on a stack."""
    wood = mat("evf_school_desk", (0.42, 0.3, 0.18), tex="timber.png", tile=0.5, rough=0.55, spec=0.5)
    iron = mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    before = set(bpy.data.objects)
    box(f"{name}_lid", (1.1, 0.42, 0.03), (0, 0.0, 0.72), wood, rot=(12, 0, 0))
    box(f"{name}_shelf", (1.06, 0.36, 0.02), (0, 0.02, 0.6), wood)
    box(f"{name}_bench", (1.1, 0.26, 0.03), (0, -0.42, 0.42), wood)
    box(f"{name}_back", (1.1, 0.03, 0.2), (0, -0.56, 0.62), wood)
    for sx in (-0.5, 0.5):
        box(f"{name}_frame", (0.03, 0.75, 0.04), (sx, -0.2, 0.05), iron)
        box(f"{name}_upright", (0.03, 0.03, 0.7), (sx, 0.05, 0.36), iron)
        box(f"{name}_upright2", (0.03, 0.03, 0.42), (sx, -0.45, 0.21), iron)
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (x, y, z)
    piv.rotation_euler = (math.radians(180) if flip else 0, 0, math.radians(yaw))
    if flip:
        piv.location = (x, y, z + 0.76)
    return piv


def wall_clock(name, x, y, z, r=0.2, frames=None):
    """A round schoolroom clock, the second hand ticking round."""
    wood = mat("evf_clock_case", (0.3, 0.18, 0.1), rough=0.5)
    face = mat("evf_clock_face", (0.9, 0.88, 0.8), rough=0.6)
    black = mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    cyl(f"{name}_case", r + 0.03, 0.06, (x, y - 0.03, z), wood, seg=20, rot=(90, 0, 0))
    cyl(f"{name}_face", r, 0.01, (x, y - 0.065, z), face, seg=20, rot=(90, 0, 0))
    for k in range(12):
        a = 2 * math.pi * k / 12
        box(f"{name}_mark", (0.012, 0.005, 0.035), (x + r * 0.82 * math.sin(a), y - 0.072, z + r * 0.82 * math.cos(a)), black, rot=(0, -math.degrees(a), 0))
    box(f"{name}_hour", (0.014, 0.005, r * 0.5), (x + r * 0.2, y - 0.075, z + r * 0.12), black, rot=(0, -60, 0))
    box(f"{name}_min", (0.01, 0.005, r * 0.75), (x - r * 0.3, y - 0.078, z + r * 0.18), black, rot=(0, 60, 0))
    sec = _empty(f"{name}_sec_piv", (x, y - 0.082, z))
    hand = box(f"{name}_sec", (0.005, 0.004, r * 0.8), (0, 0, r * 0.35), mat("evf_clock_red", (0.5, 0.08, 0.06), rough=0.5))
    hand.parent = sec
    for f in range(1, (frames or _frames()) + 1):
        sec.rotation_euler = (0, math.radians(6 * ((f - 1) // 30)), 0)
        sec.keyframe_insert("rotation_euler", frame=f)
    _interp(sec, "CONSTANT")


def set_ev_schoolroom(o):
    """A village schoolroom turned over to a serum trial on a bright morning: tall windows down the left wall throwing
    sun across the floorboards, the desks pushed back and stacked, the blackboard chalked up for the volunteers, the
    teacher's high desk with the trial register, a clock, a stove, coats on the pegs. post: the thermometer in the
    doctor's left hand, the pen in his right."""
    random.seed(o.get("seed", 34))
    n = _frames()
    world((0.7, 0.72, 0.74), o.get("ambient", 0.7))
    x0, x1, y0, y1, h = -3.0, 3.0, -2.6, 4.0, 3.4
    plaster = mat("evf_school_wall", (0.8, 0.76, 0.64), tex="canvas.png", tile=2.0, rough=0.9)
    dado = mat("evf_school_dado", (0.36, 0.3, 0.2), tex="planks.png", tile=0.6, rough=0.6)
    slab("floor", x0, x1, y0, y1, -0.05, 0.0, mat("evf_boards", (0.5, 0.38, 0.26), tex="planks.png", tile=0.8, rough=0.55, spec=0.4))
    slab("ceiling", x0, x1, y0, y1, h, h + 0.05, mat("evf_plaster", (0.78, 0.76, 0.7), rough=0.9))
    slab("back", x0, x1, y1, y1 + 0.2, 1.0, h, plaster)
    slab("back_dado", x0, x1, y1 - 0.03, y1 + 0.2, 0, 1.0, dado)
    slab("right", x1, x1 + 0.2, y0, y1, 1.0, h, plaster)
    slab("right_dado", x1 - 0.03, x1 + 0.2, y0, y1, 0, 1.0, dado)
    # the left wall: tall windows, the sun streaming in
    wins = o.get("windows", (-0.8, 1.0, 2.8))
    ww, wz0, wz1 = 1.0, 0.9, 2.9
    edges = [y0] + [v for wy in wins for v in (wy - ww / 2, wy + ww / 2)] + [y1]
    for a, b in zip(edges[0::2], edges[1::2]):
        slab("left_w", x0 - 0.25, x0, a, b, 0, h, plaster)
    frame_m = mat("evf_winframe", (0.85, 0.83, 0.78), rough=0.6)
    for wy in wins:
        slab("left_lo", x0 - 0.25, x0, wy - ww / 2, wy + ww / 2, 0, wz0, plaster)
        slab("left_hi", x0 - 0.25, x0, wy - ww / 2, wy + ww / 2, wz1, h, plaster)
        slab("sill", x0 - 0.05, x0 + 0.08, wy - ww / 2 - 0.05, wy + ww / 2 + 0.05, wz0 - 0.03, wz0, frame_m)
        for yy in (wy - ww / 2, wy, wy + ww / 2):
            slab("mullion", x0 - 0.15, x0 - 0.1, yy - 0.025, yy + 0.025, wz0, wz1, frame_m)
        for zz in (wz0 + 0.5, wz0 + 1.0, wz0 + 1.5):
            slab("transom", x0 - 0.15, x0 - 0.1, wy - ww / 2, wy + ww / 2, zz - 0.02, zz + 0.02, frame_m)
    sky_q = quad("outside", 30.0, 12.0, (x0 - 6.0, 1.0, 3.0), mat("evf_sky_summer_m", tex="evf_sky_summer.png", uv_fixed=True, tex_emit=True,
                                                          emit_strength=o.get("sky_e", 1.0), rough=1.0), rot=(90, 0, 90))
    trees_q = quad("outside_trees", 30.0, 5.0, (x0 - 5.0, 1.0, 1.6), mat("evf_poplars_sun", (0.75, 0.78, 0.72), tex="evf_poplars.png", uv_fixed=True,
                                                              tex_alpha=True, clip=True, rough=1.0), rot=(90, 0, 90))
    for q_ in (sky_q, trees_q):
        try:
            q_.visible_shadow = False
        except Exception:
            pass
    light("school_sun", "SUN", (0, 0, 10), (1.0, 0.94, 0.82), o.get("sun", 5.0), rot=(0, o.get("sun_pitch", -58), o.get("sun_yaw", 18)))
    light("school_fill", "AREA", (0.0, -1.5, 3.0), (0.92, 0.94, 1.0), o.get("fill", 140.0), size=4.0, rot=(30, 0, 0), shadow=False)
    # the blackboard on the back wall, the clock above it, the stove in the corner
    bx, bz = o.get("board", (0.3, 1.75))
    box("board_frame", (2.0, 0.04, 1.06), (bx, y1 - 0.03, bz), mat("evf_board_frame", (0.3, 0.2, 0.12), tex="timber.png", tile=0.5, rough=0.6))
    quad("blackboard", 1.9, 0.95, (bx, y1 - 0.06, bz), mat("evf_chalk_school_m", tex="evf_chalk_school.png", uv_fixed=True, rough=0.9), rot=(90, 0, 0))
    box("chalk_ledge", (1.9, 0.08, 0.03), (bx, y1 - 0.08, bz - 0.5), mat("evf_board_frame", (0.3, 0.2, 0.12), tex="timber.png", tile=0.5, rough=0.6))
    wall_clock("school_clock", bx + 1.55, y1, 2.75, frames=n)
    quad("temp_chart", 0.3, 0.4, (bx - 1.35, y1 - 0.02, 1.7), mat("evf_casechart_m", tex="evf_casechart.png", uv_fixed=True, rough=0.9), rot=(90, 0, 0))
    iron = mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    cyl("stove", 0.26, 0.85, (2.45, 3.4, 0.43), iron, seg=12)
    cyl("stove_pipe", 0.07, h - 0.85, (2.45, 3.4, 0.85 + (h - 0.85) / 2), iron, seg=8)
    # the desks pushed back and stacked along the right wall
    for k, (dx, dy, yaw, z, flip) in enumerate(o.get("desks", [(2.35, 0.0, 90, 0.0, False), (2.35, 0.0, 90, 0.0, True), (2.35, 1.3, 92, 0.0, False),
                                                                (2.35, -1.3, 88, 0.0, False), (2.35, -1.3, 88, 0.0, True)])):
        school_desk(f"desk{k}", dx, dy, yaw=yaw, z=z if not flip else 0.0, flip=flip)
    # coats and caps on the pegs by the door on the right wall
    for k in range(5):
        yy = -2.2 + k * 0.32
        box("peg", (0.08, 0.02, 0.02), (x1 - 0.05, yy, 1.65), iron)
        if k % 2 == 0:
            box("peg_coat", (0.06, 0.3, 0.75), (x1 - 0.09, yy, 1.28), mat("evf_coat", (0.2, 0.18, 0.11), rough=1.0))
    # the teacher's high desk with the register, inkwell, a jug and glass, the thermometer case
    hdx, hdy, htop = o.get("high_desk", (-0.5, 1.75, 1.0))
    wood = mat("evf_school_desk", (0.42, 0.3, 0.18), tex="timber.png", tile=0.5, rough=0.55, spec=0.5)
    box("high_desk_top", (0.75, 0.5, 0.04), (hdx, hdy, htop), wood, rot=(-10, 0, 0))
    box("high_desk_body", (0.7, 0.45, htop - 0.25), (hdx, hdy + 0.02, (htop - 0.25) / 2 + 0.25), wood)
    for sx in (-0.33, 0.33):
        box("high_desk_leg", (0.05, 0.05, 0.25), (hdx + sx, hdy, 0.125), wood)
    open_book("register", hdx, hdy - 0.02, htop + 0.04, "evf_ledger_trial.png", yaw=o.get("reg_yaw", 0), w=0.2, h=0.15)
    cyl("inkwell", 0.025, 0.04, (hdx + 0.28, hdy + 0.15, htop + 0.05), mat("evf_ink", (0.05, 0.05, 0.08), rough=0.2, spec=0.8), seg=8)
    # a blue-grey enamel jug with a handle and a lip (it was a plain white cylinder that burnt out in the sun)
    jm = mat("evf_jug_enamel", (0.42, 0.46, 0.5), rough=0.3, spec=0.5)
    jx, jy, jz = hdx - 0.95, hdy + 0.1, 0.78
    soften(cyl("water_jug", 0.065, 0.2, (jx, jy, jz + 0.1), jm, seg=14, r2=0.05), w=0.008)
    soften(cyl("water_jug_neck", 0.05, 0.04, (jx, jy, jz + 0.22), jm, seg=14, r2=0.06), w=0.005)
    box("water_jug_lip", (0.04, 0.03, 0.012), (jx - 0.06, jy, jz + 0.236), jm, rot=(0, 20, 0))
    tube("water_jug_handle", (jx + 0.055, jy, jz + 0.19), (jx + 0.085, jy, jz + 0.08), 0.008, mat("evf_jug_rim", (0.08, 0.1, 0.16), rough=0.3), seg=6)
    trestle_table("side_table", hdx - 1.3, hdx - 0.7, hdy - 0.2, hdy + 0.35, 0.78)
    cyl("spirit_glass", 0.035, 0.1, (hdx - 0.8, hdy, 0.83), mat("evf_vial_glass", (0.85, 0.88, 0.86), rough=0.1, spec=0.8, alpha=0.55), seg=8)
    box("thermo_case", (0.18, 0.05, 0.03), (hdx - 1.1, hdy - 0.05, 0.795), mat("evf_ledger_cover", (0.22, 0.1, 0.07), rough=0.6))
    # chairs: one for the volunteer being seen, two for the queue
    for k, (cx_, cy_, cyaw) in enumerate(o.get("chairs", [])):
        chair(f"school_chair{k}", cx_, cy_, yaw=cyaw)
    W1.extra_lights(o.get("lights", []))
    volume_box("school_dust", (x0, x1, y0, y1, 0.0, h), o.get("haze", 0.012), color=(0.96, 0.94, 0.9), anis=0.6, noise_scale=0.7,
               drift=(0.15, 0.05, 0.1))

    def post(spec, bp, mats, mouth, frames, cam):
        dress_people(spec)
        th = _empty("thermometer")
        glass = mat("evf_thermo_glass", (0.92, 0.95, 0.95), rough=0.05, spec=0.9, emit=(0.9, 0.9, 0.85), emit_strength=0.6)
        silver = mat("evf_mercury", (0.85, 0.85, 0.88), rough=0.1, metal=1.0, emit=(0.8, 0.8, 0.8), emit_strength=0.5)
        tube("thermo_rod", (0, 0, 0), (0, 0.0, 0.17), 0.006, glass, seg=6).parent = th
        ball("thermo_bulb", 0.009, (0, 0, 0.0), silver, subdiv=1, scale=(1, 1, 1.6)).parent = th
        th.rotation_mode = "QUATERNION"
        tv = o.get("thermo_aim", [[1, [0.3, 0.0, 1.0]]])
        for f in range(1, frames + 1):
            m = mats["LeftHand"][f - 1]
            th.location = m.translation + m.to_3x3().normalized() @ Vector((0, 0.07, 0.0)) + Vector((0, 0, -0.06))
            th.rotation_quaternion = Vector(keyed(tv, f, [0, 0, 1])).normalized().to_track_quat("Z", "Y")
            th.keyframe_insert("location", frame=f)
            th.keyframe_insert("rotation_quaternion", frame=f)
        pen = _empty("held_pen")
        pm = mat("evf_pen", (0.08, 0.06, 0.05), rough=0.4)
        tube("pen_body", (0, 0, 0), (0, 0.04, 0.13), 0.005, pm, seg=6).parent = pen
        tube("pen_nib", (0, 0, 0), (0, 0.006, 0.02), 0.002, mat("evf_nib", (0.7, 0.7, 0.68), rough=0.3, metal=0.9), seg=4).parent = pen
        follow_pos(pen, mats["RightHand"], off=(0.0, 0.085, 0.0), frames=frames, vis=steps(o.get("pen_show", [[1, 1]])), world_off=(0, 0, -0.02))

    return {"floor": 0.0, "post": post}


# ------------------------------------------------------------------ 14. empty streets at dawn
def dray(name, x, y, yaw=0.0, load=True):
    """A two-wheeled tradesman's cart left standing in the road, shafts down on the cobbles, a few sacks in it."""
    wood = mat("evf_cart_wood", (0.36, 0.27, 0.18), tex="planks.png", tile=0.6, rough=0.8)
    iron = mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    sack = mat("evf_sack", (0.55, 0.48, 0.36), tex="canvas.png", tile=0.5, rough=1.0)
    before = set(bpy.data.objects)
    axle_z = 0.62
    box(f"{name}_bed", (1.3, 2.3, 0.06), (0, 0.1, axle_z + 0.12), wood)
    for s in (-1, 1):
        box(f"{name}_side", (0.04, 2.3, 0.35), (s * 0.65, 0.1, axle_z + 0.32), wood)
        # the wheels: rim, hub and spokes
        cyl(f"{name}_rim", 0.62, 0.06, (s * 0.78, 0.0, axle_z), iron, seg=20, rot=(0, 90, 0), caps=False)
        cyl(f"{name}_hub", 0.09, 0.14, (s * 0.78, 0.0, axle_z), wood, seg=10, rot=(0, 90, 0))
        for k in range(10):
            a = math.pi * k / 10
            box(f"{name}_spoke", (0.035, 1.16, 0.035), (s * 0.78, 0.0, axle_z), wood, rot=(math.degrees(a), 0, 0))
        # the shafts run forward (-Y) and rest on the ground
        tube(f"{name}_shaft", (s * 0.45, -1.0, axle_z + 0.1), (s * 0.4, -2.9, 0.04), 0.035, wood, seg=6)
    box(f"{name}_tail", (1.3, 0.04, 0.35), (0, 1.25, axle_z + 0.32), wood)
    box(f"{name}_axle", (1.6, 0.06, 0.06), (0, 0, axle_z), iron)
    if load:
        for k, (sx, sy) in enumerate(((-0.3, 0.5), (0.25, 0.3), (0.0, 0.9), (0.3, -0.4))):
            ball(f"{name}_sack{k}", 0.25, (sx, sy, axle_z + 0.38), sack, subdiv=2, scale=(1.0, 1.3, 0.75))
    piv = _empty(f"{name}_piv")
    _group([o for o in bpy.data.objects if o not in before], piv)
    piv.location = (x, y, 0.0)
    # the shafts down: the whole cart tips forward about the axle
    piv.rotation_euler = (math.radians(-7), 0, math.radians(yaw))
    return piv


def terrace(name, side, y0, y1, h, shop=None, seed=0):
    """One house of a terrace along the street (side -1 left, +1 right; facade at x = side*3.5): brick front, sash
    windows on two floors, a door, and on the ground floor either a shop front with its sign and blind (shop = texture,
    or "closed" for one boarded up) or plain windows."""
    rr = random.Random(seed)
    fx = side * 3.5
    brick = mat("evf_street_brick", (0.62, 0.5, 0.42), tex="brick.png", tile=1.2, rough=0.85)
    trim = mat("evf_trim", (0.78, 0.75, 0.68), rough=0.7)
    dark = mat("evf_dark_glass", (0.05, 0.05, 0.06), rough=0.15, spec=0.7)
    curtain = mat("evf_curtain_lace", (0.62, 0.6, 0.55), rough=1.0)
    rot = (90, 0, -90 * side)
    slab(f"{name}_front", min(fx, fx + side * 0.4), max(fx, fx + side * 0.4), y0, y1, 0, h, brick)
    slab(f"{name}_cornice", min(fx, fx - side * 0.15), max(fx, fx - side * 0.15), y0, y1, h - 0.3, h - 0.15, trim)
    cyl(f"{name}_chimney", 0.35, 1.2, (fx + side * 0.6, (y0 + y1) / 2 + rr.uniform(-1, 1), h + 0.6), brick, seg=4)
    wcount = 2 if (y1 - y0) < 5.5 else 3
    for fl, wz in ((1, 3.4), (2, 5.6)):
        if wz + 1.4 > h - 0.4:
            continue
        for k in range(wcount):
            wy = y0 + (k + 0.5) * (y1 - y0) / wcount
            quad(f"{name}_win", 0.9, 1.4, (fx - side * 0.01, wy, wz), dark, rot=rot)
            slab(f"{name}_sill", min(fx, fx - side * 0.08), max(fx, fx - side * 0.08), wy - 0.55, wy + 0.55, wz - 0.75, wz - 0.7, trim)
            slab(f"{name}_sash", min(fx, fx - side * 0.03), max(fx, fx - side * 0.03), wy - 0.45, wy + 0.45, wz - 0.02, wz + 0.02, trim)
            if rr.random() < 0.5:
                quad(f"{name}_lace", 0.86, 0.6, (fx - side * 0.02, wy, wz + 0.35), curtain, rot=rot)
    # ground floor
    if shop:
        sy0, sy1 = y0 + 0.4, y1 - 1.4
        if shop == "closed":
            planks = mat("evf_boarding", (0.42, 0.34, 0.24), tex="planks.png", tile=0.5, rough=0.9)
            slab(f"{name}_boards", min(fx, fx - side * 0.05), max(fx, fx - side * 0.05), sy0, sy1, 0.5, 2.3, planks)
        else:
            quad(f"{name}_shopwin", sy1 - sy0, 1.7, (fx - side * 0.01, (sy0 + sy1) / 2, 1.35), dark, rot=rot)
            slab(f"{name}_stall", min(fx, fx - side * 0.12), max(fx, fx - side * 0.12), sy0, sy1, 0.0, 0.5, trim)
            quad(f"{name}_closed", 0.5, 0.25, (fx - side * 0.02, sy0 + 0.6, 1.2), mat("evf_closed_m", tex="evf_closed.png", uv_fixed=True, rough=0.9),
                 rot=rot)
            sign_m = mat(f"evf_{shop}_m", tex=shop, uv_fixed=True, rough=0.7)
            quad(f"{name}_sign", sy1 - sy0, (sy1 - sy0) / 6.0, (fx - side * 0.03, (sy0 + sy1) / 2, 2.55), sign_m, rot=rot)
        door_y = y1 - 0.85
    else:
        for k in range(wcount - 1):
            wy = y0 + (k + 0.5) * (y1 - y0) / wcount
            quad(f"{name}_gwin", 0.9, 1.4, (fx - side * 0.01, wy, 1.5), dark, rot=rot)
        door_y = y0 + (wcount - 0.5) * (y1 - y0) / wcount
    quad(f"{name}_door", 0.95, 2.1, (fx - side * 0.01, door_y, 1.05), mat("evf_door", (0.18, 0.14, 0.1), tex="planks.png", tile=0.4, rough=0.6), rot=rot)
    slab(f"{name}_step", min(fx, fx - side * 0.3), max(fx, fx - side * 0.3), door_y - 0.6, door_y + 0.6, 0.12, 0.27, trim)


def set_ev_street(o):
    """A market town street at dawn with nobody in it: terraced brick houses and shops shut up, a baker's and a draper's
    with CLOSED cards in the windows, one front boarded, public notices peeling off the end wall, a gas lamp still
    burning, a tradesman's cart left in the road with its shafts down, papers in the gutter, mist lying in the street
    and the church tower at the far end where the bell is tolling."""
    random.seed(o.get("seed", 35))
    n = _frames()
    world((0.6, 0.6, 0.62), o.get("ambient", 0.55))
    slab("road", -3.5, 3.5, -6, 46, -0.1, 0.0, mat("evf_cobbles_m", (0.6, 0.58, 0.54), tex="evf_cobbles.png", tile=1.0, rough=0.6, spec=0.5))
    pave = mat("evf_pavement", (0.58, 0.56, 0.52), tex="evf_flags.png", tile=1.2, rough=0.8)
    kerb = mat("evf_kerb", (0.5, 0.49, 0.46), rough=0.7)
    for s in (-1, 1):
        slab("pavement", min(s * 2.2, s * 3.5), max(s * 2.2, s * 3.5), -6, 46, 0.0, 0.12, pave)
        slab("kerb", min(s * 2.2, s * 2.32), max(s * 2.2, s * 2.32), -6, 46, 0.0, 0.14, kerb)
    # the terraces
    shops = o.get("shops", {(-1, 1): "evf_shop_baker.png", (1, 0): "evf_shop_draper.png", (1, 2): "closed", (-1, 3): "closed"})
    for s in (-1, 1):
        y = -6.0 + (2.0 if s > 0 else 0.0)
        k = 0
        while y < 30.0:
            w = random.choice((4.6, 5.2, 6.0))
            hgt = random.choice((7.4, 8.0, 8.8))
            terrace(f"house{s}_{k}", s, y, y + w, hgt, shop=shops.get((s, k)), seed=k * 7 + (3 if s > 0 else 0))
            y += w
            k += 1
    # the end wall of the near house on the left, with the notices pasted up on it, peeling
    px, py = o.get("posters_at", (-3.49, -2.6))
    ps = o.get("poster_scale", 1.3)
    for k, (tex, pw, ph, dy, dz) in enumerate((("evf_poster_notice.png", 0.75, 1.0, 0.0, 1.6), ("evf2_poster_cover.png", 0.62, 0.86, 0.9, 1.55),
                                                ("evf_poster_dance.png", 0.6, 0.78, -0.82, 1.48))):
        quad(f"poster{k}", pw * ps, ph * ps, (px + 0.01 + 0.002 * k, py + dy * ps, dz), mat(f"evf_{tex}_m", tex=tex, uv_fixed=True, tex_alpha=True,
                                                                                         clip=True, rough=0.9), rot=(90, random.uniform(-2, 2), 90))
    # the church at the far end of the street
    cy = o.get("church_y", 34.0)
    stone = mat("evf_stone_m", tex="evf_stone.png", tile=1.6, rough=0.85)
    slab("church_nave", -6.0, 6.0, cy, cy + 10, 0, 9.0, stone)
    slab("church_tower", -2.2, 2.2, cy - 2.0, cy + 2.2, 0, 19.0, stone)
    cyl("church_spire", 2.4, 9.0, (0, cy + 0.1, 23.5), mat("evf_slate", (0.25, 0.26, 0.28), rough=0.6), seg=4, r2=0.05, rot=(0, 0, 45))
    cyl("church_clock", 0.9, 0.08, (0, cy - 2.05, 14.0), mat("evf_clock_face", (0.9, 0.88, 0.8), rough=0.6), seg=20, rot=(90, 0, 0))
    quad("belfry", 1.2, 2.2, (0, cy - 2.04, 16.8), mat("evf_dark_glass", (0.05, 0.05, 0.06), rough=0.15, spec=0.7), rot=(90, 0, 0))
    # the gas lamp still lit, the cart, papers in the gutter, a bucket left on a step
    gx, gy = o.get("gas_lamp", (2.6, 4.5))
    iron = mat("w1_black_iron", (0.06, 0.06, 0.06), rough=0.4, metal=0.5)
    cyl("lamp_post", 0.06, 3.2, (gx, gy, 1.6), iron, seg=8)
    # the lantern: smoky glass panes in an iron frame round a glowing mantle (it used to be one solid glowing block,
    # a pure white box after the film pass), the ladder bar under it
    cyl("lamp_head", 0.2, 0.42, (gx, gy, 3.4), mat("evf_gas_glass2", (0.75, 0.7, 0.6), emit=(1.0, 0.82, 0.55), emit_strength=o.get("gas_e", 0.35),
                                                    rough=0.15, alpha=0.45), seg=4, r2=0.26)
    ball("lamp_mantle", 0.045, (gx, gy, 3.36), mat("evf_gas_mantle", (1, 0.9, 0.7), emit=(1.0, 0.85, 0.6), emit_strength=o.get("mantle_e", 5.0)),
         subdiv=1, scale=(1, 1, 1.4))
    for k in range(4):
        a_ = math.radians(45 + 90 * k)
        tube("lamp_bar", (gx + 0.2 * math.cos(a_), gy + 0.2 * math.sin(a_), 3.19), (gx + 0.26 * math.cos(a_), gy + 0.26 * math.sin(a_), 3.61), 0.012, iron, seg=4)
    cyl("lamp_base", 0.2, 0.04, (gx, gy, 3.18), iron, seg=4, r2=0.2, rot=(0, 0, 0))
    cyl("lamp_cap", 0.3, 0.12, (gx, gy, 3.68), iron, seg=4, r2=0.05)
    box("lamp_ladder_bar", (0.7, 0.04, 0.04), (gx, gy, 3.0), iron)
    light("gas_light", "POINT", (gx, gy, 3.35), (1.0, 0.8, 0.5), o.get("gas_light", 120.0), size=0.15)
    cx_, cy_, cyaw = o.get("cart", (0.5, 9.5, 18))
    dray("cart", cx_, cy_, yaw=cyaw)
    paper = mat("evf_paper_ord", tex="evf_paper_orders.png", uv_fixed=True, rough=0.9)
    for k in range(6):
        quad("gutter_paper", 0.3, 0.4, (random.choice((-2.0, 2.0)) + random.uniform(-0.15, 0.15), random.uniform(0, 14), 0.01 + 0.001 * k), paper,
             rot=(0, 0, random.uniform(0, 180)))
    # a sheet of newspaper tumbling down the road toward us
    tumble = quad("tumbling_paper", 0.35, 0.45, (0, 0, 0), paper, rot=(0, 0, 0))
    tumble.rotation_mode = "XYZ"
    for f in range(1, n + 1):
        t = f / 30.0
        tumble.location = (0.4 + 0.3 * math.sin(t * 1.3), 12.0 - t * 1.6, 0.05 + 0.25 * abs(math.sin(t * 2.2)))
        tumble.rotation_euler = (t * 2.0, math.sin(t * 1.7) * 0.8, t * 0.9)
        tumble.keyframe_insert("location", frame=f)
        tumble.keyframe_insert("rotation_euler", frame=f)
    # dawn: a low sun from the far end of the street into the mist, the sky behind the church
    quad("dawn_sky", 140.0, 50.0, (0.0, 60.0, 18.0), mat("evf_sky_dawn_m", tex="evf_sky_dawn.png", uv_fixed=True, tex_emit=True,
                                                          emit_strength=o.get("sky_e", 1.2), rough=1.0), rot=(90, 0, 0))
    light("dawn_sun", "SUN", (0, 0, 10), (1.0, 0.78, 0.55), o.get("sun", 2.5), rot=(-78, 0, o.get("sun_yaw", 12)))
    light("street_fill", "AREA", (0.0, -3.0, 4.0), (0.82, 0.86, 0.95), o.get("fill", 160.0), size=5.0, rot=(50, 0, 0), shadow=False)
    W1.extra_lights(o.get("lights", []))
    volume_box("street_mist", (-3.5, 3.5, -6, 46, 0.0, 6.0), o.get("mist", 0.035), color=(0.92, 0.9, 0.86), anis=0.5, noise_scale=0.4,
               drift=(0.4, -0.6, 0.0))
    volume_box("far_haze", (-20, 20, 30, 60, 0.0, 30.0), o.get("haze", 0.02), color=(0.92, 0.9, 0.86), anis=0.3, noise_scale=0.1,
               drift=(0.2, 0.0, 0.0))
    return {"floor": 0.0}


SETS = {"ev_hold": set_ev_hold, "ev_tentlab": set_ev_tentlab, "ev_checkpoint": set_ev_checkpoint, "ev_serumlab": set_ev_serumlab, "ev_church": set_ev_church, "ev_riot": set_ev_riot, "ev_hq": set_ev_hq, "ev_graves": set_ev_graves, "ev_inoculation": set_ev_inoculation, "ev_lasttrench": set_ev_lasttrench, "ev_farmhouse": set_ev_farmhouse, "ev_lighthouse": set_ev_lighthouse, "ev_schoolroom": set_ev_schoolroom, "ev_street": set_ev_street}
