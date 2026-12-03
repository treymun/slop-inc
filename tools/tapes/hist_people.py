"""Rigged crowds for the modern real-event tapes (tape_sets_hist.py): every person you can make out is one of the
Meshy characters (art_src/tapes/anims: home_*, office_*, gown_*), never a hand-built figure.

A tape's spec lists a few rigged "source" people as extras (their own clip, root and timing). A set builder's "post"
then calls crowd(), which, in order:
  1. adds IK gestures to the sources (clapping, cheering, filming with a phone, pointing, shading the eyes ...), with
     targets in each person's own frame (right / forward / up) relative to their head or chest, sampled per frame;
  2. bakes those reaches into the actions (clones drop constraints) in a single pass over the frames;
  3. puts props in hands / on faces (phones with lit screens, face masks, eclipse glasses, flags);
  4. clones each source many times (armature copy + linked meshes + everything parented to its bones), each clone
     with its own place, turn, height, a time offset (so no two move in unison), optional root path, and one of a
     set of clothing / skin / hair variants painted into copies of the source's texture by body region.

Everything is deterministic (seeded). Person-local offsets are (right, forward, up) in metres; a person faces -Y
before their root's yaw, so their right is -X.
"""

import math
import os
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import tape_lib as _TL
from tape_lib import box, cyl, mat, quad

FPS = 30

# ------------------------------------------------------------------------------------------------ palettes
TOPS = [(0.82, 0.82, 0.8), (0.08, 0.1, 0.22), (0.55, 0.08, 0.08), (0.12, 0.3, 0.55), (0.06, 0.06, 0.07),
        (0.42, 0.45, 0.22), (0.75, 0.55, 0.2), (0.45, 0.62, 0.8), (0.6, 0.25, 0.4), (0.25, 0.25, 0.27),
        (0.85, 0.75, 0.6), (0.18, 0.4, 0.3), (0.9, 0.5, 0.45), (0.35, 0.2, 0.12)]
LEGS = [(0.12, 0.16, 0.3), (0.06, 0.06, 0.07), (0.32, 0.29, 0.22), (0.2, 0.25, 0.4), (0.42, 0.38, 0.3),
        (0.22, 0.22, 0.24), (0.55, 0.52, 0.45)]
HAIRS = [(0.03, 0.025, 0.02), (0.1, 0.06, 0.035), (0.2, 0.12, 0.06), (0.42, 0.3, 0.15), (0.55, 0.53, 0.5),
         (0.05, 0.04, 0.03)]
SKINS = [(1.0, 1.0, 1.0), (0.92, 0.86, 0.8), (0.78, 0.66, 0.56), (0.6, 0.47, 0.38), (0.42, 0.31, 0.24),
         (1.04, 0.98, 0.92)]

REGIONS = {
    "top": ("Spine", "Spine01", "Spine02", "LeftShoulder", "RightShoulder", "LeftArm", "RightArm"),
    "fore": ("LeftForeArm", "RightForeArm"),
    "hips": ("Hips",),
    "legs": ("LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"),
    "feet": ("LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase", "LeftToe_End", "RightToe_End"),
    "head": ("Head", "head_end", "headfront", "neck"),
    "hands": ("LeftHand", "RightHand"),
}
# where bare skin may be, per character (the face, neck and hands always)
SKIN_OK = {"office": {"head", "hands", "fore"}, "home": {"head", "hands", "feet"},
           "gown": {"head", "hands", "fore", "legs"}, "soldier": {"head", "hands"}}


def _frames():
    return _TL.FRAMES


def _scene():
    return bpy.context.scene


def smooth_noise(t, seed, freq):
    return noise.noise(Vector((t * freq, seed * 7.31, seed * 1.7)))


def keyed(keys, f, default=0.0, smooth=True):
    if not keys:
        return default
    if f <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= f <= b:
            u = (f - a) / max(1e-6, b - a)
            if smooth:
                u = u * u * (3 - 2 * u)
            if isinstance(va, (list, tuple)):
                return [x + (y - x) * u for x, y in zip(va, vb)]
            return va + (vb - va) * u
    return keys[-1][1]


def _empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    _TL.col().objects.link(e)
    e.location = loc
    return e


# ------------------------------------------------------------------------------------------------ people
def people():
    """{name: (root, armature, meshes)} for everyone tape_scene built: "patient", "extra0", ... (not clones)."""
    out = {}
    for ob in bpy.data.objects:
        if ob.type == "EMPTY" and ob.name.endswith("_root") and not ob.name.endswith("_croot"):
            arm = next((c for c in ob.children if c.type == "ARMATURE"), None)
            if arm is not None:
                out[ob.name[:-5]] = (ob, arm, [c for c in arm.children if c.type == "MESH"])
    return out


def char_of(spec, name):
    """The character kind (office / home / gown) of a person, from the spec."""
    if name == "patient":
        return spec.get("char", "office")
    i = int(name[5:])
    return spec.get("extras", [])[i].get("char", spec.get("char", "office"))


def _yaw_of(root):
    return root.matrix_world.to_euler().z


