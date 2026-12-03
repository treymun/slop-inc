"""Sets for the real-history tapes of 2019 and today (1997 camcorder look). Registered in tape_sets.py.

Twelve news events filmed by somebody in the crowd (or off a TV): the first black-hole picture at a press conference,
Notre-Dame burning, the red Black Summer sky over a beach, a crewed launch seen from the Florida coast, a rover landing
cheered in mission control, a container ship wedged in the Suez Canal, a World Cup kick-off in Mexico City, fireworks
over tall ships for the 250th Fourth of July, the August 2026 eclipse at sunset over Spain, the 2027 eclipse at midday in
Luxor, the Los Angeles opening ceremony and Apophis crossing the stars.

Same conventions as tape_sets.py (metres, floor at z=0, the camera at -Y looking toward +Y, people face -Y) but these
are mostly big outdoor places: the sky is the world shader (a gradient seen only by camera rays, a flat ambient for the
lighting), the camera's clip range is opened up in each builder's "post", and the big effects are built here:
  - seg_cloud(): per-frame camera-facing streak meshes (firework stars, embers, sparks), drawn in "post" once the
    camera exists, each visible for exactly one frame (so they need no motion blur and never ghost);
  - flame billboards (procedural flame shader, kept upright and turned to the camera with a Locked Track);
  - volume smoke plumes (Principled Volume with drifting noise, lit from below by the fire);
  - cheap crowd figures (low-poly bodies merged into one mesh, bobbing / jumping through shape keys).
No real person's likeness, no logos: every sign and screen is made up. Textures: make_textures_hist.py (hi_*.png).
"""

import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import hist_people as HP
import tape_lib as _TL
from tape_lib import FLICKER, ball, box, cyl, light, mat, quad, slab, world


# ================================================================================================ basics
def _frames():
    return _TL.FRAMES


def _scene():
    return bpy.context.scene


def _interp(owner, kind="LINEAR", path=None):
    ad = getattr(owner, "animation_data", None)
    if ad and ad.action:
        for fc in _TL._fcurves(ad.action):
            if path is None or fc.data_path.startswith(path):
                for kp in fc.keyframe_points:
                    kp.interpolation = kind


def keyed(keys, f, default=0.0, smooth=True):
    """Smoothstep (or linear) between [frame, value] keys."""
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


def node_mat(name, blend=None):
    """Empty node material (just the output). blend: None / "BLENDED" / "DITHERED"."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    if blend:
        try:
            m.surface_render_method = blend
        except Exception:
            m.blend_method = "BLEND"
        m.use_backface_culling = False
    return m, nt, out


def time_node(nt, rate=1.0):
    """A Value node that counts rate units per frame (linear keys, extrapolated)."""
    v = nt.nodes.new("ShaderNodeValue")
    n = _frames() + 10
    v.outputs[0].default_value = 0.0
    v.outputs[0].keyframe_insert("default_value", frame=0)
    v.outputs[0].default_value = rate * n
    v.outputs[0].keyframe_insert("default_value", frame=n)
    _interp(nt)
    return v.outputs[0]


def math_node(nt, op, a, b=None, c=None):
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            m.inputs[i].default_value = x
        else:
            nt.links.new(x, m.inputs[i])
    return m.outputs[0]


def ramp_node(nt, fac, stops, interp="LINEAR"):
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = interp
    els = r.color_ramp.elements
    while len(els) < len(stops):
        els.new(0.5)
    for e, (pos, col) in zip(els, stops):
        e.position = pos
        e.color = (*col[:3], col[3] if len(col) > 3 else 1.0)
    nt.links.new(fac, r.inputs[0])
    return r


def emit_mat(name, color, strength, alpha=None):
    return mat(name, color, emit=color, emit_strength=strength, rough=0.6, alpha=alpha)


def emit_sock(m):
    """The emission-strength input of an emit_mat / mat material (to key it)."""
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]


def haze_box(name, half, center, density, color=(0.8, 0.82, 0.86), emit=None, emit_strength=0.0, anis=0.2):
    """Finite haze: one big uniform volume box (an EEVEE world volume is infinite and would black out the sky)."""
    m, nt, out = node_mat(name)
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = density
    pv.inputs["Color"].default_value = (*color, 1)
    pv.inputs["Anisotropy"].default_value = anis
    if emit:
        pv.inputs["Emission Color"].default_value = (*emit, 1)
        pv.inputs["Emission Strength"].default_value = emit_strength
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    ob = box(name, (2.0 * half[0], 2.0 * half[1], 2.0 * half[2]), center, m)
    no_shadow(ob)
    return ob


def mesh_from(name, verts, faces, m=None, smooth=False, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    ob.location = loc
    if m:
        me.materials.append(m)
    return ob


def no_shadow(ob):
    for k in ("visible_shadow",):
        try:
            setattr(ob, k, False)
        except Exception:
            pass
    return ob


def hide_keys(ob, shown):
    """shown: [[frame, 0|1], ...] -> keyed hide_render (and viewport) steps."""
    for f in range(0, _frames() + 2):
        v = 1
        for kf, kv in shown:
            if f >= kf:
                v = kv
        ob.hide_render = v < 0.5
        ob.keyframe_insert("hide_render", frame=f)


def join(objs, name):
    objs = [o for o in objs if o is not None]
    if not objs:
        return None
    if len(objs) == 1:
        objs[0].name = name
        return objs[0]
    ctx = {"active_object": objs[0], "selected_editable_objects": objs, "selected_objects": objs, "object": objs[0]}
    with bpy.context.temp_override(**ctx):
        bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


# ================================================================================================ sky, sun, fog, glare
def sky_world(stops, light=(0.3, 0.32, 0.36), light_strength=0.5, ground=None, stars=None, stars_strength=1.0,
              glow_dir=None, glow_col=(1.0, 0.6, 0.3), glow_pow=6.0, glow_strength=0.0, sky_strength=1.0, keys=None,
              horizon=None, stops2=None):
    """World: camera rays see a vertical gradient (stops: [(height 0..1 above the horizon, rgb), ...]) plus an optional
    equirect star map and a glow around glow_dir; every other ray sees a flat `light` ambient. keys: {"sky": [[f, k]],
    "light": [[f, k]], "stars": [[f, k]], "glow": [[f, k]], "horizon": [[f, k]]} multiply those terms over time (an
    eclipse). horizon: (rgb, width, strength) adds a band of light all round the horizon (width in 0..1 height units),
    e.g. the 360-degree sunset glow under a total eclipse. stops2: a second gradient added on top, scaled by key "sky2"
    (crossfade a sunset sky into a totality sky)."""
    w = bpy.data.worlds.new("hist_world")
    _scene().world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    r = ramp_node(nt, sep.outputs["Z"], stops)
    if ground is not None:
        # below the horizon: a flat ground colour (most sets have real ground there anyway)
        below = math_node(nt, "LESS_THAN", sep.outputs["Z"], 0.0)
        mg = nt.nodes.new("ShaderNodeMix")
        mg.data_type = "RGBA"
        nt.links.new(below, mg.inputs[0])
        nt.links.new(r.outputs[0], mg.inputs[6])
        mg.inputs[7].default_value = (*ground, 1)
        col = mg.outputs[2]
    else:
        col = r.outputs[0]

    def scaled(sock, name, k0):
        v = nt.nodes.new("ShaderNodeValue")
        v.outputs[0].default_value = k0
        if keys and keys.get(name):
            for f, k in keys[name]:
                v.outputs[0].default_value = k
                v.outputs[0].keyframe_insert("default_value", frame=f)
        mm = nt.nodes.new("ShaderNodeVectorMath")
        mm.operation = "SCALE"
        nt.links.new(sock, mm.inputs[0])
        nt.links.new(v.outputs[0], mm.inputs["Scale"])
        return mm.outputs[0]

    col = scaled(col, "sky", sky_strength)
    if stops2:
        r2 = ramp_node(nt, sep.outputs["Z"], stops2)
        c2 = scaled(r2.outputs[0], "sky2", 0.0)
        add2 = nt.nodes.new("ShaderNodeVectorMath")
        add2.operation = "ADD"
        nt.links.new(col, add2.inputs[0])
        nt.links.new(c2, add2.inputs[1])
        col = add2.outputs[0]
    if horizon is not None:
        hc, hw, hs = horizon
        band = math_node(nt, "MAXIMUM", math_node(nt, "SUBTRACT", 1.0, math_node(
            nt, "DIVIDE", math_node(nt, "ABSOLUTE", sep.outputs["Z"]), hw)), 0.0)
        band = math_node(nt, "MULTIPLY", band, band)
        hcv = nt.nodes.new("ShaderNodeVectorMath")
        hcv.operation = "SCALE"
        hcv.inputs[0].default_value = hc
        nt.links.new(band, hcv.inputs["Scale"])
        ha = scaled(hcv.outputs[0], "horizon", hs)
        hadd = nt.nodes.new("ShaderNodeVectorMath")
        hadd.operation = "ADD"
        nt.links.new(col, hadd.inputs[0])
        nt.links.new(ha, hadd.inputs[1])
        col = hadd.outputs[0]
    if glow_dir is not None:
        d = Vector(glow_dir).normalized()
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        nt.links.new(tc.outputs["Generated"], dot.inputs[0])
        dot.inputs[1].default_value = tuple(d)
        g = math_node(nt, "MAXIMUM", dot.outputs["Value"], 0.0)
        g = math_node(nt, "POWER", g, glow_pow)
        gc = nt.nodes.new("ShaderNodeVectorMath")
        gc.operation = "SCALE"
        gc.inputs[0].default_value = glow_col
        nt.links.new(g, gc.inputs["Scale"])
        ga = scaled(gc.outputs[0], "glow", glow_strength)
        add = nt.nodes.new("ShaderNodeVectorMath")
        add.operation = "ADD"
        nt.links.new(col, add.inputs[0])
        nt.links.new(ga, add.inputs[1])
        col = add.outputs[0]
    if stars:
        et = nt.nodes.new("ShaderNodeTexEnvironment")
        et.image = _TL.image(stars, closest=False)
        et.interpolation = "Linear"
        sa = scaled(et.outputs["Color"], "stars", stars_strength)
        add = nt.nodes.new("ShaderNodeVectorMath")
        add.operation = "ADD"
        nt.links.new(col, add.inputs[0])
        nt.links.new(sa, add.inputs[1])
        col = add.outputs[0]
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    rgb = nt.nodes.new("ShaderNodeRGB")
    rgb.outputs[0].default_value = (*light, 1)
    lv = scaled(rgb.outputs[0], "light", light_strength * _TL.AMBIENT_SCALE)
    nt.links.new(lv, mx.inputs[6])
    nt.links.new(col, mx.inputs[7])
    nt.links.new(mx.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = 1.0
    return w


def world_fog(density, color=(0.6, 0.6, 0.62), anis=0.0, emit=None, emit_strength=0.0, end=600.0):
    """Uniform world volume (haze / smoke-filled air)."""
    w = _scene().world
    nt = w.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = density
    pv.inputs["Color"].default_value = (*color, 1)
    pv.inputs["Anisotropy"].default_value = anis
    if emit:
        pv.inputs["Emission Color"].default_value = (*emit, 1)
        pv.inputs["Emission Strength"].default_value = emit_strength
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    ee = _scene().eevee
    for k, v in (("volumetric_end", end), ("volumetric_start", 0.5), ("volumetric_tile_size", "4"),
                 ("volumetric_samples", 96)):
        try:
            setattr(ee, k, v)
        except Exception:
            pass
    return pv


def volume_range(end, start=0.5, tile="4", samples=96):
    ee = _scene().eevee
    for k, v in (("volumetric_end", end), ("volumetric_start", start), ("volumetric_tile_size", tile),
                 ("volumetric_samples", samples)):
        try:
            setattr(ee, k, v)
        except Exception:
            pass


def sun(az, el, color, strength, angle=1.0, shadow=True, name="sun"):
    """Sun from azimuth (deg, 0 = from +Y, 90 = from +X) and elevation (deg)."""
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))  # toward the sun
    ld = bpy.data.lights.new(name, "SUN")
    ld.color = color
    ld.energy = strength * _TL.LIGHT_SCALE
    ld.angle = math.radians(angle)
    try:
        ld.use_shadow = shadow
    except Exception:
        pass
    ob = bpy.data.objects.new(name, ld)
    _TL.col().objects.link(ob)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (-d).to_track_quat("-Z", "Y")
    return ob


def glare(kind="Bloom", threshold=0.9, strength=0.6, size=0.5, quality="Medium", smooth=0.1):
    """Compositor bloom: camcorder CCDs smear and bloom bright lights."""
    sc = _scene()
    ng = bpy.data.node_groups.new("hist_comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers")
    gl = ng.nodes.new("CompositorNodeGlare")
    go = ng.nodes.new("NodeGroupOutput")
    for k, v in (("Type", kind), ("Quality", quality), ("Threshold", threshold), ("Strength", strength),
                 ("Size", size), ("Smoothness", smooth)):
        try:
            gl.inputs[k].default_value = v
        except Exception:
            pass
    ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ng.links.new(gl.outputs["Image"], go.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True
    return gl


def open_camera(cam, far=4000.0, near=0.1):
    cam.data.clip_end = far
    cam.data.clip_start = near


def cam_mats(cam, frames):
    """Camera world matrices per frame (1-based list index f-1)."""
    sc = _scene()
    out = []
    for f in range(1, frames + 1):
        sc.frame_set(f)
        out.append(cam.matrix_world.copy())
    sc.frame_set(1)
    return out


# ================================================================================================ streak clouds
def cloud_mat(name, alpha=True):
    """Emissive streaks coloured by the 'col' corner attribute (rgb = emission, a = opacity)."""
    m, nt, out = node_mat(name, "BLENDED" if alpha else None)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "col"
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(at.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    if alpha:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(at.outputs["Alpha"], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def seg_cloud(name, frames, cmats, segs_fn, m, shadow=False):
    """One mesh per frame of camera-facing quads, visible for that frame only (keyed half a frame either side, so
    motion-blur samples never see the neighbours). segs_fn(f) -> (a (M,3), b (M,3), width (M,), col_a (M,4),
    col_b (M,4)) or None: each segment runs a -> b and fades from col_a to col_b."""
    obs = []
    for f in range(1, frames + 1):
        res = segs_fn(f)
        if res is None:
            continue
        a, b, w, ca, cb = res
        if len(a) == 0:
            continue
        cpos = np.array(cmats[f - 1].translation, np.float64)
        cup = np.array(cmats[f - 1].to_3x3() @ Vector((0, 1, 0)), np.float64)
        d = b - a
        ln = np.linalg.norm(d, axis=1, keepdims=True)
        mid = (a + b) * 0.5
        v = cpos[None, :] - mid
        side = np.cross(d, v)
        sl = np.linalg.norm(side, axis=1, keepdims=True)
        short = (ln[:, 0] < 1e-6) | (sl[:, 0] < 1e-9)
        if short.any():
            alt = np.cross(np.repeat(cup[None, :], len(a), 0), v)
            side[short] = alt[short]
            sl = np.linalg.norm(side, axis=1, keepdims=True)
        side = side / np.maximum(sl, 1e-9) * (w[:, None] * 0.5)
        dn = np.where(ln > 1e-6, d / np.maximum(ln, 1e-9), np.cross(side, v) / np.maximum(
            np.linalg.norm(np.cross(side, v), axis=1, keepdims=True), 1e-9))
        ext = dn * (w[:, None] * 0.5)
        a2, b2 = a - ext, b + ext
        n = len(a)
        verts = np.empty((n * 4, 3))
        verts[0::4] = a2 - side
        verts[1::4] = a2 + side
        verts[2::4] = b2 + side
        verts[3::4] = b2 - side
        faces = np.arange(n * 4).reshape(n, 4)
        me = bpy.data.meshes.new(f"{name}_{f:04d}")
        me.vertices.add(n * 4)
        me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
        me.loops.add(n * 4)
        me.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
        me.polygons.add(n)
        me.polygons.foreach_set("loop_start", (np.arange(n) * 4).astype(np.int32))
        me.polygons.foreach_set("loop_total", np.full(n, 4, np.int32))
        me.update()
        attr = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
        cols = np.empty((n * 4, 4), np.float32)
        cols[0::4] = ca
        cols[1::4] = ca
        cols[2::4] = cb
        cols[3::4] = cb
        attr.data.foreach_set("color", cols.ravel())
        me.materials.append(m)
        ob = bpy.data.objects.new(f"{name}_{f:04d}", me)
        _TL.col().objects.link(ob)
        if not shadow:
            no_shadow(ob)
        for (fr, hid) in ((f - 0.5, False), (f + 0.5, True)):
            ob.hide_render = hid
            ob.keyframe_insert("hide_render", frame=fr)
        if f > 1:
            ob.hide_render = True
            ob.keyframe_insert("hide_render", frame=0)
        _interp(ob, "CONSTANT")
        obs.append(ob)
    return obs


# ================================================================================================ fireworks
FW_COLORS = {"red": (1.0, 0.12, 0.08), "white": (1.0, 0.95, 0.85), "blue": (0.25, 0.35, 1.0), "gold": (1.0, 0.62, 0.2),
             "green": (0.25, 1.0, 0.35), "purple": (0.75, 0.25, 1.0), "silver": (0.85, 0.9, 1.0), "orange": (1.0, 0.4, 0.08)}


class Firework:
    """One shell: a rising gold trail from `launch`, then a burst at `at` on frame `f0` (peony / willow / ring /
    crackle). Stars fly out with drag, fall with gravity, flicker out. Light flash keyed in the set; streaks in post."""

    def __init__(self, at, f0, color="red", kind="peony", n=90, speed=26.0, life=55, launch=None, rise=22, seed=0,
                 color2=None, size=1.0, light_e=60000.0, light_col=None, radius=None):
        if radius:
            speed = radius * (2.6 if kind == "willow" else 1.6)
        self.at = np.array(at, np.float64)
        self.f0 = f0
        self.col = np.array(FW_COLORS.get(color, color) if isinstance(color, str) else color, np.float64)
        self.col2 = np.array(FW_COLORS.get(color2, color2) if isinstance(color2, str) else color2,
                             np.float64) if color2 else None
        self.kind = kind
        self.n = n
        self.speed = speed * size
        self.life = life
        self.launch = np.array(launch, np.float64) if launch is not None else None
        self.rise = rise
        rng = np.random.default_rng(seed + 977)
        if kind == "ring":
            ax = rng.normal(size=3)
            ax /= np.linalg.norm(ax)
            t = np.linspace(0, 2 * np.pi, n, endpoint=False)
            u = np.cross(ax, [0, 0, 1.0])
            u /= np.linalg.norm(u) + 1e-9
            v = np.cross(ax, u)
            self.dirs = np.outer(np.cos(t), u) + np.outer(np.sin(t), v)
        else:
            d = rng.normal(size=(n, 3))
            self.dirs = d / np.linalg.norm(d, axis=1, keepdims=True)
        self.vmul = rng.uniform(0.85, 1.12, n) if kind != "ring" else np.ones(n)
        self.flick = rng.random((n, 400))
        self.lifev = rng.uniform(0.75, 1.15, n)
        self.light_e = light_e
        self.light_col = light_col

    def pos(self, t):
        """Star positions t seconds after the burst."""
        k = 1.6 if self.kind != "willow" else 2.6
        g = 4.0 if self.kind != "willow" else 7.0
        r = self.speed * (1 - np.exp(-k * t)) / k
        p = self.at[None, :] + self.dirs * (r * self.vmul)[:, None]
        p[:, 2] -= 0.5 * g * t * t
        return p

    def segs(self, f, fps):
        A, B, W, CA, CB = [], [], [], [], []
        # rising shell
        if self.launch is not None and self.f0 - self.rise <= f < self.f0:
            u0 = (f - (self.f0 - self.rise)) / self.rise
            u1 = max(0.0, u0 - 0.18)
            ease = lambda u: 1 - (1 - u) ** 1.6
            pa = self.launch + (self.at - self.launch) * ease(u1)
            pb = self.launch + (self.at - self.launch) * ease(u0)
            A.append(pa)
            B.append(pb)
            W.append(0.5)
            CA.append([1.0, 0.55, 0.15, 0.0])
            CB.append([3.0, 2.0, 0.9, 1.0])
        t = (f - self.f0) / fps
        if t >= 0 and f - self.f0 <= self.life * 1.2:
            trail = 0.10 if self.kind != "willow" else 0.45
            nseg = 1 if self.kind != "willow" else 4
            age = (f - self.f0) / self.life / self.lifev
            alive = age < 1.0
            bright = np.clip(1.0 - age, 0, 1) ** 0.7
            bright *= 1.0 + 2.5 * math.exp(-t * 9.0)           # the burst flash
            if self.kind in ("crackle",) or True:
                fl = self.flick[:, f % 400]
                late = np.clip((age - 0.55) / 0.4, 0, 1)
                bright *= np.where(fl < 0.35 * late, 0.1, 1.0)
            col = self.col
            if self.col2 is not None:
                mixu = np.clip(age * 1.6 - 0.4, 0, 1)[:, None]
                cc = self.col[None, :] * (1 - mixu) + self.col2[None, :] * mixu
            else:
                cc = np.repeat(col[None, :], self.n, 0)
            hot = math.exp(-t * 6.0)
            cc = cc * (1 - hot) + np.array([1.0, 0.95, 0.85]) * hot
            for s in range(nseg):
                ta = max(0.0, t - trail * (s + 1) / nseg)
                tb = max(0.0, t - trail * s / nseg)
                pa, pb = self.pos(ta), self.pos(tb)
                fa = (1.0 - (s + 1) / nseg) if nseg > 1 else 0.15
                fb = 1.0 - s / nseg
                m = alive
                A.extend(pa[m])
                B.extend(pb[m])
                W.extend([0.55 if self.kind != "willow" else 0.45] * int(m.sum()))
                e = (bright[m] * 6.0)[:, None]
                CA.extend(np.concatenate([cc[m] * e * fa, (fa * np.ones((m.sum(), 1)))], 1))
                CB.extend(np.concatenate([cc[m] * e * fb, (fb * np.ones((m.sum(), 1)))], 1))
        if not A:
            return None
        return np.array(A), np.array(B), np.array(W, np.float64), np.array(CA, np.float32), np.array(CB, np.float32)

    def flash_light(self, name):
        lc = self.light_col or tuple(np.clip(self.col * 0.6 + 0.4, 0, 1))
        lo = light(name, "POINT", tuple(self.at), lc, 0.0, size=12.0, shadow=False)
        for f in range(0, _frames() + 2):
            k = f - self.f0
            e = 0.0 if k < 0 else math.exp(-k / 9.0) * (1.0 if k < self.life else 0.0)
            lo.data.energy = self.light_e * e * _TL.LIGHT_SCALE
            lo.data.keyframe_insert("energy", frame=f)
        return lo


def fireworks_post(name, shells, frames, cmats, fps=30, width=1.0, reflect=None):
    """All shells as one streak cloud. width scales the stars; reflect = water height: a dimmer, rippled, stretched
    mirror image of every star on the water (screen-space reflections miss most of the sky)."""
    m = cloud_mat(f"{name}_mat")
    rng = np.random.default_rng(5)

    def fn(f):
        parts = [s.segs(f, fps) for s in shells]
        parts = [p for p in parts if p is not None]
        if not parts:
            return None
        a, b, w, ca, cb = (np.concatenate([p[i] for p in parts]) for i in range(5))
        w = w * width
        if reflect is not None:
            ra, rb = a.copy(), b.copy()
            ra[:, 2] = 2 * reflect - ra[:, 2]
            rb[:, 2] = 2 * reflect - rb[:, 2]
            # ripples: horizontal jitter growing toward the viewer, vertical smear
            j = rng.normal(0, 1.0, (len(a), 1)) * np.array([[3.0, 0.0, 0.0]])
            ra += j
            rb += j
            rb[:, 2] -= 4.0
            k = np.array([0.22, 0.22, 0.22, 0.6], np.float32)
            a, b = np.concatenate([a, ra]), np.concatenate([b, rb])
            w = np.concatenate([w, w * 1.6])
            ca = np.concatenate([ca, ca * k])
            cb = np.concatenate([cb, cb * k])
        return a, b, w, ca, cb
    return seg_cloud(name, frames, cmats, fn, m)


# ================================================================================================ embers / sparks
def embers_post(name, frames, cmats, box_, n=200, rise=(1.0, 3.0), drift=(1.5, 0.0), turb=0.8, size=0.08,
                color=(1.0, 0.45, 0.1), strength=8.0, seed=1, trail=2, fps=30, burst=None):
    """Glowing embers drifting up through box_ ((x0, x1), (y0, y1), (z0, z1)): smooth random walks with an updraft and
    a wind. burst: (frame, centre, speed) throws them out from a point instead (a spire falling)."""
    rng = np.random.default_rng(seed)
    (x0, x1), (y0, y1), (z0, z1) = box_
    p0 = np.stack([rng.uniform(x0, x1, n), rng.uniform(y0, y1, n), rng.uniform(z0, z1, n)], 1)
    vr = rng.uniform(*rise, n)
    ph = rng.uniform(0, 100, (n, 3))
    fq = rng.uniform(0.4, 1.2, (n, 3))
    bri = rng.uniform(0.3, 1.0, n)
    tw = rng.uniform(4, 12, n)
    tph = rng.uniform(0, 6.28, n)
    if burst:
        bf, bc, bs = burst
        d = rng.normal(size=(n, 3))
        d[:, 2] = np.abs(d[:, 2]) * 1.5
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        bv = d * rng.uniform(0.3, 1.0, (n, 1)) * bs

    def P(t):
        if burst:
            tt = np.maximum(0.0, t - (bf - 1) / fps)
            p = np.array(bc, np.float64)[None, :] + bv * (1 - np.exp(-1.2 * tt))[..., None] / 1.2
            p[:, 2] += -0.5 * 3.0 * tt * tt + vr * 0.3 * tt
            return p
        p = p0.copy()
        p[:, 2] += vr * t
        p[:, 0] += drift[0] * t
        p[:, 1] += drift[1] * t
        p += turb * np.sin(fq * t * 2.0 + ph)
        return p
    m = cloud_mat(f"{name}_mat")

    def fn(f):
        t = (f - 1) / fps
        if burst and f < burst[0]:
            return None
        a, b = P(max(0.0, t - trail / fps)), P(t)
        k = bri * (0.55 + 0.45 * np.sin(tw * t + tph))
        if burst:
            k = k * np.clip(1.0 - (f - burst[0]) / 50.0, 0, 1)
        col = np.array(color, np.float32)[None, :] * (k * strength)[:, None]
        ca = np.concatenate([col * 0.3, np.full((n, 1), 0.3)], 1)
        cb = np.concatenate([col, np.ones((n, 1))], 1)
        return a, b, np.full(n, size), ca.astype(np.float32), cb.astype(np.float32)
    return seg_cloud(name, frames, cmats, fn, m)


# ================================================================================================ flames and smoke
def flame_mat(name, strength=2.0, speed=1.2, scale=2.6, hot=(1.0, 0.7, 0.28), mid=(1.0, 0.36, 0.05),
              cool=(0.5, 0.07, 0.01), core=(1.0, 0.88, 0.55), shape=1.0, alpha=1.0, smoky=0.0):
    """Billboard flame (UV 0..1, base at v=0): a noise-torn teardrop scrolling upward, white-yellow core to deep red
    edges. Per-object random offsets so neighbouring flames never move in step."""
    m, nt, out = node_mat(name, "BLENDED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    t = time_node(nt, speed / 30.0)
    # noise coords: (u*1.4, v - t, random)
    cx = math_node(nt, "MULTIPLY", u, 1.6)
    cy = math_node(nt, "SUBTRACT", math_node(nt, "MULTIPLY", v, 1.2), t)
    rnd = math_node(nt, "MULTIPLY", oi.outputs["Random"], 37.0)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(cx, comb.inputs[0])
    nt.links.new(cy, comb.inputs[1])
    nt.links.new(rnd, comb.inputs[2])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 3.0
    nz.inputs["Roughness"].default_value = 0.55
    nt.links.new(comb.outputs[0], nz.inputs["Vector"])
    nt.links.new(math_node(nt, "MULTIPLY", t, 0.35), nz.inputs["W"])
    # teardrop: width shrinks with height; noise tears the edge
    du = math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", u, 0.5))
    du = math_node(nt, "MULTIPLY", du, 2.0)
    vv = math_node(nt, "POWER", math_node(nt, "MAXIMUM", math_node(nt, "SUBTRACT", 1.0, v), 0.0), 0.7 * shape)
    body = math_node(nt, "SUBTRACT", vv, du)
    nn = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", nz.outputs["Fac"], 0.5), 1.25)
    val = math_node(nt, "ADD", body, nn)
    base = math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", v, 8.0), 1.0)     # soft foot
    val = math_node(nt, "MULTIPLY", val, base)
    r = ramp_node(nt, val, [(0.0, (*cool, 0.0)), (0.12, (*cool, 0.65)), (0.3, (*mid, 1.0)), (0.62, (*hot, 1.0)),
                             (1.0, (*core, 1.0))])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(r.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = strength
    a = math_node(nt, "MULTIPLY", r.outputs["Alpha"], alpha)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(a, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


BILLBOARDS = []      # objects turned to the camera (upright) in post


def billboard(name, w, h, loc, m, upright=True):
    """Quad in the XZ plane with its origin at the bottom centre; turned to face the camera in post."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.verify()
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = c
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    ob.location = loc
    me.materials.append(m)
    no_shadow(ob)
    BILLBOARDS.append((ob, upright))
    return ob


def face_camera(cam):
    for ob, upright in BILLBOARDS:
        if upright:
            c = ob.constraints.new("LOCKED_TRACK")
            c.lock_axis = "LOCK_Z"
        else:
            c = ob.constraints.new("DAMPED_TRACK")
        c.target = cam
        c.track_axis = "TRACK_NEGATIVE_Y"
    BILLBOARDS.clear()


def flicker_scale(ob, amt=0.15, seed=0, hz=6.0, keys=None):
    """Flames breathe: keyed scale wobble (z more than x), times an optional [[frame, k]] envelope."""
    r = random.Random(seed)
    ph = r.uniform(0, 100)
    s0 = Vector(ob.scale)
    for f in range(0, _frames() + 2):
        t = f / 30.0
        n = math.sin(t * hz + ph) * 0.6 + math.sin(t * hz * 2.3 + ph * 1.7) * 0.4
        k = keyed(keys, f, 1.0) if keys else 1.0
        ob.scale = (s0.x * (1 + amt * 0.5 * n) * k, s0.y, s0.z * (1 + amt * n) * k)
        ob.keyframe_insert("scale", frame=f)


