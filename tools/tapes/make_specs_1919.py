"""Write tools/tapes/tapes_1919.json: the 30 symptom films for the 1919 era, one per symptom tape id.

Each film keeps the timing, clips and effects of the matching modern tape (tapes.json) and moves it to the Great War:
the soldier (tools/meshy_patients.py "soldier"), a trench / dugout / aid post / no man's land set
(tape_sets_1919.py), trench sounds, and an old-film pass (film.py) instead of VHS.
Clips the soldier has no Meshy version of are retargeted from the patient rig they were made for ("retarget_from").

Run:  python tools/tapes/make_specs_1919.py
"""

import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_SPEC = json.load(open(os.path.join(HERE, "tapes.json"), encoding="utf-8"))
NATIVE = {"Chair_Sit_Idle_M", "Confused_Scratch", "Cough_While_Sleeping", "dying_backwards", "Electrocuted_Fall",
          "Head_Hold_in_Pain", "Mirror_Viewing", "Prone_Reach_Help", "Sit_and_Doze_Off", "Toss_and_Turn"}

D = 0.05  # duckboard top
TRENCH_DAY = {"time": "day", "rain": True, "rain_n": 1400, "mist": {"h": 0.7, "d": 0.03}, "shells": 2}
GAS = {"h": 1.4, "d": 0.11, "c": [0.86, 0.88, 0.62]}


def cam(pos, target, lens=30, **kw):
    c = {"pos": pos, "target": target, "lens": lens}
    c.update(kw)
    return c


# id -> overrides. "set"/"set_opts", "pos", "yaw", "cam", "audio", "film", optional "frames"/"fx"/"props" tweaks.
FILMS = {
    "sy_nausea": dict(set="trench", set_opts=dict(TRENCH_DAY, shells=1), pos=[0.0, 0.85, D], yaw=0,
                      cam=cam([0.4, -1.15, 1.55], [0.0, 0.9, 1.25], [[0, 30], [5, 36]], shake=0.012, seed=3),
                      audio={"bed": "bed_trench_rain", "cues": [["nausea_m", 18, -2], ["nausea_m", 95, -5, "start", 0.05]]},
                      film={"date": "MAR 1919", "mode": "nausea", "violence": 0.15}),
    "sy_coughing": dict(set="trench", set_opts={"time": "day", "mist": GAS, "shells": 1, "sign": "sign_gas.png", "sign_x": 0.3},
                        pos=[0.1, 0.7, D], yaw=5, fx_floor=D,
                        cam=cam([-0.4, -1.3, 1.55], [0.1, 0.7, 1.3], 30, flinch=0.025, seed=5),
                        audio={"bed": "bed_trench_gas", "cues": [["cough_m1|cough_m2", "events", 0, "peak", 0.06], ["gong", 4, -10]]},
                        film={"date": "APR 1919", "violence": 0.35}),
    "sy_rash": dict(set="dugout", set_opts={"bunk": [0.6, 1.45], "lantern": [0.75, 0.2, 1.7], "lantern_e": 160}, pos=[-0.1, 0.55, 0], yaw=0,
                    cam=cam([-0.45, -1.35, 1.55], [-0.1, 0.55, 1.3], [[0, 26], [2.5, 26], [4.2, 38]], seed=7),
                    audio={"bed": "bed_dugout", "cues": [["scratch", 25, -4], ["scratch", 95, -4, "start", 0.05],
                                                         ["breath_m_nervous", 60, -14, "start", 0.25]]},
                    film={"date": "APR 1919", "violence": 0.1}, props={"dust": {"count": 30, "box": [-1.5, 1.5, -1, 2, 0.2, 2.0]}}),
    "sy_insomnia": dict(set="dugout", set_opts={"bunk": [0.1, 1.45], "lantern_e": 0.0, "candle_e": 45.0, "table": [-1.3, 0.3], "shells": 1,
                                                "day_e": 20.0, "fill": 14.0, "pack": False, "lights": [[0.5, 0.85, 1.25, 28]]},
                        pos=[0.2, 1.4, 0.42], yaw=180, night=False, light_scale=1.1,
                        cam=cam([1.3, 0.45, 1.6], [0.0, 1.6, 0.6], 30, shake=0.006, seed=9),
                        audio={"bed": "bed_dugout_night", "bed_db": -12, "cues": [["toss_m", 5, -3], ["toss_m", 100, -3, "start", 0.04]]},
                        film={"date": "APR 1919", "violence": 0.2, "dark": True}),
    "sy_cysts": dict(set="dugout", set_opts={"table": [-1.2, 0.9], "lantern": [-0.2, 0.3, 1.6], "lantern_e": 150, "day_e": 4,
                                            "lights": [[-0.3, -0.7, 0.85, 16]]}, pos=[-1.1, 0.25, 0.0], yaw=10,
                     cam=cam([0.05, -1.0, 1.45], [-1.1, 0.35, 0.95], 32, seed=11),
                     audio={"bed": "bed_dugout", "cues": [["groan_m", 55, -8], ["breath_m_nervous", 100, -10, "start", 0.2]]},
                     film={"date": "APR 1919", "violence": 0.1}),
    "sy_anaemia": dict(set="trench", set_opts={"time": "dusk", "shells": 1, "mist": {"h": 0.6, "d": 0.03}, "lantern": [0.75, 1.1, 1.3]},
                       pos=[0.62, 1.55, 0.03], yaw=-70, light_scale=0.9,
                       cam=cam([-0.35, -0.2, 1.2], [0.55, 1.5, 0.8], [[0, 32], [6, 40]], shake=0.005, seed=13),
                       audio={"bed": "bed_trench_dusk", "bed_db": -14, "cues": [["doze_m", 10, -4], ["doze_m", 100, -6, "start", 0.04]]},
                       film={"date": "MAY 1919", "violence": 0.05}),
    "sy_vomiting": dict(set="trench", set_opts=dict(TRENCH_DAY), pos=[0.0, 1.0, D], yaw=0, fx_floor=D,
                        cam=cam([0.5, -0.9, 1.5], [0.0, 1.0, 1.0], 30, flinch=0.03, seed=15),
                        audio={"bed": "bed_trench_rain", "cues": [["stomach_m", 4, -6], ["retch_m", "ev0", 0, "peak"], ["cam_knock", "ev0", -10, "start"]]},
                        film={"date": "MAY 1919", "violence": 0.6}),
    "sy_pneumonia": dict(set="aidpost", set_opts={"bed": [0.35, 0.95]}, pos=[0.35, 1.05, 0.6], yaw=0, fx_floor=0.0,
                         cam=cam([-0.55, -0.35, 1.6], [0.35, 1.35, 0.75], 28, seed=17),
                         audio={"bed": "bed_aidpost", "cues": [["cough_bed", "events", -2, "peak", 0.08], ["wheeze_m", 20, -12]]},
                         film={"date": "MAY 1919", "violence": 0.25}),
    "sy_sneezing": dict(set="trench", set_opts=dict(TRENCH_DAY, shells=1), pos=[0.25, 0.9, D], yaw=-20, fx_floor=D,
                        cam=cam([-0.4, -1.2, 1.55], [0.2, 0.9, 1.35], 30, flinch=0.035, seed=19),
                        audio={"bed": "bed_trench_rain", "cues": [["sneeze_m", "ev0", 0, "peak"], ["cam_knock", "ev0", -6, "start"]]},
                        film={"date": "MAY 1919", "violence": 0.45}),
    "sy_sweating": dict(set="trench", set_opts={"time": "day", "sun": 3.0, "sky_light": 360, "mist": False, "shells": 0},
                        pos=[0.1, 0.6, D], yaw=0, fx_floor=D,
                        cam=cam([-0.45, -1.45, 1.55], [0.1, 0.6, 1.25], [[0, 30], [5, 34]], seed=21),
                        audio={"bed": "bed_trench_hot", "cues": [["hot_m", 8, -3], ["hot_m", 85, -5, "start", 0.05]]},
                        film={"date": "JUN 1919", "mode": "heat", "violence": 0.1}, props={"swarm": {"centers": [[0.1, 0.6, 1.5]], "count": 25, "radius": 0.4}}),
    "sy_skin_lesions": dict(set="dugout", set_opts={"lantern": [0.15, 0.75, 1.75], "lantern_e": 170, "mirror": True}, pos=[-0.65, 0.2, 0], yaw=0,
                            cam=cam([0.25, -1.35, 1.5], [-0.65, 0.2, 1.3], [[0, 32], [5.5, 38]], seed=23),
                            audio={"bed": "bed_dugout", "cues": [["breath_m_nervous", 8, -6], ["breath_m_nervous", 95, -7, "start", 0.05], ["groan_m", 140, -10]]},
                            film={"date": "JUN 1919", "violence": 0.1}),
    "sy_paranoia": dict(set="trench", set_opts={"time": "night", "length": 9.5, "flare_at": 30, "flare_y": 2.0, "flare_e": 11000, "moon": 0.7, "lantern": [-0.55, 6.5, 1.4], "lantern_e": 70, "shells": 1},
                        pos=[0.05, 6.8, D], yaw=0,
                        cam=cam([0.4, -0.7, 1.6], [0.0, 5.0, 1.3], [[0, 40], [4.2, 40], [5.4, 58]], follow=0.5, shake=0.008, seed=25),
                        audio={"bed": "bed_trench_night", "bed_db": -12, "cues": [["steps_duck_creep", 0, -2], ["steps_duck_creep", 85, -3, "start", 0.03],
                                                                                  ["flare_pop", 26, -6], ["breath_m_nervous", 120, -4], ["cam_knock", 162, -2]]},
                        film={"date": "JUN 1919", "violence": 0.3, "end_burn": True}),
    "sy_seizures": dict(set="trench", set_opts=dict(TRENCH_DAY, shells=1), pos=[0.0, 2.4, D], yaw=0,
                        cam=cam([0.5, -0.9, 1.55], [0.0, 2.3, 1.1], 30, follow=0.55, follow_lag=0.15, flinch=0.04, seed=27),
                        audio={"bed": "bed_trench_rain", "cues": [["seizure_mud", 18, -2], ["seizure_mud", 70, -2, "start", 0.05], ["fall_mud", "ev0", 0, "peak"],
                                                                  ["cam_knock", "ev0", -6]]},
                        film={"date": "JUL 1919", "violence": 0.9}),
    "sy_hypersens": dict(set="trench", set_opts={"time": "night", "flare_at": 8, "flare_e": 8000, "flare_y": -1.2, "flare_z": 6.0, "moon": 0.7, "shells": 5, "lantern": [-0.6, 0.9, 1.35]},
                         pos=[0.15, 0.7, D], yaw=0,
                         cam=cam([-0.35, -1.45, 1.5], [0.15, 0.7, 1.3], 30, seed=29),
                         audio={"bed": "bed_trench_night", "cues": [["whimper_m", 15, -2], ["shell_whistle", 40, -4], ["whimper_m", 100, -3, "start", 0.05],
                                                                    ["shell_whistle", 120, -6]]},
                         film={"date": "JUL 1919", "mode": "flash", "violence": 0.3}),
    "sy_abscesses": dict(set="aidpost", set_opts={"bed": [0.8, 1.1]}, pos=[-0.5, 0.25, 0], yaw=0,
                         cam=cam([0.4, -1.3, 1.5], [-0.5, 0.25, 1.3], 30, seed=31),
                         audio={"bed": "bed_aidpost", "cues": [["pain_m", 38, 0, "peak"], ["squelch", 38, -4, "peak"], ["groan_m", 80, -6]]},
                         film={"date": "JUL 1919", "violence": 0.45}),
    "sy_haemophilia": dict(set="trench", set_opts={"time": "day", "rain": True, "rain_n": 900, "shells": 1, "mist": {"h": 0.6, "d": 0.03}},
                           pos=[0.05, 0.5, D], yaw=0, fx_floor=D,
                           cam=cam([-0.45, -1.55, 1.6], [0.05, 0.55, 1.2], [[0, 30], [5, 34]], seed=33),
                           audio={"bed": "bed_trench_rain", "cues": [["drip_wood", 20, -8], ["drip_wood", 75, -8, "start", 0.05], ["pain_m", 60, -10, "peak"]]},
                           film={"date": "AUG 1919", "violence": 0.15}),
    "sy_tumours": dict(set="trench", set_opts={"time": "day", "length": 8.5, "shells": 1, "mist": {"h": 0.8, "d": 0.035}, "firestep": False, "iron": False},
                       pos=[0.1, 2.6, D], yaw=0,
                       cam=cam([0.3, -0.7, 1.55], [0.0, 1.6, 1.2], 36, follow=0.5, seed=35),
                       audio={"bed": "bed_trench", "cues": [["steps_duck_shuffle", 0, -4], ["steps_duck_shuffle", 110, -4, "start", 0.04]]},
                       film={"date": "AUG 1919", "violence": 0.1}),
    "sy_fever": dict(set="dugout", set_opts={"bunk": [0.6, 1.45], "lantern": [0.2, 0.5, 1.6], "lantern_e": 140, "shells": 1}, pos=[0.65, 0.85, 0.0], yaw=-20,
                     shiver_add=True,
                     cam=cam([0.0, -0.75, 1.05], [0.62, 0.9, 0.6], [[0, 33], [4.5, 38]], seed=37),
                     audio={"bed": "bed_dugout", "cues": [["shiver_m", 2, -2], ["shiver_m", 80, -2, "start", 0.04]]},
                     film={"date": "SEP 1919", "mode": "heat", "violence": 0.15}),
    "sy_pulm_fibrosis": dict(set="trench", set_opts={"time": "day", "length": 8.0, "mist": dict(GAS, d=0.07), "shells": 1, "firestep": False},
                             pos=[0.0, 5.4, D], yaw=0,
                             cam=cam([-0.35, -1.6, 1.5], [0.0, 3.0, 1.2], [[0, 48], [3.5, 38]], follow=0.6, seed=39),
                             audio={"bed": "bed_trench_gas", "cues": [["steps_duck_shuffle", 0, -8], ["wheeze_m", 85, -1], ["gasp_m", 125, -4]]},
                             film={"date": "SEP 1919", "violence": 0.2}),
    "sy_pulm_oedema": dict(set="aidpost", set_opts={"bed": [0.1, 1.1]}, pos=[0.1, 0.95, 0.6], yaw=0, sit_on_stretcher=True,
                           cam=cam([-0.5, -0.95, 1.4], [0.1, 1.0, 0.95], 30, flinch=0.03, seed=41),
                           audio={"bed": "bed_aidpost", "cues": [["gasp_m", 0, -1], ["gasp_m", 70, -1, "start", 0.05]]},
                           film={"date": "SEP 1919", "violence": 0.5}),
    "sy_diarrhoea": dict(set="trench", set_opts={"time": "day", "length": 8.0, "sign": "sign_latrine.png", "sign_x": 0.0, "shells": 1, "rain": True, "rain_n": 900},
                         pos=[0.05, -0.8, D], yaw=180,
                         cam=cam([0.3, -3.3, 1.55], [0.0, 3.0, 1.2], [[0, 32], [6, 42]], follow=0.7, seed=43),
                         audio={"bed": "bed_trench_rain", "cues": [["steps_duck_hurry", 0, -2], ["stomach_m", 20, -3], ["groan_m", 90, -9]]},
                         film={"date": "OCT 1919", "violence": 0.15}),
    "sy_immune_supp": dict(set="aidpost", set_opts={"bed": [1.05, 1.2], "crate_seat": [-0.21, 0.72], "seat_h": 0.44, "lantern": [-1.1, 1.3, 1.95],
                                                    "lantern_e": 140}, pos=[-0.21, 0.6, 0.0], yaw=0,
                           cam=cam([0.6, -1.35, 1.5], [-0.2, 0.6, 0.85], [[0, 28], [6, 32]], seed=45),
                           audio={"bed": "bed_aidpost", "cues": [["breath_still", 10, -10], ["breath_still", 100, -10]]},
                           film={"date": "OCT 1919", "violence": 0.05}),
    "sy_insanity": dict(set="trench", set_opts={"time": "night", "flare_at": 4, "flare_e": 6500, "flare_y": -1.2, "flare_z": 6.0, "moon": 0.7, "shells": 6, "lantern": [0.6, 0.8, 1.3], "lantern_e": 80},
                        pos=[0.0, 0.55, D], yaw=0,
                        cam=cam([0.2, -0.75, 1.45], [0.0, 0.55, 1.15], 26, shake=0.02, flinch=0.05, seed=47),
                        audio={"bed": "bed_trench_night", "bed_db": -14, "cues": [["shell_whistle", 2, -4], ["scream_m", "ev0", 0, "start"], ["laugh_m", 110, -2],
                                                                                  ["cam_knock", "events", -8]]},
                        film={"date": "NOV 1919", "mode": "insanity", "violence": 0.7}),
    "sy_paralysis": dict(set="nomansland", set_opts={"time": "dusk", "shells": 2}, pos=[0.4, 0.4, 0.0], yaw=0,
                         cam=cam([1.1, -1.2, 1.45], [0.4, 0.2, 0.25], 30, seed=49),
                         audio={"bed": "bed_nomansland", "bed_db": -14, "cues": [["crawl_mud", 5, -2], ["crawl_mud", 100, -3, "start", 0.05]]},
                         film={"date": "NOV 1919", "violence": 0.1}),
    "sy_internal_haem": dict(set="trench", set_opts=dict(TRENCH_DAY, shells=2), pos=[0.1, 1.0, D], yaw=0, fx_floor=D,
                             cam=cam([-0.35, -2.8, 1.75], [0.1, 0.4, 0.75], 30, follow=0.3, flinch=0.03, seed=51),
                             audio={"bed": "bed_trench_rain", "cues": [["pain_m", 22, -2, "peak"], ["cough_m1", 30, -2, "peak"], ["cough_m2", 44, -2, "peak"],
                                                                       ["fall_mud", 96, 0, "peak"], ["groan_m", 125, -10]]},
                             film={"date": "DEC 1919", "violence": 0.7}),
    "sy_systemic_inf": dict(set="trench", set_opts={"time": "dusk", "length": 7.0, "shells": 2, "mist": {"h": 0.8, "d": 0.04}},
                            pos=[-0.1, 1.5, D], yaw=0,
                            cam=cam([-0.25, -2.3, 1.5], [-0.1, 0.5, 1.2], 30, follow=0.5, flinch=0.03, seed=53),
                            audio={"bed": "bed_trench_dusk", "cues": [["groan_m", 6, -6], ["steps_mud_stumble", 30, -2], ["cam_grab_film", 112, 0, "peak"]]},
                            film={"date": "DEC 1919", "violence": 0.5, "grab": 112}),
    "sy_necrosis": dict(set="aidpost", set_opts={"bed": [0.05, 0.6], "lantern": [-0.5, 1.3, 1.6], "lantern_e": 220}, pos=[0.05, 0.55, 0.64], yaw=90, light_scale=1.15,
                        cam=cam([0.8, -1.15, 1.75], [-0.1, 0.55, 0.85], 28, pos_end=[0.55, -0.85, 1.65], seed=55),
                        audio={"bed": "bed_aidpost", "bed_db": -12, "cues": [["squelch", "events", -12, "peak", 0.1]]},
                        film={"date": "JAN 1919", "violence": 0.15}),
    "sy_haem_shock": dict(set="nomansland", set_opts={"time": "dusk", "shells": 3}, pos=[0.3, -0.3, 0.0], yaw=0, fx_floor=0.0,
                          cam=cam([-0.6, -2.0, 1.5], [0.3, -0.2, 1.1], 30, follow=0.45, flinch=0.035, seed=57),
                          audio={"bed": "bed_nomansland", "cues": [["pain_m", 25, -3, "peak"], ["fall_mud", "ev0", 0, "peak"]]},
                          film={"date": "JAN 1919", "violence": 0.6}),
    "sy_coma": dict(set="aidpost", set_opts={"bed": [0.0, 1.0], "lantern": [1.0, 0.1, 1.9], "lantern_e": 95}, pos=[0.0, 1.0, 0.62], yaw=0,
                    cam=cam([1.15, 0.55, 1.45], [0.0, 1.45, 0.72], [[0, 30], [6, 37]], shake=0.002, rshake=0.004, roll=0.2, seed=59),
                    audio={"bed": "bed_aidpost_night", "cues": [["breath_still", 0, -6], ["breath_still", 45, -6], ["breath_still", 90, -6], ["breath_still", 135, -6]]},
                    film={"date": "FEB 1919", "mode": "coma", "violence": 0.0}),
    "sy_organ_failure": dict(set="trench", set_opts={"time": "day", "mist": GAS, "shells": 1, "sign": "sign_gas.png", "sign_x": -0.3},
                             pos=[0.0, 1.2, D], yaw=0,
                             cam=cam([0.6, -1.5, 1.55], [0.0, 0.85, 1.05], 30, follow=0.5, flinch=0.035, seed=61),
                             audio={"bed": "bed_trench_gas", "cues": [["gong", 2, -8], ["choke_m", 8, -1], ["choke_m", 70, -2, "start", 0.04], ["fall_mud", 132, 0, "peak"]]},
                             film={"date": "FEB 1919", "violence": 0.6, "burnout": 160}),
}


