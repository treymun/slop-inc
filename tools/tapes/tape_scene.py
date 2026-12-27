"""Build and render one found-footage symptom tape (raw 320x240 frames + meta.json for the VHS pass).

Run:  blender -b -P tools/tapes/tape_scene.py -- <tapes.json> <tape_id|all> [--preview] [--still N]
  --preview   render 8 spread-out frames into <frames>/<id>/preview_*.png (fast check of framing)
  --still N   render only frame N
Output: art_src/tapes/frames/<id>/0001.png ... + meta.json (per-frame energy, events, head screen position)
"""

import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tape_lib as L  # noqa: E402
import tape_sets as S  # noqa: E402
import tape_props as P  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
SPEC_PATH = os.path.abspath(ARGS[0])
WHICH = ARGS[1]
PREVIEW = "--preview" in ARGS
STILL = int(ARGS[ARGS.index("--still") + 1]) if "--still" in ARGS else None
ROOT = os.path.abspath(os.path.join(os.path.dirname(SPEC_PATH), "..", ".."))
SRC = os.path.join(ROOT, "art_src", "tapes")
L.TEX_DIR = os.path.join(SRC, "tex")
SPEC = json.load(open(SPEC_PATH, encoding="utf-8"))
FPS = SPEC.get("fps", 30)
RES = SPEC.get("res", [320, 240])
FRAMES_DIR = SPEC.get("frames_dir", "frames")   # the 1919 films render to frames_1919 (same tape ids as the VHS set)

SKIN_BONES = {
    "gown": ["Head", "neck", "LeftArm", "RightArm", "LeftForeArm", "RightForeArm", "LeftHand", "RightHand", "LeftLeg",
             "RightLeg", "LeftUpLeg", "RightUpLeg"],
    "home": ["Head", "neck", "LeftHand", "RightHand", "LeftFoot", "RightFoot"],
    "office": ["Head", "neck", "LeftForeArm", "RightForeArm", "LeftHand", "RightHand"],
    "soldier": ["Head", "neck", "LeftHand", "RightHand"],
}
TINTS = {"pale": (0.80, 0.84, 0.86), "flush": (0.95, 0.28, 0.22), "jaundice": (0.80, 0.70, 0.28),
         "grey": (0.55, 0.58, 0.6), "green": (0.62, 0.74, 0.5)}
PATTERNS = {"rash": ("mask_rash.png", (0.62, 0.06, 0.06), 5.0), "lesion": ("mask_lesion.png", (0.28, 0.02, 0.05), 4.0),
            "necro": ("mask_necro.png", (0.05, 0.05, 0.03), 2.5), "veins": ("mask_veins.png", (0.12, 0.06, 0.22), 3.0)}


# ---------------------------------------------------------------------------------------------- scene setup
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    L.reset_cache()
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.film_transparent = False
    sc.render.filter_size = 1.0
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    ee = sc.eevee
    for k, v in (("taa_render_samples", 16), ("use_raytracing", True), ("use_shadows", True),
                 ("use_fast_gi", True), ("fast_gi_distance", 1.5), ("use_gtao", True), ("gtao_distance", 0.6)):
        try:
            setattr(ee, k, v)
        except Exception:
            pass
    # per-spec-file Eevee overrides (tapes.json top-level "eevee"; the 1919 spec has none, so the films keep the
    # settings above). Keys: eevee props, "rt.<name>" = ray_tracing_options, "render.<name>" = render settings.
    # TAPE_EEVEE='{"key": value}' layers test overrides on top.
    over = dict(SPEC.get("eevee", {}))
    over.update(json.loads(os.environ.get("TAPE_EEVEE") or "{}"))
    for k, v in over.items():
        tgt = ee
        if k.startswith("rt."):
            tgt, k = ee.ray_tracing_options, k[3:]
        elif k.startswith("render."):
            tgt, k = sc.render, k[7:]
        setattr(tgt, k, v)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    return sc


# ---------------------------------------------------------------------------------------------- character
def import_char(path, prefix=None):
    """Import a Meshy character glb. `prefix` renames the clips it brings (extra characters), so two imports never
    share an action name. Returns (armature, meshes, {original clip name: action name})."""
    before = set(bpy.data.objects)
    before_a = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    for o in new:
        if o.type == "MESH" and o.name.lower().startswith("icosphere"):
            bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == arm]
    if arm.animation_data:
        for t in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(t)
        arm.animation_data.action = None
    acts = {}
    for a in [a for a in bpy.data.actions if a not in before_a]:   # list first: renaming reorders bpy.data.actions
        orig = a.name.split(".")[0]
        if prefix:
            a.name = prefix + a.name
        acts[orig] = a.name
    return arm, meshes, acts


def find_action(name):
    for a in bpy.data.actions:          # exact first: "retarget_clip" must not pick up "RT0_retarget_clip"
        if a.name == name:
            return a
    for a in bpy.data.actions:
        if name.lower() in a.name.lower():
            return a
    raise KeyError(f"no action like {name}: {[a.name for a in bpy.data.actions]}")


def resolve_clips(arm, clips, own, retarget_from=None, prefix="RT"):
    """Map each clip segment to an action on `arm`. A segment may name another glb ("src"): its clip is retargeted
    onto this rig (tape_retarget; the same rig retargets to itself exactly). `retarget_from` does that for every
    segment without a "src" (1919 soldier). `own` maps this character's native clip names to action names."""
    import tape_retarget as RT
    out = [dict(c) for c in clips]
    groups = {}
    for c in out:
        s = c.get("src") or retarget_from
        if s:
            groups.setdefault(s, set()).add(c["clip"])
    ren = {}
    for i, (s, names) in enumerate(sorted(groups.items())):
        got = RT.retarget(arm, os.path.join(SRC, "anims", s), sorted(names), prefix=f"{prefix}{i}_")
        for k, v in got.items():
            ren[(s, k)] = v
    for c in out:
        s = c.get("src") or retarget_from
        if s:
            c["clip"] = ren[(s, c["clip"])]
        else:
            hit = next((v for k, v in own.items() if k == c["clip"]), None) or \
                next((v for k, v in own.items() if c["clip"].lower() in v.lower()), None)
            if hit:
                c["clip"] = hit
    return out


def channel_map(action):
    out = {}
    for fc in L._fcurves(action):
        out[(fc.data_path, fc.array_index)] = fc
    return out