def smoke_mat(name, color=(0.32, 0.28, 0.24), density=0.06, glow=(1.0, 0.4, 0.1), glow_strength=0.0, glow_low=0.25,
              scale=2.2, rise=0.05, lean=(0.0, 0.0), anis=0.3, detail=3.0, keys=None):
    """Principled Volume plume for a box/cylinder spanning object z -1..1: noise density rising through it, thinning
    at the edges (radius grows with height) and leaning with the wind; glows from below (glow_low = how high)."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    x, y, z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
    h = math_node(nt, "MULTIPLY", math_node(nt, "ADD", z, 1.0), 0.5)            # 0 bottom .. 1 top
    h2 = math_node(nt, "MULTIPLY", h, h)
    xl = math_node(nt, "SUBTRACT", x, math_node(nt, "MULTIPLY", h2, lean[0]))
    yl = math_node(nt, "SUBTRACT", y, math_node(nt, "MULTIPLY", h2, lean[1]))
    rad = math_node(nt, "SQRT", math_node(nt, "ADD", math_node(nt, "MULTIPLY", xl, xl), math_node(nt, "MULTIPLY", yl, yl)))
    width = math_node(nt, "ADD", 0.25, math_node(nt, "MULTIPLY", h, 0.75))
    edge = math_node(nt, "SUBTRACT", 1.0, math_node(nt, "DIVIDE", rad, width))
    edge = math_node(nt, "MINIMUM", math_node(nt, "MAXIMUM", math_node(nt, "MULTIPLY", edge, 2.5), 0.0), 1.0)
    t = time_node(nt, rise)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(xl, comb.inputs[0])
    nt.links.new(yl, comb.inputs[1])
    nt.links.new(math_node(nt, "SUBTRACT", z, t), comb.inputs[2])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(comb.outputs[0], nz.inputs["Vector"])
    nt.links.new(math_node(nt, "MULTIPLY", t, 0.4), nz.inputs["W"])
    dn = math_node(nt, "MAXIMUM", math_node(nt, "SUBTRACT", nz.outputs["Fac"], 0.38), 0.0)
    dn = math_node(nt, "MULTIPLY", dn, edge)
    top = math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", 1.0, h), 4.0), 1.0)
    dn = math_node(nt, "MULTIPLY", dn, top)
    dv = nt.nodes.new("ShaderNodeValue")
    dv.outputs[0].default_value = density
    if keys and keys.get("density"):
        for f, k in keys["density"]:
            dv.outputs[0].default_value = density * k
            dv.outputs[0].keyframe_insert("default_value", frame=f)
    dn = math_node(nt, "MULTIPLY", dn, dv.outputs[0])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*color, 1)
    pv.inputs["Anisotropy"].default_value = anis
    nt.links.new(dn, pv.inputs["Density"])
    if glow_strength > 0:
        g = math_node(nt, "MAXIMUM", math_node(nt, "SUBTRACT", 1.0, math_node(nt, "DIVIDE", h, glow_low)), 0.0)
        g = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", g, g), glow_strength)
        pv.inputs["Emission Color"].default_value = (*glow, 1)
        nt.links.new(math_node(nt, "MULTIPLY", g, math_node(nt, "MULTIPLY", dn, 40.0)), pv.inputs["Emission Strength"])
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    return m


def smoke_plume(name, base, radius, height, m, rot_z=0.0):
    """Box volume from base (x, y, z) up `height`, `radius` wide at the top (the shader narrows the foot)."""
    ob = box(name, (2.0, 2.0, 2.0), (base[0], base[1], base[2] + height / 2), m)
    ob.scale = (radius, radius, height / 2)
    ob.rotation_euler = (0, 0, math.radians(rot_z))
    no_shadow(ob)
    return ob


# ================================================================================================ crowd positions
def scatter_people(n, x_rng, y_rng, z=0.0, yaw=180.0, yaw_j=25.0, arms=None, seed=0, min_d=0.55, look=0.0, extra=None):
    """Random non-overlapping crowd positions in a box (the spots rigged people are cloned to). arms: list of
    (weight, kind)."""
    r = random.Random(seed)
    pts = []
    tries = 0
    while len(pts) < n and tries < n * 60:
        tries += 1
        x, y = r.uniform(*x_rng), r.uniform(*y_rng)
        if all((x - a) ** 2 + (y - b) ** 2 > min_d * min_d for a, b in pts):
            pts.append((x, y))
    out = []
    for i, (x, y) in enumerate(pts):
        a = "down"
        if arms:
            tot = sum(w for w, _ in arms)
            q = r.uniform(0, tot)
            for w, kd in arms:
                q -= w
                if q <= 0:
                    a = kd
                    break
        p = {"pos": (x, y, z), "yaw": yaw + r.uniform(-yaw_j, yaw_j), "arms": a, "seed": seed * 1000 + i,
             "look": look + r.uniform(-8, 8)}
        if extra:
            p.update(extra)
        out.append(p)
    return out


# ================================================================================================ people helpers (post)
def characters():
    """(armature, meshes) of every rigged person in the scene (the patient and the extras)."""
    res = []
    for ob in bpy.data.objects:
        if ob.type == "ARMATURE":
            res.append((ob, [m for m in bpy.data.objects if m.type == "MESH" and m.parent == ob]))
    return res


def recolor(meshes, shift, seed=0, keep_skin=True, mul=None):
    """Give a rigged extra different clothes: hue-rotate (and optionally multiply) the non-skin texels of a copy of
    its texture. shift = hue turn 0..1."""
    import colorsys  # noqa: F401
    for m in meshes:
        for ms in m.material_slots:
            mt = ms.material
            if not mt or not mt.use_nodes:
                continue
            mt2 = mt.copy()
            ms.material = mt2
            for n in mt2.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and n.image.size[0] > 0:
                    im = n.image.copy()
                    W, H = im.size
                    px = np.empty(W * H * 4, np.float32)
                    im.pixels.foreach_get(px)
                    px = px.reshape(-1, 4)
                    rgb = px[:, :3]
                    mx = rgb.max(1)
                    mn = rgb.min(1)
                    sat = (mx - mn) / np.maximum(mx, 1e-4)
                    r_, g_, b_ = rgb[:, 0], rgb[:, 1], rgb[:, 2]
                    skin = (r_ >= g_) & (g_ >= b_ * 0.85) & (sat > 0.1) & (sat < 0.75) & (mx > 0.18) & ((r_ - b_) > 0.06)
                    sel = ~skin if keep_skin else np.ones(len(rgb), bool)
                    # hue rotation in YIQ space
                    yiq = rgb @ np.array([[0.299, 0.587, 0.114], [0.596, -0.274, -0.322], [0.211, -0.523, 0.312]]).T
                    a = shift * 2 * math.pi
                    i2 = yiq[:, 1] * math.cos(a) - yiq[:, 2] * math.sin(a)
                    q2 = yiq[:, 1] * math.sin(a) + yiq[:, 2] * math.cos(a)
                    yiq2 = np.stack([yiq[:, 0], i2 * 1.4, q2 * 1.4], 1)
                    rgb2 = yiq2 @ np.array([[1.0, 0.956, 0.621], [1.0, -0.272, -0.647], [1.0, -1.106, 1.703]]).T
                    if mul is not None:
                        rgb2 = rgb2 * np.array(mul)[None, :]
                    rgb[sel] = np.clip(rgb2[sel], 0, 1)
                    px[:, :3] = rgb
                    im.pixels.foreach_set(px.ravel())
                    im.update()
                    n.image = im


def bone_prop(arm, bone, ob, world_mat):
    """Parent ob to a pose bone keeping world_mat (taken at the current frame)."""
    _scene().frame_set(1)
    bpy.context.view_layer.update()
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = world_mat
    bpy.context.view_layer.update()
    return ob


def bone_world(arm, bone, f=1):
    _scene().frame_set(f)
    bpy.context.view_layer.update()
    pb = arm.pose.bones[bone]
    return arm.matrix_world @ pb.matrix


def phone_in_hand(arm, tag, screen_col=(0.9, 0.55, 0.3), strength=2.5, hand="RightHand", face_to=None, f=1, off=0.06):
    """A smartphone held in the palm (not at the wrist), its lit screen toward the person's eyes (hist_people.phone)."""
    return HP.phone(arm, tag, f, hand=hand, screen=screen_col, strength=strength)


def head_prop(arm, tag, kind="glasses", f=1):
    """Something worn on the face, parented to the Head bone: eclipse glasses (black card band) or a face mask."""
    hm = bone_world(arm, "Head", f)
    he = arm.pose.bones.get("head_end")
    hf = arm.pose.bones.get("headfront")
    h = hm.translation
    up = ((arm.matrix_world @ he.head) - h).normalized() if he else Vector((0, 0, 1))
    fwd = ((arm.matrix_world @ hf.head) - h) if hf else Vector((0, -1, 0))
    fwd = (fwd - up * fwd.dot(up)).normalized()
    side = fwd.cross(up)
    rot = Matrix((side, fwd, up)).transposed().to_4x4()
    if kind == "glasses":
        ob = box(f"eclglass_{tag}", (0.15, 0.012, 0.045), (0, 0, 0), mat("eclglass", (0.02, 0.02, 0.02), rough=0.3, spec=0.6))
        pos = h + up * 0.075 + fwd * 0.095
    else:
        ob = box(f"mask_{tag}", (0.13, 0.02, 0.08), (0, 0, 0), mat("facemask", (0.55, 0.7, 0.85), rough=0.9))
        pos = h + up * 0.02 + fwd * 0.095
    return bone_prop(arm, "Head", ob, Matrix.Translation(pos) @ rot)


# ================================================================================================ Notre-Dame
def _gothic_cathedral(o):
    """Low-poly Notre-Dame de Paris seen from the south-east bank: west towers, nave with aisles and flying buttresses,
    transept with a rose window, choir and apse, and the crossing spire (returned separately so it can fall)."""
    stone = mat("nd_stone", (0.4, 0.37, 0.32), tex="concrete.png", tile=6.0, rough=0.95, spec=0.2)
    dark = mat("nd_dark", (0.03, 0.028, 0.025), rough=0.9)
    lead = mat("nd_lead", (0.07, 0.065, 0.06), rough=0.85, spec=0.2)
    z0 = -2.0
    objs = []
    # west towers (69 m) and the facade block between them
    for ty in (-13.0, 13.0):
        objs.append(box("nd_tower", (14, 14, 71), (-58, ty, z0 + 35.5), stone))
        for k in range(3):
            # tall lancet openings in the belfry stage, dark
            for face in (-1, 1):
                objs.append(box("nd_lancet", (2.0, 0.5, 15), (-62 + k * 4, ty + face * 7.05, z0 + 52), dark))
        objs.append(box("nd_tower_rail", (14.6, 14.6, 1.0), (-58, ty, z0 + 71.4), stone))
    objs.append(box("nd_facade", (10, 12, 46), (-60, 0, z0 + 23), stone))
    for ty in (-13.0, 13.0):
        for (cx_, cy_) in ((-51, ty - 7.2), (-51, ty + 7.2), (-65, ty - 7.2)):
            objs.append(box("nd_tbutt", (1.6, 1.6, 66), (cx_, cy_, z0 + 33), stone))
        for face in (-1, 1):
            for k in range(2):
                objs.append(box("nd_tlan2", (0.5, 2.2, 17), (-50.8, ty + face * 2.8, z0 + 51 + 0 * k), dark))
                objs.append(box("nd_tlan3", (2.2, 0.5, 17), (-58 + face * 2.8, ty - 7.05, z0 + 51), dark))
    objs.append(box("nd_gallery", (10.4, 40.5, 2.4), (-60, 0, z0 + 46.5), stone))
    # nave + choir central vessel: walls to 33 m, then a steep lead roof to the 43 m ridge
    x0, x1 = -51.0, 44.0
    objs.append(box("nd_nave", (x1 - x0, 13, 35), ((x0 + x1) / 2, 0, z0 + 17.5), stone))
    roof = mesh_from("nd_roof", [(x0, -7.2, z0 + 34.5), (x1, -7.2, z0 + 34.5), (x1, 7.2, z0 + 34.5), (x0, 7.2, z0 + 34.5),
                                 (x0, 0, z0 + 45), (x1, 0, z0 + 45)],
                     [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], lead)
    objs.append(roof)
    # aisles (two storeys of lower roofs) with flying buttresses up to the clerestory
    for sy in (-1, 1):
        objs.append(box("nd_aisle", (x1 - x0 - 4, 9, 16), ((x0 + x1) / 2, sy * 11, z0 + 8), stone))
        objs.append(mesh_from("nd_aisle_roof", [(x0 + 2, sy * 6.5, z0 + 21), (x1 - 2, sy * 6.5, z0 + 21),
                                                (x1 - 2, sy * 15.5, z0 + 16), (x0 + 2, sy * 15.5, z0 + 16)],
                              [(0, 1, 2, 3)], lead))
        for k in range(14):
            bx = x0 + 6 + k * 6.6
            if -6 < bx < 8:
                continue
            objs.append(box("nd_pier", (1.6, 2.2, 22), (bx, sy * 16.2, z0 + 11), stone))
            fly = box("nd_flyer", (0.9, 10.5, 1.0), (bx, sy * 11.5, z0 + 25.5), stone)
            fly.rotation_euler = (math.radians(-sy * 25), 0, 0)
            objs.append(fly)
            objs.append(cyl("nd_pinnacle", 0.8, 5.0, (bx, sy * 16.2, z0 + 24.5), stone, seg=4, r2=0.05))
    # transept arms with the rose window (south rose faces the camera, lit from inside by the fire)
    objs.append(box("nd_transept", (13, 48, 35), (1.5, 0, z0 + 17.5), stone))
    troof = mesh_from("nd_troof", [(-5.2, -24.2, z0 + 34.5), (8.2, -24.2, z0 + 34.5), (8.2, 24.2, z0 + 34.5),
                                   (-5.2, 24.2, z0 + 34.5), (1.5, -24.2, z0 + 45), (1.5, 24.2, z0 + 45)],
                      [(0, 1, 4), (3, 5, 2), (0, 4, 5, 3), (1, 2, 5, 4)], lead)
    objs.append(troof)
    gable = mesh_from("nd_gable", [(-5.2, -24.25, z0 + 34.5), (8.2, -24.25, z0 + 34.5), (1.5, -24.25, z0 + 46)],
                      [(0, 1, 2)], stone)
    objs.append(gable)
    rose = mat("nd_rose", (0.2, 0.08, 0.03), emit=(1.0, 0.45, 0.12), emit_strength=0.0, rough=0.5)
    rw = cyl("nd_rose", 4.6, 0.3, (1.5, -24.3, z0 + 26), rose, seg=16, rot=(90, 0, 0))
    objs.append(cyl("nd_rose_frame", 5.2, 0.25, (1.5, -24.2, z0 + 26), stone, seg=16, rot=(90, 0, 0)))
    for k in range(3):
        objs.append(box("nd_tlancet", (1.5, 0.4, 7), (-1.5 + k * 3, -24.3, z0 + 15), dark))
    # apse: half-polygon at the east end + radiating flyers
    seg = 8
    pts = [(x1 + 7.0 * math.sin(math.pi * i / seg), -7.0 * math.cos(math.pi * i / seg)) for i in range(seg + 1)]
    vs = [(x, y, z0) for x, y in pts] + [(x, y, z0 + 34.5) for x, y in pts]
    fs = [(i, i + 1, seg + 2 + i, seg + 1 + i) for i in range(seg)]
    objs.append(mesh_from("nd_apse", vs, fs + [tuple(range(seg, -1, -1))], stone))
    av = [(x, y, z0 + 34.5) for x, y in pts] + [(x1, 0, z0 + 45)]
    objs.append(mesh_from("nd_apse_roof", av, [(i, i + 1, seg + 1) for i in range(seg)], lead))
    for i in range(1, seg):
        a = math.pi * i / seg
        dx, dy = math.sin(a), -math.cos(a)
        objs.append(box("nd_apier", (2, 2, 20), (x1 + 17 * dx, 17 * dy, z0 + 10), stone))
        fl = box("nd_aflyer", (0.9, 11, 1.0), (x1 + 12 * dx, 12 * dy, z0 + 24), stone)
        fl.rotation_euler = (math.radians(25), 0, math.atan2(dy, dx) - math.pi / 2)
        objs.append(fl)
    # roof-ridge dark band (the burnt timber "forest" shows through)
    return objs, rw, rose


def _spire(z_ridge):
    """The crossing spire: octagonal lantern stage + tall octagonal needle, with the renovation scaffold round its foot.
    Built at the origin (pivot at its foot) and returned with its parts."""
    lead = mat("nd_spire_lead", (0.16, 0.13, 0.11), emit=(1.0, 0.35, 0.08), emit_strength=0.0, rough=0.5, metal=0.2)
    parts = []
    parts.append(cyl("sp_base", 5.0, 12, (0, 0, 6), lead, seg=8))
    for i in range(8):
        a = i * math.pi / 4
        parts.append(cyl("sp_pin", 0.7, 9, (5.3 * math.cos(a), 5.3 * math.sin(a), 14), lead, seg=4, r2=0.05))
    parts.append(cyl("sp_needle", 4.4, 44, (0, 0, 12 + 22), lead, seg=8, r2=0.2))
    parts.append(box("sp_cross", (0.3, 0.3, 3.0), (0, 0, 55.5), lead))
    parts.append(box("sp_crossb", (1.6, 0.3, 0.3), (0, 0, 56), lead))
    return parts, lead


def set_notredame(o):
    """Notre-Dame on fire at dusk, 15 April 2019, filmed from the crowd on the south-east bank of the Seine: a dusk sky,
    the cathedral black against it, flames along the whole roof, the spire burning in its scaffold and falling at
    o["fall"], a huge yellow-brown smoke plume leaning west, embers, the river glowing, a crowd with phones up."""
    frames = _frames()
    fall = o.get("fall", 92)
    sky_world([(0.0, (0.72, 0.4, 0.34)), (0.05, (0.45, 0.3, 0.4)), (0.16, (0.16, 0.17, 0.34)), (0.45, (0.06, 0.07, 0.19)),
               (1.0, (0.03, 0.035, 0.1))], light=(0.25, 0.27, 0.38), light_strength=o.get("amb", 0.3),
              glow_dir=(-0.8, 0.55, 0.05), glow_col=(1.0, 0.45, 0.25), glow_pow=4.0, glow_strength=0.25)
    volume_range(900.0, 2.0, "4", 80)
    glare("Bloom", threshold=o.get("glare_t", 0.95), strength=o.get("glare_s", 0.5), size=0.6)
    objs, rose_ob, rose_m = _gothic_cathedral(o)
    # the rose window glows as the fire takes the roof behind it
    es = _TL.emission_socket(rose_m)
    for f in range(0, frames + 2):
        es.default_value = 0.45 + 0.15 * math.sin(f * 0.7) + 0.15 * random.Random(f).random()
        es.keyframe_insert("default_value", frame=f)
    z_ridge = 43.0
    sp_parts, sp_lead = _spire(z_ridge)
    pivot = bpy.data.objects.new("spire_pivot", None)
    _TL.col().objects.link(pivot)
    pivot.location = (1.5, 0, z_ridge - 3)
    for p in sp_parts:
        p.parent = pivot
    # the spire glows from within (burning timber under the lead)
    es2 = _TL.emission_socket(sp_lead)
    for f in range(0, frames + 2):
        es2.default_value = 0.12 + 0.1 * random.Random(f * 3).random()
        es2.keyframe_insert("default_value", frame=f)
    # fall: tips toward the south-west then drops into the roof and is gone
    pivot.rotation_mode = "XYZ"
    for f in range(0, frames + 2):
        u = max(0.0, (f - fall) / 20.0)
        ang = 0.0 if f < fall else min(1.2, u) ** 2 * 32.0
        drop = 0.0 if f < fall + 10 else ((f - fall - 10) / 14.0) ** 2 * 60.0
        pivot.rotation_euler = (math.radians(-ang * 0.55), math.radians(-ang), 0)
        pivot.location = (1.5, 0, z_ridge - 3 - drop)
        pivot.keyframe_insert("rotation_euler", frame=f)
        pivot.keyframe_insert("location", frame=f)
    for p in sp_parts:
        hide_keys(p, [[0, 1], [fall + 26, 0]])
    # scaffold round the spire foot (survived the fire, glowing orange)
    sc_m = mat("nd_scaffold", (0.08, 0.05, 0.03), emit=(1.0, 0.4, 0.1), emit_strength=1.5, rough=0.7)
    for zz in range(0, 5):
        z = z_ridge - 6 + zz * 4.5
        for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            pass
        for side in range(4):
            a = side * math.pi / 2
            c = Vector((1.5 + 7.5 * math.cos(a), 7.5 * math.sin(a), z))
            bar = box("nd_scaf_h", (0.3, 15.0, 0.3), tuple(c), sc_m)
            bar.rotation_euler = (0, 0, a)
    for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1), (0, -1), (0, 1), (-1, 0), (1, 0)):
        box("nd_scaf_v", (0.3, 0.3, 22), (1.5 + sx * 7.5, sy * 7.5, z_ridge + 4), sc_m)
    # ------------------------------------------------------------------ fire along the roof
    fm = flame_mat("nd_flame", strength=o.get("flame_e", 2.2), speed=1.4, scale=2.4)
    fm2 = flame_mat("nd_flame_low", strength=o.get("flame_e", 2.2) * 0.8, speed=1.1, scale=2.0, alpha=0.85)
    r = random.Random(7)
    burn = o.get("burn", (-34.0, 40.0))
    for i in range(o.get("n_flames", 60)):
        x = r.uniform(*burn)
        near = math.exp(-((x - 1.5) / 12.0) ** 2)
        h = r.uniform(5, 12) * (1.0 + 0.6 * near)
        w = h * r.uniform(0.6, 0.9)
        y = r.uniform(-5, 5)
        z = 40.0 + r.uniform(-3, 2) - abs(y) * 0.6
        fb = billboard(f"nd_fl{i}", w, h, (x, y, z), fm if i % 3 else fm2)
        env = [[0, 1.0], [fall, 1.0], [fall + 8, 1.0 + 0.8 * near], [fall + 40, 1.0 + 0.3 * near]]
        flicker_scale(fb, 0.18, seed=i, hz=r.uniform(4, 8), keys=env)
    # flames climbing the spire (until it falls) and a flare-up where it lands
    for i in range(7):
        h = r.uniform(5, 9)
        fb = billboard(f"nd_spfl{i}", h * 0.5, h, (r.uniform(-2.5, 2.5), r.uniform(-2.5, 2.5), r.uniform(-2, 16)), fm)
        fb.parent = pivot
        flicker_scale(fb, 0.2, seed=50 + i, hz=7)
        hide_keys(fb, [[0, 1], [fall + 20, 0]])
    for i in range(8):
        h = r.uniform(18, 30)
        fb = billboard(f"nd_flare{i}", h * 0.7, h, (1.5 + r.uniform(-8, 8), r.uniform(-4, 4), 38), fm)
        flicker_scale(fb, 0.25, seed=80 + i, hz=6, keys=[[0, 0.001], [fall + 14, 0.001], [fall + 22, 1.3],
                                                          [fall + 60, 0.8]])
    # the glow over the burning roof: soft orange halo cards behind the flames
    halo = node_mat("nd_halo", "BLENDED")
    hm, hnt, hout = halo
    htc = hnt.nodes.new("ShaderNodeTexCoord")
    hsep = hnt.nodes.new("ShaderNodeSeparateXYZ")
    hnt.links.new(htc.outputs["UV"], hsep.inputs[0])
    du = math_node(hnt, "SUBTRACT", hsep.outputs["X"], 0.5)
    dv = math_node(hnt, "SUBTRACT", hsep.outputs["Y"], 0.35)
    rr = math_node(hnt, "SQRT", math_node(hnt, "ADD", math_node(hnt, "MULTIPLY", du, du), math_node(hnt, "MULTIPLY", dv, dv)))
    fall_off = math_node(hnt, "MAXIMUM", math_node(hnt, "SUBTRACT", 1.0, math_node(hnt, "MULTIPLY", rr, 2.0)), 0.0)
    fall_off = math_node(hnt, "POWER", fall_off, 2.0)
    hem = hnt.nodes.new("ShaderNodeEmission")
    hem.inputs["Color"].default_value = (1.0, 0.42, 0.1, 1)
    hem.inputs["Strength"].default_value = 1.0
    htr = hnt.nodes.new("ShaderNodeBsdfTransparent")
    hmx = hnt.nodes.new("ShaderNodeMixShader")
    hnt.links.new(math_node(hnt, "MULTIPLY", fall_off, o.get("halo", 0.3)), hmx.inputs[0])
    hnt.links.new(htr.outputs[0], hmx.inputs[1])
    hnt.links.new(hem.outputs[0], hmx.inputs[2])
    hnt.links.new(hmx.outputs[0], hout.inputs["Surface"])
    for k, x in enumerate((-22, 22)):
        hb = billboard(f"nd_halo{k}", 50, 34, (x, 8, 32), hm)
        flicker_scale(hb, 0.05, seed=200 + k, hz=3)
    # fire light: warm flickering points over the roof (they light the smoke, the stone and the river)
    for k, x in enumerate((-25, -8, 2, 14, 30)):
        lo = light(f"nd_fire_l{k}", "POINT", (x, -12, 42), (1.0, 0.45, 0.12), o.get("fire_light", 16000.0), size=6.0,
                   shadow=False)
        FLICKER.append((lo, None, lo.data.energy, "lamp", 0.5, 40 + k))
    # ------------------------------------------------------------------ smoke: the huge leaning plume
    sm = smoke_mat("nd_smoke", color=o.get("smoke_col", (0.4, 0.31, 0.19)), density=o.get("smoke_d", 0.45),
                   glow=(1.0, 0.42, 0.12), glow_strength=o.get("smoke_glow", 0.07), glow_low=0.2, scale=2.6, rise=0.012,
                   lean=(-0.9, 0.45))
    smoke_plume("nd_plume", (-6, 0, 38), 70.0, 230.0, sm)
    # ------------------------------------------------------------------ the island, the river, the near quay
    water = mat("nd_water", (0.02, 0.025, 0.03), rough=0.06, spec=0.9)
    # the fire's reflection: a flickering orange streak on the water under the cathedral (SSR misses most of it)
    rm, rnt, rout = node_mat("nd_reflect", "BLENDED")
    rtc = rnt.nodes.new("ShaderNodeTexCoord")
    rsep = rnt.nodes.new("ShaderNodeSeparateXYZ")
    rnt.links.new(rtc.outputs["UV"], rsep.inputs[0])
    rt = time_node(rnt, 0.04)
    rcomb = rnt.nodes.new("ShaderNodeCombineXYZ")
    rnt.links.new(math_node(rnt, "MULTIPLY", rsep.outputs["X"], 3.0), rcomb.inputs[0])
    rnt.links.new(math_node(rnt, "ADD", math_node(rnt, "MULTIPLY", rsep.outputs["Y"], 40.0), rt), rcomb.inputs[1])
    rnz = rnt.nodes.new("ShaderNodeTexNoise")
    rnz.inputs["Scale"].default_value = 1.0
    rnz.inputs["Detail"].default_value = 2.0
    rnt.links.new(rcomb.outputs[0], rnz.inputs["Vector"])
    rx = math_node(rnt, "ABSOLUTE", math_node(rnt, "SUBTRACT", rsep.outputs["X"], 0.5))
    rmask = math_node(rnt, "MAXIMUM", math_node(rnt, "SUBTRACT", 1.0, math_node(rnt, "MULTIPLY", rx, 2.2)), 0.0)
    rmask = math_node(rnt, "MULTIPLY", rmask, math_node(rnt, "POWER", rsep.outputs["Y"], 1.5))
    rval = math_node(rnt, "MULTIPLY", rmask, math_node(rnt, "MAXIMUM", math_node(rnt, "SUBTRACT", rnz.outputs["Fac"], 0.42), 0.0))
    rval = math_node(rnt, "MULTIPLY", rval, 5.0)
    rem = rnt.nodes.new("ShaderNodeEmission")
    rem.inputs["Color"].default_value = (1.0, 0.45, 0.12, 1)
    rem.inputs["Strength"].default_value = 1.6
    rtr = rnt.nodes.new("ShaderNodeBsdfTransparent")
    rmx = rnt.nodes.new("ShaderNodeMixShader")
    rnt.links.new(math_node(rnt, "MINIMUM", rval, 1.0), rmx.inputs[0])
    rnt.links.new(rtr.outputs[0], rmx.inputs[1])
    rnt.links.new(rem.outputs[0], rmx.inputs[2])
    rnt.links.new(rmx.outputs[0], rout.inputs["Surface"])
    refl = quad("nd_reflect_q", 90.0, 160.0, (5.0, -122.0, -6.95), rm, rot=(0, 0, 0))
    no_shadow(refl)
    slab("nd_river", -400, 400, -205, -40, -7.5, -7.0, water)
    slab("nd_island", -200, 200, -40, 80, -10, -2.0, mat("nd_ground", (0.08, 0.08, 0.07), rough=1.0))
    wall = mat("nd_quaywall", (0.35, 0.33, 0.3), tex="concrete.png", tile=3.0, rough=0.9)
    slab("nd_island_wall", -200, 200, -42, -40, -7.5, -2.0, wall)
    # trees along the island's south garden (dark masses in front of the cathedral's feet)
    tree_m = mat("nd_tree", (0.012, 0.016, 0.01), rough=1.0, spec=0.05)
    for i in range(30):
        x = -95 + i * 6.5 + r.uniform(-3, 3)
        for k in range(2):
            ball(f"nd_tree{i}_{k}", r.uniform(3.5, 6.5), (x + r.uniform(-3, 3), -30 + r.uniform(-6, 6), 3 + r.uniform(0, 5)),
                 tree_m, subdiv=2, scale=(1.15, 1.0, r.uniform(0.7, 1.0)))
    # far bank buildings (Haussmann blocks) left and right, a few lit windows
    bm_ = mat("nd_blocks", (0.12, 0.11, 0.12), rough=0.9)
    for i in range(10):
        bx = -260 + i * 22 if i < 5 else 160 + (i - 5) * 22
        box("nd_block", (20, 18, r.uniform(18, 26)), (bx, 40 + r.uniform(-10, 10), 9), bm_)
    win = emit_mat("nd_window", (1.0, 0.75, 0.45), 1.6)
    for i in range(40):
        bx = r.choice([r.uniform(-270, -170), r.uniform(150, 260)])
        box("nd_win", (1.0, 0.2, 1.4), (bx, 30.8, r.uniform(4, 20)), win)
    # near quay: pavement, parapet, street lamps (just lit)
    slab("nd_quay", -400, 400, -260, -206, -1.0, 0.0, mat("nd_pave", (0.25, 0.24, 0.23), tex="concrete.png", tile=2.0))
    slab("nd_parapet", -400, 400, -207.2, -206.0, 0.0, 0.95, wall)
    lamp_m = emit_mat("nd_lamp", (1.0, 0.7, 0.4), 6.0)
    for k in range(9):
        lx = o.get("cx", 150.0) - 104 + k * 22
        if abs(lx - o.get("cx", 150.0)) < 25:
            continue
        cyl("nd_lamppost", 0.08, 4.2, (lx, -208.5, 2.1), mat("nd_iron", (0.05, 0.06, 0.05), rough=0.5), seg=6)
        ball(f"nd_lampglobe{k}", 0.28, (lx, -208.5, 4.4), lamp_m, subdiv=1)
        light(f"nd_lamp_l{k}", "POINT", (lx, -208.5, 4.2), (1.0, 0.68, 0.38), 220.0, size=0.3)
    # the bridge to the left (Pont de l'Archevêché style arches) with people along it
    br = mat("nd_bridge", (0.3, 0.28, 0.26), tex="concrete.png", tile=3.0)
    bx0 = o.get("bridge_x", -60.0)
    slab("nd_bridge_deck", bx0 - 6, bx0 + 6, -205, -40, -1.0, 0.0, br)
    slab("nd_bridge_rail_w", bx0 - 6, bx0 - 5.4, -205, -40, 0.0, 1.0, br)
    slab("nd_bridge_rail_e", bx0 + 5.4, bx0 + 6, -205, -40, 0.0, 1.0, br)
    for k in range(3):
        cyl("nd_arch_pier", 2.0, 7.5, (bx0, -170 + k * 45, -4.0), br, seg=6)
    # the crowd along the parapet in front of the camera (rigged people, cloned in post), all facing the fire: a front
    # row leaning on the parapet, a looser second row, only where the camera can see them
    cx = o.get("cx", 150.0)
    cam_p = Vector((cx + 0.4, -214.4))
    fwd = Vector((-0.553, 0.833))
    rs = random.Random(5)
    spots = []
    for row, (y0, y1, n) in enumerate(((-207.75, -207.6, 13), (-210.6, -208.6, 12))):
        for k in range(n):
            x = cx - 19.0 + (k + rs.uniform(-0.3, 0.3)) * (20.0 / n)
            y = rs.uniform(y0, y1)
            d = Vector((x, y)) - cam_p
            fd = d.dot(fwd)
            lat = d.x * fwd.y - d.y * fwd.x
            if fd < 3.0 or abs(lat) > 0.68 * fd:
                continue
            yaw = math.degrees(math.atan2(2.0 - x, -(0.0 - y))) + rs.uniform(-10, 10)
            spots.append({"pos": (x, y), "yaw": yaw, "kind": "stand"})
    o["_spots"] = spots

    def post(spec, bp, mats, mouth, frames_, cam):
        open_camera(cam, 3000.0, 0.1)
        face_camera(cam)
        cm = cam_mats(cam, frames_)
        embers_post("nd_embers", frames_, cm, ((-35, 35), (-10, 10), (38, 62)), n=o.get("n_embers", 90),
                    rise=(3, 7), drift=(-3.0, 1.5), turb=2.5, size=0.45, color=(1.0, 0.5, 0.15), strength=3.0, seed=4)
        embers_post("nd_burst", frames_, cm, ((-5, 5), (-5, 5), (40, 50)), n=160, size=0.5, color=(1.0, 0.55, 0.2),
                    strength=5.0, seed=9, burst=(fall + 16, (1.5, 0, 42), 26.0))
        # phones in the rigged crowd's hands glow with the fire on their screens
        for i, (arm, meshes) in enumerate(characters()[:4]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)])
        for i, (arm, meshes) in enumerate(characters()[:4]):
            if i in o.get("phones", []):
                phone_in_hand(arm, f"p{i}", f=o.get("phone_f", 40))
        G = {
            "film": [{"kind": "film", "lift_keys": [[1, 0.02], [fall, 0.04], [fall + 30, 0.1]], "keys": [[1, 1.0]]}],
            "film2": [{"kind": "film", "hand": "both", "seed": 2, "lift_keys": [[1, 0.06], [150, 0.1]],
                       "keys": [[1, 1.0]]}],
            "cover": [{"kind": "cover", "keys": [[1, 0.0], [fall + 6, 0.0], [fall + 14, 1.0]]}],
            "point": [{"kind": "point", "dir_keys": [[1, (-0.6, 1.0, 0.25)], [150, (-0.6, 1.0, 0.3)]],
                       "keys": [[1, 0.0], [20, 0.0], [32, 1.0], [fall + 4, 1.0], [fall + 10, 0.0]]},
                      {"kind": "cover", "keys": [[1, 0.0], [fall + 8, 0.0], [fall + 16, 1.0]]}],
            # the hand-placed people by the camera (never cloned): a hand to the mouth as the spire goes, arms easy
            "o0": [{"kind": "cover", "hand": "R", "keys": [[1, 0.0], [fall - 16, 0.0], [fall + 4, 1.0]]}],
            "o1": [],
            "o2": [{"kind": "relax", "hand": "L", "base": True, "keys": [[1, 1.0]]}],
        }
        P = {"film": [("phone", {"f": 40, "screen": (0.9, 0.55, 0.3)})],
             "film2": [("phone", {"f": 40, "landscape": True, "screen": (0.9, 0.55, 0.3)})]}
        rig_crowd(spec, frames_, o["_spots"], G, P, W={"film": 3, "film2": 2, "cover": 1.5, "point": 1.0, "o0": 0.0,
                                                       "o1": 0.0, "o2": 0.0},
                  seed=31, shift=(-12, 12))
    return {"floor": 0.0, "post": post}


