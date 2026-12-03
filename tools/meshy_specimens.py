"""Generate the three pathogen specimen models with the Meshy text-to-3D API.

Usage:  python tools/meshy_specimens.py <path-to-key-file> <out_dir>
The key is read from a file so it never lands in shell history or the repo.
Output: <out_dir>/<name>.glb plus <name>_task.json with the task metadata.
"""

import json
import os
import sys
import time
import urllib.request

API = "https://api.meshy.ai/openapi/v2/text-to-3d"

SPECIMENS = {
    "bacteria": (
        "A tight cluster of rod-shaped bacteria cells, smooth capsule bodies with subtle membrane wrinkles, "
        "thin whip-like flagella and short hair-like pili, scientific microbiology specimen model, isolated object"
    ),
    "virus": (
        "A single spherical virus particle densely covered in club-shaped protein spikes, detailed bumpy capsid surface, "
        "scientific virology specimen model, isolated object"
    ),
    "parasite": (
        "A parasitic flatworm specimen: a long segmented ribbon-like body coiled in a loose loop, with a small hooked "
        "head bearing suckers, smooth wet surface, scientific parasitology specimen model, isolated object"
    ),
    "prion": (
        "A cluster of misfolded prion proteins: twisted ribbon-like protein strands folded into tangled beta-sheet "
        "fibril aggregates, molecular biology specimen model, isolated object"
    ),
    "fungus": (
        "A fungal mould specimen: thin branching hyphae stalks rising from a mycelium mat, each topped with a round "
        "spore-bearing sporangium head, scientific mycology model, isolated object"
    ),
}


def call(method, url, key, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def wait(task_id, key, label):
    while True:
        t = call("GET", f"{API}/{task_id}", key)
        st = t.get("status")
        print(f"  {label}: {st} {t.get('progress', 0)}%", flush=True)
        if st in ("SUCCEEDED", "FAILED", "CANCELED", "EXPIRED"):
            return t
        time.sleep(15)


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)

    # Submit all previews first so they run in parallel
    previews = {}
    for name, prompt in SPECIMENS.items():
        if os.path.exists(os.path.join(out, f"{name}.glb")):
            print(f"{name}: already generated, skipping")
            continue
        r = call("POST", API, key, {
            "mode": "preview",
            "prompt": prompt,
            "art_style": "realistic",
            "should_remesh": True,
            "topology": "triangle",
            "target_polycount": 60000,
        })
        previews[name] = r["result"]
        print(f"{name}: preview task {r['result']}", flush=True)

    refines = {}
    for name, tid in previews.items():
        t = wait(tid, key, f"{name} preview")
        if t.get("status") != "SUCCEEDED":
            print(f"{name}: preview failed: {t.get('task_error')}")
            continue
        r = call("POST", API, key, {"mode": "refine", "preview_task_id": tid, "enable_pbr": True})
        refines[name] = r["result"]
        print(f"{name}: refine task {r['result']}", flush=True)

    for name, tid in refines.items():
        t = wait(tid, key, f"{name} refine")
        if t.get("status") != "SUCCEEDED":
            print(f"{name}: refine failed: {t.get('task_error')}")
            continue
        glb = t["model_urls"]["glb"]
        urllib.request.urlretrieve(glb, os.path.join(out, f"{name}.glb"))
        json.dump({k: t.get(k) for k in ("id", "prompt", "status", "created_at", "finished_at")},
                  open(os.path.join(out, f"{name}_task.json"), "w"), indent=2)
        print(f"{name}: downloaded", flush=True)
    print("MESHY DONE", flush=True)


if __name__ == "__main__":
    main()
