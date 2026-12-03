"""Sets for the Transmission / Abilities tapes: an airport gate, a basement (dry or flooded), a poultry barn and a
virology lab, plus variants of the symptom sets (a transfusion ward, a heatwave living room, a cold room).

Same conventions as tape_sets.py: metres, floor at z=0, camera at -Y looking toward +Y, patients face -Y.
Animated set dressing (the plane outside the gate, the swinging bulb, the fan) is keyed here over tape_lib.FRAMES.
"""

import math
import random

import tape_lib as _TL
import tape_sets as S
from tape_lib import FLICKER, ball, box, cyl, fluoro, lamp, light, mat, quad, room, slab, world


def _frames():
    return _TL.FRAMES


def _constant(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in _TL._fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def seat_row(x0, y, n, facing=-1, vinyl=None):
    """Row of linked airport seats along +X starting at x0. facing -1: occupants face -Y (toward the camera)."""
    vm = vinyl or mat("vinyl", (0.08, 0.1, 0.16), rough=0.45, spec=0.5)
    frame = mat("seat_frame", (0.55, 0.56, 0.58), rough=0.35, metal=0.7)
    w = 0.56
    back_y = y - facing * 0.24
    slab("seatbeam", x0 - 0.05, x0 + n * w + 0.05, y - 0.04, y + 0.04, 0.3, 0.36, frame)
    for k in range(n):
        cx = x0 + w * (k + 0.5)
        box("seat_pan", (w - 0.06, 0.46, 0.07), (cx, y, 0.44), vm)
        box("seat_back", (w - 0.06, 0.07, 0.5), (cx, back_y, 0.74), vm, rot=(-facing * 8, 0, 0))
        box("seat_arm", (0.05, 0.42, 0.04), (x0 + w * k, y, 0.62), frame)
    box("seat_arm", (0.05, 0.42, 0.04), (x0 + w * n, y, 0.62), frame)
    for lx in (x0 + 0.1, x0 + n * w - 0.1):
        slab("seat_leg", lx - 0.03, lx + 0.03, y - 0.2, y + 0.2, 0, 0.3, frame)


def suitcase(x, y, yaw=0, colr=(0.35, 0.08, 0.08)):
    m = mat(f"case_{colr}", colr, rough=0.5)
    box("case", (0.4, 0.24, 0.6), (x, y, 0.34), m, rot=(0, 0, yaw))
    box("case_handle", (0.25, 0.02, 0.02), (x, y, 0.66), mat("case_h", (0.1, 0.1, 0.1), rough=0.5), rot=(0, 0, yaw))


def hanging_screen(name, x, y, z, tex, w=0.62, h=0.42, emit=1.4):
    case = mat("screen_case", (0.1, 0.1, 0.11), rough=0.5)
    box(f"{name}_case", (w + 0.06, 0.12, h + 0.06), (x, y + 0.06, z), case)
    quad(f"{name}_scr", w, h, (x, y - 0.002, z), mat(f"{name}_m", tex=tex, uv_fixed=True, tex_emit=True, emit_strength=emit,
                                                      rough=0.2), rot=(90, 0, 0))
    cyl(f"{name}_pole", 0.015, 0.6, (x, y + 0.06, z + h / 2 + 0.3), case, seg=6)
    light(f"{name}_glow", "AREA", (x, y - 0.25, z), (1.0, 0.75, 0.4), 6.0, size=w, size_y=h, rot=(90, 0, 0), shadow=False)


# ------------------------------------------------------------------ airport gate
def set_terminal(o):
    world((0.22, 0.26, 0.36), 0.22)
    room(-3.4, 3.4, -3.0, 3.0, 3.0, mat("carpet_air", tex="carpet_airport.png", tile=0.9, rough=1.0),
         mat("wall_air", (0.78, 0.78, 0.76), tex="concrete.png", tile=2.0, rough=0.7), mat("ceil", tex="ceiling_tile.png", tile=1.2),
         open_walls=("back",))
    wall = mat("wall_air", (0.78, 0.78, 0.76), tex="concrete.png", tile=2.0, rough=0.7)
    slab("back_low", -3.4, 3.4, 3.0, 3.05, 0, 0.5, wall)
    slab("back_high", -3.4, 3.4, 3.0, 3.05, 2.5, 3.0, wall)
    mull = mat("mullion", (0.2, 0.21, 0.23), rough=0.4, metal=0.6)
    for k in range(6):
        x = -3.4 + k * 1.36
        slab("mullion", x - 0.04, x + 0.04, 2.98, 3.05, 0.5, 2.5, mull)
    slab("sill", -3.4, 3.4, 2.9, 3.05, 0.48, 0.52, mull)
    # night apron outside: a far backdrop and an airliner taxiing slowly past the glass
    quad("apron", 22.0, 8.0, (0.0, 12.0, 1.6), mat("apron_m", tex="window_tarmac.png", uv_fixed=True, tex_emit=True,
                                                  emit_strength=o.get("apron_e", 0.9), rough=0.5), rot=(90, 0, 0))
    pm = mat("plane_m", tex="plane_side.png", uv_fixed=True, tex_emit=True, tex_alpha=True, clip=True, emit_strength=0.55, rough=0.4)
    plane = quad("plane", 8.0, 3.0, (0.0, 8.5, 1.35), pm, rot=(90, 0, 0), flip_u=o.get("plane_flip", False))
    x0, x1 = o.get("plane_x", (-10.0, 3.0))
    for f, x in ((1, x0), (_frames(), x1)):
        plane.location.x = x
        plane.keyframe_insert("location", frame=f)
    _constant(plane)
    # seating: a row facing the camera behind the patient, another with its back to us on the right
    seat_row(-2.9, 1.7, 4, facing=-1)
    seat_row(0.9, 1.7, 4, facing=-1)
    seat_row(1.1, -1.2, 3, facing=1)
    suitcase(-1.6, 1.0, 20)
    suitcase(2.6, 1.05, -10, (0.12, 0.18, 0.32))
    box("bag", (0.35, 0.22, 0.25), (-2.2, 1.6, 0.6), mat("bag", (0.25, 0.22, 0.18), rough=0.9))
    hanging_screen("dep1", -1.4, 2.45, 2.25, "departures.png")
    hanging_screen("dep2", 1.7, 2.45, 2.25, "departures.png")
    S.sign("gate_sign", "sign_gate.png", 0.8, 0.24, (0.15, 2.4, 2.72), (90, 0, 0), emit=0.8)
    # pillar with a travel advisory
    pil = mat("pillar", (0.72, 0.72, 0.7), tex="concrete.png", tile=1.5, rough=0.6)
    slab("pillar", -3.1, -2.7, -0.6, -0.2, 0, 3.0, pil)
    S.sign("advisory", "poster_travel.png", 0.36, 0.48, (-2.69, -0.4, 1.5), (90, 0, -90))
    # gate podium
    slab("podium", 2.3, 3.2, 2.2, 2.6, 0, 1.05, mat("podium", (0.32, 0.34, 0.38), rough=0.5))
    slab("podium_top", 2.25, 3.25, 2.15, 2.65, 1.05, 1.09, mat("podium_top", (0.75, 0.74, 0.7), rough=0.4))
    for k, (x, y) in enumerate(((-1.8, 0.6), (1.8, 0.6), (-1.8, -1.8), (1.8, -1.8), (0.0, 2.2))):
        fluoro(f"atube{k}", (x, y, 2.96), energy=o.get("tube_e", 80.0), flicker=o.get("flicker", 0.25) if k == 2 else 0.0,
               seed=90 + k, dead=(k in o.get("dead", [])))
    return {"floor": 0.0}


# ------------------------------------------------------------------ basement (dry storage / flooded)
def set_basement(o):
    flooded = o.get("flooded", False)
    world((0.35, 0.37, 0.34), 0.05)
    wall_m = (mat("bwall_plaster", (0.86, 0.84, 0.76), tex="concrete.png", tile=1.6, rough=0.9) if o.get("walls") == "plaster"
              else mat("bwall", tex="brick.png", tile=1.2, rough=0.9))
    room(-2.4, 2.4, -2.6, 2.6, 2.3, mat("bfloor", tex="concrete_dark.png", tile=1.4, rough=0.75),
         wall_m, mat("bceil", tex="concrete.png", tile=1.5, rough=0.9))
    rust = mat("pipe_rust", (0.36, 0.22, 0.14), rough=0.6, metal=0.5)
    pipe = mat("pipe", (0.42, 0.43, 0.42), rough=0.45, metal=0.7)
    for (y, z, m) in ((2.45, 2.05, rust), (2.3, 2.15, pipe), (-0.4, 2.18, pipe)):
        cyl("pipe_h", 0.05, 4.8, (0.0, y, z), m, seg=8, rot=(0, 90, 0))
    cyl("pipe_v", 0.05, 2.3, (-2.25, 2.45, 1.15), rust, seg=8)
    cyl("valve", 0.12, 0.025, (-2.25, 2.3, 1.2), mat("valve", (0.55, 0.08, 0.06), rough=0.5), seg=10, rot=(90, 0, 0))
    # water heater + shelving with boxes and tins
    cyl("heater", 0.32, 1.5, (-1.85, 1.9, 0.75), mat("heater", (0.72, 0.72, 0.66), rough=0.5, metal=0.2), seg=12)
    shelf = mat("shelf", (0.3, 0.32, 0.33), rough=0.5, metal=0.6)
    sx0, sx1, sy0, sy1 = 0.3, 2.3, 2.05, 2.55
    for z in (0.08, 0.65, 1.2, 1.75):
        slab("shelf", sx0, sx1, sy0, sy1, z, z + 0.03, shelf)
    for x in (sx0, sx1 - 0.04):
        for y in (sy0, sy1 - 0.04):
            slab("shelf_post", x, x + 0.04, y, y + 0.04, 0, 1.9, shelf)
    r = random.Random(5)
    card = mat("cardboard", (0.55, 0.42, 0.26), rough=0.95)
    for z in (0.11, 0.68, 1.23):
        x = sx0 + 0.1
        while x < sx1 - 0.3:
            w = r.uniform(0.3, 0.5)
            hh = r.uniform(0.25, 0.45)
            box("cbox", (w, 0.4, hh), (x + w / 2, 2.3, z + hh / 2), card, rot=(0, 0, r.uniform(-6, 6)))
            x += w + 0.05
    for k in range(4):
        cyl("tin", 0.09, 0.2, (0.5 + k * 0.3, 2.25, 1.88), mat("tin", (0.55, 0.55, 0.5), rough=0.4, metal=0.6), seg=8)
    if o.get("pest", True):
        S.on_left("pest", "poster_pest.png", 0.36, 0.48, -2.4, 0.2, 1.4)
    slab("mattress_old", -2.3, -1.0, -1.0, 0.1, 0.0, 0.14, mat("mattress_old", (0.55, 0.5, 0.4), rough=1.0))
    # one bare bulb on a flex, swinging a little: the light swings with it
    bx, by = o.get("bulb", (0.2, 0.4))
    swing = o.get("swing", 0.05)
    bulb_m = mat("bulb", (1, 1, 1), emit=(1.0, 0.78, 0.45), emit_strength=12.0)
    piv = _TL.bpy.data.objects.new("bulb_pivot", None)
    _TL.col().objects.link(piv)
    piv.location = (bx, by, 2.3)
    cord = cyl("cord", 0.006, 0.6, (0, 0, -0.3), mat("cord", (0.05, 0.05, 0.05), rough=0.6), seg=5)
    cord.parent = piv
    bulb = ball("bulb", 0.04, (0, 0, -0.64), bulb_m, subdiv=2)
    bulb.parent = piv
    try:
        bulb.visible_shadow = False   # the light sits inside the glass: don't let the bulb black out its own light
    except AttributeError:
        pass
    lo = light("bulb_light", "POINT", (0, 0, -0.66), (1.0, 0.75, 0.45), o.get("bulb_e", 55.0), size=0.05)
    lo.parent = piv
    for f in range(1, _frames() + 1):
        t = f / 30.0
        piv.rotation_euler = (swing * math.sin(t * 2.1), swing * 0.6 * math.sin(t * 1.3 + 1.0), 0)
        piv.keyframe_insert("rotation_euler", frame=f)
    FLICKER.append((lo, bulb_m, o.get("bulb_e", 55.0) * _TL.LIGHT_SCALE, "lamp", o.get("bulb_flicker", 0.4), 12))
    light("bfill", "POINT", (0.0, -1.6, 2.0), (0.6, 0.7, 0.75), o.get("fill", 6.0), size=0.6, shadow=False)
    anchors = {"floor": 0.0}
    if flooded:
        wz = o.get("water_z", 0.05)
        quad("water", 4.8, 5.2, (0.0, 0.0, wz), mat("water", (0.05, 0.06, 0.05), rough=0.04, spec=1.0, alpha=0.82), rot=(0, 0, 0))
        anchors["water_z"] = wz
    return anchors


# ------------------------------------------------------------------ poultry barn
def set_barn(o):
    world((0.55, 0.48, 0.38), 0.16)
    room(-3.0, 3.0, -3.0, 3.0, 3.2, mat("barn_floor", (0.62, 0.56, 0.44), tex="hay.png", tile=0.9, rough=1.0),
         mat("barn_wall", tex="planks.png", tile=1.6, rough=0.9), mat("barn_ceil", tex="planks_grey.png", tile=1.6, rough=0.9))
    hay = mat("hay", tex="hay.png", tile=0.6, rough=1.0)
    # straw on the floor, bales stacked on the right
    r = random.Random(9)
    for (x, y, z) in ((2.3, 2.3, 0.23), (2.3, 1.75, 0.23), (2.3, 2.3, 0.69), (1.75, 2.45, 0.23), (2.35, 1.2, 0.23)):
        box("bale", (0.9, 0.5, 0.46), (x, y, z), hay, rot=(0, 0, 90 if x > 2.2 else 0))
    # two tiers of wire cages along the left wall: chickens inside are props (tape_scene 'chickens')
    wire = mat("wire", tex="wire_mesh.png", tex_alpha=True, clip=True, rough=0.6, tile=0.4)
    wood = mat("cage_wood", (0.45, 0.33, 0.2), tex="planks.png", tile=0.8, rough=0.85)
    cages = []
    for tier, z0 in enumerate((0.45, 1.1)):
        slab("cage_floor", -3.0, -2.2, -1.6, 2.4, z0 - 0.04, z0, wood)
        slab("cage_front", -2.205, -2.2, -1.6, 2.4, z0, z0 + 0.6, wire)
        slab("cage_top", -3.0, -2.2, -1.6, 2.4, z0 + 0.6, z0 + 0.63, wood)
        for y in (-1.6, -0.6, 0.4, 1.4, 2.4):
            slab("cage_post", -2.23, -2.18, y - 0.025, y + 0.025, z0, z0 + 0.6, wood)
        for y in (-1.1, -0.1, 0.9, 1.9):
            cages.append((-2.6, y, z0))
    slab("cage_legs", -3.0, -2.2, -1.62, 2.42, 0.0, 0.41, mat("cage_dark", (0.18, 0.14, 0.1), rough=0.9))
    # feed trough, bucket, a post with the bird-flu notice
    slab("trough", -1.6, -0.6, 2.4, 2.7, 0, 0.22, mat("trough", (0.4, 0.42, 0.4), rough=0.5, metal=0.6))
    cyl("bucket", 0.15, 0.3, (0.6, 2.5, 0.15), mat("bucket", (0.5, 0.52, 0.5), rough=0.4, metal=0.6), seg=10, r2=0.12)
    slab("post", 1.0, 1.15, 0.6, 0.75, 0, 3.2, wood)
    if o.get("poster", True):
        S.sign("avian", "poster_poultry.png", 0.3, 0.4, (1.075, 0.592, 1.5), (90, 0, 0))
    # daylight: a bright doorway at the back, a sun shaft, a hanging lamp
    quad("doorway", 1.3, 2.2, (0.3, 2.99, 1.1), mat("doorway", tex="window_glare.png", uv_fixed=True, tex_emit=True,
                                                   emit_strength=o.get("door_emit", 2.4)),
         rot=(90, 0, 0))
    light("sun", "SPOT", (0.3, 2.7, 3.0), (1.0, 0.9, 0.7), o.get("sun_e", 700.0), size=0.3, spot=45, rot=(-35, 0, 0))
    light("door_fill", "AREA", (0.3, 2.8, 1.2), (1.0, 0.9, 0.75), o.get("door_e", 70.0), size=1.3, size_y=2.0, rot=(90, 0, 0))
    if o.get("lamp", True):
        lamp("barn_lamp", (-0.4, 0.3, 2.6), energy=o.get("lamp_e", 45.0), shade_col=(0.25, 0.3, 0.25), seed=4, flicker=0.2)
    if o.get("cage_light"):
        fluoro("cage_tube", (-1.9, 0.4, 2.2), length=3.2, width=0.2, energy=o["cage_light"], axis="y", flicker=0.15, seed=44)
    return {"floor": 0.0, "cages": cages}


# ------------------------------------------------------------------ virology lab
def set_lab(o):
    world((0.55, 0.6, 0.62), 0.22)
    room(-2.6, 2.6, -4.0, 4.0, 2.7, mat("lab_floor", tex="lino_corridor.png", tile=1.2, rough=0.3, spec=0.5),
         mat("lab_wall", tex="tile_lab.png", tile=1.0, rough=0.35), mat("ceil", tex="ceiling_tile.png", tile=1.2))
    top = mat("epoxy", (0.06, 0.06, 0.07), rough=0.25, spec=0.6)
    cab = mat("lab_cab", (0.86, 0.87, 0.85), rough=0.5)
    glass = mat("lab_glass", (0.8, 0.9, 0.95), rough=0.05, spec=0.9, alpha=0.25)
    # benches down both walls leave an aisle along x=0
    for (x0, x1) in ((-2.6, -1.4), (1.4, 2.6)):
        slab("bench_cab", x0, x1, -3.0, 3.6, 0, 0.86, cab)
        slab("bench_top", x0 - 0.02, x1 + 0.02, -3.02, 3.62, 0.86, 0.91, top)
    r = random.Random(3)
    liq = [(0.2, 0.8, 0.3), (0.85, 0.15, 0.1), (0.2, 0.4, 0.9), (0.9, 0.75, 0.15)]
    for side, bx in ((-1, -1.75), (1, 1.75)):
        y = -2.6
        while y < 3.3:
            k = r.randint(0, 5)
            if k == 0:   # flask
                c = liq[r.randint(0, 3)]
                cyl("flask", 0.09, 0.18, (bx, y, 1.0), glass, seg=10, r2=0.025)
                cyl("flask_liq", 0.07, 0.07, (bx, y, 0.945), mat(f"liq{c}", c, rough=0.1, alpha=0.7, emit=c, emit_strength=0.3), seg=10, r2=0.045)
            elif k == 1:  # tube rack
                box("rack", (0.3, 0.1, 0.06), (bx, y, 0.94), mat("rack", (0.85, 0.85, 0.8), rough=0.5))
                for t in range(6):
                    c = liq[(t + int(y * 3)) % 4]
                    cyl("tube", 0.012, 0.12, (bx - 0.12 + t * 0.048, y, 1.0), mat(f"liq{c}", c, rough=0.1, alpha=0.7, emit=c, emit_strength=0.3), seg=6)
            elif k == 2:  # petri stack
                for t in range(4):
                    cyl("petri", 0.06, 0.015, (bx + r.uniform(-0.1, 0.1), y, 0.92 + t * 0.016), glass, seg=10)
            elif k == 3:  # microscope
                m = mat("scope", (0.88, 0.88, 0.86), rough=0.4)
                box("scope_base", (0.18, 0.24, 0.04), (bx, y, 0.93), m)
                box("scope_arm", (0.05, 0.06, 0.3), (bx, y + 0.09, 1.08), m)
                cyl("scope_tube", 0.025, 0.2, (bx, y - 0.02, 1.2), mat("scope_dark", (0.1, 0.1, 0.1), rough=0.4), seg=8, rot=(25, 0, 0))
            elif k == 4:  # centrifuge
                cyl("centrifuge", 0.16, 0.18, (bx, y, 1.0), mat("centri", (0.8, 0.82, 0.85), rough=0.4), seg=12)
            y += r.uniform(0.45, 0.8)
    # fume hood and a CRT with the sequencing run, both glowing
    slab("hood", 0.9, 2.5, 3.3, 3.95, 0.86, 2.4, cab)
    quad("hood_glass", 1.4, 0.9, (1.7, 3.28, 1.4), glass, rot=(90, 0, 0))
    quad("hood_back", 1.4, 1.0, (1.7, 3.9, 1.4), mat("hood_light", (0.9, 0.95, 1.0), emit=(0.85, 0.95, 1.0), emit_strength=1.6), rot=(90, 0, 0))
    beige = mat("beige", (0.78, 0.74, 0.64), rough=0.5)
    box("lab_crt", (0.42, 0.42, 0.38), (-1.9, 1.2, 1.1), beige, rot=(0, 0, 90))
    quad("lab_crt_scr", 0.32, 0.25, (-1.685, 1.2, 1.12), mat("dna_m", tex="dna_screen.png", uv_fixed=True, tex_emit=True,
                                                          emit_strength=1.8, rough=0.1), rot=(90, 0, 90))
    light("crt_glow", "AREA", (-1.5, 1.2, 1.12), (0.4, 1.0, 0.6), 8.0, size=0.4, rot=(90, 0, 90), shadow=False)
    # fridge, signs, door at the far end
    slab("fridge", -2.55, -1.75, 3.2, 3.95, 0, 1.9, mat("fridge", (0.92, 0.92, 0.9), rough=0.35))
    S.sign("fridge_bio", "sign_bio.png", 0.3, 0.23, (-2.15, 3.195, 1.5), (90, 0, 0))
    S.on_back("bsl", "poster_bsl.png", 0.42, 0.56, 0.0, 4.0, 1.55)
    for k, y in enumerate((-2.4, -0.6, 1.2, 3.0)):
        fluoro(f"ltube{k}", (0.0, y, 2.66), energy=o.get("tube_e", 85.0), flicker=o.get("flicker", 0.0) if k in o.get("flicker_k", [2]) else 0.0,
               seed=110 + k, axis="y", dead=(k in o.get("dead", [])))
    return {"floor": 0.0}


# ------------------------------------------------------------------ variants of the symptom sets
def blood_bag(x, y, z, tube_to):
    """Transfusion bag on an IV pole at (x, y) hanging from z, its line running down to `tube_to`; drips keyed in the chamber."""
    bag = mat("bloodbag", tex="bag_blood.png", uv_fixed=True, rough=0.25, spec=0.7)
    red = mat("blood_line", (0.32, 0.01, 0.02), rough=0.2, spec=0.7)
    box("bag_body", (0.16, 0.05, 0.24), (x, y, z - 0.12), mat("bag_side", (0.38, 0.02, 0.03), rough=0.25, spec=0.7))
    quad("bag_front", 0.15, 0.23, (x, y - 0.027, z - 0.12), bag, rot=(90, 0, 0))
    cyl("chamber", 0.012, 0.07, (x, y, z - 0.3), mat("chamber", (0.9, 0.9, 0.95), rough=0.05, alpha=0.35), seg=8)
    # the line: a few straight segments sagging down to the patient
    p0 = (x, y, z - 0.34)
    p2 = tube_to
    p1 = ((p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2, min(p0[2], p2[2]) - 0.25)
    pts = []
    for i in range(9):
        t = i / 8
        q = tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2))
        pts.append(q)
    from mathutils import Vector
    for a, b in zip(pts, pts[1:]):
        va, vb = Vector(a), Vector(b)
        mid = (va + vb) / 2
        d = vb - va
        ob = cyl("line", 0.005, d.length, mid, red, seg=5)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = d.to_track_quat("Z", "Y")
    # drips falling in the chamber, one every 20 frames
    drop = mat("drip_red", (0.4, 0.01, 0.02), rough=0.1, spec=0.8)
    for k in range(3):
        d = ball(f"drip{k}", 0.004, (x, y, z - 0.27), drop, subdiv=1)
        for f in range(1, _frames() + 1):
            ph = ((f + k * 20) % 60) / 20.0
            d.location.z = z - 0.27 - (0.055 * ph * ph if ph < 1.0 else 0.06)
            d.scale = (1, 1, 1) if ph < 1.0 else (0, 0, 0)
            d.keyframe_insert("location", frame=f)
            d.keyframe_insert("scale", frame=f)


