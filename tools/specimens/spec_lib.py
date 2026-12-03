"""Shared scene, look and geometry helpers for the Slop Inc specimen renders (Blender 5.x, Cycles).

One art direction for every pathogen and result image: a dark-field micrograph. Matte, translucent,
finely textured specimens lit by a single hard rim light from behind, a faint ambient fill, a macro lens with
shallow depth of field, pure black background (the game draws these additively), AgX tone mapping.
"""

import math
import random

import bpy
from mathutils import Matrix, Vector, noise

# ----------------------------------------------------------------------------------------------- scene


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_render(res, samples, exposure=0.0, look="AgX - Base Contrast"):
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
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.01
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 12
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 8
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.volume_bounces = 0
    sc.cycles.sample_clamp_indirect = 8.0
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = look
    except Exception:
        pass
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0
    return dev


def world_fill(color=(0.6, 0.65, 0.75), strength=0.03):
    """Ambient fill that lights the specimen but never shows: camera rays see pure black."""
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    lp = nt.nodes.new("ShaderNodeLightPath")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*color, 1.0)
    bg.inputs["Strength"].default_value = strength
    black = nt.nodes.new("ShaderNodeBackground")
    black.inputs["Color"].default_value = (0, 0, 0, 1)
    black.inputs["Strength"].default_value = 0.0
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(bg.outputs[0], mix.inputs[1])
    nt.links.new(black.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


class Rig:
    """Camera + lights placed relative to the view so every image shares one lighting setup."""

    def __init__(self, target, view_dir, dist, lens=100.0, fstop=2.0, focus=None, roll=0.0, shift=(0.0, 0.0)):
        self.target = Vector(target)
        vd = Vector(view_dir).normalized()   # from target towards camera
        cam_data = bpy.data.cameras.new("Cam")
        cam_data.lens = lens
        cam_data.sensor_width = 36.0
        cam_data.sensor_fit = "AUTO"
        cam_data.clip_start = 0.05
        cam_data.clip_end = 500.0
        cam_data.shift_x, cam_data.shift_y = shift
        cam = bpy.data.objects.new("Cam", cam_data)
        bpy.context.scene.collection.objects.link(cam)
        cam.location = self.target + vd * dist
        look_at(cam, self.target)
        if roll:
            cam.rotation_euler.rotate_axis("Z", math.radians(roll))
        bpy.context.scene.camera = cam
        cam_data.dof.use_dof = fstop is not None
        if fstop is not None:
            cam_data.dof.aperture_fstop = fstop
            cam_data.dof.aperture_blades = 0
            cam_data.dof.focus_distance = focus if focus is not None else dist
        self.cam = cam
        self.dist = dist
        m = cam.matrix_world.to_3x3()
        self.right = (m @ Vector((1, 0, 0))).normalized()
        self.up = (m @ Vector((0, 1, 0))).normalized()
        self.fwd = (m @ Vector((0, 0, -1))).normalized()

    def cam_point(self, x, y, depth):
        """World point x/y (in frame units of the target plane) at signed depth behind the target."""
        return self.target + self.right * x + self.up * y + self.fwd * depth

    def area(self, name, rel, power, size, color=(1, 1, 1), spread=None, at=None):
        """Area light at camera-relative offset rel=(right, up, back) times scene scale, aimed at the target."""
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = power
        ld.shape = "DISK"
        ld.size = size
        ld.color = color
        if spread is not None:
            ld.spread = math.radians(spread)
        try:
            ld.cycles.cast_shadow = True
        except Exception:
            pass
        lo = bpy.data.objects.new(name, ld)
        bpy.context.scene.collection.objects.link(lo)
        tgt = Vector(at) if at is not None else self.target
        lo.location = tgt + self.right * rel[0] + self.up * rel[1] - self.fwd * (-rel[2])
        look_at(lo, tgt)
        return lo

    def rim_key(self, scale, power, color=(1.0, 0.96, 0.9), size_frac=0.12, side=-1.0, height=0.85, back=1.15,
                fill_power=0.0, fill_color=(0.8, 0.85, 1.0)):
        """THE light: one small, hard area light behind and above the specimen (rim + grazing key).
        Optional very weak broad front fill so shadow sides keep a trace of form."""
        rel = (side * 0.75 * scale, height * scale, back * scale)
        rim = self.area("Rim", rel, power, size_frac * scale, color)
        if fill_power > 0:
            self.area("Fill", (-side * 1.4 * scale, 0.2 * scale, -2.2 * scale), fill_power, 3.0 * scale, fill_color)
        return rim


# --------------------------------------------------------------------------------------------- materials


def hex_lin(h, desat=0.0, value=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    c = [(1 - desat) * x + desat * lum for x in c]
    c = [x * value for x in c]
    return tuple(srgb_to_lin(x) for x in c)


def srgb_to_lin(x):
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def _sock(socks, ident):
    for s in socks:
        if s.identifier == ident:
            return s
    raise KeyError(ident)


def _n(nt, kind, loc=(0, 0)):
    n = nt.nodes.new(kind)
    n.location = loc
    return n


def specimen_material(name, base, sss=0.45, sss_radius=(1.0, 0.45, 0.3), sss_scale=0.06, rough=0.62,
                      sheen=0.35, sheen_tint=(1, 1, 1), spec=0.35, bump=0.35, bump_scale=18.0, pits=0.0,
                      pit_scale=40.0, var=0.25, var_scale=2.5, edge=0.0, edge_color=None, coord="Object",
                      base2=None, base2_mix=None):
    """Matte organic specimen surface: subsurface, sheen, a fine bumpy skin, low-frequency tone variation and an
    optional faint edge glow (the electron-microscope 'edge effect')."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _n(nt, "ShaderNodeOutputMaterial", (900, 0))
    p = _n(nt, "ShaderNodeBsdfPrincipled", (600, 0))
    nt.links.new(p.outputs[0], out.inputs[0])
    tc = _n(nt, "ShaderNodeTexCoord", (-900, 0))
    co = tc.outputs[coord]

    # tone variation
    nv = _n(nt, "ShaderNodeTexNoise", (-600, 300))
    nv.inputs["Scale"].default_value = var_scale
    nv.inputs["Detail"].default_value = 3.0
    nt.links.new(co, nv.inputs["Vector"])
    ramp = _n(nt, "ShaderNodeMapRange", (-400, 300))
    ramp.inputs["From Min"].default_value = 0.3
    ramp.inputs["From Max"].default_value = 0.7
    ramp.inputs["To Min"].default_value = 1.0 - var
    ramp.inputs["To Max"].default_value = 1.0 + var * 0.5
    nt.links.new(nv.outputs["Fac"], ramp.inputs["Value"])
    col = _n(nt, "ShaderNodeRGB", (-400, 500))
    col.outputs[0].default_value = (*base, 1.0)
    cur = col.outputs[0]
    if base2 is not None:
        col2 = _n(nt, "ShaderNodeRGB", (-400, 650))
        col2.outputs[0].default_value = (*base2, 1.0)
        mixc = _n(nt, "ShaderNodeMix", (-200, 600))
        mixc.data_type = "RGBA"
        if base2_mix is None:
            n2 = _n(nt, "ShaderNodeTexNoise", (-600, 650))
            n2.inputs["Scale"].default_value = var_scale * 0.7
            nt.links.new(co, n2.inputs["Vector"])
            mr = _n(nt, "ShaderNodeMapRange", (-400, 800))
            mr.inputs["From Min"].default_value = 0.42
            mr.inputs["From Max"].default_value = 0.62
            nt.links.new(n2.outputs["Fac"], mr.inputs["Value"])
            nt.links.new(mr.outputs[0], _sock(mixc.inputs, "Factor_Float"))
        else:
            nt.links.new(base2_mix(nt, co), _sock(mixc.inputs, "Factor_Float"))
        nt.links.new(cur, _sock(mixc.inputs, "A_Color"))
        nt.links.new(col2.outputs[0], _sock(mixc.inputs, "B_Color"))
        cur = _sock(mixc.outputs, "Result_Color")
    mul = _n(nt, "ShaderNodeVectorMath", (0, 400))
    mul.operation = "SCALE"
    nt.links.new(cur, mul.inputs[0])
    nt.links.new(ramp.outputs[0], mul.inputs["Scale"])
    nt.links.new(mul.outputs[0], p.inputs["Base Color"])

    p.inputs["Subsurface Weight"].default_value = sss
    p.inputs["Subsurface Radius"].default_value = sss_radius
    p.inputs["Subsurface Scale"].default_value = sss_scale
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Sheen Weight"].default_value = sheen
    p.inputs["Sheen Roughness"].default_value = 0.45
    p.inputs["Sheen Tint"].default_value = (*sheen_tint, 1.0)
    try:
        p.subsurface_method = "RANDOM_WALK_SKIN"
    except Exception:
        pass

    # fine skin: noise bump plus optional voronoi pits
    hgt = None
    if bump > 0:
        nb = _n(nt, "ShaderNodeTexNoise", (-600, -200))
        nb.inputs["Scale"].default_value = bump_scale
        nb.inputs["Detail"].default_value = 8.0
        nb.inputs["Roughness"].default_value = 0.62
        nt.links.new(co, nb.inputs["Vector"])
        hgt = nb.outputs["Fac"]
    if pits > 0:
        vo = _n(nt, "ShaderNodeTexVoronoi", (-600, -450))
        vo.feature = "SMOOTH_F1"
        vo.inputs["Scale"].default_value = pit_scale
        nt.links.new(co, vo.inputs["Vector"])
        pm = _n(nt, "ShaderNodeMath", (-400, -450))
        pm.operation = "MULTIPLY"
        pm.inputs[1].default_value = pits
        nt.links.new(vo.outputs["Distance"], pm.inputs[0])
        if hgt is not None:
            add = _n(nt, "ShaderNodeMath", (-250, -300))
            add.operation = "ADD"
            nt.links.new(hgt, add.inputs[0])
            nt.links.new(pm.outputs[0], add.inputs[1])
            hgt = add.outputs[0]
        else:
            hgt = pm.outputs[0]
    if hgt is not None:
        bn = _n(nt, "ShaderNodeBump", (300, -250))
        bn.inputs["Strength"].default_value = bump if bump > 0 else 0.4
        bn.inputs["Distance"].default_value = 0.02
        nt.links.new(hgt, bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], p.inputs["Normal"])

    if edge > 0:
        lw = _n(nt, "ShaderNodeLayerWeight", (0, -600))
        lw.inputs["Blend"].default_value = 0.5
        pw = _n(nt, "ShaderNodeMath", (200, -600))
        pw.operation = "POWER"
        pw.inputs[1].default_value = 3.0
        nt.links.new(lw.outputs["Facing"], pw.inputs[0])
        sc = _n(nt, "ShaderNodeMath", (350, -600))
        sc.operation = "MULTIPLY"
        sc.inputs[1].default_value = edge
        nt.links.new(pw.outputs[0], sc.inputs[0])
        nt.links.new(sc.outputs[0], p.inputs["Emission Strength"])
        p.inputs["Emission Color"].default_value = (*(edge_color or base), 1.0)
    return m


# ---------------------------------------------------------------------------------------------- geometry


class MB:
    """Accumulates vertices/faces and builds one mesh object (fast path through from_pydata)."""

    def __init__(self):
        self.v = []
        self.f = []

    def _add(self, verts, faces):
        o = len(self.v)
        self.v.extend(verts)
        self.f.extend([tuple(i + o for i in fc) for fc in faces])

    def lathe(self, profile, segs, M=Matrix(), sx=1.0, sy=1.0, phase=0.0, wobble=None):
        """Surface of revolution around local +Z. profile: [(z, r), ...] bottom to top; r==0 makes a pole."""
        verts, faces, rings = [], [], []
        for (z, r) in profile:
            if r <= 1e-9:
                rings.append([len(verts)])
                verts.append(M @ Vector((0, 0, z)))
            else:
                ring = []
                for k in range(segs):
                    a = phase + 2 * math.pi * k / segs
                    rr = r * (1.0 + (wobble(a, z) if wobble else 0.0))
                    ring.append(len(verts))
                    verts.append(M @ Vector((math.cos(a) * rr * sx, math.sin(a) * rr * sy, z)))
                rings.append(ring)
        for a, b in zip(rings[:-1], rings[1:]):
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                for k in range(segs):
                    faces.append((a[0], b[k], b[(k + 1) % segs]))
            elif len(b) == 1:
                for k in range(segs):
                    faces.append((a[k], b[0], a[(k + 1) % segs]))
            else:
                for k in range(segs):
                    faces.append((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
        if len(rings[0]) > 1:
            faces.append(tuple(reversed(rings[0])))
        if len(rings[-1]) > 1:
            faces.append(tuple(rings[-1]))
        self._add(verts, faces)

    def sphere(self, c, r, segs=10, rings=7, scale=(1, 1, 1), M=None):
        prof = []
        for i in range(rings + 1):
            t = math.pi * i / rings
            prof.append((-math.cos(t) * r * scale[2], math.sin(t) * r))
        if M is None:
            M = Matrix.Translation(Vector(c))
        self.lathe(prof, segs, M, scale[0], scale[1])

    def sweep(self, pts, radii, segs=8, cap=True, cross=None, twist=0.0):
        """Tube along a polyline (parallel transport frames). radii: float or per-point list.
        cross(i, k) -> optional (dx, dy) multiplier pair for ribbon/irregular sections."""
        n = len(pts)
        if n < 2:
            return
        pts = [Vector(p) for p in pts]
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * n
        T = []
        for i in range(n):
            a = pts[max(i - 1, 0)]
            b = pts[min(i + 1, n - 1)]
            T.append((b - a).normalized())
        t0 = T[0]
        ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
        N = t0.cross(ref).normalized()
        frames = []
        for i in range(n):
            if i > 0:
                q = T[i - 1].rotation_difference(T[i])
                N = (q @ N).normalized()
                N = (N - T[i] * N.dot(T[i])).normalized()
            B = T[i].cross(N)
            frames.append((N, B))
        verts, faces = [], []
        for i in range(n):
            N, B = frames[i]
            tw = twist * i
            for k in range(segs):
                a = 2 * math.pi * k / segs + tw
                cx, cy = math.cos(a), math.sin(a)
                if cross:
                    mx, my = cross(i, k)
                    cx *= mx
                    cy *= my
                verts.append(pts[i] + (N * cx + B * cy) * radii[i])
        for i in range(n - 1):
            for k in range(segs):
                a0 = i * segs + k
                a1 = i * segs + (k + 1) % segs
                faces.append((a0, a1, a1 + segs, a0 + segs))
        if cap:
            c0 = len(verts)
            verts.append(pts[0] - T[0] * radii[0] * 0.6)
            c1 = len(verts)
            verts.append(pts[-1] + T[-1] * radii[-1] * 0.6)
            for k in range(segs):
                faces.append((c0, (k + 1) % segs, k))
                faces.append((c1, (n - 1) * segs + k, (n - 1) * segs + (k + 1) % segs))
        self._add(verts, faces)

    def build(self, name, mat=None, smooth=True, subsurf=0, coll=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in self.v], [], self.f)
        me.validate(clean_customdata=False)
        if smooth:
            me.shade_smooth()
        ob = bpy.data.objects.new(name, me)
        (coll or bpy.context.scene.collection).objects.link(ob)
        if mat is not None:
            me.materials.append(mat)
        if subsurf:
            md = ob.modifiers.new("Sub", "SUBSURF")
            md.levels = subsurf
            md.render_levels = subsurf
        return ob


def frame_z(direction, origin=(0, 0, 0), spin=0.0):
    """Matrix whose local +Z points along direction, at origin."""
    d = Vector(direction).normalized()
    q = d.to_track_quat("Z", "Y")
    M = q.to_matrix().to_4x4()
    if spin:
        M = M @ Matrix.Rotation(spin, 4, "Z")
    M.translation = Vector(origin)
    return M


def smooth_path(p0, d0, length, steps, wander=0.3, rng=None, seed=0.0, pull=None, pull_w=0.0):
    """A gently wandering curve: start point, start direction, length. Noise-steered."""
    rng = rng or random
    pts = [Vector(p0)]
    d = Vector(d0).normalized()
    step = length / steps
    off = Vector((rng.random() * 100, rng.random() * 100, rng.random() * 100))
    for i in range(steps):
        p = pts[-1]
        nz = noise.noise_vector(p * 0.9 + off)
        d = (d + nz * wander * 0.35).normalized()
        if pull is not None:
            d = (d + (Vector(pull) * pull_w)).normalized()
        pts.append(p + d * step)
    return pts


def rand_unit(rng):
    while True:
        v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        if 0.05 < v.length <= 1.0:
            return v.normalized()


def any_perp(v):
    v = Vector(v).normalized()
    ref = Vector((0, 0, 1)) if abs(v.z) < 0.9 else Vector((1, 0, 0))
    return v.cross(ref).normalized()


def path_frames(pts):
    """Parallel-transport frames (T, N, B) along a polyline."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    T = []
    for i in range(n):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        T.append((b - a).normalized())
    N = any_perp(T[0])
    out = []
    for i in range(n):
        if i > 0:
            q = T[i - 1].rotation_difference(T[i])
            N = (q @ N).normalized()
            N = (N - T[i] * N.dot(T[i])).normalized()
        out.append((T[i], N, T[i].cross(N)))
    return out


def frame_matrix(p, T, N, B):
    M = Matrix((N, B, T)).transposed().to_4x4()
    M.translation = Vector(p)
    return M


def resample(pts, step):
    """Polyline resampled at a fixed arc-length step."""
    pts = [Vector(p) for p in pts]
    out = [pts[0]]
    acc = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        seg = (b - a).length
        t = step - acc
        while t <= seg:
            out.append(a.lerp(b, t / seg))
            t += step
        acc = seg - (t - step)
    if (out[-1] - pts[-1]).length > step * 0.3:
        out.append(pts[-1])
    return out


def metaball(name, elems, mat, M=Matrix(), res=0.03, threshold=0.6):
    """elems: [(co, radius, (sx, sy, sz) or None, rotation quaternion or None)]."""
    mb = bpy.data.metaballs.new(name)
    mb.resolution = res * 1.6
    mb.render_resolution = res
    mb.threshold = threshold
    ob = bpy.data.objects.new(name, mb)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = M
    for co, r, sz, rot in elems:
        e = mb.elements.new()
        e.co = co
        e.radius = r
        if sz is not None:
            e.type = "ELLIPSOID"
            e.size_x, e.size_y, e.size_z = sz
        if rot is not None:
            e.rotation = rot
    if mat is not None:
        mb.materials.append(mat)
    return ob


def displace(ob, strength, size, kind="CLOUDS", depth=2, mid=0.5, levels=0):
    if levels:
        sd = ob.modifiers.new("SubD", "SUBSURF")
        sd.levels = levels
        sd.render_levels = levels
    tex = bpy.data.textures.new(ob.name + "_tex", kind)
    tex.noise_scale = size
    try:
        tex.noise_depth = depth
    except Exception:
        pass
    md = ob.modifiers.new("Disp", "DISPLACE")
    md.texture = tex
    md.strength = strength
    md.mid_level = mid
    md.texture_coords = "LOCAL"
    return md


def render(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
