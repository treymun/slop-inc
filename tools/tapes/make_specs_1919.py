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
    json.dump(out, open(os.path.join(HERE, "tapes_1919.json"), "w", encoding="utf-8"), indent=1)
    print(f"wrote {len(out['tapes'])} films; retargeted: {sum(1 for t in out['tapes'].values() if 'retarget_from' in t)}")


if __name__ == "__main__":
    main()
