"""Write tools/tapes/tapes_hist_1919.json: the real-history newsreel films of 1919-1922 (hi_*), in date order.

Each film is a short newsreel shot of a real, non-plague event, played by the game on its real date with the headline
under it. Generic low-poly people only (the soldier, and the home / office rigs with clips retargeted at render time),
dressed in period clothes by tape_sets_hist_1919.py ("outfit"); sets, crowds and props are in that module too.

Run:  python tools/tapes/make_specs_hist_1919.py
Then: blender -b -P tools/tapes/tape_scene.py -- tools/tapes/tapes_hist_1919.json <ids>
      python tools/tapes/film.py tools/tapes/tapes_hist_1919.json <ids>   (back up assets/tapes_1919/index.json first)
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = json.load(open(os.path.join(HERE, "tapes_1919.json"), encoding="utf-8"))

SOLDIER = {"char": "soldier", "glb": "soldier_lib0.glb"}
OFFICE = {"char": "office", "glb": "office_lib0.glb"}
HOME = {"char": "home", "glb": "home_lib0.glb"}

COAT = [0.075, 0.068, 0.06]          # a dark wool suit / overcoat
COAT2 = [0.12, 0.11, 0.095]
PALE = [0.66, 0.63, 0.56]
TAILS = [0.03, 0.028, 0.026]          # frock-coat skirts


def walk(rig, speed=0.85, loops=8, start=0.8):
    return [{"clip": "walking_man", "src": f"../meshy/{rig}_walking.glb", "from": start, "to": 25.6, "loops": loops, "speed": speed}]


def stand(rig="office"):
    """A still standing pose (the first frames of a retargeted clip, held)."""
    src = {"office": "office_vomiting.glb", "home": "home_nausea.glb", "soldier": "office_vomiting.glb"}[rig]
    return [{"clip": "retarget_clip", "src": src, "from": 0, "to": 2, "speed": 0.012}]


def idle(rig="office", start=0, speed=0.6):
    """Standing and shifting weight, hands on hips now and then (Mirror_Viewing)."""
    return [{"clip": "Mirror_Viewing", "src": "gown_lib0.glb", "from": start, "to": 176, "speed": speed}]


def wave_arm(bone, side=1.0, fwd=(1, 0), lo=-0.25, hi=0.78, sway=0.22, period=16, f0=10, f1=150, infl=1.0, ramp=None):
    """IK keys raising an arm over the head and waving it: offsets from Spine02 in world axes. fwd: the person's facing
    (x, y); side: +1 right arm, -1 left arm."""
    fx, fy = fwd
    rx, ry = fy * side, -fx * side          # the hand's side: someone facing (fx, fy) has their right at (fy, -fx)
    keys = [[1, {"bone": "Spine02", "off": [rx * 0.22 + fx * 0.05, ry * 0.22 + fy * 0.05, lo]}, 0.0]]
    if ramp:            # stay down until f0 - ramp (not a slow rise from frame 1)
        keys.append([f0 - ramp, {"bone": "Spine02", "off": [rx * 0.22 + fx * 0.05, ry * 0.22 + fy * 0.05, lo]}, 0.0])
    f = f0
    k = 0
    while f <= f1:
        s = sway if k % 2 else -sway
        keys.append([f, {"bone": "Spine02", "off": [rx * (0.28 + s) + fx * 0.12, ry * (0.28 + s) + fy * 0.12, hi]}, infl])
        f += period
        k += 1
    return {"bone": bone, "keys": keys}


def fwd_of(yaw):
    """The (x, y) a person with this yaw faces (tape_scene: everyone faces -Y before yaw)."""
    import math
    a = math.radians(yaw)
    return (round(math.sin(a), 3), round(-math.cos(a), 3))


def cam(pos, target, lens=35, **kw):
    c = {"pos": pos, "target": target, "lens": lens}
    c.update(kw)
    return c


FILMS = {}


def euler_pt(p, at, rot_deg):
    """World position of point p in an object at `at` rotated by Blender XYZ euler degrees (Rz @ Ry @ Rx)."""
    import math
    x, y, z = p
    a, b, c = (math.radians(v) for v in rot_deg)
    y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    x, z = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b)
    x, y = x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)
    return [round(at[0] + x, 3), round(at[1] + y, 3), round(at[2] + z, 3)]


def walk_path(start, end, f0=1, f1=180):
    """Root offsets for a walker gliding from start to end (pos = start)."""
    return [[f0, [0, 0, 0]], [f1, [round(end[0] - start[0], 3), round(end[1] - start[1], 3), 0]]]


def yaw_to(start, end):
    """The yaw that faces a walker from start towards end."""
    import math
    return round(math.degrees(math.atan2(end[0] - start[0], -(end[1] - start[1]))), 1)


# ----------------------------------------------------------------------------------- 15 JUN 1919: the first non-stop
# transatlantic flight comes down in the bog by the wireless station near Clifden: the big twin-engined biplane on its nose
# in the peat, tail in the air, one airman climbing up out of the cockpit, the other already down and waving, men from the
# station hurrying over the bog towards it.
PLANE = {"at": [4.0, 20.0, -1.6], "pitch": -22.0, "roll": 5.0, "yaw": -110.0, "churn": True}   # nose in the peat, tail high on the left
_prot = [PLANE["pitch"], PLANE["roll"], PLANE["yaw"]]
COCKPIT = euler_pt((0, -1.55, 2.0), PLANE["at"], _prot)
RIM_R = euler_pt((0.5, -1.35, 2.08), PLANE["at"], _prot)     # plane's +x is the airman's right (he faces the nose)
RIM_L = euler_pt((-0.5, -1.35, 2.08), PLANE["at"], _prot)
RUN_A = ([1.6, 3.4], [3.4, 16.5])            # locals hurrying in past the camera towards the wreck
AIR2 = [1.0, 8.3]                          # the second airman, near the lens, waving them over
RUN_B = ([16.0, 24.0], [7.5, 18.5])          # more of them coming over the bog from the far right
FILMS["hi_transatlantic"] = dict(
    SOLDIER, label="TRANSATLANTIC", frames=180,
    set="h19_bog",
    set_opts={
        "seed": 15, "plane": PLANE, "masts": [[-16.0, -6.0, 4.0, 14.0], 85.0, 22.0], "tufts": 900, "ground_c": [1.3, 1.25, 1.2],
        "sun": 2.2, "sun_rot": [58, 0, 35], "sun_soft": 30.0, "fill": 1100.0, "ambient": 0.8, "sky_e": 1.05, "world": [0.5, 0.51, 0.52],
        "mist": {"d": 0.009, "h": 9.0, "c": [0.84, 0.85, 0.85]},
        "clones": [
            {"of": "extra1", "at": [[RUN_A[0][0] + 1.3, RUN_A[0][1] - 1.5, 0, 7], [RUN_A[0][0] - 0.5, RUN_A[0][1] - 3.2, 4, 14]],
             "tints": [[0.8, 0.8, 0.8], [1.15, 1.1, 1.0]]},
            {"of": "extra2", "at": [[RUN_B[0][0] + 1.4, RUN_B[0][1] + 1.2, 0, 9], [RUN_B[0][0] + 2.5, RUN_B[0][1] - 0.8, 0, 4],
                                    [RUN_B[0][0] + 4.0, RUN_B[0][1] + 0.5, 0, 15]],
             "tints": [[0.8, 0.8, 0.8], [1.1, 1.05, 1.0], [0.7, 0.7, 0.7]]},
        ],
    },
    # airman 1: climbing up out of the cockpit, hands on the rim, then waving
    clips=stand("soldier"), pos=[COCKPIT[0], COCKPIT[1], round(COCKPIT[2] - 1.62, 3)], yaw=PLANE["yaw"] + 180,
    path=[[1, [0, 0, 0]], [20, [0, 0, 0]], [84, [0, 0, 0.9]], [180, [0, 0, 0.9]]],
    outfit={"dark": 0.5, "hat": "flying"},
    reach=[{"bone": "LeftForeArm", "keys": [[1, RIM_L, 0.0], [16, RIM_L, 1.0], [70, RIM_L, 1.0], [90, RIM_L, 0.0]]},
           {"bone": "RightForeArm", "keys": [[1, RIM_R, 0.0], [16, RIM_R, 1.0], [70, RIM_R, 1.0], [90, RIM_R, 0.0]]},
           wave_arm("RightForeArm", side=1, fwd=fwd_of(PLANE["yaw"] + 180), f0=104, period=16, f1=180, ramp=10)],
    extras=[
        # 0: airman 2, down on the peat by the nose, waving the men over
        dict(SOLDIER, clips=idle("soldier", start=20, speed=0.5), pos=AIR2 + [0.0], yaw=-36,
             outfit={"dark": 0.5, "hat": "flying"},
             reach=[wave_arm("RightForeArm", side=1, fwd=fwd_of(-36), f0=30, period=17, f1=180, hi=0.75, ramp=12)]),
        # 1: a man from the station hurrying in past the camera (cloned)
        dict(OFFICE, clips=walk("office", 1.3, 12), pos=RUN_A[0] + [0.0], yaw=yaw_to(*RUN_A),
             path=walk_path(*RUN_A), path_linear=True,
             outfit={"hat": "cap", "coat": [0.1, 0.09, 0.08], "dark": 0.55}),
        # 2: more of them coming over the bog from the right (cloned)
        dict(OFFICE, clips=walk("office", 1.1, 14, start=6.0), pos=RUN_B[0] + [0.0], yaw=yaw_to(*RUN_B),
             path=walk_path(*RUN_B), path_linear=True,
             outfit={"hat": "cap", "coat": [0.13, 0.12, 0.1], "dark": 0.6}),
    ],
    cam=cam([-2.5, 3.5, 1.6], [0.0, 18.0, 2.2], [[0, 29], [6, 30]], pos_end=[-2.3, 3.9, 1.6], target_end=[0.6, 18.0, 2.1],
            shake=0.006, rshake=0.012, seed=15),
    audio={"bed": "evh19_bed_bog", "bed_db": -8, "cues": [["evh19_engine_die", 0, -8], ["evh19_shouts_bog", 38, -6, "start", 0.04]]},
    film={"date": "JUN 1919", "music": "newsreel", "violence": 0.0, "event_date": "1919-06-15"},
    light_scale=1.0, ambient_scale=0.9,
)

# ---------------------------------------------------------------------------------- 28 JUN 1919: the Treaty of Versailles
# Signed in the Hall of Mirrors. Looking down the gallery: a long baize table across the foreground with the treaty, the
# inkstand and loose papers on it; the signer leaning over it at the centre of the frame, pen moving; officials at his
# elbows (one leaning in to watch, one with his hands behind his back), delegates in frock coats standing about behind,
# some turned to talk; down the hall the chandeliers in a line, gilt-framed mirrors on the left, the tall windows on the
# right, the painted vault overhead, and the packed crowd along the walls. A slow push-in.
TY = 4.15                                  # the table runs across the hall at y = TY
PAPER = [-0.1, 4.52]
SIGN = [[1, [PAPER[0] - 0.05, PAPER[1] + 0.02, 0.84], 0.0], [18, [PAPER[0] - 0.05, PAPER[1] + 0.02, 0.83], 1.0]]
for _i, _f in enumerate(range(30, 150, 5)):
    SIGN.append([_f, [PAPER[0] + 0.07 - 0.012 * _i, PAPER[1] - 0.02 + 0.02 * (_i % 2), 0.812 + 0.008 * (_i % 3 == 0)], 1.0])
SIGN.append([160, [PAPER[0] + 0.25, PAPER[1] + 0.12, 0.9], 0.8])
SIGN.append([180, [PAPER[0] + 0.25, PAPER[1] + 0.12, 0.9], 0.8])
BLACK = [0.026, 0.024, 0.022]
STRIPE = [0.2, 0.195, 0.185]               # grey morning trousers under the black coats
WHITE = [0.92, 0.9, 0.86]


def frock(**kw):
    """A frock coat (black body and sleeves to the wrist, skirts to the knee), grey trousers, wing collar and shirt front."""
    o = {"paint": {"torso": BLACK, "arms": BLACK, "legs": kw.pop("legs", STRIPE)}, "collar": WHITE, "frock": [0.022, 0.02, 0.018],
         "dark": 0.55}
    if kw.pop("bald", False):
        o["paint"]["bald"] = 1
    o.update(kw)
    return o


def hands_behind(yaw, f0=1):
    """behind_back with the offsets turned to the person's yaw (offsets are in world axes)."""
    import math
    a = math.radians(yaw)
    fx, fy = math.sin(a), -math.cos(a)          # facing
    rx, ry = fy, -fx                            # their right
    out = []
    for bone, side in (("RightForeArm", 1), ("LeftForeArm", -1)):
        off = [round(-fx * 0.17 + rx * 0.06 * side, 3), round(-fy * 0.17 + ry * 0.06 * side, 3), 0.02]
        out.append({"bone": bone, "keys": [[1, {"bone": "Hips", "off": off}, 0.0 if f0 > 1 else 1.0],
                                           [max(2, f0), {"bone": "Hips", "off": off}, 1.0]]})
    return out