def segment_time(segs, f):
    """Scene frame f (1-based) -> list of (weight, seg, action_time, loop_index)."""
    res = []
    t = 0.0
    for i, s in enumerate(segs):
        a0, a1, sp, loops = s["from"], s["to"], s.get("speed", 1.0), s.get("loops", 1)
        hold0 = s.get("hold", 0)
        span = (a1 - a0) / sp
        length = hold0 + span * loops
        start = t
        t += length
        local = f - 1 - start
        is_last = i == len(segs) - 1
        if local < 0:
            continue
        if local >= length and not is_last:
            continue
        if local < hold0:
            at, k = a0, 0
        else:
            q = (local - hold0) * sp
            k = int(q // (a1 - a0))
            if k >= loops:
                at, k = a1, loops - 1
            else:
                at = a0 + (q % (a1 - a0))
        res.append((s, at, k, local))
    if not res:
        s = segs[0]
        return [(1.0, s, s["from"], 0)]
    # crossfade from the previous segment for the first few frames of a new one
    cur = res[-1]
    xf = cur[0].get("blend", 6)
    if len(segs) > 1 and cur[3] < xf and segs.index(cur[0]) > 0:
        prev = segs[segs.index(cur[0]) - 1]
        w = cur[3] / max(1, xf)
        return [(1.0 - w, prev, prev["to"], prev.get("loops", 1) - 1), (w, cur[0], cur[1], cur[2])]
    return [(1.0, cur[0], cur[1], cur[2])]


def bake_animation(arm, segs, frames):
    """Bake the clip segments into one action on a per-frame basis (speed, holds, loops, crossfades)."""
    acts = {s["clip"]: find_action(s["clip"]) for s in segs}
    maps = {k: channel_map(a) for k, a in acts.items()}
    keys = set()
    for m in maps.values():
        keys |= set(m.keys())
    act = bpy.data.actions.new("tape_anim")
    slot = act.slots.new(id_type="OBJECT", name=arm.name)
    layer = act.layers.new("bake")
    strip = layer.strips.new(type="KEYFRAME")
    cb = strip.channelbag(slot, ensure=True)
    # quaternion channels are blended per bone, everything else linearly
    by_path = {}
    for (dp, idx) in keys:
        by_path.setdefault(dp, set()).add(idx)
    loops_info = []
    for dp, idxs in by_path.items():
        idxs = sorted(idxs)
        n = max(idxs) + 1
        vals = [[0.0] * frames for _ in range(n)]
        for f in range(1, frames + 1):
            parts = segment_time(segs, f)
            acc = [0.0] * n
            ref = None
            for (w, s, at, k) in parts:
                m = maps[s["clip"]]
                v = [m[(dp, i)].evaluate(at) if (dp, i) in m else (1.0 if (dp.endswith("quaternion") and i == 0) or dp.endswith("scale") else 0.0)
                     for i in range(n)]
                if dp.endswith("rotation_quaternion"):
                    if ref is None:
                        ref = v
                    elif sum(a * b for a, b in zip(ref, v)) < 0:
                        v = [-x for x in v]
                for i in range(n):
                    acc[i] += w * v[i]
            if dp.endswith("rotation_quaternion"):
                ln = math.sqrt(sum(x * x for x in acc)) or 1.0
                acc = [x / ln for x in acc]
            for i in range(n):
                vals[i][f - 1] = acc[i]
        for i in range(n):
            fc = cb.fcurves.new(dp, index=i)
            fc.keyframe_points.add(frames)
            co = []
            for f in range(frames):
                co += [f + 1, vals[i][f]]
            fc.keyframe_points.foreach_set("co", co)
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
            fc.update()
    arm.animation_data_create()
    arm.animation_data.action = act
    try:
        arm.animation_data.action_slot = slot
    except Exception:
        pass
    return act


def crunch_texture(meshes, size=256):
    imgs = []
    for m in meshes:
        for ms in m.material_slots:
            mt = ms.material
            if not mt or not mt.use_nodes:
                continue
            bsdf = mt.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                L._sock(bsdf, "Roughness").default_value = 0.78
                try:
                    L._sock(bsdf, "Specular IOR Level").default_value = 0.22
                except KeyError:
                    pass
                L._sock(bsdf, "Metallic").default_value = 0.0
            for n in mt.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    if n.image.size[0] > size:
                        n.image.scale(size, size)
                    n.interpolation = "Closest"
                    imgs.append((mt, n))
                # Meshy refine textures sometimes come with a metallic/roughness map: neutralise it
                if n.type == "TEX_IMAGE" and n.image and any(l.to_socket.name in ("Metallic", "Roughness") for l in n.outputs[0].links):
                    for l in list(n.outputs[0].links):
                        mt.node_tree.links.remove(l)
    return imgs


def lowpoly_char(arm, meshes, opts):
    """Match the PS1 patients: collapse-decimate the rest mesh (above the Armature modifier, so the reduced
    topology is fixed and deforms cleanly), crunch the texture harder and cut its palette so a detailed
    Meshy texture reads like the patients' flat, chunky ones. opts: {"ratio": 0.45, "tex": 128, "levels": 18}."""
    ratio = float(opts.get("ratio", 0.45))
    for m in meshes:
        dec = m.modifiers.new("lowpoly", "DECIMATE")
        dec.decimate_type = "COLLAPSE"
        dec.ratio = ratio
        dec.use_collapse_triangulate = True
        # Decimate first: the armature then deforms the reduced mesh (no per-frame re-collapse, no popping)
        idx = m.modifiers.find("lowpoly")
        if idx > 0:
            try:
                m.modifiers.move(idx, 0)
            except Exception:
                with bpy.context.temp_override(object=m, active_object=m):
                    bpy.ops.object.modifier_move_to_index(modifier="lowpoly", index=0)
        for poly in m.data.polygons:
            poly.use_smooth = bool(opts.get("smooth", True))
    levels = int(opts.get("levels", 18))
    size = int(opts.get("tex", 128))
    for m in meshes:
        for ms in m.material_slots:
            mt = ms.material
            if not mt or not mt.use_nodes:
                continue
            for n in mt.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and n.image.size[0] > 0:
                    im = n.image
                    if im.size[0] > size:
                        im.scale(size, size)
                    px = np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4)
                    px[:, :3] = np.round(px[:, :3] * (levels - 1)) / (levels - 1)
                    im.pixels[:] = px.ravel().tolist()
                    im.update()
                    n.interpolation = "Closest"