# ================================================================================================ 250th: tall ships
def tall_ship(tag, x, y, yaw=0.0, L=60.0, masts=3, lights=True, seed=0, water_z=0.0, sails="furled"):
    """Low-poly square-rigger at anchor: black hull with a white band, bowsprit, masts with yards and furled sails,
    stays, and strings of deck lights 'dressed overall' from the bowsprit over the mastheads to the stern."""
    r = random.Random(seed)
    hull = mat("ts_hull", (0.03, 0.03, 0.035), rough=0.5)
    band = mat("ts_band", (0.75, 0.72, 0.65), rough=0.6)
    wood = mat("ts_wood", (0.12, 0.08, 0.05), rough=0.8)
    sail = mat("ts_sail", (0.55, 0.52, 0.46), rough=0.95)
    parts = []
    B, D = L * 0.17, L * 0.12
    z0 = water_z - D * 0.35
    # hull: a tapered prism (pointed bow at +X)
    vs, fs = [], []
    prof = [(-L / 2, 0.85), (-L * 0.3, 1.0), (L * 0.2, 1.0), (L * 0.42, 0.6), (L / 2, 0.05)]
    for (px, k) in prof:
        for sy in (-1, 1):
            vs.append((px, sy * B / 2 * k, z0 + D))
            vs.append((px, sy * B / 2 * k * 0.6, z0))
    n = len(prof)
    for i in range(n - 1):
        a, b = i * 4, (i + 1) * 4
        fs += [(a, b, b + 1, a + 1), (a + 3, a + 2, b + 2, b + 3), (a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3)]
    fs += [(0, 1, 3, 2)]
    h = mesh_from(f"ts_hull_{tag}", vs, fs, hull)
    parts.append(h)
    parts.append(box(f"ts_band_{tag}", (L * 0.72, B * 1.01, D * 0.12), (-L * 0.05, 0, z0 + D * 0.72), band))
    parts.append(cyl(f"ts_bowsprit_{tag}", 0.35, L * 0.32, (L * 0.6, 0, z0 + D * 1.15), wood, seg=5, rot=(0, 72, 0)))
    tops = []
    yard_bulbs = []
    mx = [L * 0.28, 0.0, -L * 0.26][:masts]
    for k, px in enumerate(mx):
        hm = L * (0.75 if k == 1 else 0.68)
        parts.append(cyl(f"ts_mast_{tag}{k}", 0.45, hm, (px, 0, z0 + D + hm / 2), wood, seg=5))
        tops.append(Vector((px, 0, z0 + D + hm)))
        for j in range(4):
            zz = z0 + D + hm * (0.32 + 0.19 * j)
            yl = B * (1.25 - 0.22 * j)
            parts.append(box(f"ts_yard_{tag}{k}{j}", (0.35, yl, 0.35), (px, 0, zz), wood))
            if lights:
                ny = max(2, int(yl / 1.8))
                for i in range(ny + 1):
                    yard_bulbs.append(Vector((px, -yl / 2 + yl * i / ny, zz + 0.3)))
            if sails == "furled":
                parts.append(box(f"ts_furl_{tag}{k}{j}", (0.9, yl * 0.9, 0.7), (px + 0.2, 0, zz - 0.4), sail))
            else:
                parts.append(box(f"ts_sail_{tag}{k}{j}", (0.3, yl * 0.95, hm * 0.17), (px + 0.4, 0, zz - hm * 0.09), sail))
    # stays and string lights
    stay = mat("ts_rope", (0.05, 0.04, 0.03), rough=0.9)
    bow = Vector((L * 0.75, 0, z0 + D * 1.5))
    stern = Vector((-L / 2, 0, z0 + D * 1.3))
    chain = [bow] + tops + [stern]
    lm = emit_mat("ts_bulb", (1.0, 0.82, 0.55), 5.0)
    bulbs = []
    for a, b in zip(chain, chain[1:]):
        d = b - a
        c = (a + b) / 2
        ln = d.length
        st = cyl(f"ts_stay_{tag}", 0.06, ln, tuple(c), stay, seg=3)
        st.rotation_mode = "QUATERNION"
        st.rotation_quaternion = d.to_track_quat("Z", "Y")
        parts.append(st)
        if lights:
            nb = int(ln / 2.2)
            for i in range(nb):
                p = a + d * ((i + 0.5) / nb)
                p.z -= math.sin(math.pi * (i + 0.5) / nb) * ln * 0.04
                bulbs.append(p)
    if lights:
        verts, faces = [], []
        for p in bulbs + yard_bulbs:
            o = len(verts)
            s_ = 0.32
            verts += [(p.x - s_, p.y, p.z), (p.x + s_, p.y, p.z), (p.x, p.y - s_, p.z), (p.x, p.y + s_, p.z),
                      (p.x, p.y, p.z - s_), (p.x, p.y, p.z + s_)]
            faces += [(o + 0, o + 2, o + 5), (o + 2, o + 1, o + 5), (o + 1, o + 3, o + 5), (o + 3, o + 0, o + 5),
                      (o + 2, o + 0, o + 4), (o + 1, o + 2, o + 4), (o + 3, o + 1, o + 4), (o + 0, o + 3, o + 4)]
        parts.append(mesh_from(f"ts_bulbs_{tag}", verts, faces, lm))
        # deck and cabin lights
        dl = emit_mat("ts_deck", (1.0, 0.75, 0.45), 3.0)
        for i in range(6):
            parts.append(box(f"ts_port_{tag}{i}", (1.0, B * 1.02, 0.5), (-L * 0.35 + i * L * 0.12, 0, z0 + D * 0.5), dl))
    piv = bpy.data.objects.new(f"ts_{tag}", None)
    _TL.col().objects.link(piv)
    piv.location = (x, y, 0)
    piv.rotation_euler = (0, 0, math.radians(yaw))
    for p in parts:
        p.parent = piv
    # riding at anchor: a slow roll
    for f in range(0, _frames() + 2, 3):
        piv.rotation_euler = (math.radians(0.6 * math.sin(f / 30.0 * 0.9 + seed)), 0, math.radians(yaw))
        piv.keyframe_insert("rotation_euler", frame=f)
    return piv


def skyline(y, x0, x1, seed=0, h=(40, 160), depth=30.0, tex=("hi_windows.png", "hi_windows2.png"), emit=1.2, gap=(4, 12)):
    """A wall of generic towers with lit windows (emissive window texture tiled per tower)."""
    r = random.Random(seed)
    x = x0
    i = 0
    mats_ = [mat(f"sky_{t}_{emit}", tex=t, tile=24.0, tex_emit=True, emit_strength=emit, rough=0.6) for t in tex]
    while x < x1:
        w = r.uniform(18, 45)
        hh = r.uniform(*h) * (1.6 if r.random() < 0.12 else 1.0)
        b = box(f"sky_tower{i}", (w, depth, hh), (x + w / 2, y + r.uniform(-20, 20), hh / 2 - 5), r.choice(mats_))
        if r.random() < 0.15:
            ball(f"sky_beacon{i}", 0.9, (x + w / 2, b.location.y, hh - 4), emit_mat("sky_beacon", (1.0, 0.1, 0.05), 8.0))
        x += w + r.uniform(*gap)
        i += 1


def set_harbour(o):
    """Fourth of July 2026, the 250th: night harbour packed with tall ships dressed in lights, fireworks bursting red,
    white and blue overhead and in the water, a crowd on the waterfront rail with phones up, a skyline behind."""
    frames = _frames()
    sky_world([(0.0, (0.07, 0.06, 0.09)), (0.04, (0.04, 0.04, 0.08)), (0.25, (0.015, 0.018, 0.04)),
               (1.0, (0.005, 0.006, 0.015))], light=(0.2, 0.22, 0.3), light_strength=o.get("amb", 0.25),
              stars="hi_stars.png", stars_strength=0.15)
    volume_range(1500.0, 1.0, "4", 64)
    glare("Bloom", threshold=o.get("glare_t", 0.8), strength=o.get("glare_s", 0.8), size=0.7)
    wz = -2.5
    water = mat("hb_water", (0.01, 0.012, 0.016), rough=0.08, spec=0.9)
    slab("hb_water", -3000, 3000, 1.0, 3000, wz - 1, wz, water)
    # promenade, rail
    slab("hb_prom", -200, 200, -40, 1.0, -0.5, 0.0, mat("hb_pave", (0.2, 0.2, 0.21), tex="concrete.png", tile=1.5))
    rail = mat("hb_rail", (0.08, 0.08, 0.09), rough=0.4, metal=0.6)
    slab("hb_rail_top", -200, 200, 0.6, 0.7, 1.05, 1.12, rail)
    slab("hb_rail_mid", -200, 200, 0.62, 0.68, 0.55, 0.6, rail)
    for k in range(-80, 81):
        slab("hb_rail_post", k * 2.5 - 0.04, k * 2.5 + 0.04, 0.6, 0.7, 0, 1.1, rail)
    # lamp posts on the promenade
    for k, lx in enumerate((-30, -12, 14, 34)):
        cyl("hb_lamppost", 0.08, 4.0, (lx, 0.2, 2.0), rail, seg=6)
        ball(f"hb_lamp{k}", 0.25, (lx, 0.2, 4.1), emit_mat("hb_lamp", (1.0, 0.85, 0.6), 5.0), subdiv=1)
        light(f"hb_lamp_l{k}", "POINT", (lx, 0.0, 4.0), (1.0, 0.8, 0.55), 160.0, size=0.3)
    # the ships
    ships = o.get("ships", [[-120, 260, 15, 70], [60, 190, -10, 58], [210, 330, 25, 75], [-30, 420, 5, 62],
                            [-260, 480, -20, 70], [330, 560, 10, 60]])
    for i, (x, y, yaw, L) in enumerate(ships):
        tall_ship(f"s{i}", x, y, yaw, L, seed=i, water_z=wz)
    # small boats with running lights
    for i in range(10):
        r = random.Random(100 + i)
        bx, by = r.uniform(-300, 300), r.uniform(120, 600)
        box(f"hb_boat{i}", (8, 3, 2), (bx, by, wz + 0.6), mat("hb_boat", (0.7, 0.7, 0.72), rough=0.5))
        ball(f"hb_nav{i}", 0.4, (bx + 4, by, wz + 2), emit_mat("hb_nav_r" if i % 2 else "hb_nav_g",
             (1.0, 0.1, 0.05) if i % 2 else (0.1, 1.0, 0.3), 6.0))
    skyline(2600, -2800, 2800, seed=3, h=(50, 230), emit=o.get("sky_emit", 0.7), depth=40.0)
    # far shore lights (a band of dots at the waterline)
    sl = emit_mat("hb_shore", (1.0, 0.8, 0.5), 3.0)
    for i in range(120):
        r = random.Random(500 + i)
        box(f"hb_shorelight{i}", (3, 1, 1.5), (r.uniform(-2800, 2800), 2400 + r.uniform(-10, 10), wz + 1.5), sl)
    # the crowd at the rail and out along the pier (rigged people, cloned in post), all turned to the show; only
    # where the lens can see them (the camera looks up over the rail, 24 mm)
    spots = []
    ppl = scatter_people(o.get("n_crowd", 60), (-26, 30), (-6.0, -0.2), z=0.0, yaw=180, yaw_j=25, seed=7, min_d=0.6)
    for p in ppl:
        x, y = p["pos"][0], p["pos"][1]
        if y > -3.0 and abs(x - 0.3) < 0.8 * (y + 3.5) + 0.8 and not (-2.2 < x < 2.6 and y < -1.0):
            spots.append({"pos": (x, y), "yaw": p["yaw"], "kind": "stand"})
    # a pier running out to the left, lined with people (silhouettes against the bright water)
    pa, pb = Vector((-4.0, 1.0, 0)), Vector((-46.0, 120.0, 0))
    dvec = (pb - pa)
    ang = math.degrees(math.atan2(dvec.y, dvec.x))
    pc = (pa + pb) / 2
    pier = box("hb_pier", (dvec.length, 7.0, 0.6), (pc.x, pc.y, -0.3), mat("hb_pave", (0.2, 0.2, 0.21)))
    pier.rotation_euler = (0, 0, math.radians(ang))
    for side in (-1, 1):
        off = Vector((-dvec.y, dvec.x, 0)).normalized() * 3.4 * side
        rr = box("hb_pier_rail", (dvec.length, 0.1, 0.08), (pc.x + off.x, pc.y + off.y, 1.1), rail)
        rr.rotation_euler = (0, 0, math.radians(ang))
    rp = random.Random(41)
    taken = []
    for i in range(o.get("n_pier", 120)):
        u = rp.uniform(0.03, 1.0)
        side = rp.choice((-1, 1)) if rp.random() < 0.8 else 0
        q = pa + dvec * u + Vector((-dvec.y, dvec.x, 0)).normalized() * (2.6 * side + rp.uniform(-0.6, 0.6))
        yaw = math.degrees(math.atan2(0.0 - q.x, -(320.0 - q.y))) + rp.uniform(-30, 30)
        if u > 0.6 and rp.random() < 0.5:       # thinner far out, where they are specks anyway
            continue
        if any((q - t).length < 0.7 for t in taken):
            continue
        taken.append(q)
        spots.append({"pos": (q.x, q.y, 0.0), "yaw": yaw, "kind": "stand"})
    o["_spots"] = spots
    # fireworks: a schedule of shells from barges in the harbour
    sched = o.get("shells") or [
        [8, (-60, 300, 150), "gold", "peony", 70], [22, (40, 330, 175), "red", "peony", 80],
        [34, (-20, 280, 130), "white", "willow", 70], [46, (90, 360, 190), "blue", "peony", 85],
        [58, (-110, 340, 165), "red", "ring", 70], [66, (10, 310, 200), "white", "peony", 95],
        [78, (60, 300, 140), "gold", "willow", 90], [88, (-70, 360, 210), "blue", "peony", 80],
        [96, (120, 330, 170), "red", "peony", 75], [104, (-30, 300, 185), "silver", "willow", 100],
        [112, (30, 340, 150), "red", "peony", 85], [116, (-100, 320, 160), "white", "peony", 70],
        [120, (100, 360, 200), "blue", "peony", 85], [128, (0, 300, 220), "gold", "willow", 120],
        [134, (-60, 330, 140), "red", "ring", 80], [138, (70, 320, 175), "white", "peony", 90],
        [52, (-150, 240, 55), "gold", "peony", 40], [100, (150, 230, 60), "red", "peony", 40],
        [124, (-120, 250, 50), "white", "peony", 38]]
    shells = []
    for i, (f0, at, col, kind, rad) in enumerate(sched):
        at = Vector(at)
        sh = Firework(tuple(at), f0, col, kind, n=110 if kind != "ring" else 70, radius=rad, life=60 if kind != "willow" else 80,
                      launch=(at.x + random.Random(i).uniform(-10, 10), at.y, wz), rise=20, seed=i,
                      color2="gold" if col == "white" and kind == "peony" else None, light_e=o.get("fw_light", 1.2e6))
        sh.flash_light(f"hb_flash{i}")
        shells.append(sh)
    # lingering firework smoke over the water, lit by each burst
    smk = smoke_mat("hb_fwsmoke", color=(0.55, 0.55, 0.58), density=o.get("smoke_d", 0.0035), scale=1.6, rise=0.004,
                    lean=(0.6, 0.0))
    smoke_plume("hb_smoke", (0, 320, 90), 220.0, 160.0, smk)

    def post(spec, bp, mats, mouth, frames_, cam):
        open_camera(cam, 4000.0, 0.1)
        face_camera(cam)
        cm = cam_mats(cam, frames_)
        fireworks_post("hb_fw", shells, frames_, cm, width=o.get("fw_w", 2.2), reflect=wz)
        for i, (arm, meshes) in enumerate(characters()[:4]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)])
        for i, (arm, meshes) in enumerate(characters()[:4]):
            if i in o.get("phones", []):
                phone_in_hand(arm, f"p{i}", screen_col=(0.7, 0.75, 0.95), strength=2.0, f=o.get("phone_f", 40))
        G = {
            "film": [{"kind": "film", "lift_keys": [[1, 0.08], [150, 0.14]], "keys": [[1, 1.0]]}],
            "film2": [{"kind": "film", "hand": "both", "seed": 2, "lift_keys": [[1, 0.12], [150, 0.16]], "keys": [[1, 1.0]]}],
            "point": [{"kind": "point", "dir_keys": [[1, (0.1, 1.0, 0.6)], [150, (-0.1, 1.0, 0.8)]],
                       "keys": [[1, 0.0], [30, 0.0], [38, 1.0], [70, 1.0], [78, 0.0]]}],
            "cheer": [{"kind": "up", "hz": 1.6, "keys": [[1, 0.0], [62, 0.0], [70, 1.0], [96, 1.0], [104, 0.0]]},
                      {"kind": "clap", "hz": 2.6, "keys": [[1, 0.0], [100, 0.0], [106, 1.0]]}],
            "o1": [{"kind": "relax", "hand": "L", "base": True, "keys": [[1, 1.0]]}],
            "o2": [],
            "o3": [],
        }
        P = {"film": [("phone", {"f": 40, "screen": (0.7, 0.75, 0.95), "strength": 2.0})],
             "film2": [("phone", {"f": 40, "landscape": True, "screen": (0.7, 0.75, 0.95), "strength": 2.0})]}
        rig_crowd(spec, frames_, o["_spots"], G, P, W={"film": 3, "film2": 2, "point": 1.0, "cheer": 1.5, "o1": 0.0,
                                                       "o2": 0.0, "o3": 0.0}, seed=250, shift=(-15, 15))
    return {"floor": 0.0, "post": post}


# ================================================================================================ stadiums
def _sell(t, a, b, npow=2.6):
    """Point on a superellipse (a rounded rectangle) at parameter angle t."""
    c, s = math.cos(t), math.sin(t)
    return (a * math.copysign(abs(c) ** (2.0 / npow), c), b * math.copysign(abs(s) ** (2.0 / npow), s))