BENT = [{"clip": "retarget_clip", "src": "office_vomiting.glb", "from": 52, "to": 54, "speed": 0.012}]
FILMS["hi_versailles"] = dict(
    OFFICE, label="VERSAILLES", frames=180,
    set="h19_hall",
    set_opts={
        "seed": 28, "y0": -6.0, "y1": 60.0, "win_light": 480.0, "win_e": 2.6, "ambient": 0.32, "world": [0.5, 0.47, 0.42],
        "chand_light": 70.0, "chandeliers": [7.5, 14.5, 21.5, 28.5, 35.5, 42.5, 49.5], "chand_z": 5.3, "chand_s": 0.95,
        "floor_tex": "h19_planks.png", "floor_tile": 1.5, "floor_rough": 0.16, "floor_c": [0.85, 0.8, 0.75],
        "mirror_frame": 0.11, "mirror_dim": 0.36,
        "fill": [0.4, -0.8, 3.0, 420.0, 3.5], "fill_tilt": 76,
        "table": {"axis": "x", "x": 0.0, "y": TY, "len": 4.6, "w": 1.1, "c": [0.07, 0.17, 0.08],
                  "papers": [[PAPER[0], PAPER[1], 0.42, 0.3, 180, "treaty"], [-1.45, 4.05, 0.3, 0.22, 12], [1.15, 4.0, 0.3, 0.22, -15],
                             [1.65, 4.35, 0.24, 0.32, 6], [-0.95, 3.95, 0.22, 0.3, -9], [0.75, 3.9, 0.3, 0.2, 4], [-1.9, 4.4, 0.26, 0.34, 20]],
                  "blotter": [PAPER[0], PAPER[1] + 0.01], "inkstand": [0.45, 4.5],
                  "chairs": [[0.0, 5.4, 0]]},
        "clones": [
            # idle delegates about the table, varied in height, some turned to each other
            {"of": "extra2", "at": [[-2.35, 6.7, 35, 9, 0.96], [2.55, 6.5, -35, 4, 1.04], [0.55, 7.5, 5, 15, 1.0], [-0.75, 8.1, -15, 21, 1.05],
                                    [2.95, 8.4, -60, 7, 0.95], [-3.05, 8.7, 50, 12, 1.02], [1.45, 9.3, 10, 18, 0.97]],
             "tints": [[1, 1, 1], [0.85, 0.85, 0.85], [1.2, 1.15, 1.1]]},
            # hands behind their backs
            {"of": "extra3", "at": [[-2.05, 5.8, 25, 0, 0.95], [1.5, 6.95, 0, 0, 1.03], [-1.0, 9.4, 0, 0, 0.98]]},
            # an officer in uniform
            {"of": "extra4", "at": [[-2.75, 7.6, 40, 6]]},
            # a pair talking: the second faces the first
            {"of": "extra5", "at": [[2.2, 5.5, 180, 11, 0.96]]},
        ],
        "crowd_rows": [
            {"from": [3.7, 10.5], "to": [3.7, 42.0], "n": 22, "rows": 3, "gap": 0.6, "yaw": -90, "seed": 4, "women": 0.0, "jitter": 0.3,
             "yaw_jit": 30, "hats": [None], "coats": [[0.03, 0.028, 0.026], [0.05, 0.045, 0.04], [0.08, 0.075, 0.07]]},
            {"from": [-4.2, 10.0], "to": [-4.2, 42.0], "n": 22, "rows": 2, "gap": -0.5, "yaw": 90, "seed": 6, "women": 0.0, "jitter": 0.25,
             "yaw_jit": 30, "hats": [None], "coats": [[0.03, 0.028, 0.026], [0.05, 0.045, 0.04]]},
            {"from": [-2.6, 14.5], "to": [2.0, 15.5], "n": 7, "rows": 2, "gap": 0.8, "yaw": 180, "seed": 8, "women": 0.0, "jitter": 0.45,
             "yaw_jit": 60, "hats": [None], "coats": [[0.03, 0.028, 0.026], [0.05, 0.045, 0.04], [0.09, 0.085, 0.08]]},
        ],
    },
    # the man signing: leaning over the table at the centre of the frame, pen moving over the paper
    clips=BENT, pos=[-0.05, 4.74, 0.0], yaw=0,
    outfit=frock(moustache=[0.05, 0.045, 0.04], hold={"kind": "pen", "off": [0.0, -0.02, -0.02], "rot": [0, 60, 0], "at": 40}),
    reach=[{"bone": "RightForeArm", "keys": SIGN},
           {"bone": "LeftForeArm", "keys": [[1, [0.3, 4.55, 0.8], 0.0], [14, [0.3, 4.55, 0.8], 1.0], [180, [0.3, 4.55, 0.8], 1.0]]}],
    extras=[
        # 0: an official at his left elbow, leaning in to watch the pen, hands behind his back
        dict(OFFICE, clips=BENT, pos=[0.75, 5.2, 0.0], yaw=yaw_to([0.75, 5.2], [-0.1, 4.5]),
             outfit=frock(moustache=[0.6, 0.58, 0.55]), reach=hands_behind(yaw_to([0.75, 5.2], [-0.1, 4.5]))),
        # 1: another at his right, upright, bald, hands behind his back, a sash
        dict(OFFICE, clips=stand("office"), pos=[-0.85, 5.4, 0.0], yaw=yaw_to([-0.85, 5.4], [-0.1, 4.5]),
             outfit=frock(bald=True, sash=[0.25, 0.38, 0.72], sash_w=0.12), reach=hands_behind(yaw_to([-0.85, 5.4], [-0.1, 4.5]))),
        # 2: delegates standing about, shifting their weight (cloned)
        dict(OFFICE, clips=idle("office", start=0, speed=0.35), pos=[-1.45, 6.45, 0.0], yaw=-10, outfit=frock()),
        # 3: hands behind the back (cloned), moustache
        dict(OFFICE, clips=stand("office"), pos=[0.95, 6.55, 0.0], yaw=-20, outfit=frock(moustache=[0.04, 0.035, 0.03]),
             reach=hands_behind(-20)),
        # 4: an officer in uniform
        dict(SOLDIER, clips=stand("soldier"), pos=[1.95, 7.8, 0.0], yaw=-30, outfit={"dark": 0.55}),
        # 5: one of a pair talking (the clone faces him), a sash
        dict(OFFICE, clips=idle("office", start=60, speed=0.3), pos=[1.45, 5.6, 0.0], yaw=80, outfit=frock(sash=[0.6, 0.12, 0.1], sash_w=0.12, bald=True)),
    ],
    cam=cam([0.3, 2.45, 1.3], [-0.3, 14.0, 1.75], [[0, 30], [6, 31]], pos_end=[0.22, 2.9, 1.3], target_end=[-0.18, 14.0, 1.68],
            shake=0.003, rshake=0.006, seed=28),
    audio={"bed": "evh19_hall_murmur", "bed_db": -7, "cues": [["evh19_pen_sign", 34, -5], ["evh19_guns_salute", 128, -9]]},
    film={"date": "JUN 1919", "music": "newsreel", "violence": 0.0, "event_date": "1919-06-28"},
    light_scale=1.0, ambient_scale=0.9,
)