def brodie_helmet(arm, meshes, opts):
    """1919: a low-poly WWI Brodie ("soup bowl") helmet on the Head bone, wide brim and shallow crown, sized
    from the head so it covers the generated helmet. opts: {"color": [r, g, b], "scale": 1.0, "drop": 0.0}."""
    head = arm.data.bones.get("Head")
    if head is None:
        return None
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    # Head vertices (mostly weighted to Head) in rest pose, world space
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
    crown_pts = [p for p in pts if p.z > top - span * 0.30]
    cx = sum(p.x for p in crown_pts) / len(crown_pts)
    cy = sum(p.y for p in crown_pts) / len(crown_pts)
    r_head = max(max(math.hypot(p.x - cx, p.y - cy) for p in crown_pts), 0.08)
    sc_ = float(opts.get("scale", 1.0))
    brim_r = r_head * 1.62 * sc_
    crown_r = r_head * 1.14 * sc_
    crown_h = span * 0.25 * sc_
    base_z = top - crown_h * 0.86 + float(opts.get("drop", 0.0))   # crown top just above the generated helmet
    seg = 12
    verts, faces = [], []
    # brim: outer ring (slightly turned down), inner ring
    for i in range(seg):
        a = 2 * math.pi * i / seg
        verts.append((brim_r * math.cos(a), brim_r * math.sin(a), -crown_h * 0.08))
    for i in range(seg):
        a = 2 * math.pi * i / seg
        verts.append((crown_r * math.cos(a), crown_r * math.sin(a), 0.0))
    # crown: a shallow two-ring bowl and a top cap
    for i in range(seg):
        a = 2 * math.pi * i / seg
        verts.append((crown_r * 0.88 * math.cos(a), crown_r * 0.88 * math.sin(a), crown_h * 0.80))
    verts.append((0.0, 0.0, crown_h))
    top_i = len(verts) - 1
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((i, j, seg + j, seg + i))                 # brim
        faces.append((seg + i, seg + j, 2 * seg + j, 2 * seg + i))  # crown side
        faces.append((2 * seg + i, 2 * seg + j, top_i))         # cap
    me = bpy.data.meshes.new("brodie")
    me.from_pydata(verts, [], faces)
    me.update()
    for poly in me.polygons:
        poly.use_smooth = False
    ob = bpy.data.objects.new("brodie", me)
    bpy.context.scene.collection.objects.link(ob)
    sol = ob.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = 0.008
    col = tuple(opts.get("color", (0.085, 0.090, 0.055))) + (1.0,)
    mat = bpy.data.materials.new("brodie_mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    L._sock(bsdf, "Base Color").default_value = col
    L._sock(bsdf, "Roughness").default_value = 0.95
    try:
        L._sock(bsdf, "Specular IOR Level").default_value = 0.05
    except KeyError:
        pass
    me.materials.append(mat)
    ob.location = (cx, cy, base_z)
    bpy.context.view_layer.update()
    # Follow the Head bone (bone parenting measures from the bone's tail)
    mat_bone = arm.matrix_world @ head.matrix_local @ Matrix.Translation((0, head.length, 0))
    wm = ob.matrix_world.copy()
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = "Head"
    ob.matrix_parent_inverse = mat_bone.inverted()
    ob.matrix_world = wm
    arm.data.pose_position = "POSE"
    bpy.context.view_layer.update()
    return ob


def skin_setup(char, meshes, fx):
    """Build skin-only colour effects (tint / spreading pattern / sweat gloss) into the character material."""
    import numpy as np
    tint = fx.get("tint")
    pattern = fx.get("pattern")
    sweat = fx.get("sweat", 0.0)
    if not (tint or pattern or sweat):
        return
    bones = set(fx.get("skin_bones", SKIN_BONES[char]))
    for m in meshes:
        me = m.data
        gidx = {g.index: g.name for g in m.vertex_groups}
        w = np.zeros(len(me.vertices), np.float32)
        for v in me.vertices:
            s = 0.0
            for g in v.groups:
                if gidx.get(g.group) in bones:
                    s += g.weight
            w[v.index] = min(1.0, s)
        attr = me.color_attributes.new("skinw", "FLOAT_COLOR", "POINT")
        cols = np.repeat(w[:, None], 4, 1)
        cols[:, 3] = 1.0
        attr.data.foreach_set("color", cols.ravel())
        for ms in m.material_slots:
            mt = ms.material
            nt = mt.node_tree
            bsdf = nt.nodes.get("Principled BSDF")
            texn = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and any(
                l.to_socket.name == "Base Color" for l in n.outputs[0].links)), None)
            if texn is None:
                continue
            # skin-colour mask from the texture itself (warm, moderately saturated, not too dark)
            img = texn.image
            W, H = img.size
            px = np.empty(W * H * 4, np.float32)
            img.pixels.foreach_get(px)
            px = px.reshape(H, W, 4)
            r, g, b = px[..., 0], px[..., 1], px[..., 2]
            mx = np.maximum(np.maximum(r, g), b)
            mn = np.minimum(np.minimum(r, g), b)
            sat = (mx - mn) / np.maximum(mx, 1e-4)
            skin = (r >= g) & (g >= b * 0.85) & (sat > 0.10) & (sat < 0.75) & (mx > 0.18) & ((r - b) > 0.06)
            mask = skin.astype(np.float32)
            mimg = bpy.data.images.new(f"skinmask_{m.name}", W, H, float_buffer=False)
            mp = np.stack([mask, mask, mask, np.ones_like(mask)], -1).ravel()
            mimg.pixels.foreach_set(mp)
            mn_ = nt.nodes.new("ShaderNodeTexImage")
            mn_.image = mimg
            mn_.interpolation = "Closest"
            at = nt.nodes.new("ShaderNodeAttribute")
            at.attribute_name = "skinw"
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            nt.links.new(mn_.outputs["Color"], mul.inputs[0])
            nt.links.new(at.outputs["Fac"], mul.inputs[1])
            # inherit UV from the base texture's input if it has one
            if texn.inputs["Vector"].links:
                nt.links.new(texn.inputs["Vector"].links[0].from_socket, mn_.inputs["Vector"])
            col_out = texn.outputs["Color"]
            if tint:
                tc = TINTS[tint] if isinstance(tint, str) else tuple(tint)
                tm = nt.nodes.new("ShaderNodeMath")
                tm.operation = "MULTIPLY"
                nt.links.new(mul.outputs[0], tm.inputs[0])
                amt = fx.get("tint_amt", 0.5)
                tm.inputs[1].default_value = amt if not isinstance(amt, list) else amt[0]
                if isinstance(amt, list):
                    for (fr, v) in amt[1:]:
                        tm.inputs[1].default_value = v
                        tm.inputs[1].keyframe_insert("default_value", frame=fr)
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                mix.blend_type = fx.get("tint_blend", "MIX")
                nt.links.new(tm.outputs[0], L._sock(mix, "Factor", "VALUE"))
                nt.links.new(col_out, L._sock(mix, "A", "RGBA"))
                L._sock(mix, "B", "RGBA").default_value = (*tc, 1.0)
                col_out = L._out(mix, "Result", "RGBA")
            if pattern:
                pf, pcol, tile = PATTERNS[pattern]
                pt = nt.nodes.new("ShaderNodeTexImage")
                pt.image = L.image(pf, closest=False)
                pt.interpolation = "Linear"
                uvn = nt.nodes.new("ShaderNodeUVMap")
                mpn = nt.nodes.new("ShaderNodeMapping")
                L._sock(mpn, "Scale").default_value = (tile, tile, tile)
                nt.links.new(uvn.outputs["UV"], L._sock(mpn, "Vector"))
                nt.links.new(L._out(mpn, "Vector"), pt.inputs["Vector"])
                mr = nt.nodes.new("ShaderNodeMapRange")
                nt.links.new(pt.outputs["Color"], L._sock(mr, "Value", "VALUE"))
                edge = fx.get("pattern_edge", [0.5])
                fmin, fmax = L._sock(mr, "From Min", "VALUE"), L._sock(mr, "From Max", "VALUE")
                fmin.default_value = edge[0]
                fmax.default_value = edge[0] + 0.12
                for (fr, v) in edge[1:]:
                    fmin.default_value = v
                    fmax.default_value = v + 0.12
                    fmin.keyframe_insert("default_value", frame=fr)
                    fmax.keyframe_insert("default_value", frame=fr)
                pm = nt.nodes.new("ShaderNodeMath")
                pm.operation = "MULTIPLY"
                nt.links.new(L._out(mr, "Result", "VALUE"), pm.inputs[0])
                nt.links.new(mul.outputs[0], pm.inputs[1])
                mix2 = nt.nodes.new("ShaderNodeMix")
                mix2.data_type = "RGBA"
                nt.links.new(pm.outputs[0], L._sock(mix2, "Factor", "VALUE"))
                nt.links.new(col_out, L._sock(mix2, "A", "RGBA"))
                L._sock(mix2, "B", "RGBA").default_value = (*pcol, 1.0)
                col_out = L._out(mix2, "Result", "RGBA")
                if pattern == "lesion":
                    rr = nt.nodes.new("ShaderNodeMath")
                    rr.operation = "MULTIPLY_ADD"
                    nt.links.new(pm.outputs[0], rr.inputs[0])
                    rr.inputs[1].default_value = -0.55
                    rr.inputs[2].default_value = 0.78
                    nt.links.new(rr.outputs[0], L._sock(bsdf, "Roughness"))
            nt.links.new(col_out, L._sock(bsdf, "Base Color"))
            if sweat:
                sm = nt.nodes.new("ShaderNodeMath")
                sm.operation = "MULTIPLY_ADD"
                nt.links.new(mul.outputs[0], sm.inputs[0])
                sm.inputs[1].default_value = -0.6 * sweat
                sm.inputs[2].default_value = 0.78
                nt.links.new(sm.outputs[0], L._sock(bsdf, "Roughness"))
                try:
                    L._sock(bsdf, "Specular IOR Level").default_value = 0.22 + 0.5 * sweat
                except KeyError:
                    pass


# ---------------------------------------------------------------------------------------------- per-frame sampling
BONES_TRACKED = ("Head", "headfront", "head_end", "neck", "Hips", "Spine02", "LeftHand", "RightHand", "LeftForeArm",
                 "RightForeArm", "LeftArm", "RightArm")


def sample_bones(arm, frames):
    sc = bpy.context.scene
    out = {b: [] for b in BONES_TRACKED}
    mats = {b: [] for b in BONES_TRACKED}
    for f in range(1, frames + 1):
        sc.frame_set(f)
        for b in BONES_TRACKED:
            pb = arm.pose.bones.get(b)
            if pb is None:
                continue
            mw = arm.matrix_world @ pb.matrix
            out[b].append((arm.matrix_world @ pb.head).copy())
            mats[b].append(mw.copy())
    return out, mats