def local_vec(yaw, r, f, u):
    """Person-local (right, forward, up) -> world vector (the person faces -Y before yaw)."""
    v = Vector((-r, -f, u))
    v.rotate(Matrix.Rotation(yaw, 3, "Z"))
    return v


def sample(names, bones, frames):
    """Per-frame world positions of `bones` (heads; "X_tail" = bone tail) for each person, in one pass over the frames."""
    ppl = people()
    sc = _scene()
    out = {n: {b: [] for b in bones} for n in names}
    yaws = {n: [] for n in names}
    for f in range(1, frames + 1):
        sc.frame_set(f)
        for n in names:
            root, arm, _ = ppl[n]
            mw = arm.matrix_world
            for b in bones:
                if b.endswith("_tail"):
                    out[n][b].append(mw @ arm.pose.bones[b[:-5]].tail)
                else:
                    out[n][b].append(mw @ arm.pose.bones[b].head)
            yaws[n].append(_yaw_of(root))
    return out, yaws


def _fix_arm_lengths(arm):
    """IK needs real arm bone lengths (the glTF import gives tails ~100x too long): put each tail on the child's head,
    keeping direction and roll (as tape_scene.add_reaches does; harmless to repeat)."""
    vl = bpy.context.view_layer
    for o in list(bpy.context.selected_objects):
        o.select_set(False)
    vl.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for side in ("Left", "Right"):
        for b, child in ((f"{side}Shoulder", f"{side}Arm"), (f"{side}Arm", f"{side}ForeArm"), (f"{side}ForeArm", f"{side}Hand")):
            eb, ec = arm.data.edit_bones.get(b), arm.data.edit_bones.get(child)
            if eb and ec:
                roll = eb.roll
                d = (eb.tail - eb.head).normalized()
                eb.tail = eb.head + d * (ec.head - eb.head).length
                eb.roll = roll
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.select_set(False)


# ------------------------------------------------------------------------------------------------ gestures
# a gesture: {"kind": ..., "keys": [[frame, influence], ...], "hz": rate, "amp": size, "seed": n, "hand": "R"|"L"|"both"}
#   up      both hands above the head (cheering), pumping at hz
#   fist    one hand punching the air (hand "R" default)
#   clap    hands meeting in front of the chest at hz (claps per second)
#   film    a phone held up in front of the face (one hand, or "both" = landscape)
#   phone   a phone held low in front of the chest, looking down at it
#   point   an arm out and up toward "dir" (person-local right, forward, up)
#   wave    one hand up, waving side to side
#   shade   a hand flat over the eyes (looking into the sun)
#   at      hold a hand at "off" (person-local) from "bone" (default Head), optional "wob" amplitude
#   cover   both hands to the face / mouth (shock)
def _targets(g, side, f, smp, yaw, frames):
    """World target for one hand of a gesture at frame f (1-based)."""
    sgn = 1.0 if side == "R" else -1.0
    head = smp["Head"][f - 1]
    chest = smp["Spine02"][f - 1]
    t = f / FPS
    seed = g.get("seed", 0)
    hz = g.get("hz", 2.0)
    amp = g.get("amp", 1.0)
    k = g["kind"]
    if k == "up":
        ph = math.sin(2 * math.pi * hz * t + seed + (0.0 if side == "R" else 0.6))
        return head + local_vec(yaw, sgn * 0.2 * g.get("spread", 1.0), 0.08 + 0.04 * ph, 0.42 + 0.07 * ph * amp)
    if k == "fist":
        ph = max(0.0, math.sin(2 * math.pi * hz * t + seed))
        return head + local_vec(yaw, sgn * 0.16, 0.12, 0.3 + 0.18 * ph * amp)
    if k == "clap":
        ph = 0.5 + 0.5 * math.cos(2 * math.pi * hz * t + seed)       # 1 = hands apart, 0 = together
        return chest + local_vec(yaw, sgn * (0.015 + 0.11 * ph * amp), 0.3, 0.1 + g.get("lift", 0.0))
    if k == "film":
        wob = smooth_noise(t, 50 + seed, 0.7) * 0.02
        lift = keyed(g["lift_keys"], f) if g.get("lift_keys") else g.get("lift", 0.0)
        if g.get("hand") == "both":
            return head + local_vec(yaw, sgn * 0.075, 0.36, -0.02 + wob + lift)
        return head + local_vec(yaw, 0.06, 0.37, 0.0 + wob + lift)
    if k == "phone":
        return chest + local_vec(yaw, sgn * 0.05, 0.3, 0.05)
    if k == "point":
        d = Vector(keyed(g["dir_keys"], f) if g.get("dir_keys") else g.get("dir", (0.3, 1.0, 0.6))).normalized()
        sh = smp["RightArm" if side == "R" else "LeftArm"][f - 1]
        return sh + local_vec(yaw, d.x * 0.6, d.y * 0.6, d.z * 0.6)
    if k == "wave":
        ph = math.sin(2 * math.pi * hz * t + seed)
        return head + local_vec(yaw, sgn * (0.28 + 0.12 * ph * amp), 0.1, 0.32)
    if k == "shade":
        return head + local_vec(yaw, sgn * 0.02, 0.14, 0.06)
    if k == "relax":
        # arms hanging easy at the sides (or "pockets": hands in front of the hips), swaying a little
        sh = smp["RightArm" if side == "R" else "LeftArm"][f - 1]
        sw = smooth_noise(t, 64 + seed + (0 if side == "R" else 5), 0.5) * 0.03
        if g.get("pockets"):
            return sh + local_vec(yaw, sgn * -0.02, 0.1 + sw, -0.5)
        return sh + local_vec(yaw, sgn * 0.07, 0.03 + sw, -0.56)
    if k == "cover":
        return head + local_vec(yaw, sgn * 0.04, 0.13, -0.08)
    if k == "at":
        o = g["off"] if (side == "R" or "off_l" not in g) else g["off_l"]
        rr = o[0] if (side == "R" or "off_l" in g) else -o[0]
        p = smp[g.get("bone", "Head")][f - 1] + local_vec(yaw, rr, o[1], o[2])
        if g.get("wob"):
            p = p + Vector((smooth_noise(t, 60 + seed, 1.1), smooth_noise(t, 61 + seed, 1.1),
                            smooth_noise(t, 62 + seed, 1.3))) * g["wob"]
        return p
    raise KeyError(k)