# ------------------------------------------------------------------------------------------------ 19 JUL 1919: Peace Day
# The victory parade in London: a column of troops marching up Whitehall past the new (temporary) Cenotaph, flags and
# bunting on the stone fronts, crowds cheering on both pavements, hats waved and thrown.
COLS = [-2.9, -2.05, -1.2, -0.35]
RANKS = [i * 1.35 for i in range(13)]
column = [[x, 12.0 + dy, 0, 0] for dy in RANKS for x in COLS if not (dy == 0 and x == COLS[0])]
column.append([-1.62, 10.4, 0, 0])                # the officer out in front
FILMS["hi_peace_day"] = dict(
    SOLDIER, label="PEACE DAY", frames=165,
    set="h19_street",
    set_opts={
        "style": "london", "seed": 7, "y0": -14.0, "y1": 72.0, "road": 4.0, "pavement": 3.0,
        "sun": 4.0, "sun_rot": [50, 0, -40], "fill": 850.0, "ambient": 0.8, "sky_e": 1.2, "road_c": [1.25, 1.22, 1.15],
        "cenotaph": [1.2, 40.0, 1.0],
        "window_flags": [[-1, 4.5, 9.0, "h19_union_flag.png"], [-1, 13.5, 9.0, "h19_union_flag.png"], [-1, 27.0, 9.0, "h19_union_flag.png"],
                         [1, 6.5, 9.5, "h19_union_flag.png"], [1, 15.5, 9.5, "h19_union_flag.png"], [1, 33.0, 9.5, "h19_union_flag.png"]],
        "bunting": [[[-7.0, 9.0, 10.5], [7.0, 9.0, 10.5], 1.1], [[-7.0, 21.0, 11.0], [7.0, 21.0, 11.0], 1.2],
                    [[-7.0, 36.0, 10.5], [7.0, 36.0, 10.5], 1.1]],
        "banners": [["h19_banner_peace.png", 28.0, 8.4, 8.6, 1.3]],
        "lamps": [24.0, 44.0],
        "clones": [
            {"of": "patient", "at": column},
            {"of": "extra2", "at": [[4.6, 3.6, 0, 0], [4.5, 5.8, 8, 7], [4.65, 8.1, -6, 13], [4.55, 10.4, 4, 4], [5.3, 4.8, 0, 19],
                                    [5.4, 9.2, 0, 10], [4.6, 12.6, 0, 22], [5.35, 13.6, 0, 3], [5.3, 2.2, 0, 15]],
             "tints": [[1, 1, 1], [0.8, 0.8, 0.8], [1.25, 1.2, 1.1], [0.9, 0.9, 0.95]]},
            {"of": "extra3", "at": [[4.55, 6.9, 0, 6], [5.3, 7.0, 5, 15], [4.6, 11.5, -5, 11], [5.35, 11.9, 0, 2]],
             "tints": [[1, 1, 1], [0.75, 0.75, 0.75]]},
            {"of": "extra4", "at": [[-4.5, 4.9, 0, 9], [-4.55, 7.0, 6, 17], [-5.3, 6.0, 0, 3], [-4.5, 9.2, -8, 12], [-5.3, 8.4, 0, 21],
                                    [-4.55, 11.3, 0, 5], [-5.3, 11.9, 0, 14]],
             "tints": [[0.5, 0.5, 0.5], [0.35, 0.35, 0.35], [0.6, 0.58, 0.55]]},
        ],
        "crowd_rows": [
            {"from": [-4.5, 12.6], "to": [-4.5, 44.0], "n": 30, "rows": 3, "gap": 0.55, "yaw": 90, "wave": 0.7, "seed": 3, "women": 0.3, "z": 0.14,
             "toss": [30, 120], "toss_p": 0.06},
            {"from": [4.5, 14.5], "to": [4.5, 46.0], "n": 30, "rows": 3, "gap": -0.55, "yaw": -90, "wave": 0.75, "seed": 5, "women": 0.3, "z": 0.14,
             "toss": [30, 120], "toss_p": 0.06},
        ],
        "hats_fly": [[44, [4.8, 8.5, 2.0], [-0.5, -0.3, 3.4], "bowler"], [78, [-4.8, 9.5, 2.0], [0.6, 0.2, 3.6], "boater"],
                     [102, [4.9, 5.2, 2.0], [-0.4, 0.1, 3.0], "cap"], [126, [-4.9, 13.0, 2.0], [0.5, -0.2, 3.8], "bowler"]],
    },
    clips=walk("soldier", 0.85, 9), pos=[COLS[0], 12.0, 0.0], yaw=0,
    path=[[1, [0, 0, 0]], [165, [0, -7.65, 0]]], path_linear=True,
    outfit={"rifle": 1},
    reach=[{"bone": "LeftForeArm", "keys": [[1, {"bone": "Spine02", "off": [0.15, -0.2, -0.1]}, 1.0],
                                            [165, {"bone": "Spine02", "off": [0.15, -0.2, -0.1]}, 1.0]]}],
    extras=[
        # 0: front-left, back to us, waving his bowler at the column
        dict(OFFICE, clips=stand("office"), pos=[-4.55, 1.4, 0.14], yaw=60,
             outfit={"coat": COAT, "hold": {"kind": "hat", "hat": "bowler", "off": [0.0, 0.0, 0.1], "at": 60}},
             reach=[wave_arm("RightForeArm", side=1, fwd=fwd_of(60), f0=22, period=14, hi=0.72)]),
        # 1: a woman beside him, wide hat, waving
        dict(HOME, clips=stand("home"), pos=[-4.75, -0.4, 0.14], yaw=70,
             outfit={"hat": "wide", "skirt": [0.12, 0.11, 0.1], "coat": [0.5, 0.48, 0.44]},
             reach=[wave_arm("LeftForeArm", side=-1, fwd=fwd_of(70), f0=30, period=18, hi=0.66)]),
        # 2: across the street, bowler on, both arms up (cloned along the far kerb)
        dict(OFFICE, clips=stand("office"), pos=[4.5, 1.2, 0.14], yaw=-90,
             outfit={"coat": COAT, "hold": {"kind": "hat", "hat": "bowler", "off": [0.0, 0.0, 0.1], "at": 20}},
             reach=[wave_arm("RightForeArm", side=1, fwd=(-1, 0), f0=12, period=15)]),
        # 3: across the street, a woman cheering (cloned)
        dict(HOME, clips=stand("home"), pos=[5.3, 1.6, 0.14], yaw=-90,
             outfit={"hat": "wide_pale", "skirt": PALE},
             reach=[wave_arm("RightForeArm", side=1, fwd=(-1, 0), f0=16, period=19, hi=0.7)]),
        # 4: left kerb further up, a man in a cloth cap and shirt sleeves (cloned)
        dict(OFFICE, clips=stand("office"), pos=[-4.5, 2.9, 0.14], yaw=90,
             outfit={"hat": "cap", "coat": [0.42, 0.4, 0.37]},
             reach=[wave_arm("LeftForeArm", side=-1, fwd=(1, 0), f0=14, period=16, hi=0.72)]),
    ],
    cam=cam([-3.7, -3.4, 2.1], [-1.7, 12.0, 1.6], [[0, 30], [5.5, 34]], target_end=[-1.6, 8.0, 1.4], shake=0.004, rshake=0.01, seed=19),
    audio={"bed": "evh19_parade_band", "bed_db": -6, "cues": [["evh19_parade_cheer", 0, -5], ["evh19_parade_cheer", 92, -7, "start", 0.04]]},
    film={"date": "JUL 1919", "music": "newsreel", "violence": 0.1, "event_date": "1919-07-19"},
    light_scale=1.0, ambient_scale=0.8,
)