def mouth_points(bp):
    """Approximate mouth position + facing direction per frame from Head/headfront/head_end."""
    res = []
    for h, hf, he in zip(bp["Head"], bp["headfront"] or bp["Head"], bp["head_end"]):
        up = (he - h)
        up = up.normalized() if up.length > 1e-5 else Vector((0, 0, 1))
        fwd = (hf - h)
        fwd = fwd - up * fwd.dot(up)
        fwd = fwd.normalized() if fwd.length > 1e-5 else Vector((0, -1, 0))
        mouth = h + up * 0.045 + fwd * 0.085
        res.append((mouth, fwd, up))
    return res


# ---------------------------------------------------------------------------------------------- effects
def particle_mat(kind):
    # spec top-level "particle_emit" scales the droplets' glow: the 1919 film pass opens up the exposure in the dark and
    # glowing droplets came out as fireflies / bokeh orbs
    pe = SPEC.get("particle_emit", 1.0)
    if kind == "droplet":
        return L.mat("p_droplet", (0.85, 0.9, 0.85), rough=0.15, emit=(0.8, 0.85, 0.8), emit_strength=0.5 * pe, alpha=0.75 if pe >= 1 else 0.5)
    if kind == "mist":
        return L.mat("p_mist", (0.9, 0.92, 0.9), rough=0.3, emit=(0.9, 0.9, 0.9), emit_strength=0.6 * pe, alpha=0.45 if pe >= 1 else 0.18)
    if kind == "vomit":
        return L.mat("p_vomit", (0.30, 0.26, 0.09), rough=0.2, spec=0.7)
    if kind == "blood":
        return L.mat("p_blood", (0.20, 0.005, 0.01), rough=0.15, spec=0.7)
    if kind == "pus":
        return L.mat("p_pus", (0.85, 0.78, 0.4), rough=0.2, spec=0.6)
    if kind == "sweat":
        return L.mat("p_sweat", (0.8, 0.85, 0.9), rough=0.05, spec=0.9, alpha=0.7)
    if kind == "spore":
        # mould spores: a grey-green dust that catches the light
        return L.mat("p_spore", (0.3, 0.33, 0.24), rough=0.9, emit=(0.4, 0.44, 0.32), emit_strength=0.12, alpha=0.55)
    if kind == "spore_dark":
        # black-mould spores against a pale wall: dark sooty specks
        return L.mat("p_spore_dark", (0.12, 0.13, 0.09), rough=0.95, alpha=0.75)
    if kind == "water":
        return L.mat("p_water", (0.62, 0.6, 0.5), rough=0.1, spec=0.8, emit=(0.4, 0.4, 0.34), emit_strength=0.25, alpha=0.7)
    return L.mat("p_misc", (0.8, 0.8, 0.8))


def spawn_particles(kind, origins, frames, floor_z=0.0, seed=1):
    """origins: list of (frame, pos, vel, radius, life). Ballistic particles keyed per frame, splat on the floor."""
    m = particle_mat(kind)
    r = random.Random(seed)
    meshes = {}
    for i, (f0, p0, v0, rad, life) in enumerate(origins):
        key = round(rad, 3)
        ob = L.ball(f"pt_{kind}_{i}", rad, (0, 0, 0), m, subdiv=1,
                    scale=(1, 1, 1.6) if kind in ("blood", "sweat", "vomit", "water") else (1, 1, 1))
        p = Vector(p0)
        v = Vector(v0)
        g = Vector((0, 0, {"mist": -1.2, "spore": -0.15, "spore_dark": -0.15}.get(kind, -9.8)))
        drag = {"mist": 0.6, "spore": 1.1, "spore_dark": 1.1}.get(kind, 0.12)
        landed = False
        ob.scale = (0, 0, 0)
        ob.keyframe_insert("scale", frame=max(0, f0 - 1))
        for f in range(f0, min(frames + 1, f0 + life) + 1):
            if f == f0:
                ob.scale = (1, 1, 1)
            elif not landed:
                dt = 1.0 / FPS
                v = v + g * dt
                v = v * (1.0 - drag * dt * 4)
                p = p + v * dt
                if p.z <= floor_z + rad * 0.3:
                    p.z = floor_z + rad * 0.3
                    landed = True
                    if kind in ("vomit", "blood", "pus"):
                        ob.scale = (1.8, 1.8, 0.25)
                    else:
                        ob.scale = (0, 0, 0)
            ob.location = p
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
        if kind in ("droplet", "mist", "sweat", "spore", "spore_dark", "water") and not landed:
            ob.scale = (0, 0, 0)
            ob.keyframe_insert("scale", frame=min(frames + 1, f0 + life + 1))
        if ob.animation_data and ob.animation_data.action:
            for fc in L._fcurves(ob.animation_data.action):
                if fc.data_path == "scale":
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"


def spray(kind, events, mouth, frames, count, speed, spread, rad, life, floor_z=0.0, seed=3, down=0.0, dur=1):
    r = random.Random(seed)
    origins = []
    for e in events:
        for k in range(count):
            f = min(frames, e + int(r.random() * dur))
            mp, fwd, up = mouth[min(len(mouth) - 1, f - 1)]
            side = fwd.cross(up)
            d = (fwd + up * (r.uniform(-spread, spread) - down) + side * r.uniform(-spread, spread)).normalized()
            v = d * speed * r.uniform(0.55, 1.15)
            origins.append((f, mp + side * r.uniform(-0.02, 0.02), v, rad * r.uniform(0.6, 1.3), life + r.randint(-4, 6)))
    spawn_particles(kind, origins, frames, floor_z, seed)


def decal(name, tex, loc, size, f_on, f_full, frames, rot=0.0):
    m = L.mat(f"decal_{tex}", (0.62, 0.55, 0.55), tex=tex, uv_fixed=True, tex_alpha=True, rough=0.12, spec=0.8, clip=True)
    ob = L.quad(name, size, size, (loc[0], loc[1], loc[2] + 0.003), m, rot=(0, 0, rot))
    ob.scale = (0.02, 0.02, 1)
    ob.keyframe_insert("scale", frame=max(0, f_on - 1))
    ob.keyframe_insert("scale", frame=f_on)
    ob.scale = (1, 1, 1)
    ob.keyframe_insert("scale", frame=f_full)
    return ob