def _hands(g):
    h = g.get("hand")
    if g["kind"] in ("up", "clap", "cover", "relax") and h is None:
        return ["R", "L"]
    if h == "both":
        return ["R", "L"]
    return [h or "R"]


def add_gestures(plan, frames):
    """plan: {person: [gesture, ...]}. Adds keyed IK reaches (influence keyed, overlapping gestures blended by their
    keys) on each person's forearms. A hand's reaches are combined into one target per frame: the gesture with the
    highest influence wins (cross-faded by influence)."""
    names = [n for n, gs in plan.items() if gs]
    if not names:
        return
    smp, yaws = sample(names, ["Head", "Spine02", "RightArm", "LeftArm", "RightHand", "LeftHand"], frames)
    ppl = people()
    sc = _scene()
    for n in names:
        root, arm, _ = ppl[n]
        _fix_arm_lengths(arm)
        for side in ("R", "L"):
            gs = [g for g in plan[n] if side in _hands(g)]
            if not gs:
                continue
            bone = "RightForeArm" if side == "R" else "LeftForeArm"
            pb = arm.pose.bones[bone]
            tgt = _empty(f"{n}_ik_{side}")
            c = pb.constraints.new("IK")
            c.name = "hp_ik"
            c.target = tgt
            c.chain_count = 2
            c.use_tail = True
            c.use_stretch = False
            pol = _empty(f"{n}_pole_{side}")
            c.pole_target = pol
            c.pole_angle = math.radians(-90 if side == "R" else -90)
            sgn = 1.0 if side == "R" else -1.0
            hand_key = "RightHand" if side == "R" else "LeftHand"
            for f in range(1, frames + 1):
                yaw = yaws[n][f - 1]
                ws = [max(0.0, min(1.0, keyed(g.get("keys", [[0, 1.0]]), f))) for g in gs]
                # "base" gestures (relaxed arms) fill in only what the others leave
                top_ = max([w_ for g, w_ in zip(gs, ws) if not g.get("base")] or [0.0])
                ws = [w_ * (1.0 - top_) if g.get("base") else w_ for g, w_ in zip(gs, ws)]
                tot = sum(ws)
                if tot < 1e-4:
                    p = smp[n][hand_key][f - 1]
                    infl = 0.0
                else:
                    p = Vector()
                    for g, w in zip(gs, ws):
                        p += _targets(g, side, f, smp[n], yaw, frames) * (w / tot)
                    infl = min(1.0, max(ws))
                    jit = gs[ws.index(max(ws))].get("jitter", 0.006)
                    t = f / FPS
                    p = p + Vector((smooth_noise(t, 70 + len(n), 9.0), smooth_noise(t, 80 + len(n), 9.0),
                                    smooth_noise(t, 90, 11.0))) * jit
                tgt.location = p
                tgt.keyframe_insert("location", frame=f)
                c.influence = infl
                c.keyframe_insert("influence", frame=f)
                # elbow pole: out to the side, behind and below the shoulder
                sh = smp[n]["RightArm" if side == "R" else "LeftArm"][f - 1]
                pol.location = sh + local_vec(yaw, sgn * 0.45, -0.35, -0.45)
                pol.keyframe_insert("location", frame=f)
    sc.frame_set(1)