# ------------------------------------------------------------------------------------- 17 JAN 1920: Prohibition begins
# Outside a saloon on a snowy American street, government agents stave in the barrels: one swings an axe into a barrel
# head, another tips a barrel over the gutter and the liquor gushes down the drain; a policeman and a crowd look on.
def _roty(p, piv, deg):
    import math
    a = math.radians(deg)
    x, y, z = p
    return [round(piv[0] + x * math.cos(a) + z * math.sin(a), 3), round(piv[1] + y, 3), round(piv[2] - x * math.sin(a) + z * math.cos(a), 3)]


TIP_PIV = [4.38, 5.6, 0.0]                        # the barrel tipped about its bottom rim, on the road at the kerb's foot
TIP_KEYS = [[1, -54.0], [70, -60.0], [180, -64.0]]
DRAIN = [3.3, 5.6, 0.0]
def _tip_pts(deg):
    lip = _roty((0.01, 0.0, 0.9), TIP_PIV, deg)        # the low side of the open top
    return {"side_top": _roty((0.25, 0.24, 0.88), TIP_PIV, deg), "back_low": _roty((0.48, 0.2, 0.2), TIP_PIV, deg), "lip": lip}
_t0, _t1, _t2 = (_tip_pts(k[1]) for k in TIP_KEYS)
AXE_BARREL = [5.05, 9.45, 0.14]
AXE_MAN = [5.25, 10.2, 0.14]
AXE_YAW = -25
HITS = [32, 70, 108]
def _axe_keys(hand):
    """Wind up over the right shoulder, swing down into the barrel head, three times."""
    import math
    a = math.radians(AXE_YAW)
    fx, fy = math.sin(a), -math.cos(a)
    rx, ry = fy, -fx                              # his right
    if hand == "R":
        up = {"bone": "Spine02", "off": [round(rx * 0.18 - fx * 0.1, 3), round(ry * 0.18 - fy * 0.1, 3), 0.55]}
        hit = [round(AXE_MAN[0] + fx * 0.45 + rx * 0.05, 3), round(AXE_MAN[1] + fy * 0.45 + ry * 0.05, 3), 0.98]
    else:
        up = {"bone": "Spine02", "off": [round(rx * 0.06 - fx * 0.1, 3), round(ry * 0.06 - fy * 0.1, 3), 0.45]}
        hit = [round(AXE_MAN[0] + fx * 0.42 - rx * 0.06, 3), round(AXE_MAN[1] + fy * 0.42 - ry * 0.06, 3), 0.9]
    k = [[1, up, 0.0], [12, up, 1.0]]
    for h in HITS:
        k += [[h - 12, up, 1.0], [h - 4, up, 1.0], [h, hit, 1.0], [h + 8, hit, 1.0]]
    k += [[HITS[-1] + 24, up, 0.7], [180, {"bone": "Spine02", "off": [-0.2, -0.15, 0.0]}, 0.6]]
    return k