def set_ward_blood(o):
    a = S.set_ward(o)
    bx, by = a["bed"]
    S.iv_pole(bx + 0.72, by + 0.4)
    blood_bag(bx + 0.72, by + 0.4, 1.85, o.get("tube_to", (bx + 0.3, by + 0.3, a["bed_top"] + 0.12)))
    return a


def set_living_heat(o):
    a = S.set_living(dict(o, lamp_e=o.get("lamp_e", 0.0), fill=o.get("fill", 18.0), tv_off=True))
    # the curtains are open on a white-hot afternoon: a glaring window over the night one, sun pouring in
    quad("glare", 1.2, 1.1, (2.385, -0.4, 1.4), mat("glare_m", tex="window_glare.png", uv_fixed=True, tex_emit=True,
                                                   emit_strength=o.get("glare_e", 3.2)), rot=(90, 0, -90))
    light("sun_in", "AREA", (2.3, -0.4, 1.4), (1.0, 0.88, 0.68), o.get("sun_e", 260.0), size=1.2, size_y=1.1, rot=(90, 0, -90))
    S.on_left("heat_cal", "calendar_heat.png", 0.3, 0.4, -2.4, -1.2, 1.5)
    # a standing fan by the sofa, blades spinning
    fx, fy = o.get("fan", (0.9, 1.4))
    fm = mat("fan_body", (0.85, 0.85, 0.82), rough=0.4)
    cyl("fan_base", 0.18, 0.04, (fx, fy, 0.02), fm, seg=10)
    cyl("fan_pole", 0.015, 1.0, (fx, fy, 0.52), fm, seg=6)
    cyl("fan_motor", 0.07, 0.14, (fx, fy + 0.03, 1.06), fm, seg=10, rot=(90, 0, 0))
    hub = _TL.bpy.data.objects.new("fan_hub", None)
    _TL.col().objects.link(hub)
    hub.location = (fx, fy - 0.06, 1.06)
    hub.rotation_mode = "XYZ"
    blade_m = mat("fan_blade", (0.7, 0.8, 0.9), rough=0.3, alpha=0.75)
    for k in range(3):
        b = box("fan_blade", (0.07, 0.006, 0.2), (0, 0, 0.11), blade_m)
        b.parent = hub
        piv = _TL.bpy.data.objects.new("fan_bpiv", None)
        _TL.col().objects.link(piv)
        piv.parent = hub
        piv.rotation_euler = (0, math.radians(120 * k), 0)
        b.parent = piv
    for f in (1, _frames() + 1):
        hub.rotation_euler = (0, -f * 0.9, 0)
        hub.keyframe_insert("rotation_euler", frame=f)
    _constant(hub)
    return a