def lumps(arm, spec, frames):
    """Pulsing / bursting lumps parented to bones. spec: list of dicts {bone, t, out, r, col, pulse, burst}."""
    sc = bpy.context.scene
    sc.frame_set(1)
    bpy.context.view_layer.update()
    made = []
    for i, L_ in enumerate(spec):
        pb = arm.pose.bones[L_["bone"]]
        h = arm.matrix_world @ pb.head
        # glTF-imported bone tails are unreliable: use the first child's head (or the parent direction) instead
        kids = [c for c in pb.children if c.name not in ("headfront",)]
        if kids:
            t = arm.matrix_world @ kids[0].head
        else:
            t = h + (h - arm.matrix_world @ pb.parent.head) * 0.5
        axis = (t - h)
        base = h + axis * L_.get("t", 0.5)
        if os.environ.get("TAPE_DEBUG"):
            print("LUMPDBG", L_["bone"], "h", tuple(round(v, 3) for v in h), "t", tuple(round(v, 3) for v in t),
                  "pbhead", tuple(round(v, 2) for v in pb.head), "mw", [tuple(round(v, 3) for v in r) for r in arm.matrix_world])
        # offsets in the patient's frame: right / forward / up (patient faces -Y before yaw)
        yaw = arm.parent.matrix_world.to_euler().z if arm.parent else 0.0
        fwd = Vector((math.sin(yaw), -math.cos(yaw), 0.0))
        right = Vector((-fwd.y, fwd.x, 0.0)) * -1
        up = Vector((0, 0, 1))
        o = Vector(L_.get("off", (0, 1, 0)))
        d = (right * o.x + fwd * o.y + up * o.z)
        d = d.normalized() if d.length > 1e-6 else fwd
        pos = base + d * L_.get("depth", 0.04)
        colr = L_.get("col", (0.75, 0.42, 0.36))
        colr = tuple(c * 0.8 for c in colr)
        m = L.mat(f"lump_{i}_{colr}", colr, rough=0.42, spec=0.4)
        ob = L.ball(f"lump_{i}", L_["r"], (0, 0, 0), m, subdiv=2, scale=L_.get("scale", (1, 1, 0.8)))
        # orient the lump so its local +Z points out of the body
        rotm = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        world_m = Matrix.Translation(pos) @ rotm
        if L_.get("head_col"):
            hd = L.ball(f"lump_head_{i}", L_["r"] * 0.45, (0, 0, L_["r"] * 0.62), L.mat(f"lumph_{i}", L_["head_col"], rough=0.25),
                        subdiv=1)
            hd.parent = ob
        ob.parent = arm
        ob.parent_type = "BONE"
        ob.parent_bone = L_["bone"]
        bpy.context.view_layer.update()
        ob.matrix_world = world_m
        bpy.context.view_layer.update()
        s0 = Vector(ob.scale)
        pulse = L_.get("pulse", 0.0)
        burst = L_.get("burst")
        for f in range(1, frames + 1):
            k = 1.0 + pulse * math.sin(f / FPS * 2 * math.pi * L_.get("hz", 1.1) + i)
            if L_.get("grow"):
                k *= 0.4 + 0.6 * min(1.0, f / (frames * L_["grow"]))
            if burst and f >= burst:
                k = 1.3 if f < burst + 2 else 0.35
            ob.scale = s0 * k
            ob.keyframe_insert("scale", frame=f)
        if os.environ.get("TAPE_DEBUG"):
            print("LUMP", i, L_["bone"], "want", tuple(round(v, 3) for v in pos), "got",
                  tuple(round(v, 3) for v in ob.matrix_world.translation), "scale", tuple(round(v, 3) for v in ob.matrix_world.to_scale()),
                  "hidden", ob.hide_render, "users", ob.users_collection)
        made.append((ob, pos, d, burst))
    return made


# ---------------------------------------------------------------------------------------------- pose layers
AXES = {"x": Vector((1, 0, 0)), "y": Vector((0, 1, 0)), "z": Vector((0, 0, 1))}
JERK_SHAPE = (0.55, 1.0, 0.8, 0.5, 0.28, 0.14, 0.06)


def _keyed(keys, f, default=0.0, smooth=True):
    """Smoothstep (or linear) between [frame, value] keys (value may be a number or a list)."""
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


def pose_layers(arm, act, spec, frames):
    """Additive bone rotations on top of the baked clip (bone-local axes; Meshy Head: x = nod, y = turn, z = tilt).
    spec keys:
      "pose_add": [{"bones": [..], "axis": "z", "keys": [[frame, deg], ...]}]      keyed offsets (eerie head tilts)
      "jerks": {"frames": [..], "bones": {"Head": deg, "RightArm": deg, ...}, "seed": n}   myoclonic jerks
      "tremor": {"bones": {"RightHand": deg, ...}, "hz": 7, "from": f0}          a fine continuous tremor"""
    from mathutils import Quaternion
    items = spec.get("pose_add", [])
    jerks = spec.get("jerks")
    tremor = spec.get("tremor")
    if not (items or jerks or tremor):
        return
    fcs = {(fc.data_path, fc.array_index): fc for fc in L._fcurves(act)}
    deltas = {}   # bone -> per-frame list of Quaternion

    def acc(bone, f, q):
        lst = deltas.setdefault(bone, [Quaternion() for _ in range(frames)])
        lst[f - 1] = lst[f - 1] @ q

    for it in items:
        ax = AXES[it.get("axis", "z")] if isinstance(it.get("axis", "z"), str) else Vector(it["axis"]).normalized()
        for f in range(1, frames + 1):
            ang = _keyed(it["keys"], f)
            if ang:
                for b in it["bones"]:
                    acc(b, f, Quaternion(ax, math.radians(ang)))
    if jerks:
        r = random.Random(jerks.get("seed", 5))
        for j in jerks.get("frames", []):
            for b, amp in jerks["bones"].items():
                ax = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized()
                a = amp * r.uniform(0.6, 1.2) * (1 if r.random() < 0.5 else -1)
                for k, s in enumerate(JERK_SHAPE):
                    f = j + k
                    if 1 <= f <= frames:
                        acc(b, f, Quaternion(ax, math.radians(a * s)))
    if tremor:
        hz = tremor.get("hz", 7.0)
        f0 = tremor.get("from", 1)
        for bi, (b, amp) in enumerate(tremor["bones"].items()):
            for f in range(max(1, f0), frames + 1):
                t = f / FPS
                ax = Vector((smooth_noise(t, 30 + bi, 0.3), smooth_noise(t, 40 + bi, 0.3), 0.3)).normalized()
                acc(b, f, Quaternion(ax, math.radians(amp * smooth_noise(t, 50 + bi, hz))))
    for b, qs in deltas.items():
        dp = f'pose.bones["{b}"].rotation_quaternion'
        if (dp, 0) not in fcs:
            print("pose_layers: no channel", b)
            continue
        cs = [fcs[(dp, i)] for i in range(4)]
        for k in range(frames):
            q = Quaternion([cs[i].keyframe_points[k].co[1] for i in range(4)]) @ qs[k]
            for i in range(4):
                cs[i].keyframe_points[k].co[1] = q[i]
        for c in cs:
            c.update()


def resolve_point(p, f, bp, mouth):
    """A reach / prop target: [x, y, z] in the world, "mouth" (in front of the lips) or {"bone": name, "off": [x,y,z]}."""
    if isinstance(p, str) and p == "mouth":
        mp, fwd, up = mouth[f - 1]
        return mp + fwd * 0.07 - up * 0.02
    if isinstance(p, dict):
        if p.get("between"):
            # a point along a limb: {"between": ["LeftForeArm", "LeftHand"], "t": 0.5, "off": [x, y, z]}
            a, b = p["between"]
            return bp[a][f - 1].lerp(bp[b][f - 1], p.get("t", 0.5)) + Vector(p.get("off", (0, 0, 0)))
        if p.get("mouth"):
            mp, fwd, up = mouth[f - 1]
            o = p.get("off", (0, 0, 0))
            return mp + fwd * (0.07 + o[1]) + up * (o[2] - 0.02) + fwd.cross(up) * o[0]
        return bp[p["bone"]][f - 1] + Vector(p.get("off", (0, 0, 0)))
    return Vector(p)