FILMS["hi_prohibition"] = dict(
    OFFICE, label="PROHIBITION", frames=180,
    set="h19_street",
    set_opts={
        "style": "us", "seed": 20, "y0": -14.0, "y1": 70.0, "road": 4.5, "pavement": 3.0, "snow": True,
        "snow_gaps": [[1, 2.5, 10.0]],
        "sun": 1.6, "sun_rot": [62, 0, 30], "sun_soft": 20.0, "fill": 950.0, "ambient": 0.85, "sky_e": 1.1, "world": [0.6, 0.61, 0.63],
        "lamps": [14.0, 30.0],
        "signs": [["h19_sign_saloon.png", 1, 8.0, 3.35, 3.4, 0.6], ["h19_sign_wines.png", 1, 8.0, 2.8, 3.6, 0.32],
                  ["h19_sign_bank.png", -1, 7.0, 4.2, 3.8, 0.55]],
        "drain": DRAIN,
        "barrels": [[6.3, 6.4, 0.14], [6.95, 6.6, 0.14], [6.6, 7.25, 0.14], [6.4, 5.65, 0.14], [6.65, 6.85, 1.04], [7.05, 5.9, 0.14],
                    [6.0, 4.4, 0.45, 90, 0, 20]],
        "smash": {"at": AXE_BARREL, "hits": HITS, "r": 0.03,
                  "run": [[4.8, 9.4, 0.98], [4.68, 9.35, 0.6], [4.62, 9.3, 0.16], [4.45, 9.28, 0.02]]},
        "tip": {"at": [TIP_PIV[0] + 0.25, 5.6, 0.0], "pivot": TIP_PIV, "keys": TIP_KEYS, "axis": "Y", "f0": 1,
                "gush": {"lip": _t1["lip"], "to": [DRAIN[0] + 0.02, 5.6, 0.02], "r0": 0.055, "r1": 0.024}},
        "pools": [[4.85, 9.2, 0.145, 0.12, 0.5, HITS[0] + 4, HITS[0] + 70], [4.25, 7.5, 0.0, 0.3, 2.0, HITS[0] + 10, 170, 0.14],
                  [DRAIN[0], 5.6, 0.0, 0.35, 0.8, 1, 90]],
        "clones": [
            {"of": "extra2", "at": [[6.25, 10.75, -30, 7, 1.04], [7.3, 11.55, 35, 13, 0.95], [6.55, 8.0, -15, 3, 1.02], [5.95, 12.75, 25, 17, 0.97]],
             "tints": [[0.8, 0.8, 0.8], [1.15, 1.1, 1.05]]},
        ],
        "crowd_rows": [
            {"from": [6.0, 13.0], "to": [6.5, 22.0], "n": 8, "rows": 3, "gap": 0.6, "yaw": -110, "seed": 11, "women": 0.1, "z": 0.14,
             "jitter": 0.4, "yaw_jit": 40, "skip": 0.25, "h": [1.55, 1.86], "wave": 0.15, "hats": ["bowler", "homburg", "cap", "cap"]},
            {"from": [-5.0, 0.0], "to": [-5.4, 16.0], "n": 12, "rows": 2, "gap": -0.7, "yaw": 95, "seed": 12, "women": 0.15, "z": 0.14,
             "jitter": 0.4, "yaw_jit": 40, "skip": 0.2, "h": [1.55, 1.86], "hats": ["bowler", "homburg", "cap"]},
        ],
    },
    # agent 1: the axe
    clips=stand("office"), pos=AXE_MAN, yaw=AXE_YAW,
    outfit={"coat": COAT, "dark": 0.5, "hat": "homburg", "hold": {"kind": "axe", "at": 24, "off": [0.0, 0.0, 0.02]}},
    reach=[{"bone": "RightForeArm", "keys": _axe_keys("R")}, {"bone": "LeftForeArm", "keys": _axe_keys("L")}],
    extras=[
        # 0: agent 2 tipping a barrel over the drain
        dict(OFFICE, clips=[{"clip": "retarget_clip", "src": "office_vomiting.glb", "from": 50, "to": 52, "speed": 0.012}],
             pos=[4.1, 6.45, 0.0], yaw=0, outfit={"coat": COAT2, "dark": 0.5, "hat": "bowler"},
             reach=[{"bone": "RightForeArm", "keys": [[1, _t0["side_top"], 1.0], [70, _t1["side_top"], 1.0], [180, _t2["side_top"], 1.0]]},
                    {"bone": "LeftForeArm", "keys": [[1, _t0["back_low"], 1.0], [70, _t1["back_low"], 1.0], [180, _t2["back_low"], 1.0]]}]),
        # 1: a policeman watching
        dict(OFFICE, clips=stand("office"), pos=[5.75, 7.75, 0.14], yaw=-55, outfit={"coat": [0.03, 0.03, 0.04], "dark": 0.4, "hat": "peaked"}),
        # 2: onlookers by the saloon door, hands on hips (cloned)
        dict(OFFICE, clips=idle("office", start=10, speed=0.4), pos=[6.9, 9.4, 0.14], yaw=-105,
             outfit={"coat": [0.12, 0.11, 0.1], "dark": 0.6, "hat": "cap"}),
    ],
    cam=cam([0.2, 2.8, 1.5], [4.9, 7.8, 0.95], [[0, 30], [1.0, 31], [1.3, 40], [6, 43]], target_end=[4.75, 7.6, 0.95], shake=0.005, rshake=0.01,
            seed=20),
    audio={"bed": "evh19_bed_street", "bed_db": -8,
           "cues": [["evh19_liquor_drain", 0, -7], ["evh19_axe_barrel", HITS[0], -3, "peak"], ["evh19_axe_barrel", HITS[1], -4, "peak", 0.03],
                    ["evh19_stave_crack", HITS[2], -5, "peak"], ["evh19_axe_barrel", HITS[2], -6, "peak", 0.03],
                    ["evh19_liquor_drain", 96, -7], ["evh19_klaxon", 148, -12]]},
    film={"date": "JAN 1920", "music": "newsreel", "violence": 0.1, "event_date": "1920-01-17"},
    light_scale=1.0, ambient_scale=0.9,
)