# ---------------------------------------------------------------------------------------------------------------------
# Transmission / Abilities films (v6.1): their own scenes, not derived from the modern tapes. Same ids as the modern
# tapes (frames go to frames_1919); "for" lists the traits each film stands for (assets/tapes_1919/index.json).
SOLDIER = {"char": "soldier", "glb": "soldier_lib0.glb"}
HEAD = ["Head", "neck", "LeftHand", "RightHand"]
VOM = {"clip": "retarget_clip", "src": "office_vomiting.glb", "from": 0, "to": 17}      # a man standing still
COUGH = {"clip": "retarget_clip", "src": "office_coughing.glb", "from": 0, "to": 119}
WALK_HOLD = {"clip": "Elderly_Shaky_Walk", "src": "gown_lib0.glb", "from": 0, "to": 2, "speed": 0.03}
WALK = {"clip": "Elderly_Shaky_Walk", "src": "gown_lib0.glb", "from": 0, "to": 68, "loops": 2, "speed": 1.0, "accumulate": True, "keep": True}
HIVE_POSE = [{"bones": ["Head"], "axis": "x", "keys": [[1, 26], [40, 26], [46, -4], [52, 0]]},
             {"bones": ["Head"], "axis": "z", "keys": [[46, 0], [53, 30], [112, 30], [119, -30], [200, -30]]}]
# the soldier's own in-place walk cycle (Meshy rig output), looped at 0.6 speed and glided at its stride (0.033 m/frame)
MARCH = [{"clip": "retarget_clip", "src": "office_vomiting.glb", "from": 0, "to": 2, "speed": 0.035},
         {"clip": "walking_man", "src": "../meshy/soldier_walking.glb", "from": 0.8, "to": 25.6, "loops": 6, "speed": 0.6}]
MARCH_PATH = [[58, [0.0, 0.0, 0.0]], [200, [0.0, -4.69, 0.0]]]
COUGH_FX = {"droplets": {"count": 30, "speed": 2.4, "mist": 10}, "event_thresh": 0.55, "event_gap": 12}


def film(label, traits, date, music, **kw):
    t = dict(SOLDIER, label=label)
    t["for"] = traits
    t.update(kw)
    t.setdefault("film", {})
    t["film"] = dict({"date": date, "music": music}, **t["film"])
    t.setdefault("light_scale", 0.85)
    t.setdefault("ambient_scale", 0.7)
    return t


