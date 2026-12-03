"""Inspect a Meshy animation GLB: list actions/bones, print root + head paths, render a contact strip per clip.

Run:  blender -b -P tools/tapes/inspect_anim.py -- <glb> <out_png_prefix> [clip-substring ...]
"""

import math
import os
import sys

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = ARGS[0], ARGS[1]
ONLY = ARGS[2:]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
print("ARMATURE", arm.name, "rot", tuple(round(math.degrees(a), 1) for a in arm.rotation_euler), "scale", tuple(arm.scale))
print("BONES", [b.name for b in arm.data.bones])
print("MESHES", [(m.name, len(m.data.polygons)) for m in meshes])
for m in meshes:
    for ms in m.material_slots:
        if ms.material and ms.material.use_nodes:
            for n in ms.material.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    print("  TEX", ms.material.name, n.image.name, tuple(n.image.size))
acts = list(bpy.data.actions)
print("ACTIONS", [(a.name, tuple(a.frame_range)) for a in acts])
if arm.animation_data:
    print("NLA", [(t.name, [s.action.name for s in t.strips]) for t in arm.animation_data.nla_tracks])

sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.render.resolution_x, sc.render.resolution_y = 150, 195
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "TEXTURE"
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = 2.8


def bone_world(name):
    pb = arm.pose.bones.get(name)
    return arm.matrix_world @ pb.head if pb else None


head_name = next((b.name for b in arm.data.bones if b.name.lower() in ("head",)), None)
hips_name = next((b.name for b in arm.data.bones if b.name.lower() in ("hips", "pelvis", "root")), arm.data.bones[0].name)
print("HEAD", head_name, "HIPS", hips_name)

if arm.animation_data:
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
for ai, a in enumerate(acts):
    if ONLY and not any(o.lower() in a.name.lower() for o in ONLY):
        continue
    arm.animation_data_create()
    arm.animation_data.action = a
    try:
        if a.slots and arm.animation_data.action_slot is None:
            arm.animation_data.action_slot = a.slots[0]
    except Exception:
        pass
    f0, f1 = int(a.frame_range[0]), int(a.frame_range[1])
    print(f"CLIP {a.name}  frames {f0}-{f1}")
    shots = []
    for i in range(8):
        f = int(f0 + (f1 - f0) * i / 7)
        sc.frame_set(f)
        h, p = bone_world(head_name), bone_world(hips_name)
        print(f"   f{f:4d} hips {tuple(round(v, 2) for v in p)}  head {tuple(round(v, 2) for v in h)}")
        shots.append(f)
    # Render 8 frames side by side from the front (character faces -Y) and the side
    for view, loc, rot in (("front", (0, -6, 0.9), (90, 0, 0)), ("side", (6, 0, 0.9), (90, 0, 90))):
        cam.location = loc
        cam.rotation_euler = tuple(math.radians(r) for r in rot)
        paths = []
        for i, f in enumerate(shots):
            sc.frame_set(f)
            p = f"{OUT}{ai}_{view}_{i}.png"
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            paths.append(p)
        print("STRIP", view, " ".join(paths))
