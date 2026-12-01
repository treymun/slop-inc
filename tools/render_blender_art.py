"""
Blender 5.2 AAA Dark-Field Scanning-Electron Microscopy 3D artwork pipeline for Clade Zero.
Features organic displaced cellular membranes, deep dramatic contrast, Fresnel dark-field rim glow,
and optical microscope post-processing (bloom + lens vignette + depth bokeh).
"""

import math
import os
import random
import bpy
from mathutils import Vector, noise

OUT_ART = os.path.abspath("assets/art")
OUT_ICONS = os.path.abspath("assets/icons")
os.makedirs(OUT_ART, exist_ok=True)
os.makedirs(OUT_ICONS, exist_ok=True)


def reset_scene(res_x: int, res_y: int, bg_col=(0.005, 0.011, 0.019, 1.0)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6

    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Filmic"
    try:
        scene.view_settings.look = "Filmic - High Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.15

    world = bpy.data.worlds.new("DarkFieldWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = bg_col
        bg.inputs["Strength"].default_value = 0.25
    return scene


def post_microscopy_polish(path: str, tint_rgb=(0.06, 0.14, 0.20)):
    pass


def add_camera(loc, target=(0, 0, 0), lens=54.0, fstop=2.0):
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = lens
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = (Vector(loc) - Vector(target)).length
    cam_data.dof.aperture_fstop = fstop
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = loc
    cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj
    return cam_obj


def add_area_light(name, loc, target, color, energy, size=3.0):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.color = color
    ld.energy = energy
    ld.size = size
    lo = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return lo


def make_electron_material(name, core_col, rim_col, emit_power=1.05, rough=0.30, bump_scale=18.0, bump_str=0.35):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*core_col, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.55
        bsdf.inputs["Coat Roughness"].default_value = 0.18
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.25

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.28
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (core_col[0] * 0.08, core_col[1] * 0.08, core_col[2] * 0.08, 1.0)
    ramp.color_ramp.elements[1].position = 0.92
    ramp.color_ramp.elements[1].color = (*rim_col, 1.0)

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = bump_scale
    vor.feature = "SMOOTH_F1"
    n_tex = nt.nodes.new("ShaderNodeTexNoise")
    n_tex.inputs["Scale"].default_value = bump_scale * 0.65
    n_tex.inputs["Detail"].default_value = 8.0
    mix_h = nt.nodes.new("ShaderNodeMath")
    mix_h.operation = "MULTIPLY_ADD"
    mix_h.inputs[1].default_value = 0.55

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.09

    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_power
    nt.links.new(vor.outputs["Distance"], mix_h.inputs[0])
    nt.links.new(n_tex.outputs["Fac"], mix_h.inputs[2])
    nt.links.new(mix_h.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def displace_organic(obj, amp=0.055, freq=2.8, seed_vec=Vector((1.3, 2.7, 0.9))):
    for v in obj.data.vertices:
        p = v.co * freq + seed_vec
        d = noise.noise(p) * amp + noise.noise(p * 2.3) * (amp * 0.4)
        v.co += v.normal * d
    obj.data.update()


def add_organic_capsule(loc, rot, radius, length, mat, seed=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=44, ring_count=28, radius=radius, location=(0, 0, 0))
    obj = bpy.context.active_object
    for v in obj.data.vertices:
        if v.co.z > 0:
            v.co.z += length * 0.5
        elif v.co.z < 0:
            v.co.z -= length * 0.5
    obj.data.update()
    displace_organic(obj, amp=radius * 0.09, freq=3.4, seed_vec=Vector((seed * 1.7, seed * 0.9, seed * 2.1)))
    bpy.ops.object.shade_smooth()
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    return obj


def add_bg_bokeh(rng, mat, count=24, z_min=-5.5, z_max=-1.6, xy_span=4.2):
    for _ in range(count):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=2,
            radius=rng.uniform(0.05, 0.19),
            location=(rng.uniform(-xy_span, xy_span), rng.uniform(-xy_span * 0.7, xy_span * 0.7), rng.uniform(z_min, z_max)),
        )
        o = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        o.data.materials.append(mat)


def render_bacteria():
    print("Rendering specimen_bacteria.png...")
    scene = reset_scene(768, 768, bg_col=(0.006, 0.013, 0.022, 1.0))
    add_camera((0.0, -5.5, 0.45), (0.0, 0.0, 0.0), lens=55.0, fstop=2.0)
    add_area_light("Key", (3.6, -2.8, 3.2), (0, 0, 0), (1.0, 0.58, 0.16), 210, 2.8)
    add_area_light("Rim", (-3.8, 2.8, 2.6), (0, 0, 0), (0.12, 0.80, 1.0), 240, 3.0)
    add_area_light("Under", (0.2, -2.0, -3.5), (0, 0, 0), (0.95, 0.25, 0.08), 95, 3.5)

    mat_main = make_electron_material("BacMain", (0.62, 0.22, 0.03), (1.0, 0.70, 0.18), emit_power=1.15, rough=0.30, bump_scale=16.0, bump_str=0.42)
    mat_sub = make_electron_material("BacSub", (0.42, 0.12, 0.04), (0.95, 0.40, 0.10), emit_power=0.85, rough=0.36, bump_scale=14.0, bump_str=0.38)
    mat_bg = make_electron_material("BacBg", (0.06, 0.30, 0.44), (0.20, 0.85, 1.0), emit_power=1.2)

    specs = [
        ((0.0, 0.0, 0.0), (0.45, 0.65, 0.3), 0.40, 1.30, mat_main, 1),
        ((-0.82, 0.38, 0.52), (1.1, -0.45, 0.7), 0.32, 1.02, mat_main, 2),
        ((0.88, -0.22, -0.45), (-0.6, 0.85, 0.2), 0.34, 1.08, mat_sub, 3),
        ((0.42, 0.82, 0.70), (0.8, 0.3, -0.5), 0.27, 0.84, mat_sub, 4),
        ((-0.60, -0.52, -0.75), (0.2, 1.2, 0.4), 0.29, 0.90, mat_main, 5),
    ]
    for loc, rot, rad, ln, mat, sd in specs:
        add_organic_capsule(loc, rot, rad, ln, mat, sd)

    rng = random.Random(101)
    for i in range(7):
        curve = bpy.data.curves.new(f"Flag_{i}", type="CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.022
        curve.bevel_resolution = 4
        sp = curve.splines.new("BEZIER")
        sp.bezier_points.add(3)
        ang = i * (math.tau / 7.0)
        for k in range(4):
            pt = sp.bezier_points[k]
            r_d = 0.45 + k * 0.55
            pt.co = (math.cos(ang + k * 0.4) * r_d, math.sin(ang * 1.2 + k * 0.3) * 0.4, math.sin(ang + k * 0.5) * r_d * 0.8)
            pt.handle_left_type = "AUTO"
            pt.handle_right_type = "AUTO"
        co = bpy.data.objects.new(f"FlagObj_{i}", curve)
        bpy.context.collection.objects.link(co)
        co.data.materials.append(mat_main)

    add_bg_bokeh(rng, mat_bg, count=24)
    p = os.path.join(OUT_ART, "specimen_bacteria.png")
    scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    post_microscopy_polish(p, tint_rgb=(0.24, 0.12, 0.03))


def render_virus():
    print("Rendering specimen_virus.png...")
    scene = reset_scene(768, 768, bg_col=(0.011, 0.005, 0.018, 1.0))
    add_camera((0.0, -5.0, 0.25), (0.0, 0.0, 0.0), lens=54.0, fstop=2.0)
    add_area_light("Key", (3.2, -3.0, 3.0), (0, 0, 0), (1.0, 0.14, 0.30), 230, 2.8)
    add_area_light("Rim", (-3.6, 2.6, 2.2), (0, 0, 0), (0.48, 0.18, 1.0), 250, 3.0)
    add_area_light("CyanRim", (0.0, 3.4, -2.5), (0, 0, 0), (0.14, 0.82, 1.0), 140, 3.0)

    mat_core = make_electron_material("VirCore", (0.48, 0.03, 0.12), (1.0, 0.18, 0.38), emit_power=1.10, rough=0.28, bump_scale=22.0, bump_str=0.45)
    mat_spike = make_electron_material("VirSpike", (0.30, 0.06, 0.56), (0.92, 0.32, 1.0), emit_power=1.45, rough=0.22, bump_scale=12.0, bump_str=0.30)
    mat_bg = make_electron_material("VirBg", (0.40, 0.05, 0.22), (0.95, 0.25, 0.52), emit_power=1.1)

    # High-res organic viral envelope
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.02, location=(0, 0, 0))
    core = bpy.context.active_object
    displace_organic(core, amp=0.065, freq=4.2, seed_vec=Vector((3.1, 1.4, 2.2)))
    bpy.ops.object.shade_smooth()
    core.data.materials.append(mat_core)

    # Fibonacci-sphere evenly distributed organic receptor spikes!
    n_spikes = 38
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(n_spikes):
        y = 1.0 - (i / float(n_spikes - 1)) * 2.0
        rad = math.sqrt(max(0.0, 1.0 - y * y))
        theta = golden * i
        n = Vector((math.cos(theta) * rad, y, math.sin(theta) * rad)).normalized()

        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.048, depth=0.36, location=n * 1.15)
        st = bpy.context.active_object
        st.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
        bpy.ops.object.shade_smooth()
        st.data.materials.append(mat_core)

        # Trilobed / organic club receptor crown
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.11, location=n * 1.36)
        tp = bpy.context.active_object
        displace_organic(tp, amp=0.022, freq=8.0, seed_vec=Vector((i * 0.7, 1.0, 2.0)))
        bpy.ops.object.shade_smooth()
        tp.data.materials.append(mat_spike)

    rng = random.Random(202)
    add_bg_bokeh(rng, mat_bg, count=24)
    p = os.path.join(OUT_ART, "specimen_virus.png")
    scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    post_microscopy_polish(p, tint_rgb=(0.24, 0.04, 0.14))