def stand_mat(name, tex, frames=4, tile_u=21.0, tile_v=10.2, rate=0.13, emit=0.0, tint=(1.0, 1.0, 1.0), rough=0.9,
              sparkle=0.0, sparkle_col=(0.8, 0.85, 1.0), sparkle_n=2.0, sparkle_on=0.12):
    """Packed seating: a crowd sheet (a strip of `frames` variants) tiled in UV metres; every tile and sector steps
    through the variants out of step, so the stands seethe. emit > 0: the sheet glows. sparkle > 0: a sea of phone
    lights (Voronoi dots, sparkle_n per metre, a share sparkle_on lit at any time, switching on and off)."""
    m, nt, out = node_mat(name)
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs[0], sep.inputs[0])
    sec = nt.nodes.new("ShaderNodeAttribute")
    sec.attribute_name = "sec"
    idx = math_node(nt, "FLOOR", math_node(nt, "MULTIPLY_ADD", sec.outputs["Fac"], 4.0, time_node(nt, rate)))
    u = math_node(nt, "DIVIDE", math_node(nt, "ADD", math_node(nt, "DIVIDE", sep.outputs[0], tile_u), idx), float(frames))
    v = math_node(nt, "DIVIDE", sep.outputs[1], tile_v)
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u, cmb.inputs[0])
    nt.links.new(v, cmb.inputs[1])
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = _TL.image(tex, closest=False)
    tn.interpolation = "Linear"
    nt.links.new(cmb.outputs[0], tn.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    nt.links.new(tn.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = (*tint, 1.0)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = 0.2
    if emit:
        nt.links.new(tn.outputs["Color"], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = emit
    if sparkle:
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.voronoi_dimensions = "2D"
        vo.inputs["Scale"].default_value = sparkle_n
        nt.links.new(uv.outputs[0], vo.inputs["Vector"])
        cs = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(vo.outputs["Color"], cs.inputs[0])
        tw = math_node(nt, "FRACT", math_node(nt, "MULTIPLY_ADD", cs.outputs[0], 13.0, time_node(nt, 0.006)))
        on = math_node(nt, "LESS_THAN", tw, sparkle_on)
        dot = math_node(nt, "LESS_THAN", vo.outputs["Distance"], 0.13)
        k = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", on, dot), sparkle)
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*sparkle_col, 1.0)
        nt.links.new(k, em.inputs["Strength"])
        add = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(bs.outputs[0], add.inputs[0])
        nt.links.new(em.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs["Surface"])
        return m
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


def stadium_bowl(tag, a, b, prof, mats, n_sec=72, sub=2, npow=2.6, seed=0):
    """Stands round a pitch. prof(angle_deg) -> [(d0, z0, d1, z1, key), ...]: profile segments (d = metres out from the
    pitch-side superellipse a x b) swept round in n_sec sectors; mats {key: material}. UVs in metres (u along the ring,
    v along the segment) and a per-sector random 'sec' attribute (stand_mat). Faces look in toward the pitch."""
    keys = list(mats)
    rng = random.Random(seed)
    R = (a + b) / 2
    M = n_sec * sub
    ts = [2 * math.pi * i / M - math.pi for i in range(M + 1)]
    pts = [_sell(t, a, b, npow) for t in ts]
    arc = [0.0]
    for p, q in zip(pts, pts[1:]):
        arc.append(arc[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    verts, faces, uvs, fmat, secs = [], [], [], [], []
    for s in range(n_sec):
        sv = rng.random()
        i0 = s * sub
        ang = math.degrees(ts[i0 + sub // 2])
        for (d0, z0, d1, z1, key) in prof(ang):
            seg_len = math.hypot(d1 - d0, z1 - z0)
            base = len(verts)
            for j in range(sub + 1):
                t = ts[i0 + j]
                for (d, z, vv) in ((d0, z0, 0.0), (d1, z1, seg_len)):
                    x, y = _sell(t, a + d, b + d, npow)
                    verts.append((x, y, z))
                    uvs.append((arc[i0 + j] * (R + d) / R, vv))
                    secs.append(sv)
            for j in range(sub):
                aa, bb = base + 2 * j, base + 2 * (j + 1)
                faces.append((aa, aa + 1, bb + 1, bb))
                fmat.append(keys.index(key))
    me = bpy.data.meshes.new(f"st_{tag}")
    me.from_pydata(verts, [], faces)
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.material_index = fmat[poly.index]
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    at = me.attributes.new("sec", "FLOAT", "POINT")
    at.data.foreach_set("value", np.array(secs, np.float32))
    for k in keys:
        me.materials.append(mats[k])
    ob = bpy.data.objects.new(f"st_{tag}", me)
    _TL.col().objects.link(ob)
    return ob


def ring_slab(tag, a, b, d0, d1, z0, z1, m, n=128, npow=2.6):
    """A flat ring (a roof, a walkway) between offsets d0..d1 of the superellipse, z0..z1 thick, with an inner fascia."""
    verts, faces = [], []
    for i in range(n):
        t = 2 * math.pi * i / n
        for d in (d0, d1):
            x, y = _sell(t, a + d, b + d, npow)
            verts += [(x, y, z0), (x, y, z1)]
    for i in range(n):
        p, q = i * 4, ((i + 1) % n) * 4
        faces += [(p + 1, p + 3, q + 3, q + 1), (p, q, q + 2, p + 2), (p, p + 1, q + 1, q)]
    return mesh_from(f"ring_{tag}", verts, faces, m)


def stand_z(prof, d):
    """Height of the stand surface at offset d (the first sloped segment containing d)."""
    for (d0, z0, d1, z1, key) in prof:
        if d1 > d0 and d0 <= d <= d1:
            return z0 + (z1 - z0) * (d - d0) / (d1 - d0)
    return prof[-1][3]


def stand_xy(a, b, d, x, npow=2.6, side=-1):
    """y on the near (side=-1) or far (+1) long side of the superellipse offset d, at x."""
    A, B = a + d, b + d
    k = max(0.0, 1.0 - (abs(x) / A) ** npow)
    return side * B * k ** (1.0 / npow)


def uv_plane(name, w, h, loc, m, rot_z=0.0):
    """w x h plane (XY) with 0..1 UVs, for a whole-texture image (a pitch, a ceremony floor)."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.verify()
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = c
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(rot_z))
    me.materials.append(m)
    return ob


def band_mat(name, cols, strength=0.0, rough=0.8):
    """Vertical colour bands across U (a plain tricolour flag): cols = [rgb, ...] in equal widths."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    n = len(cols)
    r = ramp_node(nt, sep.outputs["X"], [(i / n, c) for i, c in enumerate(cols)], interp="CONSTANT")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(r.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    if strength:
        nt.links.new(r.outputs["Color"], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = strength
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = False
    return m


def wave_flag(tag, loc, m, w=1.8, h=1.2, pole=2.6, swing=25.0, hz=0.9, seed=0, yaw=0.0):
    """A flag on a pole held up in the crowd: the cloth ripples (Wave modifier weighted away from the pole) and the
    pole swings side to side."""
    piv = bpy.data.objects.new(f"flagpiv_{tag}", None)
    _TL.col().objects.link(piv)
    piv.location = loc
    cyl(f"flagpole_{tag}", 0.025, pole, (0, 0, pole / 2), mat("flagpole", (0.6, 0.6, 0.6), rough=0.4)).parent = piv
    nx, ny = 12, 8
    vs, fs, uvs = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            vs.append((w * i / nx, h * j / ny, 0.0))
            uvs.append((i / nx, j / ny))
    for j in range(ny):
        for i in range(nx):
            p = j * (nx + 1) + i
            fs.append((p, p + 1, p + nx + 2, p + nx + 1))
    me = bpy.data.meshes.new(f"flag_{tag}")
    me.from_pydata(vs, [], fs)
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    me.materials.append(m)
    fl = bpy.data.objects.new(f"flag_{tag}", me)
    _TL.col().objects.link(fl)
    vg = fl.vertex_groups.new(name="fly")
    for k, v in enumerate(vs):
        vg.add([k], min(1.0, v[0] / w * 1.4), "REPLACE")
    wv = fl.modifiers.new("wave", "WAVE")
    wv.use_y = False
    wv.use_normal = False
    wv.height = 0.18
    wv.width = 0.7
    wv.narrowness = 1.2
    wv.speed = 0.09
    wv.time_offset = -seed * 7.0
    wv.vertex_group = "fly"
    fl.parent = piv
    fl.location = (0.0, 0.0, pole - h)
    fl.rotation_euler = (math.radians(90), 0, 0)
    for f in range(0, _frames() + 2, 2):
        t = f / 30.0
        piv.rotation_euler = (0, math.radians(swing * math.sin(t * hz * 2 * math.pi + seed)), math.radians(yaw))
        piv.keyframe_insert("rotation_euler", frame=f)
    return piv


def flare(tag, loc, f_on, col=(1.0, 0.18, 0.1), smoke_col=(0.95, 0.35, 0.3), smoke_h=26.0, smoke_r=6.0, dens=0.16,
          lean=(0.5, 0.2), strength=4.0, light_e=0.0, r=0.7):
    """A burning road flare held up in the stands: a fierce flickering point, and a plume of coloured smoke growing
    from it once lit."""
    fm = emit_mat(f"flare_{tag}", col, strength)
    bl = ball(f"flare_{tag}", r, loc, fm, subdiv=1)
    no_shadow(bl)
    r = random.Random(sum(map(ord, tag)))
    for f in range(0, _frames() + 2):
        k = 0.0 if f < f_on else 0.6 + 0.4 * r.random()
        bl.scale = (k + 1e-3,) * 3
        bl.keyframe_insert("scale", frame=f)
    if light_e:
        lo = light(f"flare_l_{tag}", "POINT", (loc[0], loc[1], loc[2] + 1.0), col, light_e, size=0.4)
        lo.data.energy = 0.0
        lo.data.keyframe_insert("energy", frame=f_on - 1)
        lo.data.energy = light_e * _TL.LIGHT_SCALE
        lo.data.keyframe_insert("energy", frame=f_on + 2)
    if smoke_h:
        sm = smoke_mat(f"flsmk_{tag}", color=smoke_col, density=dens, scale=1.8, rise=0.012, lean=lean, anis=0.2,
                       glow=col, glow_strength=0.4, glow_low=0.08,
                       keys={"density": [[0, 0.0], [f_on, 0.0], [f_on + 25, 1.0]]})
        smoke_plume(f"flsmk_{tag}", loc, smoke_r, smoke_h, sm)
    return bl


def set_kickoff(o):
    """11 June 2026, Mexico City, 1 PM: the opening match kicks off in a packed, sunlit concrete bowl. The camera is in
    the lower tier, zoomed on the centre circle; at the whistle the ball goes back, the crowd erupts, flares and
    coloured smoke go up in the far stand, flags wave in front of the lens and it pulls out to the whole stadium."""
    frames = _frames()
    sky_world([(0.0, (0.8, 0.82, 0.82)), (0.1, (0.62, 0.7, 0.82)), (0.45, (0.36, 0.52, 0.8)), (1.0, (0.24, 0.4, 0.74))],
              light=(0.62, 0.68, 0.8), light_strength=o.get("amb", 0.8))
    sun(o.get("sun_az", 200.0), o.get("sun_el", 74.0), (1.0, 0.96, 0.9), o.get("sun", 3.4), angle=1.5)
    volume_range(500.0, 1.0, "4", 64)
    glare("Bloom", threshold=1.0, strength=0.3, size=0.5)
    a, b = 62.0, 44.0
    low = [(0, 0, 0, 1.6, "wall"), (0, 1.6, 28, 20, "lower")]
    prof_all = low + [(28, 20, 30.5, 20, "walk"), (30.5, 20, 30.5, 25, "boxes"), (30.5, 25, 56, 44, "upper"),
                      (56, 44, 56, 47.5, "back")]

    def prof(ang):
        if -103 < ang < -77:
            return [(0, 0, 0, 1.6, "wall"), (0, 1.6, 28, 20, "plain")] + prof_all[2:]
        return prof_all
    mats_ = {"wall": mat("ko_wall", (0.12, 0.2, 0.16), rough=0.7),
             "lower": stand_mat("ko_stand", "hi_crowd_mex.png", rate=o.get("rate", 0.13)),
             "plain": mat("ko_seats", (0.3, 0.32, 0.36), tex="concrete.png", tile=2.0),
             "walk": mat("ko_walk", (0.45, 0.44, 0.42), tex="concrete.png", tile=3.0),
             "boxes": mat("ko_boxes", (0.6, 0.62, 0.66), tex="hi_windows2.png", tile=6.0),
             "upper": stand_mat("ko_stand2", "hi_crowd_mex.png", rate=o.get("rate", 0.13) * 0.8),
             "back": mat("ko_back", (0.5, 0.5, 0.5), tex="concrete.png", tile=4.0)}
    stadium_bowl("ko", a, b, prof, mats_, n_sec=80, seed=4)
    roof = mat("ko_roof", (0.35, 0.36, 0.38), rough=0.6, metal=0.3)
    ring_slab("ko_roof", a, b, 24.0, 60.0, 48.0, 49.2, roof)
    for i in range(24):
        t = 2 * math.pi * i / 24
        x, y = _sell(t, a + 57, b + 57)
        cyl(f"ko_col{i}", 0.6, 48.5, (x, y, 24.0), roof, seg=6)
    # pitch, apron, goals, boards
    uv_plane("ko_pitch", 105.0, 68.0, (0, 0, 0.03), mat("ko_pitch", tex="hi_pitch.png", uv_fixed=True, rough=0.9))
    slab("ko_apron", -a - 4, a + 4, -b - 4, b + 4, -0.2, 0.0, mat("ko_apron", (0.16, 0.34, 0.12), rough=0.95))
    white = mat("ko_post", (0.95, 0.95, 0.95), rough=0.4)
    for sx in (-1, 1):
        x = sx * 52.5
        for sy in (-1, 1):
            cyl("ko_goalpost", 0.08, 2.44, (x, sy * 3.66, 1.22), white, seg=6)
        cyl("ko_bar", 0.08, 7.32, (x, 0, 2.44), white, seg=6, rot=(90, 0, 0))
        box("ko_net", (2.0, 7.3, 2.4), (x + sx * 1.0, 0, 1.2), mat("ko_net", (0.9, 0.9, 0.9), alpha=0.35))
    led = emit_mat("ko_board", (0.15, 0.35, 0.9), 1.2)
    led2 = emit_mat("ko_board2", (0.92, 0.92, 0.95), 1.0)
    for k in range(-11, 11):
        for sy in (-1, 1):
            box("ko_board", (5.0, 0.2, 0.9), (k * 5.2 + 2.6, sy * 38.0, 0.45), led if (k % 2) else led2)
    sc = mat("ko_score", tex="hi_score.png", uv_fixed=True, tex_emit=True, emit_strength=1.4)
    quad("ko_screen", 26.0, 8.1, (0, b + 38.0, 52.0), sc)
    box("ko_screen_frame", (27.0, 0.6, 9.0), (0, b + 38.6, 52.0), mat("ko_frame", (0.05, 0.05, 0.06)))
    # the two teams lined up for the kick-off (home in green, visitors in yellow), the referee, the ball
    kick = o.get("kick", 40)
    kits = [((0.05, 0.42, 0.18), (0.92, 0.92, 0.92)), ((0.95, 0.78, 0.1), (0.1, 0.35, 0.15))]
    home = [(-50, 0), (-30, -20), (-32, -7), (-32, 7), (-30, 20), (-15, -16), (-16, 0), (-14, 15), (-0.6, 0.4), (-6, -11),
            (-6, 11)]
    away = [(50, 0), (30, -21), (31, -7), (31, 7), (30, 21), (14, -16), (13, 0), (14, 16), (10, -6), (10.5, 6), (9.6, 0.5)]
    ball_ob = ball("ko_ball", 0.22, (0, 0, 0.22), mat("ko_ballm", (0.95, 0.95, 0.95), rough=0.4), subdiv=1)
    bx_keys = [[0, (0.0, 0.0)], [kick, (0.0, 0.0)], [kick + 22, (-15.0, 0.6)], [kick + 40, (-14.0, 1.0)],
               [kick + 70, (-4.0, -6.0)], [frames + 2, (6.0, -14.0)]]
    for f in range(0, frames + 2):
        x, y = keyed([[k, v[0]] for k, v in bx_keys], f, 0.0, smooth=True), keyed([[k, v[1]] for k, v in bx_keys], f, 0.0)
        ball_ob.location = (x, y, 0.22)
        ball_ob.keyframe_insert("location", frame=f)
    # the players and the referee are rigged people (cloned in post from one hidden source, painted in their kits):
    # still on their marks until the whistle, then running off at their own pace, facing where they go
    allp = [(0, p) for p in home] + [(1, p) for p in away] + [(2, (0.0, -14.0))]
    players = []
    for i, (team, (x0, y0)) in enumerate(allp):
        r = random.Random(700 + i)
        gk = (x0, y0) in ((-50, 0), (50, 0))
        v = (0.4 if gk else r.uniform(2.0, 4.2)) if team == 0 else (-(0.4 if gk else r.uniform(1.2, 3.0)) if team == 1
                                                                     else r.uniform(1.5, 2.5))
        vy = r.uniform(-0.8, 0.8)
        delay = r.randint(0, 9)
        yaw0 = 90.0 if team == 0 else -90.0 if team == 1 else 0.0
        path, yaws, prev = [], [], None
        for f in range(0, frames + 3, 2):
            t = max(0.0, (f - kick - delay) / 30.0)
            ramp = min(1.0, t / 0.8)
            dx = v * t * ramp
            dy = vy * t * ramp
            if team == 0 and i == 6:      # the midfielder the ball is played back to
                bx = keyed([[k, q[0]] for k, q in bx_keys], f + 3, 0.0)
                by = keyed([[k, q[1]] for k, q in bx_keys], f + 3, 0.0)
                dx, dy = (bx - 0.8 - x0) * min(1.0, t * 1.5), (by - y0) * min(1.0, t * 1.5)
            p_ = (x0 + dx, y0 + dy, 0.03)
            yw = yaws[-1][1] if yaws else yaw0
            if prev is not None and math.hypot(p_[0] - prev[0], p_[1] - prev[1]) > 0.02:
                yw = math.degrees(math.atan2(p_[0] - prev[0], -(p_[1] - prev[1])))
                while yw - yaws[-1][1] > 180:
                    yw -= 360
                while yw - yaws[-1][1] < -180:
                    yw += 360
            path.append([f, p_])
            yaws.append([f, yw])
            prev = p_
        # keep turns smooth: average the heading over a few keys
        sm = [[yaws[k][0], sum(q[1] for q in yaws[max(0, k - 3):k + 1]) / len(yaws[max(0, k - 3):k + 1])]
              for k in range(len(yaws))]
        var = (3 if team == 0 else 4) if gk else team
        players.append({"pos": path[0][1], "path": path, "yaw_keys": sm, "shift": delay, "var": var,
                        "scale": r.uniform(0.97, 1.04)})
    o["_players"] = players
    # the near rows in front of the camera (rigged fans, cloned in post) wherever the lens can see them: standing on
    # the slope, jumping and throwing their arms up once it kicks off
    cx = o.get("cx", 0.0)
    fans = []
    rr = random.Random(77)
    for d in np.arange(1.0, 13.2, 0.85):
        D = 14.45 - d
        half = 0.72 * D + 0.5
        x = cx - half + rr.uniform(0, 0.4)
        while x < cx + half:
            if not (abs(x - cx) < 1.8 and d > 10.6):
                y = stand_xy(a, b, d, x) + 0.25
                z = stand_z(low, d)
                sp = {"pos": (x, y, z), "yaw": 180.0 + rr.uniform(-15, 15), "kind": "stand"}
                if rr.random() < 0.65:
                    t0 = kick + 3 + rr.randint(0, 8)
                    hz = rr.uniform(1.9, 2.5)
                    amp = rr.uniform(0.14, 0.3)
                    ph = rr.uniform(0, 1)
                    pth = [[1, (x, y, z)], [t0, (x, y, z)]]
                    for f in range(t0 + 2, frames + 3, 2):
                        k = min(1.0, (f - t0) / 8.0)
                        pth.append([f, (x, y, z + amp * k * abs(math.sin(math.pi * (hz * (f - t0) / 30.0 + ph))))])
                    sp["path"] = pth
                fans.append(sp)
            x += rr.uniform(0.6, 0.85) * (1.0 if D < 7 else 1.25)
    o["_fans"] = fans
    band = band_mat("ko_tricolour", [(0.0, 0.42, 0.2), (0.95, 0.95, 0.95), (0.8, 0.07, 0.12)])
    for k, (fx, fd, sw) in enumerate(o.get("flags", [(-3.4, 10.0, 28), (4.6, 7.6, 34), (-9.0, 5.6, 22), (11.0, 9.0, 30)])):
        wave_flag(f"ko{k}", (fx, stand_xy(a, b, fd, fx) + 0.2, stand_z(low, fd) + 1.5), band, swing=sw, seed=k,
                  hz=0.8 + 0.15 * k, yaw=180.0)
    # flares and coloured smoke in the far stand once it kicks off
    for k, (fx, fd, col, scol, fo) in enumerate(o.get("flares", [
            (-22.0, 9.0, (1.0, 0.15, 0.08), (0.95, 0.35, 0.3), 6), (8.0, 14.0, (1.0, 0.2, 0.1), (0.95, 0.4, 0.33), 12),
            (30.0, 6.0, (0.2, 1.0, 0.3), (0.3, 0.8, 0.4), 18), (-40.0, 18.0, (1.0, 0.18, 0.1), (0.9, 0.3, 0.28), 22),
            (44.0, 12.0, (1.0, 0.2, 0.1), (0.95, 0.38, 0.32), 9), (-8.0, 22.0, (0.25, 1.0, 0.35), (0.35, 0.82, 0.45), 26)])):
        y = stand_xy(a, b, fd, fx, side=1)
        flare(f"ko{k}", (fx, y, stand_z(low, fd) + 1.8), kick + fo, col=col, smoke_col=scol, smoke_h=30.0, smoke_r=7.0,
              dens=o.get("smoke_d", 0.6), lean=(0.4, -0.2))
    o["_low"] = low

    def post(spec, bp, mats, mouth, frames_, cam):
        open_camera(cam, 2000.0, 0.1)
        face_camera(cam)
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)])
        kick_crowd(spec, o, frames_)
    return {"floor": 0.0, "post": post}


def kick_crowd(spec, o, frames):
    """The rigged footballers and fans of the kick-off (see set_kickoff)."""
    kick = o.get("kick", 40)
    roles = roles_of(spec)
    # players: one hidden source in kit variants (Mexico green / white, South Africa yellow / green, the referee in
    # black, the keepers in orange and purple), each clone on its own path
    kits = [((0.04, 0.4, 0.17), (0.94, 0.94, 0.94)), ((0.98, 0.8, 0.08), (0.06, 0.36, 0.16)),
            ((0.05, 0.05, 0.06), (0.05, 0.05, 0.06)), ((0.98, 0.45, 0.08), (0.1, 0.1, 0.12)),
            ((0.42, 0.18, 0.62), (0.42, 0.18, 0.62))]
    src = next(n for n, ro in roles.items() if ro == "player")
    outs = [{"top": t, "legs": l, "feet": (0.04, 0.04, 0.04), "hair": (0.06, 0.04, 0.03), "skin": None} for t, l in kits]
    plan = {src: {"gestures": [{"kind": "relax", "base": True, "keys": [[1, 1.0], [kick - 2, 1.0], [kick + 8, 0.0]]}],
                  "outfits": outs, "clones": o["_players"], "hide": True, "seed": 3}}
    HP.crowd(spec, plan, frames)
    # fans: green shirts mostly, then white, red, the odd yellow or black; some with phones, some with hand flags
    band = bpy.data.materials.get("ko_tricolour")
    up = lambda hz, k0: {"kind": "up", "hz": hz, "keys": [[1, 0.0], [kick + k0, 0.0], [kick + k0 + 6, 1.0]]}
    G = {
        "up": [up(2.2, 3)],
        "fist": [{"kind": "fist", "hz": 2.0, "keys": [[1, 0.0], [kick + 4, 0.0], [kick + 9, 1.0]]}],
        "clap": [{"kind": "clap", "hz": 2.6, "keys": [[1, 1.0], [kick + 3, 1.0], [kick + 9, 0.0]]}, up(1.8, 5)],
        "film": [{"kind": "film", "lift_keys": [[1, 0.0], [kick, 0.03], [150, 0.12]], "keys": [[1, 0.0], [8, 0.0], [16, 1.0]]}],
        "flag": [{"kind": "relax", "base": True, "keys": [[1, 1.0]]},
                 {"kind": "fist", "hand": "R", "hz": 1.6, "keys": [[1, 0.65], [kick + 3, 0.65], [kick + 9, 1.0]]}],
    }
    P = {"film": [("phone", {"f": 60})], "flag": [("flag", {"f": kick + 20, "m": band, "w": 0.6, "h": 0.4, "pole": 0.8})]}

    def fan(r, v):
        q = r.random()
        v["top"] = ((0.04, 0.4, 0.17) if q < 0.5 else (0.92, 0.92, 0.92) if q < 0.68 else (0.72, 0.08, 0.1) if q < 0.82
                    else (0.95, 0.8, 0.1) if q < 0.9 else (0.08, 0.08, 0.1))
        return v
    rig_crowd(spec, frames, o["_fans"], G, P, W={"up": 3, "fist": 2, "clap": 2, "film": 1.2, "flag": 0.8}, seed=77,
              shift=(-12, 12), outfit_fn=fan, outfits=8)


# ------------------------------------------------------------------------------------------------ LA opening
def _spandrel(tag, w, h, depth, loc, m, r=None):
    """Wall panel w x h with a round-arched opening (radius w/2, springing at its foot) cut out, depth thick."""
    r = r or w / 2
    bm = bmesh.new()
    pts = [(-w / 2, 0), (-w / 2, h), (w / 2, h), (w / 2, 0)]
    for i in range(1, 12):
        ang = math.pi * i / 12
        pts.append((r * math.cos(ang), r * math.sin(ang)))
    vs = [bm.verts.new((x, 0.0, z)) for x, z in pts]
    f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [g for g in ex["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nv, vec=(0, depth, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(f"spandrel_{tag}")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(f"spandrel_{tag}", me)
    _TL.col().objects.link(ob)
    ob.location = loc
    me.materials.append(m)
    return ob


def peristyle(y, z0, m, half=4, bay=8.4, pier=2.6, h=22.0, big=11.0):
    """A generic monumental colonnade at the end of a bowl: round arches on piers either side of a taller central arch,
    an entablature, and a cauldron on a pedestal above the middle. Returns (cauldron rim position, total width)."""
    top = z0 + h
    span = bay - pier
    xe = big / 2 + pier * 1.6
    for s in (-1, 1):
        box(f"per_bigpier{s}", (pier * 1.6, 5.0, h + 7.0), (s * (big / 2 + pier * 0.8), y, z0 + (h + 7.0) / 2), m)
        for j in range(half):
            oc = xe + j * bay + span / 2
            box(f"per_pier{s}{j}", (pier, 4.0, h), (s * (xe + j * bay + span + pier / 2), y, z0 + h / 2), m)
            _spandrel(f"{s}{j}", span, 5.0, 4.0, (s * oc, y - 2.0, top - 5.0), m)
    W = 2 * (xe + half * bay)
    box("per_entab", (W, 4.6, 2.2), (0, y, top + 1.1), m)
    _spandrel("big", big, 7.0, 5.0, (0, y - 2.5, top), m)
    box("per_entab_big", (big + pier * 3.4, 5.4, 2.6), (0, y, top + 8.3), m)
    cyl("per_pedestal", 1.6, 4.0, (0, y, top + 11.6), m, seg=10)
    cyl("per_cauldron", 1.4, 2.4, (0, y, top + 14.8), mat("per_bronze", (0.35, 0.22, 0.1), rough=0.4, metal=0.8),
        seg=14, r2=3.2)
    return Vector((0, y, top + 16.0)), W


def set_losangeles(o):
    """14 July 2028, Los Angeles: night, the opening ceremony in a vast open bowl. Zoomed on the colonnade at the far
    end, a small flame climbs to the cauldron and it bursts alight; the camera pulls out as fireworks go up all round
    the rim, the floor glows with the show and the stands are a sea of phone lights."""
    frames = _frames()
    sky_world([(0.0, (0.22, 0.11, 0.06)), (0.05, (0.08, 0.05, 0.07)), (0.28, (0.014, 0.016, 0.034)),
               (1.0, (0.004, 0.005, 0.012))], light=(0.2, 0.22, 0.32), light_strength=o.get("amb", 0.25),
              stars="hi_stars.png", stars_strength=0.08)
    volume_range(1200.0, 1.0, "4", 64)
    glare("Bloom", threshold=o.get("glare_t", 0.8), strength=o.get("glare_s", 0.8), size=0.7)
    a, b = 46.0, 72.0
    side = [(0, 0, 0, 1.2, "wall"), (0, 1.2, 44, 32, "stand"), (44, 32, 44, 35, "back")]
    end = [(0, 0, 0, 1.2, "wall"), (0, 1.2, 20, 14, "stand"), (20, 14, 20, 15.5, "back")]

    def prof(ang):
        if 62 < ang < 118:
            return end
        if -104 < ang < -76:
            return [(0, 0, 0, 1.2, "wall"), (0, 1.2, 44, 32, "plain"), (44, 32, 44, 35, "back")]
        return side
    mats_ = {"wall": mat("la_wall", (0.06, 0.06, 0.08), rough=0.7),
             "stand": stand_mat("la_stand", "hi_crowd_night.png", rate=0.1, emit=o.get("stand_emit", 0.1),
                                tint=(0.2, 0.2, 0.24), sparkle=o.get("sparkle", 10.0),
                                sparkle_on=o.get("sparkle_on", 0.07)),
             "plain": mat("la_seats", (0.12, 0.12, 0.14), tex="concrete.png", tile=2.0),
             "back": mat("la_back", (0.2, 0.19, 0.18), tex="concrete.png", tile=4.0)}
    stadium_bowl("la", a, b, prof, mats_, n_sec=84, seed=5)
    # the floor: a dark track, the glowing ceremony stage
    slab("la_floor", -a - 2, a + 2, -b - 2, b + 2, -0.2, 0.0, mat("la_floor", (0.03, 0.03, 0.04), rough=0.6))
    fs = mat("la_show", tex="hi_field_show.png", uv_fixed=True, tex_emit=True, emit_strength=o.get("show_emit", 1.6))
    uv_plane("la_show", 100.0, 66.0, (0, 0, 0.03), fs, rot_z=90.0)
    # light towers on the rim
    tow = mat("la_tower", (0.1, 0.1, 0.11), metal=0.5, rough=0.5)
    pan = emit_mat("la_flood", (1.0, 0.95, 0.85), 2.5)
    for sx in (-1, 1):
        for yy in (-50, 10):
            x = sx * (a + 46)
            cyl("la_tower", 0.8, 50.0, (x, yy, 25.0), tow, seg=6)
            box("la_floodpanel", (1.0, 10.0, 5.0), (x - sx * 0.6, yy, 50.0), pan)
    # the colonnade at the far end, lit warm from below, a deep blue glow behind its arches
    stone = mat("la_stone", (0.62, 0.55, 0.45), tex="concrete.png", tile=3.0, rough=0.8)
    py = b + 24.0
    slab("la_podium", -62, 62, py - 6, py + 4, 0.0, 15.0, stone)
    rim, W = peristyle(py, 15.0, stone)
    quad("la_backglow", 160.0, 60.0, (0, py + 12.0, 30.0), emit_mat("la_backglow", (0.12, 0.18, 0.55), o.get("glow", 0.04)),
         rot=(90, 0, 0)).hide_render = not o.get("glow")
    for k, lx in enumerate((-36, -18, 0, 18, 36)):
        light(f"la_up{k}", "SPOT", (lx, py - 22.0, 16.0), (1.0, 0.78, 0.5), o.get("uplight", 6.0e4), size=1.0,
              rot=(128, 0, 0), spot=50)
    # the torch climbs a stair to the cauldron, then the cauldron bursts into flame
    ign = o.get("ignite", 52)
    tf = emit_mat("la_torchflame", (1.0, 0.6, 0.2), 30.0)
    torch = ball("la_torch", 0.3, (14, py - 3, 16), tf, subdiv=1)
    no_shadow(torch)
    tl = light("la_torch_l", "POINT", (14, py - 3, 16), (1.0, 0.6, 0.3), 4.0e3, size=0.3)
    path_ = [[0, (14.0, py - 3.0, 16.0)], [14, (13.0, py - 3.0, 17.0)], [ign - 6, (2.0, py - 3.0, rim.z - 0.4)],
             [ign, (0.8, py - 2.0, rim.z + 0.3)]]
    for f in range(0, frames + 2):
        p = keyed([[k, v[0]] for k, v in path_], f, 0.0, smooth=False), keyed([[k, v[1]] for k, v in path_], f, 0.0), \
            keyed([[k, v[2]] for k, v in path_], f, 0.0, smooth=False)
        torch.location = p
        torch.keyframe_insert("location", frame=f)
        tl.location = p
        tl.keyframe_insert("location", frame=f)
    fmat = flame_mat("la_cauldron_flame", strength=o.get("flame_s", 2.4))
    for k in range(7):
        r = random.Random(30 + k)
        fb = billboard(f"la_cflame{k}", r.uniform(2.6, 4.0), r.uniform(6.0, 10.0),
                       (rim.x + r.uniform(-1.8, 1.8), rim.y + r.uniform(-1.2, 1.2), rim.z - 0.4), fmat)
        flicker_scale(fb, 0.2, seed=k, keys=[[0, 0.001], [ign, 0.001], [ign + 3, 1.25], [ign + 12, 1.0]])
    cl = light("la_cauldron_l", "POINT", (rim.x, rim.y - 3.0, rim.z + 3.0), (1.0, 0.6, 0.25), 1.0, size=2.0)
    for f, e in ((0, 0.0), (ign, 0.0), (ign + 3, o.get("cauldron_e", 5.0e4) * 1.5), (ign + 12, o.get("cauldron_e", 5.0e4))):
        cl.data.energy = e * _TL.LIGHT_SCALE
        cl.data.keyframe_insert("energy", frame=f)
    # the near rows in the end stand in front of the lens (rigged people, cloned in post): silhouettes against the
    # floor, phones up, jumping once the cauldron is lit; only where the lens can see them
    cx = o.get("cx", 0.0)
    cam_y = o.get("cam_y", -104.3)
    fans = []
    rr = random.Random(78)
    for d in np.arange(16.0, 31.5, 0.85):
        x = -13.0 + rr.uniform(0, 0.5)
        while x < 13.0:
            y = -(b + d) * max(0.0, 1.0 - (abs(x) / (a + d)) ** 2.6) ** (1 / 2.6)
            D = y + 0.25 - cam_y
            vis = D > 0.8 and abs(x - cx) < 0.8 * D + 0.6
            if vis and not (abs(x - cx) < 1.8 and d > 29.4):
                z = stand_z(side, d)
                sp = {"pos": (x, y + 0.25, z), "yaw": 180.0 + rr.uniform(-12, 12), "kind": "stand"}
                if rr.random() < 0.55:
                    t0 = ign + 3 + rr.randint(0, 8)
                    hz, amp, ph = rr.uniform(1.6, 2.2), rr.uniform(0.1, 0.22), rr.uniform(0, 1)
                    pth = [[1, sp["pos"]], [t0, sp["pos"]]]
                    for f in range(t0 + 2, frames + 3, 2):
                        k = min(1.0, (f - t0) / 8.0)
                        pth.append([f, (x, y + 0.25, z + amp * k * abs(math.sin(math.pi * (hz * (f - t0) / 30.0 + ph))))])
                    sp["path"] = pth
                fans.append(sp)
            x += rr.uniform(0.6, 0.8) * (1.0 if D < 8 else 1.3)
    o["_fans"] = fans
    # fireworks all round the rim once it is lit
    sched = o.get("shells") or [
        [ign + 10, (-80, 60, 90), "gold", "peony", 40], [ign + 14, (80, 60, 95), "gold", "peony", 40],
        [ign + 22, (0, py + 20, 120), "white", "willow", 60], [ign + 30, (-95, 0, 80), "red", "peony", 38],
        [ign + 32, (95, 0, 85), "blue", "peony", 38], [ign + 40, (-40, py + 10, 110), "gold", "ring", 42],
        [ign + 44, (40, py + 10, 112), "silver", "ring", 42], [ign + 52, (0, py + 30, 140), "red", "peony", 60],
        [ign + 58, (-100, 40, 100), "white", "crackle", 40], [ign + 60, (100, 40, 100), "white", "crackle", 40],
        [ign + 68, (-60, py, 130), "blue", "peony", 50], [ign + 72, (60, py, 125), "gold", "willow", 55],
        [ign + 80, (0, py + 15, 150), "gold", "willow", 75], [ign + 86, (-90, -30, 90), "red", "peony", 40],
        [ign + 88, (90, -30, 92), "red", "peony", 40], [ign + 96, (-30, py + 20, 120), "white", "peony", 55],
        [ign + 100, (30, py + 20, 118), "blue", "peony", 55], [ign + 108, (0, py + 10, 135), "gold", "ring", 60],
        [ign + 112, (-80, 70, 70), "silver", "peony", 35], [ign + 114, (80, 70, 72), "silver", "peony", 35]]
    shells = []
    for i, (f0, at, col, kind, rad) in enumerate(sched):
        if f0 > frames + 10:
            continue
        at = Vector(at)
        lx = at.x * 1.0
        sh = Firework(tuple(at), f0, col, kind, n=100 if kind != "ring" else 70, radius=rad,
                      life=55 if kind != "willow" else 80, launch=(lx, at.y, 34.0), rise=16, seed=40 + i,
                      color2="gold" if col == "white" and kind == "peony" else None, light_e=o.get("fw_light", 4.0e4))
        sh.flash_light(f"la_flash{i}")
        shells.append(sh)
    smk = smoke_mat("la_fwsmoke", color=(0.5, 0.5, 0.54), density=o.get("smoke_d", 0.003), scale=1.5, rise=0.004,
                    lean=(0.3, 0.0), keys={"density": [[0, 0.2], [ign + 20, 0.2], [ign + 90, 1.0]]})
    smoke_plume("la_smoke", (0, 40, 60), 160.0, 120.0, smk)

    def post(spec, bp, mats, mouth, frames_, cam):
        open_camera(cam, 3000.0, 0.1)
        face_camera(cam)
        cm = cam_mats(cam, frames_)
        fireworks_post("la_fw", shells, frames_, cm, width=o.get("fw_w", 1.6))
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)])
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if i in o.get("phones", []):
                phone_in_hand(arm, f"p{i}", screen_col=(0.75, 0.8, 1.0), strength=2.0, f=o.get("phone_f", 40))
        G = {
            "film": [{"kind": "film", "lift_keys": [[1, 0.08], [180, 0.16]], "keys": [[1, 1.0]]}],
            "film2": [{"kind": "film", "hand": "both", "seed": 2, "lift_keys": [[1, 0.1], [180, 0.16]], "keys": [[1, 1.0]]}],
            "up": [{"kind": "up", "hz": 1.8, "keys": [[1, 0.0], [ign + 3, 0.0], [ign + 10, 1.0]]}],
            "clap": [{"kind": "clap", "hz": 2.6, "keys": [[1, 0.0], [ign + 2, 0.0], [ign + 8, 1.0]]}],
        }
        P = {"film": [("phone", {"f": 40, "screen": (0.75, 0.8, 1.0), "strength": 2.0})],
             "film2": [("phone", {"f": 40, "landscape": True, "screen": (0.75, 0.8, 1.0), "strength": 2.0})]}
        rig_crowd(spec, frames_, o["_fans"], G, P, W={"film": 3, "film2": 1.5, "up": 2, "clap": 1.5}, seed=78,
                  shift=(-10, 10))
    return {"floor": 0.0, "post": post}


# ================================================================================================ landscape helpers
def ridge(name, y, x0, x1, h, m, seed=0, z0=0.0, step=25.0, depth=60.0, rough=0.5):
    """A line of hills seen from afar: a jagged strip (noise heights h=(lo, hi)) standing at distance y."""
    r = random.Random(seed)
    xs = np.arange(x0, x1 + step, step)
    n = len(xs)
    k1, k2, k3 = r.uniform(0, 9), r.uniform(0, 9), r.uniform(0, 9)
    hs = []
    for x in xs:
        u = (x - x0) / max(1.0, x1 - x0)
        v = 0.5 + 0.3 * math.sin(u * 7.0 + k1) + 0.15 * math.sin(u * 17.0 + k2) + rough * 0.1 * math.sin(u * 53.0 + k3)
        hs.append(h[0] + (h[1] - h[0]) * min(1.0, max(0.0, v)))
    verts, faces = [], []
    for i, x in enumerate(xs):
        verts += [(x, y, z0 - 40.0), (x, y, z0 + hs[i]), (x, y + depth, z0 + hs[i] * 0.9), (x, y + depth, z0 - 40.0)]
    for i in range(n - 1):
        a, b = i * 4, (i + 1) * 4
        faces += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2)]
    ob = mesh_from(name, verts, faces, m)
    return ob, list(zip(xs, hs))


def disk(name, r, loc, m, seg=32):
    """A flat disc (XZ plane, facing -Y) with 0..1 UVs, for a sun, a moon, a corona card."""
    bm = bmesh.new()
    c = bm.verts.new((0, 0, 0))
    ring = [bm.verts.new((r * math.cos(2 * math.pi * i / seg), 0, r * math.sin(2 * math.pi * i / seg))) for i in range(seg)]
    fs = [bm.faces.new((c, ring[(i + 1) % seg], ring[i])) for i in range(seg)]
    uv = bm.loops.layers.uv.verify()
    for f in fs:
        for lp in f.loops:
            lp[uv].uv = (0.5 + lp.vert.co.x / (2 * r), 0.5 + lp.vert.co.z / (2 * r))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    ob.location = loc
    me.materials.append(m)
    no_shadow(ob)
    return ob


def puff_mat(name, top=(1.0, 1.0, 1.0), bottom=(0.62, 0.64, 0.7), strength=1.0, seed=0.0, alpha=1.0, scale=3.0):
    """Billboard cumulus: noise-torn soft blob in UV 0..1, bright top and grey belly (emissive, no lighting)."""
    m, nt, out = node_mat(name, "BLENDED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    du = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", u, 0.5), 2.0)
    dv = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", v, 0.42), 2.4)
    rr = math_node(nt, "SQRT", math_node(nt, "ADD", math_node(nt, "MULTIPLY", du, du), math_node(nt, "MULTIPLY", dv, dv)))
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u, comb.inputs[0])
    nt.links.new(v, comb.inputs[1])
    nt.links.new(math_node(nt, "MULTIPLY_ADD", oi.outputs["Random"], 31.0, seed), comb.inputs[2])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(comb.outputs[0], nz.inputs["Vector"])
    body = math_node(nt, "SUBTRACT", math_node(nt, "SUBTRACT", 1.0, rr), math_node(nt, "MULTIPLY", nz.outputs["Fac"], 0.9))
    flat = math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", v, 6.0), 1.0)          # flat cloud base
    a = math_node(nt, "MINIMUM", math_node(nt, "MAXIMUM", math_node(nt, "MULTIPLY", math_node(nt, "ADD", body, 0.15), 3.0), 0.0), 1.0)
    a = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", a, flat), alpha)
    sh = ramp_node(nt, math_node(nt, "ADD", v, math_node(nt, "MULTIPLY", nz.outputs["Fac"], 0.3)),
                   [(0.15, bottom), (0.75, top)])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(sh.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(a, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def palm(tag, loc, h=8.0, seed=0, lean=6.0):
    """A cabbage palm: a slightly leaning ringed trunk and a ragged crown of drooping fronds."""
    r = random.Random(seed)
    trunk = mat("palm_trunk", (0.32, 0.27, 0.2), rough=0.95)
    frond = mat("palm_frond", (0.16, 0.26, 0.09), rough=0.85)
    piv = bpy.data.objects.new(f"palm_{tag}", None)
    _TL.col().objects.link(piv)
    piv.location = loc
    piv.rotation_euler = (math.radians(r.uniform(-lean, lean)), math.radians(r.uniform(-lean, lean)), 0)
    cyl(f"palm_trunk_{tag}", 0.22, h, (0, 0, h / 2), trunk, seg=6, r2=0.17).parent = piv
    for i in range(14):
        ang = 2 * math.pi * i / 14 + r.uniform(-0.2, 0.2)
        L = r.uniform(2.2, 3.2)
        droop = r.uniform(10, 55)
        fb = box(f"palm_frond_{tag}{i}", (L, 0.7, 0.05), (0, 0, 0), frond)
        fb.parent = piv
        rot = Matrix.Rotation(ang, 4, "Z") @ Matrix.Rotation(math.radians(droop), 4, "Y")
        fb.matrix_basis = Matrix.Translation((0, 0, h)) @ rot @ Matrix.Translation((L / 2, 0, 0))
    return piv


def small_boat(tag, loc, L=8.0, yaw=0.0, hull=(0.8, 0.8, 0.82), cabin=True, light_col=None, cabin_col=None, mast=0.0):
    """A small motor boat: a pointed hull, a cabin block, an optional masthead light."""
    hm = mat(f"boat_hull_{tag[:2]}", hull, rough=0.5)
    B = L * 0.34
    vs = [(-L / 2, -B / 2, 0.9), (-L / 2, B / 2, 0.9), (L * 0.2, B / 2, 1.0), (L / 2, 0, 1.2), (L * 0.2, -B / 2, 1.0),
          (-L / 2, -B * 0.35, -0.2), (-L / 2, B * 0.35, -0.2), (L * 0.2, B * 0.3, -0.25), (L * 0.45, 0, 0.2),
          (L * 0.2, -B * 0.3, -0.25)]
    fs = [(0, 1, 2, 3, 4), (5, 9, 8, 7, 6), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)]
    ob = mesh_from(f"boat_{tag}", vs, fs, hm)
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(yaw))
    if cabin:
        cm_ = mat("boat_cabin", (0.85, 0.85, 0.85)) if cabin_col is None else mat(f"boat_cabin_{tag[:2]}", cabin_col)
        cb = box(f"boat_cabin_{tag}", (L * 0.35, B * 0.7, 1.2), (-L * 0.08, 0, 1.6), cm_)
        cb.parent = ob
    if mast:
        mm_ = cm_ if cabin else hm
        mt = cyl(f"boat_mast_{tag}", 0.08, mast, (-L * 0.05, 0, 2.2 + mast / 2), mm_, seg=4)
        mt.parent = ob
    if light_col:
        lb = ball(f"boat_light_{tag}", 0.12, (-L * 0.1, 0, 3.0), emit_mat(f"boat_l_{tag[:2]}", light_col, 6.0))
        lb.parent = ob
    return ob