SHARED = {
    # men packed into a dugout, all of them coughing
    "tx_air": film("DUGOUT", ["tr_air_1", "tr_air_2", "tr_bioaerosol"], "MAR 1919", "trench_dread",
                   set="dugout", set_opts={"bunk": [0.4, 1.45], "lantern": [0.0, 0.5, 1.7], "lantern_e": 170, "shells": 2, "fill": 40.0},
                   frames=150, clips=[dict(COUGH)], pos=[0.15, 0.35, 0], yaw=0,
                   skin={"tint": "grey", "tint_amt": 0.2, "skin_bones": HEAD}, fx=COUGH_FX,
                   extras=[{"clips": [dict(COUGH, hold=40)], "pos": [-0.7, 0.75, 0], "yaw": 20},
                           {"clips": [{"clip": "Cough_While_Sleeping", "from": 0, "to": 40, "loops": 5, "speed": 0.9}],
                            "pos": [0.75, 1.45, 0.53], "yaw": 90},
                           {"clips": [{"clip": "Chair_Sit_Idle_M", "from": 40, "to": 200, "speed": 1.0}], "pos": [-1.27, -0.5, -0.06], "yaw": 0}],
                   cam=cam([0.35, -2.0, 1.55], [0.0, 0.6, 1.0], [[0, 26], [5, 29]], flinch=0.025, seed=101),
                   audio={"bed": "bed_dugout", "cues": [["cough_m1|cough_m2", "events", 0, "peak", 0.06], ["cough_bed", 28, -3],
                                                         ["cough_m2", 62, -2], ["cough_bed", 96, -3], ["cough_m1", 128, -2]]},
                   film={"violence": 0.3}),
    # a canteen filled from a brown water butt, drunk, then the cramps
    "tx_water": film("WATER BUTT", ["tr_water_1", "tr_water_2"], "JUN 1919", "trench_dread",
                     set="trench", set_opts={"time": "day", "shells": 1, "mist": {"h": 0.6, "d": 0.025}, "barrel": [-0.52, 1.1, 0.3, 0.85],
                                             "sign": "sign_alley.png"},
                     frames=200,
                     clips=[dict(VOM, speed=0.14), {"clip": "Fall_Dead_from_Abdominal_Injury", "src": "office_lib0.glb", "from": 3, "to": 40, "speed": 0.8},
                            {"clip": "Fall_Dead_from_Abdominal_Injury", "src": "office_lib0.glb", "from": 38, "to": 44, "speed": 0.2}],
                     pos=[0.05, 1.05, D], yaw=-65, inplace=1.0,
                     reach=[{"keys": [[1, {"bone": "Spine02", "off": [0.0, 0.1, 0.0]}, 0.0], [14, [-0.44, 1.08, 0.94], 1.0],
                                      [50, [-0.44, 1.08, 0.94], 1.0], [64, [-0.3, 1.0, 1.15], 1.0], [80, {"mouth": 1, "off": [0.0, 0.1, -0.1]}, 1.0],
                                      [112, {"mouth": 1, "off": [0.0, 0.08, -0.08]}, 1.0], [126, {"bone": "Spine02", "off": [-0.25, -0.1, 0.22]}, 1.0],
                                      [133, {"bone": "Spine02", "off": [-0.25, -0.1, 0.22]}, 1.0], [142, {"bone": "Spine02", "off": [-0.25, -0.1, 0.22]}, 0.0]],
                             "jitter": 0.004}],
                     pose_add=[{"bones": ["Head"], "axis": "x", "keys": [[80, 0], [94, -18], [110, -18], [120, 0]]}],
                     props={"held": [{"kind": "canteen", "bone": "RightHand", "from": 1, "to": 133, "off": [0.0, 0.1, 0.02],
                                      "tilt": [[78, 0], [90, 75], [110, 75], [120, 0]], "after": "drop", "splash_n": 14}], "floor": D},
                     fx={"floor_z": D},
                     cam=cam([-0.5, -0.7, 1.55], [-0.3, 1.0, 1.1], [[0, 34], [1.8, 34], [2.8, 30], [5, 28]],
                             target_keys=[[0, [-0.48, 1.25, 1.05]], [1.6, [-0.45, 1.15, 1.0]], [2.8, [0.0, 1.0, 1.45]], [4.0, [0.0, 1.0, 1.4]],
                                          [5.2, [0.0, 0.95, 0.8]]], shake=0.01, seed=103),
                     audio={"bed": "bed_trench", "cues": [["canteen_fill", 16, -2], ["gulp_m", 82, -2], ["stomach_m", 120, -4],
                                                          ["pain_m", 136, -2, "peak"], ["fall_mud", 152, -3, "peak"], ["groan_m", 166, -4]]},
                     film={"violence": 0.25}),
    # trench rats running along the fire step and over a sleeping man
    "tx_rodent": film("TRENCH RATS", ["tr_rodent_1", "tr_rodent_2", "tr_zoonosis"], "MAY 1919", "trench_dread",
                      set="trench", set_opts={"time": "dusk", "shells": 1, "mist": {"h": 0.5, "d": 0.02}, "lantern": [0.3, 0.2, 1.35], "lantern_e": 80},
                      frames=165, clips=[{"clip": "Sit_and_Doze_Off", "from": 20, "to": 200, "speed": 1.0}],
                      pos=[0.7, 1.25, 0.02], yaw=-90,
                      props={"rats": [
                          {"scale": 1.6, "paths": [
                              {"pts": [[0.7, 4.0, 0.48], [0.7, 1.75, 0.48], [0.58, 1.45, 0.66], [0.58, 1.0, 0.66], [0.7, 0.7, 0.48], [0.7, -1.6, 0.48]],
                               "start": 14, "speed": 1.3},
                              {"pts": [[-1.05, 4.5, 2.5], [-1.05, -1.5, 2.5]], "start": 55, "speed": 1.1},
                              {"pts": [[-0.9, 0.3, 0.0], [-0.2, 0.05, 0.05], [0.45, -0.2, 0.05], [0.6, -0.25, 0.48], [0.7, -1.6, 0.48]], "start": 88, "speed": 1.6},
                              {"pts": [[0.7, -1.6, 0.48], [0.7, 0.7, 0.48], [0.58, 1.0, 0.66], [0.58, 1.45, 0.66], [0.7, 1.75, 0.48], [0.7, 4.0, 0.48]],
                               "start": 112, "speed": 1.4}]},
                          {"count": 3, "area": [-0.3, 0.3, 0.6, 2.8], "z": D, "speed": 1.1, "seed": 9, "scale": 1.5}]},
                      cam=cam([-0.4, -0.95, 1.45], [0.5, 1.1, 0.8], [[0, 30], [5.5, 34]], shake=0.008, seed=105),
                      audio={"bed": "bed_trench_dusk", "bed_db": -13, "cues": [["rats", 2, -4], ["doze_m", 10, -6], ["rats", 50, -3, "start", 0.05],
                                                                               ["doze_m", 90, -7], ["rats", 108, -3, "start", 0.05]]},
                      film={"violence": 0.15}),
    # lice, the way the men dealt with them: a close-up of the hands running a shirt seam along a candle flame ("chatting"),
    # cracking one between the thumbnails, scratching at the collar; his face stays out of the frame, bowed and soft
    "tx_insect": film("LICE", ["tr_insect_1", "tr_insect_2", "tr_hematophagy"], "FEB 1919", "trench_lament",
                      set="dugout", set_opts={"lantern": [0.6, -0.4, 1.7], "lantern_e": 30.0, "candle_e": 0.4, "shells": 1, "day_e": 3.0, "fill": 30.0,
                                              # the candle's own light is a whisper (it sat 5 cm from the cloth and burned it white);
                                              # a warm soft fill from the side does the lighting
                                              "table": [-1.15, 0.38], "lights": [[-1.6, -0.9, 1.5, 30], [-0.4, 1.0, 1.1, 6],
                                                                                 [-0.62, 0.5, 0.95, 7, [1.0, 0.74, 0.46]]]},
                      frames=165, clips=[{"clip": "Chair_Sit_Idle_M", "from": 0, "to": 36, "speed": 0.22}],
                      pos=[-0.83, 0.3, -0.12], yaw=180, light_scale=0.9,
                      pose_add=[{"bones": ["Head"], "axis": "x", "keys": [[1, 40], [165, 40]]},
                                # wrists flexed so the fingers close over the seam instead of pointing at the ceiling
                                {"bones": ["LeftHand", "RightHand"], "axis": "x", "keys": [[1, -70], [165, -70]]}],
                      # one take: he keeps running the seam back and forth along the flame (no close-up of the hands)
                      reach=[{"keys": [[1, [-0.89, 0.27, 0.92], 1.0], [28, [-0.82, 0.27, 0.91], 1.0], [56, [-0.92, 0.27, 0.92], 1.0],
                                       [82, [-0.83, 0.27, 0.91], 1.0], [105, [-0.9, 0.27, 0.92], 1.0],
                                       # after the cut his hands are in his lap, below the table edge and out of the shirt shot
                                       [106, [-0.75, 0.05, 0.6], 1.0], [165, [-0.75, 0.05, 0.6], 1.0]],
                              "jitter": 0.005},
                             {"bone": "LeftForeArm", "keys": [[1, [-1.12, 0.27, 0.92], 1.0], [28, [-1.05, 0.27, 0.91], 1.0], [56, [-1.15, 0.27, 0.92], 1.0],
                                                             [82, [-1.06, 0.27, 0.91], 1.0], [105, [-1.13, 0.27, 0.92], 1.0],
                                                             [106, [-0.95, 0.05, 0.6], 1.0], [165, [-0.95, 0.05, 0.6], 1.0]],
                              "jitter": 0.004}],
                      props={"span": [{"bones": ["LeftHand", "RightHand"], "from": 1, "to": 105, "h": 0.15, "lean": [0.0, 0.25, 0.0], "tex": "shirt_seam.png",
                                       "reach": 0.075, "color": [0.4, 0.36, 0.24]}],
                             # cut to the shirt put down on the table
                             "held": [{"kind": "cloth", "bone": "RightHand", "from": 106, "to": 106, "after": "place", "place": [-1.32, 0.42, 0.765],
                                       "tex": "shirt_seam.png", "yaw": 80, "color": [0.4, 0.36, 0.24]}],
                             # one drops off the seam into the candle and the flame spits
                             "flare": [{"frame": 72, "at": [-1.0, 0.38, 0.87], "fall_from": [-1.0, 0.37, 0.935], "fall_frames": 7, "size": 0.02,
                                        "energy": 0.8}],
                             # lice: small matte grains (no glow, no sheen) crawling in the seam along the top edge, a few on the
                             # shirt once it is put down
                             "swarm": [{"centers": [[0.0, 0.0, 0.1]], "on_span": 0, "count": 12, "radius": 0.07, "v_scale": 0.25, "size": 0.003,
                                        "color": [0.34, 0.3, 0.24], "matte": True, "louse": True, "speed": 0.14, "seed": 3},
                                       {"centers": [[-1.31, 0.42, 0.7755]], "flat": True, "count": 9, "radius": 0.06, "size": 0.003,
                                        "color": [0.34, 0.3, 0.24], "matte": True, "louse": True, "speed": 0.15, "seed": 4, "from": 106}]},
                      # framed from above and low: hands, cuffs, shirt and candle only (his face is above the top edge); a hard cut at
                      # 3.5 s to the shirt on the table
                      cam=cam([-0.95, 0.72, 1.3], [-1.0, 0.33, 0.9], [[0, 46], [3.5, 46], [3.51, 62], [5.5, 62]],
                              target_keys=[[0, [-1.0, 0.33, 0.9]], [3.5, [-1.0, 0.33, 0.9]], [3.51, [-1.26, 0.42, 0.78]], [5.5, [-1.26, 0.42, 0.78]]],
                              dof=[0.56, 2.8], dof_keys=[[0, 0.56], [3.5, 0.56], [3.54, 0.7]], shake=0.004, seed=107),
                      audio={"bed": "bed_dugout_night", "bed_db": -12, "cues": [["breath_m_nervous", 12, -12], ["squelch", 40, -18],
                                                                                ["squelch", 72, -6, "peak"], ["breath_m_nervous", 112, -13]]},
                      film={"violence": 0.1, "dark": True}),
    # a pigeon loft: the keeper coughing among the birds
    "tx_barn": film("PIGEON LOFT", ["tr_bird_1", "tr_bird_2", "tr_livestock_1", "tr_livestock_2"], "APR 1919", "trench_lament",
                    set="loft", set_opts={"door_e": 18.0, "sun_e": 200.0, "door_emit": 0.45, "lantern": [-0.9, 0.2, 2.2], "lantern_e": 130, "fill": 85.0,
                                         "basket": [0.45, -0.3]},
                    frames=150, clips=[dict(COUGH)], pos=[-0.75, 0.25, 0], yaw=-5,
                    skin={"tint": "grey", "tint_amt": 0.2, "skin_bones": HEAD},
                    props={"chickens": {"pigeon": True, "sick": 0.2, "seed": 6, "scale": 0.68,
                                        "spots": [[-2.45, -1.1, 0.45, 80], [-2.45, -0.1, 0.45, 100], [-2.45, 0.9, 0.45, 70], [-2.45, 1.9, 0.45, 95],
                                                  [-2.45, -0.1, 1.1, 110], [-2.45, 0.9, 1.1, 90], [-2.6, 0.4, 1.73, 60], [-2.6, -0.8, 1.73, 120],
                                                  [-1.25, 0.9, 0.0, 40], [-0.15, 0.95, 0.0, 200], [0.35, 0.3, 0.0, 130], [-0.5, -0.5, 0.0, 250],
                                                  [0.05, -0.3, 0.0, 300], [1.47, 2.78, 1.35, 270], [2.15, 2.78, 1.35, 260], [1.81, 2.78, 1.65, 280],
                                                  [2.49, 2.78, 1.95, 265], [1.3, 2.3, 0.92, 200], [2.0, 2.0, 0.92, 230],
                                                  [0.33, -0.32, 0.75, 200], [0.56, -0.24, 0.75, 160], [0.12, -0.78, 0.0, 220], [0.58, -0.92, 0.0, 250],
                                                  [-0.22, -0.62, 0.0, 300]]},
                           "feathers": {"count": 20, "box": [-2.4, 0.4, -1.4, 2.2, 0.1, 2.0], "seed": 7},
                           "dust": {"count": 70, "box": [-0.4, 1.0, 1.2, 2.9, 0.2, 2.8], "seed": 8}},
                    fx={"droplets": {"count": 30, "speed": 2.4, "mist": 10}, "event_thresh": 0.55, "event_gap": 12},
                    cam=cam([0.95, -1.65, 1.5], [-0.35, 0.6, 0.85], [[0, 24], [5, 26]], flinch=0.03, seed=109),
                    audio={"bed": "pigeons", "bed_db": -8, "cues": [["cough_m1|cough_m2", "events", 0, "peak", 0.06]]},
                    film={"violence": 0.3}),
    # an early transfusion: a bottle of blood dripping into a wounded man's arm
    "tx_blood": film("TRANSFUSION", ["tr_blood_1", "tr_blood_2"], "AUG 1919", "trench_dread",
                     set="aidpost", set_opts={"bed": [0.35, 0.95], "transfusion": [0.95, 1.5, 1.78, 0.56, 1.1, 0.9, 1.35], "lantern": [-0.7, 1.6, 1.9],
                                             "lantern_e": 240, "fill": 95.0, "backdrop": [1.0, 2.14, 1.35, 1.4, 1.6],
                                             "lights": [[0.8, 0.25, 1.85, 55], [1.05, 1.0, 1.95, 45]]},
                     frames=160, retarget_from="gown_lib1.glb", clips=[{"clip": "Sleep_Normally", "from": 1, "to": 41, "speed": 0.3}],
                     pos=[0.35, 1.0, 0.6], yaw=0, skin={"tint": "pale", "tint_amt": 0.3, "skin_bones": HEAD}, light_scale=1.0,
                     cam=cam([-0.15, -0.2, 1.55], [0.6, 1.2, 1.1], [[0, 34], [2.4, 32], [4.0, 30]],
                             target_keys=[[0, [1.15, 1.5, 1.55]], [1.2, [1.12, 1.45, 1.45]], [2.4, [0.75, 1.2, 0.95]], [3.8, [0.5, 1.3, 0.85]]],
                             shake=0.006, seed=111),
                     audio={"bed": "bed_aidpost", "bed_db": -12, "cues": [["breath_still", 0, -6], ["drip_wood", 16, -8], ["breath_still", 70, -6],
                                                                         ["drip_wood", 90, -8], ["groan_m", 120, -8]]},
                     film={"violence": 0.05}),
    # a winter trench: snow on the parapet, a man curled up shivering, his breath smoking
    "ab_cold": film("WINTER LINE", ["ab_cold_1", "ab_cold_2"], "JAN 1919", "trench_lament",
                    set="trench", set_opts={"time": "day", "skin": "snow", "snowfall": 1100, "mist": {"h": 1.0, "d": 0.03, "c": [0.92, 0.94, 0.98]},
                                            "shells": 0, "sky_e": 1.15, "brazier": False},
                    frames=150, retarget_from="home_fever.glb", clips=[{"clip": "retarget_clip", "from": 0, "to": 119, "speed": 0.8}],
                    pos=[-0.45, 1.3, D], yaw=90, shiver=0.006, skin={"tint": "grey", "tint_amt": 0.4, "skin_bones": HEAD},
                    props={"breath": {"every": 26, "count": 22}},
                    cam=cam([0.45, -0.55, 1.4], [-0.4, 1.3, 0.45], [[0, 30], [4.5, 36]], seed=113),
                    audio={"bed": "bed_trench_dusk", "bed_db": -12, "cues": [["shiver_m", 2, -2], ["shiver_m", 80, -2, "start", 0.04]]},
                    film={"violence": 0.1, "tint": "night"}),
    # Mesopotamia: a sand trench under a white sky, a man staggering in the heat, doubling over
    "ab_heat": film("MESOPOTAMIA", ["ab_heat_1", "ab_heat_2"], "AUG 1919", "trench_lament",
                    set="trench", set_opts={"time": "day", "skin": "sand", "sky_tex": "sky_hot.png", "horizon_tex": "horizon_desert.png", "sun": 3.6,
                                            "sky_light": 420, "mist": False, "shells": 0, "iron": False, "brazier": False, "sky_e": 1.3},
                    frames=160, retarget_from="gown_lib0.glb", clips=[{"clip": "Catching_Breath", "from": 64, "to": 168, "speed": 0.75}],
                    pos=[0.0, 5.05, D], yaw=0, inplace=0.75, skin={"tint": "flush", "tint_amt": 0.3, "skin_bones": HEAD, "sweat": 0.8},
                    props={"swarm": {"centers": [[0.0, 0.0, 0.08]], "follow": "Head", "count": 18, "radius": 0.22, "size": 0.005, "seed": 11}},
                    fx={"sweat": {"every": 5}, "floor_z": D},
                    cam=cam([0.35, -0.9, 1.5], [0.0, 1.2, 1.1], [[0, 30], [5, 34]], follow=0.4, seed=115),
                    audio={"bed": "bed_trench_hot", "bed_db": -12, "cues": [["steps_duck_shuffle", 0, -6], ["hot_m", 30, -2], ["hot_m", 100, -2, "start", 0.04]]},
                    film={"violence": 0.1, "mode": "heat"}),
    # an R.A.M.C. field laboratory: another serum fails under the microscope
    "ab_lab": film("FIELD LAB", ["ab_hardening_1", "ab_hardening_2", "ab_reshuffle_1", "ab_reshuffle_2", "ab_reshuffle_3", "ab_vir_flux_1",
                                 "ab_vir_flux_2", "ab_vir_flux_3", "ab_bac_shell_1", "ab_bac_shell_2", "ab_bac_shell_3", "ab_pri_shell"],
                   "OCT 1919", "trench_dread",
                   set="aidpost", set_opts={"bed": [1.45, 0.4], "lab": [-1.75, 0.6, -90, [-1.5, 2.15, 1.25, 0]], "lantern": [-1.3, 0.55, 1.75],
                                            "lantern_e": 150},
                   frames=185,
                   clips=[{"clip": "Left_Hand_Bitten_Step_Back", "src": "gown_lib0.glb", "from": 6, "to": 22, "speed": 0.213},
                          {"clip": "Head_Hold_in_Pain", "from": 0, "to": 12, "speed": 0.6},
                          {"clip": "Head_Hold_in_Pain", "from": 12, "to": 88, "speed": 0.85}],
                   pos=[-1.0, 0.5, 0], yaw=-90, inplace=1.0,
                   reach=[{"bone": "LeftForeArm", "keys": [[92, {"bone": "Spine02", "off": [-0.25, -0.2, 0.25]}, 0.0], [99, [-1.32, 0.25, 1.42], 1.0],
                                                           [106, [-1.5, 0.2, 0.88], 1.0], [112, [-1.48, 0.2, 0.89], 1.0], [122, [-1.4, 0.25, 1.0], 0.0]]}],
                   cam=cam([-1.4, -1.45, 1.55], [-1.6, 0.6, 1.15], [[0, 32], [3.2, 32], [4.5, 30]],
                           target_keys=[[0, [-1.5, 0.55, 1.1]], [1.6, [-1.55, 0.7, 1.1]], [2.4, [-1.55, 1.9, 1.25]], [3.0, [-1.55, 1.9, 1.25]],
                                        [3.5, [-1.3, 0.5, 1.2]], [4.6, [-1.2, 0.55, 1.3]]], shake=0.008, flinch=0.05, seed=117),
                   audio={"bed": "bed_aidpost", "bed_db": -14, "cues": [["breath_m_nervous", 10, -8], ["slam_desk", 106, 0, "peak"], ["groan_m", 140, -5]]},
                   film={"violence": 0.3}),
    # the orderly doses a shivering man with quinine; it does nothing
    "ab_drug": film("QUININE", ["ab_drug_1", "ab_drug_2"], "SEP 1919", "trench_dread",
                    set="aidpost", set_opts={"bed": [0.35, 0.95], "quinine": [1.0, 0.45, 14], "lantern": [0.6, 0.4, 1.9], "lantern_e": 210, "fill": 60.0},
                    frames=170, clips=[dict(VOM, speed=0.1)], pos=[-0.35, 1.25, 0], yaw=90,
                    reach=[{"keys": [[1, {"bone": "Spine02", "off": [0.25, 0.0, 0.22]}, 1.0], [26, {"bone": "Spine02", "off": [0.25, 0.0, 0.22]}, 1.0],
                                     [48, [0.25, 1.4, 1.02], 1.0], [80, [0.25, 1.4, 1.02], 1.0], [100, {"bone": "Spine02", "off": [0.25, 0.0, 0.22]}, 1.0],
                                     [170, {"bone": "Spine02", "off": [0.25, 0.0, 0.22]}, 1.0]], "jitter": 0.003}],
                    props={"held": [{"kind": "medglass", "bone": "RightHand", "from": 1, "to": 170, "off": [0.0, 0.07, 0.02],
                                     "tilt": [[46, 0], [58, 85], [78, 85], [90, 0]], "tilt_to": [0.35, 1.5, 0.8], "fill": [[1, 0.7], [56, 0.7], [76, 0.02]],
                                     "liquid": [0.75, 0.7, 0.5]}]},
                    extras=[{"clips": [{"clip": "Cough_While_Sleeping", "from": 0, "to": 40, "loops": 5, "speed": 0.8}],
                             "pos": [0.35, 1.0, 0.6], "yaw": 0, "shiver": 0.007, "skin": {"tint": "jaundice", "tint_amt": 0.35, "skin_bones": HEAD}}],
                    cam=cam([1.3, -0.95, 1.55], [0.2, 1.1, 0.95], [[0, 52], [1.0, 52], [2.2, 30], [5, 34]],
                            target_keys=[[0, [0.92, 0.42, 0.55]], [1.0, [0.9, 0.45, 0.58]], [2.2, [0.1, 1.2, 1.0]], [5.0, [0.2, 1.2, 0.9]]], shake=0.008, seed=119),
                    audio={"bed": "bed_aidpost", "bed_db": -13, "cues": [["shiver_m", 6, -3], ["cough_bed", 36, -2], ["shiver_m", 92, -3],
                                                                        ["cough_bed", 112, -2], ["cough_bed", 146, -3]]},
                    film={"violence": 0.15}),
    # a mouldy dugout: he brushes the fungus on a prop, the spores burst, he coughs
    "ab_spore": film("MOULDY DUGOUT", ["ab_fun_spore_1", "ab_fun_spore_2", "ab_fun_eruption", "ab_fun_hardening"], "NOV 1919", "trench_dread",
                     set="dugout", set_opts={"bunk": [0.4, 1.45], "table": [1.2, 0.0], "lantern": [0.95, 1.2, 1.75], "lantern_e": 200, "shells": 1, "fill": 45.0, "lights": [[-0.6, 1.05, 1.55, 75]],
                                             "mould": [["back", -1.55, 1.3, 0.9], ["back", -0.85, 1.6, 0.7], ["back", -1.75, 0.6, 0.6], ["ceil", -1.2, 1.4, 0.9],
                                                       ["left", 1.2, 1.2, 0.9], ["left", 0.4, 0.8, 0.6], ["bracket", -1.3, 0.9, 0], ["bracket", 0.0, 1.2, 0],
                                                       ["back", 0.6, 1.5, 0.6]]},
                     frames=190, clips=[dict(VOM, speed=0.28), dict(COUGH, speed=0.95)], pos=[-1.1, 1.4, 0], yaw=180,
                     reach=[{"keys": [[1, {"bone": "Spine02", "off": [0.0, 0.0, -0.1]}, 0.0], [14, [-1.22, 1.84, 1.38], 1.0], [26, [-1.25, 1.86, 1.36], 1.0],
                                      [40, [-1.05, 1.86, 1.25], 1.0], [50, [-1.1, 1.75, 1.3], 0.6], [62, [-1.1, 1.6, 1.2], 0.0]]}],
                     props={"puff": [{"frame": 30, "at": [-1.18, 1.82, 1.32], "count": 650, "speed": 1.0, "dir": [0.1, -0.9, 0.1], "dur": 16, "r": 0.008,
                                      "cloud": 0.5, "density": 11.0, "dark": True, "color": [0.1, 0.1, 0.08]}]},
                     fx={"droplets": {"count": 18, "speed": 1.8, "mist": 8}, "event_thresh": 0.5, "event_gap": 12},
                     cam=cam([0.55, 1.45, 1.45], [-1.15, 1.6, 1.25], [[0, 30], [1.0, 34], [6, 30]], shake=0.008, flinch=0.035, seed=121),
                     audio={"bed": "bed_dugout", "bed_db": -14, "cues": [["breath_m_nervous", 4, -6], ["cough_m1|cough_m2", "events", 0, "peak", 0.06]]},
                     film={"violence": 0.3}),
    # three men in the mist moving as one: heads up together, heads tilted together, stepping together
    "ab_hive": film("IN STEP", ["ab_par_hook_1", "ab_par_hook_2", "ab_par_hive"], "NOV 1919", "trench_dread",
                    set="trench", set_opts={"time": "dusk", "length": 9.5, "half": 1.15, "shells": 1, "mist": {"h": 1.1, "d": 0.045}, "firestep": False},
                    frames=200, clips=MARCH, pos=[-0.7, 6.3, D], yaw=0, pose_add=HIVE_POSE, path=MARCH_PATH, path_linear=True,
                    extras=[{"clips": MARCH, "pos": [0.0, 6.3, D], "yaw": 0, "pose_add": HIVE_POSE, "path": MARCH_PATH, "path_linear": True},
                            {"clips": MARCH, "pos": [0.7, 6.3, D], "yaw": 0, "pose_add": HIVE_POSE, "path": MARCH_PATH, "path_linear": True}],
                    cam=cam([0.1, -1.6, 1.6], [0.0, 5.5, 1.3], [[0, 40], [6.6, 32]], target_end=[0.0, 2.2, 1.3], shake=0.006, rshake=0.012, seed=123),
                    # one boot-fall per step, on the frame the feet land (the walk cycle plants a foot every ~20.6 frames from 72)
                    audio={"bed": "bed_trench_dusk", "bed_db": -14,
                           "cues": [["breath_still", 4, -8]] + [c for f in (72, 93, 113, 134, 155, 176, 196)
                                                                 for c in (["boot_step", f, -1, "peak"], ["boot_step", f + 1, -7, "peak", 0.06])]},
                    film={"violence": 0.15}),
    # Revenant: a dead man walks out of the dusk mist down the trench, grey as the gas, and screams into the lens
    "ab_risen": film("STAND TO", ["ab_rev_restless", "ab_rev_quickening", "ab_rev_unquiet_graves", "ab_rev_mass_graves", "ab_rev_rigor", "ab_rev_ironbone", "ab_rev_embalmed", "ab_rev_lazarus"], "DEC 1919", "trench_dread",
                     set="trench", set_opts={"time": "dusk", "length": 9.5, "half": 1.15, "shells": 1, "mist": {"h": 0.9, "d": 0.04}, "firestep": False},
                     frames=200, clips=[{"clip": "Stumble_Walk", "src": "gown_lib0.glb", "from": 0, "to": 61, "loops": 1, "speed": 0.5, "accumulate": True, "keep": True},
                                        {"clip": "Zombie_Scream", "src": "office_lib0.glb", "from": 0, "to": 67, "speed": 0.9}],
                     pos=[0.0, 3.2, D], yaw=0, skin={"tint": "grey", "tint_amt": 0.8},
                     cam=cam([0.3, -1.15, 1.55], [0.0, 3.0, 1.3], [[0, 34], [6, 30]], follow=0.4, shake=0.009, flinch=0.05, seed=127),
                     audio={"bed": "bed_trench_dusk", "bed_db": -14, "cues": [["groan_m", 10, -5], ["steps_mud_stumble", 30, -2],
                                                                            ["steps_mud_stumble", 85, -2], ["scream_m", 126, 0, "start"]]},
                     film={"violence": 0.45}),
    # Revenant: a soldier clutches his bitten hand as a dead man stumbles up the trench behind him (spec as built)
    "ab_bite": {'char': 'soldier', 'glb': 'soldier_lib0.glb', 'label': 'BITTEN', 'for': ['ab_rev_hunger_1', 'ab_rev_hunger_2', 'ab_rev_frenzy', 'ab_rev_carrier_bite'], 'set': 'trench', 'set_opts': {'time': 'night', 'length': 9.5, 'half': 1.15, 'shells': 1, 'mist': {'h': 0.9, 'd': 0.045}, 'firestep': False}, 'frames': 210, 'clips': [{'clip': 'Left_Hand_Bitten_Step_Back', 'src': 'gown_lib0.glb', 'from': 0, 'to': 96, 'speed': 0.8}, {'clip': 'Head_Hold_in_Pain', 'src': 'home_lib0.glb', 'from': 12, 'to': 88, 'speed': 0.85}], 'pos': [0.0, 1.2, 0.05], 'yaw': 0, 'inplace': 1.0, 'skin': {'tint': 'grey', 'tint_amt': 0.3}, 'extras': [{'pos': [-0.3, 6.0, 0.05], 'yaw': 0, 'clips': [{'clip': 'Stumble_Walk', 'src': 'gown_lib0.glb', 'from': 0, 'to': 61, 'loops': 2, 'speed': 0.27, 'accumulate': True, 'keep': True}], 'skin': {'tint': 'grey', 'tint_amt': 0.85}}], 'cam': {'pos': [0.3, -1.1, 1.55], 'target': [0.0, 1.2, 1.3], 'lens': [[0, 34], [6, 30]], 'follow': 0.4, 'shake': 0.009, 'flinch': 0.05, 'seed': 129}, 'audio': {'bed': 'bed_trench', 'bed_db': -13, 'cues': [['pain_m', 30, 0, 'peak'], ['breath_m_nervous', 70, -5], ['groan_m', 150, -6]]}, 'film': {'date': 'DEC 1919', 'music': 'trench_dread', 'violence': 0.4}, 'light_scale': 0.85, 'ambient_scale': 0.7},
    # Revenant: the dead come down the trench out of the dusk, four abreast (spec as built)
    "ab_horde": {'char': 'soldier', 'glb': 'soldier_lib0.glb', 'label': 'OVER THE TOP', 'for': ['ab_rev_horde', 'ab_rev_pack', 'ab_rev_ghost_ships', 'ab_rev_silent', 'ab_rev_dead_tide'], 'set': 'trench', 'set_opts': {'time': 'dusk', 'length': 9.5, 'half': 1.15, 'shells': 1, 'mist': {'h': 1.1, 'd': 0.045}, 'firestep': False}, 'frames': 200, 'clips': [{'clip': 'Stumble_Walk', 'from': 0, 'to': 61, 'loops': 3, 'speed': 0.55, 'accumulate': True, 'keep': True, 'src': 'gown_lib0.glb'}], 'pos': [-0.45, 5.6, 0.05], 'yaw': 0, 'skin': {'tint': 'grey', 'tint_amt': 0.8}, 'extras': [{'pos': [0.45, 6.0, 0.05], 'yaw': 0, 'clips': [{'clip': 'Stumble_Walk', 'from': 0, 'to': 2, 'speed': 0.02, 'hold': 10, 'src': 'gown_lib0.glb'}, {'clip': 'Stumble_Walk', 'from': 0, 'to': 61, 'loops': 3, 'speed': 0.5, 'accumulate': True, 'keep': True, 'src': 'gown_lib0.glb'}], 'skin': {'tint': 'grey', 'tint_amt': 0.7}, 'sway': 0.02}, {'pos': [0.0, 6.8, 0.05], 'yaw': 0, 'clips': [{'clip': 'Stumble_Walk', 'from': 0, 'to': 2, 'speed': 0.02, 'hold': 4, 'src': 'gown_lib0.glb'}, {'clip': 'Stumble_Walk', 'from': 0, 'to': 61, 'loops': 3, 'speed': 0.6, 'accumulate': True, 'keep': True, 'src': 'gown_lib0.glb'}], 'skin': {'tint': 'grey', 'tint_amt': 0.75}, 'sway': 0.02}, {'pos': [-0.5, 7.6, 0.05], 'yaw': 0, 'clips': [{'clip': 'Stumble_Walk', 'from': 0, 'to': 2, 'speed': 0.02, 'hold': 18, 'src': 'gown_lib0.glb'}, {'clip': 'Stumble_Walk', 'from': 0, 'to': 61, 'loops': 3, 'speed': 0.5, 'accumulate': True, 'keep': True, 'src': 'gown_lib0.glb'}], 'skin': {'tint': 'grey', 'tint_amt': 0.65}, 'sway': 0.02}], 'cam': {'pos': [0.1, -1.6, 1.6], 'target': [0.0, 5.5, 1.3], 'lens': [[0, 40], [6.6, 32]], 'target_end': [0.0, 2.6, 1.3], 'shake': 0.006, 'rshake': 0.012, 'seed': 131}, 'audio': {'bed': 'bed_trench_dusk', 'bed_db': -14, 'cues': [['groan_m', 10, -7], ['steps_mud_stumble', 40, -3], ['groan_m', 90, -5], ['steps_mud_stumble', 120, -2], ['groan_m', 160, -3]]}, 'film': {'date': 'JAN 1920', 'music': 'trench_dread', 'violence': 0.3}, 'light_scale': 0.85, 'ambient_scale': 0.7},
    # tremor and staggering: his hand shakes too hard to drink, the mug goes, he lurches into the wall
    "ab_prion": film("TREMORS", ["ab_pri_fold_1", "ab_pri_fold_2"], "DEC 1919", "trench_dread",
                     set="trench", set_opts={"time": "day", "shells": 1, "mist": {"h": 0.6, "d": 0.025}},
                     frames=176, clips=[dict(VOM, speed=0.17), {"clip": "Stumble_Walk", "src": "gown_lib0.glb", "from": 0, "to": 61, "speed": 0.8}],
                     pos=[0.0, 1.4, D], yaw=0, inplace=0.6,
                     jerks={"frames": [28, 47, 63, 80, 95, 118, 140], "bones": {"Head": 14, "RightArm": 20, "LeftArm": 20, "Spine02": 8}, "seed": 9},
                     tremor={"bones": {"RightHand": 10, "RightForeArm": 6, "LeftHand": 8, "Head": 2}, "hz": 7.0},
                     reach=[{"keys": [[1, {"bone": "Spine02", "off": [-0.12, -0.3, 0.2]}, 1.0], [18, {"bone": "Spine02", "off": [-0.12, -0.3, 0.2]}, 1.0],
                                      [40, {"mouth": 1, "off": [0.0, 0.16, -0.12]}, 1.0], [74, {"mouth": 1, "off": [0.03, 0.17, -0.14]}, 1.0],
                                      [86, {"mouth": 1, "off": [0.08, 0.2, -0.2]}, 1.0], [96, {"bone": "Spine02", "off": [-0.15, -0.3, 0.1]}, 0.0]],
                             "jitter": 0.03}],
                     props={"held": [{"kind": "mug", "bone": "RightHand", "from": 1, "to": 86, "off": [0.0, 0.08, 0.03], "tilt": [[40, 0], [60, 20], [86, 35]],
                                      "after": "drop", "splash_n": 20}], "floor": D},
                     fx={"floor_z": D},
                     cam=cam([0.45, -1.15, 1.55], [0.0, 1.2, 1.3], [[0, 34], [6, 30]], follow=0.4, shake=0.009, flinch=0.04, seed=125),
                     audio={"bed": "bed_trench", "bed_db": -13, "cues": [["whimper_m", 30, -8], ["breath_m_nervous", 60, -6], ["steps_mud_stumble", 100, -2],
                                                                        ["groan_m", 150, -6]]},
                     film={"violence": 0.4}),
}