def set_morgue_cold(o):
    a = S.set_morgue(dict(o, lamp_e=o.get("lamp_e", 120.0), flicker=o.get("flicker", 0.6)))
    st = S.M_steel()
    bench = o.get("bench", (0.0, -0.3))
    if bench:
        bx, by = bench
        slab("bench_top", bx - 0.6, bx + 0.6, by - 0.22, by + 0.22, 0.42, 0.46, st)
        for dx in (-0.5, 0.5):
            slab("bench_leg", bx + dx - 0.03, bx + dx + 0.03, by - 0.18, by + 0.18, 0, 0.42, st)
    # frost: a cold blue fill and pale ice on the drawers
    light("cold_fill", "AREA", (0.0, -1.0, 2.4), (0.55, 0.75, 1.0), o.get("cold_e", 60.0), size=2.0, size_y=1.5)
    ice = mat("frost", (0.85, 0.92, 1.0), rough=0.6, alpha=0.35)
    r = random.Random(4)
    for k in range(14):
        box("frost", (r.uniform(0.2, 0.6), 0.01, r.uniform(0.05, 0.2)), (r.uniform(-0.9, 0.9), 2.43, r.uniform(0.2, 2.1)), ice)
    return dict(a, bench=bench, seat=0.46)


# ------------------------------------------------------------------ v6.1: remade / new Transmission + Abilities sets
def _hide_bpy(*names):
    import dress_modern as DM
    DM.hide(*names)