def bake(names, frames):
    """Bake every listed person's constrained pose (IK reaches) into a fresh action and drop the constraints, in one
    pass over the frames (clones copy actions, not constraints)."""
    ppl = people()
    arms = [ppl[n][1] for n in names if n in ppl and any(pb.constraints for pb in ppl[n][1].pose.bones)]
    if not arms:
        return
    sc = _scene()
    vals = {a.name: {pb.name: [] for pb in a.pose.bones} for a in arms}
    for f in range(1, frames + 1):
        sc.frame_set(f)
        for a in arms:
            d = vals[a.name]
            for pb in a.pose.bones:
                d[pb.name].append(a.convert_space(pose_bone=pb, matrix=pb.matrix, from_space="POSE", to_space="LOCAL").copy())
    for a in arms:
        for pb in a.pose.bones:
            for c in list(pb.constraints):
                pb.constraints.remove(c)
        act = bpy.data.actions.new(a.name + "_hpbake")
        slot = act.slots.new(id_type="OBJECT", name=a.name)
        cb = act.layers.new("bake").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
        for bname, ms in vals[a.name].items():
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
            for dp, arr, nn in (("location", locs, 3), ("rotation_quaternion", rots, 4), ("scale", scls, 3)):
                for i in range(nn):
                    fc = cb.fcurves.new(f'pose.bones["{bname}"].{dp}', index=i)
                    fc.keyframe_points.add(frames)
                    co = []
                    for f in range(frames):
                        co += [f + 1, arr[f][i]]
                    fc.keyframe_points.foreach_set("co", co)
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
                    fc.update()
        a.animation_data.action = act
        try:
            a.animation_data.action_slot = slot
        except Exception:
            pass
    sc.frame_set(1)


# ------------------------------------------------------------------------------------------------ props
def _bone_parent(ob, arm, bone, f=1):
    """Parent ob to a pose bone keeping its current world matrix (taken at frame f)."""
    sc = _scene()
    sc.frame_set(f)
    bpy.context.view_layer.update()
    wm = ob.matrix_world.copy()
    pb = arm.pose.bones[bone]
    mb = arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    ob.matrix_parent_inverse = mb.inverted()
    ob.matrix_world = wm
    return ob


def _emit(name, col, strength):
    m = bpy.data.materials.get(name)
    if m:
        return m
    return mat(name, col, emit=col, emit_strength=strength)


def phone(arm, tag, f, hand="RightHand", screen=(0.75, 0.82, 0.95), strength=1.6, landscape=False):
    """A smartphone in the hand (posed as at frame f), its lit screen turned to the person's eyes."""
    sc = _scene()
    sc.frame_set(f)
    bpy.context.view_layer.update()
    pb = arm.pose.bones[hand]
    wrist = arm.matrix_world @ pb.head
    tip = arm.matrix_world @ pb.tail
    d = tip - wrist
    p = wrist + (d.normalized() * 0.075 if d.length > 1e-4 else Vector())
    head = arm.matrix_world @ arm.pose.bones["Head"].head
    fwd = (head + Vector((0, 0, 0.08)) - p).normalized()
    rot = fwd.to_track_quat("Y", "Z").to_matrix().to_4x4()
    w, h = (0.15, 0.072) if landscape else (0.072, 0.15)
    body = box(f"hp_phone_{tag}", (w, 0.009, h), (0, 0, 0), mat("hp_phone_case", (0.03, 0.03, 0.035), rough=0.4))
    scr = quad(f"hp_phone_scr_{tag}", w * 0.88, h * 0.9, (0, 0.0055, 0),
               _emit(f"hp_phscr_{tuple(screen)}_{strength}", tuple(screen), strength), rot=(-90, 0, 0))
    scr.parent = body
    body.matrix_world = Matrix.Translation(p) @ rot
    return _bone_parent(body, arm, hand, f)


def camera(arm, tag, f, hand="RightHand", flash=False):
    """A press photographer's black SLR in the hand (posed as at frame f): body toward the face, lens pointing away;
    flash: a speedlight on top. Returns the body (the flash head is its child "hp_cam_flash_<tag>")."""
    sc = _scene()
    sc.frame_set(f)
    bpy.context.view_layer.update()
    pb = arm.pose.bones[hand]
    wrist = arm.matrix_world @ pb.head
    tip = arm.matrix_world @ pb.tail
    d = tip - wrist
    p = wrist + (d.normalized() * 0.06 if d.length > 1e-4 else Vector())
    head = arm.matrix_world @ arm.pose.bones["Head"].head
    fwd = (p - head - Vector((0, 0, 0.08)))
    fwd.z *= 0.3
    fwd.normalize()
    rot = fwd.to_track_quat("Y", "Z").to_matrix().to_4x4()
    blk = mat("hp_cam_black", (0.025, 0.025, 0.028), rough=0.45, spec=0.5)
    body = box(f"hp_cam_{tag}", (0.14, 0.08, 0.1), (0, 0, 0), blk)
    lens = cyl(f"hp_cam_lens_{tag}", 0.036, 0.13, (0, 0.1, 0), blk, seg=10, rot=(90, 0, 0))
    lens.parent = body
    if flash:
        fh = box(f"hp_cam_flash_{tag}", (0.07, 0.05, 0.11), (0, 0.0, 0.11), blk)
        fh.parent = body
    body.matrix_world = Matrix.Translation(p) @ rot
    return _bone_parent(body, arm, hand, f)