# ================================================================================================ LIFTOFF
def plume_mat(name, color=(0.92, 0.92, 0.94), density=0.5, scale=0.035, rise=0.0, kind="trail", H=None, tip_r=3.0,
              grow=0.9, half_w=30.0, glow=(1.0, 0.55, 0.2), glow_strength=0.0, keys=None, thr=0.36, gap=None):
    """Rocket exhaust volumes, noise in world space (so keyed scaling never stretches it).
    kind "trail": a column on a box spanning object z -1..1 whose top follows the rocket; radius (metres) grows with the
    distance below the rocket: tip_r + grow * d^0.8 (H = [[frame, height]] keys of the column, half_w its half-width).
    kind "blob": an ellipsoid (the ground cloud) - density falls to the box's skin."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    so = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], so.inputs[0])
    x, y, z = so.outputs["X"], so.outputs["Y"], so.outputs["Z"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    t = time_node(nt, rise)
    sw = nt.nodes.new("ShaderNodeVectorMath")
    sw.operation = "SCALE"
    nt.links.new(geo.outputs["Position"], sw.inputs[0])
    sw.inputs["Scale"].default_value = scale
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 4.0
    nz.inputs["Roughness"].default_value = 0.62
    nt.links.new(sw.outputs[0], nz.inputs["Vector"])
    nt.links.new(t, nz.inputs["W"])
    rxy = math_node(nt, "SQRT", math_node(nt, "ADD", math_node(nt, "MULTIPLY", x, x), math_node(nt, "MULTIPLY", y, y)))
    if kind == "trail":
        hv = nt.nodes.new("ShaderNodeValue")
        for f, hh in (H or [[0, 10.0]]):
            hv.outputs[0].default_value = hh
            hv.outputs[0].keyframe_insert("default_value", frame=f)
        h01 = math_node(nt, "MULTIPLY", math_node(nt, "ADD", z, 1.0), 0.5)
        dist = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", 1.0, h01), hv.outputs[0])
        rad = math_node(nt, "MULTIPLY_ADD", math_node(nt, "POWER", math_node(nt, "MAXIMUM", dist, 0.0), 0.8), grow, tip_r)
        edge = math_node(nt, "SUBTRACT", 1.0, math_node(nt, "DIVIDE", math_node(nt, "MULTIPLY", rxy, half_w), rad))
        if gap:
            gk = math_node(nt, "DIVIDE", math_node(nt, "SUBTRACT", dist, gap[0]), gap[1] - gap[0])
            gk = math_node(nt, "MINIMUM", math_node(nt, "MAXIMUM", gk, 0.0), 1.0)
            edge = math_node(nt, "MULTIPLY", edge, math_node(nt, "MULTIPLY", gk, gk))
    else:
        rr = math_node(nt, "SQRT", math_node(nt, "ADD", math_node(nt, "MULTIPLY", rxy, rxy), math_node(nt, "MULTIPLY", z, z)))
        edge = math_node(nt, "SUBTRACT", 1.0, rr)
    edge = math_node(nt, "MINIMUM", math_node(nt, "MAXIMUM", math_node(nt, "MULTIPLY", edge, 3.0), 0.0), 1.0)
    dn = math_node(nt, "MULTIPLY", math_node(nt, "MAXIMUM", math_node(nt, "SUBTRACT", nz.outputs["Fac"], thr), 0.0), edge)
    dv = nt.nodes.new("ShaderNodeValue")
    dv.outputs[0].default_value = density
    if keys and keys.get("density"):
        for f, k in keys["density"]:
            dv.outputs[0].default_value = density * k
            dv.outputs[0].keyframe_insert("default_value", frame=f)
    dn = math_node(nt, "MULTIPLY", dn, dv.outputs[0])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*color, 1)
    pv.inputs["Anisotropy"].default_value = 0.35
    nt.links.new(dn, pv.inputs["Density"])
    if glow_strength and kind == "trail":
        g = math_node(nt, "POWER", math_node(nt, "MAXIMUM", math_node(nt, "SUBTRACT", h01, 0.0), 0.0), 40.0)
        pv.inputs["Emission Color"].default_value = (*glow, 1)
        nt.links.new(math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", g, dn), glow_strength), pv.inputs["Emission Strength"])
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    return m


def set_liftoff(o):
    """30 May 2020, Florida, 3:22 PM: a crowd on a riverbank watches the first crewed commercial launch. Far across the
    water a white cloud billows round the pad, the rocket climbs out of it on a dazzling flame, trailing a white column;
    the camcorder zooms in and follows it up past the clouds."""
    frames = _frames()
    sky_world(o.get("sky_stops", [(0.0, (0.82, 0.85, 0.88)), (0.05, (0.62, 0.72, 0.86)), (0.3, (0.38, 0.56, 0.85)),
                                  (1.0, (0.24, 0.42, 0.78))]),
              light=(0.62, 0.68, 0.8), light_strength=o.get("amb", 0.8))
    sun(160.0, 55.0, (1.0, 0.96, 0.9), o.get("sun", 3.2), angle=1.5)
    haze_box("lo_haze", (6000.0, 6000.0, 1200.0), (0, 2000.0, 900.0), o.get("haze", 0.00007), (0.8, 0.84, 0.9))
    volume_range(6000.0, 1.0, "4", 64)
    glare("Bloom", threshold=1.0, strength=o.get("glare_s", 0.55), size=0.65)
    # river, near bank, seawall
    water = mat("lo_water", (0.07, 0.11, 0.14), rough=0.12, spec=0.8)
    slab("lo_water", -6000, 6000, 1.8, 6000, -2.0, -0.4, water)
    slab("lo_bank", -400, 400, -200, 1.5, -1.0, 0.0, mat("lo_grass", (0.24, 0.3, 0.12), tex="sand.png", tile=3.0, rough=0.95))
    cw = mat("lo_wall", (0.58, 0.56, 0.52), tex="concrete.png", tile=2.0)
    slab("lo_seawall", -400, 400, 1.4, 2.0, -1.4, 0.65, cw)
    for k, (px, py, ph) in enumerate(o.get("palms", [(-17.0, -9.0, 8.5), (14.0, -1.0, 9.5), (27.0, -10.0, 7.5),
                                                      (-34.0, -3.0, 10.0)])):
        palm(f"lo{k}", (px, py, 0), ph, seed=k)
    # far shore: scrub, a tree line, the pad
    slab("lo_far", -6000, 6000, 1500, 9000, -1.0, 0.5, mat("lo_scrub", (0.22, 0.25, 0.14), rough=0.95))
    ridge("lo_trees", 1520, -3000, 3000, (5.0, 16.0), mat("lo_treeline", (0.07, 0.1, 0.05), rough=0.95), seed=3,
          step=12.0, depth=40.0, rough=1.5)
    px_, py_ = o.get("pad", (-150.0, 1700.0))
    grey = mat("lo_tower", (0.25, 0.26, 0.28), rough=0.6, metal=0.4)
    slab("lo_pad", px_ - 60, px_ + 60, py_ - 50, py_ + 50, 0.0, 8.0, mat("lo_padc", (0.6, 0.6, 0.58)))
    box("lo_tower", (10.0, 10.0, 105.0), (px_ - 14.0, py_, 8.0 + 52.5), grey)
    for k in range(5):
        box(f"lo_arm{k}", (9.0, 2.0, 1.5), (px_ - 7.0, py_, 30.0 + k * 16.0), grey)
    for k, (dx, dy) in enumerate(((-90, -70), (80, 60))):
        cyl(f"lo_mast{k}", 1.0, 150.0, (px_ + dx, py_ + dy, 75.0), grey, seg=5)
    for k in range(5):
        r = random.Random(60 + k)
        small_boat(f"lo{k}", (r.uniform(-500, 300), r.uniform(120, 900), -0.6), L=r.uniform(7, 14), yaw=r.uniform(0, 360))
    # clouds behind
    for k, (cx_, cy_, cz_, w_) in enumerate(o.get("clouds", [(-900, 4200, 700, 1500), (600, 5200, 1100, 1900),
                                                             (-2600, 5000, 900, 1700), (1900, 4600, 600, 1300),
                                                             (-300, 6000, 1500, 2200)])):
        billboard(f"lo_cloud{k}", w_, w_ * 0.5, (cx_, cy_, cz_), puff_mat(f"lo_cloud{k}", seed=k * 3.7, strength=1.05))
    # the rocket: climbs from liftoff on an accelerating curve
    L0 = o.get("lift", 24)
    acc = o.get("acc", 26.0)
    body = mat("lo_white", (0.9, 0.9, 0.9), rough=0.4)
    dark = mat("lo_black", (0.04, 0.04, 0.045), rough=0.5)
    rk = bpy.data.objects.new("lo_rocket", None)
    _TL.col().objects.link(rk)
    parts = [cyl("lo_body", 2.6, 58.0, (0, 0, 29.0), body, seg=10), cyl("lo_band", 2.65, 4.0, (0, 0, 46.0), dark, seg=10),
             cyl("lo_upper", 2.6, 9.0, (0, 0, 62.5), body, seg=10), cyl("lo_nose", 2.6, 7.0, (0, 0, 70.5), body, seg=10, r2=0.4)]
    for p in parts:
        p.parent = rk
    alt = []
    for f in range(0, frames + 3):
        t = max(0.0, (f - L0) / 30.0)
        z = 8.0 + 0.5 * acc * t * t
        drift = 0.04 * (z - 8.0)
        alt.append(z)
        rk.location = (px_ + 6.0 - drift * 0.4, py_ + drift, z)
        rk.rotation_euler = (math.radians(-min(6.0, (z - 8.0) * 0.02)), 0, 0)
        rk.keyframe_insert("location", frame=f)
        rk.keyframe_insert("rotation_euler", frame=f)
    # flame (an upside-down flame billboard under the engines), dazzling nozzle glow, light
    fcol = o.get("flame_cols", [(1.0, 0.85, 0.55), (1.0, 0.55, 0.15), (0.9, 0.3, 0.05), (1.0, 0.97, 0.9)])
    fm = flame_mat("lo_flame", strength=o.get("flame_s", 5.0), speed=3.0, scale=2.0, hot=tuple(fcol[0]),
                   mid=tuple(fcol[1]), cool=tuple(fcol[2]), core=tuple(fcol[3]))
    fl = billboard("lo_flame", 16.0, o.get("flame_len", 80.0), (0, 0, 0), fm)
    fl.parent = rk
    fl.scale = (1.0, 1.0, -1.0)
    if o.get("flame_w"):
        fl.scale = (o["flame_w"] / 16.0, 1.0, -1.0)
    flicker_scale(fl, 0.12, seed=4, hz=14.0, keys=[[0, 0.35], [L0 - 12, 0.45], [L0, 1.0]])
    nz_ = ball("lo_nozzle", 6.0, (0, 0, -2.0), emit_mat("lo_nozzle", (1.0, 0.85, 0.6), o.get("nozzle_s", 12.0)), subdiv=2)
    nz_.parent = rk
    no_shadow(nz_)
    if o.get("core"):
        # the white-hot core of the exhaust: a short dazzling spindle under the engines, inside the orange flame
        cr, cl, cs_ = o["core"]
        nz_.scale = (cr / 6.0, cr / 6.0, cr / 6.0)
        co = ball("lo_core", 1.0, (0, 0, -cl * 0.5), emit_mat("lo_core", (1.0, 0.96, 0.86), cs_), subdiv=2)
        co.scale = (cr, cr, cl * 0.5)
        co.parent = rk
        no_shadow(co)
        flicker_scale(co, 0.1, seed=9, hz=17.0, keys=[[0, 0.25], [L0 - 12, 0.4], [L0, 1.0]])
    ll = light("lo_flame_l", "POINT", (0, 0, -15.0), (1.0, 0.7, 0.4), o.get("flame_e", 5.0e5), size=8.0)
    ll.parent = rk
    # exhaust column (top glued to the rocket) and the ground cloud
    tm = plume_mat("lo_trail", density=o.get("trail_d", 0.35), scale=0.06, rise=0.01, kind="trail",
                   H=[[f, max(1.0, alt[f] - 8.0)] for f in range(0, frames + 3)], tip_r=3.5, grow=1.1, half_w=60.0,
                   glow_strength=o.get("trail_glow", 30.0), gap=o.get("trail_gap"))
    tr = box("lo_trail", (2.0, 2.0, 2.0), (0, 0, 0), tm)
    no_shadow(tr)
    for f in range(0, frames + 3):
        hh = max(1.0, alt[f] - 8.0)
        tr.location = (px_ + 6.0, py_, 8.0 + hh / 2)
        tr.scale = (60.0, 60.0, hh / 2)
        tr.keyframe_insert("location", frame=f)
        tr.keyframe_insert("scale", frame=f)
    gm = plume_mat("lo_ground", density=o.get("cloud_d", 0.25), scale=0.022, rise=0.012, kind="blob", thr=0.42,
                   keys={"density": [[0, 0.5], [L0, 1.0]]})
    gc = box("lo_ground", (2.0, 2.0, 2.0), (px_ + 30.0, py_, 20.0), gm)
    no_shadow(gc)
    for f in range(0, frames + 3, 3):
        k = min(1.0, (f + 30) / (frames + 30))
        gc.scale = (60.0 + 260.0 * k, 50.0 + 120.0 * k, 25.0 + 45.0 * k)
        gc.location = (px_ + 30.0 + 120 * k, py_ - 20.0 * k, 10.0 + 35.0 * k)
        gc.keyframe_insert("scale", frame=f)
        gc.keyframe_insert("location", frame=f)
    # the crowd along the wall, facing the river (rigged people, cloned in post): spots, some sitting on the seawall
    ppl = scatter_people(o.get("n_crowd", 90), (-34, 34), (-5.5, 1.1), z=0.0, yaw=180, yaw_j=20, seed=17, min_d=0.7)
    spots = []
    for i, p in enumerate(ppl):
        x, y = p["pos"][0], p["pos"][1]
        if -1.8 < x < 2.6 and y < -2.4:
            continue
        if random.Random(900 + i).random() < 0.18 and y > 0.4:
            # sitting on the wall top (0.65 m), legs over the river side: a seated person's feet are 0.43 m ahead
            spots.append({"pos": (x, 2.13, 0.13), "yaw": 180.0 + random.Random(i).uniform(-8, 8), "kind": "sit"})
        else:
            spots.append({"pos": (x, y), "yaw": p["yaw"], "kind": "stand"})
    o["_spots"] = spots
    o["_alt"] = alt

    def post(spec, bp, mats, mouth, frames_, cam):
        open_camera(cam, 9000.0, 0.1)
        face_camera(cam)
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)])
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if i in o.get("phones", []):
                phone_in_hand(arm, f"p{i}", screen_col=(0.8, 0.85, 0.95), strength=1.5, f=o.get("phone_f", 40))
        lf = L0
        G = {
            "film": [{"kind": "film", "lift_keys": [[1, 0.0], [lf + 15, 0.02], [lf + 80, 0.12]], "keys": [[1, 1.0]]}],
            "film2": [{"kind": "film", "hand": "both", "seed": 2, "lift_keys": [[1, 0.0], [lf + 20, 0.0], [lf + 90, 0.14]],
                       "keys": [[1, 0.0], [8, 0.0], [20, 1.0]]}],
            "point": [{"kind": "point", "dir_keys": [[1, (0.15, 1.0, 0.2)], [lf + 40, (0.15, 1.0, 0.5)], [180, (0.1, 1.0, 0.9)]],
                       "keys": [[1, 0.0], [lf + 6, 0.0], [lf + 14, 1.0], [lf + 70, 1.0], [lf + 80, 0.0]]},
                      {"kind": "up", "hz": 1.6, "keys": [[1, 0.0], [lf + 74, 0.0], [lf + 84, 1.0]]}],
            "shade": [{"kind": "shade", "keys": [[1, 1.0], [lf + 12, 1.0], [lf + 18, 0.0]]},
                      {"kind": "fist", "hz": 1.4, "keys": [[1, 0.0], [lf + 16, 0.0], [lf + 22, 1.0]]}],
            "cheer": [{"kind": "clap", "hz": 2.8, "keys": [[1, 0.0], [lf + 4, 0.0], [lf + 10, 1.0], [lf + 50, 1.0], [lf + 56, 0.0]]},
                      {"kind": "up", "hz": 2.0, "keys": [[1, 0.0], [lf + 52, 0.0], [lf + 60, 1.0]]}],
            "sitfilm": [{"kind": "film", "lift_keys": [[1, 0.0], [lf + 80, 0.1]], "keys": [[1, 0.0], [lf - 10, 0.0], [lf + 2, 1.0]]}],
            "sit": [],
        }
        P = {"film": [("phone", {"f": 60})], "film2": [("phone", {"f": 60, "landscape": True})],
             "sitfilm": [("phone", {"f": 80})]}
        rig_crowd(spec, frames_, o["_spots"], G, P, W={"film": 3, "film2": 2, "point": 1.5, "shade": 1.5, "cheer": 2},
                  seed=21, shift=(-10, 10))
    return {"floor": 0.0, "post": post}


# ================================================================================================ RED SKY
def car_block(tag, loc, yaw=0.0, col=(0.5, 0.5, 0.52), lights=True):
    """A parked car (body + cabin), headlights and tail lights on."""
    piv = bpy.data.objects.new(f"car_{tag}", None)
    _TL.col().objects.link(piv)
    piv.location = loc
    piv.rotation_euler = (0, 0, math.radians(yaw))
    cm = mat(f"car_{tag}", col, rough=0.35, metal=0.4)
    for nm, sz, lc in (("body", (4.4, 1.8, 0.75), (0, 0, 0.65)), ("cab", (2.3, 1.65, 0.6), (-0.3, 0, 1.3))):
        box(f"car_{nm}_{tag}", sz, lc, cm).parent = piv
    glass = mat("car_glass", (0.05, 0.06, 0.07), rough=0.1, spec=0.9)
    box(f"car_glass_{tag}", (2.32, 1.6, 0.45), (-0.3, 0, 1.32), glass).parent = piv
    if lights:
        hl = emit_mat("car_head", (1.0, 0.92, 0.75), 8.0)
        tl = emit_mat("car_tail", (1.0, 0.05, 0.03), 4.0)
        for sy in (-0.65, 0.65):
            box(f"car_hl_{tag}", (0.05, 0.3, 0.15), (2.22, sy, 0.75), hl).parent = piv
            box(f"car_tl_{tag}", (0.05, 0.3, 0.12), (-2.22, sy, 0.8), tl).parent = piv
    return piv


def camp_chair(tag, feet, yaw, col=(0.08, 0.16, 0.3)):
    """A folding camp chair (seat 0.45 m) for a seated person whose feet (root) are at `feet` and who faces `yaw` (a
    person faces -Y at yaw 0): the seat's centre is 0.34 m behind the feet."""
    cm_ = mat(f"camp_{tuple(col)}", col, rough=0.8)
    fr_ = mat("camp_frame", (0.25, 0.25, 0.27), rough=0.4, metal=0.6)
    fwd = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0.0))
    side = Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0.0))
    c = Vector((feet[0], feet[1], 0.0)) - fwd * 0.34
    rot_ = (0, 0, yaw)
    box(f"camp_seat_{tag}", (0.5, 0.44, 0.04), (c.x, c.y, 0.44), cm_, rot=rot_)
    bk = c - fwd * 0.24
    box(f"camp_back_{tag}", (0.5, 0.04, 0.42), (bk.x, bk.y, 0.68), cm_, rot=rot_)
    for sx in (-0.24, 0.24):
        for d_ in (0.2, -0.24):
            lp = c + side * sx + fwd * d_
            cyl(f"camp_leg_{tag}", 0.012, 0.46, (lp.x, lp.y, 0.22), fr_, seg=4)


def set_redsky(o):
    """31 December 2019, Mallacoota: Black Summer. Morning, but the sky is blood red and black with smoke; people
    shelter on the beach by the water in masks, cars with headlights on, boats standing off, embers blowing over, and
    across the inlet the hills glow with a line of fire under a towering plume."""
    frames = _frames()
    _scene().eevee.shadow_pool_size = "1024"      # sixty-odd people on the beach overflow the default shadow pool
    sky_world(o.get("sky_stops", [(0.0, (0.7, 0.13, 0.02)), (0.03, (0.5, 0.07, 0.012)), (0.14, (0.18, 0.025, 0.006)),
                                  (0.45, (0.05, 0.008, 0.003)), (1.0, (0.015, 0.004, 0.002))]), light=(0.55, 0.15, 0.05),
              light_strength=o.get("amb", 0.3),
              glow_dir=(0.25, 1.0, 0.06), glow_col=tuple(o.get("glow_col", (1.0, 0.28, 0.04))), glow_pow=5.0,
              glow_strength=o.get("glow", 0.45))
    rsun = sun(0.0, 6.0, tuple(o.get("sun_col", (1.0, 0.32, 0.08))), o.get("sun", 1.0), angle=4.0)
    rsun.data.specular_factor = o.get("sun_spec", 0.0)      # the smoke hides the disc: no glint on the water
    haze_box("rs_haze", (2500.0, 2500.0, 500.0), (0, 0, 350.0), o.get("fog", 0.0008), (0.55, 0.25, 0.14),
             emit=tuple(o.get("fog_emit", (0.4, 0.07, 0.015))), emit_strength=o.get("fog_e", 0.0004))
    volume_range(1800.0, 0.5, "4", 64)
    glare("Bloom", threshold=0.9, strength=o.get("bloom", 0.5), size=0.6)
    sand = mat("rs_sand", (0.62, 0.5, 0.38), tex="sand.png", tile=2.0, rough=0.95)
    slab("rs_beach", -300, 300, -60, 12.0, -0.5, 0.0, sand)
    we = o.get("water_emit")          # the red sky mirrored in the water (reflections only see the flat ambient)
    water = mat("rs_water", tuple(o.get("water_col", (0.02, 0.015, 0.012))), rough=o.get("water_rough", 0.1), spec=0.9,
                emit=tuple(we[0]) if we else None, emit_strength=we[1] if we else 0.0)
    slab("rs_water", -3000, 3000, 9.0, 3000, -1.0, -0.15, water)
    # jetty with boats
    wood = mat("rs_wood", (0.22, 0.16, 0.1), tex="planks.png", tile=2.0, rough=0.9)
    slab("rs_jetty", -26, -22, 6, 90, 0.4, 0.65, wood)
    for k in range(18):
        for sx in (-26, -22):
            cyl("rs_pile", 0.15, 2.4, (sx, 8 + k * 4.8, -0.3), wood, seg=5)
    for k, (bx, by, L, yaw, lc) in enumerate(o.get("boats", [(-30, 40, 8, 85, None), (-18, 70, 10, 95, (1, 1, 0.9)),
                                                            (25, 140, 12, 40, (1, 1, 0.9)), (-80, 220, 14, 10, (1, 1, 0.9)),
                                                            (90, 300, 16, 160, (1, 1, 0.9)), (-160, 420, 12, 70, None),
                                                            (200, 520, 18, 20, (1, 1, 0.9))])):
        small_boat(f"rs{k}", (bx, by, -0.55), L=L, yaw=yaw, hull=tuple(o.get("boat_hull", (0.75, 0.75, 0.75))), light_col=lc,
                   cabin_col=o.get("boat_cabin"), mast=o.get("boat_mast", 0.0) * (k % 2))
    # headland across the inlet, a line of fire along it, the plume behind
    _, top = ridge("rs_hills", 1100, -2500, 2500, (40.0, 140.0), mat("rs_hill", (0.03, 0.012, 0.008), rough=0.95), seed=9,
                   step=30.0, depth=80.0)
    fm = flame_mat("rs_fire", strength=o.get("fire_s", 1.8), speed=1.6)
    rng = random.Random(5)
    for k, (x, hh) in enumerate(top):
        if -1500 < x < 900 and rng.random() < 0.45:
            for j in range(rng.choice((1, 1, 2))):
                fb = billboard(f"rs_fire{k}_{j}", rng.uniform(18, 40), rng.uniform(12, 50),
                               (x + rng.uniform(-15, 15), 1100 + rng.uniform(-5, 20), hh - 8.0), fm)
                flicker_scale(fb, 0.25, seed=k * 3 + j)
    sm = smoke_mat("rs_plume", color=(0.12, 0.05, 0.03), density=o.get("plume_d", 0.05),
                   glow=tuple(o.get("plume_glow", (1.0, 0.3, 0.06))), glow_strength=o.get("plume_glow_s", 0.5), glow_low=0.2,
                   scale=1.4, rise=0.002, lean=(0.6, -0.2))
    smoke_plume("rs_plume", (-400, 1500, 0), 1600.0, 1600.0, sm)
    # cars with headlights on, parked on the sand
    for k, (cx_, cy_, yaw, col) in enumerate(o.get("cars", [(-14, -14, 70, (0.6, 0.6, 0.62)), (-8.5, -18, 80, (0.2, 0.22, 0.3)),
                                                            (16, -16, 110, (0.75, 0.73, 0.7))])):
        car_block(f"rs{k}", (cx_, cy_, 0), yaw, col)
    # people sheltering on the beach (rigged, cloned in post): standing at the water's edge, some on folding camp chairs
    ppl = scatter_people(o.get("n_crowd", 60), (-30, 32), (-3.0, 8.0), z=0.0, yaw=180, yaw_j=40, seed=23, min_d=0.85)
    spots = []
    for i, p in enumerate(ppl):
        x, y = p["pos"][0], p["pos"][1]
        if -2.4 < x < 3.0 and y < 0.0:
            continue
        r = random.Random(400 + i)
        if r.random() < 0.22 and y > -1.0:
            yw = 180.0 + r.uniform(-25, 25)
            camp_chair(f"rs{i}", (x, y), yw)
            spots.append({"pos": (x, y, 0.0), "yaw": yw - 0.0, "kind": "sit"})
        else:
            spots.append({"pos": (x, y), "yaw": 180.0 + r.uniform(-40, 40), "kind": "stand"})
    o["_spots"] = spots

    def post(spec, bp, mats, mouth, frames_, cam):
        open_camera(cam, 6000.0, 0.1)
        face_camera(cam)
        cm = cam_mats(cam, frames_)
        embers_post("rs_embers", frames_, cm, ((-60, 60), (-10, 120), (0, 30)), n=o.get("n_embers", 260), rise=(-0.6, 0.6),
                    drift=(3.0, -6.0), turb=1.6, size=0.07, color=(1.0, 0.4, 0.08), strength=o.get("ember_s", 5.0), seed=31,
                    trail=2)
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)])
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if i in o.get("masks", []):
                HP.face_mask(arm, f"m{i}", col=(0.9, 0.9, 0.88))
            if i in o.get("phones", []):
                phone_in_hand(arm, f"p{i}", screen_col=(0.8, 0.85, 0.95), strength=1.5, f=o.get("phone_f", 40))
        cross = {"kind": "at", "bone": "Spine02", "off": (-0.12, 0.2, -0.1), "off_l": (0.13, 0.17, -0.14), "hand": "both",
                 "wob": 0.006}
        G = {
            "watch": [],
            "cross": [dict(cross, keys=[[1, 1.0]])],
            "film": [{"kind": "film", "lift": 0.04, "keys": [[1, 1.0]]}],
            "point": [{"kind": "point", "dir": (0.4, 1.0, 0.35), "keys": [[1, 0.0], [40, 0.0], [52, 1.0], [100, 1.0], [112, 0.0]]}],
            "cover": [{"kind": "cover", "keys": [[1, 0.0], [20, 0.0], [32, 1.0], [80, 1.0], [95, 0.0]]}, dict(cross, keys=[[1, 0.0], [90, 0.0], [102, 1.0]])],
            "sit": [],
            "sitphone": [{"kind": "phone", "keys": [[1, 1.0]]}],
        }
        P = {n: [("mask", {"col": (0.92, 0.92, 0.9)})] for n in ("watch", "cross", "point", "cover", "sit")}
        P["film"] = [("phone", {"f": 40}), ("mask", {"col": (0.92, 0.92, 0.9)})]
        P["sitphone"] = [("phone", {"f": 40, "screen": (0.7, 0.8, 1.0), "strength": 2.0})]

        def outfit(rr, v):
            if rr.random() < 0.2:
                v = dict(v, top=rr.choice([(0.95, 0.4, 0.05), (0.95, 0.75, 0.05)]))     # life jackets / hi-vis
            return v
        for n, ro in roles_of(spec).items():
            if ro.startswith("sit:"):
                ex_ = spec["extras"][int(n[5:])]
                camp_chair(n, ex_["pos"], ex_["yaw"], col=(0.3, 0.08, 0.06))
        rig_crowd(spec, frames_, o["_spots"], G, P, W={"watch": 3, "cross": 2, "film": 2, "point": 1, "cover": 1},
                  seed=24, outfit_fn=outfit, shift=(-20, 20))
    return {"floor": 0.0, "post": post}


# ================================================================================================ ECLIPSE (Spain, sunset)
def eclipse_sky(cam_pos, el, az_off, D, R_sun, tot, f0, f_end, o, prefix="ec", moon_from=(-0.42, 0.12), glare_keys=None,
                glare_size=40.0, glare_s=6.0, glare_hole=0.0):
    """Sun, moon and corona cards out at distance D in direction (az_off, el) from cam_pos. The moon slides over the
    sun and covers it at frame tot (totality); a diamond-ring flash just before; corona and pink prominences after.
    Returns the sun centre."""
    a, e = math.radians(az_off), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    c = Vector(cam_pos) + d * D
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d).normalized()
    sun_m = emit_mat(f"{prefix}_sun", (1.0, 0.92, 0.78), o.get("sun_s", 25.0))
    sd = disk(f"{prefix}_sun", R_sun, tuple(c), sun_m, seg=40)
    moon = disk(f"{prefix}_moon", R_sun * 1.04, tuple(c - d * (D * 0.01)), mat(f"{prefix}_moonm", (0.0, 0.0, 0.0), rough=1.0,
                                                                                spec=0.0), seg=40)
    cor = disk(f"{prefix}_corona", R_sun * 5.0, tuple(c + d * (D * 0.002)), _corona_mat(f"{prefix}_corona", o), seg=40)
    cards = [sd, moon, cor]
    if glare_keys:
        # the blinding halo a camcorder sees round a bright sun (keyed off as the light goes)
        gm, nt, out = node_mat(f"{prefix}_glare", "BLENDED")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sp = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sp.inputs[0])
        du = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", sp.outputs["X"], 0.5), 2.0)
        dv = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", sp.outputs["Y"], 0.5), 2.0)
        rr = math_node(nt, "SQRT", math_node(nt, "ADD", math_node(nt, "MULTIPLY", du, du), math_node(nt, "MULTIPLY", dv, dv)))
        fall = math_node(nt, "POWER", math_node(nt, "MAXIMUM", math_node(nt, "SUBTRACT", 1.0, rr), 0.0), 3.0)
        if glare_hole > 0:
            # a hollow halo: clear over the disc itself so the crescent and the moon stay visible
            hm = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", rr, glare_hole), 1.0 / (glare_hole * 0.8))
            fall = math_node(nt, "MULTIPLY", fall, math_node(nt, "MINIMUM", math_node(nt, "MAXIMUM", hm, 0.0), 1.0))
        kv = nt.nodes.new("ShaderNodeValue")
        for f, v in glare_keys:
            kv.outputs[0].default_value = v
            kv.outputs[0].keyframe_insert("default_value", frame=f)
        fk = math_node(nt, "MULTIPLY", fall, kv.outputs[0])
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (1.0, 0.93, 0.8, 1.0)
        nt.links.new(math_node(nt, "MULTIPLY", fk, glare_s), em.inputs["Strength"])
        trn = nt.nodes.new("ShaderNodeBsdfTransparent")
        mxs = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", fk, 1.5), 1.0), mxs.inputs[0])
        nt.links.new(trn.outputs[0], mxs.inputs[1])
        nt.links.new(em.outputs[0], mxs.inputs[2])
        nt.links.new(mxs.outputs[0], out.inputs["Surface"])
        cards.append(disk(f"{prefix}_glare", R_sun * glare_size, tuple(c - d * (D * 0.014)), gm, seg=40))
    for ob in cards:
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = (-d).to_track_quat("-Y", "Z")
    # the moon's path (in units of the sun radius, across the face)
    mx0, my0 = moon_from
    for f in range(f0, f_end + 2):
        u = (f - tot) / float(tot - f0)
        k = min(0.0, u)          # reaches the centre at totality, then nearly stops (a few seconds of a long totality)
        k = k if u < 0 else u * 0.02
        off = side * (mx0 * -k * R_sun * 1.0) + up * (my0 * -k * R_sun)
        moon.location = tuple(c - d * (D * 0.01) + off * 0.99)
        moon.keyframe_insert("location", frame=f)
    # corona strength
    cm = cor.active_material
    cv = cm.node_tree.nodes.get("corona_k")
    for f, v in ((0, 0.0), (tot - 3, 0.0), (tot + 2, 1.0), (f_end + 2, 1.0)):
        cv.outputs[0].default_value = v
        cv.outputs[0].keyframe_insert("default_value", frame=f)
    # diamond ring: a dazzling bead on the last sliver of limb
    bead_dir = (side * mx0 + up * my0).normalized()
    bead = ball(f"{prefix}_bead", R_sun * 0.22, tuple(c - d * (D * 0.012) - bead_dir * R_sun * 0.98),
                emit_mat(f"{prefix}_bead", (1.0, 0.95, 0.85), o.get("bead_s", 40.0)), subdiv=2)
    no_shadow(bead)
    for f, v in ((0, 0.001), (tot - 6, 0.001), (tot - 3, 1.0), (tot - 1, 0.8), (tot + 1, 0.001)):
        bead.scale = (v, v, v)
        bead.keyframe_insert("scale", frame=f)
    # prominences: a few pink flecks on the rim
    pm = emit_mat(f"{prefix}_prom", (1.0, 0.25, 0.35), 3.0)
    for k, ang in enumerate((0.6, 2.1, 3.9, 5.2)):
        pp = ball(f"{prefix}_prom{k}", R_sun * 0.07, tuple(c - d * (D * 0.011) + (side * math.cos(ang) + up * math.sin(ang))
                                                        * R_sun * 1.05), pm, subdiv=1)
        hide_keys(pp, [(0, 0), (tot, 1)])
    return c, d


