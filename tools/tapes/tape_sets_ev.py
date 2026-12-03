"""Sets for the event tapes (1997 camcorder): news and plague events. Registered in tape_sets.py.

Fourteen places, one per event: a baggage reclaim (the first case abroad), a living room watching the bulletin, a
departures hall going dark, a BSL-4 suite through its observation glass, an overflowing hospital corridor, a riot seen
from a flat window, an abandoned ministry office, an ice rink used as a mortuary, a vaccination clinic, a kitchen at dawn
with nobody left, a side room where the first patient dies, a polar station radio room, a trial unit where the results
come in, and an empty motorway at dusk.

Same conventions as tape_sets.py (metres, floor z=0). Anything that follows a character's bones or must face the camera
(suit hoods, a syringe, flames, smoke) is built in the "post" callable a builder returns in its anchors: tape_scene runs it
once the people and the camera exist, after the flicker pass, so anything animated there is keyed here.
All text in shot is made up (textures from make_textures_ev.py, prefixed evs_).
"""

import math
import random

import bpy
from mathutils import Vector

import dress_modern as DM
import tape_lib as _TL
import tape_sets as S
from tape_lib import FLICKER, ball, box, cyl, fluoro, lamp, light, mat, quad, room, slab, world


# ================================================================================================ toolkit
def NF():
    return _TL.FRAMES


def interp(idblock, kind="LINEAR", contains=None):
    """Set the interpolation of an ID's keys (an object, light data, node tree), optionally only matching data paths."""
    ad = getattr(idblock, "animation_data", None)
    if not ad or not ad.action:
        return
    for fc in _TL._fcurves(ad.action):
        if contains and contains not in fc.data_path:
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = kind


def visible(ob, spans):
    """Key render visibility: shown only inside the [f0, f1) spans."""
    last = None
    for f in range(0, NF() + 2):
        on = any(a <= f < b for a, b in spans)
        if on != last:
            ob.hide_render = not on
            ob.keyframe_insert("hide_render", frame=f)
            last = on


def tex_mat(name, tex, emit=0.0, rough=0.6, alpha=False):
    return mat(name, tex=tex, uv_fixed=True, rough=rough, tex_emit=emit > 0, emit_strength=emit, tex_alpha=alpha,
               clip=False)


def cells_mat(name, tex, n, cuts, emit=1.6):
    """Emissive screen showing one of n side-by-side cells of a texture; cuts = [(frame, cell), ...]."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = _TL.image(tex)
    tn.interpolation = "Closest"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / n, 1.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = emit
    bsdf.inputs["Roughness"].default_value = 0.15
    loc = mp.inputs["Location"]
    for f, c in [(0, cuts[0][1])] + list(cuts):
        loc.default_value = (c / n, 0.0, 0.0)
        loc.keyframe_insert("default_value", frame=f)
    interp(nt, "CONSTANT")
    return m


def scroll_mat(name, tex, speed, emit=0.0, rough=0.6, axis=0, alpha=False, scale=(1.0, 1.0)):
    """Texture scrolling across its quad at `speed` UV units per second (a conveyor belt, falling snow, a trace)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = _TL.image(tex)
    tn.interpolation = "Closest"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale[0], scale[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tn.inputs["Vector"])
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    if emit > 0:
        nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(tn.outputs["Alpha"], bsdf.inputs["Alpha"])
        m.surface_render_method = "BLENDED"
        m.use_backface_culling = False
    bsdf.inputs["Roughness"].default_value = rough
    loc = mp.inputs["Location"]
    for f in (0, NF() + 1):
        v = [0.0, 0.0, 0.0]
        v[axis] = speed * f / 30.0
        loc.default_value = v
        loc.keyframe_insert("default_value", frame=f)
    interp(nt, "LINEAR")
    return m


def seq_mat(name, dirname, nframes, emit=3.0, start=1, cyclic=False):
    """Emissive image sequence (a monitor read-out) whose first image shows at scene frame `start`."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tn = nt.nodes.new("ShaderNodeTexImage")
    img = _TL.image(f"{dirname}/0001.png")
    img.source = "SEQUENCE"
    tn.image = img
    tn.interpolation = "Closest"
    iu = tn.image_user
    iu.frame_duration = nframes
    iu.frame_start = start
    iu.frame_offset = 0
    iu.use_auto_refresh = True
    iu.use_cyclic = cyclic
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = emit
    bsdf.inputs["Roughness"].default_value = 0.2
    return m


def key_emit(m, seq):
    """Key a material's emission strength: seq = [(frame, strength), ...] (constant steps)."""
    es = _TL.emission_socket(m)
    for f, v in seq:
        es.default_value = v
        es.keyframe_insert("default_value", frame=f)
    interp(m.node_tree, "CONSTANT")


def key_energy(lo, seq, kind="LINEAR"):
    for f, v in seq:
        lo.data.energy = v * _TL.LIGHT_SCALE
        lo.data.keyframe_insert("energy", frame=f)
    interp(lo.data, kind)