# symptom films with a scene of their own instead of the modern tape's choreography (same reel number)
SLEEPER = {"clips": [{"clip": "Sleep_Normally", "src": "gown_lib1.glb", "from": 1, "to": 41, "speed": 0.25}]}
FULL = {
    # sleepless: he sits up on his bunk staring into the dark, rubs his eyes; the candle gutters, shells flash in the
    # doorway, and the men round him sleep on
    "sy_insomnia": dict(SOLDIER, set="dugout", frames=180,
                        set_opts={"bunk": [0.4, 1.45], "table": [0.95, 0.45], "lantern_e": 0.0, "candle_e": 26.0, "candle_flicker": 0.95, "shells": 0,
                                  "door_flash": [40, 128], "door_flash_e": 2400.0, "upper_bunk": True, "groundsheet": [-1.0, 0.25], "fill": 12.0,
                                  "day_e": 3.0, "pack": False, "lights": [[0.6, 0.2, 1.2, 14]]},
                        clips=[{"clip": "Dozing_Elderly", "src": "gown_lib0.glb", "from": 0, "to": 60, "speed": 0.6},
                               {"clip": "Dozing_Elderly", "src": "gown_lib0.glb", "from": 60, "to": 110, "speed": 0.62}],
                        pos=[-0.01, 0.83, 0.08], yaw=0,
                        pose_add=[{"bones": ["Head"], "axis": "y", "keys": [[38, 0], [48, -35], [64, -35], [76, 0], [126, 0], [136, -40], [160, -40], [172, -10]]}],
                        reach=[{"keys": [[60, {"bone": "Spine02", "off": [-0.15, -0.2, 0.0]}, 0.0], [76, {"mouth": 1, "off": [-0.03, 0.05, 0.02]}, 1.0],
                                         [112, {"mouth": 1, "off": [-0.03, 0.05, 0.02]}, 1.0], [124, {"bone": "Spine02", "off": [-0.15, -0.2, 0.0]}, 0.0]],
                                "jitter": 0.012},
                               {"bone": "LeftForeArm", "keys": [[60, {"bone": "Spine02", "off": [0.15, -0.2, 0.0]}, 0.0],
                                                               [78, {"mouth": 1, "off": [0.03, 0.05, 0.02]}, 1.0],
                                                               [110, {"mouth": 1, "off": [0.03, 0.05, 0.02]}, 1.0],
                                                               [124, {"bone": "Spine02", "off": [0.15, -0.2, 0.0]}, 0.0]], "jitter": 0.012}],
                        extras=[dict(SLEEPER, pos=[0.25, 1.45, 1.34], yaw=-90), dict(SLEEPER, pos=[-0.75, 0.25, 0.0], yaw=90)],
                        cam=cam([1.4, -1.6, 1.4], [-0.3, 0.8, 0.8], [[0, 24], [6, 28]], shake=0.004, rshake=0.008, seed=9),
                        audio={"bed": "bed_dugout_night", "bed_db": -12, "cues": [["doze_m", 0, -10], ["shell_whistle", 40, -8, "peak"],
                                                                                  ["breath_m_nervous", 76, -8], ["doze_m", 100, -10],
                                                                                  ["shell_whistle", 128, -10, "peak"], ["cough_bed", 152, -14]]},
                        film={"date": "APR 1919", "violence": 0.15, "dark": True}, light_scale=1.0, ambient_scale=0.7),
}