# ------------------------------------------------------------------------- 26 AUG 1920: votes for women (19th Amendment)
# A suffrage parade up an American main street the week the vote is won: women in white with sashes and summer hats,
# marching in step behind a banner on two poles, placards held up in the ranks, flags out, the pavements cheering.
STRIDE = 0.054                                     # metres per clip frame of the home walk cycle (measured)
MARCH = 0.8
MARCH_D = round(STRIDE * MARCH * 179, 2)
MPATH = [[1, [0, 0, 0]], [180, [0, -MARCH_D, 0]]]
FRONT_Y = 7.0
MCOLS = [-2.7, -1.85, -1.0, -0.15]
SASH = [0.5, 0.4, 0.14]                            # gold
SASH2 = [0.24, 0.1, 0.28]                          # purple
ranks = []
for _r in range(7):
    for _c, _x in enumerate(MCOLS):
        if _r == 0 and _c == 0:
            continue
        if (_r, _c) in ((1, 2), (3, 0), (4, 3), (6, 1)):
            continue                               # placard carriers stand here (extra2 clones)
        ranks.append([_x + (0.05 if _r % 2 else -0.05), FRONT_Y + 2.0 + _r * 1.3, 0, 0])
PLACARDS = [[MCOLS[2], FRONT_Y + 3.3, 0, 0], [MCOLS[0], FRONT_Y + 5.9, 0, 0], [MCOLS[3], FRONT_Y + 7.2, 0, 0], [MCOLS[1], FRONT_Y + 9.8, 0, 0]]
FILMS["hi_suffrage"] = dict(
    HOME, label="THE VOTE", frames=180,
    set="h19_street",
    set_opts={
        "style": "us", "seed": 26, "y0": -14.0, "y1": 70.0, "road": 4.0, "pavement": 3.0,
        "sun": 4.2, "sun_rot": [48, 0, 40], "sun_soft": 3.0, "fill": 800.0, "ambient": 0.8, "sky_e": 1.3, "road_c": [0.95, 0.94, 0.9],
        "lamps": [16.0, 34.0],
        "window_flags": [[-1, 3.0, 5.5, "h19_us_flag48.png"], [-1, 12.0, 8.0, "h19_us_flag48.png"], [-1, 21.0, 5.5, "h19_us_flag48.png"],
                         [1, 8.0, 5.5, "h19_us_flag48.png"], [1, 15.0, 5.5, "h19_us_flag48.png"], [1, 26.0, 8.0, "h19_us_flag48.png"]],
        "bunting": [[[-7.0, 11.0, 8.0], [7.0, 11.0, 8.0], 1.0], [[-7.0, 24.0, 8.5], [7.0, 24.0, 8.5], 1.1]],
        "signs": [["h19_sign_bank.png", -1, 6.0, 4.2, 3.8, 0.55]],
        "carried": [{"of": "patient", "tex": "h19_banner_votes.png", "a": [-2.38, FRONT_Y - 0.12], "b": [0.08, FRONT_Y - 0.12],
                     "z0": 0.95, "z1": 2.7, "h": 0.75}],
        "clones": [
            {"of": "extra1", "at": ranks,
             "tints": [[1, 1, 1], [0.9, 0.9, 0.88], [1.08, 1.06, 1.02], [0.82, 0.8, 0.78]]},
            {"of": "extra2", "at": PLACARDS[1:], "tints": [[0.95, 0.95, 0.95]]},
        ],
        "crowd_rows": [
            {"from": [-4.5, 2.0], "to": [-4.5, 40.0], "n": 30, "rows": 2, "gap": -0.55, "yaw": 90, "wave": 0.45, "seed": 21, "women": 0.4, "z": 0.14,
             "hats": ["boater", "boater", "cap", "bowler", "boater"], "hats_w": ["wide", "wide_pale", "cloche"]},
            {"from": [4.5, 6.0], "to": [4.5, 42.0], "n": 28, "rows": 2, "gap": 0.55, "yaw": -90, "wave": 0.45, "seed": 22, "women": 0.4, "z": 0.14,
             "hats": ["boater", "boater", "cap", "bowler", "boater"], "hats_w": ["wide", "wide_pale", "cloche"]},
        ],
    },
    # front left: one of the two women carrying the banner (left hand on her pole)
    clips=walk("home", MARCH, 7), pos=[-2.6, FRONT_Y, 0.0], yaw=0, path=MPATH, path_linear=True,
    outfit={"skirt": PALE, "coat": [0.7, 0.68, 0.62], "hat": "wide", "sash": SASH},
    reach=[{"bone": "LeftForeArm", "keys": [[1, {"bone": "Spine02", "off": [0.2, -0.16, 0.08]}, 1.0], [180, {"bone": "Spine02", "off": [0.2, -0.16, 0.08]}, 1.0]]}],
    extras=[
        # 0: front right, the other banner pole (right hand)
        dict(HOME, clips=walk("home", MARCH, 7, start=3.2), pos=[0.3, FRONT_Y, 0.0], yaw=0, path=MPATH, path_linear=True,
             outfit={"skirt": PALE, "coat": [0.7, 0.68, 0.62], "hat": "wide_pale", "sash": SASH2},
             reach=[{"bone": "RightForeArm", "keys": [[1, {"bone": "Spine02", "off": [-0.2, -0.16, 0.08]}, 1.0], [180, {"bone": "Spine02", "off": [-0.2, -0.16, 0.08]}, 1.0]]}]),
        # 1: the ranks behind (cloned)
        dict(HOME, clips=walk("home", MARCH, 7), pos=[MCOLS[0], FRONT_Y + 2.0, 0.0], yaw=0, path=MPATH, path_linear=True,
             outfit={"skirt": PALE, "coat": [0.72, 0.7, 0.64], "hat": "cloche", "sash": SASH}),
        # 2: a woman holding up a placard (cloned)
        dict(HOME, clips=walk("home", MARCH, 7), pos=PLACARDS[0][:2] + [0.0], yaw=0, path=MPATH, path_linear=True,
             outfit={"skirt": PALE, "coat": [0.68, 0.66, 0.6], "hat": "wide_pale", "sash": SASH2,
                     "hold": {"kind": "placard", "tex": "h19_placard_won.png", "len": 1.4, "w": 0.62, "h": 0.5, "at": 30}},
             reach=[{"bone": "RightForeArm", "keys": [[1, {"bone": "Spine02", "off": [-0.12, -0.22, 0.3]}, 1.0], [180, {"bone": "Spine02", "off": [-0.12, -0.22, 0.3]}, 1.0]]}]),
        # 3: a man on the near pavement waving his boater
        dict(OFFICE, clips=stand("office"), pos=[4.55, 0.6, 0.14], yaw=-75,
             outfit={"coat": [0.2, 0.19, 0.17], "dark": 0.6, "hold": {"kind": "hat", "hat": "boater", "off": [0.0, 0.0, 0.1], "at": 40}},
             reach=[wave_arm("RightForeArm", side=1, fwd=fwd_of(-75), f0=26, period=15, f1=180, hi=0.72, ramp=10)]),
        # 4: a woman beside him clapping / waving
        dict(HOME, clips=stand("home"), pos=[4.75, 2.3, 0.14], yaw=-95, outfit={"skirt": [0.3, 0.28, 0.26], "hat": "wide"},
             reach=[wave_arm("LeftForeArm", side=-1, fwd=fwd_of(-95), f0=40, period=19, f1=180, hi=0.6, ramp=12)]),
    ],
    cam=cam([4.2, -5.2, 2.0], [-0.4, 10.5, 1.3], [[0, 28], [6, 32]], target_end=[-0.9, 6.5, 1.3], shake=0.004, rshake=0.01, seed=26),
    audio={"bed": "evh19_suffrage_march", "bed_db": -6, "cues": [["evh19_parade_cheer", 50, -11, "start", 0.04]]},
    film={"date": "AUG 1920", "music": "newsreel", "violence": 0.0, "event_date": "1920-08-26"},
    light_scale=1.0, ambient_scale=0.9,
)