def face_mask(arm, tag, meshes=None, col=(0.62, 0.74, 0.86), f=1):
    """A pleated surgical / KN95 face mask over the nose and mouth, curved round the face, on the Head bone."""
    sc = _scene()
    sc.frame_set(f)
    bpy.context.view_layer.update()
    hb = arm.pose.bones["Head"]
    he = arm.pose.bones.get("head_end")
    hf = arm.pose.bones.get("headfront")
    h = arm.matrix_world @ hb.head
    up = ((arm.matrix_world @ he.head) - h).normalized() if he else Vector((0, 0, 1))
    fwd = ((arm.matrix_world @ hf.head) - h) if hf else Vector((0, -1, 0))
    fwd = (fwd - up * fwd.dot(up)).normalized()
    side = fwd.cross(up)
    # a curved strip: 7 columns round the lower face, 3 rows
    verts, faces = [], []
    r, cols_, rows_ = 0.085, 7, 3
    for j in range(rows_):
        z = -0.035 + j * 0.035          # from under the chin to the bridge of the nose (head bone origin ~ the jaw)
        for i in range(cols_):
            a = math.radians(-70 + 140 * i / (cols_ - 1))
            rr = r * (0.92 if j != 1 else 1.0)
            verts.append(side * (math.sin(a) * rr) + fwd * (math.cos(a) * rr * 1.05) + up * z)
    for j in range(rows_ - 1):
        for i in range(cols_ - 1):
            a = j * cols_ + i
            faces.append((a, a + 1, a + cols_ + 1, a + cols_))
    me = bpy.data.meshes.new(f"hp_mask_{tag}")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ob = bpy.data.objects.new(f"hp_mask_{tag}", me)
    _TL.col().objects.link(ob)
    me.materials.append(mat(f"hp_mask_{tuple(col)}", tuple(col), rough=0.92))
    so = ob.modifiers.new("solid", "SOLIDIFY")
    so.thickness = 0.006
    ob.location = h + up * 0.075 + fwd * 0.012
    return _bone_parent(ob, arm, "Head", f)


def glasses(arm, tag, f=1, col=(0.02, 0.02, 0.02)):
    """Eclipse viewing glasses (a dark card band across the eyes) on the Head bone."""
    sc = _scene()
    sc.frame_set(f)
    bpy.context.view_layer.update()
    hb = arm.pose.bones["Head"]
    he = arm.pose.bones.get("head_end")
    hf = arm.pose.bones.get("headfront")
    h = arm.matrix_world @ hb.head
    up = ((arm.matrix_world @ he.head) - h).normalized() if he else Vector((0, 0, 1))
    fwd = ((arm.matrix_world @ hf.head) - h) if hf else Vector((0, -1, 0))
    fwd = (fwd - up * fwd.dot(up)).normalized()
    side = fwd.cross(up)
    rot = Matrix((side, fwd, up)).transposed().to_4x4()
    ob = box(f"hp_eclglass_{tag}", (0.15, 0.01, 0.042), (0, 0, 0), mat(f"hp_eclglass_{tuple(col)}", col, rough=0.35, spec=0.6))
    ob.matrix_world = Matrix.Translation(h + up * 0.15 + fwd * 0.1) @ rot
    return _bone_parent(ob, arm, "Head", f)


def hand_flag(arm, tag, f, m, hand="RightHand", w=0.9, h=0.6, pole=1.1):
    """A small hand flag on a stick held up in the fist (cloth quad with a band material `m`)."""
    sc = _scene()
    sc.frame_set(f)
    bpy.context.view_layer.update()
    pb = arm.pose.bones[hand]
    wrist = arm.matrix_world @ pb.head
    stick = cyl(f"hp_flagstick_{tag}", 0.012, pole, wrist + Vector((0, 0, pole / 2 - 0.15)), mat("hp_stick", (0.35, 0.26, 0.16), rough=0.7), seg=5)
    cloth = quad(f"hp_flag_{tag}", w, h, wrist + Vector((w / 2 + 0.01, 0, pole - 0.15 - h / 2)), m, rot=(90, 0, 0))
    cloth.parent = stick
    cloth.matrix_parent_inverse = stick.matrix_world.inverted()
    return _bone_parent(stick, arm, hand, f)


# ------------------------------------------------------------------------------------------------ clothes variants
def _image_node(mt):
    if not mt or not mt.use_nodes:
        return None
    for n in mt.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and any(l.to_socket.name == "Base Color" or l.to_node.type == "MIX" for l in n.outputs[0].links):
            return n
    return None


def _raster(mask, pts):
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
        e = -0.03
        mask[ya:yb + 1, xa:xb + 1] |= (a >= e) & (b >= e) & (c >= e)


_MASKS = {}