# ---------------------------------------------------------------------------------------------------------------------
# Event films (v6.3): world news and plague events, reels 44-53, after the shared films. Their own places (sets in
# tape_sets_ev_1919.py, textures make_textures_ev_1919.py, sounds ev_sounds_1919.py -> evf_*). "label" is the reel's
# sticker; no "for" list (the game plays them for world events by id). Story order = reel order.
SLEEP = {"clip": "Sleep_Normally", "src": "gown_lib1.glb", "from": 1, "to": 41}
STAND = {"clip": "retarget_clip", "src": "office_vomiting.glb", "from": 0, "to": 17}         # a man standing still
SIT = {"clip": "Chair_Sit_Idle_M", "from": 40, "to": 320}
HOLD_ROLL = {"amp": 4.5, "period": 6.2, "phase": 0.35, "pivot_z": -2.0,
             # polish pass: hung things swing k x the roll, lag frames late (relative to the hull ~ (k - 1) x the roll)
             "swing": {"k": -0.75, "lag": 10, "lamp_k": -1.3, "lamp_lag": 7}}


def hold_sway(x, z_hook, frames, roll=HOLD_ROLL, step=3, z_man=None):
    """Root offsets for a man in a hammock on the rolling troop deck: the hook rides the hull (rotation about the ship's
    long axis through pivot_z), the hammock and the man hang plumb under it (tape_sets_ev_1919.hull_matrix)."""
    import math
    keys = []
    for f in list(range(1, frames + 1, step)) + [frames]:
        th = math.radians(roll["amp"]) * math.sin(2 * math.pi * ((f - 1) / 30.0) / roll["period"] + roll["phase"])
        rz = z_hook - roll["pivot_z"]
        nx = x * math.cos(th) + rz * math.sin(th)
        nz = -x * math.sin(th) + rz * math.cos(th) + roll["pivot_z"]
        dx, dz = nx - x, nz - z_hook
        sw = roll.get("swing")
        if sw and z_man is not None:
            # the hammock also swings about its hook (tape_sets_ev_1919.set_ev_hold plumb): carry the man with it
            ths = sw["k"] * math.radians(roll["amp"]) * math.sin(2 * math.pi * ((f - sw["lag"] - 1) / 30.0) / roll["period"] + roll["phase"])
            lm = z_hook - z_man
            dx += -lm * math.sin(ths)
            dz += lm * (1 - math.cos(ths))
        keys.append([f, [round(dx, 4), 0.0, round(dz, 4)]])
    return keys


