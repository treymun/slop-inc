"""Remove countries from the game and re-index every map layer that refers to them by number.

Usage: python tools/remove_countries.py id [id ...]
Afterwards rebuild the spread layers: python tools/build_spread_layers.py <nasa_dir> <ne_dir>

Updates: data/geo/world_regions.json (entries, indices, air/sea/land links), data/geo/blocs.json,
assets/map/world_region_id.png and world_hit_id.png (removed pixels become ocean), and deletes
assets/art/countries/<id>.jpg.
"""

import io
import json
import os
import sys

import numpy as np
from PIL import Image


def main():
    os.chdir(os.path.join(os.path.dirname(__file__), ".."))
    drop = set(sys.argv[1:])
    path = "data/geo/world_regions.json"
    doc = json.load(io.open(path, encoding="utf-8"))
    regs = doc["regions"]
    known = {r["id"] for r in regs}
    missing = drop - known
    if missing:
        raise SystemExit(f"unknown ids: {sorted(missing)}")

    lut = np.zeros(256, np.uint8)  # old pixel value (idx+1) -> new pixel value
    kept = []
    for old_i, r in enumerate(regs):
        if r["id"] in drop:
            continue
        lut[old_i + 1] = len(kept) + 1
        kept.append(r)
    for new_i, r in enumerate(kept):
        r["index"] = new_i
        for k in ("land_links", "sea_links", "air_links"):
            r[k] = [x for x in r[k] if x not in drop]
    doc["regions"] = kept
    io.open(path, "w", encoding="utf-8", newline="\n").write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")

    for img_path in ("assets/map/world_region_id.png", "assets/map/world_hit_id.png"):
        a = np.asarray(Image.open(img_path).convert("RGB")).copy()
        a[:, :, 0] = lut[a[:, :, 0]]
        Image.fromarray(a, "RGB").save(img_path)

    bpath = "data/geo/blocs.json"
    bdoc = json.load(io.open(bpath, encoding="utf-8"))
    for b in bdoc["blocs"]:
        b["members"] = [m for m in b["members"] if m not in drop]
        if b["lead"] in drop:
            raise SystemExit(f"bloc {b['id']} lead removed")
    io.open(bpath, "w", encoding="utf-8", newline="\n").write(json.dumps(bdoc, indent=2, ensure_ascii=False) + "\n")

    for cid in drop:
        for ext in (".jpg", ".jpg.import"):
            p = f"assets/art/countries/{cid}{ext}"
            if os.path.exists(p):
                os.remove(p)
    print(f"removed {len(drop)}; {len(kept)} countries remain")


if __name__ == "__main__":
    main()
