"""Fold small countries into one playable region (an island group, or a micro-state into its neighbour).

Usage: python tools/merge_countries.py
Groups are defined in GROUPS below. Afterwards rebuild the spread layers and the group portraits:
    python tools/build_spread_layers.py <nasa_dir> <ne_dir>
    python tools/build_country_plates.py <work> --nasa <nasa_dir> --ne <ne_dir> <ids...>

Updates data/geo/world_regions.json (one merged entry per group: summed population and GDP, weighted
infrastructure, united links, districts from all members), data/geo/blocs.json, the region and hit
maps (member pixels take the group's index), and erases the borders between members from
world_border_mask.png and world_base.png. Member portraits are deleted.
"""

import io
import json
import os

import numpy as np
from PIL import Image, ImageFilter

# (id, name, host or None, members). A host keeps its id; other members fold into it.
GROUPS = [
    ("cbn", "Caribbean Islands", None, ["pri", "jam", "tto", "bhs"]),
    ("pac", "Pacific Islands", None, ["fji", "slb", "vut", "ncl", "pyf"]),
    ("wbk", "Western Balkans", None, ["alb", "mkd", "kos", "mne"]),
    ("gul", "Gulf States", None, ["are", "kwt", "qat"]),
    ("mys", "Malaysia & Singapore", "mys", ["mys", "sgp", "brn"]),
    ("bel", "Belgium & Luxembourg", "bel", ["bel", "lux"]),
    ("sen", "Senegal & Gambia", "sen", ["sen", "gmb"]),
]

DISTRICT_W = [1.0, 0.911, 0.821, 0.732, 0.643, 0.554, 0.464, 0.375]


def wrap_du(u, ref):
    d = u - ref
    return d - round(d)


def merge_group(gid, name, members, by_id):
    ms = [by_id[m] for m in members]
    pops = np.array([float(m["synthetic_pop"]) for m in ms])
    w = pops / pops.sum()
    big = ms[int(np.argmax(pops))]
    ref_u = big["uv_center"][0]
    # Members far across the map (e.g. French Polynesia beyond the date line) don't stretch the frame
    near = [m for m in ms if abs(wrap_du(m["uv_center"][0], ref_u)) < 0.08]
    nw = np.array([float(m["synthetic_pop"]) for m in near])
    nw = nw / nw.sum()
    cu = ref_u + sum(wrap_du(m["uv_center"][0], ref_u) * k for m, k in zip(near, nw))
    cv = sum(m["uv_center"][1] * k for m, k in zip(near, nw))
    bx0 = min(ref_u + wrap_du(m["uv_bounds"][0], ref_u) for m in near)
    bx1 = max(ref_u + wrap_du(m["uv_bounds"][2], ref_u) for m in near)
    by0 = min(m["uv_bounds"][1] for m in near)
    by1 = max(m["uv_bounds"][3] for m in near)
    rad = max(abs(bx1 - bx0), abs(by1 - by0)) * 0.5
    dists = []
    for m, k in zip(ms, w):
        for d in m["districts"]:
            dists.append((float(d[2]) * (0.35 + k), d[0], d[1]))
    dists.sort(key=lambda t: -t[0])
    districts = [[round(u % 1.0, 5), round(v, 5), DISTRICT_W[i]] for i, (_, u, v) in enumerate(dists[:8])]
    def wmean(key):
        return round(float(sum(float(m[key]) * k for m, k in zip(ms, w))), 3)
    links = {}
    for key in ("land_links", "sea_links", "air_links"):
        seen = []
        for m in ms:
            for x in m[key]:
                if x not in members and x not in seen:
                    seen.append(x)
        links[key] = seen
    srcs = {m.get("gdp_source", "World Bank") for m in ms}
    return {
        "id": gid,
        "code": big["code"] if gid == big["id"] else gid.upper(),
        "member_codes": [m["code"] for m in ms],
        "member_names": [m["name"] for m in ms],
        "index": 0,
        "name": name,
        "continent": big["continent"],
        "is_island": all(bool(m["is_island"]) for m in ms),
        "climate": big["climate"],
        "density": wmean("density"),
        "infrastructure": wmean("infrastructure"),
        "response_capacity": wmean("response_capacity"),
        "synthetic_pop": int(pops.sum()),
        "has_air_hub": any(bool(m["has_air_hub"]) for m in ms),
        "has_sea_hub": any(bool(m["has_sea_hub"]) for m in ms),
        "label_tier": min(int(m["label_tier"]) for m in ms),
        "uv_center": [round(cu % 1.0, 5), round(cv, 5)],
        "uv_bounds": [round(bx0 % 1.0 if bx0 >= 1.0 or bx0 < 0.0 else bx0, 5), round(by0, 5), round(bx1 % 1.0 if bx1 >= 1.0 else bx1, 5), round(by1, 5)],
        "uv_radius": round(rad, 5),
        "districts": districts,
        "land_links": links["land_links"],
        "sea_links": links["sea_links"],
        "air_links": links["air_links"],
        "gdp_usd": int(sum(float(m.get("gdp_usd", 0)) for m in ms)),
        "gdp_year": max(int(m.get("gdp_year", 2024)) for m in ms),
        "gdp_source": "World Bank" if srcs == {"World Bank"} else "World Bank + estimates",
    }