def event(label, date, music, **kw):
    t = dict(SOLDIER, label=label)
    t.update(kw)
    t.setdefault("frames", 150)
    t.setdefault("film", {})
    t["film"] = dict({"date": date, "music": music}, **t["film"])
    t.setdefault("light_scale", 0.85)
    t.setdefault("ambient_scale", 0.7)
    return t


WALK_M = {"clip": "walking_man", "src": "../meshy/soldier_walking.glb", "from": 0.8, "to": 25.6, "loops": 9, "speed": 0.6}
COUGH_LIE = {"clip": "Cough_While_Sleeping", "from": 0, "to": 40, "loops": 5, "speed": 0.8}
CHURCH_BEDS = [[s * 1.35, y, 90 if s < 0 else -90, (y < 4.5)] for y in (1.0, 2.0, 4.0, 5.0, 7.0, 8.0) for s in (-1, 1)]


def ward_man(cx, y, yaw, clip):
    """A sick man lying on a camp bed across the nave (head to the wall): cot centre cx, row y."""
    return {"clips": [clip], "pos": [cx + (0.15 if yaw > 0 else -0.15), y, 0.43], "yaw": yaw}


def morse(text, start, dot=3, unit=3):
    """[[down, up], ...] frames for a Morse string ('.', '-', ' '), shared by the keyed lever and its click cues."""
    out, f = [], start
    for ch in text:
        if ch in ".-":
            ln = dot if ch == "." else 3 * unit
            out.append([f, f + ln])
            f += ln + unit
        else:
            f += 3 * unit
    return out


HQ_PRESSES = morse("-.-. --.-  -.-. --.-", 52, dot=2, unit=2)
DIG_CYCLES = [4, 52, 100]          # one spadeful every 48 frames: push in, lever up, throw onto the heap, back
DIG_T = [0, 14, 26, 36, 46]


def dig_keys(vals):
    return [[c + t, v] for c in DIG_CYCLES for t, v in zip(DIG_T, vals)]


def dig_reach(points):
    return [[c + t, p, 1.0] for c in DIG_CYCLES for t, p in zip(DIG_T, points)]


# ev_cure: the orderly's syringe (aim: world direction of the needle) and his right wrist (reach), frames 1-150
INOC_P = [-0.071, 1.587, 0.84]      # the injection point on the seated man's bared right arm (measured: shoulder 0.004,1.597,0.893)
INOC_D = [0.944, 0.0, -0.33]        # the needle's direction going in


def inoc_wrist(back):
    """Wrist position with the needle tip `back` metres short of the injection point (tip = wrist + 0.2875 along D)."""
    return [round(p - d * (0.2875 + back), 3) for p, d in zip(INOC_P, INOC_D)]


INOC_AIM = [[1, [0.15, 0.0, 1.0]], [22, [0.15, 0.0, 1.0]], [42, INOC_D], [100, INOC_D], [122, [0.6, -0.2, -0.8]]]
INOC_REACH = [[1, [-0.42, 1.52, 1.25], 1.0], [22, [-0.42, 1.52, 1.27], 1.0], [42, inoc_wrist(0.03), 1.0], [50, inoc_wrist(-0.01), 1.0],
              [94, inoc_wrist(-0.01), 1.0], [104, inoc_wrist(0.06), 1.0], [126, [-0.45, 1.5, 0.95], 0.0]]
# ev_first_death: the blanket's head-end edge (x) and the orderly's hands drawing it up, then lifting off his cap
FD_DRAW = [[1, -0.4], [36, -0.4], [72, -1.0]]


def fd_edge(f):
    import math
    a, b = FD_DRAW[1], FD_DRAW[2]
    if f <= a[0]:
        return a[1]
    if f >= b[0]:
        return b[1]
    u = (f - a[0]) / (b[0] - a[0])
    u = u * u * (3 - 2 * u)
    return a[1] + (b[1] - a[1]) * u


FD_REACH_R = [[1, [-0.75, 1.62, 0.92], 0.0], [24, [-0.75, 1.62, 0.92], 0.0], [36, [fd_edge(36) - 0.06, 1.24, 0.7], 1.0]] +              [[f, [round(fd_edge(f) - 0.06, 3), 1.24, 0.7], 1.0] for f in (44, 52, 60, 68)] +              [[74, [fd_edge(74) - 0.06, 1.25, 0.72], 1.0], [88, [-0.75, 1.62, 0.92], 0.0], [98, [-0.62, 1.6, 1.0], 0.0],
              [110, {"bone": "Head", "off": [0.0, -0.17, 0.08]}, 1.0], [118, {"bone": "Head", "off": [0.0, -0.17, 0.08]}, 1.0],
              [128, {"bone": "Head", "off": [0.0, -0.22, 0.17]}, 1.0], [148, [-0.6, 1.6, 1.08], 1.0], [180, [-0.6, 1.6, 1.07], 1.0]]
FD_REACH_L = [[1, [-0.35, 1.62, 0.92], 0.0], [24, [-0.35, 1.62, 0.92], 0.0], [36, [fd_edge(36) + 0.04, 1.08, 0.7], 1.0]] +              [[f, [round(fd_edge(f) + 0.04, 3), 1.08, 0.7], 1.0] for f in (44, 52, 60, 68)] +              [[74, [fd_edge(74) + 0.04, 1.1, 0.72], 1.0], [90, [-0.35, 1.62, 0.92], 0.0], [180, [-0.35, 1.62, 0.92], 0.0]]
# ev_cure_half: the thermometer's direction (held up to the window, then lowered) and the doctor's writing hand
CH_THERMO = [[1, [-1.0, 0.1, 0.25]], [80, [-1.0, 0.1, 0.25]], [96, [0.0, -0.3, -1.0]]]
CH_WRITE = [[1, [-0.15, 1.75, 0.95], 0.0], [86, [-0.15, 1.75, 0.95], 0.0], [100, [-0.32, 1.6, 1.1], 1.0]] +            [[100 + 6 * k, [round(-0.32 + 0.012 * k, 3), 1.6, 1.1 + (0.008 if k % 2 else 0.0)], 1.0] for k in range(1, 11)]
HOOK = 2.25
HAMMOCKS = [(-0.85, 0.3, 1.5), (-1.6, 1.1, 1.62), (0.85, 0.9, 1.55), (1.6, 0.1, 1.62), (-0.85, 2.9, 1.5), (0.85, 3.5, 1.55),
            (-1.6, 3.7, 1.62), (1.6, 2.7, 1.62), (-0.85, 5.5, 1.5), (0.85, 6.0, 1.55)]


def in_hammock(i, yaw, clips, frames=150, **kw):
    x, y, zb = HAMMOCKS[i]
    d = {"clips": clips, "pos": [x, y, zb - 0.2], "yaw": yaw, "path": hold_sway(x, HOOK, frames, z_man=zb - 0.2), "path_linear": True}
    d.update(kw)
    return d


