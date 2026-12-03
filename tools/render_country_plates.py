"""Render country portraits from the crops made by tools/build_country_plates.py.

Run:  blender -b -P tools/render_country_plates.py -- <work_dir> [country_id ...] [--preview]
Writes <work_dir>/<id>/render.png (720x343). Post-processing and export: tools/finish_country_plates.py
The scene is built once; only the image textures are swapped per country.
"""

import json
import math
import os
import sys

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
WORK = ARGS[0]
PREVIEW = "--preview" in ARGS
ONLY = [a for a in ARGS[1:] if not a.startswith("--")]
ASPECT = 1024 / 488


def setup():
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
    sc.cycles.samples = 24 if PREVIEW else 96
    sc.cycles.use_denoising = True
    sc.render.resolution_x = 360 if PREVIEW else 720
    sc.render.resolution_y = int(round(sc.render.resolution_x / ASPECT))
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = 0.2

    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.010, 0.014, 0.022, 1.0)
    bg.inputs["Strength"].default_value = 0.6

    imgs = {}
    for key, cs in (("albedo", "sRGB"), ("emit", "sRGB"), ("edge", "Non-Color"), ("height", "Non-Color")):
        im = bpy.data.images.new(key, 8, 8)
        im.source = "FILE"
        im.colorspace_settings.name = cs
        imgs[key] = im

    # Land: displaced grid
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=640, y_subdivisions=305, size=1.0, calc_uvs=True)
    land = bpy.context.active_object
    land.scale = (ASPECT, 1.0, 1.0)
    tex = bpy.data.textures.new("H", "IMAGE")
    tex.image = imgs["height"]
    tex.extension = "EXTEND"
    mod = land.modifiers.new("Disp", "DISPLACE")
    mod.texture = tex
    mod.texture_coords = "UV"
    mod.mid_level = 0.0
    mod.strength = 0.05
    land.modifiers.new("Smooth", "SMOOTH").factor = 0.3
    bpy.ops.object.shade_smooth()

    m = bpy.data.materials.new("Land")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    ta = nt.nodes.new("ShaderNodeTexImage"); ta.image = imgs["albedo"]
    te = nt.nodes.new("ShaderNodeTexImage"); te.image = imgs["emit"]
    tg = nt.nodes.new("ShaderNodeTexImage"); tg.image = imgs["edge"]
    nt.links.new(ta.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "ADD"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(te.outputs["Color"], mix.inputs[6])
    edge_col = nt.nodes.new("ShaderNodeMix"); edge_col.data_type = "RGBA"; edge_col.blend_type = "MULTIPLY"
    edge_col.inputs["Factor"].default_value = 1.0
    nt.links.new(tg.outputs["Color"], edge_col.inputs[6])
    edge_col.inputs[7].default_value = (0.16, 0.15, 0.14, 1.0)
    nt.links.new(edge_col.outputs[2], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 5.0
    land.data.materials.append(m)

    # Sea: dark glossy water just above sea-level land
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0.0035))
    sea = bpy.context.active_object
    sea.scale = (ASPECT * 5.0, 5.0, 1.0)
    ms = bpy.data.materials.new("Sea")
    ms.use_nodes = True
    sb = ms.node_tree.nodes["Principled BSDF"]
    sb.inputs["Base Color"].default_value = (0.006, 0.013, 0.024, 1.0)
    sb.inputs["Roughness"].default_value = 0.32
    sea.data.materials.append(ms)

    # Moonlight key from the north-west, faint cool fill
    sun = bpy.data.lights.new("Moon", "SUN")
    sun.energy = 2.2
    sun.color = (0.62, 0.70, 0.86)
    sun.angle = math.radians(2.0)
    so = bpy.data.objects.new("Moon", sun)
    so.rotation_euler = (math.radians(68.0), 0.0, math.radians(-135.0))
    sc.collection.objects.link(so)
    fill = bpy.data.lights.new("Fill", "SUN")
    fill.energy = 0.35
    fill.color = (0.85, 0.75, 0.65)
    fo = bpy.data.objects.new("Fill", fill)
    fo.rotation_euler = (math.radians(40.0), 0.0, math.radians(45.0))
    sc.collection.objects.link(fo)

    # Camera: low oblique view from the south, like looking across the country
    cd = bpy.data.cameras.new("Cam")
    cd.lens = 42
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 6.0
    co = bpy.data.objects.new("Cam", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    target = Vector((0.0, 0.06, 0.0))
    co.location = Vector((0.0, -0.98, 1.04))
    co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
    cd.dof.focus_distance = (target - co.location).length
    return imgs


def main():
    imgs = setup()
    manifest = json.load(open(os.path.join(WORK, "manifest.json")))
    ids = ONLY or sorted(manifest.keys())
    for cid in ids:
        d = os.path.join(WORK, cid)
        if not os.path.isdir(d):
            continue
        for key in ("albedo", "emit", "edge", "height"):
            imgs[key].filepath = os.path.join(d, key + ".png")
            imgs[key].reload()
        bpy.context.scene.render.filepath = os.path.join(d, "preview.png" if PREVIEW else "render.png")
        bpy.ops.render.render(write_still=True)
        print("rendered", cid, flush=True)


main()
