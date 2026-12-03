"""Generate, texture and rig the low-poly "patients" for the found-footage symptom tapes (Meshy API).

Usage:  python tools/meshy_patients.py <path-to-key-file> <out_dir> [names...]
The key is read from a file so it never lands in shell history or the repo.
Resumable: each stage writes <out_dir>/<name>_<stage>.json and is skipped when present.
Output per patient: <name>_rigged.glb (textured, rigged, A-pose) plus the rig task id in <name>_rig.json.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request

T3D = "https://api.meshy.ai/openapi/v2/text-to-3d"
RIG = "https://api.meshy.ai/openapi/v1/rigging"

PATIENTS = {
    # Hospital tapes
    "gown": {
        "prompt": "Low poly PS1 style 3D character, gaunt pale adult man wearing a thin pale blue hospital gown that ends at the "
                  "knees, bare arms and bare shins, white hospital wristband, grey socks, short messy dark hair, tired sunken "
                  "eyes, standing in A-pose, full body, 1990s game character",
        "texture": "faded pale blue cotton hospital gown with a small diamond print, pale sickly skin, dark circles under the eyes, "
                   "grey wool socks",
        "height": 1.78,
    },
    # Home-video tapes
    "home": {
        "prompt": "Low poly PS1 style 3D character, middle-aged woman with shoulder-length brown hair, wearing a beige knitted "
                  "cardigan over a long pale floral nightdress, pink slippers, tired face, standing in A-pose, full body, 1990s "
                  "game character",
        "texture": "beige knitted wool cardigan, pale floral cotton nightdress, pink fluffy slippers, tired pale skin",
        "height": 1.66,
    },
    # 1919 era tapes: a soldier in the trenches of the Great War
    "soldier": {
        "prompt": "Low poly PS1 style 3D character, young First World War British infantry soldier, khaki wool service tunic "
                  "with brass buttons and breast pockets, khaki wool trousers, puttees wrapped from ankle to knee, brown leather "
                  "ankle boots, leather webbing belt with ammunition pouches, round flat steel Brodie helmet, gaunt dirty face "
                  "with a thin moustache, standing in A-pose, full body, 1990s game character",
        "texture": "muddy faded khaki wool uniform, olive green puttees caked in mud, scuffed brown leather boots and webbing, "
                   "dull green painted steel helmet, pale dirty unshaven skin, dark mud stains on knees and sleeves",
        "height": 1.72,
    },
    # Workplace / public tapes
    "office": {
        "prompt": "Low poly PS1 style 3D character, balding middle-aged office worker man with a moustache, short-sleeved white "
                  "shirt, loose brown tie, grey slacks, black shoes, standing in A-pose, full body, 1990s game character",
        "texture": "slightly wrinkled white short-sleeved shirt, brown polyester tie, grey slacks, scuffed black shoes, "
                   "sweaty pale skin",
        "height": 1.76,
    },
}


def call(method, url, key, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} on {method} {url}: {e.read().decode(errors='replace')[:400]}")


def wait(url, key, label):
    last = None
    while True:
        t = call("GET", url, key)
        st = t.get("status")
        msg = f"{st} {t.get('progress', 0)}%"
        if msg != last:
            print(f"  {label}: {msg}", flush=True)
            last = msg
        if st in ("SUCCEEDED", "FAILED", "CANCELED", "EXPIRED"):
            return t
        time.sleep(10)


def download(url, path):
    with urllib.request.urlopen(url, timeout=300) as r, open(path, "wb") as f:
        f.write(r.read())


def stage_path(out, name, stage):
    return os.path.join(out, f"{name}_{stage}.json")


def load(out, name, stage):
    p = stage_path(out, name, stage)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def save(out, name, stage, task):
    json.dump(task, open(stage_path(out, name, stage), "w", encoding="utf-8"), indent=1)


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    out = sys.argv[2]
    names = sys.argv[3:] or list(PATIENTS.keys())
    os.makedirs(out, exist_ok=True)

    # 1. Previews (low-poly smart topology, A-pose), submitted together so they run in parallel
    pending = {}
    for n in names:
        if load(out, n, "preview"):
            continue
        p = PATIENTS[n]
        body = {"mode": "preview", "prompt": p["prompt"], "model_type": "smart-topology", "ai_model": "meshy-t2.5",
                "target_polycount": 7000, "pose_mode": "a-pose"}
        pending[n] = call("POST", T3D, key, body)["result"]
        print(f"{n}: preview {pending[n]}", flush=True)
    for n, tid in pending.items():
        t = wait(f"{T3D}/{tid}", key, f"{n} preview")
        if t["status"] != "SUCCEEDED":
            print(f"{n}: preview failed {t.get('task_error')}")
            continue
        save(out, n, "preview", t)

    # 2. Refine (texture)
    pending = {}
    for n in names:
        pv = load(out, n, "preview")
        if not pv or load(out, n, "refine"):
            continue
        body = {"mode": "refine", "preview_task_id": pv["id"], "enable_pbr": False, "texture_prompt": PATIENTS[n]["texture"]}
        pending[n] = call("POST", T3D, key, body)["result"]
        print(f"{n}: refine {pending[n]}", flush=True)
    for n, tid in pending.items():
        t = wait(f"{T3D}/{tid}", key, f"{n} refine")
        if t["status"] != "SUCCEEDED":
            print(f"{n}: refine failed {t.get('task_error')}")
            continue
        save(out, n, "refine", t)
        download(t["model_urls"]["glb"], os.path.join(out, f"{n}_textured.glb"))
        if t.get("thumbnail_url"):
            download(t["thumbnail_url"], os.path.join(out, f"{n}_thumb.png"))

    # 3. Rig
    pending = {}
    for n in names:
        rf = load(out, n, "refine")
        if not rf or load(out, n, "rig"):
            continue
        body = {"input_task_id": rf["id"], "height_meters": PATIENTS[n]["height"]}
        pending[n] = call("POST", RIG, key, body)["result"]
        print(f"{n}: rig {pending[n]}", flush=True)
    for n, tid in pending.items():
        t = wait(f"{RIG}/{tid}", key, f"{n} rig")
        if t["status"] != "SUCCEEDED":
            print(f"{n}: rig failed {t.get('task_error')}")
            continue
        save(out, n, "rig", t)
        res = t["result"]
        download(res["rigged_character_glb_url"], os.path.join(out, f"{n}_rigged.glb"))
        walk = (res.get("basic_animations") or {}).get("walking_glb_url")
        if walk:
            download(walk, os.path.join(out, f"{n}_walking.glb"))
        print(f"{n}: rigged, downloaded", flush=True)
    print("PATIENTS DONE")


if __name__ == "__main__":
    main()