def region_masks(meshes):
    """{image name: (image, {region: bool mask HxW})}: which body region (by the bones its faces follow) each texel
    belongs to. Cached per image (clones and variants share them)."""
    breg = {b: r for r, bones in REGIONS.items() for b in bones}
    res = {}
    for m in meshes:
        me = m.data
        uvl = me.uv_layers.active
        if uvl is None:
            continue
        imgs = {}
        for i, mt in enumerate(me.materials):
            tn = _image_node(mt)
            if tn is not None:
                imgs[i] = tn.image
        todo = {i: im for i, im in imgs.items() if im.name not in _MASKS}
        if todo:
            gname = {g.index: g.name for g in m.vertex_groups}
            # the waist: what follows the Hips bone above it is shirt / top, below it trousers / skirt
            arm = m.parent
            hb = arm.data.bones.get("Hips") if arm is not None and arm.type == "ARMATURE" else None
            waist = (arm.matrix_world @ hb.head_local).z + 0.03 if hb else None
            mw = m.matrix_world
            vreg = []
            for v in me.vertices:
                acc = {}
                for g in v.groups:
                    r = breg.get(gname.get(g.group))
                    if r:
                        acc[r] = acc.get(r, 0.0) + g.weight
                rr = max(acc, key=acc.get) if acc else None
                if rr == "hips" and waist is not None:
                    rr = "top" if (mw @ v.co).z > waist else "legs"
                vreg.append(rr)
            uvs = np.empty(len(uvl.data) * 2, np.float32)
            uvl.data.foreach_get("uv", uvs)
            uvs = uvs.reshape(-1, 2)
            new = {im.name: (im, {}) for im in todo.values()}
            for poly in me.polygons:
                im = todo.get(poly.material_index)
                if im is None:
                    continue
                regs = [vreg[i] for i in poly.vertices]
                r = max(set(regs), key=regs.count)
                if r is None:
                    continue
                W, H = im.size
                mk = new[im.name][1].setdefault(r, np.zeros((H, W), bool))
                _raster(mk, [(uvs[li][0] * W - 0.5, uvs[li][1] * H - 0.5) for li in poly.loop_indices])
            _MASKS.update(new)
        for im in imgs.values():
            res[im.name] = _MASKS[im.name]
    return res


def _grow(mk):
    s = mk.copy()
    s[1:, :] |= mk[:-1, :]
    s[:-1, :] |= mk[1:, :]
    s[:, 1:] |= mk[:, :-1]
    s[:, :-1] |= mk[:, 1:]
    return s


def paint_image(im, regions, char, v, name):
    """A recoloured copy of `im`: v = {"top": rgb, "fore": rgb|None, "legs": rgb, "hips": rgb|None, "feet": rgb|None,
    "hair": rgb|None, "skin": rgb multiplier|None}. Shading kept (each texel keeps its brightness relative to the
    region's mean)."""
    W, H = im.size
    px = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(H, W, 4)
    r_, g_, b_ = px[..., 0], px[..., 1], px[..., 2]
    mx = np.maximum(np.maximum(r_, g_), b_)
    mn = np.minimum(np.minimum(r_, g_), b_)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    lum = 0.3 * r_ + 0.59 * g_ + 0.11 * b_
    skin_col = (r_ >= g_) & (g_ >= b_ * 0.85) & (sat > 0.12) & (sat < 0.75) & (mx > 0.16) & ((r_ - b_) > 0.06)
    ok = SKIN_OK.get(char, {"head", "hands"})
    allr = {k: _grow(m_) for k, m_ in regions.items()}
    skin = np.zeros((H, W), bool)
    for rn, mk in allr.items():
        if rn in ok:
            skin |= mk & skin_col
    out = px.copy()

    def put(sel, col, lo=0.62, hi=1.35):
        if col is None or not sel.any():
            return
        k = np.clip(lum[sel] / max(1e-3, float(np.median(lum[sel]))), lo, hi)
        for ci in range(3):
            out[..., ci][sel] = np.clip(col[ci] * k, 0, 1)

    cloth = ~skin
    top = v.get("top")
    put(allr.get("top", np.zeros((H, W), bool)) & cloth, top)
    put(allr.get("fore", np.zeros((H, W), bool)) & cloth, v.get("fore", top))
    legs = v.get("legs")
    put(allr.get("legs", np.zeros((H, W), bool)) & cloth, legs)
    put(allr.get("hips", np.zeros((H, W), bool)) & cloth, v.get("hips", legs))
    put(allr.get("feet", np.zeros((H, W), bool)) & cloth, v.get("feet"))
    if v.get("hair") is not None and "head" in allr:
        hair = allr["head"] & ~skin & (lum < 0.32)
        put(hair, v["hair"], 0.7, 1.4)
    if v.get("skin") is not None:
        s = v["skin"]
        for ci in range(3):
            out[..., ci][skin] = np.clip(px[..., ci][skin] * s[ci], 0, 1)
    im2 = bpy.data.images.new(name, W, H, alpha=True)     # (Image.copy() would reload the full-size original)
    try:
        im2.colorspace_settings.name = im.colorspace_settings.name
    except Exception:
        pass
    im2.pixels.foreach_set(out.ravel())
    im2.update()
    return im2


def random_variant(r, style="casual"):
    """A random outfit: style casual / smart / dress / fan_<rgb...> handled by callers through "top"."""
    v = {"top": r.choice(TOPS), "legs": r.choice(LEGS), "hair": r.choice(HAIRS) if r.random() < 0.7 else None,
         "skin": r.choice(SKINS)}
    if style == "smart":
        v["top"] = r.choice([(0.82, 0.82, 0.8), (0.55, 0.65, 0.8), (0.8, 0.8, 0.85), (0.08, 0.09, 0.14), (0.2, 0.2, 0.22)])
        v["legs"] = r.choice([(0.08, 0.08, 0.1), (0.15, 0.15, 0.18), (0.25, 0.25, 0.28)])
    v["feet"] = r.choice([(0.05, 0.05, 0.05), (0.2, 0.13, 0.08), (0.8, 0.8, 0.8)])
    return v