def add_reaches(arm, reaches, frames, bp, mouth):
    """IK reaches layered over the clip: the arm chain ending at `bone` (default RightForeArm, so the wrist lands on
    the target) follows keyed targets with keyed influence. reaches: [{"bone", "chain": 2, "keys": [[frame, point,
    influence], ...], "pole": point}] where point is world xyz, "mouth" or {"bone", "off"} (see resolve_point)."""
    sc = bpy.context.scene
    # the glTF import gives the arm bones tails ~100x too long: IK needs real lengths (the tail on the child's head).
    # Direction and roll are kept, so the rest matrices and every baked pose stay exactly the same.
    vl = bpy.context.view_layer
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
    for i, rc in enumerate(reaches):
        tgt = bpy.data.objects.new(f"reach_{i}", None)
        sc.collection.objects.link(tgt)
        pb = arm.pose.bones[rc.get("bone", "RightForeArm")]
        c = pb.constraints.new("IK")
        c.target = tgt
        c.chain_count = rc.get("chain", 2)
        c.use_tail = True
        c.use_stretch = False
        if rc.get("pole"):
            pol = bpy.data.objects.new(f"reach_pole_{i}", None)
            sc.collection.objects.link(pol)
            pol.location = Vector(rc["pole"])
            c.pole_target = pol
            c.pole_angle = math.radians(rc.get("pole_angle", -90))
        keys = rc["keys"]
        for f in range(1, frames + 1):
            # find the surrounding keys; dynamic points (mouth, bones) are evaluated at this frame
            k0 = max([k for k in keys if k[0] <= f], key=lambda k: k[0], default=keys[0])
            k1 = min([k for k in keys if k[0] >= f], key=lambda k: k[0], default=keys[-1])
            u = 0.0 if k1[0] == k0[0] else (f - k0[0]) / (k1[0] - k0[0])
            u = u * u * (3 - 2 * u)
            p = resolve_point(k0[1], f, bp, mouth).lerp(resolve_point(k1[1], f, bp, mouth), u)
            if rc.get("jitter"):
                t = f / FPS
                p = p + Vector((smooth_noise(t, 70 + i, 9.0), smooth_noise(t, 80 + i, 9.0), smooth_noise(t, 90 + i, 11.0))) * rc["jitter"]
            tgt.location = p
            tgt.keyframe_insert("location", frame=f)
            c.influence = k0[2] + (k1[2] - k0[2]) * u
            c.keyframe_insert("influence", frame=f)


# ---------------------------------------------------------------------------------------------- camera
def smooth_noise(t, seed, freq):
    return noise.noise(Vector((t * freq, seed * 7.31, seed * 1.7)))


