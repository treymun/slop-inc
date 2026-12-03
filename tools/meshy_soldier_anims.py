"""Animations for the 1919 trench tapes' soldier (Meshy): the same library actions the 30 symptom tapes use, plus the
existing text-to-motion clips retargeted onto the soldier's rig (no new motions are generated).

Usage:  python tools/meshy_soldier_anims.py <key-file> <meshy_dir> <anims_dir>
<meshy_dir> holds soldier_rig.json (tools/meshy_patients.py soldier); <anims_dir> holds motion_*.json from
tools/meshy_symptom_anims.py. Writes <anims_dir>/soldier_lib0..2.glb (one clip per action) and soldier_<motion>.glb.
Costs: library actions 3 credits each (21 actions), retargets 3 each (9). Resumable: existing .glb files are skipped.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshy_symptom_anims import ANIM, LIBRARY, MOTIONS, call, download, wait  # noqa: E402


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    mdir, out = sys.argv[2], sys.argv[3]
    rig = json.load(open(os.path.join(mdir, "soldier_rig.json"), encoding="utf-8"))["id"]
    ids = []
    for c in ("home", "gown", "office"):
        for a in LIBRARY[c]:
            if a not in ids:
                ids.append(a)
    jobs = []
    for s in range(0, len(ids), 10):
        jobs.append((f"soldier_lib{s // 10}", {"rig_task_id": rig, "action_ids": ids[s:s + 10]}))
    for k in MOTIONS:
        mj = os.path.join(out, f"motion_{k}.json")
        if not os.path.exists(mj):
            print(f"{k}: no motion task saved, skipped")
            continue
        jobs.append((f"soldier_{k}", {"rig_task_id": rig, "motion_task_id": json.load(open(mj, encoding="utf-8"))["id"]}))
    started = []
    for lab, body in jobs:
        glb = os.path.join(out, lab + ".glb")
        if os.path.exists(glb):
            print(f"{lab}: have it")
            continue
        tid = call("POST", ANIM, key, body)["result"]
        print(f"{lab}: animate {tid}", flush=True)
        started.append((lab, glb, tid))
    total = 0
    for lab, glb, tid in started:
        t = wait(f"{ANIM}/{tid}", key, lab)
        if t.get("status") != "SUCCEEDED":
            print(f"{lab}: FAILED {t.get('task_error')}")
            continue
        json.dump(t, open(glb[:-4] + ".json", "w", encoding="utf-8"), indent=1)
        download(t["result"]["animation_glb_url"], glb)
        total += int(t.get("consumed_credits") or 0)
        print(f"{lab}: downloaded ({t.get('consumed_credits')} credits)", flush=True)
    print(f"SOLDIER ANIMS DONE ({total} credits)")


if __name__ == "__main__":
    main()