def make_variants(name, char, outfits, tag):
    """Material sets for a person: one per outfit (list of variant dicts). Returns [[material per slot] per mesh]."""
    ppl = people()
    root, arm, meshes = ppl[name]
    masks = region_masks(meshes)
    res = []
    for k, v in enumerate(outfits):
        per_mesh = []
        for m in meshes:
            slots = []
            for ms in m.material_slots:
                mt = ms.material
                tn = _image_node(mt)
                if tn is None or tn.image.name not in masks:
                    slots.append(mt)
                    continue
                im, regs = masks[tn.image.name]
                im2 = paint_image(im, regs, char, v, f"{tag}_v{k}_{im.name}")
                mt2 = mt.copy()
                mt2.name = f"{tag}_v{k}_{mt.name}"
                for n in mt2.node_tree.nodes:
                    if n.type == "TEX_IMAGE" and n.image == im:
                        n.image = im2
                slots.append(mt2)
            per_mesh.append(slots)
        res.append(per_mesh)
    return res


def apply_variant(meshes, var):
    for m, slots in zip(meshes, var):
        for i, mt in enumerate(slots):
            if i < len(m.material_slots):
                m.material_slots[i].link = "OBJECT"
                m.material_slots[i].material = mt


# ------------------------------------------------------------------------------------------------ clones
def clone(name, items, variants=None, seed=0, hide_source=False):
    """Duplicate a person at other places. items: [{"pos": (x, y[, z]), "yaw": deg (added to the source's), "shift":
    frames (delays its copy of the action; negative = ahead), "scale": s, "var": variant index, "path": [[f, (x, y, z)],
    ...] world positions keyed over time (replaces pos), "yaw_keys": [[f, deg], ...]}]. z defaults to the source's.
    Returns [(croot, armature, meshes)]."""
    sc = _scene()
    sc.frame_set(1)
    bpy.context.view_layer.update()
    root, arm, meshes = people()[name]
    attached = [o for o in bpy.data.objects if o.parent == arm and o.parent_type == "BONE"]
    R0 = root.matrix_world.copy()
    R0i = R0.inverted()
    yaw0 = R0.to_euler().z
    acts = {}
    r = random.Random(seed)
    made = []
    base_act = arm.animation_data.action
    # the source's root motion (in-place correction, keyed hops or slides), sampled so each clone can follow it with
    # its own time shift (clones are not parented to the source's root)
    nf = _frames()
    rad = root.animation_data.action if root.animation_data else None
    if rad is not None:
        fcs = {(fc.data_path, fc.array_index): fc for fc in _TL._fcurves(rad)}

        def root_at(f):
            f = min(max(f, 0), nf + 1)
            loc = Vector([fcs[("location", i)].evaluate(f) if ("location", i) in fcs else root.location[i] for i in range(3)])
            rz = fcs[("rotation_euler", 2)].evaluate(f) if ("rotation_euler", 2) in fcs else root.rotation_euler.z
            return Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, "Z")
    else:
        def root_at(f):
            return R0
    for k, it in enumerate(items):
        cr = _empty(f"{name}_c{k}_croot")
        s = it.get("scale", 1.0)
        shift = int(it.get("shift", 0))

        def want(pos, yaw_d):
            z = pos[2] if len(pos) > 2 else R0.translation.z
            return Matrix.Translation(Vector((pos[0], pos[1], z))) @ Matrix.Rotation(yaw0 + math.radians(yaw_d), 4, "Z") @                 Matrix.Diagonal((s, s, s, 1.0))
        if rad is not None or it.get("path") or it.get("yaw_keys"):
            for f in range(0, nf + 2):
                pos = keyed(it["path"], f, it.get("pos")) if it.get("path") else it["pos"]
                yd = keyed(it["yaw_keys"], f, it.get("yaw", 0.0)) if it.get("yaw_keys") else it.get("yaw", 0.0)
                mw = root_at(f - shift) @ R0i @ want(pos, yd)
                lo, q, sc_ = mw.decompose()
                cr.location = lo
                cr.rotation_euler = q.to_euler("XYZ", cr.rotation_euler)     # continuous (no 360 flips under motion blur)
                cr.scale = sc_
                cr.keyframe_insert("location", frame=f)
                cr.keyframe_insert("rotation_euler", frame=f)
                cr.keyframe_insert("scale", frame=f)
        else:
            cr.matrix_world = want(it["pos"], it.get("yaw", 0.0))
        a2 = arm.copy()
        _TL.col().objects.link(a2)
        a2.parent = cr
        a2.matrix_parent_inverse = arm.matrix_parent_inverse.copy()
        a2.matrix_basis = arm.matrix_basis.copy()
        for pb in a2.pose.bones:
            for c in list(pb.constraints):
                pb.constraints.remove(c)
        if shift and base_act is not None:
            if shift not in acts:
                act = base_act.copy()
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
        for m in meshes:
            m2 = m.copy()
            _TL.col().objects.link(m2)
            m2.parent = a2
            m2.matrix_parent_inverse = m.matrix_parent_inverse.copy()
            for md in m2.modifiers:
                if md.type == "ARMATURE":
                    md.object = a2
            m2.hide_render = False
            objs.append(m2)
        for o in attached:
            o2 = o.copy()
            _TL.col().objects.link(o2)
            o2.parent = a2
            o2.parent_type = "BONE"
            o2.parent_bone = o.parent_bone
            o2.matrix_parent_inverse = o.matrix_parent_inverse.copy()
            for ch in o.children:
                c2 = ch.copy()
                _TL.col().objects.link(c2)
                c2.parent = o2
                c2.matrix_parent_inverse = ch.matrix_parent_inverse.copy()
        if variants:
            vi = it.get("var", r.randrange(len(variants)))
            apply_variant(objs, variants[vi % len(variants)])
        made.append((cr, a2, objs))
    if hide_source:
        for m in meshes:
            m.hide_render = True
        for o in attached:
            o.hide_render = True
            for ch in o.children:
                ch.hide_render = True
    return made