def main():
    os.chdir(os.path.join(os.path.dirname(__file__), ".."))
    path = "data/geo/world_regions.json"
    doc = json.load(io.open(path, encoding="utf-8"))
    regs = doc["regions"]
    by_id = {r["id"]: r for r in regs}
    for gid, _, host, members in GROUPS:
        missing = [m for m in members if m not in by_id]
        if missing:
            raise SystemExit(f"{gid}: unknown members {missing}")
        if host is None and gid in by_id:
            raise SystemExit(f"{gid}: id already exists")

    remap = {}  # old id -> new id
    merged = {}
    for gid, name, host, members in GROUPS:
        merged[gid] = merge_group(gid, name, members, by_id)
        for m in members:
            remap[m] = gid

    # New order: a group sits where its host (or first member) was; other members disappear
    anchor = {}
    for gid, _, host, members in GROUPS:
        anchor[host or members[0]] = gid
    out = []
    old_to_new_entry = {}
    for r in regs:
        if r["id"] in anchor:
            out.append(merged[anchor[r["id"]]])
        elif r["id"] in remap:
            continue
        else:
            out.append(r)
    lut = np.zeros(256, np.uint8)
    new_index = {r["id"]: i for i, r in enumerate(out)}
    for old_i, r in enumerate(regs):
        nid = remap.get(r["id"], r["id"])
        lut[old_i + 1] = new_index[nid] + 1
    for i, r in enumerate(out):
        r["index"] = i
        for key in ("land_links", "sea_links", "air_links"):
            seen = []
            for x in r[key]:
                x = remap.get(x, x)
                if x != r["id"] and x not in seen:
                    seen.append(x)
            r[key] = seen
    doc["regions"] = out
    doc["region_count"] = len(out)
    io.open(path, "w", encoding="utf-8", newline="\n").write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")

    # Region and hit maps
    rid_old = np.asarray(Image.open("assets/map/world_region_id.png").convert("RGB")).copy()
    old_r = rid_old[:, :, 0].copy()
    for img_path in ("assets/map/world_region_id.png", "assets/map/world_hit_id.png"):
        a = np.asarray(Image.open(img_path).convert("RGB")).copy()
        a[:, :, 0] = lut[a[:, :, 0]]
        Image.fromarray(a, "RGB").save(img_path)

    # Erase borders between members of the same group: a border pixel whose neighbourhood touches
    # two old countries but only one new one
    new_r = lut[old_r]
    land = old_r > 0
    k = 9
    def mx(a):
        return np.asarray(Image.fromarray(a).filter(ImageFilter.MaxFilter(k)))
    def mn(a):
        return np.asarray(Image.fromarray(a).filter(ImageFilter.MinFilter(k)))
    o_max, o_min = mx(np.where(land, old_r, 0).astype(np.uint8)), mn(np.where(land, old_r, 255).astype(np.uint8))
    n_max, n_min = mx(np.where(land, new_r, 0).astype(np.uint8)), mn(np.where(land, new_r, 255).astype(np.uint8))
    internal = (o_max != o_min) & (n_max == n_min)
    mask = np.asarray(Image.open("assets/map/world_border_mask.png").convert("RGBA")).copy()
    g_old = mask[:, :, 1].astype(np.float32) / 255.0
    erase = internal & (mask[:, :, 1] > 0)
    mask[:, :, 1][erase] = 0
    Image.fromarray(mask, "RGBA").save("assets/map/world_border_mask.png")
    base = np.asarray(Image.open("assets/map/world_base.png").convert("RGB")).astype(np.float32)
    b = (g_old * 0.42)[..., None]
    restored = (base - np.array([52.0, 64.0, 76.0]) * b) / np.maximum(1e-3, 1.0 - b)
    base = np.where(erase[..., None], restored, base)
    Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB").save("assets/map/world_base.png")

    # Blocs
    bpath = "data/geo/blocs.json"
    bdoc = json.load(io.open(bpath, encoding="utf-8"))
    for bl in bdoc["blocs"]:
        mem = []
        for m in bl["members"]:
            m = remap.get(m, m)
            if m not in mem:
                mem.append(m)
        bl["members"] = mem
        bl["lead"] = remap.get(bl["lead"], bl["lead"])
    io.open(bpath, "w", encoding="utf-8", newline="\n").write(json.dumps(bdoc, indent=2, ensure_ascii=False) + "\n")

    # Portraits of folded members (groups get new ones from build_country_plates.py)
    for old, new in remap.items():
        if old == new:
            continue
        for ext in (".jpg", ".jpg.import"):
            p = f"assets/art/countries/{old}{ext}"
            if os.path.exists(p):
                os.remove(p)
    print(f"merged {sum(len(g[3]) for g in GROUPS)} countries into {len(GROUPS)} groups; {len(out)} regions; erased {int(erase.sum())} border px")


if __name__ == "__main__":
    main()