def _corona_mat(name, o):
    m, nt, out = node_mat(name, "BLENDED")
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = _TL.image("hi_corona.png", closest=False)
    tn.interpolation = "Linear"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tn.inputs[0])
    kv = nt.nodes.new("ShaderNodeValue")
    kv.name = "corona_k"
    kv.outputs[0].default_value = 0.0
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tn.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = o.get("corona_s", 2.5)
    a = math_node(nt, "MULTIPLY", tn.outputs["Alpha"], kv.outputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(a, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def house(tag, loc, w, d, h, yaw, wall, roof, win=None, roof_h=None):
    """A Mediterranean house: a whitewashed box under a low terracotta hip roof, a few dark window holes."""
    piv = bpy.data.objects.new(f"house_{tag}", None)
    _TL.col().objects.link(piv)
    piv.location = loc
    piv.rotation_euler = (0, 0, math.radians(yaw))
    box(f"house_w_{tag}", (w, d, h), (0, 0, h / 2), wall).parent = piv
    rh = roof_h or min(w, d) * 0.28
    vs = [(-w / 2 - 0.3, -d / 2 - 0.3, h), (w / 2 + 0.3, -d / 2 - 0.3, h), (w / 2 + 0.3, d / 2 + 0.3, h),
          (-w / 2 - 0.3, d / 2 + 0.3, h), (-w * 0.2, 0, h + rh), (w * 0.2, 0, h + rh)]
    fs = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)]
    mesh_from(f"house_r_{tag}", vs, fs, roof).parent = piv
    if win:
        for i in range(max(1, int(w / 3))):
            for j in range(max(1, int(h / 3))):
                box(f"house_win_{tag}{i}{j}", (0.9, 0.1, 1.1), (-w / 2 + 1.5 + i * 3.0, -d / 2 - 0.02, 1.6 + j * 3.0),
                    win).parent = piv
    return piv


def set_eclipse(o):
    """12 August 2026, a hill town in Spain, about 8:28 PM: a crowd on a terrace above the roofs watches the low sun in
    eclipse glasses; the last sliver goes, a diamond ring flashes, the sun turns black in a silver corona, the sky
    darkens to a 360-degree sunset and the street lamps come on in the town below."""
    frames = _frames()
    tot = o.get("tot", 72)
    D = 6000.0
    el = o.get("sun_el", 10.0)
    cam_pos = Vector(o.get("cam_pos", (0.3, -3.0, 31.7)))
    sk = {"sky": [[0, 0.5], [tot - 30, 0.42], [tot - 4, 0.32], [tot + 2, 0.22], [frames + 2, 0.2]],
          "light": [[0, 1.0], [tot - 30, 0.6], [tot - 4, 0.3], [tot + 2, 0.12], [frames + 2, 0.1]],
          "glow": [[0, 0.6], [tot - 4, 0.35], [tot + 2, 0.06], [frames + 2, 0.05]],
          "stars": [[0, 0.0], [tot, 0.0], [tot + 25, 0.5], [frames + 2, 0.6]]}
    if o.get("twilight"):
        sk = {"sky": [[0, 1.0], [tot - 30, 0.8], [tot - 4, 0.4], [tot + 2, 0.05], [frames + 2, 0.04]],
              "sky2": [[0, 0.0], [tot - 30, 0.1], [tot - 4, 0.5], [tot + 2, 1.0], [frames + 2, 1.0]],
              "light": sk["light"], "glow": [[0, 1.0], [tot - 30, 0.75], [tot - 4, 0.35], [tot + 2, 0.04], [frames + 2, 0.03]],
              "stars": sk["stars"],
              "horizon": [[0, 0.25], [tot - 30, 0.3], [tot - 4, 0.6], [tot + 2, 1.0], [frames + 2, 1.0]]}
        sky_world(o.get("sky_stops", [(0.0, (1.0, 0.22, 0.03)), (0.04, (0.95, 0.3, 0.05)), (0.1, (0.75, 0.25, 0.06)),
                                      (0.17, (0.42, 0.13, 0.16)), (0.24, (0.2, 0.08, 0.26)), (0.35, (0.09, 0.06, 0.26)),
                                      (0.6, (0.04, 0.045, 0.2)), (1.0, (0.02, 0.03, 0.13))]),
                  stops2=o.get("sky_stops2", [(0.0, (0.14, 0.07, 0.13)), (0.1, (0.09, 0.06, 0.2)), (0.25, (0.055, 0.05, 0.2)),
                                              (1.0, (0.02, 0.025, 0.1))]),
                  light=(0.5, 0.42, 0.5), light_strength=o.get("amb", 0.7),
                  glow_dir=(0.0, math.cos(math.radians(el)), math.sin(math.radians(el))),
                  glow_col=tuple(o.get("glow_col", (1.0, 0.5, 0.12))), glow_pow=o.get("glow_pow", 300.0),
                  glow_strength=o.get("glow", 0.7), stars="hi_stars.png", stars_strength=1.0, keys=sk,
                  horizon=(tuple(o.get("hglow_col", (1.0, 0.25, 0.05))), o.get("hglow_w", 0.11), o.get("hglow", 0.85)))
    else:
        sky_world([(0.0, (1.0, 0.5, 0.2)), (0.05, (0.95, 0.55, 0.28)), (0.16, (0.62, 0.45, 0.42)), (0.4, (0.2, 0.27, 0.52)),
                   (1.0, (0.07, 0.13, 0.38))], light=(0.5, 0.45, 0.5), light_strength=o.get("amb", 0.7),
                  glow_dir=(0.0, math.cos(math.radians(el)), math.sin(math.radians(el))), glow_col=(1.0, 0.5, 0.18),
                  glow_pow=8.0, glow_strength=o.get("glow", 1.2), stars="hi_stars.png", stars_strength=1.0, keys=sk)
    sl = sun(0.0, el, (1.0, 0.62, 0.35), o.get("sun", 2.6), angle=0.6)
    for f, v in ((0, 1.0), (tot - 30, 0.55), (tot - 5, 0.2), (tot, 0.0), (frames + 2, 0.0)):
        sl.data.energy = o.get("sun", 2.6) * v * _TL.LIGHT_SCALE
        sl.data.keyframe_insert("energy", frame=f)
    glare("Bloom", threshold=0.9, strength=0.4, size=0.6)
    volume_range(800.0, 1.0, "4", 48)
    c, d = eclipse_sky(cam_pos, el, 0.0, D, D * math.tan(math.radians(o.get("sun_deg", 0.267))), tot, 0, frames, o,
                       moon_from=tuple(o.get("moon_from", (-0.42, 0.12))),
                       glare_keys=[[0, 1.0], [tot - 25, 0.6], [tot - 6, 0.25], [tot - 1, 0.0]], glare_size=o.get("glare_size", 4.0),
                       glare_s=o.get("glare_s", 3.0), glare_hole=o.get("glare_hole", 0.0))
    # terrace, parapet
    stone = mat("ec_stone", (0.62, 0.55, 0.45), tex="concrete.png", tile=2.0)
    slab("ec_terrace", -20, 20, -14, 2.0, 29.0, 30.0, stone)
    slab("ec_parapet", -20, 20, 1.6, 2.0, 30.0, 31.0, stone)
    slab("ec_hill", -400, 400, -200, 8.0, -20, 29.0, mat("ec_hillm", (0.32, 0.26, 0.17), tex="sand.png", tile=4.0))
    # the town falling away below: houses on terraces, a church tower, street lamps
    wall = mat("ec_wall", (0.86, 0.8, 0.68), rough=0.9)
    wall2 = mat("ec_wall2", (0.8, 0.62, 0.42), rough=0.9)
    roof = mat("ec_roof", (0.55, 0.24, 0.12), rough=0.85)
    win = mat("ec_win", (0.03, 0.03, 0.03))
    rng = random.Random(12)
    slab("ec_ground", -900, 900, 8.0, 6000, -30, 0.0, mat("ec_fields", (0.36, 0.3, 0.18), tex="sand.png", tile=8.0))
    lamps = []
    for i in range(o.get("n_houses", 150)):
        y = rng.uniform(14, 420)
        x = rng.uniform(-260, 260) * (0.4 + y / 420)
        z = max(0.0, 26.0 - y * 0.075)
        house(f"ec{i}", (x, y, z - 2.0), rng.uniform(6, 13), rng.uniform(6, 10), rng.uniform(5, 10), rng.uniform(-15, 15),
              rng.choice((wall, wall, wall2)), roof, win if y < 160 else None)
        if rng.random() < 0.45:
            lamps.append((x + rng.uniform(-6, 6), y - 6.0, z + 4.5))
    tower = mat("ec_tower", (0.7, 0.6, 0.45), tex="concrete.png", tile=3.0)
    box("ec_church", (12, 26, 14), (40, 150, 22), tower)
    box("ec_belfry", (6, 6, 26), (40, 136, 28), tower)
    cyl("ec_spire", 4.0, 7.0, (40, 136, 44.5), roof, seg=4, r2=0.2)
    ridge("ec_ridge", 4800, -6000, 6000, (90.0, 260.0), mat("ec_ridgem", (0.12, 0.1, 0.12), rough=0.95), seed=21,
          step=60.0)
    ridge("ec_ridge2", 2200, -4000, 4000, (40.0, 110.0), mat("ec_ridgem2", (0.16, 0.13, 0.11), rough=0.95), seed=22,
          step=40.0)
    # sodium lamps that come on as it gets dark (staggered, flickering up)
    for k, (x, y, z) in enumerate(lamps):
        m_ = emit_mat(f"ec_lamp{k}", (1.0, 0.55, 0.15), 1.0)
        lb = ball(f"ec_lamp{k}", 0.35, (x, y, z), m_, subdiv=1)
        no_shadow(lb)
        es = emit_sock(m_)
        r = random.Random(700 + k)
        on = tot + int(r.uniform(4, 40))
        for f_, v_ in ((0, 0.0), (on - 1, 0.0), (on + 1, 2.0), (on + 3, 0.6), (on + 14, o.get("lamp_s", 7.0))):
            es.default_value = v_
            es.keyframe_insert("default_value", frame=f_)
        if k % 5 == 0:
            ll = light(f"ec_lampl{k}", "POINT", (x, y, z - 0.5), (1.0, 0.55, 0.18), 1.0, size=0.3)
            ll.data.energy = 0.0
            ll.data.keyframe_insert("energy", frame=on)
            ll.data.energy = o.get("lamp_e", 1500.0) * _TL.LIGHT_SCALE
            ll.data.keyframe_insert("energy", frame=on + 14)
    # the crowd on the terrace (rigged people, cloned in post), eclipse glasses on, looking at the sun; only where the
    # lens sees them once it pulls out (they are silhouettes against the afterglow)
    spots = []
    rs = random.Random(29)
    for row, y in enumerate((1.25, 0.45, -0.4, -1.3, -2.2)):
        half = 0.62 * (y + 3.0) + 1.2
        x = 0.3 - half + rs.uniform(0, 0.4)
        while x < 0.3 + half:
            yy = y + rs.uniform(-0.2, 0.2)
            if not (-2.6 < x < 3.2 and yy < -0.3):
                spots.append({"pos": (x, yy, 30.0), "yaw": 180.0 + rs.uniform(-12, 12), "kind": "stand"})
            x += rs.uniform(0.7, 1.0)
    o["_spots"] = spots

    def post(spec, bp, mats, mouth, frames_, cam):
        open_camera(cam, 9000.0, 0.1)
        face_camera(cam)
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)])
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if i in o.get("glasses", []):
                g = head_prop(arm, f"g{i}", "glasses", f=1)
                off = o.get("glasses_off", {}).get(str(i))
                if off:
                    hide_keys(g, [(0, 1), (off, 0)])
            if i in o.get("phones", []):
                phone_in_hand(arm, f"p{i}", screen_col=(0.8, 0.85, 0.95), strength=1.5, f=o.get("phone_f", 40))
        # the crowd: glasses off when the sun goes black, then arms up, clapping, filming the corona
        up = lambda k0, hz: {"kind": "up", "hz": hz, "keys": [[1, 0.0], [tot + k0, 0.0], [tot + k0 + 7, 1.0]]}
        G = {
            "watch": [up(8, 1.5)],
            "clap": [{"kind": "clap", "hz": 2.7, "keys": [[1, 0.0], [tot + 6, 0.0], [tot + 12, 1.0]]}],
            "film": [{"kind": "film", "lift_keys": [[1, 0.06], [180, 0.14]],
                      "keys": [[1, 0.0], [tot + 4, 0.0], [tot + 12, 1.0]]}],
            "point": [{"kind": "point", "dir_keys": [[1, (0.0, 1.0, 0.25)], [180, (0.05, 1.0, 0.3)]],
                       "keys": [[1, 0.0], [tot - 20, 0.0], [tot - 12, 1.0], [tot + 14, 1.0], [tot + 22, 0.0]]}, up(20, 1.8)],
        }
        P = {n: [("glasses", {"shown": [[0, 1], [tot + 3 + 3 * k, 0]]})] for k, n in enumerate(("watch", "clap", "film", "point"))}
        P["film"].append(("phone", {"f": 140}))
        rig_crowd(spec, frames_, o["_spots"], G, P, W={"watch": 3, "clap": 2, "film": 1.5, "point": 1.0}, seed=29,
                  shift=(-10, 10))
    return {"floor": 30.0, "post": post}


# ================================================================================================ LUXOR (midday eclipse)
def lathe(name, prof, loc, m, seg=32, lobes=0, lobe_amp=None, cap_top=False, th0=math.pi / 2):
    """A turned (revolved) mesh: prof = [(radius, z), ...] bottom to top. UVs: u = once round (seam at th0), v = 0..1
    up the profile. lobes/lobe_amp (one amplitude per profile row) scallop the outline (a papyrus bundle)."""
    zs = [z for _, z in prof]
    z0, z1 = zs[0], zs[-1]
    verts, uvs, faces = [], [], []
    for i, (r, z) in enumerate(prof):
        a = (lobe_amp[i] if lobe_amp else 0.0) if lobes else 0.0
        for j in range(seg + 1):
            th = th0 + 2 * math.pi * j / seg
            rr = r * (1.0 + a * math.cos(lobes * th)) if lobes else r
            verts.append((rr * math.cos(th), rr * math.sin(th), z))
            uvs.append((j / seg, (z - z0) / max(1e-6, z1 - z0)))
    n = seg + 1
    for i in range(len(prof) - 1):
        for j in range(seg):
            a_, b_ = i * n + j, i * n + j + 1
            faces.append((a_, b_, b_ + n, a_ + n))
    if cap_top:
        c = len(verts)
        verts.append((0.0, 0.0, z1))
        uvs.append((0.5, 1.0))
        top = (len(prof) - 1) * n
        for j in range(seg):
            faces.append((top + j, top + j + 1, c))
    ob = mesh_from(name, verts, faces, m, smooth=True, loc=loc)
    uvl = ob.data.uv_layers.new(name="UVMap")
    for poly in ob.data.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[ob.data.loops[li].vertex_index]
    return ob


def stone_mat(name, tex, su=1.0, sv=1.0, ou=0.0, ov=0.0, tint=(1.0, 1.0, 1.0), rough=0.88, bump=0.3, extend=False):
    """Carved sandstone: an image mapped with its own u/v scale and offset (metre UVs or lathe UVs), a light bump from
    the image so incised lines catch the sun."""
    m, nt, out = node_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (su, sv, 1.0)
    mp.inputs["Location"].default_value = (ou, ov, 0.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = _TL.image(tex, closest=False)
    tn.interpolation = "Linear"
    tn.extension = "EXTEND" if extend else "REPEAT"
    nt.links.new(mp.outputs[0], tn.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    nt.links.new(tn.outputs["Color"], mx.inputs[6])
    mx.inputs[7].default_value = (*tint, 1.0)
    nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
    if bump > 0:
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(tn.outputs["Color"], bw.inputs[0])
        bp_ = nt.nodes.new("ShaderNodeBump")
        bp_.inputs["Strength"].default_value = bump
        bp_.inputs["Distance"].default_value = 0.04
        nt.links.new(bw.outputs[0], bp_.inputs["Height"])
        nt.links.new(bp_.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


def papyrus_column(tag, x, y, r, h, shaft_m, cap_m, plain_m, z0=0.0, seg=32, plinth_m=None):
    """A temple column: round plinth, a round shaft (slight swell at the foot, gentle taper, binding bands at the
    neck), an open-papyrus bell capital with a scalloped bundle rim, and a square abacus block on top."""
    cyl(f"col_base_{tag}", r * 1.32, 0.6, (x, y, z0 + 0.3), plinth_m or plain_m, seg=seg)
    prof = [(0.92 * r, 0.6), (1.0 * r, 1.0), (1.045 * r, 1.6), (1.03 * r, 2.3), (1.0 * r, 3.2)]
    for zz in (5.0, 7.0, 9.0, 11.0, 13.4):
        prof.append((r * (1.0 - 0.07 * (zz - 3.2) / (h - 3.2)), zz))
    rb = r * 0.935
    for k in range(5):                      # binding bands
        zb = 13.6 + k * 0.24
        prof += [(rb, zb), (rb * 1.035, zb + 0.03), (rb * 1.035, zb + 0.15), (rb, zb + 0.18)]
    prof.append((r * 0.93, h))
    lathe(f"col_{tag}", [(rr, zz) for rr, zz in prof], (x, y, z0), shaft_m, seg=seg)
    # the bell: flares from the neck to a wide rim, then a rounded lip turning in to the top
    ch = 3.4
    bell = [(0.93, 0.0), (0.98, 0.25), (1.08, 0.7), (1.25, 1.3), (1.45, 1.9), (1.62, 2.5), (1.73, 3.0), (1.76, 3.2),
            (1.7, 3.35), (1.45, 3.4), (1.1, 3.4)]
    amp = [0.0, 0.0, 0.01, 0.025, 0.04, 0.05, 0.055, 0.055, 0.05, 0.03, 0.0]
    lathe(f"col_cap_{tag}", [(k * r, z0 + h + zz) for k, zz in bell], (x, y, 0.0), cap_m, seg=seg * 2, lobes=8,
          lobe_amp=amp, cap_top=True)
    ab = 1.3
    box(f"col_abacus_{tag}", (r * 2.5, r * 2.5, ab), (x, y, z0 + h + ch + ab / 2), plain_m)
    return z0 + h + ch + ab


def set_luxor(o):
    """2 August 2027, Luxor, about 1 PM: crowds among the giant papyrus columns of the temple in the midday glare and
    heat haze, eclipse glasses up at an overhead sun - then the camera is paused and restarted in totality: the sky
    gone dark blue-black with stars, a ring of sunset all round the horizon, the black sun in its corona straight
    overhead between the architraves, people cheering in the gloom."""
    frames = _frames()
    cut = o.get("cut", 84)
    sk = {"sky": [[0, 1.0], [cut - 1, 1.0], [cut, 0.07], [frames + 2, 0.06]],
          "light": [[0, 1.0], [cut - 1, 1.0], [cut, 0.08], [frames + 2, 0.08]],
          "stars": [[0, 0.0], [cut - 1, 0.0], [cut, 0.9], [frames + 2, 1.0]],
          "glow": [[0, 0.0], [cut - 1, 0.0], [cut, 1.0], [frames + 2, 1.0]]}
    sky_world([(0.0, (0.9, 0.86, 0.78)), (0.04, (0.62, 0.72, 0.86)), (0.25, (0.3, 0.48, 0.82)), (1.0, (0.12, 0.28, 0.7))],
              light=(0.6, 0.62, 0.7), light_strength=o.get("amb", 0.9), stars="hi_stars_milky.png", stars_strength=1.0,
              keys=sk)
    el = o.get("sun_el", 79.0)
    sl = sun(0.0, el, (1.0, 0.96, 0.88), o.get("sun", 4.5), angle=0.8)
    for f, v in ((0, 1.0), (cut - 1, 1.0), (cut, 0.0), (frames + 2, 0.0)):
        sl.data.energy = o.get("sun", 4.5) * v * _TL.LIGHT_SCALE
        sl.data.keyframe_insert("energy", frame=f)
    # bounce from the sunlit paving and the far walls: a soft low fill so the round columns shade round
    fl = sun(o.get("fill_az", 250.0), o.get("fill_el", 12.0), (1.0, 0.86, 0.66), o.get("fill", 0.9), angle=20.0,
             shadow=False, name="lx_fill")
    for f, v in ((0, 1.0), (cut - 1, 1.0), (cut, 0.0), (frames + 2, 0.0)):
        fl.data.energy = o.get("fill", 0.9) * v * _TL.LIGHT_SCALE
        fl.data.keyframe_insert("energy", frame=f)
    glare("Bloom", threshold=0.95, strength=0.6, size=0.7)
    volume_range(300.0, 0.5, "4", 32)
    shaft = stone_mat("lx_shaft", "hi_col_band.png", tint=o.get("stone_tint", (0.95, 0.9, 0.84)), bump=0.35)
    capm = stone_mat("lx_capital", "hi_cap_papyrus.png", tint=o.get("stone_tint", (0.95, 0.9, 0.84)), bump=0.3)
    slab("lx_ground", -200, 200, -100, 300, -0.5, 0.0, mat("lx_sand", (0.78, 0.66, 0.5), tex="sand.png", tile=2.5))
    slab("lx_pave", -22, 22, -20, 120, 0.0, 0.08, mat("lx_pave", (0.7, 0.6, 0.47), tex="concrete.png", tile=2.0))
    rows = o.get("rows", [-22.0, -8.0, 8.0, 22.0])
    col_h, col_r = 15.0, 1.9
    top = col_h + 3.4 + 1.3
    ah = 2.4                                            # architrave height
    tint = o.get("stone_tint", (0.95, 0.9, 0.84))
    plain = stone_mat("lx_plain", "hi_arch_band.png", su=1 / 8.0, sv=1 / 40.0, ov=0.03 - (top - 1.3) / 40.0, tint=tint,
                      bump=0.0)
    plinth = stone_mat("lx_plinth", "hi_arch_band.png", su=1 / 8.0, sv=1 / 40.0, ov=0.05, tint=tint, bump=0.0)
    arch = stone_mat("lx_arch", "hi_arch_band.png", su=1 / 10.0, sv=1 / ah, ou=-0.8, ov=-top / ah, tint=tint, bump=0.3)
    wallm = stone_mat("lx_wallm", "hi_arch_band.png", su=1 / 8.0, sv=1 / 2.0, tint=(0.9, 0.82, 0.72), bump=0.25)
    for i, x in enumerate(rows):
        for j in range(9):
            y = 8.0 + j * 10.0
            papyrus_column(f"{i}{j}", x, y, col_r, col_h, shaft, capm, plain, plinth_m=plinth)
        box(f"lx_arch{i}", (3.2, 92.0, ah), (x, 48.0, top + ah / 2), arch)
    for j in range(9):
        for (xa, xb) in ((rows[0], rows[1]), (rows[2], rows[3])):
            box(f"lx_beam{j}{xa}", (xb - xa - 3.2, 2.0, ah * 0.85), ((xa + xb) / 2, 8.0 + j * 10.0, top + ah * 0.85 / 2), arch)
    for sx in (-1, 1):
        slab(f"lx_wall{sx}", sx * 36 - 2, sx * 36 + 2, -20, 120, 0, 12, wallm)
    slab("lx_pylon", -40, 40, 120, 130, 0, 30, wallm)
    top = top + ah
    # the low ring of sunset all round the horizon in totality (camera rays only - cards far out)
    rm, nt, out = node_mat("lx_ring", "BLENDED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sp.inputs[0])
    fade = math_node(nt, "POWER", math_node(nt, "SUBTRACT", 1.0, sp.outputs["Y"]), 2.2)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.42, 0.12, 1.0)
    for f, v in ((0, 0.0), (cut - 1, 0.0), (cut, o.get("ring_s", 1.2)), (frames + 2, o.get("ring_s", 1.2))):
        em.inputs["Strength"].default_value = v
        em.inputs["Strength"].keyframe_insert("default_value", frame=f)
    trn = nt.nodes.new("ShaderNodeBsdfTransparent")
    mxs = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fade, mxs.inputs[0])
    nt.links.new(trn.outputs[0], mxs.inputs[1])
    nt.links.new(em.outputs[0], mxs.inputs[2])
    nt.links.new(mxs.outputs[0], out.inputs["Surface"])
    for k in range(12):
        ang = 2 * math.pi * k / 12
        q = quad(f"lx_ring{k}", 1000.0, 1100.0, (math.sin(ang) * 1800, math.cos(ang) * 1800, 500.0), rm, rot=(90, 0, 0))
        q.rotation_euler = (math.radians(90), 0, -ang)
        no_shadow(q)
    cam_pos = Vector(o.get("cam_pos", (1.0, 20.0, 1.7)))
    D = 5000.0
    c, d = eclipse_sky(cam_pos, el, 0.0, D, D * math.tan(math.radians(o.get("sun_deg", 0.29))), cut, 0, frames, o, prefix="lx",
                       moon_from=(-0.5, 0.25), glare_keys=[[0, 1.0], [cut - 1, 1.0], [cut, 0.0]], glare_size=40.0,
                       glare_s=o.get("glare_s", 8.0))
    # crowds among the columns (rigged people, cloned in post), glasses on, looking up; in totality arms up and
    # cheering. Only where the lens sees them (24 mm down the hall), thinner far off where they are specks
    ppl = scatter_people(o.get("n_crowd", 150), (-30, 30), (4.0, 75.0), z=0.08, yaw=180, yaw_j=180, seed=37, min_d=0.7)
    spots = []
    for i, p in enumerate(ppl):
        x, y = p["pos"][0], p["pos"][1]
        if any(abs(x - cx_) <= 2.6 for cx_ in rows) or (abs(x - cam_pos.x) < 2.5 and abs(y - cam_pos.y) < 3.0):
            continue
        if abs(x - cam_pos.x) > 0.8 * (y - cam_pos.y) + 1.5:
            continue
        if y > 40 and random.Random(800 + i).random() < 0.4:
            continue
        spots.append({"pos": (x, y, 0.08), "yaw": p["yaw"], "kind": "stand"})
    o["_spots"] = spots

    def post(spec, bp, mats, mouth, frames_, cam):
        open_camera(cam, 9000.0, 0.1)
        face_camera(cam)
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)])
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if i in o.get("glasses", []):
                g = head_prop(arm, f"g{i}", "glasses", f=1)
                hide_keys(g, [(0, 1), (cut, 0)])
            if i in o.get("phones", []):
                phone_in_hand(arm, f"p{i}", screen_col=(0.8, 0.85, 0.95), strength=1.5, f=o.get("phone_f", 40))
        # before the cut: glasses on, a few phones up at the sun; after it (totality): glasses off, arms up, clapping
        up = lambda k0, hz: {"kind": "up", "hz": hz, "keys": [[1, 0.0], [cut - 1, 0.0], [cut, 1.0]]}
        G = {
            "look": [up(0, 1.5)],
            "film": [{"kind": "film", "lift_keys": [[1, 0.25], [180, 0.3]], "keys": [[1, 1.0]]}],
            "clap": [{"kind": "shade", "keys": [[1, 1.0], [cut - 1, 1.0], [cut, 0.0]]},
                     {"kind": "clap", "hz": 2.7, "keys": [[1, 0.0], [cut - 1, 0.0], [cut, 1.0]]}],
            "point": [{"kind": "point", "dir_keys": [[1, (0.0, 0.3, 1.0)], [180, (0.1, 0.4, 1.0)]], "keys": [[1, 1.0]]}],
            # the two hand-placed people by the camera (never cloned): the free arm hangs easy
            "o1": [{"kind": "relax", "hand": "L", "base": True, "keys": [[1, 1.0]]}],
            "o2": [{"kind": "relax", "hand": "L", "base": True, "keys": [[1, 1.0]]}],
        }
        P = {n: [("glasses", {"shown": [[0, 1], [cut, 0]]})] for n in ("look", "clap", "point")}
        P["film"] = [("phone", {"f": 40})]
        rig_crowd(spec, frames_, o["_spots"], G, P, W={"look": 3, "film": 2, "clap": 2, "point": 1.0, "o1": 0.0, "o2": 0.0}, seed=37,
                  shift=(-20, 20), outfits=8)
    return {"floor": 0.0, "post": post}


