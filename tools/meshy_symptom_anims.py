"""Fetch the patient animations for the symptom tapes (Meshy animation library + text-to-motion).

Usage:  python tools/meshy_symptom_anims.py <key-file> <meshy_dir> <out_dir> [lib|t2m|all] [only-key ...]
<meshy_dir> holds <char>_rig.json from tools/meshy_patients.py.
Library actions cost 3 credits each (batched up to 10 per request into one GLB, one clip per action).
Text-to-motion costs 3 (swift) or 10 (prime), plus 3 to retarget onto the rig.
Resumable: every finished request leaves a .glb in <out_dir> and is skipped next time.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request

ANIM = "https://api.meshy.ai/openapi/v1/animations"
T2M = "https://api.meshy.ai/openapi/v1/text-to-motion"

# Library actions per patient (action ids from GET /openapi/v1/animations/library)
LIBRARY = {
    "home": [36, 270, 268, 391, 372, 189],
    "gown": [33, 264, 48, 181, 420, 553, 31, 38, 562, 266, 267],
    "office": [339, 386, 188, 186],
}

# Custom motions: key -> (patient, mode, seconds, prompt)
MOTIONS = {
    "coughing": ("office", "swift", 5.0,
                 "A man stands and coughs violently several times, doubling over at the waist with each cough, covering his "
                 "mouth with his fist, then straightens up, breathing heavily."),
    "sneezing": ("office", "swift", 4.0,
                 "A man stands, tilts his head back and inhales sharply twice, then sneezes violently, his head and upper "
                 "body jerking hard forward, then he wipes his nose with the back of his hand."),
    "vomiting": ("office", "swift", 5.0,
                 "A man stands, suddenly clutches his stomach, bends forward at the waist with his hands on his knees and "
                 "vomits violently, heaving his whole body three times, then stays hunched over."),
    "diarrhoea": ("office", "swift", 4.0,
                  "A man walks forward quickly but hunched over, clutching his stomach with both arms, stumbling slightly "
                  "and wincing in pain."),
    "nausea": ("home", "swift", 5.0,
               "A woman stands swaying unsteadily, then hunches forward a little with one hand on her stomach and the other "
               "hand pressed over her mouth, swallowing hard."),
    "sweating": ("home", "swift", 5.0,
                 "An exhausted woman stands and wipes sweat from her forehead with the back of her hand, then fans her face "
                 "with her hand, breathing heavily."),
    "haemophilia": ("home", "swift", 5.0,
                    "A woman stands, tilts her head back and pinches her nose with one hand, then looks down at her other open "
                    "hand in alarm, then tilts her head back again."),
    "fever": ("home", "swift", 5.0,
              "A woman sits hunched forward with her arms wrapped tightly around her body, shivering and trembling all over, "
              "rocking slightly back and forth."),
    "pulm_oedema": ("gown", "swift", 5.0,
                    "A man sits upright gasping for air, clutching his chest with both hands, shoulders heaving as he "
                    "struggles to breathe, leaning forward."),
}


def call(method, url, key, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} on {method} {url}: {e.read().decode(errors='replace')[:400]}")


def wait(url, key, label):
    last = None
    while True:
        t = call("GET", url, key)
        msg = f"{t.get('status')} {t.get('progress', 0)}%"
        if msg != last:
            print(f"  {label}: {msg}", flush=True)
            last = msg
        if t.get("status") in ("SUCCEEDED", "FAILED", "CANCELED", "EXPIRED"):
            return t
        time.sleep(8)


def download(url, path):
    with urllib.request.urlopen(url, timeout=300) as r, open(path, "wb") as f:
        f.write(r.read())


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    mdir, out = sys.argv[2], sys.argv[3]
    what = sys.argv[4] if len(sys.argv) > 4 else "all"
    only = set(sys.argv[5:])
    os.makedirs(out, exist_ok=True)
    rig = {c: json.load(open(os.path.join(mdir, f"{c}_rig.json"), encoding="utf-8"))["id"] for c in ("gown", "home", "office")}

    jobs = []  # (label, out_glb, body)
    if what in ("lib", "all"):
        for c, ids in LIBRARY.items():
            for s in range(0, len(ids), 10):
                chunk = ids[s:s + 10]
                lab = f"{c}_lib{s // 10}"
                if only and lab not in only:
                    continue
                jobs.append((lab, os.path.join(out, lab + ".glb"), {"rig_task_id": rig[c], "action_ids": chunk}))

    motions = {}
    if what in ("t2m", "all"):
        for k, (c, mode, dur, prompt) in MOTIONS.items():
            if only and k not in only:
                continue
            glb = os.path.join(out, f"{c}_{k}.glb")
            if os.path.exists(glb):
                continue
            mjson = os.path.join(out, f"motion_{k}.json")
            if os.path.exists(mjson):
                motions[k] = json.load(open(mjson, encoding="utf-8"))
                continue
            tid = call("POST", T2M, key, {"prompt": prompt, "mode": mode, "duration": dur})["result"]
            print(f"{k}: motion {tid}", flush=True)
            motions[k] = {"id": tid, "pending": True}
        for k, m in motions.items():
            if m.get("pending"):
                t = wait(f"{T2M}/{m['id']}", key, f"{k} motion")
                if t.get("status") != "SUCCEEDED":
                    print(f"{k}: motion failed {t.get('task_error')}")
                    continue
                json.dump(t, open(os.path.join(out, f"motion_{k}.json"), "w", encoding="utf-8"), indent=1)
                motions[k] = t
            c = MOTIONS[k][0]
            jobs.append((f"{c}_{k}", os.path.join(out, f"{c}_{k}.glb"), {"rig_task_id": rig[c], "motion_task_id": motions[k]["id"]}))

    started = []
    for lab, glb, body in jobs:
        if os.path.exists(glb):
            print(f"{lab}: have it")
            continue
        tid = call("POST", ANIM, key, body)["result"]
        print(f"{lab}: animate {tid}", flush=True)
        started.append((lab, glb, tid, body))
    for lab, glb, tid, body in started:
        t = wait(f"{ANIM}/{tid}", key, lab)
        if t.get("status") != "SUCCEEDED":
            print(f"{lab}: FAILED {t.get('task_error')}")
            continue
        json.dump(t, open(glb[:-4] + ".json", "w", encoding="utf-8"), indent=1)
        download(t["result"]["animation_glb_url"], glb)
        print(f"{lab}: downloaded ({t.get('consumed_credits')} credits)", flush=True)
    print("ANIMS DONE")


if __name__ == "__main__":
    main()