# ------------------------------------------------------------------------------ 2 NOV 1920: election returns by wireless
# The first scheduled broadcast: a family in their parlour at night round a home-built wireless set with a horn
# loudspeaker, the father bent over it tuning, grandfather in headphones, mother in the armchair by the fire, lamplight.
TABLE = [-0.6, 3.05]
KNOB_R = [TABLE[0] + 0.16, TABLE[1] + 0.05 - 0.19, 0.765 + 0.1]
KNOB_L = [TABLE[0] - 0.16, TABLE[1] + 0.05 - 0.19, 0.765 + 0.1]
def _tune(knob, f0=6, f1=176, step=7):
    """A hand on a dial, turning it to and fro a little."""
    k = [[1, [knob[0], knob[1] - 0.03, knob[2]], 0.0], [f0, [knob[0], knob[1] - 0.03, knob[2]], 1.0]]
    i = 0
    for f in range(f0 + step, f1, step):
        k.append([f, [knob[0] + (0.012 if i % 2 else -0.012), knob[1] - 0.035, knob[2] + (0.01 if i % 2 else -0.004)], 1.0])
        i += 1
    k.append([180, [knob[0], knob[1] - 0.035, knob[2]], 1.0])
    return k
FILMS["hi_wireless"] = dict(
    OFFICE, label="WIRELESS", frames=180,
    set="h19_parlour",
    set_opts={
        "seed": 20, "table": TABLE, "chairs": [[0.8, 3.85, -66]], "lamp_e": 110.0, "fire_light": 70.0, "fill": 35.0,
        "ambient": 0.3,
    },
    # father, bent over the set, tuning it
    clips=[{"clip": "retarget_clip", "src": "office_vomiting.glb", "from": 50, "to": 52, "speed": 0.012}],
    pos=[TABLE[0] - 0.05, TABLE[1] - 0.82, 0.0], yaw=180,
    outfit={"coat": [0.14, 0.12, 0.1], "dark": 0.6},
    reach=[{"bone": "RightForeArm", "keys": _tune(KNOB_R)},
           {"bone": "LeftForeArm", "keys": [[1, [TABLE[0] - 0.4, TABLE[1] - 0.33, 0.79], 0.0], [10, [TABLE[0] - 0.4, TABLE[1] - 0.33, 0.79], 1.0],
                                            [180, [TABLE[0] - 0.4, TABLE[1] - 0.33, 0.79], 1.0]]}],
    extras=[
        # 0: grandfather behind the table in headphones, a hand pressed to one earpiece
        dict(OFFICE, clips=stand("office"), pos=[TABLE[0] + 0.25, TABLE[1] + 0.85, 0.0], yaw=0,
             outfit={"coat": [0.1, 0.09, 0.08], "dark": 0.55, "phones": 1}),
        # 1: mother in the armchair, listening
        dict(HOME, clips=[{"clip": "Chair_Sit_Idle_M", "src": "gown_lib0.glb", "from": 0, "to": 200, "speed": 0.5}],
             pos=[0.8, 3.85, 0.0], yaw=-66, outfit={"coat": [0.2, 0.17, 0.15], "dark": 0.7}),
    ],
    cam=cam([1.55, 0.5, 1.45], [-0.5, 3.3, 1.1], [[0, 28], [6, 33]], target_end=[-0.45, 3.2, 1.05], shake=0.002, rshake=0.006, seed=21),
    audio={"bed": "evh19_bed_parlour", "bed_db": -9, "cues": [["evh19_tune_sweep", 6, -8], ["evh19_wireless", 34, -5]]},
    film={"date": "NOV 1920", "music": "newsreel", "tint": "amber", "violence": 0.0, "event_date": "1920-11-02"},
    light_scale=1.0, ambient_scale=1.0,
)