def build_camera(cs, bp, frames, energy):
    """Handheld camcorder: breathing drift + tremor + flinch on violent frames, look-at with roll, zoom keys."""
    from mathutils import Quaternion
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("camcorder")
    cd.sensor_width = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 60.0
    cam = bpy.data.objects.new("camcorder", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    if cs.get("dof"):
        # "dof": [focus distance (m), f-stop] - a close insert with the background (a face) left soft
        cd.dof.use_dof = True
        cd.dof.focus_distance, cd.dof.aperture_fstop = cs["dof"]
        if cs.get("dof_keys"):
            for (t_, dist) in cs["dof_keys"]:
                cd.dof.focus_distance = dist
                cd.dof.keyframe_insert("focus_distance", frame=int(t_ * FPS) + 1)
    cam.rotation_mode = "QUATERNION"
    p0 = Vector(cs["pos"])
    p1 = Vector(cs.get("pos_end", cs["pos"]))
    t0 = Vector(cs["target"])
    t1 = Vector(cs.get("target_end", cs["target"]))
    follow = cs.get("follow", 0.0)
    fol_bone = cs.get("follow_bone", "Head")
    fol_off = Vector(cs.get("follow_offset", (0, 0, 0)))
    shake = cs.get("shake", 0.010)
    rshake = cs.get("rshake", 0.025)
    flinch = cs.get("flinch", 0.02)
    lens_keys = cs.get("lens", 30)
    if not isinstance(lens_keys, list):
        lens_keys = [[0, lens_keys]]
    seed = cs.get("seed", 1)
    roll_amt = cs.get("roll", 1.5)
    dutch = cs.get("dutch", 0.0)
    jolt = 0.0
    smooth_tgt = None
    prev_q = None
    for f in range(1, frames + 1):
        t = (f - 1) / FPS
        a = (f - 1) / max(1, frames - 1)
        ease = a * a * (3 - 2 * a)
        e = energy[f - 1] if energy else 0.0
        jolt = max(jolt * 0.86, e * flinch)
        breathe = Vector((smooth_noise(t, seed, 0.35), smooth_noise(t, seed + 1, 0.3), smooth_noise(t, seed + 2, 0.4)))
        tremor = Vector((smooth_noise(t, seed + 3, 3.1), smooth_noise(t, seed + 4, 2.7), smooth_noise(t, seed + 5, 3.4)))
        # "pos_keys" / "target_keys": [[seconds, [x, y, z]], ...] eased piecewise (a pan from a prop to a face)
        base_pos = Vector(_keyed(cs["pos_keys"], t)) if cs.get("pos_keys") else p0.lerp(p1, ease)
        pos = base_pos + breathe * shake * 2.2 + tremor * shake * 0.35
        pos += Vector((smooth_noise(t, seed + 9, 9.0), 0, smooth_noise(t, seed + 10, 8.0))) * jolt
        tg = Vector(_keyed(cs["target_keys"], t)) if cs.get("target_keys") else t0.lerp(t1, ease)
        if follow > 0 and bp.get(fol_bone):
            hb = bp[fol_bone][f - 1] + fol_off
            smooth_tgt = hb if smooth_tgt is None else smooth_tgt.lerp(hb, cs.get("follow_lag", 0.12))
            tg = tg.lerp(smooth_tgt, follow)
        tg = tg + Vector((smooth_noise(t, seed + 6, 0.5), smooth_noise(t, seed + 7, 0.45), smooth_noise(t, seed + 8, 0.55))) * rshake
        tg += Vector((smooth_noise(t, seed + 11, 7.0), 0, smooth_noise(t, seed + 12, 6.0))) * jolt * 2.5
        q = (tg - pos).to_track_quat("-Z", "Y")
        roll = math.radians(dutch + roll_amt * smooth_noise(t, seed + 13, 0.4) + 6.0 * jolt * smooth_noise(t, seed + 14, 5.0))
        q = q @ Quaternion((0.0, 0.0, 1.0), roll)
        if prev_q is not None and prev_q.dot(q) < 0:
            q.negate()
        prev_q = q
        cam.location = pos
        cam.rotation_quaternion = q
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        lv = lens_keys[0][1]
        for (ka, kb) in zip(lens_keys, lens_keys[1:]):
            if ka[0] <= t <= kb[0]:
                u = (t - ka[0]) / max(1e-4, kb[0] - ka[0])
                u = u * u * (3 - 2 * u)
                lv = ka[1] + (kb[1] - ka[1]) * u
                break
            if t > kb[0]:
                lv = kb[1]
        cd.lens = lv
        cd.keyframe_insert("lens", frame=f)
    return cam


def head_screen(cam, bp, frames):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    out = []
    for f in range(1, frames + 1):
        sc.frame_set(f)
        c = world_to_camera_view(sc, cam, bp["Head"][f - 1])
        out.append([round(c.x, 4), round(c.y, 4), round(c.z, 3)])
    return out


# ---------------------------------------------------------------------------------------------- tape build
def energy_curve(bp, frames):
    """Per-frame 0..1 'violence' from head + hand speed (used for camera flinch and the VHS tracking pass)."""
    sp = []
    for f in range(frames):
        a = bp["Head"][max(0, f - 1)]
        b = bp["Head"][f]
        h1 = bp["RightHand"][max(0, f - 1)] if bp["RightHand"] else a
        h2 = bp["RightHand"][f] if bp["RightHand"] else b
        v = (b - a).length * FPS + 0.35 * (h2 - h1).length * FPS
        sp.append(v)
    # remove the slow walking component
    out = []
    for f in range(frames):
        lo = sorted(sp[max(0, f - 15):f + 15])[len(sp[max(0, f - 15):f + 15]) // 4]
        out.append(max(0.0, sp[f] - lo))
    mx = max(1e-4, sorted(out)[int(len(out) * 0.97)])
    return [min(1.0, v / mx) for v in out]


def auto_events(energy, thresh=0.6, gap=10):
    ev, last = [], -999
    for f in range(1, len(energy) - 1):
        if energy[f] >= thresh and energy[f] >= energy[f - 1] and energy[f] >= energy[f + 1] and f - last >= gap:
            ev.append(f + 1)
            last = f
    return ev


def setup_character(spec, frames, name, prefix=None):
    """Import, animate and place one character (the patient, or an extra with the same keys): clips (with per-segment
    "src" glbs retargeted), PS1 treatment, pose layers (tilts / jerks / tremor), root motion (inplace, accumulate,
    shiver, sway), skin, IK reaches. Returns (armature, meshes, root, bone positions, bone matrices)."""
    sc = bpy.context.scene
    char = spec["char"]
    arm, meshes, own = import_char(os.path.join(SRC, "anims", spec["glb"]), prefix)
    # 1919: clips the soldier has no Meshy version of are retargeted from a patient's rig ("retarget_from");
    # any segment can also name its own source glb ("src")
    segs = resolve_clips(arm, spec["clips"], own, spec.get("retarget_from"), prefix=(prefix or "") + "RT")
    # 1919 soldier: PS1 low-poly treatment to match the patients
    lp = spec.get("lowpoly", SPEC.get("lowpoly"))
    if lp:
        lowpoly_char(arm, meshes, lp)
    bh = spec.get("brodie", SPEC.get("brodie"))
    if bh:
        brodie_helmet(arm, meshes, bh)
    root = bpy.data.objects.new(f"{name}_root", None)
    sc.collection.objects.link(root)
    arm.parent = root
    base = Vector(spec.get("pos", (0, 0, 0)))
    root.location = base
    root.rotation_euler = (0, 0, math.radians(spec.get("yaw", 0)))
    act = bake_animation(arm, segs, frames)
    pose_layers(arm, act, spec, frames)
    crunch_texture(meshes, spec.get("tex_size", 256))
    skin_setup(char, meshes, spec.get("skin", {}))
    bpy.context.view_layer.update()
    # --- root motion handling (in place / loop accumulation / shiver)
    bp, mats = sample_bones(arm, frames)
    hips = bp["Hips"]
    inplace = spec.get("inplace", 0.0)
    shiver = spec.get("shiver", 0.0)
    sway = spec.get("sway", 0.0)
    accum = [s for s in segs if s.get("accumulate")]
    drift = Vector()
    if accum:
        s = accum[0]
        # world drift per loop, measured from the baked hips path at loop boundaries
        loop_len = (s["to"] - s["from"]) / s.get("speed", 1.0)
        i0 = int(s.get("hold", 0))
        i1 = min(frames - 1, i0 + int(loop_len) - 1)
        drift = hips[i1] - hips[i0]
        drift.z = 0
    if inplace or accum or shiver or sway or spec.get("path"):
        for f in range(1, frames + 1):
            loc = Vector(base)
            if inplace:
                d = hips[f - 1] - hips[0]
                d.z = 0
                loc -= d * inplace
            if accum:
                parts = segment_time(segs, f)
                k = parts[-1][3]
                # "keep": segments after the walk keep the distance walked (the old behaviour snapped back)
                if accum[0].get("keep") and segs.index(parts[-1][1]) > segs.index(accum[0]):
                    k = accum[0].get("loops", 1)
                loc += drift * k
            if shiver:
                t = f / FPS
                loc += Vector((smooth_noise(t, 3, 14.0), smooth_noise(t, 4, 13.0), smooth_noise(t, 5, 15.0) * 0.4)) * shiver
            if sway:
                t = f / FPS
                loc += Vector((smooth_noise(t, 6, 0.55), smooth_noise(t, 7, 0.45), 0)) * sway
            if spec.get("path"):
                # "path": [[frame, [dx, dy, dz]], ...] keyed extra root offset (glide a walker along, lower onto a step);
                # "path_linear": constant speed between keys (an in-place walk cycle glided at its stride speed)
                loc += Vector(_keyed(spec["path"], f, [0, 0, 0], smooth=not spec.get("path_linear")))
            root.location = loc
            root.keyframe_insert("location", frame=f)
        bpy.context.view_layer.update()
        bp, mats = sample_bones(arm, frames)
    if spec.get("show"):
        # "show": [[frame, 0|1], ...] - this person is only in shot between cuts (one actor per pose across a time-lapse)
        for m in meshes:
            for f in range(0, frames + 2):
                v = 1.0
                for (kf, kv) in spec["show"]:
                    if f >= kf:
                        v = kv
                m.hide_render = v < 0.5
                m.keyframe_insert("hide_render", frame=f)
    if spec.get("reach"):
        add_reaches(arm, spec["reach"], frames, bp, mouth_points(bp))
        bpy.context.view_layer.update()
        bp, mats = sample_bones(arm, frames)
        if os.environ.get("TAPE_DEBUG"):
            for i, rc in enumerate(spec["reach"]):
                tg = bpy.data.objects[f"reach_{i}"]
                hb = "RightHand" if "Right" in rc.get("bone", "RightForeArm") else "LeftHand"
                for f in range(1, frames + 1, 10):
                    sc.frame_set(f)
                    print("REACHDBG", f, "target", tuple(round(v, 2) for v in tg.matrix_world.translation),
                          "wrist", tuple(round(v, 2) for v in bp[hb][f - 1]))
    return arm, meshes, root, bp, mats


def build_tape(tid, spec):
    sc = reset()
    frames = spec.get("frames", 150)
    sc.frame_start, sc.frame_end = 1, frames
    L.FRAMES = frames
    L.LIGHT_SCALE = spec.get("light_scale", 0.62)
    L.AMBIENT_SCALE = spec.get("ambient_scale", 0.55)
    L.TEX_SUB = dict(SPEC.get("tex_sub", {}))     # spec-wide texture swaps (1919: earth_wall.png -> earth_wall2.png)
    anchors = S.SETS[spec["set"]](spec.get("set_opts", {}))
    # --- patient
    arm, meshes, root, bp, mats = setup_character(spec, frames, "patient")
    # --- extra people in the shot (a packed dugout, patients moving in unison): same options as the patient
    for i, ex in enumerate(spec.get("extras", [])):
        exs = dict(ex)
        for k in ("char", "glb", "tex_size", "lowpoly"):
            if k not in exs and k in spec:
                exs[k] = spec[k]
        if "clips" not in exs:
            exs["clips"] = spec["clips"]
            if "retarget_from" in spec and "retarget_from" not in exs:
                exs["retarget_from"] = spec["retarget_from"]
        setup_character(exs, frames, f"extra{i}", prefix=f"X{i}_")
    if os.environ.get("TAPE_BONES"):
        # debug: TAPE_BONES="LeftHand,Head" prints those bones' world positions every 5 frames
        for f in range(1, frames + 1, 5):
            print("BONEDBG", f, " ".join(f"{b}={tuple(round(v, 2) for v in bp[b][f - 1])}" for b in os.environ["TAPE_BONES"].split(",")))
    energy = energy_curve(bp, frames)
    fx = spec.get("fx", {})
    events = fx.get("events") or auto_events(energy, fx.get("event_thresh", 0.6), fx.get("event_gap", 10))
    mouth = mouth_points(bp)
    floor_z = fx.get("floor_z", 0.0)
    # --- effects
    if fx.get("droplets"):
        d = fx["droplets"]
        spray("droplet", events, mouth, frames, d.get("count", 26), d.get("speed", 2.2), d.get("spread", 0.35),
              d.get("r", 0.008), d.get("life", 22), floor_z, seed=11, down=d.get("down", 0.1), dur=d.get("dur", 3))
        if d.get("mist"):
            spray("mist", events, mouth, frames, d["mist"], d.get("speed", 2.2) * 0.6, 0.5, 0.02, 18, floor_z, seed=12, dur=4)
    if fx.get("blood_spray"):
        d = fx["blood_spray"]
        spray("blood", d.get("events", events), mouth, frames, d.get("count", 18), d.get("speed", 1.6), d.get("spread", 0.3),
              d.get("r", 0.01), 40, floor_z, seed=13, down=d.get("down", 0.3), dur=d.get("dur", 3))
    if fx.get("vomit"):
        d = fx["vomit"]
        ev = d.get("events", events)
        spray("vomit", ev, mouth, frames, d.get("count", 70), d.get("speed", 1.9), d.get("spread", 0.25), d.get("r", 0.018),
              60, floor_z, seed=14, down=d.get("down", 0.6), dur=d.get("dur", 12))
        if ev:
            f0 = ev[0]
            mp, fwd, up = mouth[f0 - 1]
            land = mp + fwd * 0.45
            decal("vomit_pool", "decal_sick.png", (land.x, land.y, floor_z), d.get("pool", 0.9), f0 + 6, f0 + 40, frames, 30)
    if fx.get("nosebleed"):
        d = fx["nosebleed"]
        origins = []
        r = random.Random(21)
        f = d.get("start", 10)
        while f < frames:
            mp, fwd, up = mouth[f - 1]
            nose = mp + up * 0.03 + fwd * 0.01
            origins.append((f, nose, fwd * 0.1 + Vector((r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05), -0.1)), d.get("r", 0.011), 60))
            f += int(d.get("every", 7) * r.uniform(0.6, 1.4))
        spawn_particles("blood", origins, frames, floor_z, 21)
        if d.get("pool"):
            hp = bp["Head"][frames // 2]
            decal("nose_pool", "decal_blood.png", (hp.x, hp.y - 0.1, floor_z), d["pool"], d.get("start", 10) + 20, frames, frames, 10)
    if fx.get("sweat"):
        d = fx["sweat"]
        origins = []
        r = random.Random(31)
        f = 3
        while f < frames:
            h = bp["Head"][f - 1]
            hd = bp["head_end"][f - 1] if bp["head_end"] else h
            p = h.lerp(hd, r.uniform(0.2, 0.8)) + Vector((r.uniform(-0.07, 0.07), r.uniform(-0.07, 0.07), 0))
            origins.append((f, p, Vector((0, 0, -0.2)), 0.006, 50))
            f += int(d.get("every", 4) * r.uniform(0.5, 1.5))
        spawn_particles("sweat", origins, frames, floor_z, 31)
    if fx.get("pool"):
        d = fx["pool"]
        f0 = d["frame"]
        hp = bp["Hips"][min(frames - 1, f0 - 1)]
        decal("blood_pool", d.get("tex", "decal_blood2.png"), (hp.x + d.get("dx", 0), hp.y + d.get("dy", 0), floor_z),
              d.get("size", 1.4), f0, min(frames, f0 + d.get("grow", 70)), frames, 20)
    if fx.get("lumps"):
        made = lumps(arm, fx["lumps"], frames)
        for (ob, pos, dvec, burst) in made:
            if burst:
                sc.frame_set(burst)
                bpy.context.view_layer.update()
                wp = ob.matrix_world.translation.copy()
                r = random.Random(41)
                origins = [(burst, wp, (dvec * 1.4 + Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, .6)))) * 1.1,
                            0.008, 40) for _ in range(30)]
                spawn_particles("pus", origins, frames, floor_z, 41)
    if fx.get("ir_eyes"):
        em = L.mat("eyeshine", (1, 1, 1), emit=(1, 1, 1), emit_strength=25.0)
        for side in (-1, 1):
            e = L.ball(f"eye{side}", 0.006, (0, 0, 0), em, subdiv=1)
            for f in range(1, frames + 1):
                mp, fwd, up = mouth[f - 1]
                e.location = mp + up * 0.075 + fwd * 0.012 + fwd.cross(up) * 0.032 * side
                e.keyframe_insert("location", frame=f)
    # --- animated props (rats, chickens, insects, breath, drips, feathers, dust)
    P.FPS = FPS
    P.DUST_EMIT = SPEC.get("dust_emit", 1.0)
    P.MATS = mats       # per-frame bone matrices, for props held in a hand
    P.apply(spec.get("props"), anchors, bp, mouth, frames, spawn_particles, night=bool(spec.get("night")))
    L.apply_flicker(frames)
    # --- camera
    cam = build_camera(spec["cam"], bp, frames, energy)
    # a set builder may return a "post" callable in its anchors, run once the character and camera exist: props that
    # follow the character's bones (a syringe in the hand, a gauze mask) or rig the camera (riding a rolling hull)
    if callable(anchors.get("post")):
        anchors["post"](spec, bp, mats, mouth, frames, cam)
    if spec.get("night"):
        ir = L.light("ir", "SPOT", (0, 0, 0), (1, 1, 1), spec.get("ir_power", 260.0), size=0.05, spot=70)
        ir.parent = cam
        ir.location = (0.05, 0.05, 0)
        if spec.get("ir_keys"):
            # "ir_keys": [[frame, power], ...] - the camcorder's IR lamp is far too strong up close (an insert shot)
            for f in range(1, frames + 1):
                ir.data.energy = _keyed(spec["ir_keys"], f) * L.LIGHT_SCALE
                ir.data.keyframe_insert("energy", frame=f)
    hs = head_screen(cam, bp, frames)
    return frames, energy, events, hs