# ------------------------------------------------------------------------------------------------ the whole thing
def crowd(spec, plan, frames=None):
    """plan: {person: {"gestures": [...], "props": [("phone", {...}), ("mask", {}), ("glasses", {}), ("flag", {...})],
    "outfits": n | [variant, ...], "outfit_style": "casual", "self_var": index | None, "clones": [items],
    "hide": bool, "seed": n}}. Order: gestures, bake, props, variants, clones. Returns {person: [clones]}."""
    frames = frames or _frames()
    if os.environ.get("HP_DEBUG"):
        ppl = people()
        for f in (1, frames // 2, frames):
            _scene().frame_set(f)
            for n in plan:
                root, arm, _ = ppl[n]
                print("HPDBG", f, n, " ".join(f"{b}={tuple(round(c, 2) for c in (arm.matrix_world @ arm.pose.bones[b].head))}"
                                              for b in ("Hips", "LeftUpLeg", "LeftLeg", "LeftFoot", "Head") if b in arm.pose.bones))
    add_gestures({n: p.get("gestures", []) for n, p in plan.items()}, frames)
    bake(list(plan.keys()), frames)
    ppl = people()
    out = {}
    for n, p in plan.items():
        root, arm, meshes = ppl[n]
        for i, (kind, kw) in enumerate(p.get("props", [])):
            kw = dict(kw)
            shown = kw.pop("shown", None)        # [[frame, 0|1], ...]: the prop comes and goes (glasses taken off)
            ob = None
            if kind == "phone":
                ob = phone(arm, f"{n}_{i}", kw.pop("f", 40), **kw)
            elif kind == "mask":
                ob = face_mask(arm, f"{n}_{i}", **kw)
            elif kind == "glasses":
                ob = glasses(arm, f"{n}_{i}", **kw)
            elif kind == "camera":
                ob = camera(arm, f"{n}_{i}", kw.pop("f", 40), **kw)
            elif kind == "flag":
                ob = hand_flag(arm, f"{n}_{i}", kw.pop("f", 1), kw.pop("m"), **kw)
            if shown and ob is not None:
                for q in [ob] + list(ob.children_recursive):
                    for fr, v in shown:
                        q.hide_render = q.hide_viewport = not v
                        q.keyframe_insert("hide_render", frame=fr)
                        q.keyframe_insert("hide_viewport", frame=fr)
        char = char_of(spec, n)
        r = random.Random(p.get("seed", 0))
        outs = p.get("outfits", 0)
        if isinstance(outs, int):
            outs = [random_variant(r, p.get("outfit_style", "casual")) for _ in range(outs)]
            if p.get("outfit_fn"):
                outs = [p["outfit_fn"](r, v) for v in outs]
        var = make_variants(n, char, outs, f"hp_{n}") if outs else None
        if var and p.get("self_var") is not None:
            apply_variant(meshes, var[p["self_var"] % len(var)])
        out[n] = clone(n, p.get("clones", []), var, seed=p.get("seed", 0), hide_source=p.get("hide", False)) if p.get("clones") else []
    _scene().frame_set(1)
    if os.environ.get("HP_DEBUG"):
        dg = bpy.context.evaluated_depsgraph_get()
        _scene().frame_set(int(os.environ.get("HP_DEBUG_F", "100")))
        for n, lst in out.items():
            obs = [m for m in people()[n][2]] + [m for (_, _, ms) in lst[:2] for m in ms]
            for m in obs:
                ev = m.evaluated_get(bpy.context.evaluated_depsgraph_get())
                pts = [ev.matrix_world @ Vector(c) for c in ev.bound_box]
                lo = [round(min(p[i] for p in pts), 2) for i in range(3)]
                hi = [round(max(p[i] for p in pts), 2) for i in range(3)]
                print("HPBOX", n, m.name, len(lst), lo, hi, m.hide_render)
        _ = dg
        _scene().frame_set(1)
    return out