# ================================================================================================ APOPHIS
def set_apophis(o):
    """13 April 2029, about 11:40 PM: a few people on a dark hilltop with a telescope and red torches; a town glows on
    the horizon under the Milky Way. Someone points - a bright point is sliding steadily across the stars: the
    asteroid, closer than the satellites."""
    frames = _frames()
    sky_world([(0.0, (0.05, 0.035, 0.03)), (0.03, (0.018, 0.018, 0.028)), (0.2, (0.005, 0.006, 0.014)),
               (1.0, (0.002, 0.003, 0.007))], light=(0.12, 0.14, 0.22), light_strength=o.get("amb", 0.12),
              stars="hi_stars_milky.png", stars_strength=o.get("stars", 1.3), glow_dir=(-0.4, 1.0, 0.0),
              glow_col=(1.0, 0.5, 0.2), glow_pow=24.0, glow_strength=o.get("glow", 0.06))
    glare("Bloom", threshold=0.7, strength=0.7, size=0.6)
    # the hill: a rounded dark crest, grass
    verts, faces = [], []
    n = 40
    for j in range(n + 1):
        for i in range(n + 1):
            x = -200 + 400 * i / n
            y = -60 + 400 * j / n
            z = -0.004 * x * x * 0.2 - 0.0016 * max(0.0, y - 4.0) ** 2 - 0.02 * max(0.0, -y - 10.0) ** 1.5
            verts.append((x, y, z))
    for j in range(n):
        for i in range(n):
            p = j * (n + 1) + i
            faces.append((p, p + 1, p + n + 2, p + n + 1))
    mesh_from("ap_hill", verts, faces, mat("ap_grass", (0.06, 0.07, 0.04), tex="sand.png", tile=3.0, rough=0.95))
    # the town on the horizon: a band of lights
    tl = emit_mat("ap_town", (1.0, 0.65, 0.3), 3.0)
    tw = emit_mat("ap_town_w", (0.85, 0.9, 1.0), 2.5)
    rng = random.Random(77)
    for i in range(260):
        x = rng.uniform(-3500, 1500)
        box(f"ap_tl{i}", (4, 2, 2), (x, 3000 + rng.uniform(-60, 60), -99 + rng.uniform(0, 6)), tl if rng.random() < 0.75 else tw)
    slab("ap_land", -9000, 9000, 300, 9000, -112.0, -100.0, mat("ap_farm", (0.01, 0.01, 0.012), rough=1.0))
    ridge("ap_far", 3300, -6000, 6000, (14.0, 40.0), mat("ap_farm", (0.01, 0.01, 0.012)), seed=4, step=80.0, z0=-100.0)
    # telescope on a tripod, red torches, a folding chair
    blk = mat("ap_scope", (0.05, 0.05, 0.06), rough=0.4, metal=0.5)
    wht = mat("ap_tube", (0.8, 0.8, 0.82), rough=0.4)
    tx, ty = o.get("scope", (-2.4, 1.2))
    for k in range(3):
        ang = 2 * math.pi * k / 3
        leg = cyl(f"ap_leg{k}", 0.025, 1.4, (tx + 0.3 * math.cos(ang), ty + 0.3 * math.sin(ang), 0.65), blk, seg=4)
        leg.rotation_euler = (math.radians(12 * math.sin(ang)), math.radians(-12 * math.cos(ang)), 0)
    tube = cyl("ap_tube", 0.11, 1.2, (tx, ty + 0.25, 1.55), wht, seg=10)
    tube.rotation_euler = (math.radians(-50), 0, math.radians(15))
    red = emit_mat("ap_red", (1.0, 0.05, 0.02), 6.0)
    for k, (rx, ry, rz) in enumerate(o.get("torches", [(-3.2, 0.6, 0.9), (3.6, 2.0, 1.1)])):
        ball(f"ap_torch{k}", 0.04, (rx, ry, rz), red, subdiv=1)
        light(f"ap_torchl{k}", "POINT", (rx, ry, rz + 0.05), (1.0, 0.06, 0.03), o.get("torch_e", 6.0), size=0.05)
    # a few more stargazers on the crest (silhouettes)
    # (rigged people, cloned in post)
    ppl = scatter_people(o.get("n_crowd", 9), (-9, 9), (0.0, 6.0), z=0.0, yaw=180, yaw_j=35, seed=41, min_d=1.2)
    o["_spots"] = [{"pos": tuple(p["pos"][:2]), "yaw": p["yaw"], "kind": "stand"} for p in ppl
                   if not (-2.6 < p["pos"][0] < 3.0 and p["pos"][1] < 1.6)]
    # the asteroid: a steady bright point crossing the stars (a little faster than real, so it reads on tape)
    am = emit_mat("ap_rock", (0.95, 0.95, 1.0), o.get("rock_s", 40.0))
    rock = ball("ap_rock", o.get("rock_r", 2.6), (0, 0, 0), am, subdiv=1)
    no_shadow(rock)
    D = 2500.0
    (az0, el0), (az1, el1) = o.get("track", ((-26.0, 30.0), (10.0, 46.0)))
    cp = Vector(o.get("cam_pos", (0.4, -3.0, 1.7)))
    for f in range(0, frames + 2):
        u = f / frames
        az, el = math.radians(az0 + (az1 - az0) * u), math.radians(el0 + (el1 - el0) * u)
        p = cp + Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * D
        rock.location = tuple(p)
        rock.keyframe_insert("location", frame=f)
        k = 0.85 + 0.15 * math.sin(f * 1.7) * math.sin(f * 0.37)
        rock.scale = (k, k, k)
        rock.keyframe_insert("scale", frame=f)
    if o.get("halo") or o.get("trail"):
        # a soft glow round the point and a short fading streak behind it, so it reads as something moving

        def at(fr):
            u = fr / frames
            az, el = math.radians(az0 + (az1 - az0) * u), math.radians(el0 + (el1 - el0) * u)
            return cp + Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * D

        def soft_mat(name, col, strength, kind):
            m, nt, out = node_mat(name, "BLENDED")
            tc = nt.nodes.new("ShaderNodeTexCoord")
            sp = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["UV"], sp.inputs[0])
            dv = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", sp.outputs["Y"], 0.5), 2.0)
            if kind == "halo":
                du = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", sp.outputs["X"], 0.5), 2.0)
                rr = math_node(nt, "SQRT", math_node(nt, "ADD", math_node(nt, "MULTIPLY", du, du), math_node(nt, "MULTIPLY", dv, dv)))
                k = math_node(nt, "POWER", math_node(nt, "MAXIMUM", math_node(nt, "SUBTRACT", 1.0, rr), 0.0), 2.5)
            else:      # streak: bright at the head (u = 1), fading to nothing at the tail, soft across
                along = math_node(nt, "POWER", sp.outputs["X"], 1.6)
                across = math_node(nt, "MAXIMUM", math_node(nt, "SUBTRACT", 1.0, math_node(nt, "ABSOLUTE", dv)), 0.0)
                k = math_node(nt, "MULTIPLY", along, math_node(nt, "MULTIPLY", across, across))
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (*col, 1.0)
            nt.links.new(math_node(nt, "MULTIPLY", k, strength), em.inputs["Strength"])
            trn = nt.nodes.new("ShaderNodeBsdfTransparent")
            mxs = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", k, 4.0), 1.0), mxs.inputs[0])
            nt.links.new(trn.outputs[0], mxs.inputs[1])
            nt.links.new(em.outputs[0], mxs.inputs[2])
            nt.links.new(mxs.outputs[0], out.inputs["Surface"])
            return m
        if o.get("halo"):
            hr, hs = o["halo"]
            halo = disk("ap_halo", hr, (0, 0, 0), soft_mat("ap_halo", (0.8, 0.86, 1.0), hs, "halo"), seg=24)
            halo.rotation_mode = "QUATERNION"
        if o.get("trail"):
            lag, tw, ts = o["trail"]           # streak length in frames of travel, width (m), strength
            me = bpy.data.meshes.new("ap_trail")
            me.from_pydata([(-1.0, 0, -0.5), (0.0, 0, -0.5), (0.0, 0, 0.5), (-1.0, 0, 0.5)], [], [(0, 1, 2, 3)])
            uvl = me.uv_layers.new(name="UVMap")
            for li, uv in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))):
                uvl.data[li].uv = uv
            me.materials.append(soft_mat("ap_trail", (0.75, 0.82, 1.0), ts, "trail"))
            trail = bpy.data.objects.new("ap_trail", me)
            _TL.col().objects.link(trail)
            no_shadow(trail)
            trail.rotation_mode = "QUATERNION"
        for f in range(0, frames + 2):
            p = at(f)
            dcam = (p - cp).normalized()
            if o.get("halo"):
                halo.location = tuple(p - dcam * 2.0)
                halo.rotation_quaternion = (-dcam).to_track_quat("-Y", "Z")
                halo.keyframe_insert("location", frame=f)
                halo.keyframe_insert("rotation_quaternion", frame=f)
            if o.get("trail"):
                q_ = at(f - lag)
                ax = p - q_
                ln = ax.length
                xa = ax.normalized()
                za = dcam.cross(xa).normalized()          # in the picture plane, across the streak
                ya = za.cross(xa).normalized()
                mtx = Matrix((xa, ya, za)).transposed()
                trail.location = tuple(p - dcam * 1.0)
                trail.rotation_quaternion = mtx.to_quaternion()
                trail.scale = (ln, 1.0, tw)
                trail.keyframe_insert("location", frame=f)
                trail.keyframe_insert("rotation_quaternion", frame=f)
                trail.keyframe_insert("scale", frame=f)

    def post(spec, bp, mats, mouth, frames_, cam):
        open_camera(cam, 9000.0, 0.1)
        face_camera(cam)
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)], mul=o.get("mul"))
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if i in o.get("phones", []):
                phone_in_hand(arm, f"p{i}", screen_col=(0.9, 0.3, 0.25), strength=0.8, f=o.get("phone_f", 40))
        # the stargazers on the crest: one points the asteroid out, one films, the rest look up, arms easy
        G = {
            "point": [{"kind": "point", "dir_keys": [[1, (-0.4, 1.0, 0.45)], [180, (0.2, 1.0, 0.55)]],
                       "keys": [[1, 0.0], [26, 0.0], [36, 1.0], [120, 1.0], [130, 0.0]]}],
            "film": [{"kind": "film", "lift_keys": [[1, 0.1], [180, 0.14]], "keys": [[1, 0.0], [30, 0.0], [44, 1.0]]}],
            "watch": [],
            "cross": [{"kind": "at", "bone": "Spine02", "off": (-0.12, 0.2, -0.1), "off_l": (0.13, 0.17, -0.14),
                       "hand": "both", "wob": 0.006, "keys": [[1, 1.0]]}],
        }
        P = {"film": [("phone", {"f": 60, "screen": (0.9, 0.3, 0.25), "strength": 0.8})]}
        rig_crowd(spec, frames_, o["_spots"], G, P, W={"point": 1, "film": 1, "watch": 2, "cross": 1.5}, seed=41,
                  shift=(-12, 12))
    return {"floor": 0.0, "post": post}


# ================================================================================================ SUEZ
def grid_terrain(name, x0, x1, y0, y1, cell, hfn, m, ao_fn=None):
    """A height-field mesh (hfn(x, y) -> z) with metre UVs. ao_fn(x, y, z) -> 0..1 bakes an "ao" colour attribute
    (contact shadows) for a material that reads it."""
    nx, ny = int((x1 - x0) / cell), int((y1 - y0) / cell)
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + i * cell, y0 + j * cell
            verts.append((x, y, hfn(x, y)))
    for j in range(ny):
        for i in range(nx):
            p = j * (nx + 1) + i
            faces.append((p, p + 1, p + nx + 2, p + nx + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = verts[me.loops[li].vertex_index]
            uvl.data[li].uv = (v[0], v[1])
    if ao_fn:
        ca = me.color_attributes.new("ao", "FLOAT_COLOR", "POINT")
        vals = []
        for v in verts:
            k = ao_fn(*v)
            vals += [k, k, k, 1.0]
        ca.data.foreach_set("color", vals)
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    return ob


def hull_mat(name, Dp, wl, red_only=False, ao=(-7.0, 4.0), seam=(12.0, 3.0)):
    """Ship's hull paint in the hull's own coordinates: red antifouling below the waterline mark, a black boot-top
    stripe, navy topsides; faint plate seams and weld lines, plate-to-plate tone, a little vertical weathering, and a
    darkening low down where the hull meets the sand or the water (world height)."""
    m, nt, out = node_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.55
    bs.inputs["Specular IOR Level"].default_value = 0.4
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    if red_only:
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = (0.42, 0.075, 0.055, 1.0)
        col = rgb.outputs[0]
    else:
        fac = math_node(nt, "DIVIDE", sp.outputs["Z"], Dp + 6.0)
        r = ramp_node(nt, fac, [(0.0, (0.42, 0.075, 0.055)), (wl / (Dp + 6.0), (0.02, 0.02, 0.022)),
                                ((wl + 0.9) / (Dp + 6.0), (0.05, 0.08, 0.115))], interp="CONSTANT")
        col = r.outputs[0]
    sx, sz = seam
    lx = math_node(nt, "LESS_THAN", math_node(nt, "FRACT", math_node(nt, "DIVIDE", sp.outputs["X"], sx)), 0.022)
    lz = math_node(nt, "LESS_THAN", math_node(nt, "FRACT", math_node(nt, "DIVIDE", sp.outputs["Z"], sz)), 0.05)
    k_seam = math_node(nt, "SUBTRACT", 1.0, math_node(nt, "MULTIPLY", math_node(nt, "MAXIMUM", lx, lz), 0.28))
    cell = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(math_node(nt, "FLOOR", math_node(nt, "DIVIDE", sp.outputs["X"], sx)), cell.inputs[0])
    nt.links.new(math_node(nt, "FLOOR", math_node(nt, "DIVIDE", sp.outputs["Z"], sz)), cell.inputs[1])
    nt.links.new(math_node(nt, "SIGN", sp.outputs["Y"]), cell.inputs[2])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "3D"
    nt.links.new(cell.outputs[0], wn.inputs["Vector"])
    k_plate = math_node(nt, "ADD", 0.9, math_node(nt, "MULTIPLY", wn.outputs["Value"], 0.18))
    st = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(math_node(nt, "MULTIPLY", sp.outputs["X"], 0.7), st.inputs[0])
    nt.links.new(sp.outputs["Y"], st.inputs[1])
    nt.links.new(math_node(nt, "MULTIPLY", sp.outputs["Z"], 0.06), st.inputs[2])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(st.outputs[0], nz.inputs["Vector"])
    k_streak = math_node(nt, "ADD", 0.88, math_node(nt, "MULTIPLY", nz.outputs["Fac"], 0.22))
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    gz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], gz.inputs[0])
    g0, g1 = ao
    t = math_node(nt, "MINIMUM", math_node(nt, "MAXIMUM", math_node(nt, "DIVIDE", math_node(nt, "SUBTRACT", gz.outputs["Z"], g0),
                                                                     g1 - g0), 0.0), 1.0)
    k_ao = math_node(nt, "ADD", 0.38, math_node(nt, "MULTIPLY", math_node(nt, "POWER", t, 0.7), 0.62))
    k = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", k_seam, k_plate), math_node(nt, "MULTIPLY", k_streak, k_ao))
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    nt.links.new(col, sc.inputs[0])
    nt.links.new(k, sc.inputs["Scale"])
    nt.links.new(sc.outputs[0], bs.inputs["Base Color"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


def _uv_quad(name, corners, uvs, m):
    ob = mesh_from(name, corners, [(0, 1, 2, 3)], m)
    uvl = ob.data.uv_layers.new(name="UVMap")
    for li, uv in zip(ob.data.polygons[0].loop_indices, uvs):
        uvl.data[li].uv = uv
    return ob


_SHIPS = {}


def ship_contact_ao(tag, x, y, z, reach=6.0, depth=0.6, under=0.55):
    """Contact shadow on the ground beside a ship's hull (and under its flare, raked stem and bulb): 1 = open sky,
    lower = darker."""
    sh = _SHIPS.get(tag)
    if not sh:
        return 1.0
    d = Vector((x, y)) - sh["piv"].xy
    ca, sa = math.cos(sh["a"]), math.sin(sh["a"])
    xl, yl = d.x * ca + d.y * sa, -d.x * sa + d.y * ca
    zl = max(0.5, z - sh["keel"])
    hx, half, rake = sh["hx"], sh["half"], sh["rake"]
    if xl < -hx - 6 or xl > hx + 20:
        return 1.0
    xs = xl - rake(min(xl, hx), zl)
    if xs <= hx:
        dc = abs(yl) - half(max(-hx, xs), zl)
    else:
        dc = math.hypot(xs - hx, abs(yl))
    bx, brx, bry = sh["bulb"]
    db = (math.sqrt(((xl - bx) / brx) ** 2 + (yl / bry) ** 2) - 1.0) * bry
    k = 1.0 - depth * math.exp(-max(0.0, min(dc, db)) / reach)
    xt = xl - rake(min(xl, hx), sh["Dp"])                        # under the deck edge: flare and raked stem
    if -hx <= xt <= hx:
        du = half(xt, sh["Dp"]) - abs(yl)
        k *= 1.0 - under * max(0.0, min(1.0, (du + 1.0) / 3.0))
    return max(0.2, k)


def sand_ao_mat(name, tex, tile, tint):
    """Sand that darkens with the terrain's baked "ao" attribute (contact shadows under a hull)."""
    m, nt, out = node_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.95
    bs.inputs["Specular IOR Level"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / tile, 1.0 / tile, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = _TL.image(tex)
    tn.interpolation = "Closest"
    nt.links.new(mp.outputs[0], tn.inputs[0])
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "ao"
    m1 = nt.nodes.new("ShaderNodeMix")
    m1.data_type = "RGBA"
    m1.blend_type = "MULTIPLY"
    m1.inputs[0].default_value = 1.0
    nt.links.new(tn.outputs["Color"], m1.inputs[6])
    m1.inputs[7].default_value = (*tint, 1.0)
    m2 = nt.nodes.new("ShaderNodeMix")
    m2.data_type = "RGBA"
    m2.blend_type = "MULTIPLY"
    m2.inputs[0].default_value = 1.0
    nt.links.new(m1.outputs[2], m2.inputs[6])
    nt.links.new(at.outputs["Color"], m2.inputs[7])
    nt.links.new(m2.outputs[2], bs.inputs["Base Color"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


def container_ship(tag, bow, heading, keel_z, L=400.0, B=59.0, Dp=33.0, wl=15.7, seed=0, o=None):
    """A giant generic container ship (no name, no owner marks): a fine flared bow with a raked stem and a bulb,
    navy topsides with plate seams over red antifouling, a raised forecastle, anchors in their hawse pockets, white
    draft marks on the stem, bays of containers stacked eight to ten high, the white accommodation block and funnel
    near the stern."""
    o = o or {}
    r = random.Random(seed)
    piv = bpy.data.objects.new(f"ship_{tag}", None)
    _TL.col().objects.link(piv)
    a = math.radians(heading)
    piv.location = (bow[0] - math.cos(a) * L / 2, bow[1] - math.sin(a) * L / 2, keel_z)
    piv.rotation_euler = (0, 0, a)
    hx = L / 2
    BOW, STERN = 72.0, 40.0
    clamp = lambda v, lo, hi: max(lo, min(hi, v))

    def k_wl(x):            # waterline half-breadth (fraction of B/2)
        if x > hx - BOW:
            return max(0.02, 1.0 - (1.0 - (hx - x) / BOW) ** 1.45)
        if x < -hx + STERN:
            return 0.84 + 0.16 * min(1.0, (x + hx) / STERN * 1.4)
        return 1.0

    def k_deck(x):          # the deck line is fuller than the waterline: bow flare
        if x > hx - BOW:
            return max(0.02, 1.0 - (1.0 - (hx - x) / BOW) ** 2.4)
        return k_wl(x)

    def kz(x):              # the stern cuts up
        return 7.0 * (1.0 - (x + hx) / 25.0) if x < -hx + 25 else 0.0

    def top(x):             # raised forecastle at the bow
        return Dp + 3.5 if x > hx - 40 else Dp

    def rake(x, z):         # the stem leans forward going up
        return clamp((x - (hx - 32)) / 32.0, 0.0, 1.0) * max(0.0, z - 10.0) * 0.27

    def half(x, z):
        s = clamp((z - 5.0) / (Dp - 5.0), 0.0, 1.0) ** 1.4
        k = k_wl(x) + (k_deck(x) - k_wl(x)) * s
        if z < 5.0:          # a rounded bilge low down, finer toward the bow
            k *= 0.82 + 0.18 * (z / 5.0) ** 0.5
        return B / 2 * k

    def surf(x, z, side=-1):
        return Vector((x + rake(x, z), side * half(x, z), z))
    _SHIPS[tag] = {"piv": Vector(piv.location), "a": a, "hx": hx, "Dp": Dp, "keel": keel_z, "half": half, "rake": rake,
                   "bulb": (hx - 2.5, 10.0, 4.4)}
    xs = [-hx, -hx + 6, -hx + 14, -hx + 25, -hx + 40]
    x = -hx + 60
    while x < hx - BOW:
        xs.append(x)
        x += 20.0
    xs += [hx - BOW + i * BOW / 20.0 for i in range(21)]
    tr = [0.0, 0.04, 0.1, 0.18, 0.28, 0.38, 0.475, 0.56, 0.66, 0.76, 0.86, 0.93, 1.0]
    nz_ = len(tr)
    side_m = hull_mat(f"ship_hull_{tag}", Dp, wl)
    vs, fs = [], []
    for side in (-1, 1):
        base = len(vs)
        for xx in xs:
            z0, z1 = kz(xx), top(xx)
            for t in tr:
                vs.append(tuple(surf(xx, z0 + t * (z1 - z0), side)))
        for i in range(len(xs) - 1):
            for kk in range(nz_ - 1):
                p_, q_ = base + i * nz_ + kk, base + (i + 1) * nz_ + kk
                fs.append((p_, q_, q_ + 1, p_ + 1) if side < 0 else (p_, p_ + 1, q_ + 1, q_))
    hs = mesh_from(f"ship_side_{tag}", vs, fs, side_m, smooth=True)
    hs.parent = piv
    # deck, keel flat, transom and the stem strip (flat-shaded)
    n_side = len(xs) * nz_
    cf = []
    for i in range(len(xs) - 1):
        a0, a1 = i * nz_ + nz_ - 1, (i + 1) * nz_ + nz_ - 1
        cf.append((a0, a1, n_side + a1, n_side + a0))                 # deck
        b0, b1 = i * nz_, (i + 1) * nz_
        cf.append((b0, n_side + b0, n_side + b1, b1))                 # bottom
    for kk in range(nz_ - 1):
        cf.append((kk, kk + 1, n_side + kk + 1, n_side + kk))         # transom
        e = (len(xs) - 1) * nz_
        cf.append((e + kk, n_side + e + kk, n_side + e + kk + 1, e + kk + 1))   # stem
    hc = mesh_from(f"ship_caps_{tag}", vs, cf, side_m)
    hc.parent = piv
    # the bulb, its nose ahead of the stem foot
    bulb = ball(f"ship_bulb_{tag}", 1.0, (hx - 2.5, 0, 7.0), hull_mat(f"ship_red_{tag}", Dp, wl, red_only=True), subdiv=3,
                scale=(10.0, 4.4, 5.8))
    bulb.parent = piv
    metal = mat("ship_anchor", (0.07, 0.07, 0.075), rough=0.5, metal=0.6)
    hole = mat("ship_hawse", (0.006, 0.006, 0.006), rough=1.0, spec=0.0)
    white = mat("ship_white", (0.82, 0.82, 0.8), rough=0.6)
    draft = mat("ship_draft", tex="hi_draft.png", uv_fixed=True, tex_alpha=True, clip=True, rough=0.6)

    def frame_at(xq, zq, side):
        """surface point, outward normal (horizontal) and along-hull tangent at station xq, height zq"""
        p0, p1 = surf(xq - 0.5, zq, side), surf(xq + 0.5, zq, side)
        tg = (p1 - p0).normalized()
        n = Vector((tg.y, -tg.x, 0.0)) * (1 if side < 0 else -1)
        return surf(xq, zq, side), n.normalized(), tg
    for side in (-1, 1):
        # hawse pipe and anchor stowed in its pocket
        p, n, tg = frame_at(hx - 14.0, Dp - 4.0, side)
        up = Vector((0, 0, 1))
        hp = disk(f"ship_hawse_{tag}{side}", 1.25, tuple(p + n * 0.12), hole, seg=20)
        hp.rotation_mode = "QUATERNION"
        hp.rotation_quaternion = n.to_track_quat("-Y", "Z")
        hp.scale = (1.15, 1.0, 0.85)
        hp.parent = piv
        for nm, sz_, off in (("shank", (0.6, 0.5, 3.2), (0.0, 0.25, -2.0)), ("crown", (2.0, 0.6, 0.8), (0.0, 0.3, -3.7)),
                             ("flukeL", (2.0, 0.55, 0.9), (-1.0, 0.3, -3.2)), ("flukeR", (2.0, 0.55, 0.9), (1.0, 0.3, -3.2))):
            bx = box(f"ship_anc_{nm}_{tag}{side}", sz_, (0, 0, 0), metal, world_uv=False)
            bx.rotation_mode = "QUATERNION"
            q = (n * -1).to_track_quat("-Y", "Z")
            if nm == "flukeL":
                q = q @ Matrix.Rotation(math.radians(-28), 4, "Y").to_quaternion()
            if nm == "flukeR":
                q = q @ Matrix.Rotation(math.radians(28), 4, "Y").to_quaternion()
            bx.rotation_quaternion = q
            bx.location = tuple(p + tg * off[0] + n * off[1] + up * off[2])
            bx.parent = piv
        # white draft marks up the stem (2 m to 22 m)
        for seg_i in range(6):
            z0, z1 = seg_i * 4.0, seg_i * 4.0 + 4.0
            pa, na, ta = frame_at(hx - 5.0, z0, side)
            pb, nb, tb = frame_at(hx - 5.0, z1, side)
            w = 2.2
            cs = [pa + na * 0.2 - ta * w / 2, pa + na * 0.2 + ta * w / 2, pb + nb * 0.2 + tb * w / 2, pb + nb * 0.2 - tb * w / 2]
            if side > 0:
                cs = [cs[1], cs[0], cs[3], cs[2]]
            dq = _uv_quad(f"ship_draft_{tag}{side}{seg_i}", [tuple(c) for c in cs],
                          [(0.0, z0 / 24.0), (1.0, z0 / 24.0), (1.0, z1 / 24.0), (0.0, z1 / 24.0)], draft)
            dq.parent = piv
            no_shadow(dq)
    # forecastle details: breakwater, foremast
    xb = hx - 44.0
    box(f"ship_breakw_{tag}", (2.0, 2 * half(xb, Dp) * 0.94, 6.0), (xb + rake(xb, Dp), 0, Dp + 3.0), white).parent = piv
    cyl(f"ship_fmast_{tag}", 0.5, 14.0, (hx - 26.0, 0, Dp + 3.5 + 7.0), white, seg=6).parent = piv
    side_t = mat("ship_boxes", tex="hi_cont_side.png", tile=48.8, rough=0.75)
    x = hx - 50.0
    k = 0
    while x > -hx + 60:
        if abs(x - (-hx + 95)) < 12:       # leave room for the accommodation block
            x -= 13.2
            continue
        tiers = r.choice((8, 9, 9, 10, 10))
        H = tiers * 2.6
        w = min(B * 0.96, 2 * half(x + 6.0, Dp) * 0.97)
        box(f"ship_bay_{tag}{k}", (12.2, w, H), (x, 0, Dp + H / 2), side_t).parent = piv
        x -= 13.2
        k += 1
    ax = -hx + 95
    box(f"ship_house_{tag}", (18.0, B * 0.82, 30.0), (ax, 0, Dp + 15.0), white).parent = piv
    box(f"ship_wings_{tag}", (6.0, B * 1.04, 3.0), (ax + 4.0, 0, Dp + 28.5), white).parent = piv
    winm = mat("ship_win", (0.04, 0.05, 0.06), rough=0.2)
    box(f"ship_bridgewin_{tag}", (0.2, B * 0.8, 1.6), (ax + 9.05, 0, Dp + 26.5), winm).parent = piv
    for j in range(6):
        box(f"ship_portrow_{tag}{j}", (0.2, B * 0.7, 0.6), (ax + 9.05, 0, Dp + 4.0 + j * 3.6), winm).parent = piv
    box(f"ship_funnel_{tag}", (10.0, 12.0, 16.0), (-hx + 70, 0, Dp + 8.0), mat("ship_navy", (0.05, 0.08, 0.11),
                                                                            rough=0.55)).parent = piv
    return piv


def excavator(tag, loc, yaw, frames, dig_period=150, seed=0):
    """A small yellow tracked excavator digging at the bank: boom, stick and bucket keyed through a dig-lift-swing-dump
    cycle (its whole height would fit inside one container)."""
    yel = mat("exc_yellow", (0.85, 0.6, 0.08), rough=0.5)
    blk = mat("exc_black", (0.05, 0.05, 0.05), rough=0.8)
    glass = mat("exc_glass", (0.1, 0.12, 0.13), rough=0.1, spec=0.9)
    base = bpy.data.objects.new(f"exc_{tag}", None)
    _TL.col().objects.link(base)
    base.location = loc
    base.rotation_euler = (0, 0, math.radians(yaw))
    for sy in (-1, 1):
        box(f"exc_track_{tag}{sy}", (4.2, 0.8, 0.9), (0, sy * 1.2, 0.45), blk).parent = base
    tt = bpy.data.objects.new(f"exc_turret_{tag}", None)
    _TL.col().objects.link(tt)
    tt.parent = base
    tt.location = (0, 0, 1.0)
    box(f"exc_body_{tag}", (3.2, 2.6, 1.2), (-0.4, 0, 0.6), yel).parent = tt
    box(f"exc_cab_{tag}", (1.3, 1.1, 1.6), (0.6, 0.7, 2.0), yel).parent = tt
    box(f"exc_cabglass_{tag}", (1.32, 1.0, 0.9), (0.62, 0.7, 2.2), glass).parent = tt
    box(f"exc_cw_{tag}", (0.8, 2.4, 1.0), (-2.0, 0, 0.9), yel).parent = tt
    boom = bpy.data.objects.new(f"exc_boompiv_{tag}", None)
    _TL.col().objects.link(boom)
    boom.parent = tt
    boom.location = (1.0, -0.4, 1.2)
    box(f"exc_boom_{tag}", (5.2, 0.5, 0.6), (2.6, 0, 0), yel).parent = boom
    stick = bpy.data.objects.new(f"exc_stickpiv_{tag}", None)
    _TL.col().objects.link(stick)
    stick.parent = boom
    stick.location = (5.2, 0, 0)
    box(f"exc_stick_{tag}", (3.4, 0.4, 0.45), (1.7, 0, 0), yel).parent = stick
    bk = bpy.data.objects.new(f"exc_bucketpiv_{tag}", None)
    _TL.col().objects.link(bk)
    bk.parent = stick
    bk.location = (3.4, 0, 0)
    box(f"exc_bucket_{tag}", (0.9, 1.0, 0.8), (0.3, 0, -0.3), blk).parent = bk
    # dig cycle: (phase 0..1) -> boom pitch, stick pitch, bucket pitch, turret yaw (degrees)
    keys = [(0.0, (25, -60, -40, 0)), (0.25, (-12, -95, -95, 0)), (0.4, (-8, -120, -150, 0)), (0.55, (30, -90, -150, 0)),
            (0.7, (32, -70, -150, 70)), (0.8, (32, -60, -40, 70)), (0.95, (28, -60, -40, 0)), (1.0, (25, -60, -40, 0))]

    def at(ph):
        for (p0, v0), (p1, v1) in zip(keys, keys[1:]):
            if p0 <= ph <= p1:
                u = (ph - p0) / (p1 - p0)
                u = u * u * (3 - 2 * u)
                return [a + (b - a) * u for a, b in zip(v0, v1)]
        return keys[-1][1]
    for f in range(0, frames + 2):
        ph = ((f + seed * 37) % dig_period) / dig_period
        b_, s_, k_, y_ = at(ph)
        boom.rotation_euler = (0, math.radians(-b_), 0)
        stick.rotation_euler = (0, math.radians(-s_ - b_ * 0.0), 0)
        bk.rotation_euler = (0, math.radians(-k_ * 0.6), 0)
        tt.rotation_euler = (0, 0, math.radians(y_))
        for ob in (boom, stick, bk, tt):
            ob.keyframe_insert("rotation_euler", frame=f)
    return base


def set_suez(o):
    """23 March 2021, the Suez Canal, mid-afternoon in a dusty haze: a container ship the length of four football
    pitches lies wedged diagonally across the canal, her bow driven into the bank; under the towering bow one small
    yellow excavator digs at the sand. People on the bank film it."""
    frames = _frames()
    sky_world([(0.0, (0.88, 0.8, 0.66)), (0.06, (0.78, 0.74, 0.66)), (0.3, (0.58, 0.64, 0.72)), (1.0, (0.42, 0.52, 0.68))],
              light=(0.75, 0.7, 0.62), light_strength=o.get("amb", 0.85))
    sun(o.get("sun_az", 270.0), o.get("sun_el", 38.0), (1.0, 0.92, 0.78), o.get("sun", 3.2), angle=2.5)
    haze_box("sz_haze", (2500.0, 2500.0, 400.0), (0, 0, 300.0), o.get("haze", 0.0016), (0.88, 0.78, 0.62), anis=0.3)
    volume_range(3000.0, 1.0, "4", 48)
    glare("Bloom", threshold=1.0, strength=0.3, size=0.5)
    sand = mat("sz_sand", (0.85, 0.72, 0.52), tex="sand.png", tile=2.5, rough=0.95)
    bow = Vector(o.get("bow", (18.0, 34.0)))
    pit = o.get("pit", (18.0, 28.0, 13.0, 15.0, 6.0))       # the cut dug round the bow: x, y, rx, ry, depth
    mound = o.get("mound", (11.0, -17.0, 4.0))              # the berm the filmers stand on (camera at its front edge)
    heap = o.get("heap", (34.0, 16.0))

    def near_bank(x, y):
        z = 0.0 if y < 4 else (-(y - 4) * 0.1 if y < 40 else -3.6 - (y - 40) * 0.5)
        px, py, rx, ry, pd = pit
        z -= pd * math.exp(-((x - px) / rx) ** 2 - ((y - py) / ry) ** 2)
        hx_, hy_ = heap
        z += 3.5 * math.exp(-((x - hx_) ** 2 + (y - hy_) ** 2) / 60.0)    # the spoil heap
        z += 0.25 * math.sin(x * 0.11) * math.sin(y * 0.13)
        mx, my, mh = mound
        z += mh * min(1.0, 1.5 * math.exp(-((x - mx) ** 2 + (y - my) ** 2) / 220.0))   # the berm the filmers stand on
        return max(z, -12.0)
    water = mat("sz_water", (0.1, 0.18, 0.18), rough=0.15, spec=0.7)
    slab("sz_water", -2000, 2000, 40, 330, -6.0, -2.5, water)
    slab("sz_farbank", -2000, 2000, 320, 3000, -6.0, 0.0, sand)
    slab("sz_desert_l", -2000, -260, -400, 40, -6.0, 0.0, sand)
    slab("sz_desert_r", 280, 2000, -400, 40, -6.0, 0.0, sand)
    slab("sz_desert_b", -260, 280, -400, -160, -6.0, 0.0, sand)
    ridge("sz_dunes", 2600, -4000, 4000, (8.0, 40.0), mat("sz_dune", (0.8, 0.68, 0.5), rough=0.95), seed=13, step=60.0)
    # the ship, wedged diagonally (bow into the near bank, stern toward the far bank)
    ship = container_ship("sz", tuple(bow), o.get("heading", -44.8), o.get("keel", -15.0), o=o)
    grid_terrain("sz_bank", -260, 280, -160, 60, o.get("cell", 2.0), near_bank,
                 sand_ao_mat("sz_sand_ao", "sand.png", 2.5, (0.85, 0.72, 0.52)),
                 ao_fn=lambda x, y, z: ship_contact_ao("sz", x, y, z))
    # one small excavator digging at the bulb, a pickup, a few workers and onlookers
    ex_ = o.get("exc", (9.0, 25.0))
    excavator("sz", (ex_[0], ex_[1], near_bank(ex_[0], ex_[1])), o.get("exc_yaw", 22.0), frames)
    pk = car_block("szp", (-4.0, 2.0, near_bank(-4.0, 2.0)), 60.0, (0.9, 0.9, 0.9), lights=False)
    cam_xy = Vector(o.get("cam_xy", (11.0, -9.0)))
    sights = [Vector(ex_[:2]), Vector((20.0, 31.0)), Vector((-20.0, 72.0))]

    def off_line(x, y):
        """distance from the sightlines (camera -> excavator, bulb, first container bays): keep onlookers out of them"""
        best = 1e9
        for tgt in sights:
            d = tgt - cam_xy
            t = max(0.0, min(1.0, (Vector((x, y)) - cam_xy).dot(d) / d.length_squared))
            best = min(best, (Vector((x, y)) - (cam_xy + d * t)).length)
        return best
    ppl = scatter_people(o.get("n_crowd", 12), (-40, -6), (-6.0, 10.0), z=0.0, yaw=165, yaw_j=30,
                         arms=[(4, "down"), (3, "phone"), (1, "hips"), (1, "point")], seed=43, min_d=1.3, look=-12.0)
    ppl += scatter_people(o.get("n_crowd2", 10), (26, 48), (-14.0, 6.0), z=0.0, yaw=200, yaw_j=30,
                          arms=[(4, "down"), (3, "phone"), (1, "point")], seed=44, min_d=1.3, look=-15.0)
    ppl = [p for p in ppl if off_line(p["pos"][0], p["pos"][1]) > 4.0 and (Vector(p["pos"][:2]) - cam_xy).length > 9.0]
    # onlookers and canal workers (rigged people, cloned in post), turned toward the stranded bow
    spots = []
    for i, p in enumerate(ppl):
        x, y = p["pos"][0], p["pos"][1]
        yaw = math.degrees(math.atan2(18.0 - x, -(30.0 - y))) + random.Random(1300 + i).uniform(-25, 25)
        spots.append({"pos": (x, y, near_bank(x, y)), "yaw": yaw, "kind": "stand"})
    o["_spots"] = spots
    # a second ship far down the canal, waiting
    container_ship("sz2", (-1400.0, 180.0), 180.0, -18.2, seed=3)

    def post(spec, bp, mats, mouth, frames_, cam):
        open_camera(cam, 6000.0, 0.1)
        face_camera(cam)
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)])
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if i in o.get("phones", []):
                phone_in_hand(arm, f"p{i}", screen_col=(0.8, 0.85, 0.95), strength=1.2, f=o.get("phone_f", 40))
        G = {
            "film": [{"kind": "film", "lift_keys": [[1, 0.04], [150, 0.06]], "keys": [[1, 1.0]]}],
            "film2": [{"kind": "film", "hand": "both", "seed": 2, "lift_keys": [[1, 0.08], [150, 0.1]], "keys": [[1, 1.0]]}],
            "point": [{"kind": "point", "dir_keys": [[1, (0.3, 1.0, 0.35)], [150, (0.2, 1.0, 0.45)]],
                       "keys": [[1, 0.0], [30, 0.0], [42, 1.0], [95, 1.0], [105, 0.0]]}],
            "hips": [{"kind": "at", "bone": "Spine02", "off": (0.21, 0.04, -0.33), "hand": "both", "wob": 0.004,
                      "keys": [[1, 1.0]]}],
            "shade": [{"kind": "shade", "keys": [[1, 1.0]]}],
        }
        P = {"film": [("phone", {"f": 40})], "film2": [("phone", {"f": 40, "landscape": True})]}

        def worker(r, v):
            if r.random() < 0.3:     # canal authority / dredging crew in orange overalls
                v["top"] = v["legs"] = (0.95, 0.42, 0.05)
            return v
        rig_crowd(spec, frames_, o["_spots"], G, P, W={"film": 3, "film2": 2, "point": 1.0, "hips": 1.5, "shade": 1.5},
                  seed=43, shift=(-15, 15), outfit_fn=worker)
    return {"floor": 0.0, "post": post}


# ================================================================================================ interiors: screens
def cell_screen(name, tex, cells, keys, w, h, loc, strength=1.2, rot=(90, 0, 0)):
    """A screen quad showing one cell of a horizontal strip texture (cells across); keys [[frame, cell], ...] cut
    between them (constant steps)."""
    m, nt, out = node_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (1.0 / cells, 1.0, 1.0)
    loc_in = mp.inputs["Location"]
    for f, c in keys:
        loc_in.default_value = (c / cells, 0.0, 0.0)
        loc_in.keyframe_insert("default_value", frame=f)
    if nt.animation_data and nt.animation_data.action:
        _interp(nt, "CONSTANT")
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = _TL.image(tex, closest=False)
    tn.interpolation = "Linear"
    tn.extension = "EXTEND"
    nt.links.new(mp.outputs[0], tn.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tn.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return quad(name, w, h, loc, m, rot=rot)


# ================================================================================================ MARS
def set_mission(o):
    """18 February 2021, mission control, just before 1 PM: rows of consoles in a dim room, everyone masked, a wall of
    screens counting the descent; TOUCHDOWN CONFIRMED comes up, the room leaps to its feet cheering, arms in the air,
    and the first grainy black-and-white picture from the surface appears."""
    frames = _frames()
    td = o.get("touchdown", 54)
    img = o.get("first_image", 120)
    world((0.05, 0.06, 0.08), 0.3)
    wallm = mat("mc_wall", (0.1, 0.11, 0.14), tex="wall_office.png", tile=3.0, rough=0.8)
    slab("mc_floor", -17, 17, -13, 13, -0.1, 0.0, mat("mc_carpet", (0.25, 0.27, 0.32), tex="carpet_office.png", tile=1.5))
    slab("mc_ceiling", -17, 17, -13, 13, 5.0, 5.2, mat("mc_ceil", (0.3, 0.3, 0.32), tex="ceiling_tile.png", tile=1.2))
    slab("mc_wall_f", -17, 17, 12.0, 12.3, 0, 5.2, wallm)
    slab("mc_wall_b", -17, 17, -13.3, -13.0, 0, 5.2, wallm)
    slab("mc_wall_l", -17.3, -17, -13, 13, 0, 5.2, wallm)
    slab("mc_wall_r", 17, 17.3, -13, 13, 0, 5.2, wallm)
    cell_screen("mc_big", "hi_mc_big.png", 3, [[0, 0], [td, 1], [img, 2]], 8.0, 3.0, (0, 11.9, 2.9),
                strength=o.get("screen_s", 1.6))
    for sx in (-1, 1):
        cell_screen(f"mc_side{sx}", "hi_console.png", 4, [[0, 1 if sx < 0 else 3]], 4.5, 3.0, (sx * 7.4, 11.9, 2.9),
                    strength=1.2)
    box("mc_screen_frame", (19.5, 0.1, 3.6), (0, 12.0, 2.9), mat("mc_frame", (0.02, 0.02, 0.02)))
    desk = mat("mc_desk", (0.16, 0.17, 0.2), rough=0.5)
    top = mat("mc_desktop", (0.3, 0.3, 0.32), rough=0.4)
    cons = mat("mc_console", tex="hi_console.png", uv_fixed=True, tex_emit=True, emit_strength=1.3)
    seats, standing = [], []
    rng = random.Random(51)
    for ri, y in enumerate(o.get("rows", [6.5, 2.5, -1.5, -5.5])):
        for seg in (-1, 1):
            x0, x1 = (-14.5, -1.0) if seg < 0 else (1.0, 14.5)
            slab(f"mc_desk{ri}{seg}", x0, x1, y - 0.45, y + 0.45, 0.0, 0.72, desk)
            slab(f"mc_top{ri}{seg}", x0 - 0.05, x1 + 0.05, y - 0.5, y + 0.5, 0.72, 0.76, top)
            n = int((x1 - x0) / 2.4)
            for k in range(n):
                cx = x0 + 1.2 + k * 2.4
                q = quad(f"mc_mon{ri}{seg}{k}", 2.2, 0.5, (cx, y + 0.25, 1.05), cons)
                q.rotation_euler = (math.radians(80), 0, 0)
                box(f"mc_monback{ri}{seg}{k}", (2.25, 0.06, 0.55), (cx, y + 0.29, 1.05), desk)
                # a keyboard in front of each place
                for s_ in (-0.6, 0.6):
                    box(f"mc_kb{ri}{seg}{k}", (0.42, 0.15, 0.02), (cx + s_, y - 0.28, 0.77), mat("mc_kbm", (0.05, 0.05, 0.06), rough=0.6))
                    if rng.random() < 0.82:
                        # seated controller: root at the feet, just clear of the desk front (y - 0.45)
                        seats.append((cx + s_, y - 0.52, ri))
                    elif rng.random() < 0.6:
                        standing.append((cx + s_ + rng.uniform(-0.2, 0.2), y - 1.35 - rng.uniform(0, 0.3), ri))
    for i in range(o.get("n_back", 12)):
        p_ = (rng.uniform(-14, 14), rng.uniform(-11.5, -9.0))
        if not (1.5 < p_[0] < 9.5) and all(math.hypot(p_[0] - q_[0], p_[1] - q_[1]) > 0.9 for q_ in standing):
            standing.append((p_[0], p_[1], 9))
    o["_seats"] = seats
    o["_standing"] = standing
    # lighting: dim cool overheads, the glow of the wall
    for k, (lx, ly) in enumerate(((-8, -6), (8, -6), (-8, 4), (8, 4), (0, -1))):
        light(f"mc_over{k}", "AREA", (lx, ly, 4.9), (0.75, 0.82, 1.0), o.get("over_e", 140.0), size=3.0)
    light("mc_wallglow", "AREA", (0, 11.0, 2.9), (0.45, 0.6, 1.0), o.get("wall_e", 260.0), size=14.0, size_y=3.0,
          rot=(-90, 0, 0))

    def post(spec, bp, mats, mouth, frames_, cam):
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)])
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if i in o.get("masks", []):
                HP.face_mask(arm, f"m{i}", col=(0.62, 0.74, 0.86) if i != 1 else (0.12, 0.12, 0.14))
        mission_crowd(spec, o, frames_)
    return {"floor": 0.0, "post": post}