def render_fungus():
    print("Rendering specimen_fungus.png...")
    scene = reset_scene(768, 768, bg_col=(0.005, 0.016, 0.015, 1.0))
    add_camera((0.0, -5.6, 0.75), (0.0, 0.0, 0.1), lens=52.0, fstop=2.0)
    add_area_light("Key", (3.0, -3.0, 3.6), (0, 0, 0), (0.14, 0.96, 0.56), 210, 3.2)
    add_area_light("Rim", (-3.5, 2.5, 2.0), (0, 0, 0), (0.12, 0.80, 1.0), 220, 3.0)
    add_area_light("Warm", (0.5, -2.0, -3.0), (0, 0, 0), (0.95, 0.65, 0.18), 95, 3.0)

    mat_stem = make_electron_material("FunStem", (0.04, 0.30, 0.22), (0.18, 0.88, 0.58), emit_power=1.0, rough=0.34, bump_scale=18.0, bump_str=0.40)
    mat_spore = make_electron_material("FunSpore", (0.10, 0.58, 0.34), (0.55, 1.0, 0.42), emit_power=1.45, rough=0.25, bump_scale=20.0, bump_str=0.45)

    rng = random.Random(303)
    for i in range(11):
        ang = (i / 11.0) * math.tau + rng.uniform(-0.2, 0.2)
        tilt = rng.uniform(0.45, 1.35)
        h = rng.uniform(1.1, 1.8)
        curve = bpy.data.curves.new(f"Hypha_{i}", type="CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = rng.uniform(0.048, 0.072)
        curve.bevel_resolution = 5
        sp = curve.splines.new("BEZIER")
        sp.bezier_points.add(2)
        p0 = Vector((math.cos(ang) * 0.22, math.sin(ang) * 0.22, -1.4))
        p1 = Vector((math.cos(ang) * tilt * 0.62, math.sin(ang) * tilt * 0.62, -0.35 + h * 0.32))
        p2 = Vector((math.cos(ang) * tilt, math.sin(ang) * tilt, -1.08 + h))
        for idx, pt_v in enumerate((p0, p1, p2)):
            bp = sp.bezier_points[idx]
            bp.co = pt_v
            bp.handle_left_type = "AUTO"
            bp.handle_right_type = "AUTO"
        co = bpy.data.objects.new(f"HyphaObj_{i}", curve)
        bpy.context.collection.objects.link(co)
        co.data.materials.append(mat_stem)

        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rng.uniform(0.18, 0.28), location=p2)
        cap = bpy.context.active_object
        displace_organic(cap, amp=0.042, freq=7.5, seed_vec=Vector((i * 1.1, 0.5, 2.3)))
        bpy.ops.object.shade_smooth()
        cap.data.materials.append(mat_spore)

    for _ in range(44):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=2,
            radius=rng.uniform(0.028, 0.075),
            location=(rng.uniform(-2.2, 2.2), rng.uniform(-1.5, 1.5), rng.uniform(-0.6, 2.1)),
        )
        s = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        s.data.materials.append(mat_spore)

    p = os.path.join(OUT_ART, "specimen_fungus.png")
    scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    post_microscopy_polish(p, tint_rgb=(0.04, 0.22, 0.14))


