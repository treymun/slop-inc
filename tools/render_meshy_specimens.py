"""Render the Meshy-generated pathogen models as Clade Zero specimen art (dark-field microscopy look).

Run:  blender -b -P tools/render_meshy_specimens.py -- <glb_dir> [name ...] [--preview]
Writes assets/art/specimen_<name>.png (768x768). --preview renders fast 384px drafts to <glb_dir>/preview_*.png.
"""

import math
import os
import random
import sys

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
GLB_DIR = ARGS[0]
PREVIEW = "--preview" in ARGS
ONLY = [a for a in ARGS[1:] if not a.startswith("--")]
OUT_ART = os.path.abspath("assets/art")

LOOKS = {
    # name: (rim colour, key colour, tint strength, camera dir, rotation z/x)
    "bacteria": ((1.00, 0.50, 0.12), (1.00, 0.82, 0.62), 0.80, (1.0, -1.25, 0.55), (25.0, 8.0)),
    "virus": ((1.00, 0.18, 0.30), (1.00, 0.75, 0.80), 0.25, (1.0, -1.2, 0.35), (15.0, 0.0)),
    "fungus": ((0.30, 1.00, 0.55), (0.80, 1.00, 0.85), 0.70, (1.0, -1.3, 0.30), (0.0, 0.0)),
    "parasite": ((0.77, 0.42, 0.94), (0.95, 0.82, 1.00), 0.75, (0.35, -0.55, 1.6), (35.0, 0.0)),
    "prion": ((0.56, 0.66, 1.00), (0.85, 0.90, 1.00), 0.85, (1.0, -1.25, 0.40), (20.0, 10.0)),
    # Result-screen art: keep the model's own colours (tint 0), wider frame
    "result_victory": ((1.00, 0.20, 0.14), (1.00, 0.80, 0.70), 0.0, (1.0, -1.15, 0.25), (200.0, 10.0)),
    "result_defeat": ((0.38, 0.79, 0.88), (0.85, 0.95, 1.00), 0.0, (1.0, -1.1, 0.75), (30.0, 0.0)),
}
FRAMES = {"result_victory": (512, 360), "result_defeat": (512, 360)}


def reset(name=""):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    dev = "CPU"
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            if any(d.type == backend for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == backend
                dev = "GPU"
                break
        except Exception:
            continue
    sc.cycles.device = dev
    sc.cycles.samples = 24 if PREVIEW else 160
    sc.cycles.use_denoising = True
    fx, fy = FRAMES.get(name, (768, 768))
    sc.render.resolution_x = fx // 2 if PREVIEW else fx
    sc.render.resolution_y = fy // 2 if PREVIEW else fy
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    sc.view_settings.exposure = -0.2
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.004, 0.006, 0.010, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    print("device:", dev)
    return sc


def import_model(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    objs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    # Normalise: centre on bounding box, scale longest side to 2.0
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            wc = o.matrix_world @ Vector(c)
            mins = Vector(map(min, mins, wc))
            maxs = Vector(map(max, maxs, wc))
    centre = (mins + maxs) / 2
    s = 2.0 / max(maxs - mins)
    root = bpy.data.objects.new("Root", None)
    bpy.context.scene.collection.objects.link(root)
    for o in [o for o in bpy.data.objects if o not in before and o.parent is None and o is not root]:
        o.parent = root
    for o in root.children:
        o.location -= centre
    root.scale = (s, s, s)
    return root, objs


def add_rim(objs, rim, tint):
    """Keep Meshy's textures but tint toward the specimen colour and add a facing-ratio rim glow."""
    for o in objs:
        for slot in o.material_slots:
            m = slot.material
            if m is None or not m.use_nodes or m.get("cz_done"):
                continue
            m["cz_done"] = True
            nt = m.node_tree
            out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if out is None or bsdf is None:
                continue
            base = bsdf.inputs["Base Color"]
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "COLOR"  # take hue/saturation from the specimen colour, keep texture detail
            mix.inputs["Factor"].default_value = tint
            if tint <= 0.0:
                mix.mute = True
            mix.inputs[7].default_value = (*rim, 1.0)
            if base.is_linked:
                nt.links.new(base.links[0].from_socket, mix.inputs[6])
            else:
                mix.inputs[6].default_value = base.default_value
            nt.links.new(mix.outputs[2], base)
            bsdf.inputs["Roughness"].default_value = 0.42
            lw = nt.nodes.new("ShaderNodeLayerWeight")
            lw.inputs["Blend"].default_value = 0.35
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = 0.45
            ramp.color_ramp.elements[1].position = 1.0
            nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (*rim, 1.0)
            boost = nt.nodes.new("ShaderNodeMath")
            boost.operation = "MULTIPLY"
            boost.inputs[1].default_value = 4.5
            nt.links.new(ramp.outputs["Color"], boost.inputs[0])
            nt.links.new(boost.outputs[0], em.inputs["Strength"])
            add = nt.nodes.new("ShaderNodeAddShader")
            nt.links.new(bsdf.outputs["BSDF"], add.inputs[0])
            nt.links.new(em.outputs["Emission"], add.inputs[1])
            nt.links.new(add.outputs["Shader"], out.inputs["Surface"])


def area(name, loc, col, energy, size):
    d = bpy.data.lights.new(name, "AREA")
    d.color = col
    d.energy = energy
    d.size = size
    o = bpy.data.objects.new(name, d)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def camera(direction, dist=4.5):
    d = bpy.data.cameras.new("Cam")
    d.lens = 70
    v = Vector(direction).normalized() * dist
    o = bpy.data.objects.new("Cam", d)
    o.location = v
    o.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    d.dof.use_dof = True
    d.dof.focus_distance = v.length - 0.2
    d.dof.aperture_fstop = 1.6
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return v


def bokeh(rim, cam_v, seed):
    rng = random.Random(seed)
    m = bpy.data.materials.new("Bokeh")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rim, 1.0)
    em.inputs["Strength"].default_value = 1.4
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    back = -cam_v.normalized()
    side = back.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(back).normalized()
    for _ in range(18):
        p = back * rng.uniform(5.0, 11.0) + side * rng.uniform(-6.0, 6.0) + up * rng.uniform(-5.0, 5.0)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rng.uniform(0.04, 0.12), location=p, segments=16, ring_count=8)
        bpy.context.active_object.data.materials.append(m)


def render(name):
    rim, key, tint, cam_dir, (rz, rx) = LOOKS[name]
    reset(name)
    root, objs = import_model(os.path.join(GLB_DIR, f"{name}.glb"))
    root.rotation_euler = (math.radians(rx), 0.0, math.radians(rz))
    add_rim(objs, rim, tint)
    cam_v = camera(cam_dir, 6.4 if name.startswith("result_") else 4.5)
    area("Key", (-3.0, -3.2, 3.6), key, 900, 2.5)
    area("Rim", (2.6, 3.4, 1.6), rim, 1600, 1.6)
    area("RimLow", (-2.0, 3.0, -2.2), rim, 650, 1.6)
    area("Fill", (3.4, -2.0, -0.6), (0.55, 0.65, 0.80), 120, 4.0)
    bokeh(rim, cam_v, hash(name) & 0xffff)
    final_name = name if name.startswith("result_") else f"specimen_{name}"
    out = os.path.join(GLB_DIR, f"preview_{name}.png") if PREVIEW else os.path.join(OUT_ART, f"{final_name}.png")
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("wrote", out, flush=True)


for nm in (ONLY or [k for k in LOOKS if not k.startswith("result_")]):
    render(nm)
