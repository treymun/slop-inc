"""Retarget clips from one Meshy rig onto another inside Blender (used by the 1919 trench films: the soldier gets the
patients' animation clips without new Meshy requests).

All Meshy auto-rigs share the same 24-bone skeleton and an A-pose rest, so each bone's rotation is transferred as a
delta from rest in armature space: target_pose = (source_pose * source_rest^-1) * target_rest. Child bone heads follow
the target's own bone lengths; only the hips carry the source's root motion, scaled by the hip height ratio.
"""

import bpy
from mathutils import Matrix, Vector


def _hierarchy(arm):
    out = []

    def walk(b):
        out.append(b.name)
        for c in b.children:
            walk(c)
    for b in arm.data.bones:
        if b.parent is None:
            walk(b)
    return out


def _new_action(name, arm):
    act = bpy.data.actions.new(name)
    try:
        slot = act.slots.new(id_type="OBJECT", name=arm.name)
        layer = act.layers.new("rt")
        strip = layer.strips.new(type="KEYFRAME")
        cb = strip.channelbag(slot, ensure=True)
        return act, cb.fcurves, slot
    except AttributeError:
        return act, act.fcurves, None


def retarget(tgt, src_path, clips, prefix="RT_"):
    """Import `src_path`, copy the named clips onto armature `tgt` as new actions `prefix + clip`, then delete the
    source objects and actions. Returns {clip: new_action_name}."""
    sc = bpy.context.scene
    before_obj = set(bpy.data.objects)
    before_act = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=src_path)
    new = [o for o in bpy.data.objects if o not in before_obj]
    src = next(o for o in new if o.type == "ARMATURE")
    src_actions = [a for a in bpy.data.actions if a not in before_act]
    if src.animation_data:
        for t in list(src.animation_data.nla_tracks):
            src.animation_data.nla_tracks.remove(t)
    src.animation_data_create()
    order = [n for n in _hierarchy(tgt) if n in src.pose.bones]
    t_rest = {n: tgt.data.bones[n].matrix_local.copy() for n in order}
    s_rest = {n: src.data.bones[n].matrix_local.copy() for n in order}
    hip = order[0]
    k = t_rest[hip].translation.z / max(1e-6, s_rest[hip].translation.z)
    out = {}
    keep_frame = sc.frame_current
    for clip in clips:
        sa = next((a for a in src_actions if clip.lower() in a.name.lower()), None)
        if sa is None:
            raise KeyError(f"{clip} not in {src_path}: {[a.name for a in src_actions]}")
        src.animation_data.action = sa
        try:
            src.animation_data.action_slot = sa.slots[0]
        except Exception:
            pass
        f0, f1 = int(round(sa.frame_range[0])), int(round(sa.frame_range[1]))
        act, fcs, slot = _new_action(prefix + clip, tgt)
        series = {n: {"q": [], "l": []} for n in order}
        frames = list(range(f0, f1 + 1))
        for f in frames:
            sc.frame_set(f)
            pose = {}
            for n in order:
                sb = src.pose.bones[n]
                d = sb.matrix.to_quaternion() @ s_rest[n].to_quaternion().inverted()
                rot = d @ t_rest[n].to_quaternion()
                b = tgt.data.bones[n]
                if b.parent is not None and b.parent.name in pose:
                    rel = t_rest[b.parent.name].inverted() @ t_rest[n]
                    chain = pose[b.parent.name] @ rel
                    head = chain.translation
                else:
                    chain = t_rest[n]
                    head = t_rest[n].translation + (sb.matrix.translation - s_rest[n].translation) * k
                m = Matrix.LocRotScale(head, rot, Vector((1, 1, 1)))
                pose[n] = m
                basis = chain.inverted() @ m
                series[n]["q"].append(basis.to_quaternion())
                series[n]["l"].append(basis.translation.copy())
        for n in order:
            qs = series[n]["q"]
            for i in range(1, len(qs)):          # keep quaternion signs continuous
                if qs[i].dot(qs[i - 1]) < 0:
                    qs[i].negate()
            for idx in range(4):
                fc = fcs.new(f'pose.bones["{n}"].rotation_quaternion', index=idx)
                fc.keyframe_points.add(len(frames))
                co = []
                for f, q in zip(frames, qs):
                    co += [f, q[idx]]
                fc.keyframe_points.foreach_set("co", co)
                fc.update()
            if n == hip:
                for idx in range(3):
                    fc = fcs.new(f'pose.bones["{n}"].location', index=idx)
                    fc.keyframe_points.add(len(frames))
                    co = []
                    for f, l in zip(frames, series[n]["l"]):
                        co += [f, l[idx]]
                    fc.keyframe_points.foreach_set("co", co)
                    fc.update()
        out[clip] = act.name
    sc.frame_set(keep_frame)
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    for a in src_actions:
        bpy.data.actions.remove(a)
    return out