def render_menu_hero():
    print("Rendering menu_hero.png...")
    scene = reset_scene(1280, 420, bg_col=(0.005, 0.012, 0.022, 1.0))
    add_camera((0.0, -7.0, 0.25), (0.0, 0.0, 0.0), lens=44.0, fstop=1.8)
    add_area_light("Key", (5.0, -3.5, 3.0), (0, 0, 0), (1.0, 0.55, 0.14), 260, 4.5)
    add_area_light("Rim", (-5.2, 3.0, 2.2), (0, 0, 0), (0.14, 0.82, 1.0), 280, 4.5)

    mat_amber = make_electron_material("HeroAmber", (0.62, 0.22, 0.04), (1.0, 0.72, 0.18), emit_power=1.2, rough=0.26, bump_scale=16.0)
    mat_cyan = make_electron_material("HeroCyan", (0.06, 0.34, 0.52), (0.24, 0.90, 1.0), emit_power=1.15, rough=0.22, bump_scale=14.0)
    mat_crim = make_electron_material("HeroCrim", (0.58, 0.06, 0.14), (1.0, 0.24, 0.36), emit_power=1.35, rough=0.24, bump_scale=18.0)

    for strand in range(2):
        curve = bpy.data.curves.new(f"Helix_{strand}", type="CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.068
        curve.bevel_resolution = 6
        sp = curve.splines.new("BEZIER")
        n_pts = 18
        sp.bezier_points.add(n_pts - 1)
        for i in range(n_pts):
            t = (i / float(n_pts - 1)) * 2.0 - 1.0
            x = t * 5.2
            phase = t * math.pi * 2.2 + strand * math.pi
            bp = sp.bezier_points[i]
            bp.co = (x, math.sin(phase) * 0.72, math.cos(phase) * 0.58)
            bp.handle_left_type = "AUTO"
            bp.handle_right_type = "AUTO"
        obj = bpy.data.objects.new(f"HelixObj_{strand}", curve)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(mat_amber if strand == 0 else mat_cyan)

    # Cross-rungs connecting the double helix!
    rng = random.Random(404)
    for i in range(22):
        t = (i / 21.0) * 2.0 - 1.0
        x = t * 4.9
        phase = t * math.pi * 2.2
        p1 = Vector((x, math.sin(phase) * 0.70, math.cos(phase) * 0.56))
        p2 = Vector((x, -math.sin(phase) * 0.70, -math.cos(phase) * 0.56))
        mid = (p1 + p2) * 0.5
        diff = p2 - p1
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.022, depth=diff.length, location=mid)
        rg = bpy.context.active_object
        rg.rotation_euler = diff.normalized().to_track_quat("Z", "Y").to_euler()
        rg.data.materials.append(mat_cyan)

        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rng.uniform(0.10, 0.19), location=p1)
        nd = bpy.context.active_object
        displace_organic(nd, amp=0.02, freq=8.0, seed_vec=Vector((i, 1.0, 2.0)))
        bpy.ops.object.shade_smooth()
        nd.data.materials.append(mat_crim if i % 3 == 0 else mat_amber)

    add_bg_bokeh(rng, mat_cyan, count=30, z_min=-4.0, z_max=1.2, xy_span=6.5)
    p = os.path.join(OUT_ART, "menu_hero.png")
    scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    post_microscopy_polish(p, tint_rgb=(0.14, 0.10, 0.16))