def screen_swap(name, w, h, loc, rot, tex_a, tex_b, switch, blink=12, glow_a=(0.4, 1.0, 0.6), glow_b=(1.0, 0.15, 0.1),
                glow_e=10.0, glow_off=(0.0, -0.3, 0.0)):
    """A CRT face that shows `tex_a`, then from frame `switch` flashes `tex_b` (on/off every `blink` frames, then
    steady). The screen's glow light turns from green to red with it."""
    ma = mat(f"{name}_a", tex=tex_a, uv_fixed=True, tex_emit=True, emit_strength=1.8, rough=0.15)
    mb = mat(f"{name}_b", tex=tex_b, uv_fixed=True, tex_emit=True, emit_strength=2.4, rough=0.15)
    qa = quad(f"{name}_qa", w, h, loc, ma, rot=rot)
    qb = quad(f"{name}_qb", w, h, loc, mb, rot=rot)
    # a dead-black tube face just behind: the screen goes dark between flashes instead of vanishing
    import math as _m
    rz = _m.radians(rot[2])
    quad(f"{name}_dark", w, h, (loc[0] - 0.004 * _m.sin(rz), loc[1] + 0.004 * _m.cos(rz), loc[2]),
         mat("crt_dead", (0.02, 0.02, 0.025), rough=0.15, spec=0.6), rot=rot)
    gl = light(f"{name}_glow", "AREA", (loc[0] + glow_off[0], loc[1] + glow_off[1], loc[2] + glow_off[2]), glow_a, glow_e,
               size=max(w, h) * 1.3, rot=rot, shadow=False)
    n = _frames()
    for f in range(0, n + 2):
        # flash: on for 2/3 of each beat, steady once the alarm has rung six times
        on_b = f >= switch and (f - switch >= blink * 6 or (f - switch) % blink < blink * 2 // 3)
        qa.scale = (0, 0, 0) if f >= switch else (1, 1, 1)
        qb.scale = (1, 1, 1) if on_b else (0, 0, 0)
        qa.keyframe_insert("scale", frame=f)
        qb.keyframe_insert("scale", frame=f)
        c = glow_b if f >= switch else glow_a
        gl.data.color = c
        gl.data.energy = glow_e * _TL.LIGHT_SCALE * (1.6 if on_b else (0.5 if f >= switch else 1.0))
        gl.data.keyframe_insert("color", frame=f)
        gl.data.keyframe_insert("energy", frame=f)
    for ob in (qa, qb):
        ad = ob.animation_data
        for fc in _TL._fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    for fc in _TL._fcurves(gl.data.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    return qa, qb


def pipe_path(name, pts, r, m):
    from mathutils import Vector
    for a, b in zip(pts, pts[1:]):
        va, vb = Vector(a), Vector(b)
        ob = cyl(name, r, (vb - va).length, (va + vb) / 2, m, seg=8)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = (vb - va).to_track_quat("Z", "Y")
        ball(name + "_j", r, tuple(vb), m)


def set_kitchen_water(o):
    """The kitchen on a boil-water day: a tall swan-neck tap over the sink, a jug of cloudy tap water, the council's
    BOIL WATER notice on the wall behind him and on the cupboard."""
    a = S.set_kitchen(o)
    chrome = mat("chrome", (0.8, 0.8, 0.82), rough=0.25, metal=0.9)
    sx, sy, sz = o.get("spout", (-0.3, 1.47, 1.24))
    pipe_path("swan_tap", [(sx, 1.8, 0.935), (sx, 1.8, sz + 0.06), (sx, sy + 0.12, sz + 0.1), (sx, sy, sz + 0.03), (sx, sy, sz)], 0.013, chrome)
    cyl("tap_lever", 0.008, 0.12, (sx + 0.06, 1.78, sz - 0.05), chrome, seg=6, rot=(0, 70, 0))
    # cloudy water: in a jug on the worktop and standing in the sink bowl
    murky = mat("murky", (0.55, 0.5, 0.34), rough=0.1, spec=0.7, alpha=0.8, emit=(0.45, 0.4, 0.28), emit_strength=0.25)
    jx, jy = o.get("jug", (0.55, 1.42))
    cyl("jug", 0.07, 0.2, (jx, jy, 1.03), mat("jug_glass", (0.85, 0.92, 0.95), rough=0.05, spec=0.9, alpha=0.3), seg=12, r2=0.06)
    cyl("jug_water", 0.064, 0.14, (jx, jy, 1.0), murky, seg=12, r2=0.06)
    slab("sink_water", sx - 0.25, sx + 0.25, 1.42, 1.76, 0.87, 0.875, murky)
    nx, ny, nz = o.get("notice", (-1.9, 0.55, 1.5))
    S.on_left("boil_notice", "notice_boil.png", 0.42, 0.55, nx, ny, nz)
    S.sign("boil_notice2", "notice_boil.png", 0.24, 0.31, (0.68, 1.543, 1.8), (90, 0, 3))
    if o.get("card"):
        # the water company's leaflet, propped against the splashback beside the tap and turned toward the room
        cx_, cy_, cz_, cr_ = o["card"]
        S.sign("boil_card", "notice_boil.png", 0.2, 0.26, (cx_, cy_, cz_), (78, 0, cr_))
    return dict(a, spout=(sx, sy, sz))


def set_basement_store(o):
    """The basement as a lit store room for the rats: a working strip light, a torn feed sack with grain spilt across
    the floor, gnawed boxes, droppings, a low crate she reaches into."""
    a = set_basement(dict(o, bulb_e=o.get("bulb_e", 120.0), fill=o.get("fill", 40.0)))
    for k, loc in enumerate(o.get("tubes", [(0.0, 0.8, 2.25)])):
        fluoro(f"store_tube{k}", loc, length=1.2, width=0.25, energy=o.get("tube_e", 140.0), flicker=0.1 if k == 0 else 0.0, seed=120 + k)
    r = random.Random(12)
    sx, sy = o.get("sack", (-0.9, 1.4))
    sack = mat("sack", (0.62, 0.52, 0.36), rough=1.0)
    box("sack", (0.5, 0.35, 0.28), (sx, sy, 0.14), sack, rot=(0, 0, 20))
    ball("sack_top", 0.2, (sx - 0.1, sy + 0.05, 0.3), sack, subdiv=1, scale=(1.3, 1.0, 0.5))
    grain = mat("grain", (0.82, 0.7, 0.38), rough=0.9)
    for k in range(70):
        ang, d = r.uniform(-1.2, 1.6), r.uniform(0.1, 0.9) ** 1.5
        box("grain", (0.012, 0.008, 0.006), (sx + 0.3 + d * math.cos(ang), sy - 0.2 - d * math.sin(ang) * 0.8, 0.003), grain,
            rot=(0, 0, r.uniform(0, 180)))
    dark = mat("dropping", (0.06, 0.05, 0.04), rough=0.9)
    for k in range(40):
        box("dropping", (0.012, 0.005, 0.005), (r.uniform(-1.6, 1.6), r.uniform(-0.6, 2.0), 0.003), dark, rot=(0, 0, r.uniform(0, 180)))
    cx, cy = o.get("crate", (0.9, 1.75))
    cw = mat("crate_w", (0.55, 0.42, 0.26), rough=0.9)
    base = 0.0
    if o.get("stack", True):
        # two closed crates make a waist-high stand
        box("stack1", (0.66, 0.46, 0.3), (cx, cy, 0.15), mat("crate_w2", (0.5, 0.38, 0.24), tex="planks.png", tile=0.5, rough=0.9))
        box("stack2", (0.62, 0.44, 0.28), (cx + 0.02, cy, 0.44), mat("crate_w2", (0.5, 0.38, 0.24), tex="planks.png", tile=0.5, rough=0.9), rot=(0, 0, 4))
        base = 0.58
    # the open box on top, chewed at the corner
    card = mat("cardboard", (0.55, 0.42, 0.26), rough=0.95)
    for (dx, dy, w, d) in ((0, -0.17, 0.52, 0.02), (0, 0.17, 0.52, 0.02), (-0.26, 0, 0.02, 0.34), (0.26, 0, 0.02, 0.34)):
        box("openbox_side", (w, d, 0.26), (cx + dx, cy + dy, base + 0.13), card)
    box("openbox_bottom", (0.52, 0.34, 0.02), (cx, cy, base + 0.01), card)
    for dx in (-0.12, 0.12):
        box("openbox_flap", (0.24, 0.02, 0.16), (cx + dx, cy - 0.21, base + 0.3), card, rot=(-35, 0, 0))
    rag = mat("rag", (0.7, 0.68, 0.6), rough=1.0)
    ball("box_rags", 0.2, (cx, cy, base + 0.08), rag, subdiv=1, scale=(1.1, 0.7, 0.3))
    for k in range(3):
        box("gnawed", (0.32, 0.26, 0.2), (cx - 1.6 + k * 0.12, cy + 1.2 + r.uniform(-0.05, 0.05), 0.12 + k * 0.03), card, rot=(0, 0, r.uniform(-20, 20)))
    return dict(a, crate=(cx, cy), box_floor=base + 0.02)


def set_lab_fail(o):
    """The virology lab at night, one workstation in use: microscope, the sequencer and its CRT (green alignment,
    then a flashing red MISMATCH from frame `switch`), his notes, sample rack."""
    a = set_lab(o)
    import dress_modern as DM
    yw = o.get("ws_y", 0.6)
    DM.hide_near(("flask", "flask_liq", "rack", "tube", "petri", "scope_base", "scope_arm", "scope_tube", "centrifuge"),
                 -2.7, -1.3, yw - 0.9, yw + 1.2)
    DM.hide("lab_crt", "lab_crt_scr", "crt_glow")
    if o.get("clear"):
        DM.hide_near(("flask", "flask_liq", "rack", "tube", "petri", "scope_base", "scope_arm", "scope_tube", "centrifuge"), *o["clear"])
    beige = mat("beige", (0.78, 0.74, 0.64), rough=0.5)
    # CRT on the bench, turned toward the camera (crt_yaw: 0 faces -Y, 90 faces the aisle)
    import math as _m
    cx, cy = o.get("crt", (-2.08, yw + 0.55))
    cyaw = o.get("crt_yaw", 70.0)
    nx_, ny_ = _m.sin(_m.radians(cyaw)), -_m.cos(_m.radians(cyaw))
    box("ws_crt", (0.48, 0.46, 0.44), (cx, cy, 1.14), beige, rot=(0, 0, cyaw))
    screen_swap("ws_scr", 0.38, 0.29, (cx + nx_ * 0.232, cy + ny_ * 0.232, 1.15), (90, 0, cyaw), "screen_align.png", "screen_mismatch.png",
                o.get("switch", 70), glow_off=(nx_ * 0.3, ny_ * 0.3, 0.0), glow_e=o.get("glow_e", 14.0))
    box("ws_keyboard", (0.45, 0.16, 0.03), (cx + nx_ * 0.45, cy + ny_ * 0.45, 0.925), beige, rot=(0, 0, cyaw))
    # sequencer: a beige box with a red status LED that starts blinking with the verdict
    qx, qy = o.get("seq", (-2.15, yw + 1.25))
    box("sequencer", (0.5, 0.42, 0.34), (qx, qy, 1.08), mat("seq_body", (0.86, 0.86, 0.82), rough=0.45))
    quad("seq_panel", 0.3, 0.12, (qx + 0.251, qy, 1.14), mat("seq_panel", (0.15, 0.17, 0.2), rough=0.3), rot=(90, 0, 90))
    led = mat("seq_led", (1, 0.1, 0.05), emit=(1.0, 0.08, 0.05), emit_strength=8.0)
    ball("seq_led", 0.012, (qx + 0.255, qy - 0.08, 1.14), led)
    DM.blink(led, period=10, duty=0.5)
    # microscope where he works, the eyepiece tipped toward him
    m = mat("scope", (0.88, 0.88, 0.86), rough=0.4)
    mx, my = o.get("scope", (-1.6, yw))
    box("ws_scope_base", (0.2, 0.16, 0.04), (mx, my, 0.93), m)
    box("ws_scope_arm", (0.06, 0.05, 0.32), (mx - 0.08, my, 1.09), m)
    cyl("ws_scope_tube", 0.028, 0.24, (mx + 0.01, my, 1.22), mat("scope_dark", (0.1, 0.1, 0.1), rough=0.4), seg=8, rot=(0, 30, 0))
    cyl("ws_scope_stage", 0.06, 0.012, (mx, my, 1.0), mat("scope_dark", (0.1, 0.1, 0.1)), seg=10)
    # notes spread on the bench, a sample rack
    S.sign("ws_notes", "notes_fail.png", 0.21, 0.28, (-1.62, yw - 0.5, 0.913), (0, 0, 75))
    S.sign("ws_notes2", "memo.png", 0.2, 0.26, (-1.75, yw - 0.65, 0.912), (0, 0, 100))
    box("ws_rack", (0.08, 0.3, 0.05), (-2.0, yw + 0.05, 0.94), mat("rack", (0.85, 0.85, 0.8), rough=0.5))
    for t in range(6):
        c = [(0.2, 0.8, 0.3), (0.85, 0.15, 0.1)][t % 2]
        cyl("ws_tube", 0.011, 0.11, (-2.0, yw - 0.1 + t * 0.06, 1.0), mat(f"liq{c}", c, rough=0.1, alpha=0.7, emit=c, emit_strength=0.3), seg=6)
    if o.get("desk_lamp", True):
        light("ws_lamp", "SPOT", (-1.5, yw - 0.2, 1.75), (1.0, 0.92, 0.8), o.get("lamp_e", 60.0), size=0.1, spot=70, rot=(0, -30, 0))
    return dict(a, bench_top=0.91, notes=(-1.62, yw - 0.5, 0.913))


def set_bath_pills(o):
    """The bathroom of a man ten days into antibiotics that aren't working: pill bottles crowding the basin, empty
    blister strips, tissues, a full bin."""
    a = S.set_bathroom(o)
    import dress_modern as DM
    sx = o.get("sink_x", 0.0)
    r = random.Random(8)
    amber = mat("rx_amber", (0.55, 0.24, 0.05), rough=0.2, spec=0.8, alpha=0.88)
    cap = mat("rx_cap", (0.94, 0.94, 0.92), rough=0.5)
    lab = mat("rx_label", tex="label_rx.png", uv_fixed=True, rough=0.8)
    spots = o.get("bottles", [(-0.24, 1.07, False), (-0.15, 1.03, False), (0.2, 1.03, False), (0.27, 1.1, True), (-0.27, 1.18, True),
                              (0.12, 1.1, False), (-0.06, 1.0, True), (0.29, 1.01, False)])
    for k, (dx, y, lying) in enumerate(spots):
        x = sx + dx
        if lying:
            cyl("rx_b", 0.03, 0.095, (x, y, 0.915), amber, seg=10, rot=(90, 0, r.uniform(-60, 60)))
        else:
            cyl("rx_b", 0.03, 0.095, (x, y, 0.93), amber, seg=10)
            cyl("rx_cap", 0.032, 0.024, (x, y, 0.99), cap, seg=10)
            ly = math.radians(o.get("label_yaw", 0.0))
            quad("rx_lab", 0.06, 0.04, (x + 0.0315 * math.sin(ly), y - 0.0315 * math.cos(ly), 0.928), lab, rot=(90, 0, o.get("label_yaw", 0.0)))
    S.sign("rx_carton", "label_rx.png", 0.16, 0.08, (sx - 0.05, 0.99, 0.94), (75, 0, 0))
    foil = mat("blister", (0.75, 0.76, 0.78), rough=0.3, metal=0.7)
    for k in range(4):
        box("blister", (0.09, 0.045, 0.004), (sx + r.uniform(-0.25, 0.25), r.uniform(0.98, 1.08), 0.89), foil, rot=(0, 0, r.uniform(0, 180)))
    tis = mat("tissue", (0.95, 0.95, 0.93), rough=1.0)
    for k in range(7):
        ball("tissue", 0.035, (r.uniform(-0.75, -0.2), r.uniform(1.05, 1.35), 0.29 + (0.0 if k < 4 else -0.28)), tis, subdiv=1, scale=(1, 1, 0.7))
    if o.get("carton"):
        # the antibiotics carton standing at the back of the basin, its big label turned to the camera (+X)
        DM.hide("dm_soapdish", "dm_soap")
        cx, cy = o["carton"]
        box("rx_carton_box", (0.06, 0.2, 0.12), (cx, cy, 0.94), mat("rx_box", (0.95, 0.95, 0.97), rough=0.6))
        quad("rx_carton_face", 0.19, 0.114, (cx + 0.031, cy, 0.94), mat("rx_big", tex="label_rx_big.png", uv_fixed=True, rough=0.7),
             rot=(90, 0, 90))
    else:
        box("rx_box", (0.12, 0.05, 0.08), (sx + 0.2, 1.33, 1.08), mat("rx_box", (0.9, 0.9, 0.95), rough=0.6))
    return a


def set_basement_mould(o):
    """The damp basement gone bad: black mould blooming up the brick and across the ceiling corner, on the boxes and
    the old mattress, water stains, everything sweating."""
    a = set_basement(o)
    r = random.Random(o.get("seed", 21))
    mm = mat("mould_m", (1, 1, 1), tex="mould.png", uv_fixed=True, tex_alpha=True, clip=True, rough=0.95)
    walls = o.get("mould", [])
    for k, (wall, u, z, s) in enumerate(walls):
        if wall == "left":
            quad(f"mould{k}", s, s * r.uniform(0.7, 1.1), (-2.4 + 0.004 + k * 0.0005, u, z), mm, rot=(90, r.uniform(-30, 30), 90))
        elif wall == "back":
            quad(f"mould{k}", s, s * r.uniform(0.7, 1.1), (u, 2.6 - 0.004 - k * 0.0005, z), mm, rot=(90, r.uniform(-30, 30), 0))
        elif wall == "right":
            quad(f"mould{k}", s, s * r.uniform(0.7, 1.1), (2.4 - 0.004 - k * 0.0005, u, z), mm, rot=(90, r.uniform(-30, 30), -90))
        elif wall == "ceil":
            quad(f"mould{k}", s, s, (u, z, 2.3 - 0.004 - k * 0.0005), mm, rot=(180, 0, r.uniform(0, 180)))
        elif wall == "box":
            # on the shelf boxes' fronts (shelf front face y = 2.1)
            quad(f"mould{k}", s, s * 0.8, (u, 2.095, z), mm, rot=(90, r.uniform(-30, 30), 0))
    # a sheen of damp on the floor
    quad("damp_floor", 2.2, 1.4, (o.get("damp_x", -0.8), 1.6, 0.002), mat("damp", (0.5, 0.48, 0.42), tex="decal_wet.png", uv_fixed=True,
                                                                          tex_alpha=True, rough=0.05, spec=0.9, clip=True), rot=(0, 0, 0))
    return a


def set_ward_neuro(o):
    """A ward turned into a neuro observation room: bed pushed aside, a yellow tape line down the lino for the
    heel-to-toe walk, a NEURO OBS sign, a chair at the end of the line."""
    a = S.set_ward(dict(o, bed=o.get("bed", (1.2, 1.15))))
    x = o.get("line_x", -0.3)
    y0, y1 = o.get("line", (-2.2, 1.9))
    tape = mat("tape_yellow", (0.95, 0.78, 0.08), rough=0.6, emit=(0.4, 0.3, 0.0), emit_strength=0.15)
    slab("tape_line", x - 0.025, x + 0.025, y0, y1, 0.0, 0.003, tape)
    for yy in (y0, y1):
        slab("tape_end", x - 0.2, x + 0.2, yy - 0.025, yy + 0.025, 0.0, 0.003, tape)
    for yy in [y0 + (y1 - y0) * k / 6 for k in range(1, 6)]:
        slab("tape_tick", x - 0.07, x + 0.07, yy - 0.012, yy + 0.012, 0.0, 0.003, tape)
    S.on_back("neuro_sign", "sign_neuro.png", 0.7, 0.22, -0.4, 2.2, 2.2)
    return a


SETS = {"terminal": set_terminal, "basement": set_basement, "barn": set_barn, "lab": set_lab,
        "ward_blood": set_ward_blood, "living_heat": set_living_heat, "morgue_cold": set_morgue_cold,
        "kitchen_water": set_kitchen_water, "basement_store": set_basement_store, "lab_fail": set_lab_fail,
        "bath_pills": set_bath_pills, "basement_mould": set_basement_mould, "ward_neuro": set_ward_neuro}
