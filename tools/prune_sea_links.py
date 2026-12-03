"""Drops sea links that have no shipping lane (landlocked countries, Caspian-only coasts) from
data/geo/world_regions.json, and clears has_sea_hub for countries without a dock.

Run after tools/build_sea_lanes.py:  python tools/prune_sea_links.py
Ships only ever sail along a lane, so a sea link without one would put a ship on land.
"""

import json
import os


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    era = os.environ.get("ERA", "")  # ERA=era_1919 prunes an era's own map
    path = os.path.join("data/geo", era, "world_regions.json")
    data = json.load(open(path, encoding="utf-8"))
    sl = json.load(open(os.path.join("data/geo", era, "sea_lanes.json"), encoding="utf-8"))
    lanes, ports = sl["lanes"], sl["ports"]
    dropped = []
    for r in data["regions"]:
        keep = []
        for t in r.get("sea_links", []):
            key = "|".join(sorted((r["id"], t)))
            if key in lanes:
                keep.append(t)
            else:
                dropped.append(key)
        r["sea_links"] = keep
        if r["id"] not in ports and r.get("has_sea_hub"):
            r["has_sea_hub"] = False
            dropped.append(r["id"] + " (dock)")
    json.dump(data, open(path, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
    uniq = sorted(set(dropped))
    print("dropped", len(uniq), "sea links / docks:", uniq)


if __name__ == "__main__":
    main()