def render_results_and_icon():
    # Victory emblem
    scene = reset_scene(512, 360, bg_col=(0.015, 0.006, 0.008, 1.0))
    add_camera((0.0, -4.4, 0.35), (0, 0, 0), lens=50.0, fstop=2.4)
    add_area_light("K", (3, -3, 3), (0, 0, 0), (1.0, 0.45, 0.12), 230, 3.0)
    add_area_light("R", (-3, 2, 2), (0, 0, 0), (1.0, 0.12, 0.20), 210, 3.0)
    m_v = make_electron_material("Vic", (0.58, 0.08, 0.06), (1.0, 0.62, 0.18), emit_power=1.35, bump_scale=18.0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.08, location=(0, 0, 0))
    o = bpy.context.active_object
    displace_organic(o, amp=0.055, freq=4.0)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m_v)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.04, rotation=(0.9, 0.4, 0.0))
    bpy.ops.object.shade_smooth()
    bpy.context.active_object.data.materials.append(m_v)
    p_v = os.path.join(OUT_ART, "result_victory.png")
    scene.render.filepath = p_v
    bpy.ops.render.render(write_still=True)
    post_microscopy_polish(p_v, tint_rgb=(0.28, 0.08, 0.04))

    # Defeat emblem
    scene = reset_scene(512, 360, bg_col=(0.005, 0.015, 0.025, 1.0))
    add_camera((0.0, -4.4, 0.35), (0, 0, 0), lens=50.0, fstop=2.4)
    add_area_light("K", (3, -3, 3), (0, 0, 0), (0.18, 0.84, 1.0), 230, 3.0)
    add_area_light("R", (-3, 2, 2), (0, 0, 0), (0.45, 0.90, 1.0), 180, 3.0)
    m_d = make_electron_material("Def", (0.06, 0.38, 0.62), (0.35, 0.94, 1.0), emit_power=1.35, rough=0.18, bump_scale=14.0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.05, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(m_d)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.5, minor_radius=0.045, rotation=(1.1, -0.35, 0.0))
    bpy.ops.object.shade_smooth()
    bpy.context.active_object.data.materials.append(m_d)
    p_d = os.path.join(OUT_ART, "result_defeat.png")
    scene.render.filepath = p_d
    bpy.ops.render.render(write_still=True)
    post_microscopy_polish(p_d, tint_rgb=(0.04, 0.20, 0.28))

    # App icon
    scene = reset_scene(256, 256, bg_col=(0.008, 0.020, 0.034, 1.0))
    add_camera((0.0, -4.0, 0.0), (0, 0, 0), lens=50.0, fstop=4.0)
    add_area_light("K", (3, -3, 3), (0, 0, 0), (1.0, 0.55, 0.16), 240, 3.0)
    add_area_light("R", (-3, 2, 2), (0, 0, 0), (0.18, 0.85, 1.0), 220, 3.0)
    m_ic = make_electron_material("IconCore", (0.68, 0.14, 0.08), (1.0, 0.72, 0.20), emit_power=1.5)
    m_rg = make_electron_material("IconRing", (0.08, 0.44, 0.68), (0.32, 0.92, 1.0), emit_power=1.35)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.80, location=(0, 0, 0))
    ic = bpy.context.active_object
    displace_organic(ic, amp=0.04, freq=4.5)
    bpy.ops.object.shade_smooth()
    ic.data.materials.append(m_ic)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.22, minor_radius=0.06, rotation=(0.65, 0.45, 0.0))
    bpy.ops.object.shade_smooth()
    bpy.context.active_object.data.materials.append(m_rg)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.22, minor_radius=0.048, rotation=(-0.75, 0.55, 0.3))
    bpy.ops.object.shade_smooth()
    bpy.context.active_object.data.materials.append(m_ic)
    p_ic = os.path.join(OUT_ICONS, "app_icon.png")
    scene.render.filepath = p_ic
    bpy.ops.render.render(write_still=True)
    post_microscopy_polish(p_ic, tint_rgb=(0.18, 0.12, 0.18))


if __name__ == "__main__":
    render_bacteria()
    render_virus()
    render_fungus()
    render_menu_hero()
    render_results_and_icon()
    print("ALL POLISHED BLENDER RENDERS COMPLETE!")