def pivot(name, loc, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    _TL.col().objects.link(e)
    e.location = loc
    e.rotation_euler = [math.radians(a) for a in rot]
    return e


def parent_keep(ob, par):
    mw = ob.matrix_world.copy()
    ob.parent = par
    ob.matrix_parent_inverse = par.matrix_world.inverted()
    ob.matrix_world = mw


def soften(obs, w=0.03, seg=2, smooth=True):
    """Round off hand-built boxes (a bevel modifier, smooth-shaded with sharp edges kept) so luggage, cars and lorries
    stop reading as raw cubes next to the rigged characters."""
    for ob in (obs if isinstance(obs, (list, tuple)) else [obs]):
        if ob is None or ob.type != "MESH":
            continue
        md = ob.modifiers.new("soften", "BEVEL")
        md.width = w
        md.segments = seg
        md.limit_method = "ANGLE"
        md.harden_normals = False
        if smooth:
            for p_ in ob.data.polygons:
                p_.use_smooth = True
            try:
                ob.data.set_sharp_from_angle(angle=math.radians(50))
            except Exception:
                pass
    return obs


def crt_case(fr, z, size, m, glow=8.0, glow_col=(0.7, 0.78, 1.0), flicker=0.3, name="ev_tv"):
    """A chunky CRT TV (like dress_modern.wall_tv) with screen material m on a bulged quad. fr: frame at the TV's
    centre, local -Y = screen side. Returns the glow light (it flickers with the picture)."""
    case = DM.C("tvcase2", (0.13, 0.13, 0.14), rough=0.45)
    bez = DM.C("tvbezel", (0.035, 0.035, 0.04), rough=0.35)
    W, H, D = size, size * 0.8, size * 0.66
    fr.box(f"{name}_case", (W, D, H), 0, 0, z, case)
    fr.box(f"{name}_back", (W * 0.7, size * 0.4, H * 0.72), 0, D / 2 + size * 0.18, z + 0.01, case)
    yb = -D / 2 - 0.012
    fr.box(f"{name}_bezel", (W + 0.01, 0.024, H + 0.01), 0, yb, z, bez)
    sw, sh = W * 0.76, W * 0.57
    zc = z + H * 0.06
    DM.bulge_quad(f"{name}_screen", sw, sh, 0.02, fr.p(0, yb - 0.013, zc), m, (90, 0, fr.yaw), 0.0, 1.0)
    zb = z - H / 2 + 0.035
    lip = DM.C("tvlip", (0.2, 0.2, 0.21), rough=0.4)
    for k in range(4):
        fr.box(f"{name}_btn", (0.02, 0.008, 0.012), -0.07 + k * 0.03, yb - 0.014, zb, lip)
    fr.ball(f"{name}_led", 0.006, sw / 2 - 0.02, yb - 0.013, zb,
            DM.C("led_red", (1, 0.1, 0.05), emit=(1, 0.1, 0.05), emit_strength=6.0))
    lo = light(f"{name}_glow", "AREA", fr.p(0, yb - 0.3, zc), glow_col, glow, size=size * 0.8, rot=(-90, 0, fr.yaw),
               shadow=False)
    if flicker:
        FLICKER.append((lo, m, glow * _TL.LIGHT_SCALE, "tv", flicker, 5))
    return lo


def suitcase_flat(x, y, z, yaw, colr, size=(0.66, 0.46, 0.22), name="ev_case", strap=None):
    """A hard suitcase lying flat (on a belt): shell, a darker seam, handle; optionally a bright luggage strap."""
    m = mat(f"case_{colr}", colr, rough=0.45, spec=0.5)
    f = DM.F(x, y, z, yaw)
    obs = [f.box(name, size, 0, 0, size[2] / 2, m),
           f.box(f"{name}_seam", (size[0] + 0.01, size[1] + 0.01, 0.025), 0, 0, size[2] * 0.55,
                 DM.C("case_seam", (0.08, 0.08, 0.08), rough=0.5)),
           f.box(f"{name}_h", (0.2, 0.03, 0.025), 0, -size[1] / 2 - 0.015, size[2] * 0.6,
                 DM.C("case_h", (0.06, 0.06, 0.06), rough=0.5))]
    soften(obs[0], min(0.05, size[2] * 0.22), 3)
    soften(obs[1], 0.008, 1)
    if strap:
        obs.append(f.box(f"{name}_strap", (0.06, size[1] + 0.014, size[2] + 0.014), size[0] * 0.2, 0, size[2] / 2,
                         mat(f"strap_{tuple(strap)}", tuple(strap), rough=0.7)))
    return obs


def holdall(x, y, z, yaw, colr, name="ev_bag", s=1.0):
    m = mat(f"bag_{colr}", colr, rough=0.9)
    f = DM.F(x, y, z, yaw)
    return [f.cyl(name, 0.16 * s, 0.6 * s, 0, 0, 0.15 * s, m, seg=10, rot=(0, 90, 0)),
            f.box(f"{name}_strap", (0.04, 0.3 * s, 0.012), -0.12 * s, 0, 0.31 * s, DM.C("strap", (0.05, 0.05, 0.05), rough=0.6)),
            f.box(f"{name}_strap", (0.04, 0.3 * s, 0.012), 0.12 * s, 0, 0.31 * s, DM.C("strap", (0.05, 0.05, 0.05), rough=0.6))]


def bag_trolley(x, y, yaw=0.0, n=1):
    """Airport luggage trolleys, nested."""
    fr = DM.C("trolley", (0.62, 0.64, 0.66), rough=0.35, metal=0.7)
    for k in range(n):
        f = DM.F(x, y, 0, yaw)
        dy = k * 0.22
        f.box("ev_trol_deck", (0.55, 0.85, 0.03), 0, dy, 0.2, fr)
        f.box("ev_trol_back", (0.55, 0.03, 0.75), 0, dy + 0.42, 0.55, fr)
        f.box("ev_trol_bar", (0.6, 0.04, 0.04), 0, dy + 0.5, 1.0, DM.C("trolley_bar", (0.7, 0.1, 0.08), rough=0.4))
        for s in (-1, 1):
            f.box("ev_trol_side", (0.025, 0.9, 0.025), s * 0.27, dy, 0.42, fr)
            f.cyl("ev_trol_wheel", 0.07, 0.04, s * 0.22, dy - 0.35, 0.07, DM.M_black(), seg=8, rot=(0, 90, 0))
            f.cyl("ev_trol_wheel", 0.1, 0.04, s * 0.25, dy + 0.38, 0.1, DM.M_black(), seg=8, rot=(0, 90, 0))


def car(x, y, yaw=0.0, colr=(0.5, 0.1, 0.1), burnt=False, doors=(), lights=False, police=False, boot=False,
        name="ev_car", scale=1.0):
    """Low-poly 90s saloon along local Y (front at local -Y). doors: subset of ('fl', 'fr', 'rl', 'rr') left open."""
    f = DM.F(x, y, 0, yaw)
    s = scale
    if burnt:
        body = DM.C("car_burnt", (0.07, 0.06, 0.055), rough=0.95)
        rust = DM.C("car_rust", (0.28, 0.13, 0.07), rough=0.95)
    else:
        body = mat(f"car_{colr}", colr, rough=0.3, metal=0.35, spec=0.7)
        rust = body
    glass = DM.C("car_glass", (0.03, 0.035, 0.04), rough=0.08, spec=0.9) if not burnt else DM.C("car_void", (0.01, 0.01, 0.01), rough=1.0)
    trim = DM.C("car_trim", (0.05, 0.05, 0.05), rough=0.5)
    zl = 0.0 if not burnt else -0.12
    obs = []
    obs.append(f.box(f"{name}_body", (1.72 * s, 4.25 * s, 0.6 * s), 0, 0, (0.55 + zl) * s, body))
    obs.append(f.box(f"{name}_sill", (1.74 * s, 4.27 * s, 0.12 * s), 0, 0, (0.3 + zl) * s, trim if not burnt else rust))
    obs.append(f.box(f"{name}_cabin", (1.52 * s, 2.05 * s, 0.5 * s), 0, 0.2 * s, (1.08 + zl) * s, rust))
    # glass: windscreen, rear screen, side windows (dark), roof on top of the cabin
    obs.append(f.box(f"{name}_ws", (1.46 * s, 0.05 * s, 0.5 * s), 0, -0.84 * s, (1.06 + zl) * s, glass, rot=(-35, 0, 0)))
    obs.append(f.box(f"{name}_rs", (1.46 * s, 0.05 * s, 0.46 * s), 0, 1.24 * s, (1.05 + zl) * s, glass, rot=(30, 0, 0)))
    for sd in (-1, 1):
        obs.append(f.box(f"{name}_sw", (0.02 * s, 1.8 * s, 0.36 * s), sd * 0.765 * s, 0.2 * s, (1.1 + zl) * s, glass))
    if not burnt:
        for sd in (-1, 1):
            for dy in (-1.3, 1.35):
                obs.append(f.cyl(f"{name}_tyre", 0.32 * s, 0.22 * s, sd * 0.78 * s, dy * s, 0.32 * s, DM.C("tyre", (0.03, 0.03, 0.03), rough=0.8),
                                 seg=16, rot=(0, 90, 0)))
                obs.append(f.cyl(f"{name}_hub", 0.17 * s, 0.23 * s, sd * 0.78 * s, dy * s, 0.32 * s, DM.C("hub", (0.5, 0.5, 0.52), rough=0.4, metal=0.6),
                                 seg=8, rot=(0, 90, 0)))
        hl = DM.C("headlamp_on", (1, 1, 0.9), emit=(1.0, 0.95, 0.8), emit_strength=5.0) if lights else DM.C("headlamp", (0.75, 0.75, 0.7), rough=0.2)
        tl = DM.C("taillamp", (0.5, 0.03, 0.02), rough=0.3)
        for sd in (-1, 1):
            obs.append(f.box(f"{name}_hl", (0.4 * s, 0.02 * s, 0.14 * s), sd * 0.6 * s, -2.13 * s, 0.68 * s, hl))
            obs.append(f.box(f"{name}_tl", (0.36 * s, 0.02 * s, 0.14 * s), sd * 0.62 * s, 2.13 * s, 0.7 * s, tl))
        obs.append(f.box(f"{name}_grille", (0.7 * s, 0.02 * s, 0.14 * s), 0, -2.13 * s, 0.66 * s, trim))
        obs.append(f.box(f"{name}_bumper", (1.74 * s, 0.1 * s, 0.14 * s), 0, -2.15 * s, 0.4 * s, trim))
        obs.append(f.box(f"{name}_bumper", (1.74 * s, 0.1 * s, 0.14 * s), 0, 2.15 * s, 0.4 * s, trim))
    else:
        for sd in (-1, 1):
            for dy in (-1.3, 1.35):
                obs.append(f.cyl(f"{name}_rim", 0.22 * s, 0.1 * s, sd * 0.74 * s, dy * s, 0.16 * s, rust, seg=8, rot=(0, 90, 0)))
    for ob in obs:
        nm = ob.name
        if any(k in nm for k in ("_body", "_cabin")):
            soften(ob, 0.13 * s, 3)
        elif any(k in nm for k in ("_sill", "_bumper", "_ws", "_rs", "_sw", "_hl", "_tl", "_grille")):
            soften(ob, 0.02 * s, 1)
    # open doors swing out from their front hinges
    for d in doors:
        sd = -1 if d[1] == "l" else 1
        hy = (-0.75 if d[0] == "f" else 0.35) * s
        a = 55.0 if d[0] == "f" else 48.0
        ln = 1.05 * s
        ang = math.radians(a) * sd
        cx = sd * 0.86 * s + math.sin(ang) * ln / 2
        cy = hy + math.cos(ang) * ln / 2
        obs.append(f.box(f"{name}_door", (0.06 * s, ln, 0.62 * s), cx, cy, (0.6 + zl) * s, body, rot=(0, 0, -math.degrees(ang))))
        cx2 = sd * 0.86 * s + math.sin(ang) * ln / 2 + sd * 0.0
        obs.append(f.box(f"{name}_door_win", (0.03 * s, ln * 0.85, 0.36 * s), cx2, cy, (1.1 + zl) * s, glass, rot=(0, 0, -math.degrees(ang))))
        # the dark cabin inside shows through the open door
        obs.append(f.box(f"{name}_seat", (0.5 * s, 0.5 * s, 0.4 * s), sd * 0.4 * s, hy + 0.55 * s, (0.65 + zl) * s, DM.C("car_seat", (0.12, 0.11, 0.1), rough=0.9)))
    if boot:
        obs.append(f.box(f"{name}_bootlid", (1.5 * s, 0.9 * s, 0.05 * s), 0, 2.0 * s, 1.25 * s, body, rot=(-70, 0, 0)))
    if police:
        for sd in (-1, 1):
            q = quad(f"{name}_livery", 3.6 * s, 0.32 * s, f.p(sd * 0.865 * s, 0, 0.6 * s), tex_mat("ev_police_side", "evs_police_side.png", rough=0.4),
                     rot=(90, 0, f.yaw + (90 if sd > 0 else -90)))
            obs.append(q)
    return obs, f


def police_lights(f, z, period=16, energy=900.0, name="ev_beacon"):
    """Light bar on a police car roof: blue / red lamps blinking in turn and two spots sweeping round on a turntable."""
    blue = DM.C("beacon_blue", (0.1, 0.2, 1.0), emit=(0.1, 0.25, 1.0), emit_strength=14.0)
    red = DM.C("beacon_red", (1.0, 0.05, 0.03), emit=(1.0, 0.06, 0.03), emit_strength=14.0)
    f.box(f"{name}_bar", (1.2, 0.25, 0.08), 0, 0.2, z, DM.M_black())
    f.box(f"{name}_b", (0.5, 0.24, 0.12), -0.3, 0.2, z + 0.09, blue)
    f.box(f"{name}_r", (0.5, 0.24, 0.12), 0.3, 0.2, z + 0.09, red)
    DM.blink(blue, period, 0.5)
    es = _TL.emission_socket(red)
    on = es.default_value
    last = None
    for fr in range(0, NF() + 2):
        st = ((fr + period // 2) % period) < period * 0.5
        if st != last:
            es.default_value = on if st else 0.0
            es.keyframe_insert("default_value", frame=fr)
            last = st
    interp(red.node_tree, "CONSTANT")
    piv = pivot(f"{name}_turn", f.p(0, 0.2, z + 0.12))
    for k, col in enumerate(((0.15, 0.3, 1.0), (1.0, 0.08, 0.04))):
        lo = light(f"{name}_spot{k}", "SPOT", (0, 0, 0), col, energy, size=0.05, spot=38)
        lo.parent = piv
        lo.location = (0, 0, 0)
        lo.rotation_euler = (math.radians(95), 0, math.radians(180 * k))
    for fr, a in ((0, 0.0), (NF() + 1, 2 * math.pi * (NF() + 1) / 18.0)):
        piv.rotation_euler = (0, 0, a)
        piv.keyframe_insert("rotation_euler", frame=fr)
    interp(piv, "LINEAR")
    return piv


def body_bag(x, y, yaw=0.0, k=0, tag=True):
    """A closed body bag lying on the floor: soft heavy vinyl over a body (head, chest and feet show through), a zip
    down the middle, a toe tag. Mostly black, some white and grey-blue."""
    f = DM.F(x, y, 0, yaw)
    r = random.Random(k)
    kind = r.random()
    if kind < 0.68:
        vinyl = DM.C("bag_vinyl", (0.05, 0.055, 0.06), rough=0.45, spec=0.5)
    elif kind < 0.88:
        vinyl = DM.C("bag_white", (0.55, 0.56, 0.54), rough=0.6, spec=0.4)
    else:
        vinyl = DM.C("bag_blue", (0.16, 0.2, 0.26), rough=0.35, spec=0.6)
    L_ = 1.9 + r.uniform(-0.14, 0.08)
    h = L_ / 2
    f.ball("ev_bag_body", 1.0, 0, 0, 0.07, vinyl, scale=(0.31, h, 0.1), subdiv=2)
    f.ball("ev_bag_chest", 1.0, 0, h * 0.3, 0.1, vinyl, scale=(0.26, h * 0.36, 0.1), subdiv=2)
    f.ball("ev_bag_head", 0.13, 0, h - 0.2, 0.1, vinyl, scale=(1.0, 1.15, 0.75), subdiv=2)
    for dx in (-0.09, 0.09):
        f.ball("ev_bag_foot", 0.07, dx, -h + 0.17, 0.13, vinyl, scale=(1.0, 0.9, 1.2))
    # the zip rides the top of the bag from head to feet
    pts = []
    for t in range(13):
        yy = -h * 0.85 + t * (h * 1.7) / 12
        u = yy / h
        z = 0.07 + 0.1 * max(0.0, 1 - u * u) ** 0.5
        uc = (yy - h * 0.3) / (h * 0.36)
        if abs(uc) < 1:
            z = max(z, 0.1 + 0.1 * (1 - uc * uc) ** 0.5)
        pts.append(f.p(0.035, yy, z + 0.004))
    DM.cable(pts, 0.009, DM.C("bag_zip", (0.02, 0.02, 0.02) if kind >= 0.68 else (0.5, 0.5, 0.5), rough=0.4, metal=0.4),
             "ev_bag_zip")
    if tag:
        f.up("ev_bag_tag", 0.1, 0.07, 0.12, -h + 0.06, 0.21, tex_mat(f"ev_tag{k % 4}", f"evs_tag{k % 4}.png", rough=0.8),
             extra=r.uniform(-25, 25))


def billboard_mesh(name, w, h, m, base=True):
    """Quad in the local XZ plane (base at z=0 unless base=False), for camera-facing sprites (flames, smoke)."""
    import bmesh
    bm = bmesh.new()
    z0, z1 = (0.0, h) if base else (-h / 2, h / 2)
    vs = [bm.verts.new(p) for p in ((-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, z1), (-w / 2, 0, z1))]
    fa = bm.faces.new(vs)
    uv = bm.loops.layers.uv.verify()
    for lp, c in zip(fa.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = c
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _TL.col().objects.link(ob)
    me.materials.append(m)
    return ob


def face_cam(ob, cam):
    c = ob.constraints.new("LOCKED_TRACK")
    c.target = cam
    c.track_axis = "TRACK_NEGATIVE_Y"
    c.lock_axis = "LOCK_Z"


def sprite_mat(name, tex, emit, color=None, alpha_mult=1.0):
    """Alpha-blended emissive sprite (flame / smoke)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = _TL.image(tex)
    tn.interpolation = "Linear"
    nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    if emit > 0:
        nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    if color:
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        for lk in list(bsdf.inputs["Base Color"].links):
            nt.links.remove(lk)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(tn.outputs["Alpha"], mul.inputs[0])
    mul.inputs[1].default_value = alpha_mult
    nt.links.new(mul.outputs[0], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 1.0
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = False
    try:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    except KeyError:
        pass
    return m


def fire(cam, loc, w=1.2, h=1.6, n=4, seed=1, name="ev_fire"):
    """Flames on a burning thing: camera-facing flame sprites that flicker in size every frame."""
    r = random.Random(seed)
    ma = sprite_mat(f"{name}_ma", "evs_flame_a.png", 4.5)
    mb = sprite_mat(f"{name}_mb", "evs_flame_b.png", 4.5)
    obs = []
    for k in range(n):
        ob = billboard_mesh(f"{name}{k}", w * r.uniform(0.6, 1.0), h * r.uniform(0.7, 1.1), ma if k % 2 == 0 else mb)
        ob.location = (loc[0] + r.uniform(-w / 2, w / 2) * 0.8, loc[1] + r.uniform(-0.4, 0.4), loc[2])
        face_cam(ob, cam)
        ph = r.uniform(0, 10)
        for f in range(1, NF() + 1):
            t = f / 30.0
            sx = 0.85 + 0.2 * math.sin(t * 9.1 + ph) + 0.1 * r.random()
            sz = 0.8 + 0.25 * math.sin(t * 7.3 + ph * 1.7) + 0.2 * r.random()
            ob.scale = (sx, 1, sz)
            ob.keyframe_insert("scale", frame=f)
        obs.append(ob)
    return obs


def smoke(cam, loc, n=8, rise=0.9, grow=1.6, size=1.2, period=150, drift=(0.25, 0.0), seed=3, dark=0.06, alpha=0.8,
          name="ev_smoke"):
    """A smoke column: camera-facing puffs that rise, drift and swell, staggered so the column looks continuous."""
    r = random.Random(seed)
    m = sprite_mat(f"{name}_m", "evs_smoke.png", 0.0, color=(dark, dark, dark * 1.05), alpha_mult=alpha)
    for k in range(n):
        ob = billboard_mesh(f"{name}{k}", size, size, m, base=False)
        face_cam(ob, cam)
        off = k * period / n
        jx, jy = r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3)
        last_age = None
        for f in range(0, NF() + 2):
            age = ((f + off) % period) / 30.0
            if last_age is not None and age < last_age:
                # recycle: snap back to the bottom while tiny
                ob.scale = (0.001, 0.001, 0.001)
                ob.keyframe_insert("scale", frame=f - 1)
            s = 0.25 + grow * age
            ob.location = (loc[0] + jx + drift[0] * age * age, loc[1] + jy + drift[1] * age, loc[2] + rise * age)
            ob.scale = (s, s, s)
            ob.rotation_euler = (0, 0, 0)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
            last_age = age
        interp(ob, "LINEAR")


def embers(cam, loc, n=14, h=3.0, seed=5, name="ev_ember"):
    r = random.Random(seed)
    em = DM.C("ember", (1, 0.5, 0.1), emit=(1.0, 0.45, 0.08), emit_strength=12.0)
    for k in range(n):
        b = ball(f"{name}{k}", 0.012, loc, em, subdiv=1)
        per = r.randint(40, 80)
        off = r.randint(0, per)
        dx, dy = r.uniform(-0.6, 0.6), r.uniform(-0.4, 0.4)
        for f in range(0, NF() + 2):
            a = ((f + off) % per) / per
            b.location = (loc[0] + dx * a + 0.1 * math.sin(f * 0.3 + k), loc[1] + dy * a, loc[2] + h * a)
            b.keyframe_insert("location", frame=f)
        interp(b, "LINEAR")


# ------------------------------------------------------------------------------------------------ people helpers (post)
def find_arm(root_name):
    root = bpy.data.objects.get(root_name)
    if root is None:
        return None
    return next((c for c in root.children if c.type == "ARMATURE"), None)


def arm_meshes(arm):
    return [o for o in bpy.data.objects if o.type == "MESH" and o.parent == arm]


def bone_world(arm, bone, frame):
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    pb = arm.pose.bones[bone]
    return arm.matrix_world @ pb.head, arm.matrix_world @ pb.matrix


def attach(ob, arm, bone, frame=1):
    """Parent ob to a bone keeping its current world placement (as posed at `frame`); it then follows the bone."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = mw


HEAD_BONES = {"Head", "neck", "head_end", "headfront"}
UPPER_BONES = {"Spine", "Spine01", "Spine02", "LeftShoulder", "LeftArm", "LeftForeArm", "RightShoulder", "RightArm",
               "RightForeArm", "Hips"}
LOWER_BONES = {"LeftUpLeg", "LeftLeg", "RightUpLeg", "RightLeg"}
HAND_BONES = {"LeftHand", "RightHand"}
FEET_BONES = {"LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase"}


SKIN_ZONE = {"office": {"Head", "neck", "LeftForeArm", "RightForeArm", "LeftHand", "RightHand"},
             "gown": {"Head", "neck", "LeftForeArm", "RightForeArm", "LeftHand", "RightHand", "LeftLeg", "RightLeg"}}


def costume(arm, parts, keep_skin=True, char="home"):
    """Recolour clothes per body region, keeping the texture's folds: parts = [(bone set, (r, g, b), amount), ...].
    Skin (picked from the texture like tape_scene.skin_setup, but only inside the bare-skin zone of the rig, so a cream
    shirt is not mistaken for skin) is left alone unless keep_skin is False (suit gloves)."""
    import numpy as np
    zone_b = SKIN_ZONE.get(char, {"Head", "neck", "LeftHand", "RightHand"})
    parts = [(bs, tuple(c ** 2.2 for c in col), amt) for bs, col, amt in parts]      # spec colours are display values
    for m in arm_meshes(arm):
        me = m.data
        gidx = {g.index: g.name for g in m.vertex_groups}
        zw = np.zeros(len(me.vertices), np.float32)
        for v in me.vertices:
            zw[v.index] = min(1.0, sum(g.weight for g in v.groups if gidx.get(g.group) in zone_b))
        zat = me.color_attributes.new("coszone", "FLOAT_COLOR", "POINT")
        zc = np.repeat(zw[:, None], 4, 1)
        zc[:, 3] = 1.0
        zat.data.foreach_set("color", zc.ravel())
        for pi, (bones, col, amt) in enumerate(parts):
            if callable(bones):              # a custom mask (e.g. a rolled-up sleeve), weights per vertex
                w = np.asarray(bones(m), np.float32)
            else:
                w = np.zeros(len(me.vertices), np.float32)
                for v in me.vertices:
                    s = 0.0
                    for g in v.groups:
                        if gidx.get(g.group) in bones:
                            s += g.weight
                    w[v.index] = min(1.0, s * 1.25)
            at = me.color_attributes.new(f"cos{pi}", "FLOAT_COLOR", "POINT")
            cols = np.repeat(w[:, None], 4, 1)
            cols[:, 3] = 1.0
            at.data.foreach_set("color", cols.ravel())
        for ms in m.material_slots:
            mt = ms.material
            if mt is None or not mt.use_nodes:
                continue
            nt = mt.node_tree
            bsdf = nt.nodes.get("Principled BSDF")
            bc = bsdf.inputs["Base Color"]
            if not bc.links:
                continue
            src = bc.links[0].from_socket
            texn = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and not n.image.name.startswith("skinmask")), None)
            skin_inv = None
            if keep_skin and texn is not None:
                img = texn.image
                W, H = img.size
                px = np.empty(W * H * 4, np.float32)
                img.pixels.foreach_get(px)
                px = px.reshape(H, W, 4)
                r_, g_, b_ = px[..., 0], px[..., 1], px[..., 2]
                mx = np.maximum(np.maximum(r_, g_), b_)
                mn = np.minimum(np.minimum(r_, g_), b_)
                sat = (mx - mn) / np.maximum(mx, 1e-4)
                skin = (r_ >= g_) & (g_ >= b_ * 0.85) & (sat > 0.10) & (sat < 0.75) & (mx > 0.18) & ((r_ - b_) > 0.06)
                sk = skin.astype(np.float32)
                mimg = bpy.data.images.new(f"clothmask_{m.name}", W, H, float_buffer=False)
                mimg.pixels.foreach_set(np.stack([sk, sk, sk, np.ones_like(sk)], -1).ravel())
                mn_ = nt.nodes.new("ShaderNodeTexImage")
                mn_.image = mimg
                mn_.interpolation = "Closest"
                if texn.inputs["Vector"].links:
                    nt.links.new(texn.inputs["Vector"].links[0].from_socket, mn_.inputs["Vector"])
                # cloth = 1 - (skin colour AND bare-skin zone)
                za = nt.nodes.new("ShaderNodeAttribute")
                za.attribute_name = "coszone"
                zm = nt.nodes.new("ShaderNodeMath")
                zm.operation = "MULTIPLY"
                nt.links.new(za.outputs["Fac"], zm.inputs[0])
                nt.links.new(mn_.outputs["Color"], zm.inputs[1])
                zi = nt.nodes.new("ShaderNodeMath")
                zi.operation = "SUBTRACT"
                zi.inputs[0].default_value = 1.0
                nt.links.new(zm.outputs[0], zi.inputs[1])
                skin_inv = zi.outputs[0]
            bw = nt.nodes.new("ShaderNodeRGBToBW")
            nt.links.new(src, bw.inputs["Color"])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value = 0.4
            mr.inputs["To Max"].default_value = 1.15
            nt.links.new(bw.outputs["Val"], mr.inputs["Value"])
            cur = src
            for pi, (bones, col, amt) in enumerate(parts):
                tint = nt.nodes.new("ShaderNodeMix")
                tint.data_type = "RGBA"
                tint.blend_type = "MULTIPLY"
                _TL._sock(tint, "Factor", "VALUE").default_value = 1.0
                nt.links.new(mr.outputs["Result"], _TL._sock(tint, "A", "RGBA"))
                _TL._sock(tint, "B", "RGBA").default_value = (*col, 1.0)
                at = nt.nodes.new("ShaderNodeAttribute")
                at.attribute_name = f"cos{pi}"
                fac = nt.nodes.new("ShaderNodeMath")
                fac.operation = "MULTIPLY"
                nt.links.new(at.outputs["Fac"], fac.inputs[0])
                fac.inputs[1].default_value = amt
                if skin_inv is not None:
                    fac2 = nt.nodes.new("ShaderNodeMath")
                    fac2.operation = "MULTIPLY"
                    nt.links.new(fac.outputs[0], fac2.inputs[0])
                    nt.links.new(skin_inv, fac2.inputs[1])
                    fac = fac2
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                nt.links.new(fac.outputs[0], _TL._sock(mix, "Factor", "VALUE"))
                nt.links.new(cur, _TL._sock(mix, "A", "RGBA"))
                nt.links.new(_TL._out(tint, "Result", "RGBA"), _TL._sock(mix, "B", "RGBA"))
                cur = _TL._out(mix, "Result", "RGBA")
            nt.links.new(cur, bc)


def _cut(ob, fwd, keep_front, lim):
    """Delete the vertices of a ball on one side of a cone around fwd (keep_front: keep only the cap)."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    kill = [v for v in bm.verts if ((v.co.normalized().dot(fwd) > lim) != keep_front)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()


def hood(arm, col=(0.85, 0.7, 0.12), frame=1, name="ev_hood"):
    """Positive-pressure suit hood: a soft shell round the head with the face opening glazed by a clear visor."""
    """A soft PVC hood, not a helmet: a tall rounded bag over the head with a wide clear face window, flaring out into a
    bib over the shoulders (which follows the chest, so the hood never looks like a ball stuck on a neck)."""
    hp, hm = bone_world(arm, "Head", frame)
    fwd = (hm.to_3x3() @ Vector((0, 0, 1))).normalized()          # bone Z points out of the face on these rigs
    up = (hm.to_3x3() @ Vector((0, 1, 0))).normalized()
    c = hp + up * 0.075 - fwd * 0.03
    vin = mat(f"suit_{col}", tuple(c_ ** 2.2 for c_ in col), rough=0.38, spec=0.55)
    vis = DM.C("visor", (0.7, 0.8, 0.85), rough=0.02, spec=1.0, alpha=0.16)
    h = ball(name, 0.165, c, vin, subdiv=3, scale=(1.08, 1.08, 1.28))
    _cut(h, fwd, False, 0.5)
    v = ball(f"{name}_visor", 0.167, c + fwd * 0.003, vis, subdiv=3, scale=(1.08, 1.08, 1.28))
    _cut(v, fwd, True, 0.42)
    # the window's gasket: a dark band round the opening
    gk = ball(f"{name}_gasket", 0.168, c + fwd * 0.002, DM.C("gasket", (0.05, 0.05, 0.05), rough=0.5), subdiv=3,
              scale=(1.08, 1.08, 1.28))
    _cut(gk, fwd, True, 0.38)
    _cut(gk, fwd, False, 0.48)
    for ob in (h, v, gk):
        attach(ob, arm, "Head", frame)
    # the shoulders of the suit: a soft rounded cape the hood falls onto, carried by the chest
    np_, nm = bone_world(arm, "neck", frame)
    sp, sm = bone_world(arm, "Spine02", frame)
    ax = (np_ - sp).normalized()
    bib = ball(f"{name}_bib", 0.19, np_ - ax * 0.11, vin, subdiv=3, scale=(1.05, 0.88, 0.42))
    attach(bib, arm, "Spine02", frame)
    return h, v


def find_face_dir(arm, frame=1):
    hp, hm = bone_world(arm, "Head", frame)
    return hp, hm


# ================================================================================================ 1. ARRIVALS
def set_ev_reclaim(o):
    """Daytime baggage reclaim: a glass wall onto the apron on the left, belt 3 feeding cases out through rubber flaps,
    the arrivals board, trolleys. Belt along X at y=2.1, the hall runs back to y=5."""
    world((0.62, 0.66, 0.72), 0.32)
    x0, x1, y0, y1, h = -4.6, 4.6, -3.2, 5.2, 3.8
    floor = mat("ev_terrazzo", tex="evs_terrazzo.png", tile=1.6, rough=0.25, spec=0.6)
    wall = mat("ev_reclaim_wall", (0.84, 0.82, 0.78), tex="concrete.png", tile=2.0, rough=0.7)
    room(x0, x1, y0, y1, h, floor, wall, mat("ceil", tex="ceiling_tile.png", tile=1.2), open_walls=("left",),
         skirting=DM.C("skirt_dark", (0.25, 0.25, 0.26), rough=0.5))
    # glass wall: sill, header, mullions, the apron outside (bright overcast) and its daylight
    mull = mat("mullion", (0.2, 0.21, 0.23), rough=0.4, metal=0.6)
    slab("ev_sill", x0 - 0.1, x0 + 0.05, y0, y1, 0, 0.35, mull)
    slab("ev_header", x0 - 0.1, x0 + 0.05, y0, y1, 2.95, h, wall)
    for k in range(7):
        yy = y0 + k * (y1 - y0) / 6
        slab("ev_mull", x0 - 0.06, x0 + 0.04, yy - 0.04, yy + 0.04, 0.35, 2.95, mull)
    slab("ev_transom", x0 - 0.06, x0 + 0.04, y0, y1, 2.2, 2.26, mull)
    quad("ev_apron", 30.0, 11.0, (x0 - 16.0, 1.0, 2.6), tex_mat("ev_apron_m", "evs_apron_day.png", emit=1.25, rough=0.5),
         rot=(90, 0, 90))
    quad("ev_apron_ground", 16.0, 30.0, (x0 - 8.0, 1.0, -0.02), DM.C("apron_ground", (0.42, 0.42, 0.4), rough=0.8), rot=(0, 0, 0))
    R = DM.Room(x0, x1, y0, y1, h)
    DM.window_light(R, "left", 1.0, 1.6, y1 - y0 - 0.4, 2.4, DM.DAYLIGHT, o.get("day_e", 420.0), d=0.3)
    # belt: stainless body, scrolling rubber slats, a feed housing with rubber flaps on the right
    by, bw = 2.1, 0.72
    bx0, bx1 = -3.4, 3.0
    st = S.M_steel()
    slab("ev_belt_body", bx0, bx1, by - 0.5, by + 0.5, 0, 0.36, st)
    slab("ev_belt_lip", bx0, bx1, by - 0.52, by - 0.46, 0.36, 0.44, st)
    slab("ev_belt_lip", bx0, bx1, by + 0.46, by + 0.52, 0.36, 0.44, st)
    slab("ev_belt_kick", bx0, bx1, by - 0.51, by - 0.49, 0.0, 0.1, DM.C("kick_black", (0.05, 0.05, 0.05), rough=0.6))
    speed = o.get("belt_speed", 0.36)
    bm = scroll_mat("ev_belt_m", "evs_belt.png", speed / 0.5, rough=0.7, axis=0, scale=((bx1 - bx0) / 0.5, 1.0))
    quad("ev_belt", bx1 - bx0, bw, ((bx0 + bx1) / 2, by, 0.405), bm, rot=(0, 0, 0))
    hx = bx1
    slab("ev_feed", hx, hx + 1.4, by - 0.75, by + 0.75, 0, 1.6, mat("ev_feed_m", (0.55, 0.57, 0.6), tex="concrete.png", tile=1.0,
                                                                  rough=0.5, metal=0.2))
    slab("ev_feed_top", hx - 0.05, hx + 1.45, by - 0.8, by + 0.8, 1.6, 1.68, st)
    slab("ev_feed_dark", hx - 0.01, hx, by - 0.4, by + 0.4, 0.4, 1.0, DM.C("feed_void", (0.01, 0.01, 0.01), rough=1.0))
    flap = DM.C("rubber_flap", (0.04, 0.04, 0.045), rough=0.55, spec=0.6)
    flaps = []
    for k in range(8):
        yy = by - 0.35 + k * 0.1
        pv = pivot(f"ev_flap_piv{k}", (hx - 0.02, yy, 1.0))
        fb = box(f"ev_flap{k}", (0.012, 0.095, 0.6), (hx - 0.02, yy, 0.7), flap)
        parent_keep(fb, pv)
        flaps.append(pv)
    S.sign("ev_belt3", "evs_sign_belt.png", 0.5, 0.5, (hx - 0.03, by, 1.32), (90, 0, -90), emit=0.6)
    # cases riding the belt out of the flaps (-X); inside the housing they are hidden by it
    r = random.Random(4)
    cols = [(0.42, 0.06, 0.07), (0.08, 0.12, 0.3), (0.06, 0.06, 0.06), (0.28, 0.32, 0.18), (0.5, 0.5, 0.52),
            (0.55, 0.38, 0.12), (0.1, 0.25, 0.4)]
    if o.get("case_cols"):
        cols = [tuple(c) for c in o["case_cols"]]
    straps = o.get("case_straps", [])            # bright luggage straps, by case index (None = no strap)
    ks, kt = o.get("case_scale", 1.0), o.get("case_thick", 1.0)
    starts = o.get("cases", [-1.9, -0.9, 0.3, 1.25, 2.4, 3.5, 4.4])
    nf = NF()
    for i, x in enumerate(starts):
        yaw = r.uniform(-14, 14)
        dy = r.uniform(-0.12, 0.12)
        if i % 3 == 2:
            obs = holdall(0, 0, 0, yaw + 90, cols[i % len(cols)], name=f"ev_bag{i}", s=ks)
        else:
            sz = (r.uniform(0.55, 0.72) * ks, r.uniform(0.38, 0.48) * ks, r.uniform(0.18, 0.25) * ks * kt)
            obs = suitcase_flat(0, 0, 0, yaw, cols[i % len(cols)], sz, name=f"ev_case{i}",
                                strap=straps[i] if i < len(straps) else None)
        pv = pivot(f"ev_case_piv{i}", (x, by + dy, 0.41))
        for ob in obs:
            parent_keep(ob, pv)
            ob.location = (ob.location.x, ob.location.y, ob.location.z)
        for f in (0, nf + 1):
            pv.location.x = x - speed * f / 30.0
            pv.keyframe_insert("location", frame=f)
        interp(pv, "LINEAR")
        # flaps swing as a case pushes through (x crosses the housing face)
        t_hit = (x - hx + 0.3) / speed * 30.0
        if 0 < t_hit < nf:
            for pvf in flaps:
                for (df, a) in ((-4, 0), (2, -38), (14, -30), (24, -6), (34, 3), (44, 0)):
                    pvf.rotation_euler = (0, math.radians(a), 0)
                    pvf.keyframe_insert("rotation_euler", frame=max(0, int(t_hit + df)))
    # back wall: the big sign, arrivals board, doors to the exit, a tourism poster on a pillar
    S.sign("ev_reclaim_sign", "evs_sign_reclaim.png", 3.0, 0.5, (0.4, y1 - 0.02, 3.15), (90, 0, 0), emit=1.0)
    import tape_sets_tx as TX
    TX.hanging_screen("ev_arr", -2.6, y1 - 0.25, 2.55, "evs_arrivals.png", w=1.0, h=0.75, emit=1.3)
    TX.hanging_screen("ev_arr2", 2.2, y1 - 0.25, 2.55, "evs_arrivals.png", w=1.0, h=0.75, emit=1.3)
    for xx in (-0.5, 1.4):
        S.door_back(xx, y1, w=1.6, h=2.4, m=DM.C("door_glass_dark", (0.12, 0.14, 0.16), rough=0.1, spec=0.9), glass=False)
    pil = mat("pillar", (0.72, 0.72, 0.7), tex="concrete.png", tile=1.5, rough=0.6)
    for (px, py) in o.get("pillars", ((-3.1, 4.1), (3.7, 0.9))):
        slab("ev_pillar", px - 0.25, px + 0.25, py - 0.25, py + 0.25, 0, h, pil)
        S.sign("ev_lake", "evs_poster_lake.png", 0.45, 0.64, (px, py - 0.256, 1.5), (90, 0, 0))
    # trolleys nested by the right wall, a bin, a wet-floor sign
    bag_trolley(4.1, -0.6, yaw=-90, n=4)
    bag_trolley(-3.6, 3.9, yaw=20, n=1)
    DM.bin_pedal(3.9, 3.8, colr=(0.3, 0.32, 0.34), h=0.6, r=0.18)
    DM.wet_floor(-1.4, 0.6, yaw=30)
    # ceiling lights: two rows of recessed tubes
    for k, (x, y) in enumerate(((-2.5, 0.0), (0.0, 0.0), (2.5, 0.0), (-2.5, 3.2), (0.0, 3.2), (2.5, 3.2), (0.0, -2.2))):
        fluoro(f"ev_rtube{k}", (x, y, h - 0.04), length=1.4, width=0.4, energy=o.get("tube_e", 70.0),
               flicker=0.15 if k == 4 else 0.0, seed=300 + k)
    DM.tubes("ev_rtube", DM.TUBE, 1.0)
    for (x, y) in ((-1.2, 1.5), (1.3, -1.0), (1.3, 4.0)):
        DM.vent(x, y, h, 0.5, 0.5)
    return {"floor": 0.0, "post": _post_reclaim(o)}


def _post_reclaim(o):
    def post(spec, bp, mats, mouth, frames, cam):
        # travellers pulling cases: a case trails each walking extra's right hand (only x/y follow, it rolls on the floor)
        for i, ex in enumerate(spec.get("extras", [])):
            arm = find_arm(f"extra{i}_root")
            if arm is None:
                continue
            col = ex.get("coat")
            if col:
                costume(arm, [(UPPER_BONES, tuple(col), 1.0)] + ([(LOWER_BONES, tuple(ex["trousers"]), 0.95)] if ex.get("trousers") else []),
                        char=ex.get("char", spec["char"]))
            if ex.get("case"):
                c = ex["case"]
                yaw = ex.get("yaw", 0)
                piv = pivot(f"ev_roll_piv{i}", (0, 0, 0), (0, 0, yaw))
                cc = mat(f"case_{tuple(c)}", tuple(c), rough=0.45, spec=0.5)
                # a hard-shell wheelie case tipped back on its wheels, its telescopic handle up to the hand
                body = box(f"ev_roll{i}", (0.4, 0.24, 0.58), (0, 0.28, 0.36), cc, rot=(-22, 0, 0))
                soften(body, 0.045, 3)
                parts = [body]
                for sx in (-0.13, 0.13):
                    parts.append(cyl(f"ev_roll_rail{i}", 0.008, 0.5, (sx, 0.08, 0.8), DM.M_chrome(), seg=6, rot=(-22, 0, 0)))
                    parts.append(cyl(f"ev_roll_wheel{i}", 0.035, 0.03, (sx + (0.03 if sx > 0 else -0.03), 0.42, 0.035), DM.M_black(),
                                     seg=10, rot=(0, 90, 0)))
                parts.append(cyl(f"ev_roll_grip{i}", 0.014, 0.3, (0, -0.02, 1.03), DM.M_black(), seg=8, rot=(0, 90, 0)))
                for ob in parts:
                    ob.parent = piv
                cst = piv.constraints.new("COPY_LOCATION")
                cst.target = arm
                cst.subtarget = "RightHand"
                cst.use_z = False
    return post


# ================================================================================================ 2. THE NEWS
def set_ev_news(o):
    """The living room at night, lit by a big console TV showing the bulletin. The old sofa is turned to face the TV
    (a new one along the right of the coffee table), the armchair goes."""
    o = dict(o, tv_off=True, tlamp_e=o.get("tlamp_e", 6.0), fill_mult=o.get("fill_mult", 0.25), pills=False)
    a = S.set_living(o)
    DM.hide("tv_case", "tv_screen", "tv_glow", "sofa_base", "sofa_cushion", "sofa_backc", "sofa_arm_l", "sofa_arm_r",
            "sofa_backrest", "arm_base", "arm_back", "arm_l", "arm_r", "arm_cush", "dm_handbag", "dm_cushion")
    DM.retune("flamp", o.get("flamp_mult", 0.15))
    # sofa facing -X, its back to the window side
    sm = mat("sofa", tex="fabric_sofa.png", tile=0.35, rough=0.95)
    sx, sy0, sy1 = 0.85, -0.35, 1.75
    slab("ev_sofa_base", sx - 0.42, sx + 0.42, sy0, sy1, 0.08, 0.33, sm)
    for k in range(2):
        cy = sy0 + 0.15 + (sy1 - sy0 - 0.3) * (k + 0.5) / 2
        box("ev_sofa_cush", (0.62, (sy1 - sy0 - 0.3) / 2 - 0.02, 0.14), (sx - 0.08, cy, 0.39), sm)
        box("ev_sofa_backc", (0.2, (sy1 - sy0 - 0.3) / 2 - 0.02, 0.45), (sx + 0.3, cy, 0.65), sm, rot=(0, 10, 0))
    slab("ev_sofa_arm", sx - 0.42, sx + 0.42, sy0, sy0 + 0.15, 0.08, 0.63, sm)
    slab("ev_sofa_arm", sx - 0.42, sx + 0.42, sy1 - 0.15, sy1, 0.08, 0.63, sm)
    slab("ev_sofa_back", sx + 0.36, sx + 0.42, sy0, sy1, 0.08, 0.9, sm)
    DM.cushion(sx + 0.05, sy0 + 0.32, 0.62, (0.55, 0.45, 0.2), yaw=-80)    # the near end, clear of her head in the close-up
    box("ev_throw", (0.5, 0.6, 0.03), (sx + 0.05, sy0 + 0.45, 0.47), DM.C("throw", (0.35, 0.12, 0.12), rough=1.0), rot=(0, 0, 8))
    # the console TV on the stand against the left wall, facing +X
    n = 4
    cuts = o.get("tv_cuts", [[0, 0], [40, 1], [96, 2], [134, 3]])
    m = cells_mat("ev_news_pic", "evs_tv_news.png", n, cuts, emit=o.get("tv_emit", 1.7))
    fr = DM.F(-2.06, 0.3, 0, 90)
    lo = crt_case(fr, 0.86, o.get("tv_size", 0.7), m, glow=o.get("tv_glow", 28.0), flicker=0.35, name="ev_tv")
    a["post"] = _post_people(o)        # her cardigan
    return a


# ================================================================================================ 3. CANCELLED
def set_ev_departures(o):
    """A departures hall late at night: the big split-flap board on the back wall flipping row by row to CANCELLED,
    check-in desks with a shutter coming down, half the lights off, rows of empty seats."""
    world((0.25, 0.28, 0.36), 0.22)
    x0, x1, y0, y1, h = -5.5, 5.5, -3.0, 9.0, 5.2
    floor = mat("ev_hall_floor", (0.82, 0.82, 0.8), tex="evs_terrazzo.png", tile=1.4, rough=0.18, spec=0.7)
    wall = mat("ev_hall_wall", (0.78, 0.78, 0.76), tex="concrete.png", tile=2.2, rough=0.7)
    room(x0, x1, y0, y1, h, floor, wall, mat("ev_hall_ceil", (0.55, 0.56, 0.58), tex="ceiling_tile.png", tile=1.5),
         open_walls=("right",), skirting=DM.C("skirt_dark", (0.25, 0.25, 0.26), rough=0.5))
    # right side: glass onto the night apron
    mull = mat("mullion", (0.2, 0.21, 0.23), rough=0.4, metal=0.6)
    slab("ev_dsill", x1 - 0.05, x1 + 0.1, y0, y1, 0, 0.45, mull)
    slab("ev_dheader", x1 - 0.05, x1 + 0.1, y0, y1, 3.6, h, wall)
    for k in range(9):
        yy = y0 + k * (y1 - y0) / 8
        slab("ev_dmull", x1 - 0.04, x1 + 0.06, yy - 0.05, yy + 0.05, 0.45, 3.6, mull)
    quad("ev_dapron", 34.0, 10.0, (x1 + 14.0, 3.0, 2.2), tex_mat("ev_dapron_m", "window_tarmac.png", emit=0.6, rough=0.5),
         rot=(90, 0, -90))
    # the board: header + six rows; each row switches ok -> scrambled -> CANCELLED at its own frame
    bx, bz, bw, rh = o.get("board_x", 0.0), o.get("board_z", 3.3), 4.6, 0.34
    yb = y1 - 0.03
    slab("ev_board_case", bx - bw / 2 - 0.12, bx + bw / 2 + 0.12, yb - 0.12, yb, bz - 6 * rh - 0.15, bz + 0.62,
         DM.C("board_case", (0.06, 0.06, 0.07), rough=0.5))
    S.sign("ev_board_head", "evs_board_head.png", bw, bw * 48 / 320, (bx, yb - 0.125, bz + 0.33), (90, 0, 0), emit=1.2)
    flips = o.get("flips", [40, 54, 66, 80, 92, 104])
    mats_ = {k: mat(f"ev_flaps_{k}", tex=f"evs_flaps_{k}.png", uv_fixed=True, rough=0.3, tex_emit=True, emit_strength=1.0)
             for k in ("ok", "mix", "x")}
    fl = o.get("flip_len", 7)
    if o.get("flip_flash"):
        # one row at a time, and it flashes as it turns: the scrambled flaps flick bright and the row stutters between
        # scrambled and its old / new text for the length of the flip (the rows never overlap, so one material does)
        es = _TL.emission_socket(mats_["mix"])
        es.default_value = 1.0
        es.keyframe_insert("default_value", frame=0)
        for f0 in flips:
            for i in range(fl + 1):
                es.default_value = (4.5, 2.2, 3.6, 1.8, 3.0, 1.6, 2.4, 1.4, 1.8, 1.2)[min(i, 9)] if i < fl else 1.0
                es.keyframe_insert("default_value", frame=f0 + i)
        interp(mats_["mix"].node_tree, "CONSTANT")
    for r_ in range(6):
        v1 = 1.0 - r_ / 6
        v0 = 1.0 - (r_ + 1) / 6
        z = bz - (r_ + 0.5) * rh
        f0 = flips[r_]
        if o.get("flip_flash"):
            mix_sp = [(f0 + i, f0 + i + 1) for i in range(fl) if i % 3 != 2]
            ok_sp = [(0, f0)] + [(f0 + i, f0 + i + 1) for i in range(fl) if i % 3 == 2 and i < fl // 2]
            x_sp = [(f0 + fl, NF() + 10)] + [(f0 + i, f0 + i + 1) for i in range(fl) if i % 3 == 2 and i >= fl // 2]
            spans = (("ok", ok_sp), ("mix", mix_sp), ("x", x_sp))
        else:
            spans = (("ok", [(0, f0)]), ("mix", [(f0, f0 + fl)]), ("x", [(f0 + fl, NF() + 10)]))
        for k, sp in spans:
            q = DM.uvquad(f"ev_row{r_}_{k}", bw, rh * 0.96, (bx, yb - 0.125 - (0.002 if k == "x" else 0.0), z), mats_[k],
                          (90, 0, 0), 0.0, 1.0, v0, v1)
            visible(q, sp)
    light("ev_board_glow", "AREA", (bx, yb - 1.0, bz - 0.8), (1.0, 0.9, 0.75), o.get("board_glow", 90.0), size=bw, size_y=2.4,
          rot=(-90, 0, 0), shadow=False)
    # check-in desks along the left with backlit signs; a shutter rolls down over the last one
    desk = mat("ev_desk", (0.3, 0.32, 0.36), rough=0.5)
    top = mat("ev_desk_top", (0.75, 0.74, 0.7), rough=0.35)
    for k in range(3):
        cy = 1.0 + k * 2.3
        slab("ev_cdesk", x0 + 0.6, x0 + 1.25, cy - 0.8, cy + 0.8, 0, 1.05, desk)
        slab("ev_cdesk_top", x0 + 0.55, x0 + 1.3, cy - 0.85, cy + 0.85, 1.05, 1.1, top)
        slab("ev_belt_s", x0 + 0.6, x0 + 1.25, cy + 0.85, cy + 1.5, 0, 0.45, S.M_steel())
        S.sign(f"ev_chk{k}", "evs_sign_checkin.png", 1.4, 0.29, (x0 + 0.01, cy, 2.45), (90, 0, 90), emit=0.9)
    slab("ev_shutter_box", x0 + 0.02, x0 + 0.4, 5.0, 7.6, 2.75, 3.0, DM.C("shutter_box", (0.5, 0.52, 0.5), rough=0.5, metal=0.4))
    sm = mat("ev_shutter_m", tex="evs_shutter.png", tile=0.5, rough=0.45, metal=0.5)
    sh = slab("ev_shutter", x0 + 1.32, x0 + 1.36, 5.0, 7.6, 0.02, 2.75, sm)
    s0, s1 = o.get("shutter", (60, 110))
    piv = pivot("ev_shutter_piv", (x0 + 1.34, 6.3, 2.75))
    parent_keep(sh, piv)
    for f, sz in ((0, 0.06), (s0, 0.06), (s1, 1.0)):
        piv.scale = (1, 1, sz)
        piv.keyframe_insert("scale", frame=f)
    interp(piv, "LINEAR")
    # the handwritten note on the first desk, rows of empty seats, a lost suitcase, a bin
    S.sign("ev_note", "evs_note_suspended.png", 0.5, 0.35, (x0 + 1.31, 1.0, 1.35), (90, 0, 90))
    import tape_sets_tx as TX
    for (sx_, sy_, nn, fc) in ((-1.6, 1.0, 5, -1), (-1.6, 3.0, 5, -1), (1.4, 1.0, 5, -1), (1.4, 3.0, 5, -1), (1.4, 5.0, 5, -1),
                               (-1.6, 5.0, 5, -1)):
        TX.seat_row(sx_, sy_, nn, facing=fc)
    TX.suitcase(3.9, 3.6, 25, (0.1, 0.2, 0.35))
    for (hx, hy, hz, hyaw, hc) in o.get("bags", []):        # the stranded passengers' bags
        holdall(hx, hy, hz, hyaw, tuple(hc))
    DM.bin_pedal(-2.2, -0.8, colr=(0.3, 0.32, 0.34), h=0.6, r=0.18)
    DM.wet_floor(2.6, -0.4, yaw=-20)
    for (px, py) in ((-3.0, -1.5), (3.0, 7.2), (-3.0, 7.2)):
        slab("ev_hpillar", px - 0.3, px + 0.3, py - 0.3, py + 0.3, 0, h, mat("pillar", (0.72, 0.72, 0.7), tex="concrete.png",
                                                                             tile=1.5, rough=0.6))
    # lights: most tubes off, the far row on, one stuttering
    lit = set(o.get("lit", [1, 4, 5, 7]))
    k = 0
    for yy in (-1.5, 2.0, 5.5):
        for xx in (-3.0, 0.0, 3.0):
            on = k in lit
            fluoro(f"ev_htube{k}", (xx, yy, h - 0.04), length=1.6, width=0.4, energy=o.get("tube_e", 120.0) if on else 0.0,
                   flicker=0.45 if k == o.get("stutter", 4) else 0.0, seed=320 + k, dead=not on)
            k += 1
    DM.tubes("ev_htube", DM.TUBE, 1.0)
    return {"floor": 0.0, "post": _post_people(o)}


def _post_people(o):
    """Shared post: costume colours for extras (spec keys "coat" / "trousers" / "suit" on an extra or the patient)."""
    def post(spec, bp, mats, mouth, frames, cam):
        for i, ex in enumerate([spec] + list(spec.get("extras", []))):
            arm = find_arm("patient_root" if i == 0 else f"extra{i - 1}_root")
            if arm is None:
                continue
            parts = []
            if ex.get("coat"):
                parts.append((UPPER_BONES, tuple(ex["coat"]), ex.get("coat_amt", 1.0)))
            if ex.get("trousers"):
                parts.append((LOWER_BONES, tuple(ex["trousers"]), 0.95))
            ch = ex.get("char", spec["char"])
            if parts:
                costume(arm, parts, char=ch)
            if ex.get("suit"):
                # the suit, then heavy outer gloves and boots in their own colours (taped-on gauntlets read at 320x240)
                sp_ = [(UPPER_BONES | LOWER_BONES | HAND_BONES | FEET_BONES, tuple(ex["suit"]), ex.get("suit_amt", 0.95))]
                if ex.get("gloves"):
                    sp_.append((HAND_BONES, tuple(ex["gloves"]), 1.0))
                if ex.get("boots"):
                    sp_.append((FEET_BONES | {"LeftLeg", "RightLeg"} if ex.get("tall_boots") else FEET_BONES, tuple(ex["boots"]), 1.0))
                costume(arm, sp_, keep_skin=False, char=ch)
            if ex.get("hood"):
                hood(arm, tuple(ex["hood"]), frame=ex.get("hood_frame", 1), name=f"ev_hood{i}")
        extra = o.get("_post_extra")
        if extra:
            extra(spec, bp, mats, mouth, frames, cam)
    return post


# ================================================================================================ 4. THE LAB
def set_ev_lab(o):
    """The BSL-4 suite seen from the corridor through its observation window: suited figures at the benches, a
    centrifuge spinning, the sequencer scrolling. The partition stands at y=-2.5 (obs_y); the camera is outside it."""
    import tape_sets_tx as TX
    a = TX.set_lab(dict(o, tube_e=o.get("tube_e", 95.0)))
    wl = mat("ev_corr_wall", (0.6, 0.63, 0.6), rough=0.75)
    yw, t = o.get("obs_y", -2.5), 0.14
    wx0, wx1, wz0, wz1 = o.get("win", (-1.2, 0.2, 1.0, 1.95))
    # everything of the lab on our side of the partition goes (the bench ends are hidden in the wall)
    DM.hide_near(("flask", "flask_liq", "rack", "tube", "petri", "scope_base", "scope_arm", "scope_tube", "centrifuge"),
                 -3, 3, -4.1, yw + 0.1)
    slab("ev_corr_floor", -2.6, 2.6, -4.0, yw - t, 0.0, 0.004, DM.C("corr_lino", (0.32, 0.34, 0.33), rough=0.4, spec=0.5))
    slab("ev_obs_l", -2.6, wx0, yw - t, yw, 0, 2.7, wl)
    slab("ev_obs_r", wx1, 2.6, yw - t, yw, 0, 2.7, wl)
    slab("ev_obs_lo", wx0, wx1, yw - t, yw, 0, wz0, wl)
    slab("ev_obs_hi", wx0, wx1, yw - t, yw, wz1, 2.7, wl)
    fr = mat("ev_obs_frame", (0.55, 0.57, 0.6), rough=0.35, metal=0.6)
    for (xa, xb, za, zb) in ((wx0 - 0.06, wx0, wz0, wz1), (wx1, wx1 + 0.06, wz0, wz1), (wx0 - 0.06, wx1 + 0.06, wz0 - 0.06, wz0),
                             (wx0 - 0.06, wx1 + 0.06, wz1, wz1 + 0.06)):
        slab("ev_obs_fr", xa, xb, yw - t - 0.03, yw + 0.01, za, zb, fr)
    slab("ev_obs_sill", wx0 - 0.1, wx1 + 0.1, yw - t - 0.2, yw - t, wz0 - 0.05, wz0, fr)
    gl = mat("ev_obs_glass", (0.75, 0.88, 0.85), rough=0.04, spec=1.0, alpha=0.1)
    quad("ev_obs_glass", wx1 - wx0, wz1 - wz0, ((wx0 + wx1) / 2, yw - t / 2, (wz0 + wz1) / 2), gl, rot=(90, 0, 0))
    quad("ev_obs_smudge", wx1 - wx0, wz1 - wz0, ((wx0 + wx1) / 2, yw - t / 2 - 0.01, (wz0 + wz1) / 2),
         mat("ev_smudge", tex="evs_glass_smudge.png", uv_fixed=True, tex_alpha=True, rough=0.3), rot=(90, 0, 0))
    S.sign("ev_bsl4", "evs_sign_bsl4.png", 0.34, 0.34, (wx1 + 0.3, yw - t - 0.007, 1.62), (90, 0, 0))
    box("ev_intercom", (0.14, 0.05, 0.22), (wx0 - 0.22, yw - t - 0.025, 1.35), DM.C("intercom", (0.75, 0.74, 0.7), rough=0.4))
    box("ev_intercom_btn", (0.04, 0.02, 0.04), (wx0 - 0.22, yw - t - 0.055, 1.3), DM.C("btn_red", (0.7, 0.05, 0.05), rough=0.3))
    fluoro("ev_corr_tube", (0.0, (yw - t - 4.0) / 2, 2.66), length=1.2, width=0.25, energy=o.get("corr_e", 18.0), seed=401, axis="x")
    # the sequencer on a trolley in the aisle, facing the window: traces scroll under a fixed frame
    beige = DM.M_beige()
    tx_, ty_ = o.get("seq_at", (0.55, 1.9))
    slab("ev_trolley_top", tx_ - 0.35, tx_ + 0.35, ty_ - 0.28, ty_ + 0.28, 0.85, 0.88, DM.M_white())
    slab("ev_trolley_low", tx_ - 0.35, tx_ + 0.35, ty_ - 0.28, ty_ + 0.28, 0.2, 0.23, DM.M_white())
    for dx in (-0.32, 0.32):
        for dy in (-0.25, 0.25):
            cyl("ev_trolley_leg", 0.012, 0.85, (tx_ + dx, ty_ + dy, 0.43), DM.M_chrome(), seg=5)
    box("ev_seq_crt", (0.46, 0.44, 0.4), (tx_, ty_, 1.09), beige)
    trace = scroll_mat("ev_gene_trace", "evs_gene_trace.png", 0.12, emit=2.2, rough=0.2, axis=0, scale=(0.5, 1.0))
    quad("ev_seq_scr", 0.36, 0.27, (tx_, ty_ - 0.224, 1.1), trace, rot=(90, 0, 0))
    quad("ev_seq_frame", 0.36, 0.27, (tx_, ty_ - 0.226, 1.1), mat("ev_gene_frame", tex="evs_gene_frame.png", uv_fixed=True,
                                                                   tex_alpha=True, tex_emit=True, emit_strength=2.0, rough=0.2),
         rot=(90, 0, 0))
    light("ev_seq_glow", "AREA", (tx_, ty_ - 0.5, 1.1), (0.5, 0.8, 1.0), 6.0, size=0.4, rot=(-90, 0, 0), shadow=False)
    S.on_back("ev_wboard", "evs_whiteboard.png", 1.3, 0.76, -1.0, 4.0, 1.55)
    # a centrifuge with a clear lid on the right bench near the glass: the rotor spins up
    cx_, cy_ = o.get("centri_at", (1.85, -1.75))
    cyl("ev_centri", 0.24, 0.26, (cx_, cy_, 1.04), DM.C("centri2", (0.82, 0.84, 0.86), rough=0.35), seg=14)
    cyl("ev_centri_lid", 0.2, 0.01, (cx_, cy_, 1.175), mat("ev_lid", (0.7, 0.8, 0.85), rough=0.05, alpha=0.3), seg=14)
    rotor = pivot("ev_rotor", (cx_, cy_, 1.16))
    for k in range(3):
        b = box("ev_rotor_arm", (0.34, 0.05, 0.02), (cx_, cy_, 1.16), DM.C("rotor", (0.55, 0.57, 0.6), rough=0.3, metal=0.7),
                rot=(0, 0, k * 60))
        parent_keep(b, rotor)
    spin0 = o.get("spin_from", 20)
    ang, w = 0.0, 0.0
    for f in range(0, NF() + 2):
        if f >= spin0:
            w = min(w + 0.06, 1.35)          # rad/frame: aliases into a slow stutter on 30 fps video, like real footage
        ang += w
        rotor.rotation_euler = (0, 0, ang)
        rotor.keyframe_insert("rotation_euler", frame=f)
    box("ev_centri_led", (0.03, 0.01, 0.015), (cx_ - 0.1, cy_ - 0.24, 1.06),
        DM.C("led_green2", (0.1, 1, 0.2), emit=(0.1, 1, 0.2), emit_strength=6.0))
    for (x, y) in ((-1.85, -2.2), (1.8, -0.6), (-1.8, 2.6)):
        box("ev_biobag", (0.3, 0.3, 0.42), (x, y, 1.12), DM.C("biobag", (0.85, 0.3, 0.12), rough=0.6))
    a["post"] = _post_people(dict(o, _post_extra=_post_lab(o)))
    return a


def _post_lab(o):
    def extra(spec, bp, mats, mouth, frames, cam):
        # air hoses: coiled yellow lines from the ceiling down to each suit's back, carried by the spine
        for i, ex in enumerate([spec] + list(spec.get("extras", []))):
            if not ex.get("hood"):
                continue
            arm = find_arm("patient_root" if i == 0 else f"extra{i - 1}_root")
            sp, sm = bone_world(arm, "Spine02", 1)
            back = (sm.to_3x3() @ Vector((0, 0, -1))).normalized()
            p0 = sp + back * 0.16
            p1 = Vector((p0.x + 0.3, p0.y + 0.3, 2.68))
            hose = DM.coil(tuple(p0), tuple(p1), turns=10, r=0.03, droop=0.25, m=DM.C("hose", (0.85, 0.7, 0.1), rough=0.5),
                           name=f"ev_hose{i}")
            hose.data.bevel_depth = 0.012
            attach(hose, arm, "Spine02", 1)
        # an extra may carry a sample box in both hands
        for i, ex in enumerate(spec.get("extras", [])):
            if ex.get("carry"):
                arm = find_arm(f"extra{i}_root")
                hp, _ = bone_world(arm, "RightHand", 1)
                lp, _ = bone_world(arm, "LeftHand", 1)
                c = (hp + lp) / 2
                b = box(f"ev_carry{i}", (0.3, 0.2, 0.14), tuple(c + Vector((0, 0, 0.04))), DM.C("samplebox", (0.9, 0.9, 0.92), rough=0.4))
                attach(b, arm, "RightHand", 1)
    return extra


# ================================================================================================ 5. CORRIDOR C
def set_ev_overflow(o):
    """The ward corridor at night, lined with trolleys and chairs of patients who could not be given a bed."""
    S.set_corridor(dict(o, night=o.get("night", True), lit=o.get("lit", [0, 1, 2, 4]), dead=o.get("dead", [3]),
                        flicker=o.get("flicker", {"1": 0.55, "2": 0.15})))
    DM.hide("dm_hsign", "dm_hsign_f", "dm_hsign_b", "dm_hsign_rod")
    DM.hanging_sign(0.0, 0.6, 2.3, "evs_sign_corridor_c.png", w=1.0, h=0.25, ceiling=2.7)
    S.on_left("ev_overflow", "evs_note_overflow.png", 0.42, 0.3, -1.3, 2.2, 1.55)
    S.on_right("ev_overflow2", "evs_note_overflow.png", 0.42, 0.3, 1.3, 6.2, 1.55)
    blanket = mat("ev_blanket", tex="evs_blanket_red.png", tile=0.5, rough=0.95)
    gl = o.get("gurneys", [[-0.86, 0.9, "p"], [0.86, 2.3, "p"], [-0.86, 3.5, "p"], [0.86, 4.8, "sheet"], [-0.86, 6.2, "body"],
                           [0.86, 7.6, "p"], [-0.86, 8.9, "sheet"]])
    for (x, y, load) in gl:
        DM.gurney(x, y, yaw=0, load=None if load == "p" else load)
        if load == "p":
            box("ev_gblanket", (0.62, 0.95, 0.07), (x, y - 0.45, 0.93), blanket)
    for (x, y) in o.get("ivs", [(-1.15, 1.6), (1.15, 2.9)]):
        S.iv_pole(x, y)
    for (x, y, yaw) in o.get("chairs", [(1.0, 0.2, 270), (1.0, -0.5, 270), (-1.0, 4.9, 90), (1.0, 6.4, 270)]):
        S.plastic_chair(x, y, yaw=yaw, colr=(0.35, 0.5, 0.65))
    r = random.Random(8)
    for k in range(10):
        box("ev_floor_litter", (0.1, 0.14, 0.003), (r.uniform(-0.5, 0.5), r.uniform(-1.5, 9.0), 0.002), DM.M_paper(),
            rot=(0, 0, r.uniform(0, 180)))
    for (x, y) in ((0.3, 1.2), (-0.2, 5.5)):
        cyl("ev_cup", 0.035, 0.09, (x, y, 0.045), DM.C("cup_white", (0.9, 0.9, 0.88), rough=0.5), seg=8)
    DM.clinical_bin(-1.05, -0.9, yaw=90)
    return {"floor": 0.0, "post": _post_people(o)}


# ================================================================================================ 6. RIOT
def set_ev_street(o):
    """A street of flats and shops at night, seen from a third-floor window: a burning car, an abandoned police car with
    its lights still going, sodium lamps, people running. Street along X; our window is in the facade at y=-5."""
    world((0.05, 0.06, 0.1), 0.35)
    road = mat("ev_asphalt", tex="evs_asphalt.png", tile=2.0, rough=0.55, spec=0.5)
    pave = mat("ev_paving", tex="evs_paving.png", tile=1.6, rough=0.8)
    kerb = DM.C("kerb", (0.5, 0.5, 0.48), rough=0.8)
    X0, X1 = -40.0, 40.0
    quad("ev_road", X1 - X0, 6.0, (0, 0, 0), road, rot=(0, 0, 0))
    for k in range(-10, 11):
        quad("ev_lane", 1.5, 0.12, (k * 4.0, 0.0, 0.004), DM.C("lane_paint", (0.75, 0.74, 0.68), rough=0.6), rot=(0, 0, 0))
    for (ya, yb) in ((-5.0, -3.0), (3.0, 5.0)):
        slab("ev_pave", X0, X1, ya, yb, 0, 0.14, pave)
    slab("ev_kerb", X0, X1, -3.06, -3.0, 0, 0.15, kerb)
    slab("ev_kerb", X0, X1, 3.0, 3.06, 0, 0.15, kerb)
    # far facade: four floors of flats over shops, alternating textures; a side street at x=9..13.5
    fa = tex_mat("ev_facade_a", "evs_facade_a.png", emit=o.get("facade_emit", 0.35), rough=0.8)
    fb = tex_mat("ev_facade_b", "evs_facade_b.png", emit=o.get("facade_emit", 0.35), rough=0.8)
    shop = tex_mat("ev_shop", "evs_shopfront.png", emit=0.15, rough=0.7)
    band = DM.C("fac_band", (0.35, 0.3, 0.26), rough=0.8)
    for k, x in enumerate((-31.0, -21.0, -11.0, -1.0)):
        quad("ev_fac", 10.0, 10.0, (x + 5.0, 4.99, 8.2), fa if k % 2 == 0 else fb, rot=(90, 0, 0))
        quad("ev_shopq", 10.0, 2.5, (x + 5.0, 4.98, 1.4), shop, rot=(90, 0, 0))
        slab("ev_fac_band", x, x + 10.0, 4.85, 5.0, 2.65, 3.2, band)
    quad("ev_fac", 10.0, 10.0, (18.5, 4.99, 8.2), fb, rot=(90, 0, 0))
    quad("ev_shopq", 10.0, 2.5, (18.5, 4.98, 1.4), shop, rot=(90, 0, 0))
    slab("ev_fac_band", 13.5, 23.5, 4.85, 5.0, 2.65, 3.2, band)
    dark = DM.C("brick_dark", (0.12, 0.09, 0.08), rough=0.9)
    slab("ev_fac_back", X0, 9.0, 5.0, 5.4, 0, 13.2, dark)
    slab("ev_fac_back", 13.5, X1, 5.0, 5.4, 0, 13.2, dark)
    slab("ev_side_wall", 8.8, 9.0, 5.0, 30.0, 0, 13.2, dark)
    slab("ev_side_wall", 13.5, 13.7, 5.0, 30.0, 0, 13.2, dark)
    quad("ev_side_road", 4.5, 25.0, (11.25, 17.5, 0.0), road, rot=(0, 0, 0))
    slab("ev_side_end", 9.0, 13.5, 30.0, 30.4, 0, 13.0, dark)
    # our own building: the window we film through (opening x -0.75..0.75, z 7.9..9.4), a dark room behind
    yw = -5.0
    wallm = DM.C("flat_wall", (0.32, 0.3, 0.28), rough=0.9)
    slab("ev_win_l", -3.0, -0.75, yw - 0.25, yw, 6.9, 10.2, wallm)
    slab("ev_win_r", 0.75, 3.0, yw - 0.25, yw, 6.9, 10.2, wallm)
    slab("ev_win_lo", -0.75, 0.75, yw - 0.25, yw, 6.9, 7.9, wallm)
    slab("ev_win_hi", -0.75, 0.75, yw - 0.25, yw, 9.4, 10.2, wallm)
    slab("ev_flat_floor", -3.0, 3.0, yw - 3.0, yw - 0.25, 6.85, 6.9, DM.C("flat_carpet", (0.2, 0.17, 0.15), rough=1.0))
    slab("ev_building", -40.0, 40.0, yw - 0.3, yw, 0, 6.9, DM.C("brick_dark2", (0.16, 0.12, 0.1), rough=0.9))
    frm = DM.C("sash", (0.82, 0.8, 0.74), rough=0.6)
    slab("ev_sill_in", -0.85, 0.85, yw - 0.45, yw - 0.2, 7.88, 7.93, frm)
    for (xa, xb) in ((-0.78, -0.72), (0.72, 0.78)):
        slab("ev_sash", xa, xb, yw - 0.18, yw - 0.12, 7.9, 9.4, frm)
    slab("ev_sash_top", -0.75, 0.75, yw - 0.18, yw - 0.06, 9.15, 9.4, frm)
    cm = mat("ev_curtain", tex="evs_curtain_dark.png", tile=0.5, rough=0.95)
    _TL.pleated("ev_curt_l", -1.05, yw - 0.3, -0.5, yw - 0.3, 7.0, 9.6, 4, 0.06, cm)
    pp = (0.62, yw - 0.36, 7.93)
    cyl("ev_plant_pot", 0.055, 0.1, (pp[0], pp[1], pp[2] + 0.05), DM.C("pot2", (0.5, 0.25, 0.14), rough=0.8), seg=12, r2=0.045)
    rr = random.Random(21)
    leaf = DM.C("leaf_dark", (0.08, 0.16, 0.06), rough=0.7)
    for k in range(9):
        a_ = k * 40 + rr.uniform(-12, 12)
        box("ev_leaf", (0.025, 0.01, 0.14 + rr.uniform(0, 0.08)), (pp[0], pp[1], pp[2] + 0.15), leaf,
            rot=(rr.uniform(15, 40), 0, a_))
    # street furniture: sodium lamp posts, parked cars, a bus shelter, bins, debris
    na = DM.C("lamp_post", (0.25, 0.26, 0.26), rough=0.5, metal=0.5)
    sod = (1.0, 0.55, 0.22)
    lamps = o.get("lamps", [(-14.0, -3.3, 1), (-3.0, 3.3, 1), (9.0, -3.3, 1), (16.0, 3.3, 0), (-22.0, 3.3, 1), (22.0, -3.3, 1)])
    for (lx, ly, on) in lamps:
        cyl("ev_post", 0.07, 6.5, (lx, ly, 3.25), na, seg=6)
        s_ = 1 if ly < 0 else -1
        box("ev_arm", (0.08, 1.2, 0.08), (lx, ly + s_ * 0.55, 6.45), na)
        box("ev_head", (0.3, 0.55, 0.12), (lx, ly + s_ * 1.1, 6.38), na)
        quad("ev_head_lit", 0.26, 0.5, (lx, ly + s_ * 1.1, 6.315),
             DM.C(f"sodium_{on}", (1, 0.6, 0.3), emit=sod, emit_strength=9.0 if on else 0.0), rot=(180, 0, 0))
        if on:
            light("ev_sodium", "SPOT", (lx, ly + s_ * 1.1, 6.25), sod, o.get("sodium_e", 2600.0), size=0.2, spot=120)
    cars = o.get("cars", [(-9.0, -2.15, 0, (0.15, 0.2, 0.35)), (-4.5, 2.2, 180, (0.5, 0.48, 0.42)), (3.0, -2.15, 0, (0.08, 0.08, 0.08)),
                          (13.5, 2.2, 180, (0.45, 0.1, 0.08)), (-16.0, 2.2, 180, (0.3, 0.35, 0.2))])
    for k, (cx, cy, yaw, col) in enumerate(cars):
        car(cx, cy, yaw + 90, tuple(col), name=f"ev_parked{k}")
    bx_, by_ = o.get("burning", (-1.6, 0.6))
    car(bx_, by_, o.get("burning_yaw", 72), burnt=True, name="ev_burnt", doors=("fl",))
    px_, py_ = o.get("police", (6.0, -0.4))
    pobs, pf = car(px_, py_, o.get("police_yaw", 115), (0.88, 0.88, 0.9), police=True, doors=("fl",), lights=True, name="ev_pol")
    police_lights(pf, 1.38, period=o.get("beacon_period", 14), energy=o.get("beacon_e", 1400.0))
    # bricks, papers, bins knocked over, a bus shelter
    r = random.Random(13)
    for k in range(26):
        box("ev_brick", (0.22, 0.1, 0.07), (r.uniform(-8, 9), r.uniform(-2.6, 2.8), 0.035), DM.C("brick", (0.45, 0.2, 0.14), rough=0.9),
            rot=(0, 0, r.uniform(0, 180)))
    for k in range(30):
        quad("ev_paper", 0.25, 0.3, (r.uniform(-10, 10), r.uniform(-4.5, 4.5), 0.146 if k % 3 == 0 else 0.006), DM.M_paper(),
             rot=(0, 0, r.uniform(0, 180)))
    cyl("ev_wheelie", 0.3, 0.9, (4.0, 3.6, 0.44), DM.C("wheelie", (0.12, 0.3, 0.15), rough=0.6), seg=8, rot=(90, 0, 30))
    cyl("ev_wheelie2", 0.3, 0.9, (-6.0, -3.6, 0.59), DM.C("wheelie", (0.12, 0.3, 0.15), rough=0.6), seg=8)
    slab("ev_shelter", -11.5, -8.5, 3.4, 3.5, 0.14, 2.4, mat("ev_shelter_gl", (0.6, 0.7, 0.75), rough=0.1, alpha=0.25))
    slab("ev_shelter_roof", -11.6, -8.4, 3.3, 4.4, 2.4, 2.48, DM.C("shelter", (0.3, 0.32, 0.34), rough=0.5, metal=0.5))
    # fire light from the car (flickering), a cold fill so the far facade reads
    if o.get("crowd"):
        # the police lights washing blue over both facades, a bin burning on its side, glass all over the pavement
        for k, (src, aimp, e) in enumerate((((px_ - 0.4, py_ + 0.3, 1.6), (1.0, 5.0, 4.5), 9000.0),
                                            ((px_ - 0.6, py_ - 0.2, 1.6), (-3.0, 5.0, 3.0), 14000.0),
                                            ((px_ - 0.2, py_ - 0.6, 1.5), (2.0, -5.0, 3.0), 6000.0))):
            wl = light(f"ev_pol_wash{k}", "SPOT", src, (0.12, 0.3, 1.0), e, size=0.15, spot=64, shadow=True)
            aim(wl, Vector(aimp) - Vector(src))
            per = o.get("beacon_period", 14)
            seq, last = [], None
            for fr in range(0, NF() + 2):
                st = ((fr + k * 3) % per) < per * 0.5
                if st != last:
                    seq.append((fr, e if st else 0.0))
                    last = st
            key_energy(wl, seq, "CONSTANT")
        bnx, bny = o.get("bin", (-4.7, -2.45))
        cyl("ev_bin_down", 0.3, 0.9, (bnx, bny, 0.3), DM.C("wheelie_burnt", (0.05, 0.06, 0.05), rough=0.8), seg=8, rot=(90, 0, 70))
        box("ev_bin_lid", (0.62, 0.62, 0.04), (bnx - 0.55, bny - 0.2, 0.03), DM.C("wheelie_burnt", (0.05, 0.06, 0.05), rough=0.8),
            rot=(0, 0, 25))
        bl_ = light("ev_bin_fire", "POINT", (bnx, bny, 0.9), (1.0, 0.45, 0.12), 900.0, size=0.4)
        FLICKER.append((bl_, None, 900.0 * _TL.LIGHT_SCALE, "tv", 0.6, 79))
        rg = random.Random(31)
        glints = []
        for k in range(4):
            gm = DM.C(f"glass_glint{k}", (0.7, 0.8, 0.85), rough=0.05, spec=1.0, emit=(0.85, 0.92, 1.0), emit_strength=0.3)
            es = _TL.emission_socket(gm)
            last = None
            for fr in range(0, NF() + 2):
                on = rg.random() < 0.09
                if on != last:
                    es.default_value = 7.0 if on else 0.3
                    es.keyframe_insert("default_value", frame=fr)
                    last = on
            interp(gm.node_tree, "CONSTANT")
            glints.append(gm)
        for k in range(70):          # under the smashed shop windows on the far side and round the police car
            if k < 46:
                gx, gy, gz = rg.uniform(-4.0, 4.0), rg.uniform(3.15, 4.4), 0.146
            else:
                gx, gy, gz = px_ + rg.uniform(-2.5, 1.5), py_ + rg.uniform(-1.5, 1.8), 0.006
            sz = rg.uniform(0.06, 0.14)
            quad("ev_glass", sz, sz * rg.uniform(0.4, 0.9), (gx, gy, gz), glints[k % 4], rot=(rg.uniform(-8, 8), rg.uniform(-8, 8),
                                                                                           rg.uniform(0, 180)))
    fl = light("ev_fire_light", "POINT", (bx_, by_, 1.6), (1.0, 0.45, 0.12), o.get("fire_e", 2400.0), size=0.8)
    FLICKER.append((fl, None, o.get("fire_e", 2400.0) * _TL.LIGHT_SCALE, "tv", 0.55, 77))
    fl2 = light("ev_fire_light2", "POINT", (bx_ + 0.6, by_ - 0.5, 0.6), (1.0, 0.4, 0.1), o.get("fire_e", 2400.0) * 0.35, size=0.4)
    FLICKER.append((fl2, None, o.get("fire_e", 2400.0) * 0.35 * _TL.LIGHT_SCALE, "tv", 0.7, 78))
    light("ev_street_fill", "AREA", (0, -2.0, 12.0), (0.35, 0.4, 0.6), o.get("fill_e", 300.0), size=30.0, size_y=12.0, shadow=False)
    return {"floor": 0.0, "post": _post_people(dict(o, _post_extra=_post_street(o, (bx_, by_), (px_, py_))))}


def _post_street(o, burn, pol):
    def extra(spec, bp, mats, mouth, frames, cam):
        if o.get("crowd"):
            fire(cam, (burn[0], burn[1], 0.5), w=2.9, h=3.1, n=8, seed=12, name="ev_carfire_hi")
            bnx, bny = o.get("bin", (-4.7, -2.45))
            fire(cam, (bnx, bny, 0.1), w=1.0, h=1.4, n=3, seed=14, name="ev_binfire")
            smoke(cam, (bnx, bny, 1.2), n=7, rise=1.1, grow=1.0, size=0.9, period=150, drift=(0.3, 0.1), seed=15, dark=0.05,
                  alpha=0.7, name="ev_binsmoke")
            smoke(cam, (burn[0] + 0.3, burn[1], 3.0), n=10, rise=1.6, grow=1.8, size=2.2, period=200, drift=(0.4, 0.15), seed=16,
                  dark=0.035, alpha=0.8, name="ev_carsmoke2")
            embers(cam, (burn[0], burn[1], 1.2), n=20, h=5.0, seed=17, name="ev_ember2")
        fire(cam, (burn[0], burn[1], 0.55), w=2.2, h=2.3, n=6, seed=2, name="ev_carfire")
        fire(cam, (burn[0] + 0.4, burn[1] - 0.6, 0.1), w=1.0, h=0.9, n=3, seed=5, name="ev_carfire_lo")
        smoke(cam, (burn[0], burn[1], 2.2), n=10, rise=1.3, grow=1.4, size=1.6, period=180, drift=(0.35, 0.1), seed=4, dark=0.05,
              alpha=0.75)
        embers(cam, (burn[0], burn[1], 1.0), n=16, h=4.0, seed=6)
        # a petrol bomb: carried in the thrower's hand, released, arcs onto the road by the police car and bursts
        th = o.get("thrower")
        if th is None:
            return
        arm = find_arm("patient_root" if th == "patient" else f"extra{th}_root")
        f_rel, f_land = o.get("throw", (112, 130))
        land = Vector(o.get("land", (pol[0] - 2.2, pol[1] + 0.6, 0.05)))
        bottle = cyl("ev_bottle", 0.035, 0.24, (0, 0, 0), DM.C("bottle_glass", (0.2, 0.35, 0.15), rough=0.1), seg=8)
        flame = billboard_mesh("ev_rag_flame", 0.14, 0.24, sprite_mat("ev_rag_m", "evs_flame_a.png", 5.0))
        face_cam(flame, cam)
        p_rel = None
        for f in range(1, frames + 1):
            if f <= f_rel:
                hp, hm = bone_world(arm, "RightHand", f)
                p = hp + Vector((0, 0, 0.05))
                p_rel = p.copy()
            elif f <= f_land:
                u = (f - f_rel) / (f_land - f_rel)
                p = p_rel.lerp(land, u)
                p.z += 4.0 * 2.0 * u * (1 - u)
            else:
                p = Vector((0, 0, -50))
            bottle.location = p
            bottle.rotation_euler = (f * 0.5 if f > f_rel else 0.3, 0, 0)
            flame.location = p + Vector((0, 0, 0.1))
            bottle.keyframe_insert("location", frame=f)
            bottle.keyframe_insert("rotation_euler", frame=f)
            flame.keyframe_insert("location", frame=f)
        bpy.context.scene.frame_set(1)
        burst = fire(cam, (land.x, land.y, 0.0), w=1.6, h=1.5, n=4, seed=9, name="ev_burst")
        grow = pivot("ev_burst_piv", (land.x, land.y, 0.0))
        for ob in burst:
            parent_keep(ob, grow)
        for f, s_ in ((0, 0.001), (f_land - 1, 0.001), (f_land, 0.5), (f_land + 3, 1.5), (f_land + 12, 1.0), (frames + 1, 1.0)):
            grow.scale = (s_, s_, s_)
            grow.keyframe_insert("scale", frame=f)
        interp(grow, "LINEAR")
        bl = light("ev_burst_light", "POINT", (land.x, land.y, 0.8), (1.0, 0.5, 0.15), 0.0, size=0.5)
        key_energy(bl, [(1, 0), (f_land - 1, 0), (f_land, 3800), (f_land + 6, 1600), (frames, 1300)], "LINEAR")
    return extra


# ================================================================================================ 7. MINISTRY
def set_ev_ministry(o):
    """A deputy secretary's office, abandoned in a hurry: papers everywhere, the chair over, drawers pulled out, the
    portrait gone from the wall, the TV on the emergency card, the desk phone ringing to nobody."""
    world((0.5, 0.53, 0.56), 0.28)
    x0, x1, y0, y1, h = -2.8, 2.8, -2.8, 2.8, 3.0
    R = DM.Room(x0, x1, y0, y1, h)
    dw = DM.M_wood()
    room(x0, x1, y0, y1, h, mat("ev_parquet", tex="wood.png", tile=0.6, rough=0.5, spec=0.5),
         mat("ev_wallpaper", tex="evs_wallpaper_min.png", tile=1.1, rough=0.85), mat("plaster", (0.86, 0.84, 0.8), rough=0.9),
         low_m=mat("ev_dado", tex="wood.png", tile=0.8, rough=0.6), low_h=1.0, skirting=dw)
    slab("ev_dado_rail", x0, x1, y1 - 0.04, y1, 0.98, 1.04, dw)
    slab("ev_dado_rail", x0, x0 + 0.04, y0, y1, 0.98, 1.04, dw)
    slab("ev_dado_rail", x1 - 0.04, x1, y0, y1, 0.98, 1.04, dw)
    slab("ev_cornice", x0, x1, y1 - 0.08, y1, h - 0.1, h, DM.M_cream())
    # window behind the desk, blinds down
    S.window("ev_mwin", "back", (0.2, y1), 1.75, 1.6, 1.3, "window_day.png", strength=o.get("win_emit", 1.1), blinds=True)
    DM.window_light(R, "back", 0.2, 1.75, 1.6, 1.3, (0.78, 0.84, 0.95), o.get("win_e", 140.0))
    # the desk: top, pedestals, modesty panel; on it the lamp, phone, nameplate, papers, a tipped pen pot
    slab("ev_desk_top", -1.0, 1.0, 1.0, 1.9, 0.74, 0.79, dw)
    slab("ev_desk_ped", -0.98, -0.45, 1.05, 1.85, 0, 0.74, dw)
    slab("ev_desk_ped", 0.45, 0.98, 1.05, 1.85, 0, 0.74, dw)
    slab("ev_desk_panel", -0.45, 0.45, 1.05, 1.1, 0.25, 0.74, dw)
    box("ev_drawer_out", (0.48, 0.5, 0.16), (0.72, 0.85, 0.55), dw)
    box("ev_drawer_out", (0.48, 0.4, 0.16), (-0.72, 0.9, 0.3), dw)
    box("ev_blotter", (0.6, 0.42, 0.006), (0.0, 1.45, 0.793), DM.C("blotter", (0.1, 0.25, 0.15), rough=0.9))
    brass = DM.C("brass", (0.6, 0.45, 0.2), rough=0.3, metal=0.8)
    box("ev_nameplate_b", (0.52, 0.03, 0.1), (0.0, 1.03, 0.84), brass, rot=(-12, 0, 0))
    S.sign("ev_nameplate", "evs_sign_ministry.png", 0.5, 0.086, (0.0, 1.012, 0.842), (78, 0, 0))
    DM.phone_desk(0.6, 1.5, 0.79, yaw=-20, colr=(0.12, 0.12, 0.12))
    led = DM.C("line_led", (1, 0.2, 0.1), emit=(1.0, 0.2, 0.1), emit_strength=8.0)
    box("ev_phone_led", (0.025, 0.025, 0.012), (0.48, 1.4, 0.85), led)
    DM.blink(led, 24, 0.5)
    # a green banker's lamp, still on
    cyl("ev_blamp_base", 0.07, 0.03, (-0.6, 1.65, 0.805), brass, seg=10)
    cyl("ev_blamp_stem", 0.012, 0.3, (-0.6, 1.65, 0.95), brass, seg=6)
    shade = DM.C("bankers_green", (0.05, 0.3, 0.12), emit=(0.3, 0.6, 0.3), emit_strength=0.6, rough=0.3)
    cyl("ev_blamp_shade", 0.11, 0.1, (-0.6, 1.62, 1.1), shade, seg=10, rot=(90, 0, 0), r2=0.08)
    bl = light("ev_blamp", "POINT", (-0.6, 1.55, 1.04), (1.0, 0.8, 0.5), o.get("blamp_e", 22.0), size=0.05)
    FLICKER.append((bl, None, o.get("blamp_e", 22.0) * _TL.LIGHT_SCALE, "lamp", 0.3, 81))
    r = random.Random(21)
    docs = [mat(f"ev_doc{k}", tex=f"evs_doc{k}.png", uv_fixed=True, rough=0.9) for k in range(3)]
    for k in range(9):
        quad("ev_deskdoc", 0.21, 0.29, (r.uniform(-0.8, 0.8), r.uniform(1.15, 1.8), 0.795 + k * 0.001), docs[k % 3],
             rot=(0, 0, r.uniform(-60, 60)))
    cyl("ev_penpot", 0.04, 0.1, (0.25, 1.75, 0.83), DM.C("penpot", (0.15, 0.15, 0.16), rough=0.4), seg=8, rot=(90, 0, 30))
    # the chair, on its back behind the desk
    ch = DM.C("leather_ox", (0.25, 0.08, 0.06), rough=0.45)
    f = DM.F(0.25, 2.25, 0.0, 15)
    f.box("ev_chair_seat", (0.55, 0.5, 0.1), 0, 0, 0.3, ch, rot=(80, 0, 0))
    f.box("ev_chair_back", (0.55, 0.7, 0.12), 0, -0.4, 0.07, ch)
    f.cyl("ev_chair_pole", 0.03, 0.35, 0, 0.25, 0.3, DM.M_chrome(), seg=6, rot=(80, 0, 0))
    # filing cabinets on the right wall, drawers yanked out, folders on the floor
    fcm = DM.C("filing2", (0.52, 0.54, 0.5), rough=0.5, metal=0.3)
    for k, yy in enumerate((0.2, 0.75)):
        slab("ev_filing", x1 - 0.62, x1, yy - 0.24, yy + 0.24, 0, 1.32, fcm)
        for d_, zz in enumerate((0.2, 0.52, 0.84, 1.16)):
            out = 0.0 if (k + d_) % 3 else 0.35
            slab("ev_fdrawer", x1 - 0.64 - out, x1 - 0.6, yy - 0.22, yy + 0.22, zz - 0.13, zz + 0.13, fcm)
            box("ev_fhandle", (0.02, 0.12, 0.03), (x1 - 0.66 - out, yy, zz + 0.05), DM.M_chrome())
    for k in range(6):
        box("ev_folder", (0.24, 0.32, 0.02), (x1 - r.uniform(0.9, 1.6), r.uniform(-0.4, 1.2), 0.01 + k * 0.002),
            DM.C(f"folder{k % 3}", [(0.7, 0.55, 0.3), (0.3, 0.45, 0.6), (0.6, 0.2, 0.15)][k % 3], rough=0.8), rot=(0, 0, r.uniform(0, 180)))
    # papers all over the floor; a few stir in the draught
    papers = []
    for k in range(46):
        x = r.uniform(-2.4, 2.3)
        y = r.uniform(-2.2, 2.4)
        if -1.05 < x < 1.05 and 1.0 < y < 1.95:
            continue
        papers.append(quad("ev_floordoc", 0.21, 0.29, (x, y, 0.003 + (k % 7) * 0.0006), docs[k % 3], rot=(0, 0, r.uniform(0, 360))))
    for k, q in enumerate(papers[:7]):
        ph = r.uniform(0, 6)
        base_r = q.rotation_euler.z
        bx, by = q.location.x, q.location.y
        for fr_ in range(1, NF() + 1, 3):
            t = fr_ / 30.0
            gust = max(0.0, math.sin(t * 1.3 + ph)) ** 3
            q.rotation_euler = (math.radians(6 * gust * math.sin(t * 9 + k)), 0, base_r + 0.25 * gust * math.sin(t * 3 + k))
            q.location = (bx + 0.06 * gust * math.sin(t * 2 + k), by + 0.04 * gust, 0.003 + 0.02 * gust)
            q.keyframe_insert("rotation_euler", frame=fr_)
            q.keyframe_insert("location", frame=fr_)
    # where the portrait was: a clean rectangle and the nail; the portrait face down on the floor; flag + crest
    S.on_left("ev_ghost", "evs_ghost_frame.png", 0.7, 0.92, x0, 0.6, 1.85)
    box("ev_nail", (0.03, 0.01, 0.01), (x0 + 0.01, 0.6, 2.36), DM.M_grey())
    box("ev_portrait_down", (0.74, 0.96, 0.04), (x0 + 0.75, 0.2, 0.02), DM.C("frame_gilt", (0.55, 0.42, 0.18), rough=0.4, metal=0.6),
        rot=(0, 0, 12))
    S.on_back("ev_crest", "evs_crest.png", 0.42, 0.49, -1.75, y1, 2.2)
    cyl("ev_flagpole", 0.018, 2.3, (2.25, 2.3, 1.15), brass, seg=6)
    ball("ev_flagtop", 0.04, (2.25, 2.3, 2.33), brass)
    DM.bulge_quad("ev_flag", 0.9, 0.6, 0.06, (2.25 - 0.47, 2.31, 1.95), tex_mat("ev_flag_m", "evs_flag.png", rough=0.9), (90, 0, 8))
    cyl("ev_flagbase", 0.16, 0.06, (2.25, 2.3, 0.03), brass, seg=10)
    # bookcase on the left wall, a notice by the door, the TV on a bracket in the corner
    for zz in (0.1, 0.55, 1.0, 1.45, 1.9):
        slab("ev_shelf", x0, x0 + 0.35, -2.0, -0.8, zz, zz + 0.03, dw)
        if zz < 1.8:
            DM.binder_row(x0 + 0.18, -1.4, zz + 0.03, n=7, yaw=90)
    slab("ev_shelf_side", x0, x0 + 0.35, -2.03, -2.0, 0, 2.0, dw)
    slab("ev_shelf_side", x0, x0 + 0.35, -0.8, -0.77, 0, 2.0, dw)
    S.on_right("ev_closed", "evs_note_closed.png", 0.36, 0.27, x1, -1.6, 1.5)
    m = cells_mat("ev_ebs_pic", "evs_ebs.png", 2, o.get("tv_cuts", [[0, 0], [70, 1]]), emit=1.8)
    tvf = DM.F(x1 - 0.42, y0 + 0.9, 0, -125)
    tvf.box("ev_tv_bracket", (0.06, 0.4, 0.06), 0, 0.35, 1.95, DM.M_grey())
    crt_case(tvf, 2.12, 0.5, m, glow=12.0, flicker=0.25, name="ev_mtv")
    # light: a dying tube, the grey window
    for k, (x, y) in enumerate(((0.0, 1.0), (0.0, -1.2))):
        fluoro(f"ev_mtube{k}", (x, y, h - 0.04), energy=o.get("tube_e", 55.0) if k == 0 else 0.0, flicker=0.75 if k == 0 else 0.0,
               seed=500 + k, dead=k == 1)
    DM.tubes("ev_mtube", DM.TUBE, 1.0)
    DM.smoke_detector(-1.0, -0.5, h)
    return {"floor": 0.0}


# ================================================================================================ 8. ICE RINK
def set_ev_rink(o):
    """An ice rink turned into a temporary mortuary: rows of body bags on the ice under hard lights, the scoreboard
    still hanging over centre ice. The ice spans x -15..15, y 0..15; the camera is up in the near stand (y<0)."""
    world((0.35, 0.4, 0.45), 0.1)
    X0, X1, Y0, Y1 = -15.0, 15.0, 0.0, 15.0
    quad("ev_ice", X1 - X0, Y1 - Y0, (0, (Y0 + Y1) / 2, 0.0), mat("ev_ice_m", o.get("ice_col", (0.62, 0.66, 0.7)), tex="evs_ice.png",
                                                                  tile=6.0, rough=0.12, spec=0.8),
         rot=(0, 0, 0))
    red = DM.C("rink_red", (0.7, 0.06, 0.05), rough=0.3)
    blue = DM.C("rink_blue", (0.08, 0.15, 0.6), rough=0.3)
    for (yy, mm, w) in ((7.5, red, 0.3), (4.2, blue, 0.3), (10.8, blue, 0.3), (1.3, red, 0.06), (13.7, red, 0.06)):
        quad("ev_line", X1 - X0, w, (0, yy, 0.004), mm, rot=(0, 0, 0))
    # dasher boards round the ice with ads, glass above them
    bm = mat("ev_boards", (0.95, 0.95, 0.93), rough=0.4)
    cap = DM.C("board_cap", (0.9, 0.75, 0.1), rough=0.4)
    for (xa, xb, ya, yb) in ((X0, X1, Y0 - 0.12, Y0), (X0, X1, Y1, Y1 + 0.12), (X0 - 0.12, X0, Y0, Y1), (X1, X1 + 0.12, Y0, Y1)):
        slab("ev_board", xa, xb, ya, yb, 0, 1.07, bm)
        slab("ev_board_cap", xa - 0.02, xb + 0.02, ya - 0.02, yb + 0.02, 1.07, 1.12, cap)
    ads = tex_mat("ev_ads", "evs_rink_ads.png", rough=0.5)
    for k in range(6):
        quad("ev_ad_far", 5.0, 0.62, (X0 + 2.5 + k * 5.0, Y1 - 0.004, 0.55), ads, rot=(90, 0, 180))
        quad("ev_ad_near", 5.0, 0.62, (X0 + 2.5 + k * 5.0, Y0 + 0.004, 0.55), ads, rot=(90, 0, 0))
    glass = mat("ev_rink_glass", (0.8, 0.9, 0.95), rough=0.05, spec=0.9, alpha=0.08)
    for (w_, loc, rot) in ((X1 - X0, (0, Y1 + 0.06, 2.0), (90, 0, 0)), (Y1 - Y0, (X0 - 0.06, 7.5, 2.0), (90, 0, 90)),
                           (Y1 - Y0, (X1 + 0.06, 7.5, 2.0), (90, 0, -90))):
        quad("ev_glass", w_, 1.8, loc, glass, rot=rot)
    S.sign("ev_mort_sign", "evs_sign_mortuary.png", 2.2, 0.62, (-4.0, Y1 - 0.01, 1.55), (90, 0, 180))
    S.sign("ev_mort_sign2", "evs_sign_mortuary.png", 2.2, 0.62, (5.5, Y1 - 0.01, 1.55), (90, 0, 180))
    # stands: far side rises behind the glass, near side under the camera; concrete walls and a dark roof
    seat = mat("ev_seats", tex="evs_seats.png", tile=0.8, rough=0.6)
    conc = mat("ev_conc", (0.55, 0.55, 0.55), tex="concrete.png", tile=2.0, rough=0.8)
    for k in range(9):
        slab("ev_stand_far", X0 - 2, X1 + 2, Y1 + 0.6 + k * 0.8, Y1 + 1.4 + k * 0.8, 0, 0.5 + k * 0.45, seat if k % 2 == 0 else conc)
        slab("ev_stand_near", X0 - 2, X1 + 2, Y0 - 1.4 - k * 0.8, Y0 - 0.6 - k * 0.8, 0, 0.5 + k * 0.45, seat if k % 2 == 0 else conc)
    slab("ev_wall_far", X0 - 4, X1 + 4, Y1 + 8.0, Y1 + 8.4, 0, 14.0, conc)
    slab("ev_wall_l", X0 - 4.4, X0 - 4.0, Y0 - 9.0, Y1 + 8.4, 0, 14.0, conc)
    slab("ev_wall_r", X1 + 4.0, X1 + 4.4, Y0 - 9.0, Y1 + 8.4, 0, 14.0, conc)
    slab("ev_roof", X0 - 4.4, X1 + 4.4, Y0 - 9.0, Y1 + 8.4, 14.0, 14.3, DM.C("roof_dark", (0.3, 0.31, 0.32), rough=0.8))
    light("ev_roof_bounce", "AREA", (0, 7.5, 10.5), (0.7, 0.78, 0.85), o.get("bounce_e", 900.0), size=34.0, size_y=24.0, rot=(180, 0, 0),
          shadow=False)
    truss = DM.C("truss", (0.25, 0.26, 0.28), rough=0.5, metal=0.6)
    for k in range(7):
        yy = Y0 - 2.0 + k * 3.2
        slab("ev_truss", X0 - 4, X1 + 4, yy - 0.12, yy + 0.12, 12.6, 12.85, truss)
        slab("ev_truss_lo", X0 - 4, X1 + 4, yy - 0.06, yy + 0.06, 11.6, 11.72, truss)
    # metal halide lights over the ice (cold, hard), a couple dead
    halide = (0.85, 0.95, 1.0)
    k = 0
    for yy in (2.0, 7.0, 12.0):
        for xx in (-10.0, -5.0, 0.0, 5.0, 10.0):
            on = k not in o.get("dead", [3, 11])
            cyl("ev_halide", 0.35, 0.4, (xx, yy, 11.3), DM.C("halide_body", (0.3, 0.3, 0.32), rough=0.4, metal=0.5), seg=10, r2=0.45)
            quad("ev_halide_face", 0.75, 0.75, (xx, yy, 11.09),
                 DM.C(f"halide_{on}", (1, 1, 1), emit=halide, emit_strength=14.0 if on else 0.0), rot=(180, 0, 0))
            if on:
                light("ev_halide_spot", "SPOT", (xx, yy, 11.0), halide, o.get("halide_e", 5200.0), size=0.3, spot=70)
            k += 1
    # the scoreboard over centre ice
    sbx, sby, sbz = 0.0, 7.5, 7.6
    box("ev_sb", (2.4, 2.4, 1.3), (sbx, sby, sbz), DM.C("scoreboard_body", (0.06, 0.06, 0.07), rough=0.5))
    sm = tex_mat("ev_sb_face", "evs_scoreboard.png", emit=1.6, rough=0.3)
    for yaw in (0, 90, 180, 270):
        rr = math.radians(yaw)
        quad("ev_sb_face", 2.2, 1.1, (sbx + math.sin(rr) * 1.205, sby - math.cos(rr) * 1.205, sbz), sm, rot=(90, 0, yaw))
    for dx in (-0.9, 0.9):
        cyl("ev_sb_cable", 0.01, 5.0, (sbx + dx, sby, sbz + 0.65 + 2.5), DM.M_grey(), seg=4)
    # the dead: rows of bags with aisles between, one more on a gurney by the gate, cones
    rows = o.get("rows", [(1.8, 13), (4.6, 13), (7.4, 9), (10.2, 13), (13.0, 11)])
    kk = 0
    for (yy, n) in rows:
        for i in range(n):
            x = -9.6 + i * 1.6
            if (kk * 7) % 23 == 5:
                kk += 1
                continue
            rj = random.Random(kk + 300)
            body_bag(x + rj.uniform(-0.12, 0.12), yy + rj.uniform(-0.18, 0.18), yaw=rj.uniform(-7, 7), k=kk)
            kk += 1
    DM.gurney(-12.4, 1.6, yaw=90, load="body")
    for (x, y) in ((-11.0, 3.2), (-11.0, 6.0), (-11.0, 8.8)):
        cyl("ev_cone", 0.12, 0.35, (x, y, 0.175), DM.C("cone", (0.9, 0.4, 0.05), rough=0.5), seg=8, r2=0.02)
    light("ev_rink_fill", "AREA", (0, 7.5, 9.0), (0.6, 0.7, 0.8), o.get("fill_e", 160.0), size=26.0, size_y=14.0, shadow=False)
    return {"floor": 0.0, "post": _post_people(dict(o, _post_extra=_post_mask(o)))}


def _post_mask(o):
    def extra(spec, bp, mats, mouth, frames, cam):
        # a paper respirator on the worker's face (the patient), following the head
        if spec.get("mask"):
            arm = find_arm("patient_root")
            mp, fwd, up = mouth[0]
            m_ = ball("ev_mask", 0.065, tuple(mp + fwd * 0.03 + up * 0.012), DM.C("mask_white", (0.92, 0.93, 0.92), rough=0.8),
                      subdiv=2, scale=(1.15, 0.7, 0.85))
            attach(m_, arm, "Head", 1)
    return extra


# ------------------------------------------------------------------------------------------------ light through openings
def holed_wall(name, wall, fixed, t, a0, a1, h, holes, m):
    """A wall with real openings (so a sun can shine through): wall 'x' runs along x at y=fixed..fixed+t, wall 'y'
    along y at x=fixed..fixed+t; holes = [(u0, u1, z0, z1), ...] along the wall."""
    def col(ua, ub, za, zb):
        if ub - ua < 1e-4 or zb - za < 1e-4:
            return
        if wall == "x":
            slab(name, ua, ub, fixed, fixed + t, za, zb, m)
        else:
            slab(name, fixed, fixed + t, ua, ub, za, zb, m)
    cur = a0
    for (u0, u1, z0, z1) in sorted(holes):
        col(cur, u0, 0, h)
        col(u0, u1, 0, z0)
        col(u0, u1, z1, h)
        cur = u1
    col(cur, a1, 0, h)


def aim(ob, d):
    """Point a light (its -Z) along direction d."""
    ob.rotation_euler = Vector(d).normalized().to_track_quat("-Z", "Y").to_euler()


def sun_dir(az, el):
    """Direction the sunlight travels: az = compass of travel in degrees (0 = -Y, 90 = +X), el = elevation of the sun."""
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), -math.sin(e)))


def no_shadow(ob):
    try:
        ob.visible_shadow = False
    except AttributeError:
        pass


def backdrop(name, tex, w, h, loc, rot, emit, keys=None):
    """A painted view outside an opening: emissive, casts no shadow (the sun passes it); emission optionally keyed."""
    m = mat(name, tex=tex, uv_fixed=True, tex_emit=True, emit_strength=emit, rough=0.9)
    q = quad(name, w, h, loc, m, rot=rot)
    no_shadow(q)
    if keys:
        es = _TL.emission_socket(m)
        for f, v in keys:
            es.default_value = v
            es.keyframe_insert("default_value", frame=f)
        interp(m.node_tree, "LINEAR")
    return q, m


def vial(x, y, z, k=0, h=0.055, r=0.012):
    gl = DM.C("vial_glass", (0.85, 0.9, 0.95), rough=0.05, alpha=0.45)
    liq = DM.C("vial_liq", (0.95, 0.9, 0.75), rough=0.1, alpha=0.8)
    cyl("ev_vial", r, h, (x, y, z + h / 2), gl, seg=8)
    cyl("ev_vial_liq", r * 0.85, h * 0.55, (x, y, z + h * 0.3), liq, seg=8)
    cyl("ev_vial_cap", r * 1.05, 0.012, (x, y, z + h + 0.006), DM.C(f"vcap{k % 2}", ((0.75, 0.1, 0.1), (0.85, 0.65, 0.1))[k % 2],
                                                                      rough=0.4), seg=8)


def office_chair(x, y, yaw=0.0, colr=(0.12, 0.12, 0.14)):
    """A 90s swivel chair (seat 0.47, back at local +Y like plastic_chair)."""
    f = DM.F(x, y, 0, yaw)
    fab = DM.C(f"chairfab_{colr}", colr, rough=0.95)
    f.box("ev_ochair_seat", (0.48, 0.46, 0.08), 0, 0, 0.47, fab)
    f.box("ev_ochair_back", (0.44, 0.07, 0.5), 0, 0.25, 0.82, fab, rot=(-6, 0, 0))
    f.box("ev_ochair_bar", (0.05, 0.05, 0.3), 0, 0.25, 0.5, DM.M_black())
    f.cyl("ev_ochair_post", 0.025, 0.36, 0, 0, 0.24, DM.M_chrome(), seg=6)
    for k in range(5):
        a = math.radians(k * 72)
        f.box("ev_ochair_leg", (0.04, 0.3, 0.03), math.sin(a) * 0.15, math.cos(a) * 0.15, 0.06, DM.M_black(), rot=(0, 0, -k * 72))


# ================================================================================================ 9. VACCINE
def set_ev_clinic(o):
    """A church hall turned vaccination centre on a bright autumn morning: sun through the high windows, a trestle
    table of vials, the NOW SERVING board clicking over, people waiting on folding chairs, a stage at the back."""
    world((0.6, 0.6, 0.58), 0.3)
    x0, x1, y0, y1, h = -4.0, 4.0, -3.6, 4.2, 3.8
    R = DM.Room(x0, x1, y0, y1, h)
    floor = mat("ev_hall_floor", (0.85, 0.72, 0.55), tex="wood_light.png", tile=0.7, rough=0.45, spec=0.5)
    wallm = mat("ev_hall_wall", (0.93, 0.9, 0.8), tex="plaster_kitchen.png", tile=1.6, rough=0.9)
    low = mat("ev_hall_low", (0.42, 0.55, 0.45), tex="plaster_kitchen.png", tile=1.6, rough=0.7)
    room(x0, x1, y0, y1, h, floor, wallm, mat("ev_hall_ceil", (0.9, 0.88, 0.84), rough=0.9), low_m=low, low_h=1.15,
         skirting=DM.M_wood(), open_walls=("right",))
    # the right wall has three tall windows: real openings, the morning sun comes through them across the floor
    wins = [(-2.4, -1.3, 1.5, 3.3), (-0.4, 0.7, 1.5, 3.3), (1.6, 2.7, 1.5, 3.3)]
    holed_wall("ev_hall_rwall", "y", x1, 0.12, y0, y1, h, wins, wallm)
    slab("ev_hall_rlow", x1 - 0.005, x1, y0, y1, 0, 1.15, low)
    frm = DM.C("hall_frame", (0.92, 0.92, 0.88), rough=0.5)
    for (u0, u1, z0, z1) in wins:
        for zz in (z0, (z0 + z1) / 2, z1):
            box("ev_hwin_bar", (0.06, u1 - u0, 0.05), (x1 + 0.04, (u0 + u1) / 2, zz), frm)
        for uu in (u0, (u0 + u1) / 2, u1):
            box("ev_hwin_mull", (0.06, 0.05, z1 - z0), (x1 + 0.04, uu, (z0 + z1) / 2), frm)
        box("ev_hwin_sill", (0.2, u1 - u0 + 0.1, 0.04), (x1 - 0.06, (u0 + u1) / 2, z0 - 0.02), frm)
    backdrop("ev_hall_sky", "window_day.png", 14.0, 6.0, (x1 + 2.5, 0.2, 2.6), (90, 0, 90), o.get("sky_emit", 1.6))
    sun = light("ev_hall_sun", "SUN", (x1 + 3, 0, 5), (1.0, 0.88, 0.7), o.get("sun_e", 3.2))
    aim(sun, sun_dir(-62, 26))
    sun.data.angle = math.radians(1.5)
    for (u0, u1, z0, z1) in wins:
        DM.area("ev_hwin_light", (x1 - 0.1, (u0 + u1) / 2, (z0 + z1) / 2), (0, -90, 0), z1 - z0, u1 - u0, (0.85, 0.9, 1.0),
                o.get("win_e", 60.0), shadow=False)
    # the stage at the back: apron, maroon curtains, stacked chairs; the banner over it
    stg = DM.C("stage_wood", (0.35, 0.22, 0.12), rough=0.6)
    slab("ev_stage", -3.0, 3.0, 3.0, y1, 0, 0.75, mat("ev_stage_top", (0.7, 0.55, 0.4), tex="wood.png", tile=0.6, rough=0.5))
    slab("ev_stage_front", -3.0, 3.0, 2.98, 3.0, 0, 0.75, stg)
    cur = mat("ev_stage_curtain", (0.45, 0.06, 0.08), tex="curtain_ward.png", tile=0.6, rough=0.95)
    _TL.pleated("ev_curt_l", -3.0, 3.6, -1.2, 3.6, 0.75, 3.5, 6, 0.14, cur)
    _TL.pleated("ev_curt_r", 1.2, 3.6, 3.0, 3.6, 0.75, 3.5, 6, 0.14, cur)
    slab("ev_curt_back", -1.2, 1.2, 4.05, 4.1, 0.75, 3.5, DM.C("stage_dark", (0.12, 0.05, 0.06), rough=0.95))
    slab("ev_proscen", -3.2, 3.2, 2.9, 3.0, 3.4, 3.8, wallm)
    S.sign("ev_vax_banner", "evs_sign_vaccine.png", 2.2, 0.85, (0.0, 2.88, 2.75), (90, 0, 0))
    for k in range(6):
        box("ev_stack_seat", (0.44, 0.42, 0.04), (2.2, 3.5, 0.75 + 0.45 + k * 0.08), DM.C("stack_blue", (0.15, 0.3, 0.6), rough=0.45))
    box("ev_stack_back", (0.44, 0.04, 0.5), (2.2, 3.7, 1.55), DM.C("stack_blue", (0.15, 0.3, 0.6), rough=0.45))
    # the vaccination station: trestle table with a paper cloth, tray of vials, cool box, sharps bin, swabs
    tx0, tx1, ty0, ty1 = -0.75, 0.95, 1.05, 1.7
    slab("ev_trestle", tx0, tx1, ty0, ty1, 0.72, 0.75, DM.C("trestle", (0.55, 0.42, 0.28), rough=0.6))
    quad("ev_cloth", tx1 - tx0 + 0.04, ty1 - ty0 + 0.04, ((tx0 + tx1) / 2, (ty0 + ty1) / 2, 0.753), DM.M_paper(), rot=(0, 0, 0))
    for dx in (tx0 + 0.1, tx1 - 0.1):
        for a in (-12, 12):
            box("ev_trestle_leg", (0.03, 0.03, 0.76), (dx, (ty0 + ty1) / 2 + a * 0.012, 0.37), DM.M_grey(), rot=(a, 0, 0))
    box("ev_tray", (0.36, 0.26, 0.02), (0.05, 1.3, 0.765), DM.C("tray_steel", (0.7, 0.72, 0.74), rough=0.3, metal=0.7))
    for i in range(5):
        for j in range(3):
            vial(-0.08 + i * 0.065, 1.22 + j * 0.07, 0.775, k=i + j)
    box("ev_coolbox", (0.42, 0.3, 0.3), (0.62, 1.42, 0.9), DM.C("coolbox", (0.12, 0.35, 0.7), rough=0.4))
    box("ev_coolbox_lid", (0.44, 0.32, 0.04), (0.62, 1.42, 1.07), DM.M_white())
    box("ev_sharps", (0.2, 0.15, 0.24), (-0.55, 1.4, 0.87), DM.C("sharps_y", (0.95, 0.8, 0.1), rough=0.5))
    box("ev_sharps_lid", (0.21, 0.16, 0.03), (-0.55, 1.4, 1.0), DM.C("sharps_r", (0.8, 0.1, 0.08), rough=0.5))
    cyl("ev_swab_jar", 0.06, 0.12, (-0.3, 1.5, 0.81), DM.C("jar", (0.85, 0.9, 0.95), rough=0.05, alpha=0.4), seg=10)
    ball("ev_swabs", 0.05, (-0.3, 1.5, 0.82), DM.M_white(), subdiv=1)
    box("ev_gloves", (0.24, 0.12, 0.08), (-0.25, 1.22, 0.79), DM.C("glovebox", (0.3, 0.5, 0.85), rough=0.6))
    box("ev_cards", (0.15, 0.1, 0.03), (0.4, 1.15, 0.77), DM.C("cards", (0.95, 0.9, 0.6), rough=0.8))
    # NOW SERVING board on the stage front, a poster, the queue rope, the patient's chair
    ns = cells_mat("ev_now_serving", "evs_now_serving.png", 2, [(0, 0), (o.get("next_at", 20), 1)], emit=2.4)
    box("ev_ns_case", (0.72, 0.08, 0.36), (-1.9, 2.92, 1.25), DM.M_black())
    quad("ev_ns_face", 0.62, 0.3, (-1.9, 2.875, 1.25), ns, rot=(90, 0, 0))
    S.on_left("ev_sleeve", "evs_poster_sleeve.png", 0.5, 0.7, x0, 0.4, 1.7)
    S.on_left("ev_sleeve2", "evs_poster_sleeve.png", 0.5, 0.7, x0, -1.6, 1.7)
    for (px, py) in ((1.6, -0.6), (1.6, -2.2)):
        cyl("ev_rope_post", 0.03, 0.95, (px, py, 0.475), DM.C("brass2", (0.65, 0.5, 0.2), rough=0.3, metal=0.8), seg=8)
        cyl("ev_rope_base", 0.14, 0.03, (px, py, 0.015), DM.C("brass2", (0.65, 0.5, 0.2), rough=0.3, metal=0.8), seg=10)
    DM.cable(DM.sag((1.6, -0.6, 0.9), (1.6, -2.2, 0.9), 0.18, 8), 0.02, DM.C("rope_red", (0.55, 0.05, 0.06), rough=0.8), "ev_rope")
    pc = o.get("pchair", (0.0, 0.42, 0))
    S.plastic_chair(pc[0], pc[1], yaw=pc[2], colr=(0.15, 0.3, 0.6))
    for (cx, cy) in o.get("queue", [(-2.55, -0.9), (-2.55, -0.3), (-2.55, 0.3), (-2.55, 0.9), (-2.55, 1.5)]):
        S.plastic_chair(cx, cy, yaw=90, colr=(0.15, 0.3, 0.6))
    for k in range(3):
        S.plastic_chair(-1.2 + k * 0.5, -2.9, yaw=0, colr=(0.15, 0.3, 0.6))
    DM.coat_stand(-3.6, -3.1)
    # hall pendants (on) and a radiator
    for (lx, ly) in ((-2.0, -1.5), (2.0, -1.5), (-2.0, 1.5), (2.0, 1.5)):
        cyl("ev_pend_rod", 0.01, 0.9, (lx, ly, h - 0.45), DM.M_grey(), seg=4)
        cyl("ev_pend_shade", 0.28, 0.22, (lx, ly, h - 1.0), DM.C("pend_shade", (0.9, 0.9, 0.85), emit=(1.0, 0.9, 0.75),
                                                                     emit_strength=1.2, rough=0.6), seg=12, r2=0.12)
        light("ev_pend", "POINT", (lx, ly, h - 1.1), (1.0, 0.88, 0.72), o.get("pend_e", 110.0), size=0.2)
    DM.radiator(R, "left", -2.6, 1.4)
    return {"floor": 0.0, "chair_seat": 0.45, "post": _post_people(dict(o, _post_extra=_post_clinic(o)))}


def sleeve_rolled(arm, side="Left", skin=(0.8, 0.6, 0.48), shirt=(0.9, 0.9, 0.88), at=0.38, frame=1):
    """Roll one shirt sleeve up past the elbow to the upper arm: the sleeve below the roll is recoloured to skin (texture
    folds kept), and a rolled cuff of shirt sits round the upper arm."""
    import numpy as np
    b_up = arm.data.bones[f"{side}Arm"]
    h, t = b_up.head_local.copy(), b_up.tail_local.copy()
    ax = t - h
    ln = ax.length
    ax.normalize()
    names = {f"{side}Arm", f"{side}ForeArm", f"{side}Hand"}

    def mask(m):
        me = m.data
        gidx = {g.index: g.name for g in m.vertex_groups}
        w = np.zeros(len(me.vertices), np.float32)
        for v in me.vertices:
            wa = sum(g.weight for g in v.groups if gidx.get(g.group) in names)
            if wa <= 0.05:
                continue
            u = (v.co - h).dot(ax) / ln
            w[v.index] = min(1.0, wa * 1.3) * min(1.0, max(0.0, (u - at) / 0.06))
        return w

    costume(arm, [(mask, skin, 1.0)], char="office")
    # the rolled cuff round the arm at the roll line, as posed at `frame`
    hp, hm = bone_world(arm, f"{side}Arm", frame)
    tp = arm.matrix_world @ arm.pose.bones[f"{side}Arm"].tail
    d = tp - hp
    cuff = cyl("ev_cuff", 0.05, 0.05, (0, 0, 0), DM.C("cuff_shirt", tuple(c ** 2.2 for c in shirt), rough=0.8), seg=10)
    cuff.rotation_euler = d.normalized().to_track_quat("Z", "Y").to_euler()
    cuff.location = hp + d * (at + 0.02)
    attach(cuff, arm, f"{side}Arm", frame)
    return cuff


def _post_clinic(o):
    def extra(spec, bp, mats, mouth, frames, cam):
        # the syringe in the nurse's right hand, pointing at the patient's upper arm when she gives the jab
        ni = o.get("nurse")
        if ni is None:
            return
        arm = find_arm(f"extra{ni}_root")
        fj = o.get("jab", 80)
        hb = o.get("syr_hand", "RightHand")     # the hand nearer the camera holds it, so it isn't hidden behind her
        hp, hm = bone_world(arm, hb, fj)
        pat = find_arm("patient_root")
        side = o.get("sleeve_side", "Left")
        if o.get("arm_at") == "auto":
            # the jab goes into the deltoid: 40% down the bared upper arm, on its outside, as he sits at the jab frame
            a_, _ = bone_world(pat, f"{side}Arm", fj)
            b_, _ = bone_world(pat, f"{side}ForeArm", fj)
            c_, _ = bone_world(pat, "Spine02", fj)
            t_ = o.get("arm_t", 0.4)
            out = a_.lerp(b_, t_) - c_
            out.z = 0.0
            tgt = a_.lerp(b_, t_) + out.normalized() * o.get("arm_r", 0.045)
        else:
            tgt = Vector(o.get("arm_at", (0.2, 0.42, 0.98)))
        d = (tgt - hp)
        d.z = 0.0
        d.normalize()
        base = hp + d * 0.05 + Vector((0, 0, 0.02))
        k = o.get("syringe_scale", 1.0)       # 1.5 so it reads at 320x240
        if o.get("tip_at_arm"):
            # the needle's tip on the arm, the syringe running back from it towards (and past) her fingers
            d = (tgt - hp).normalized()
            base = tgt - d * (0.1 * k + 0.004)
        q = d.to_track_quat("Z", "Y")
        barrel = cyl("ev_syr_barrel", 0.007 * k, 0.075 * k, (0, 0, 0), DM.C("syr", (0.92, 0.94, 0.96), rough=0.15, alpha=0.6 - 0.2 * (k > 1)),
                     seg=8)
        plunger = cyl("ev_syr_plunger", 0.004 * k, 0.05 * k, (0, 0, 0), DM.M_white(), seg=6)
        needle = cyl("ev_syr_needle", 0.0012 * k, 0.025 * k, (0, 0, 0), DM.M_chrome(), seg=4)
        if k > 1:          # an orange flange and amber vaccine inside, so it stands off his white shirt
            fl_ = cyl("ev_syr_flange", 0.016 * k, 0.004, (0, 0, 0), DM.C("syr_flange", (0.95, 0.5, 0.15), rough=0.4), seg=8)
            liq = cyl("ev_syr_liquid", 0.0058 * k, 0.045 * k, (0, 0, 0), DM.C("syr_liquid", (0.95, 0.62, 0.12), rough=0.2,
                                                                               emit=(0.9, 0.55, 0.1), emit_strength=0.9), seg=8)
            for ob, off in ((fl_, 0.0), (liq, 0.05 * k)):
                ob.rotation_euler = q.to_euler()
                ob.location = base + d * off
                attach(ob, arm, hb, fj)
        for ob, off in ((barrel, 0.0375 * k), (plunger, -0.02 * k), (needle, 0.0875 * k)):
            ob.rotation_euler = q.to_euler()
            ob.location = base + d * off
            attach(ob, arm, hb, fj)
        if o.get("sleeve"):
            sleeve_rolled(find_arm("patient_root"), o.get("sleeve_side", "Left"), o.get("sleeve_skin", (0.8, 0.6, 0.48)),
                          o.get("sleeve_shirt", (0.9, 0.9, 0.88)), frame=fj)
        # a plaster on the arm after the jab
        pl = box("ev_plaster", (0.03, 0.012, 0.03), tuple(tgt), DM.C("plaster", (0.85, 0.65, 0.5), rough=0.8))
        if o.get("arm_at") == "auto":
            d_ = (tgt - c_)
            d_.z = 0.0
            pl.rotation_euler = d_.normalized().to_track_quat("Y", "Z").to_euler()
            attach(pl, pat, f"{side}Arm", fj)
        visible(pl, [(o.get("plaster_at", 130), frames + 2)])
    return extra


# ================================================================================================ 10. LAST TAPE
def set_ev_dawn(o):
    """The kitchen at first light with nobody left: a camcorder on a tripod still recording. The dawn comes up through
    a real opening in the back wall, a patch of sun creeping over the floor onto the breakfast nobody ate; the portable
    TV hisses on the worktop; the phone on the wall rings and rings."""
    a = S.set_kitchen(dict(o, tod="dawn", light_e=o.get("light_e", 120.0)))
    tx, ty = a["table"]
    DM.hide("wall_back", "kwin_glass", "dm_net", "dm_net_wire")
    wm = mat("plaster_k", tex="plaster_kitchen.png", tile=1.2)
    holed_wall("ev_kwall", "x", 1.9, 0.05, -1.9, 1.9, 2.5, [(-0.8, 0.2, 1.15, 1.95)], wm)
    # nobody switched the ceiling light on
    DM.retune("ceil", 0.0)
    rm = bpy.data.materials.get("ring")
    if rm:
        _TL.emission_socket(rm).default_value = 0.0
    nf = NF()
    t_up = o.get("sun_from", 30)
    backdrop("ev_kview", "evs_window_dawn.png", 2.6, 1.8, (-0.3, 2.9, 1.6), (90, 0, 0), 0.4,
             keys=[(0, 0.35), (t_up, 0.45), (nf, 1.5)])
    glass = mat("ev_kglass", (0.8, 0.88, 0.92), rough=0.05, spec=0.9, alpha=0.08)
    no_shadow(quad("ev_kglass", 1.0, 0.8, (-0.3, 1.93, 1.55), glass, rot=(90, 0, 0)))
    # the sun: comes up out of the haze, its patch slides across the floor toward the table and climbs onto it
    sun = light("ev_ksun", "SUN", (-0.3, 4.0, 3.0), (1.0, 0.72, 0.45), 0.0)
    sun.data.angle = math.radians(1.2)
    sun.data.use_shadow = True
    for f, az, el in ((0, o.get("az0", -34), o.get("el0", 10)), (nf + 1, o.get("az1", -16), o.get("el1", 18))):
        aim(sun, sun_dir(az, el))
        sun.keyframe_insert("rotation_euler", frame=f)
    interp(sun, "LINEAR")
    key_energy(sun, [(0, 0.0), (t_up, 0.0), (t_up + 70, o.get("sun_e", 2.6) * 0.6), (nf, o.get("sun_e", 2.6))], "LINEAR")
    wl = bpy.data.objects.get("win_light")
    if wl:
        e0 = wl.data.energy / _TL.LIGHT_SCALE
        key_energy(wl, [(0, e0 * 0.35), (t_up, e0 * 0.5), (nf, e0 * 1.6)], "LINEAR")
    w = bpy.context.scene.world
    if w:
        bg = w.node_tree.nodes.get("Background")
        s0 = bg.inputs[1].default_value
        for f, v in ((0, s0 * 0.5), (nf, s0 * 1.4)):
            bg.inputs[1].default_value = v
            bg.inputs[1].keyframe_insert("default_value", frame=f)
    # the portable TV on the worktop, left on all night: snow
    S.crt_tv(0.62, 1.58, 0.93 + 0.13, 180 + 25, mode="static", size=0.3)
    DM.hide("dm_kettle", "dm_kettle_lid", "dm_kettle_handle")
    # breakfast for one that nobody ate: a bowl with the spoon in it, the cereal, the milk, a chair pushed back
    bowl = DM.C("cbowl", (0.9, 0.88, 0.8), rough=0.3)
    cyl("ev_cbowl", 0.075, 0.06, (tx - 0.05, ty - 0.18, 0.79), bowl, seg=12, r2=0.045)
    cyl("ev_cmilk_in", 0.068, 0.005, (tx - 0.05, ty - 0.18, 0.815), DM.C("milk", (0.95, 0.94, 0.9), rough=0.3), seg=12)
    box("ev_spoon", (0.012, 0.16, 0.006), (tx - 0.02, ty - 0.18, 0.84), DM.M_chrome(), rot=(35, 0, 20))
    box("ev_cereal2", (0.19, 0.07, 0.28), (tx + 0.32, ty + 0.22, 0.9), mat("dmt_cereal", tex="cereal_box.png", tile=0.2, rough=0.8),
        rot=(0, 0, -15))
    cyl("ev_milk", 0.045, 0.2, (tx + 0.1, ty + 0.25, 0.86), DM.C("milkbottle", (0.95, 0.95, 0.92), rough=0.3), seg=10)
    cyl("ev_milk_cap", 0.03, 0.02, (tx + 0.1, ty + 0.25, 0.97), DM.C("milkcap", (0.1, 0.4, 0.8), rough=0.4), seg=8)
    box("ev_keys", (0.06, 0.03, 0.01), (tx + 0.38, ty - 0.25, 0.765), DM.C("keys2", (0.7, 0.6, 0.3), rough=0.3, metal=0.8))
    box("ev_glasses", (0.13, 0.04, 0.012), (tx - 0.32, ty - 0.05, 0.766), DM.M_black(), rot=(0, 0, 25))
    DM.hide_near(("chair_seat", "chair_back", "chair_legs"), tx - 0.5, tx + 0.1, ty - 1.0, ty - 0.4)
    S.plastic_chair(tx - 0.35, ty - 0.95, yaw=180 + 28, colr=(0.7, 0.62, 0.45))
    DM.hide("calendar")
    S.on_right("ev_cal", "evs_calendar_nov.png", 0.36, 0.48, 1.9, 0.0, 1.5)
    return a


# ================================================================================================ 11. THE FIRST
def set_ev_sideroom(o):
    """The side room at night where the first patient dies: the monitor's beats stretch apart and stop, the alarm
    flashes ASYSTOLE; the nurse who sat with him switches it off and draws the sheet up."""
    a = S.set_ward(dict(o, tod="night"))
    bx, by = a["bed"]
    DM.retune("dm_rlight_l", o.get("rlight", 0.45))
    if "rlight_face" in o:      # turn the reading light's own face down to a night light
        rf = bpy.data.materials.get("dm_rlight_face")
        if rf:
            _TL.emission_socket(rf).default_value *= o["rlight_face"]
    DM.retune("win_light", 0.6)
    DM.hide("mon_case", "mon_screen", "mon_arm", "mon_glow")
    mx, my, mz, myaw = bx + 0.95, 2.02, o.get("mon_z", 1.5), -15     # mounted high so the nurse's head stays clear of it
    nf = NF()
    off = o.get("off_at", 156)
    f = DM.F(mx, my, 0, myaw)
    case = DM.C("monitor_case2", (0.74, 0.73, 0.68), rough=0.55)
    f.box("ev_mon_case", (0.4, 0.28, 0.32), 0, 0, mz, case)
    f.box("ev_mon_bezel", (0.4, 0.01, 0.32), 0, -0.145, mz, DM.C("mon_bezel", (0.2, 0.2, 0.21), rough=0.4))
    scr = seq_mat("ev_ecg_end", "evs_ecg_end", 240, emit=3.2, start=1, cyclic=False)
    key_emit(scr, [(0, 3.2), (off, 0.0)])
    f.front("ev_mon_scr", 0.3, 0.225, 0, -0.152, mz + 0.02, scr)
    f.box("ev_mon_arm", (0.05, 0.32, 0.05), 0, 0.16, mz - 0.06, case)
    f.box("ev_mon_knob", (0.03, 0.02, 0.03), 0.16, -0.155, mz - 0.12, DM.M_black())
    alarm = DM.C("mon_alarm", (1, 0.1, 0.05), emit=(1.0, 0.12, 0.05), emit_strength=0.0)
    f.box("ev_mon_alarm", (0.08, 0.04, 0.03), -0.12, -0.02, mz + 0.175, alarm)
    flat = o.get("flat_at", 102)
    seq = [(0, 0.0)]
    for k in range(flat, off, 10):
        seq += [(k, 9.0 if ((k - flat) // 10) % 2 == 0 else 0.0)]
    seq += [(off, 0.0)]
    key_emit(alarm, seq)
    ge = o.get("mon_glow", 3.0)
    glow = light("ev_mon_glow", "POINT", f.p(0, -0.45, mz), (0.45, 1.0, 0.6), ge, size=0.12, shadow=False)
    key_energy(glow, [(0, ge), (off - 1, ge), (off, 0.0)], "CONSTANT")
    red = light("ev_mon_redglow", "POINT", f.p(-0.1, -0.3, mz + 0.2), (1.0, 0.15, 0.08), 0.0, size=0.1, shadow=False)
    rs = [(0, 0.0)]
    for k in range(flat, off, 10):
        rs += [(k, o.get("mon_red", 4.0) if ((k - flat) // 10) % 2 == 0 else 0.0)]
    rs += [(off, 0.0)]
    key_energy(red, rs, "CONSTANT")
    # the sign by the door, the obs chart on the over-bed table
    S.on_left("ev_sideroom_sign", "evs_sign_sideroom.png", 0.42, 0.13, -2.2, -2.3, 2.15)
    a["post"] = _post_people(dict(o, _post_extra=_post_sideroom(o, a)))
    return a


def _post_sideroom(o, a):
    def extra(spec, bp, mats, mouth, frames, cam):
        # the sheet: already over his legs; the nurse draws the top edge up over his face (a shape key: chest -> head)
        import bmesh
        bx, by = a["bed"]
        top = a["bed_top"]
        y_foot, y_chest, y_head = by - 0.95, by + 0.15, by + 1.0
        nx, ny = 9, 24
        bm = bmesh.new()
        prof = o.get("sheet_prof", [(-0.95, 0.16), (-0.8, 0.2), (-0.5, 0.15), (-0.1, 0.17), (0.15, 0.24), (0.45, 0.27),
                                    (0.62, 0.2), (0.75, 0.22), (0.9, 0.24), (1.02, 0.12)])

        def zat(yy, u):
            # height above the mattress along the body (centre line) falling off to the sides
            yr = yy - by
            hgt = prof[0][1]
            for (a0, h0), (a1, h1) in zip(prof, prof[1:]):
                if a0 <= yr <= a1:
                    hgt = h0 + (h1 - h0) * (yr - a0) / (a1 - a0)
            return top + 0.02 + hgt * max(0.0, 1 - (abs(u) / 0.42) ** 2) ** 0.6

        verts = []
        for j in range(ny + 1):
            row = []
            yy = y_foot + (y_head - y_foot) * j / ny
            for i in range(nx + 1):
                u = -0.5 + i / nx
                xx = bx + u
                zz = zat(yy, u) if abs(u) < 0.45 else top - 0.12 * (abs(u) - 0.45) / 0.05
                row.append(bm.verts.new((xx, yy, zz)))
            verts.append(row)
        for j in range(ny):
            for i in range(nx):
                bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
        me = bpy.data.meshes.new("ev_sheet")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("ev_sheet", me)
        _TL.col().objects.link(ob)
        me.materials.append(DM.C("sheet_white", (0.86, 0.88, 0.88), rough=0.9))
        for p in me.polygons:
            p.use_smooth = True
        ob.shape_key_add(name="Basis")
        up = ob.shape_key_add(name="up")
        # basis: the rows past the chest are folded back down onto the chest line
        for j in range(ny + 1):
            yy = y_foot + (y_head - y_foot) * j / ny
            for i in range(nx + 1):
                idx = j * (nx + 1) + i
                if yy > y_chest:
                    u = -0.5 + i / nx
                    yb = y_chest - (yy - y_chest) * 0.08
                    z = zat(yb, u) if abs(u) < 0.45 else top - 0.12 * (abs(u) - 0.45) / 0.05
                    ob.data.shape_keys.key_blocks["Basis"].data[idx].co = Vector((bx + u, yb, z + 0.012 * (yy - y_chest)))
        f0, f1 = o.get("sheet", (172, 204))
        for f, v in ((0, 0.0), (f0, 0.0), (f1, 1.0)):
            up.value = v
            up.keyframe_insert("value", frame=f)
        bpy.context.scene.frame_set(1)
        # the blanket the ward set put on the bed would poke through the sheet: tuck it away
        DM.hide("blanket", "blanket_fold", "blanket_side")
    return extra


# ================================================================================================ 12. LAST STOP
def set_ev_radio(o):
    """The radio room of a station on the ice in polar night: a blizzard driving past the window, the HF set glowing,
    the log full of 'no reply', a map of the shelf with the station circled, a bar heater; one man in his parka."""
    world((0.3, 0.36, 0.45), 0.2)
    x0, x1, y0, y1, h = -1.9, 1.9, -2.1, 1.7, 2.35
    R = DM.Room(x0, x1, y0, y1, h)
    ply = mat("ev_ply", (0.78, 0.82, 0.7), tex="wood_light.png", tile=1.2, rough=0.7)
    room(x0, x1, y0, y1, h, mat("ev_hut_floor", (0.5, 0.42, 0.34), tex="lino_corridor.png", tile=1.0, rough=0.5, spec=0.4),
         ply, mat("ev_hut_ceil", (0.75, 0.75, 0.7), tex="wood_light.png", tile=1.0, rough=0.8), skirting=DM.M_wood(),
         open_walls=("left",))
    # battens over the plywood joints
    bat = DM.C("batten", (0.55, 0.5, 0.4), rough=0.7)
    for k in range(1, 4):
        slab("ev_batten", x0 + k * 0.95 - 0.02, x0 + k * 0.95 + 0.02, y1 - 0.015, y1, 0, h, bat)
        slab("ev_batten", x1 - 0.015, x1, y0 + k * 0.95 - 0.02, y0 + k * 0.95 + 0.02, 0, h, bat)
    # the window in the left wall: a real opening, double frame, frost, the blizzard driving past outside
    wy0, wy1, wz0, wz1 = -0.35, 0.65, 1.0, 1.7
    holed_wall("ev_hut_lwall", "y", x0 - 0.12, 0.12, y0, y1, h, [(wy0, wy1, wz0, wz1)], ply)
    frm = DM.C("hut_frame", (0.85, 0.85, 0.8), rough=0.5)
    for zz in (wz0, wz1):
        box("ev_hwf", (0.16, wy1 - wy0 + 0.1, 0.06), (x0 - 0.06, (wy0 + wy1) / 2, zz), frm)
    for yy in (wy0, (wy0 + wy1) / 2, wy1):
        box("ev_hwm", (0.16, 0.05, wz1 - wz0), (x0 - 0.06, yy, (wz0 + wz1) / 2), frm)
    box("ev_hwsill", (0.26, wy1 - wy0 + 0.2, 0.04), (x0 + 0.05, (wy0 + wy1) / 2, wz0 - 0.03), frm)
    frost = mat("ev_frost", tex="evs_glass_smudge.png", uv_fixed=True, tex_alpha=True, rough=0.3)
    quad("ev_hut_frost", wy1 - wy0, wz1 - wz0, (x0 - 0.02, (wy0 + wy1) / 2, (wz0 + wz1) / 2), frost, rot=(90, 0, 90))
    backdrop("ev_blizzard", "evs_window_blizzard.png", 7.0, 4.2, (x0 - 3.5, 0.15, 1.2), (90, 0, 90), o.get("bliz_emit", 0.9))
    for k, (dx, sp, sc, a_) in enumerate(((0.6, 1.9, (1.6, 1.2), 1.0), (1.4, 1.2, (1.0, 0.8), 0.8), (2.4, 0.8, (0.7, 0.5), 0.6))):
        sm = scroll_mat(f"ev_snow{k}", "evs_snow.png", sp, emit=1.2, rough=0.9, axis=0, alpha=True, scale=sc)
        q = quad(f"ev_snowq{k}", 3.0, 2.0, (x0 - dx, 0.15, 1.35), sm, rot=(90, 0, 90))
        no_shadow(q)
    DM.window_light(R, "left", 0.15, 1.35, 1.0, 0.7, (0.6, 0.72, 0.95), o.get("win_e", 24.0), d=0.05)
    # the radio desk along the back wall
    dw = DM.M_wood()
    slab("ev_rdesk", -1.85, 0.75, y1 - 0.72, y1, 0.74, 0.78, dw)
    slab("ev_rdesk_ped", 0.2, 0.75, y1 - 0.7, y1, 0, 0.74, dw)
    slab("ev_rdesk_leg", -1.85, -1.8, y1 - 0.7, y1, 0, 0.74, dw)
    grey = DM.C("radio_grey", (0.32, 0.33, 0.33), rough=0.45, metal=0.3)
    box("ev_radio", (0.62, 0.36, 0.24), (-0.55, y1 - 0.3, 0.9), grey)
    quad("ev_radio_face", 0.6, 0.225, (-0.55, y1 - 0.481, 0.9), tex_mat("ev_radio_panel", "evs_radio_panel.png", emit=0.9), rot=(90, 0, 0))
    box("ev_amp", (0.5, 0.32, 0.16), (-0.55, y1 - 0.28, 1.1), DM.C("amp_black", (0.1, 0.1, 0.1), rough=0.5))
    for k in range(4):
        box("ev_amp_knob", (0.03, 0.02, 0.03), (-0.72 + k * 0.1, y1 - 0.45, 1.1), DM.M_chrome())
    box("ev_amp_meter", (0.1, 0.01, 0.06), (-0.33, y1 - 0.445, 1.12), DM.C("meter", (0.95, 0.8, 0.4), emit=(1.0, 0.75, 0.35),
                                                                            emit_strength=2.0))
    light("ev_radio_glow", "AREA", (-0.55, y1 - 0.7, 0.95), (1.0, 0.75, 0.4), 4.0, size=0.5, rot=(-90, 0, 0), shadow=False)
    box("ev_psu", (0.3, 0.28, 0.18), (0.35, y1 - 0.3, 0.87), grey)
    box("ev_psu_led", (0.02, 0.01, 0.02), (0.28, y1 - 0.445, 0.9), DM.C("led_red", (1, 0.1, 0.05), emit=(1, 0.1, 0.05), emit_strength=6.0))
    DM.cable(DM.sag((-0.3, y1 - 0.12, 0.8), (0.3, y1 - 0.12, 0.8), 0.02, 5), 0.006, DM.M_black(), "ev_rcable")
    DM.cable([(-0.55, y1 - 0.05, 1.0), (-0.55, y1 - 0.02, 1.8), (-0.4, y1 - 0.02, h)], 0.01, DM.M_black(), "ev_feeder")
    # the log open on the desk, pencil, mug, ashtray, a tin of biscuits
    quad("ev_log", 0.3, 0.4, (-1.2, y1 - 0.38, 0.783), tex_mat("ev_radio_log", "evs_radio_log.png", rough=0.85), rot=(0, 0, 6))
    box("ev_pencil", (0.15, 0.008, 0.008), (-1.05, y1 - 0.5, 0.787), DM.C("pencil", (0.9, 0.7, 0.1), rough=0.6), rot=(0, 0, 30))
    DM.mug(-1.55, y1 - 0.25, 0.78, (0.2, 0.3, 0.5), yaw=20)
    DM.ashtray(-1.6, y1 - 0.5, 0.78, butts=7, seed=3)
    DM.desk_lamp(-1.5, y1 - 0.15, 0.78, yaw=20, energy=o.get("lamp_e", 60.0), name="ev_rlamp")
    # walls: the station plaque, the chart of the shelf, a ship pin-up, the clock, a shelf of manuals
    S.on_back("ev_station", "evs_sign_station.png", 0.6, 0.15, -0.55, y1, 1.9)
    S.on_right("ev_chart", "evs_chart_polar.png", 1.0, 0.75, x1, 0.2, 1.5)
    S.on_back("ev_pinup", "evs_pinup_ship.png", 0.3, 0.22, 0.45, y1, 1.45)
    S.on_back("ev_hclock", "clock.png", 0.26, 0.26, -1.4, y1, 1.85)
    slab("ev_shelf", 0.3, 1.0, y1 - 0.25, y1, 1.62, 1.65, dw)
    DM.binder_row(0.62, y1 - 0.13, 1.65, n=6)
    # bar heater glowing on the floor, a spare parka on a hook by the door, boots
    hx, hy = 1.35, 0.9
    box("ev_heater", (0.5, 0.18, 0.4), (hx, hy, 0.2), DM.C("heater2", (0.22, 0.2, 0.18), rough=0.5), rot=(0, 0, -40))
    for k in range(3):
        box("ev_heater_bar", (0.4, 0.02, 0.025), (hx - 0.06 * 0.643 * 0, hy, 0.12 + k * 0.1),
            DM.C("heater_bar", (1, 0.4, 0.1), emit=(1.0, 0.35, 0.08), emit_strength=8.0), rot=(0, 0, -40))
    hl = light("ev_heater_glow", "POINT", (hx - 0.25, hy - 0.3, 0.35), (1.0, 0.45, 0.15), o.get("heater_e", 25.0), size=0.2)
    FLICKER.append((hl, None, o.get("heater_e", 25.0) * _TL.LIGHT_SCALE, "tv", 0.12, 91))
    box("ev_hook", (0.04, 0.06, 0.03), (1.2, y0 + 0.01, 1.75), DM.M_chrome())
    pk = mat("ev_parka_m", tex="evs_parka.png", tile=0.5, rough=0.9)
    box("ev_parka_hung", (0.5, 0.18, 0.9), (1.2, y0 + 0.12, 1.3), pk)
    for dx in (-0.12, 0.12):
        box("ev_boot", (0.12, 0.3, 0.16), (1.3 + dx, y0 + 0.3, 0.08), DM.C("boots_blk", (0.08, 0.08, 0.08), rough=0.6))
    DM.door(R, "front", -0.9)
    S.plastic_chair(o.get("chair", (-0.45, 0.92))[0], o.get("chair", (-0.45, 0.92))[1], yaw=180, colr=(0.3, 0.3, 0.32))
    fluoro("ev_hut_tube", (0.2, -0.2, h - 0.04), length=1.2, width=0.2, energy=o.get("tube_e", 8.0), flicker=0.35, seed=93)
    return {"floor": 0.0, "post": _post_people(dict(o, _post_extra=_post_radio(o)))}


def _post_radio(o):
    def extra(spec, bp, mats, mouth, frames, cam):
        arm = find_arm("patient_root")
        if arm is None:
            return
        # the parka's fur-trimmed hood, down on his back, and the ruff round the neck
        fur = DM.C("fur", (0.32, 0.26, 0.18), rough=1.0)
        np_, nm = bone_world(arm, "neck", 1)
        up = (nm.to_3x3() @ Vector((0, 1, 0))).normalized()
        fwd = (nm.to_3x3() @ Vector((0, 0, 1))).normalized()
        ruff = cyl("ev_ruff", 0.13, 0.08, tuple(np_ - up * 0.02), fur, seg=12)
        attach(ruff, arm, "neck", 1)
        sp, sm = bone_world(arm, "Spine02", 1)
        hood_ = ball("ev_parka_hood", 0.15, tuple(sp + up * 0.18 - fwd * 0.16),
                     DM.C("parka_or", tuple(c ** 2.2 for c in (0.85, 0.35, 0.08)), rough=0.85), subdiv=2, scale=(1.1, 0.6, 0.9))
        attach(hood_, arm, "Spine02", 1)
        # the hand mic, at his mouth, its coiled lead back to the set
        hp, hm = bone_world(arm, "RightHand", 1)
        mic = box("ev_handmic", (0.06, 0.035, 0.1), tuple(hp + Vector((0, 0, 0.04))), DM.C("mic_black", (0.06, 0.06, 0.06), rough=0.4))
        attach(mic, arm, "RightHand", 1)
        coil(mic, Vector((-0.45, 1.25, 0.82)), frames)
    return extra


def coil(mic, anchor, frames):
    """A coiled mic lead from the set to the mic, rebuilt every few frames as the hand moves (keyed curve points)."""
    cu = bpy.data.curves.new("ev_coil", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.006
    sp = cu.splines.new("POLY")
    n = 40
    sp.points.add(n - 1)
    ob = bpy.data.objects.new("ev_coil", cu)
    _TL.col().objects.link(ob)
    ob.data.materials.append(DM.M_black())
    for f in range(1, frames + 1, 3):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        p1 = mic.matrix_world.translation - Vector((0, 0, 0.06))
        for i in range(n):
            t = i / (n - 1)
            p = anchor.lerp(p1, t)
            p.z -= 0.18 * math.sin(math.pi * t)
            a = t * 22 * math.pi
            p += Vector((math.cos(a) * 0.012, 0, math.sin(a) * 0.012))
            sp.points[i].co = (p.x, p.y, p.z, 1.0)
            sp.points[i].keyframe_insert("co", frame=f)
    bpy.context.scene.frame_set(1)


# ================================================================================================ 13. TRIAL B
def set_ev_trial(o):
    """The trial unit's data office late on a September afternoon: low sun striped by the blinds, the results plotting
    on the CRT, TRIAL B racked in the sample fridge, the whiteboard of arms, files everywhere."""
    world((0.6, 0.55, 0.5), 0.3)
    x0, x1, y0, y1, h = -2.4, 2.4, -2.4, 2.4, 2.6
    R = DM.Room(x0, x1, y0, y1, h)
    wallm = mat("wall_office", tex="wall_office.png", tile=1.5)
    room(x0, x1, y0, y1, h, mat("carpet_office", tex="carpet_office.png", tile=1.0, rough=1.0), wallm,
         mat("ceil", tex="ceiling_tile.png", tile=1.2), skirting=mat("skirt_b", (0.3, 0.3, 0.32), rough=0.6), open_walls=("right",))
    # the window wall: a real opening with venetian blinds; the low sun throws their stripes across the room
    wy0, wy1, wz0, wz1 = -1.6, 0.9, 0.95, 2.15
    holed_wall("ev_tr_rwall", "y", x1, 0.12, y0, y1, h, [(wy0, wy1, wz0, wz1)], wallm)
    frm = DM.C("alu", (0.7, 0.72, 0.74), rough=0.35, metal=0.6)
    for zz in (wz0, wz1):
        box("ev_trwf", (0.1, wy1 - wy0 + 0.06, 0.05), (x1 + 0.03, (wy0 + wy1) / 2, zz), frm)
    for yy in (wy0, (wy0 + wy1) / 2, wy1):
        box("ev_trwm", (0.1, 0.05, wz1 - wz0), (x1 + 0.03, yy, (wz0 + wz1) / 2), frm)
    slat = DM.C("blind_slat", (0.86, 0.82, 0.7), rough=0.6)
    n = int((wz1 - wz0) / 0.05)
    for k in range(n):
        box("ev_slat", (0.032, wy1 - wy0, 0.005), (x1 - 0.05, (wy0 + wy1) / 2, wz0 + 0.025 + k * (wz1 - wz0) / n), slat, rot=(0, 6, 0))
    for yy in (wy0 + 0.3, wy1 - 0.3):
        cyl("ev_blind_cord", 0.002, wz1 - wz0, (x1 - 0.08, yy, (wz0 + wz1) / 2), DM.M_white(), seg=4)
    backdrop("ev_tr_view", "window_day.png", 9.0, 5.0, (x1 + 3.0, -0.35, 1.6), (90, 0, 90), o.get("view_emit", 0.4))
    sun = light("ev_tr_sun", "SUN", (x1 + 3, 0, 4), (1.0, 0.7, 0.42), o.get("sun_e", 4.0))
    aim(sun, sun_dir(-95, 24))
    sun.data.angle = math.radians(0.8)
    DM.area("ev_tr_winfill", (x1 - 0.15, (wy0 + wy1) / 2, (wz0 + wz1) / 2), (0, -90, 0), wz1 - wz0, wy1 - wy0, (1.0, 0.85, 0.7),
            o.get("win_e", 40.0), shadow=False)
    # his desk against the left wall: the CRT with the results, keyboard, printouts, mugs
    dw = mat("desk", tex="wood_light.png", tile=0.8, rough=0.5)
    slab("ev_tr_desk", x0, x0 + 0.8, -0.7, 1.3, 0.72, 0.76, dw)
    slab("ev_tr_ped", x0, x0 + 0.75, 0.75, 1.28, 0, 0.72, DM.C("ped", (0.55, 0.55, 0.55), rough=0.5))
    slab("ev_tr_leg", x0 + 0.7, x0 + 0.75, -0.68, -0.6, 0, 0.72, DM.M_grey())
    cx, cy = x0 + 0.38, o.get("crt_y", 0.3)
    beige = DM.M_beige()
    chart = seq_mat("ev_trial_chart", "evs_trial_chart", 210, emit=2.6, start=1, cyclic=False)
    crt_case(DM.F(cx, cy, 0, 90), 1.02, 0.46, chart, glow=10.0, glow_col=(0.6, 0.9, 0.7), flicker=0.0, name="ev_trcrt")
    for ob in bpy.data.objects:
        if ob.name.startswith("ev_trcrt_case") or ob.name.startswith("ev_trcrt_back"):
            ob.data.materials.clear()
            ob.data.materials.append(beige)
    DM.keyboard_top(cx + 0.22, cy - 0.05, 0.76, yaw=90)
    DM.mug(cx - 0.05, cy - 0.5, 0.76, (0.75, 0.15, 0.12), yaw=30)
    DM.mug(cx + 0.15, cy + 0.6, 0.76, (0.9, 0.88, 0.8), yaw=-10)
    for k in range(6):
        box("ev_printout", (0.3, 0.22, 0.004), (cx + 0.05 + k * 0.01, cy + 0.75 - k * 0.02, 0.762 + k * 0.004), DM.M_paper(),
            rot=(0, 0, k * 7 - 12))
    DM.in_tray(cx, -0.45, 0.76, yaw=90)
    DM.pc_tower(x0 + 0.35, 0.95, yaw=90)
    # the sample fridge on the back wall: glass door, racks of vials labelled TRIAL B
    fx0, fx1 = -0.9, 0.0
    slab("ev_sfridge", fx0, fx1, y1 - 0.6, y1, 0, 1.85, DM.C("sfridge", (0.88, 0.88, 0.86), rough=0.4))
    fg = DM.C("sfridge_glass", (0.75, 0.85, 0.9), rough=0.05, alpha=0.18)
    quad("ev_sfridge_glass", fx1 - fx0 - 0.1, 1.6, ((fx0 + fx1) / 2, y1 - 0.605, 1.0), fg, rot=(90, 0, 0))
    slab("ev_sfridge_in", fx0 + 0.05, fx1 - 0.05, y1 - 0.58, y1 - 0.05, 0.15, 1.8, DM.C("sfridge_in", (0.85, 0.92, 0.95),
                                                                                       emit=(0.85, 0.95, 1.0), emit_strength=0.6))
    lbl = tex_mat("ev_rack_label", "evs_rack_label.png", emit=0.4, rough=0.6)
    for k, z in enumerate((0.45, 0.8, 1.15, 1.5)):
        slab("ev_sf_shelf", fx0 + 0.05, fx1 - 0.05, y1 - 0.55, y1 - 0.08, z - 0.01, z, DM.C("sf_shelf", (0.8, 0.82, 0.84), rough=0.3,
                                                                                          metal=0.5))
        for r_ in range(2):
            box("ev_sf_rack", (0.34, 0.12, 0.05), (fx0 + 0.22 + r_ * 0.44, y1 - 0.35, z + 0.025), DM.C("rack_white", (0.92, 0.92, 0.9), rough=0.5))
            quad("ev_sf_lbl", 0.32, 0.08, (fx0 + 0.22 + r_ * 0.44, y1 - 0.412, z + 0.03), lbl, rot=(90, 0, 0))
            for i in range(6):
                vial(fx0 + 0.08 + r_ * 0.44 + i * 0.055, y1 - 0.35, z + 0.05, k=i + k)
    light("ev_sfridge_light", "AREA", ((fx0 + fx1) / 2, y1 - 0.9, 1.0), (0.85, 0.95, 1.0), 6.0, size=0.8, size_y=1.6, rot=(90, 0, 0),
          shadow=False)
    # the whiteboard and the poster, file boxes, a second desk under paper
    S.on_back("ev_wb_trial", "evs_whiteboard_trial.png", 1.25, 0.73, 1.2, y1, 1.5)
    S.on_left("ev_poster_trial", "evs_poster_trial.png", 0.45, 0.6, x0, -1.5, 1.55)
    S.on_left("ev_tr_clock", "clock.png", 0.28, 0.28, x0, 1.7, 2.1)
    for k in range(5):
        box("ev_filebox", (0.38, 0.3, 0.26), (1.9 - (k % 2) * 0.05, 1.9 - (k // 2) * 0.36, 0.13 + (k % 2) * 0.26),
            DM.C("filebox", (0.78, 0.7, 0.52), rough=0.8))
    slab("ev_tr_desk2", 0.6, 2.2, -2.4, -1.65, 0.72, 0.76, dw)
    for k in range(9):
        box("ev_paper2", (0.21, 0.29, 0.004), (0.9 + (k % 3) * 0.35, -2.05 + (k // 3) * 0.04, 0.762 + k * 0.003), DM.M_paper(),
            rot=(0, 0, k * 11 % 23 - 11))
    office_chair(o.get("chair", (-1.5, 0.3))[0], o.get("chair", (-1.5, 0.3))[1], yaw=-90, colr=(0.2, 0.27, 0.42))   # blue so it reads
    for (lx, ly) in ((-1.0, 0.8), (1.0, 0.8), (-1.0, -1.0), (1.0, -1.0)):
        fluoro("ev_tr_tube", (lx, ly, h - 0.04), energy=o.get("tube_e", 55.0), seed=97)
    DM.door(R, "front", 1.4)
    return {"floor": 0.0, "post": _post_people(o)}


# ================================================================================================ 14. THE CITY
def set_ev_overpass(o):
    """The motorway into the city at dusk, filmed from a footbridge: cars left where they stopped with their doors open,
    a lorry across two lanes, the gantry still pointing to the centre, a motel sign flickering, smoke over the skyline,
    and far off one person walking."""
    world((0.32, 0.27, 0.36), 0.5)
    L_ = 420.0
    road = mat("ev_asphalt", tex="evs_asphalt.png", tile=3.0, rough=0.55, spec=0.4)
    quad("ev_mway", 26.0, L_, (0, L_ / 2 - 20, 0.0), road, rot=(0, 0, 0))
    verge = DM.C("verge", (0.16, 0.17, 0.1), rough=1.0)
    for s_ in (-1, 1):
        quad("ev_verge", 60.0, L_, (s_ * 43.0, L_ / 2 - 20, -0.02), verge, rot=(0, 0, 0))
    paint = DM.C("lane_paint", (0.8, 0.79, 0.72), rough=0.6)
    for lx in (-7.4, -3.7, 3.7, 7.4):
        y = -18.0
        while y < L_ - 20:
            quad("ev_lane", 0.14, 3.0, (lx, y, 0.006), paint, rot=(0, 0, 0))
            y += 9.0
    for lx in (-11.2, -1.1, 1.1, 11.2):
        quad("ev_edge", 0.18, L_, (lx, L_ / 2 - 20, 0.006), paint, rot=(0, 0, 0))
    conc = mat("ev_conc_hwy", tex="evs_concrete_hwy.png", tile=2.0, rough=0.8)
    slab("ev_median", -0.3, 0.3, -20, L_ - 20, 0, 0.8, conc)
    for s_ in (-1, 1):
        slab("ev_barrier", s_ * 12.4 - 0.05, s_ * 12.4 + 0.05, -20, L_ - 20, 0.45, 0.75, DM.C("armco", (0.6, 0.62, 0.64), rough=0.3, metal=0.7))
        for k in range(0, 160, 4):
            slab("ev_barrier_post", s_ * 12.45 - 0.05, s_ * 12.45 + 0.05, k - 20, k - 19.9, 0, 0.7, DM.M_grey())
    # lamp columns on the median, a few still burning; one stutters
    na = DM.C("lamp_post", (0.4, 0.42, 0.42), rough=0.5, metal=0.5)
    sod = (1.0, 0.55, 0.22)
    for k, y in enumerate(range(10, 330, 36)):
        cyl("ev_mcol", 0.12, 12.0, (0, y, 6.0), na, seg=6)
        for s_ in (-1, 1):
            box("ev_marm", (2.4, 0.12, 0.12), (s_ * 1.2, y, 11.9), na)
            on = (k * 3 + (s_ > 0)) % 4 != 0 and y < 260
            quad("ev_mhead", 0.6, 0.3, (s_ * 2.3, y, 11.82), DM.C(f"sodium_{on}", (1, 0.6, 0.3), emit=sod, emit_strength=12.0 if on else 0.0),
                 rot=(180, 0, 0))
            if on:
                lo = light("ev_msod", "SPOT", (s_ * 2.3, y, 11.7), sod, o.get("sodium_e", 9000.0), size=0.3, spot=120)
                if k == 2 and s_ > 0:
                    FLICKER.append((lo, None, o.get("sodium_e", 9000.0) * _TL.LIGHT_SCALE, "tube", 0.9, 141))
    # the gantry over the inbound carriageway
    gy = o.get("gantry_y", 70.0)
    for gx in (1.0, 12.8):
        cyl("ev_gleg", 0.25, 7.2, (gx, gy, 3.6), DM.C("gantry_grey", (0.5, 0.52, 0.54), rough=0.4, metal=0.6), seg=8)
    slab("ev_gbeam", 0.8, 13.0, gy - 0.3, gy + 0.3, 6.6, 7.2, DM.C("gantry_grey", (0.5, 0.52, 0.54), rough=0.4, metal=0.6))
    quad("ev_gsign", 5.4, 2.0, (6.9, gy - 0.32, 7.9), tex_mat("ev_gantry", "evs_gantry.png", emit=0.25, rough=0.5), rot=(90, 0, 0))
    slab("ev_gsign_back", 4.2, 9.6, gy - 0.3, gy - 0.25, 6.9, 8.9, DM.C("signback", (0.3, 0.32, 0.33), rough=0.6))
    # the billboard and the motel sign on the verges
    bb = billboard_mesh("ev_billboard", 9.0, 4.5, tex_mat("ev_billboard_m", "evs_billboard.png", emit=0.15, rough=0.7), base=True)
    bb.location = (19.0, 55.0, 4.0)
    bb.rotation_euler = (0, 0, math.radians(-12))
    for dx in (-3.0, 3.0):
        cyl("ev_bb_leg", 0.15, 4.0, (19.0 + dx * math.cos(math.radians(-12)), 55.0 + dx * math.sin(math.radians(-12)) + 0.3, 2.0), na, seg=6)
    msx, msy = -18.0, 38.0
    cyl("ev_motel_pole", 0.2, 9.0, (msx, msy, 4.5), na, seg=8)
    mm = tex_mat("ev_motel_m", "evs_sign_motel.png", emit=2.2, rough=0.5)
    box("ev_motel_box", (4.2, 0.4, 2.1), (msx, msy, 9.6), DM.C("motel_box", (0.1, 0.08, 0.1), rough=0.6))
    quad("ev_motel_face", 4.0, 2.0, (msx, msy - 0.21, 9.6), mm, rot=(90, 0, 0))
    ml = light("ev_motel_glow", "AREA", (msx, msy - 1.5, 9.6), (1.0, 0.25, 0.3), 260.0, size=4.0, size_y=2.0, rot=(-90, 0, 0), shadow=False)
    FLICKER.append((ml, mm, 260.0 * _TL.LIGHT_SCALE, "tube", 0.8, 142))
    # the skyline at the end of the road, the dusk sky behind everything
    backdrop("ev_skyline", "evs_skyline_dusk.png", 1100.0, 410.0, (0, L_ - 10, 150.0), (90, 0, 0), o.get("sky_emit", 1.6))
    # the sides get the same dusk gradient with no city: a low glow on the horizon fading up to violet
    skm = mat("ev_sky_side", tex="evs_sky_dusk.png", uv_fixed=True, tex_emit=True, emit_strength=o.get("sky_emit", 1.6),
              rough=0.9)
    for nd in skm.node_tree.nodes:          # emission only: the low dusk sun grazing these quads washed them out pink
        if nd.type == "BSDF_PRINCIPLED":
            for ln in list(nd.inputs["Base Color"].links):
                skm.node_tree.links.remove(ln)
            nd.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    for nm, loc, rot in (("ev_sky_l", (-450, 150, 150.0), (90, 0, 90)), ("ev_sky_r", (450, 150, 150.0), (90, 0, -90))):
        q = DM.uvquad(nm, 900.0, 410.0, loc, skm, rot, 0.0, 1.0, 0.0, 1.0)
        no_shadow(q)
    dusk = light("ev_dusk", "SUN", (0, 300, 50), (1.0, 0.6, 0.4), o.get("dusk_e", 1.2))
    aim(dusk, sun_dir(170, 6))
    dusk.data.angle = math.radians(6.0)
    light("ev_skyfill", "SUN", (0, 0, 50), (0.45, 0.5, 0.75), o.get("fill_e", 0.5), rot=(0, 0, 0), shadow=False)
    # the abandoned traffic: inbound lanes jammed then emptied, doors open; a lorry across two lanes; a burnt-out car
    rr = random.Random(o.get("seed", 14))
    cols = [(0.5, 0.08, 0.06), (0.15, 0.2, 0.35), (0.6, 0.6, 0.58), (0.08, 0.08, 0.08), (0.3, 0.35, 0.2), (0.55, 0.45, 0.2),
            (0.8, 0.8, 0.78), (0.2, 0.1, 0.25)]
    spots = o.get("cars", [(5.6, 16), (9.2, 22), (2.4, 27), (5.4, 35), (8.8, 41), (2.0, 48), (6.2, 57), (9.6, 64), (3.0, 78),
                           (7.0, 86), (4.8, 99), (8.6, 112), (2.6, 121), (6.4, 136), (-5.2, 30), (-9.0, 52), (-3.0, 90),
                           (5.0, 150), (8.0, 168), (3.4, 182), (6.8, 200)])
    for k, (cx, cy) in enumerate(spots):
        yaw = 180 + rr.uniform(-25, 25) if cx > 0 else rr.uniform(-20, 20)
        doors = rr.choice([(), ("fl",), ("fl", "rl"), ("fr",), ("fl", "fr")]) if cy < 140 else ()
        car(cx, cy, yaw, cols[k % len(cols)], doors=doors, boot=(k % 5 == 2), name=f"ev_jam{k}")
    car(10.0, 30.0, 140, burnt=True, name="ev_burnt2")
    lf = DM.F(4.5, 72.0, 0, 62)
    lorry = DM.C("lorry_white", (0.78, 0.78, 0.76), rough=0.5)
    lf.box("ev_lorry_box", (2.5, 11.0, 2.9), 0, 2.0, 2.05, lorry)
    lf.box("ev_lorry_bed", (2.5, 11.0, 0.3), 0, 2.0, 0.45, DM.M_black())
    cab = DM.F(*lf.p(1.4, -4.6, 0)[:2], 0, 62 + 28)
    cab.box("ev_lorry_cab", (2.4, 2.2, 2.6), 0, 0, 1.75, DM.C("cab_blue", (0.12, 0.22, 0.45), rough=0.4))
    cab.box("ev_lorry_ws", (2.2, 0.04, 0.9), 0, -1.11, 2.4, DM.C("ws", (0.08, 0.1, 0.12), rough=0.05, spec=0.9))
    for ob in bpy.data.objects:
        if ob.name.startswith(("ev_lorry_box", "ev_lorry_cab")):
            soften(ob, 0.12, 3)
        elif ob.name.startswith(("ev_lorry_bed", "ev_lorry_ws")):
            soften(ob, 0.03, 1)
    for dy in (-3.0, 4.5, 6.0):
        for s_ in (-1, 1):
            lf.cyl("ev_lorry_wheel", 0.5, 0.35, s_ * 1.15, dy, 0.5, DM.C("tyre", (0.03, 0.03, 0.03), rough=0.8), seg=10, rot=(0, 90, 0))
    # debris: a suitcase burst open on the hard shoulder, papers, a pram
    suitcase_flat(11.6, 24.0, 0.0, 30, (0.5, 0.1, 0.1))
    for k in range(40):
        quad("ev_mpaper", 0.3, 0.4, (rr.uniform(-11, 11), rr.uniform(5, 80), 0.01), DM.M_paper(), rot=(0, 0, rr.uniform(0, 180)))
    # the footbridge we stand on: deck under the camera, railings
    slab("ev_fb_deck", -16.0, 16.0, -3.2, -0.9, 6.0, 6.25, conc)
    rail = DM.C("fb_rail", (0.3, 0.34, 0.32), rough=0.5, metal=0.5)
    slab("ev_fb_toprail", -16.0, 16.0, -0.98, -0.9, 7.28, 7.34, rail)
    slab("ev_fb_midrail", -16.0, 16.0, -0.98, -0.92, 6.75, 6.79, rail)
    for k in range(-80, 81):
        slab("ev_fb_bar", k * 0.2 - 0.012, k * 0.2 + 0.012, -0.96, -0.93, 6.25, 7.28, rail)
    for s_ in (-1, 1):
        slab("ev_fb_pier", s_ * 13.5 - 0.5, s_ * 13.5 + 0.5, -2.6, -1.5, 0, 6.0, conc)
    return {"floor": 0.0, "post": _post_people({**o, "_post_extra": _post_overpass(o)})}   # the walker's coat, then smoke


def _post_overpass(o):
    def extra(spec, bp, mats, mouth, frames, cam):
        cam.data.clip_end = 2000.0          # the skyline is 400 m off
        # smoke over the city, one column from a fire much nearer
        # two columns rising out of the city (narrow puffs so each reads as a column), one fire much nearer
        for k, (x, y, s_) in enumerate(o.get("smokes", [(-75, 398, 16), (55, 402, 20), (10.0, 30.0, 3.0)])):
            if s_ < 10:
                smoke(cam, (x, y, 1.5), n=8, rise=1.4, grow=0.9, size=s_, period=200, drift=(0.6, 0.0), seed=20 + k, dark=0.07,
                      alpha=0.65, name=f"ev_msmoke{k}")
            else:
                smoke(cam, (x, y, 6.0), n=28, rise=8.0, grow=0.3, size=s_, period=300, drift=(0.25, 0.0), seed=20 + k, dark=0.08,
                      alpha=0.6, name=f"ev_msmoke{k}")
    return extra


SETS = {
    "ev_reclaim": set_ev_reclaim,
    "ev_news": set_ev_news,
    "ev_departures": set_ev_departures,
    "ev_lab": set_ev_lab,
    "ev_overflow": set_ev_overflow,
    "ev_street97": set_ev_street,       # not "ev_street": tape_sets_ev_1919.py registers that name later and wins
    "ev_ministry": set_ev_ministry,
    "ev_rink": set_ev_rink,
    "ev_clinic": set_ev_clinic,
    "ev_dawn": set_ev_dawn,
    "ev_sideroom": set_ev_sideroom,
    "ev_radio": set_ev_radio,
    "ev_trial": set_ev_trial,
    "ev_overpass": set_ev_overpass,
}