def render(tid, spec):
    frames, energy, events, hs = build_tape(tid, spec)
    sc = bpy.context.scene
    out = os.path.join(SRC, FRAMES_DIR, tid)
    os.makedirs(out, exist_ok=True)
    meta = {"id": tid, "frames": frames, "fps": FPS, "energy": [round(e, 3) for e in energy], "events": events,
            "head": hs}
    json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=0)
    if PREVIEW:
        picks = [int(1 + (frames - 1) * i / 7) for i in range(8)]
        for i, f in enumerate(picks):
            sc.frame_set(f)
            sc.render.filepath = os.path.join(out, f"preview_{i}.png")
            bpy.ops.render.render(write_still=True)
        print(f"PREVIEW {tid} frames {picks} events {events}")
        return
    if STILL:
        sc.frame_set(STILL)
        if os.environ.get("TAPE_DEBUG"):
            for ob in sc.objects:
                if ob.type == "LIGHT":
                    print("LIGHTDBG", ob.name, ob.data.type, round(ob.data.energy, 2), tuple(round(v, 2) for v in ob.matrix_world.translation))
        if os.environ.get("TAPE_PICK"):
            # debug: name the object under each screen point (u,v in 0..1 from the top-left), e.g. TAPE_PICK="0.1,0.3;0.5,0.5"
            from bpy_extras.view3d_utils import region_2d_to_vector_3d  # noqa: F401
            cam = sc.camera
            dg = bpy.context.evaluated_depsgraph_get()
            fr = cam.data.view_frame(scene=sc)
            for uv in os.environ["TAPE_PICK"].split(";"):
                u, v = (float(t) for t in uv.split(","))
                tr_, br, bl, tl = [cam.matrix_world @ q for q in fr]
                p = tl.lerp(tr_, u).lerp(bl.lerp(br, u), v)
                o = cam.matrix_world.translation
                hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, o, (p - o).normalized())
                print("PICK", uv, ob.name if hit else None, tuple(round(c, 2) for c in loc) if hit else None, [m.material.name for m in ob.material_slots if m.material] if hit else None)
        sc.render.filepath = os.path.join(out, f"still_{STILL:04d}.png")
        bpy.ops.render.render(write_still=True)
        return
    sc.render.filepath = os.path.join(out, "")
    sc.render.use_file_extension = True
    bpy.ops.render.render(animation=True)
    print(f"RENDERED {tid} {frames} frames, events {events}")


def main():
    ids = list(SPEC["tapes"].keys()) if WHICH == "all" else WHICH.split(",")
    for tid in ids:
        spec = SPEC["tapes"][tid]
        print("=== TAPE", tid)
        try:
            render(tid, spec)
        except Exception:
            import traceback
            traceback.print_exc()
            print("FAILED", tid)


if __name__ == "__main__":
    main()