EVENTS = {
    # 1. the first case abroad: a troopship's troop deck rolling in a swell, men in hammocks, one coughing
    "ev_spread": event("TROOPSHIP", "NOV 1918", "trench_dread",
                       set="ev_hold", set_opts={"roll": HOLD_ROLL, "hammocks": [list(h) for i, h in enumerate(HAMMOCKS) if i != 2], "hung_bags": [[0.0, 2.2], [-0.4, 4.8]]},
                       clips=[{"clip": "Cough_While_Sleeping", "from": 0, "to": 40, "loops": 4, "speed": 0.85}],
                       pos=[HAMMOCKS[0][0], HAMMOCKS[0][1], HAMMOCKS[0][2] - 0.2], yaw=0,
                       path=hold_sway(HAMMOCKS[0][0], HOOK, 150, z_man=HAMMOCKS[0][2] - 0.2), path_linear=True,
                       # coughing, he turns his head and shoulders over toward the gangway, then rolls back
                       pose_add=[{"bones": ["Head"], "axis": "y", "keys": [[1, 25], [46, 25], [66, -32], [112, -32], [134, 18], [150, 18]]},
                                 {"bones": ["Spine02", "Spine01"], "axis": "y", "keys": [[1, 0], [46, 0], [68, -22], [112, -22], [136, 4], [150, 4]]}],
                       extras=[in_hammock(1, 180, [dict(SLEEP, speed=0.25)]), in_hammock(4, 180, [dict(SLEEP, speed=0.22)]),
                               in_hammock(5, 0, [dict(SLEEP, speed=0.2)]), in_hammock(3, 0, [dict(SLEEP, speed=0.23)]),
                               {"clips": [dict(SIT)], "pos": [0.83, 1.9, 0.0], "yaw": 90, "ride": True}],
                       cam=cam([0.25, -1.9, 2.05], [-0.7, 0.8, 1.5], 28, shake=0.006, rshake=0.01, seed=201),
                       audio={"bed": "evf_bed_hold", "bed_db": -17, "cues": [["cough_m1|cough_m2", "events", 0, "peak", 0.06],
                                                                          ["evf_creak", 20, -9], ["evf_creak", 112, -11]]},
                       film={"violence": 0.2}),
    # 2. a new disease identified: a doctor in a lab tent at night, the microscope, a slide held to the lamp, the case
    # ledger; the insert shows him underline NOT INFLUENZA
    "ev_discovered": event("THE DOCTOR", "DEC 1918", "trench_dread", frames=205,
                           set="ev_tentlab", set_opts={"mic": [0.0, -0.22], "ledger": [-0.34, -0.38], "pen_woff": [0, 0, -0.025], "lamp": [0.6, -0.24], "cot": [-0.5, 2.1], "mask": True, "mic_body": "black", "lamp_e": 100.0,
                                                             "underline_frames": [172, 186]}, ev_caps={"patient": {}},
                           clips=[dict(SIT, **{"from": 40, "to": 46, "speed": 0.03})], pos=[-0.21, -0.12, 0.03], yaw=0,
                           pose_add=[{"bones": ["Spine02", "Spine01", "Spine"], "axis": "x", "keys": [[1, 16], [54, 16], [68, 0], [120, 0], [136, 8], [205, 8]]},
                                     {"bones": ["Head"], "axis": "x", "keys": [[1, 18], [54, 18], [68, -14], [120, -14], [136, 22], [205, 22]]},
                                     {"bones": ["Head"], "axis": "y", "keys": [[1, 0], [58, 0], [72, 40], [118, 40], [134, -12], [205, -12]]}],
                           reach=[{"keys": [[1, [-0.09, -0.13, 0.9], 1.0], [52, [-0.09, -0.13, 0.9], 1.0], [64, [-0.2, 0.05, 0.62], 0.0],
                                            [126, [-0.2, 0.05, 0.62], 0.0], [140, [-0.38, -0.31, 0.77], 1.0], [162, [-0.43, -0.32, 0.77], 1.0],
                                            [172, [-0.34, -0.27, 0.77], 1.0], [186, [-0.56, -0.27, 0.77], 1.0], [189, [-0.57, -0.26, 0.8], 1.0],
                                            [199, [-0.2, 0.05, 0.62], 0.0]],
                                   "jitter": 0.006},
                                  {"bone": "LeftForeArm", "keys": [[52, [0.2, 0.05, 0.62], 0.0], [62, [0.07, -0.19, 0.86], 1.0],
                                                                  [76, [0.38, -0.26, 1.02], 1.0], [116, [0.39, -0.26, 1.03], 1.0],
                                                                  [126, [0.07, -0.19, 0.86], 1.0], [136, [0.2, 0.05, 0.62], 0.0]],
                                   "jitter": 0.004}],
                           cam=cam([-0.25, -1.45, 1.16], [0.2, -0.15, 0.98], [[0, 30], [4.0, 33], [5.48, 33], [5.5, 50]], shake=0.005, rshake=0.008, seed=202,
                                   pos_keys=[[0, [-0.25, -1.45, 1.16]], [5.48, [-0.22, -1.36, 1.15]], [5.5, [-0.47, -0.24, 1.32]], [6.9, [-0.47, -0.245, 1.31]]],
                                   target_keys=[[0, [0.2, -0.15, 0.98]], [5.48, [0.18, -0.17, 0.97]], [5.5, [-0.48, -0.37, 0.72]], [6.9, [-0.485, -0.37, 0.72]]]),
                           extras=[{"clips": [{"clip": "Cough_While_Sleeping", "from": 0, "to": 40, "loops": 5, "speed": 0.6}],
                                    "pos": [-0.5, 1.95, 0.43], "yaw": 0}],
                           audio={"bed": "evf_bed_tent", "bed_db": -9, "cues": [["cough_bed", 30, -14], ["evf_glass_clink", 62, -8],
                                                                                ["cough_bed", 110, -15], ["evf_pen_scratch", 142, -6],
                                                                                ["evf_pen_scratch", 172, -2]]},
                           film={"violence": 0.1, "tint": "amber"}),
    # 3. borders closed: the road to the harbour barred in the morning fog, the QUARANTINE board, the yellow flag; a
    # sentry paces across with his rifle slung, a soldier waits on the far side of the pole
    "ev_lockdown": event("QUARANTINE", "JAN 1919", "trench_dread", frames=160,
                         set="ev_checkpoint", set_opts={"box": [-3.45, 1.3], "sign": [1.25, 0.4], "flag": [-1.2, 2.8]},
                         clips=[WALK_M], pos=[-2.75, 0.95, 0.0], yaw=90, path=[[1, [0.0, 0.0, 0.0]], [160, [5.3, 0.0, 0.0]]], path_linear=True,
                         props={"breath": {"every": 28, "count": 9, "start": 12}},
                         extras=[{"clips": [STAND], "pos": [-0.55, 3.0, 0.0], "yaw": -8,
                                  "pose_add": [{"bones": ["Head"], "axis": "y", "keys": [[1, 30], [60, 30], [100, -10], [160, -35]]}]}],
                         cam=cam([0.45, -2.7, 1.5], [0.15, 2.0, 1.3], [[0, 28], [5.3, 31]], shake=0.006, rshake=0.01, seed=203,
                                 pos_end=[0.4, -2.3, 1.48]),
                         audio={"bed": "evf_bed_harbour", "bed_db": -13, "cues": [["boot_step", f, -9] for f in (8, 29, 49, 70, 91, 111, 132, 152)]
                                + [["evf_steamer_horn", 64, -8]]},
                         film={"violence": 0.05}),
    # 4. work on a cure: a serum laboratory by day, a doctor holds a flask up to the window light and swirls it; white
    # mice in their cage, the chalkboard, an assistant at the sink
    "ev_research": event("SERUM LAB", "FEB 1919", "trench_lament", frames=150,
                         set="ev_serumlab", set_opts={"win_e": 1.5, "sun": 1300.0, "sky": 140.0, "haze": 0.008, "fill": 80.0},
                         ev_caps={"patient": {}, "extra0": {}},
                         clips=[dict(STAND, speed=0.12)], pos=[-0.05, 0.32, 0.0], yaw=0,
                         pose_add=[{"bones": ["Head"], "axis": "y", "keys": [[1, -10], [18, -10], [32, -38], [128, -38], [142, -5]]},
                                   {"bones": ["Head"], "axis": "x", "keys": [[1, 22], [18, 22], [32, -8], [128, -8], [142, 10]]}],
                         reach=[{"keys": [[1, [-0.3, -0.18, 1.0], 1.0], [8, [-0.3, -0.18, 1.0], 1.0], [30, [-0.36, -0.08, 1.42], 1.0],
                                          [126, [-0.37, -0.08, 1.43], 1.0], [146, [-0.3, -0.15, 1.15], 1.0]], "jitter": 0.012},
                                {"bone": "LeftForeArm", "keys": [[1, [0.27, -0.1, 0.95], 1.0], [150, [0.27, -0.1, 0.95], 1.0]], "jitter": 0.003}],
                         extras=[{"clips": [dict(STAND, speed=0.1)], "pos": [1.9, 1.75, 0.0], "yaw": 180,
                                  "pose_add": [{"bones": ["Head"], "axis": "x", "keys": [[1, 25], [150, 25]]}]}],
                         cam=cam([1.3, -2.25, 1.5], [-0.3, 0.3, 1.3], [[0, 28], [5.0, 32]], shake=0.005, rshake=0.008, seed=204),
                         audio={"bed": "evf_bed_lab", "bed_db": -11, "cues": [["evf_glass_clink", 6, -6], ["evf_glass_clink", 64, -10],
                                                                              ["evf_glass_clink", 112, -12]]},
                         film={"violence": 0.05}),
    # 5. hospitals overwhelmed: a parish church full of camp beds, men coughing under grey blankets; a masked orderly
    # walks down the aisle toward us with a lantern, the altar window bright behind him
    "ev_hospitals": event("SICK WARD", "MAR 1919", "trench_lament", frames=150,
                          set="ev_church", set_opts={"beds": CHURCH_BEDS}, ev_caps={"patient": {}},
                          clips=[WALK_M], pos=[0.0, 8.3, 0.0], yaw=0, path=[[1, [0.0, 0.0, 0.0]], [150, [0.0, -4.9, 0.0]]], path_linear=True,
                          extras=[ward_man(-1.35, 1.0, 90, COUGH_LIE), ward_man(1.35, 1.0, -90, dict(SLEEP, speed=0.2)),
                                  ward_man(-1.35, 2.0, 90, dict(SLEEP, speed=0.22)), ward_man(1.35, 2.0, -90, dict(COUGH_LIE, speed=0.7)),
                                  ward_man(-1.35, 4.0, 90, dict(COUGH_LIE, speed=0.6)), ward_man(1.35, 4.0, -90, dict(SLEEP, speed=0.18))],
                          cam=cam([0.35, -1.25, 1.25], [0.0, 6.0, 1.3], [[0, 30], [5.0, 33]], shake=0.005, rshake=0.008, seed=205, follow=0.25),
                          audio={"bed": "evf_bed_ward", "bed_db": -12, "cues": [["cough_bed", 14, -7], ["cough_m1", 50, -10], ["groan_m", 72, -15],
                                                                                ["cough_bed", 90, -8], ["cough_m2", 122, -8]]
                                 + [["boot_step", f, -13] for f in (10, 31, 51, 72, 93, 113, 134)]},
                          film={"violence": 0.1}),
    # 6. order breaks down: a demobilisation camp riot at night (March 1919), huts burning, a man shouting at the fire,
    # men running across the mud road, a flare drifting down
    "ev_anarchy": event("CAMP RIOT", "MAR 1919", "trench_dread", frames=150,
                        set="ev_riot", set_opts={"cards": True},
                        clips=[{"clip": "Zombie_Scream", "src": "office_lib0.glb", "from": 0, "to": 84, "loops": 2, "speed": 1.1}],
                        pos=[0.35, 1.7, 0.0], yaw=150,
                        extras=[{"clips": [dict(WALK_M, speed=1.0, loops=12)], "pos": [-3.2, 4.2, 0.0], "yaw": 90,
                                 "path": [[1, [0.0, 0.0, 0.0]], [150, [8.2, 0.0, 0.0]]], "path_linear": True},
                                {"clips": [dict(WALK_M, speed=1.0, loops=12)], "pos": [4.4, 2.9, 0.0], "yaw": -90,
                                 "path": [[1, [0.0, 0.0, 0.0]], [40, [0.0, 0.0, 0.0]], [150, [-6.0, 0.0, 0.0]]], "path_linear": True},
                                {"clips": [dict(STAND, speed=0.15)], "pos": [1.9, 4.2, 0.0], "yaw": 160},
                                {"clips": [dict(STAND, speed=0.12)], "pos": [1.2, 4.9, 0.0], "yaw": -170},
                                {"clips": [{"clip": "Zombie_Scream", "src": "office_lib0.glb", "from": 20, "to": 84, "loops": 3, "speed": 1.3}],
                                 "pos": [-1.4, 6.6, 0.0], "yaw": 200}],
                        cam=cam([-1.2, -2.6, 1.55], [1.2, 4.5, 1.6], [[0, 28], [5.0, 31]], shake=0.013, rshake=0.022, seed=206),
                        audio={"bed": "evf_bed_riot", "bed_db": -18, "cues": [["flare_pop", 8, -8], ["evf_crowd_roar", 24, -5],
                                                                              ["evf_whistle", 66, -9], ["glass_smash", 98, -6],
                                                                              ["evf_crowd_roar", 118, -6]]},
                        film={"violence": 0.45, "tint": "fire", "dark": True}),
    # 7. governments collapse: a brigade headquarters abandoned in a chateau, the staff map on the wall, papers blown
    # across the floor, the field telephone ringing unanswered, the Morse key clicking by itself; nobody comes
    "ev_collapse": event("HEADQUARTERS", "APR 1919", "trench_dread", frames=185,
                         set="ev_hq", set_opts={"presses": HQ_PRESSES, "rings": [[6, 52]], "key_s": 1.6, "win_e": 1.2},
                         clips=[dict(STAND, speed=0.1)], pos=[0.0, 2.7, 0.0], yaw=0, show=[[0, 0]],
                         props={"dust": {"count": 40, "box": [-2.0, 1.5, -1.0, 2.0, 0.3, 2.6]}},
                         cam=cam([1.4, -2.2, 1.6], [0.0, 1.5, 1.3], [[0, 28], [6.0, 42]], shake=0.004, rshake=0.006, seed=207,
                                 pos_keys=[[0, [1.4, -2.2, 1.6]], [6.0, [0.8, -0.2, 1.18]]],
                                 target_keys=[[0, [-0.3, 1.0, 1.1]], [1.8, [-0.3, 0.9, 1.0]], [3.0, [0.2, 1.3, 1.2]], [6.0, [0.52, 0.66, 0.84]]]),
                         audio={"bed": "evf_bed_hq", "bed_db": -14, "cues": [["evf_phone_ring", 6, -3]]
                                + [["evf_key_click", a, -5] for a, b in HQ_PRESSES]},
                         film={"violence": 0.05}),
    # 8. the dead outnumber the gravediggers: a new cemetery in the rain, rows of fresh crosses, coffins stacked under a
    # tarpaulin, a soldier digging the next grave
    "ev_graves": event("GRAVEDIGGERS", "JUN 1919", "trench_lament", frames=150,
                       set="ev_graves", set_opts={"tosses": [c + 34 for c in DIG_CYCLES], "wet": True, "sky_e": 1.8, "mist": 0.022, "ambient": 0.6, "far_mist": [6.5, 0.085],
                                                  "rain_style": {"col": [0.42, 0.43, 0.45], "alpha": 0.75, "len": 2.0, "thick": 2.0},
                                                  "heap": [0.6, [0.72, 1.3, 0.42]], "lights": [[0.1, 1.5, 1.3, 70]],
                                                  "spade": {"length": 0.74, "blade": [0.17, 0.24], "wood_col": [0.2, 0.13, 0.07], "steel_col": [0.09, 0.09, 0.095]}},
                       clips=[dict(STAND, speed=0.1)], pos=[0.4, 2.08, -1.15], yaw=0,
                       pose_add=[{"bones": ["Spine02", "Spine01", "Spine"], "axis": "x", "keys": dig_keys([10, 20, 8, 4, 10])},
                                 {"bones": ["Spine02"], "axis": "y", "keys": dig_keys([0, 0, 6, 22, 0])},
                                 {"bones": ["Head"], "axis": "x", "keys": dig_keys([20, 26, 12, 6, 20])}],
                       reach=[{"keys": dig_reach([[0.3, 1.8, -0.1], [0.32, 1.74, -0.3], [0.36, 1.88, 0.08], [0.56, 1.98, 0.3], [0.3, 1.8, -0.1]]),
                               "jitter": 0.004},
                              {"bone": "LeftForeArm", "keys": dig_reach([[0.48, 1.7, -0.4], [0.5, 1.64, -0.62], [0.58, 1.8, -0.14],
                                                                        [0.84, 1.94, 0.22], [0.48, 1.7, -0.4]]), "jitter": 0.004}],
                       extras=[{"clips": [dict(STAND, speed=0.08)], "pos": [-0.7, 3.3, 0.0], "yaw": -35,
                                "pose_add": [{"bones": ["Head"], "axis": "x", "keys": [[1, 32], [150, 32]]}]}],
                       cam=cam([-0.85, -0.75, 1.65], [0.4, 2.1, 0.12], [[0, 30], [5.0, 33]], shake=0.006, rshake=0.01, seed=208,
                               pos_end=[-0.75, -0.55, 1.6]),
                       audio={"bed": "evf_bed_graves", "bed_db": -8, "cues": [["evf_shovel", c + 10, -4] for c in DIG_CYCLES]
                              + [["squelch", c + 46, -14] for c in DIG_CYCLES]},
                       film={"violence": 0.1}),
    # 9. a cure: inoculation at a camp aid post on a fine morning; an orderly checks the big glass syringe, then gives
    # the seated man his injection in the bared arm while the queue waits in the sun
    "ev_cure": event("THE SERUM", "SEP 1919", "trench_lament", frames=150,
                     set="ev_inoculation", set_opts={"aim": INOC_AIM, "plunge": [58, 84]},
                     ev_caps={w: {} for w in ("patient", "extra0", "extra1", "extra2", "extra3", "extra4", "extra5")},
                     clips=[dict(STAND, speed=0.1)], pos=[-0.56, 1.66, 0.0], yaw=90,
                     pose_add=[{"bones": ["Spine02", "Spine01", "Spine"], "axis": "x", "keys": [[1, 2], [24, 2], [44, 11], [96, 11], [116, 2]]},
                               {"bones": ["Head"], "axis": "x", "keys": [[1, -6], [22, -6], [40, 22], [98, 22], [118, 6]]}],
                     reach=[{"keys": INOC_REACH, "jitter": 0.004}],
                     extras=[{"clips": [dict(SIT, **{"from": 40, "to": 46, "speed": 0.03})], "pos": [-0.153, 1.372, 0.02], "yaw": -20,
                              "pose_add": [{"bones": ["Head"], "axis": "y", "keys": [[1, 0], [36, 0], [50, 40], [96, 40], [116, 0]]}]},
                             {"clips": [dict(STAND, speed=0.11)], "pos": [0.95, 3.0, 0.0], "yaw": -40},
                             {"clips": [dict(STAND, speed=0.09)], "pos": [1.45, 4.0, 0.0], "yaw": -30},
                             {"clips": [dict(STAND, speed=0.12)], "pos": [2.0, 5.0, 0.0], "yaw": -45},
                             {"clips": [dict(STAND, speed=0.1)], "pos": [2.55, 6.0, 0.0], "yaw": -20},
                             {"clips": [dict(STAND, speed=0.08)], "pos": [3.15, 7.0, 0.0], "yaw": -35}],
                     cam=cam([0.5, -1.7, 1.5], [-0.15, 1.9, 1.15], [[0, 28], [5.0, 34]], shake=0.004, rshake=0.006, seed=209,
                             pos_end=[0.2, -0.8, 1.32]),
                     audio={"bed": "evf_bed_camp", "bed_db": -22, "cues": [["evf_tray_clink", 4, -12], ["evf_tray_clink", 132, -14]]},
                     light_scale=1.0, film={"violence": 0.05}),
    # 10. the end: the last trench at dawn with nobody in it, a gramophone on the fire step winding down, letters in the
    # mud, a rat on the duckboards; the film burns through in the gate
    "ev_extinction": event("THE END", "DEC 1919", "trench_lament", frames=190,
                           set="ev_lasttrench", set_opts={"full_until": 68, "stop_at": 176},
                           clips=[dict(STAND, speed=0.1)], pos=[0.0, 5.0, 0.0], yaw=0, show=[[0, 0]],
                           props={"rats": {"scale": 2.2, "paths": [{"pts": [[-0.82, 1.05, 0.0], [-0.38, 1.12, 0.05], [0.36, 1.35, 0.05], [0.46, 1.42, 0.0],
                                                                            [0.44, 1.78, 0.0]],
                                                                    "start": 64, "speed": 1.35, "scale": 1.0, "after": "sit", "before": "hide"}]}},
                           cam=cam([-0.25, -2.2, 1.15], [0.35, 3.0, 0.75], [[0, 28], [6.3, 36]], shake=0.003, rshake=0.005, seed=210,
                                   pos_keys=[[0, [-0.25, -2.2, 1.15]], [6.3, [-0.05, 0.35, 1.28]]],
                                   target_keys=[[0, [0.2, 3.5, 0.8]], [2.5, [0.1, 2.0, 0.4]], [6.3, [0.62, 2.2, 0.86]]]),
                           audio={"bed": "evf_bed_street", "bed_db": -17, "cues": [["evf_wind_down", 1, -5], ["evf_rat_skitter", 64, -8]]},
                           film={"violence": 0.0, "end_burn": True}),
    # 11. the first death: a farmhouse kitchen turned aid post at night, embers in the hearth, a lantern on the table; the
    # orderly draws the blanket up over the dead man's face, straightens, and takes off his cap
    "ev_first_death": event("THE FIRST", "NOV 1918", "trench_lament", frames=180,
                            set="ev_farmhouse", set_opts={"draw": FD_DRAW, "cap_off": 118, "lights": [[-0.3, -0.4, 1.8, 50]], "thick": 0.25},
                            ev_caps={"patient": {}},
                            clips=[dict(STAND, speed=0.08)], pos=[-0.55, 1.85, 0.0], yaw=0,
                            pose_add=[{"bones": ["Spine02", "Spine01", "Spine"], "axis": "x", "keys": [[1, 6], [26, 6], [40, 16], [72, 16], [88, 3], [180, 3]]},
                                      {"bones": ["Head"], "axis": "x", "keys": [[1, 28], [26, 28], [40, 34], [74, 34], [92, 14], [112, 4], [140, 30], [180, 32]]}],
                            reach=[{"keys": FD_REACH_R, "jitter": 0.003}, {"bone": "LeftForeArm", "keys": FD_REACH_L, "jitter": 0.003}],
                            extras=[{"clips": [dict(COUGH_LIE, speed=0.01)], "pos": [-0.15, 1.0, 0.3], "yaw": 90}],
                            cam=cam([-0.15, -1.3, 1.08], [-0.45, 1.6, 1.08], [[0, 29], [6.0, 32]], shake=0.003, rshake=0.005, seed=211,
                                    pos_end=[-0.2, -0.95, 1.1]),
                            audio={"bed": "evf_bed_night", "bed_db": -24, "cues": []},
                            film={"violence": 0.0, "tint": "amber"}),
    # 12. everyone infected, the last port: a lighthouse lamp room in fog at night, the lens turning and its beams
    # sweeping the fog; the keeper at the glass coughs as a steamer's lights come in toward the island
    "ev_all_infected": event("LAST PORT", "JUL 1919", "trench_dread", frames=165,
                             set="ev_lighthouse", set_opts={"beam_phase": -36, "period": 7.0, "fresnel": True, "sea_z": -6.5, "sea_col": [0.3, 0.32, 0.34],
                                                            "fog": 0.012, "sea_e": 0.42, "beam_tilt": 5.0, "beam_out": 2.1, "haze": 0, "fog_box": [80.0, 40.0], "clip_end": 150.0,
                                                            "steamer": {"v2": True, "scale": 1.3, "glow": 5000.0, "path": [[1, [19.8, 39.9]], [165, [28.8, 33.6]]],
                                                                        "lights": [[1, 0.7], [165, 1.0]]},
                                                            "lights": [[0.4, 0.2, 1.7, 25]]},
                             ev_caps={"patient": {"color": [0.05, 0.06, 0.09]}},
                             clips=[dict(COUGH, speed=0.85)], pos=[0.6, 1.2, 0.0], yaw=150,
                             props={"breath": {"every": 40, "count": 6, "start": 20}},
                             cam=cam([-1.35, 0.15, 1.55], [1.08, 1.92, 1.3], [[0, 26], [5.5, 29]], shake=0.003, rshake=0.005, seed=212,
                                     pos_end=[-1.2, 0.25, 1.55]),
                             audio={"bed": "evf_bed_island", "bed_db": -20, "cues": [["evf_ticks", 1, -18], ["evf_steamer_horn", 100, -7], ["cough_m1", 19, -6],
                                                                                    ["cough_m2", 48, -8], ["cough_m1", 72, -9], ["cough_m2", 135, -6]]},
                             film={"violence": 0.05, "dark": True}),
    # 13. half cured, the volunteers: a village schoolroom on a bright morning, the second serum trial; the doctor in his
    # white coat holds a thermometer up to the window light, nods, and writes the reading in the register while the
    # next men wait by the stacked desks
    "ev_cure_half": event("VOLUNTEERS", "AUG 1919", "trench_lament", frames=165,
                          set="ev_schoolroom", set_opts={"high_desk": [-0.38, 1.62, 1.0], "reg_yaw": 180, "thermo_aim": CH_THERMO,
                                                         "chairs": [[0.78, 1.32, -133]], "sun": 7.5},
                          ev_hair=["patient"], ev_hair_opts={"frac": 0.52, "wmin": 0.25, "reshape": True}, ev_caps={w: {} for w in ("extra0", "extra1", "extra2", "extra3")}, ev_coat={"patient": [0.42, 0.415, 0.395]},
                          clips=[dict(STAND, speed=0.1)], pos=[0.1, 1.95, 0.0], yaw=-15,
                          pose_add=[{"bones": ["Head"], "axis": "x", "keys": [[1, -6], [58, -6], [64, 12], [69, -2], [74, 12], [80, 0], [96, 24], [165, 26]]},
                                    {"bones": ["Head"], "axis": "y", "keys": [[1, 14], [84, 14], [100, -20], [165, -20]]},
                                    {"bones": ["Spine02", "Spine01"], "axis": "x", "keys": [[1, 0], [86, 0], [102, 10], [165, 10]]},
                                    {"bones": ["Spine02", "Spine01"], "axis": "y", "keys": [[1, 0], [86, 0], [102, -12], [165, -12]]}],
                          reach=[{"bone": "LeftForeArm", "keys": [[1, [0.24, 1.66, 1.48], 1.0], [80, [0.25, 1.66, 1.5], 1.0], [96, [0.3, 1.8, 0.95], 0.0]],
                                  "jitter": 0.006},
                                 {"keys": CH_WRITE, "jitter": 0.003}],
                          extras=[{"clips": [dict(SIT, **{"from": 40, "to": 46, "speed": 0.03})], "pos": [0.644, 1.735, 0.02], "yaw": -133,
                                   "pose_add": [{"bones": ["Head"], "axis": "x", "keys": [[1, -8], [165, -8]]}]},
                                  {"clips": [dict(STAND, speed=0.09)], "pos": [1.25, 2.85, 0.0], "yaw": -120},
                                  {"clips": [dict(STAND, speed=0.11)], "pos": [1.55, 3.4, 0.0], "yaw": -130},
                                  {"clips": [dict(STAND, speed=0.1)], "pos": [1.0, 3.55, 0.0], "yaw": -150}],
                          cam=cam([-0.7, -1.5, 1.5], [0.2, 2.0, 1.3], [[0, 30], [5.5, 33]], shake=0.003, rshake=0.005, seed=213,
                                  pos_end=[-0.55, -0.95, 1.48]),
                          audio={"bed": "evf_bed_school", "bed_db": -11, "cues": [["evf_pen_scratch", 104, -8]]},
                          light_scale=1.0, film={"violence": 0.0}),
    # 14. half the world dead, empty streets: a market town at dawn with nobody in it, shops shut, notices peeling off a
    # wall, a cart left in the road, mist in the street and the church bell tolling at the far end
    "ev_half_dead": event("EMPTY STREETS", "MAY 1919", "trench_dread", frames=170,
                          set="ev_street", set_opts={},
                          clips=[dict(STAND, speed=0.1)], pos=[0.0, 20.0, 0.0], yaw=0, show=[[0, 0]],
                          cam=cam([0.4, -4.0, 1.55], [-3.4, -2.4, 1.5], [[0, 30], [5.7, 28]], shake=0.003, rshake=0.005, seed=214,
                                  pos_keys=[[0, [0.4, -4.0, 1.55]], [1.4, [0.5, -3.8, 1.55]], [5.7, [1.1, -0.6, 1.6]]],
                                  target_keys=[[0, [-3.4, -2.5, 1.45]], [1.4, [-3.4, -2.3, 1.5]], [3.6, [0.0, 16.0, 2.6]], [5.7, [-0.2, 20.0, 3.2]]]),
                          audio={"bed": "evf_bed_street", "bed_db": -16, "cues": [["evf_bell_toll", 4, -5]]},
                          film={"violence": 0.0}),
}