# ---------------------------------------------------------------------------- 26 NOV 1922: the sealed doorway, Luxor
# From the passage, over the excavator's shoulder: the ragged hole broken high in the plastered doorway frames the dark
# room beyond; he pushes a candle through and peers in, and as the flame sways the gold answers - two tall black guardian
# statues with gold headdresses and kilts, holding their staffs, a lion-headed couch between them, a gilded chest in front,
# a chariot wheel, alabaster jars - flashing out of the dark. The camera eases in until the hole fills the frame.
TOMB_D = 5.2
HOLE = [0.3, 1.5, 0.84, 0.66]                     # x, z, width, height of the broken hole in the doorway at y = TOMB_D
CANDLE = [HOLE[0] - 0.1, TOMB_D - 0.3, 1.3]           # centred, low: not in front of either statue
# the candle is already in the hole on the first frame (the film opens on the hole), then goes in and sways
_cs = [[1, [HOLE[0] + 0.05, TOMB_D + 0.06, 1.36], 1.0], [10, [HOLE[0] - 0.04, TOMB_D - 0.18, 1.32], 1.0]]
for _i, _f in enumerate(range(28, 181, 22)):
    _cs.append([_f, [CANDLE[0] + (0.05 if _i % 2 else -0.05), CANDLE[1] - 0.03 * (_i % 3), CANDLE[2] + (0.035 if _i % 3 == 1 else -0.01)], 1.0])
GUARD = [[HOLE[0] + 0.64, 2.75], [HOLE[0] - 0.64, 2.75]]
GOLD = [1.0, 0.76, 0.34]
FILMS["hi_tutankhamun"] = dict(
    OFFICE, label="TUTANKHAMUN", frames=180,
    set="h19_tomb",
    set_opts={"seed": 22, "d": TOMB_D, "back": 1.0, "hole": HOLE, "ambient": 0.02, "world": [0.02, 0.016, 0.012],
              "rock_tex": "h19_tomb_rock.png", "rock_tile": 3.6, "rock_c": [0.72, 0.66, 0.56], "floor_c": [0.5, 0.45, 0.38],
              "seal_tex": "h19_tomb_plaster.png", "seal_tile": 3.2, "seal_c": [0.66, 0.62, 0.54], "door_c": [0.78, 0.73, 0.63],
              "doorway": [HOLE[0], 1.2, 1.9], "gold_rough": 0.26, "gold_metal": 0.72, "core_c": [0.17, 0.14, 0.11],
              "passage_light": 9.0, "passage_at": [HOLE[0] + 0.9, TOMB_D + 2.7, 2.3],
              "plinths": [[g[0], g[1], 0.1] for g in GUARD],
              "couches": [[HOLE[0] + 0.98, 1.55, 180, 1.9]],
              "chests": [[HOLE[0] - 0.05, 2.25, 8, [0.72, 0.44, 0.44], "round"], [HOLE[0] - 1.25, 1.75, -15, [0.8, 0.5, 0.5], "gable"]],
              "wheels": [[HOLE[0] - 1.05, 1.95, 0.46, [78, 0, 40]]],
              "boxes": [[HOLE[0] - 1.45, 2.3], [HOLE[0] + 1.6, 3.2]],
              "vases": [[HOLE[0] - 0.3, 3.1], [HOLE[0] + 0.32, 3.05]]},
    # the excavator, beside the hole, pushing the candle through it and peering in after it
    clips=stand("office"), pos=[HOLE[0] + 0.5, TOMB_D + 0.4, 0.0], yaw=0,
    outfit={"coat": [0.07, 0.065, 0.06], "dark": 0.6, "hat": "homburg", "paint": {"arms": [0.06, 0.055, 0.05], "torso": [0.06, 0.055, 0.05]},
            "hold": {"kind": "candle", "energy": 160.0, "spec": 8.0, "diffuse": 0.35, "flicker": 0.45, "soft": 0.012, "off": [0.0, 0.0, 0.02], "at": 70,
                     "spot": [150, 0.6, [-90, 0, 0]], "glow": 2.5, "flame": 1.9, "wax": [0.3, 0.27, 0.22]}},
    reach=[{"bone": "RightForeArm", "keys": _cs},
           {"bone": "LeftForeArm", "keys": [[1, [HOLE[0] + 0.78, TOMB_D + 0.33, 1.48], 1.0], [20, [HOLE[0] + 0.78, TOMB_D + 0.33, 1.48], 1.0],
                                            [180, [HOLE[0] + 0.76, TOMB_D + 0.33, 1.5], 1.0]]}],
    extras=[
        # the guardian statues: a person turned to black glossy stone, gold nemes, collar and kilt, a gold staff (cloned)
        dict(OFFICE, clips=stand("office"), pos=[GUARD[0][0], GUARD[0][1], 0.1], yaw=180,
             outfit={"statue": [0.006, 0.0055, 0.005], "statue_rough": 0.15, "statue_spec": 0.4, "kilt_gold": [[0.55, 0.38, 0.13], 0.14, 1.0],
                     "hold": {"kind": "pole", "bone": "LeftHand", "gold": True, "len": 2.0, "bottom": 0.1, "r": 0.022, "knob": 0.04, "at": 10}},
             reach=[{"bone": "LeftForeArm", "keys": [[1, [GUARD[0][0] - 0.24, GUARD[0][1] + 0.32, 1.02], 1.0],
                                                     [180, [GUARD[0][0] - 0.24, GUARD[0][1] + 0.32, 1.02], 1.0]]}]),
    ],
    cam=cam([HOLE[0] - 0.18, TOMB_D + 1.75, 1.7], [HOLE[0] + 0.05, 1.8, 1.08], [[0, 28], [6, 29]], pos_end=[HOLE[0] - 0.08, TOMB_D + 1.02, 1.62],
            target_end=[HOLE[0] + 0.02, 1.8, 1.1], shake=0.002, rshake=0.004, seed=22),
    audio={"bed": "evh19_bed_tomb", "bed_db": -7, "cues": [["evh19_stave_crack", 6, -14]]},
    film={"date": "NOV 1922", "music": "newsreel", "tint": "amber", "dark": True, "violence": 0.0, "event_date": "1922-11-26"},
    light_scale=1.0, ambient_scale=1.0,
)
FILMS["hi_tutankhamun"]["set_opts"]["clones"] = [{"of": "extra0", "at": [[GUARD[1][0], GUARD[1][1], 0, 0]]}]


ORDER = ["hi_transatlantic", "hi_versailles", "hi_peace_day", "hi_prohibition", "hi_suffrage", "hi_wireless", "hi_tutankhamun"]


def main():
    out = {k: TOP[k] for k in ("fps", "res", "frames_dir", "lowpoly", "particle_emit", "dust_emit", "tex_sub") if k in TOP}
    out["tapes"] = {tid: FILMS[tid] for tid in ORDER if tid in FILMS}
    path = os.path.join(HERE, "tapes_hist_1919.json")
    json.dump(out, open(path, "w", encoding="utf-8", newline="\n"), indent=1)
    print(f"{path}: {len(out['tapes'])} films")


if __name__ == "__main__":
    main()