def office_chair_mesh():
    """One low-poly swivel chair (seat top 0.5 m, back behind +Y, five-star base) as a mesh, shared by every chair."""
    me = bpy.data.meshes.get("hp_office_chair")
    if me:
        return me
    m = mat("mc_chairm", (0.06, 0.06, 0.07), rough=0.55)
    parts = [box("ch_seat", (0.48, 0.46, 0.07), (0, 0, 0.465), m), box("ch_back", (0.42, 0.05, 0.34), (0, 0.25, 0.74), m),
             box("ch_spine", (0.05, 0.05, 0.3), (0, 0.24, 0.5), m), cyl("ch_post", 0.03, 0.38, (0, 0, 0.24), m, seg=6)]
    for k in range(5):
        a = 2 * math.pi * k / 5
        parts.append(box("ch_leg", (0.05, 0.3, 0.04), (0.15 * math.sin(a), 0.15 * math.cos(a), 0.06), m, rot=(0, 0, -math.degrees(a))))
        parts.append(box("ch_wheel", (0.05, 0.05, 0.05), (0.29 * math.sin(a), 0.29 * math.cos(a), 0.025), m))
    ob = join(parts, "hp_office_chair_src")
    me = ob.data
    me.transform(ob.matrix_world)
    me.name = "hp_office_chair"
    bpy.data.objects.remove(ob, do_unlink=True)
    return me


def chair_for(tag, parent, stand=None, shift=0, slide=0.15, yaw_j=0.0):
    """A swivel chair under a seated person (parented to their root: local +Y is behind them before the root's yaw),
    rolled back `slide` m (on top of the root's own slide) as they stand at frame `stand` (+ their shift)."""
    me = office_chair_mesh()
    ob = bpy.data.objects.new(f"mc_chair_{tag}", me)
    _TL.col().objects.link(ob)
    ob.parent = parent
    ob.matrix_parent_inverse = Matrix()
    ob.location = (0, 0.32, 0)
    ob.rotation_euler = (0, 0, math.radians(yaw_j))
    if stand is not None:
        for f, y, yj in ((stand + shift, 0.32, yaw_j), (stand + shift + 10, 0.32 + slide, yaw_j + 14.0)):
            ob.location = (0, y, 0)
            ob.rotation_euler = (0, 0, math.radians(yj))
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
    return ob


def mission_crowd(spec, o, frames):
    """Rigged controllers: everyone masked, seated at the consoles with their hands on the desk; at touchdown they push
    back, jump up and cheer (arms up, hopping, clapping), out of step with each other. A few stand behind the rows."""
    td = o.get("touchdown", 54)
    roles = roles_of(spec)
    r = random.Random(52)
    seat_srcs = [n for n, ro in roles.items() if ro.startswith("mc_seat")]
    stand_srcs = [n for n, ro in roles.items() if ro.startswith("mc_stand")]
    desk = {"kind": "at", "bone": "Spine02", "off": (0.17, 0.5, -0.1), "hand": "both", "wob": 0.015}
    G = {
        "mc_seat_up": [dict(desk, keys=[[1, 1.0], [td + 1, 1.0], [td + 6, 0.0]]),
                       {"kind": "up", "hz": 2.2, "keys": [[1, 0.0], [td + 6, 0.0], [td + 12, 1.0]]}],
        "mc_seat_clap": [dict(desk, keys=[[1, 1.0], [td + 2, 1.0], [td + 7, 0.0]]),
                         {"kind": "up", "hz": 1.8, "seed": 2, "keys": [[1, 0.0], [td + 7, 0.0], [td + 13, 1.0], [td + 55, 1.0], [td + 62, 0.0]]},
                         {"kind": "clap", "hz": 3.0, "keys": [[1, 0.0], [td + 55, 0.0], [td + 62, 1.0]]}],
        "mc_seat_fist": [dict(desk, keys=[[1, 1.0], [td + 3, 1.0], [td + 8, 0.0]]),
                         {"kind": "fist", "hz": 1.6, "keys": [[1, 0.0], [td + 8, 0.0], [td + 13, 1.0]]},
                         {"kind": "clap", "hz": 2.6, "seed": 1, "keys": [[1, 0.0], [td + 50, 0.0], [td + 58, 1.0]]}],
        "mc_stand_clap": [{"kind": "at", "bone": "Spine02", "off": (0.12, 0.22, -0.12), "hand": "both", "wob": 0.01,
                           "keys": [[1, 1.0], [td, 1.0], [td + 5, 0.0]]},
                          {"kind": "clap", "hz": 3.1, "keys": [[1, 0.0], [td + 3, 0.0], [td + 8, 1.0], [td + 40, 1.0], [td + 46, 0.0]]},
                          {"kind": "up", "hz": 2.0, "keys": [[1, 0.0], [td + 42, 0.0], [td + 48, 1.0]]}],
        "mc_stand_up": [{"kind": "up", "hz": 2.4, "seed": 4, "keys": [[1, 0.0], [td + 2, 0.0], [td + 8, 1.0]]}],
    }
    buckets = {n: [] for n in seat_srcs}
    taken = [tuple(spec["extras"][int(n[5:])]["pos"][:2]) for n in seat_srcs]
    for (x, y, ri) in o["_seats"]:
        if any(math.hypot(x - tx, y - ty) < 0.4 for tx, ty in taken):
            continue
        n = seat_srcs[r.randrange(len(seat_srcs))]
        buckets[n].append({"pos": (x, y), "yaw": r.uniform(-8, 8), "shift": r.randint(-3, 9), "scale": r.uniform(0.94, 1.05)})
    sb = {n: [] for n in stand_srcs}
    taken_s = [tuple(spec["extras"][int(n[5:])]["pos"][:2]) for n in stand_srcs]
    for (x, y, ri) in o["_standing"]:
        if any(math.hypot(x - tx, y - ty) < 0.5 for tx, ty in taken_s):
            continue
        n = stand_srcs[r.randrange(len(stand_srcs))]
        sb[n].append({"pos": (x, y), "yaw": r.uniform(-25, 25), "shift": r.randint(-4, 8), "scale": r.uniform(0.94, 1.05)})
    plan = {}
    mask_cols = [(0.62, 0.74, 0.86), (0.1, 0.1, 0.12), (0.85, 0.85, 0.86)]
    for i, n in enumerate(seat_srcs + stand_srcs):
        ro = roles[n]
        plan[n] = {"gestures": G[ro], "props": [("mask", {"col": mask_cols[i % 3]})], "outfits": 7,
                   "clones": buckets.get(n) or sb.get(n), "seed": 300 + 13 * i,
                   "outfit_fn": (lambda rr, v: dict(v, top=rr.choice([(0.08, 0.12, 0.32), (0.75, 0.75, 0.74), (0.12, 0.12, 0.13),
                                                                      (0.3, 0.42, 0.6), (0.55, 0.12, 0.1), v["top"]])))}
    made = HP.crowd(spec, plan, frames)
    ppl = HP.people()
    for n in seat_srcs:
        root = ppl[n][0]
        chair_for(f"{n}_src", root, td + 2)
        for k, (cr, a2, objs) in enumerate(made.get(n, [])):
            chair_for(f"{n}_{k}", cr, td + 2, buckets[n][k]["shift"], yaw_j=r.uniform(-10, 10))


# ================================================================================================ BLACK HOLE
def set_press(o):
    """10 April 2019, a press conference, just after 9 AM: rows of seated reporters, a panel on a stage, the title on
    the big screen - then the first picture of a black hole comes up, a blurry orange ring on black. Applause; the
    photographers' flashes go off all round the room."""
    frames = _frames()
    rv = o.get("reveal", 45)
    world((0.06, 0.06, 0.08), 0.35)
    wallm = mat("pr_wall", (0.12, 0.12, 0.14), tex="wall_office.png", tile=3.0, rough=0.85)
    slab("pr_floor", -14, 14, -15, 17, -0.1, 0.0, mat("pr_carpet", (0.2, 0.18, 0.2), tex="carpet_office.png", tile=1.5))
    slab("pr_ceiling", -14, 14, -15, 17, 6.0, 6.2, mat("pr_ceil", (0.25, 0.25, 0.27), tex="ceiling_tile.png", tile=1.2))
    slab("pr_wall_f", -14, 14, 16.0, 16.3, 0, 6.2, wallm)
    slab("pr_wall_b", -14, 14, -15.3, -15.0, 0, 6.2, wallm)
    slab("pr_wall_l", -14.3, -14, -15, 17, 0, 6.2, wallm)
    slab("pr_wall_r", 14, 14.3, -15, 17, 0, 6.2, wallm)
    # stage, backdrop, screen, panel
    slab("pr_stage", -10, 10, 9.5, 16, 0, 0.6, mat("pr_stagem", (0.08, 0.08, 0.1), rough=0.6))
    bd = mat("pr_backdrop", tex="hi_backdrop.png", uv_fixed=True, tex_emit=True, emit_strength=0.25, rough=0.8)
    quad("pr_backdrop", 16.0, 5.4, (0, 15.95, 3.3), bd)
    cell_screen("pr_screen", "hi_slide_bh.png", 2, [[0, 0], [rv, 1]], 6.4, 4.8, (0, 15.85, 3.6),
                strength=o.get("screen_s", 1.6))
    cloth = mat("pr_cloth", (0.05, 0.08, 0.2), rough=0.9)
    slab("pr_table", -5.5, 5.5, 11.6, 12.4, 0.6, 1.36, cloth)
    plate = mat("pr_plate", (0.9, 0.9, 0.88))
    blk = mat("pr_chair", (0.1, 0.1, 0.12), rough=0.6)
    panel = []
    for k, px in enumerate((-4.2, -1.4, 1.4, 4.2)):
        box(f"pr_plate{k}", (0.5, 0.05, 0.12), (px - 0.15, 11.62, 1.42), plate)
        # a microphone on its stand in front of each place, a water glass
        cyl(f"pr_mic{k}", 0.008, 0.32, (px + 0.25, 11.75, 1.52), blk, seg=4, rot=(-25, 0, 0))
        cyl(f"pr_glass{k}", 0.03, 0.1, (px - 0.3, 11.85, 1.41), mat("pr_glassm", (0.7, 0.75, 0.8), rough=0.1, alpha=0.4), seg=8)
        panel.append((px, 12.95, 0.72))
        # the panellist's chair behind the table (a seated person's root is at their feet, 0.32 m in front of the seat)
        box(f"pr_pchair{k}", (0.5, 0.48, 0.06), (px, 13.27, 0.72 + 0.47), blk)
        box(f"pr_pchairb{k}", (0.5, 0.05, 0.6), (px, 13.53, 0.72 + 0.8), blk)
        box(f"pr_pchairp{k}", (0.06, 0.06, 0.59), (px, 13.27, 0.6 + 0.3), blk)
    slab("pr_lectern", -8.4, -7.6, 11.0, 11.6, 0.6, 1.8, mat("pr_lect", (0.3, 0.22, 0.15), rough=0.5))
    o["_panel"] = panel
    o["_speaker"] = (-8.0, 12.05, 0.6)
    # rows of chairs for the seated reporters (backs to us); the people (rigged, cloned in post) sit in them
    chair = blk
    seat_h = o.get("seat_h", 0.5)
    seats = []
    rng = random.Random(61)
    for ri, y in enumerate(np.arange(5.5, -9.0, -1.15)):
        for k in range(16):
            x = -9.0 + k * 1.0 + (1.6 if k >= 8 else 0.0) - 0.8
            # seat, back and legs (a seated person's root is at their feet, 0.32 m in front of the seat's centre)
            box(f"pr_chair{ri}_{k}", (0.5, 0.48, 0.06), (x, y, seat_h - 0.03), chair)
            box(f"pr_chairb{ri}_{k}", (0.48, 0.04, 0.34), (x, y - 0.26, seat_h + 0.21), chair)
            for lx in (-0.22, 0.22):
                box(f"pr_chairl{ri}_{k}", (0.03, 0.03, seat_h), (x + lx, y + 0.2, seat_h / 2), chair)
                box(f"pr_chairl{ri}_{k}", (0.03, 0.03, seat_h + 0.38), (x + lx, y - 0.26, (seat_h + 0.38) / 2), chair)
            if rng.random() < o.get("fill", 0.86):
                seats.append((x, y + o.get("seat_dy", 0.32), ri, k))
    o["_seats"] = seats
    snappers = []
    for k, (sx, sy) in enumerate(o.get("snappers", [(-12.5, 6.0), (-12.8, 1.0), (12.6, 4.0), (12.4, -1.0), (-6.5, 8.6),
                                                     (-3.0, 8.9), (2.5, 8.7), (6.0, 8.5), (-12.6, -5.0), (12.7, -6.0)])):
        # face the panel: a person faces -Y before yaw, so yaw = atan2(dx, -dy) toward it
        dx, dy = -sx, 12.0 - sy
        yaw = math.degrees(math.atan2(dx, -dy)) if abs(sx) > 8 else 180.0
        snappers.append({"pos": (sx, sy, 0.0), "yaw": yaw, "fwd": (dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)) if abs(sx) > 8 else (0.0, 1.0)})
    o["_snappers"] = snappers
    tvm = mat("pr_tv", (0.04, 0.04, 0.05), rough=0.4)
    for k, tx in enumerate((-6.0, -2.5, 5.5)):
        box(f"pr_tvcam{k}", (0.35, 0.7, 0.35), (tx, -11.2, 1.75), tvm)
        for j in range(3):
            ang = 2 * math.pi * j / 3
            lg = cyl(f"pr_tvleg{k}{j}", 0.02, 1.6, (tx + 0.25 * math.cos(ang), -11.2 + 0.25 * math.sin(ang), 0.8), tvm, seg=4)
    # flashes: photographers' strobes after the reveal (a white pop and a room-filling light for a frame or two)
    fm_r = random.Random(71)
    for k, sp in enumerate(snappers):
        x, y, _ = sp["pos"]
        fx_, fy_ = sp["fwd"]
        fl_m = emit_mat(f"pr_flash{k}", (1.0, 1.0, 1.0), 1.0)
        es = emit_sock(fl_m)
        # the speedlight on the camera held up at arm's length (the photographer is a rigged clone, built in post)
        fb = box(f"pr_flash{k}", (0.065, 0.03, 0.05), (x + fx_ * o.get("flash_fwd", 0.42), y + fy_ * o.get("flash_fwd", 0.42),
                                                       o.get("flash_z", 1.93)), fl_m, rot=(0, 0, math.degrees(math.atan2(fx_, -fy_))))
        no_shadow(fb)
        ll = light(f"pr_flashl{k}", "POINT", (x + fx_ * 0.6, y + fy_ * 0.6, 2.0), (1.0, 0.98, 0.95), 1.0, size=0.1)
        ll.data.energy = 0.0
        ll.data.keyframe_insert("energy", frame=0)
        es.default_value = 0.0
        es.keyframe_insert("default_value", frame=0)
        times = sorted(set(int(rv + 6 + fm_r.uniform(0, frames - rv - 10)) for _ in range(o.get("pops", 4))))
        for t in times:
            for f, e in ((t - 1, 0.0), (t, 1.0), (t + 1, 0.25), (t + 2, 0.0)):
                es.default_value = 60.0 * e
                es.keyframe_insert("default_value", frame=f)
                ll.data.energy = o.get("flash_e", 2500.0) * e * _TL.LIGHT_SCALE
                ll.data.keyframe_insert("energy", frame=f)
        _interp(ll.data, "CONSTANT")
        _interp(fl_m.node_tree, "CONSTANT")
    o["_flash_frames"] = True
    # room light: soft overheads, a stage wash
    for k, (lx, ly) in enumerate(((-7, -8), (7, -8), (-7, 0), (7, 0), (0, 6))):
        light(f"pr_over{k}", "AREA", (lx, ly, 5.9), (1.0, 0.95, 0.88), o.get("over_e", 180.0), size=3.0)
    light("pr_stage_wash", "SPOT", (0, 4.0, 5.6), (1.0, 0.92, 0.8), o.get("stage_e", 2200.0), size=0.5, rot=(55, 0, 0),
          spot=60)
    # a soft key on the panel from the front of the stage (press-conference lighting), so they don't vanish against the
    # black of the screen behind them
    light("pr_panel_key", "AREA", (0, 9.2, 3.6), (1.0, 0.95, 0.88), o.get("panel_e", 900.0), size=8.0, size_y=1.5, rot=(62, 0, 0))

    def post(spec, bp, mats, mouth, frames_, cam):
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if str(i) in o.get("recolor", {}):
                recolor(meshes, o["recolor"][str(i)])
        for i, (arm, meshes) in enumerate(characters()[:3]):
            if i in o.get("phones", []):
                phone_in_hand(arm, f"p{i}", screen_col=(0.9, 0.6, 0.35), strength=1.5, f=o.get("phone_f", 60))
        press_crowd(spec, o, frames_)
    return {"floor": 0.0, "post": post}


def press_crowd(spec, o, frames):
    """The rigged audience: reporters in every filled seat (sitting, then applauding or holding phones up to film the
    picture once it is shown), photographers along the walls and in front of the stage, the panel and the speaker."""
    rv = o.get("reveal", 45)
    roles = roles_of(spec)
    r = random.Random(81)
    seat_srcs = [n for n, ro in roles.items() if ro.startswith("seat")]
    G = {
        "seat_clap": [{"kind": "clap", "hz": 3.2, "keys": [[1, 0.0], [rv + 8, 0.0], [rv + 13, 1.0], [rv + 70, 1.0], [rv + 82, 0.0]]}],
        "seat_clap2": [{"kind": "clap", "hz": 2.7, "seed": 2, "lift": 0.05,
                        "keys": [[1, 0.0], [rv + 10, 0.0], [rv + 15, 1.0], [rv + 60, 1.0], [rv + 74, 0.0]]}],
        "seat_film": [{"kind": "film", "hand": "R", "lift": 0.12, "keys": [[1, 0.0], [rv + 4, 0.0], [rv + 16, 1.0]]}],
        "seat_film2": [{"kind": "film", "hand": "both", "lift": 0.1, "seed": 3, "keys": [[1, 0.0], [rv + 8, 0.0], [rv + 20, 1.0]]}],
        "seat_idle": [],
        "snapper": [{"kind": "at", "off": (0.07, 0.3, 0.2), "off_l": (-0.07, 0.36, 0.2), "hand": "both", "wob": 0.01,
                     "keys": [[1, 0.0], [rv - 5, 0.0], [rv + 4, 1.0]]}],
        "panel": [],
        "speaker": [{"kind": "at", "off": (0.2, 0.32, -0.38), "hand": "R", "wob": 0.04, "keys": [[1, 0.0], [20, 1.0], [rv, 1.0], [rv + 15, 0.3]]}],
    }
    plan = {}
    taken = [tuple(spec["extras"][int(n[5:])]["pos"][:2]) for n in seat_srcs]
    free = [s_ for s_ in o["_seats"] if all(math.hypot(s_[0] - tx, s_[1] - ty) > 0.4 for tx, ty in taken)]
    w = {"seat_clap": 5, "seat_clap2": 4, "seat_film": 2, "seat_film2": 1.5, "seat_idle": 1}
    buckets = {n: [] for n in seat_srcs}
    for (x, y, ri, k) in free:
        tot = sum(w.get(roles[n], 1) for n in seat_srcs)
        q = r.uniform(0, tot)
        for n in seat_srcs:
            q -= w.get(roles[n], 1)
            if q <= 0:
                break
        buckets[n].append({"pos": (x, y), "yaw": r.uniform(-6, 6), "shift": r.randint(-9, 9), "scale": r.uniform(0.93, 1.05)})
    for n in seat_srcs:
        ro = roles[n]
        props = [("phone", {"f": rv + 30, "screen": (0.85, 0.6, 0.35), "strength": 1.4, "landscape": ro == "seat_film2"})] if "film" in ro else []
        plan[n] = {"gestures": G[ro], "props": props, "outfits": 7, "clones": buckets[n], "seed": 101 + 17 * int(n[5:])}
    for n, ro in roles.items():
        if ro == "snapper":
            sn = o["_snappers"]
            y0 = spec["extras"][int(n[5:])]["yaw"]
            plan[n] = {"gestures": G[ro], "props": [("camera", {"f": rv + 20})], "outfits": 5, "seed": 7,
                       "clones": [{"pos": sp["pos"][:2], "yaw": sp["yaw"] - y0, "shift": r.randint(-4, 4)} for sp in sn[1:]]}
            src_pos = tuple(spec["extras"][int(n[5:])]["pos"][:2])
            if math.hypot(src_pos[0] - sn[0]["pos"][0], src_pos[1] - sn[0]["pos"][1]) > 0.3:
                print("press_crowd: snapper source not at the first snapper spot", src_pos)
        elif ro == "panel":
            plan[n] = {"gestures": [], "outfits": 4, "outfit_style": "smart", "seed": 9,
                       "clones": [{"pos": p[:2], "shift": r.randint(-40, 40)} for p in o["_panel"][1:]]}
        elif ro == "speaker":
            plan[n] = {"gestures": G[ro], "outfits": 1, "outfit_style": "smart", "self_var": 0, "seed": 11}
    HP.crowd(spec, plan, frames)


def rig_crowd(spec, frames, spots, G, P=None, W=None, seed=0, outfit_fn=None, shift=(-8, 8), outfits=7, style="casual",
              self_var=None):
    """Fill `spots` with clones of the spec's role-tagged sources. A role is "<kind>:<name>" (e.g. "stand:film",
    "sit:idle"); spots are {"pos": (x, y[, z]), "yaw": world yaw (deg, a person faces -Y at 0), "kind": kind}, and each
    gets a source of its kind (weighted by W[name]). G[name] = gestures, P[name] = props. Spots on top of a source are
    skipped. Returns (made, buckets) as HP.crowd and the per-source clone items."""
    roles = roles_of(spec)
    r = random.Random(seed)
    srcs = {n: ro.split(":", 1) for n, ro in roles.items() if ":" in ro}
    # standing people keep their arms easy at their sides whenever no gesture needs them (the clips' own arms wave about)
    relax = {"kind": "relax", "base": True, "keys": [[1, 1.0]]}
    G = {k: (v if any(g.get("base") for g in v) else v + [dict(relax, seed=len(k), pockets=(len(k) % 3 == 0))]) for k, v in G.items()}
    for n, (kd, nm) in srcs.items():
        if kd == "stand" and nm not in G:
            G[nm] = [dict(relax, seed=len(nm))]
    pos0 = {n: spec["extras"][int(n[5:])]["pos"] for n in srcs}
    yaw0 = {n: spec["extras"][int(n[5:])].get("yaw", 0.0) for n in srcs}
    buckets = {n: [] for n in srcs}
    W = W or {}
    for sp in spots:
        p_ = sp["pos"]
        if any(math.hypot(p_[0] - q[0], p_[1] - q[1]) < 0.62 for q in pos0.values()):
            continue
        cands = [n for n, (kd, nm) in srcs.items() if kd == sp.get("kind", "stand") and W.get(nm, 1.0) > 0]
        if not cands:
            continue
        tot = sum(W.get(srcs[n][1], 1.0) for n in cands)
        q = r.uniform(0, tot)
        for n in cands:
            q -= W.get(srcs[n][1], 1.0)
            if q <= 0:
                break
        it = {"pos": tuple(p_), "yaw": sp.get("yaw", yaw0[n]) - yaw0[n], "shift": sp.get("shift", r.randint(*shift)),
              "scale": sp.get("scale", r.uniform(0.93, 1.06))}
        for k_ in ("path", "yaw_keys", "var"):
            if k_ in sp:
                it[k_] = sp[k_]
        buckets[n].append(it)
    plan = {}
    for i, (n, (kd, nm)) in enumerate(srcs.items()):
        gs = G.get(nm, []) if kd == "stand" else [g for g in G.get(nm, []) if not g.get("base")]
        plan[n] = {"gestures": gs, "props": (P or {}).get(nm, []), "outfits": outfits, "outfit_style": style,
                   "clones": buckets[n], "seed": seed * 7 + 31 * i, "outfit_fn": outfit_fn, "self_var": self_var}
    return HP.crowd(spec, plan, frames), buckets


def roles_of(spec):
    """{"extraN": role} for the spec's extras that carry a "role" (the sources the crowd is cloned from)."""
    return {f"extra{i}": ex["role"] for i, ex in enumerate(spec.get("extras", [])) if ex.get("role")}


SETS = {
    "hi_notredame": set_notredame,
    "hi_harbour": set_harbour,
    "hi_stadium": set_kickoff,
    "hi_coliseum": set_losangeles,
    "hi_riverbank": set_liftoff,
    "hi_beach": set_redsky,
    "hi_terrace": set_eclipse,
    "hi_temple": set_luxor,
    "hi_hilltop": set_apophis,
    "hi_canal": set_suez,
    "hi_mission": set_mission,
    "hi_pressroom": set_press,
}