# output trim (dB) so each event film's mix lands near -18 LUFS (film.py normalises to -20 dBFS RMS, which reads quieter
# for these beds); measured with ffmpeg ebur128 on the encoded reels
EV_TRIM = {"ev_spread": 2.1, "ev_discovered": 1.5, "ev_lockdown": 2.4, "ev_research": 1.9, "ev_hospitals": 2.1, "ev_anarchy": 1.4,
           "ev_collapse": 1.2, "ev_graves": 3.4, "ev_cure": -0.3, "ev_extinction": 1.2, "ev_first_death": 0.8, "ev_all_infected": 1.8,
           "ev_cure_half": 2.1, "ev_half_dead": 1.6}


def source_glb(t):
    """The soldier's own Meshy clips live in soldier_lib0.glb; others come from the patient glb the modern tape used."""
    clips = {c["clip"] for c in t["clips"]}
    if clips <= NATIVE:
        return None
    return t["glb"]


def main():
    # lowpoly: PS1 treatment so the Meshy soldier matches the patients (he keeps his own generated helmet)
    out = {"fps": 30, "res": [320, 240], "frames_dir": "frames_1919", "tapes": {},
           "lowpoly": {"ratio": 0.38, "tex": 128, "levels": 16},
           # polish pass: no glowing droplets or dust (fireflies under the film exposure), clean earth walls (no polka dots),
           # dark mould on the dugout timbers
           "particle_emit": 0.0, "dust_emit": 0.35,
           "tex_sub": {"earth_wall.png": "earth_wall2.png", "earth_snow.png": "earth_snow2.png", "sand_wall.png": "sand_wall2.png",
                       "fungus_timber.png": "mould.png"}}
    for tid, f in FILMS.items():
        if tid in FULL:
            out["tapes"][tid] = copy.deepcopy(FULL[tid])
            continue
        src = copy.deepcopy(SRC_SPEC["tapes"][tid])
        t = {"char": "soldier", "glb": "soldier_lib0.glb", "frames": src["frames"], "clips": src["clips"]}
        rf = source_glb(src)
        if rf:
            t["retarget_from"] = rf
        for k in ("sway", "inplace", "shiver"):
            if k in src:
                t[k] = src[k]
        skin = copy.deepcopy(src.get("skin", {}))
        if skin:
            skin["skin_bones"] = ["Head", "neck", "LeftHand", "RightHand"]
            t["skin"] = skin
        fx = copy.deepcopy(src.get("fx", {}))
        if "fx_floor" in f:
            fx["floor_z"] = f["fx_floor"]
        if fx:
            t["fx"] = fx
        if f.get("shiver_add"):
            t["shiver"] = 0.004
        t["set"] = f["set"]
        t["set_opts"] = f.get("set_opts", {})
        t["pos"] = f["pos"]
        t["yaw"] = f.get("yaw", 0)
        t["cam"] = f["cam"]
        t["audio"] = f["audio"]
        t["film"] = f["film"]
        if "props" in f:
            t["props"] = f["props"]
        t["light_scale"] = f.get("light_scale", 0.85)
        t["ambient_scale"] = f.get("ambient_scale", 0.7)
        out["tapes"][tid] = t
    # the shared Transmission / Abilities films follow the 30 symptom films (reels 31-43)
    for tid, t in SHARED.items():
        out["tapes"][tid] = copy.deepcopy(t)
    # the event films follow (reels 44-53)
    for tid, t in EVENTS.items():
        out["tapes"][tid] = copy.deepcopy(t)
        if tid in EV_TRIM:
            out["tapes"][tid]["audio"]["trim_db"] = EV_TRIM[tid]
    json.dump(out, open(os.path.join(HERE, "tapes_1919.json"), "w", encoding="utf-8"), indent=1)
    print(f"wrote {len(out['tapes'])} films; retargeted: {sum(1 for t in out['tapes'].values() if 'retarget_from' in t)}")


if __name__ == "__main__":
    main()
