"""Builds the 1919 world: its own countries, borders and map layers, from historical 1920 boundaries.

Source: world_1920.geojson from aourednik/historical-basemaps (GPL-3.0), downloaded to
art_src/hist_borders_dl/. Usage:
    python -I tools/eras/build_1919_atlas.py art_src/hist_borders_dl/world_1920.geojson
then:
    python tools/eras/build_era_spread.py era_1919
    ERA=era_1919 python tools/build_sea_lanes.py && ERA=era_1919 python tools/prune_sea_links.py

Every land pixel of the game's map (coastlines stay the modern high-resolution ones) is assigned to the
1920 polity whose polygon covers it; uncovered slivers take a neighbouring polity, uncovered islands the
polity that holds most of their modern country. Small territories fold into game-sized regions
(West Indies, Pacific Islands, French Indochina...), and names are the ones used at the time.
Region ids reuse the id of the modern country a polity mostly covers (British Raj = "ind"), so code and
scenarios that name a country keep working.

Population and GDP: each modern country's 1919 figure (data/geo/eras.json) is spread over its land by
the game's population-density layer and summed per polity. Healthcare, response, density and climate
are population-weighted from the modern members (the 1919 era scaling is applied at runtime).

Writes data/geo/era_1919/{world_regions,blocs}.json and assets/map/era_1919/{world_region_id,
world_hit_id,world_border_mask,world_base}.png (+ Godot .import files with the originals' settings).
"""
import io
import json
import math
import os
import sys
from collections import Counter, defaultdict

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from hist_raster import rasterize  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W, H = 4096, 2048
LAT_MAX, LAT_MIN = 82.5, -56.5
ERA_DIR = "era_1919"

WEST_INDIES = ["Bahamas", "Jamaica", "Puerto Rico", "Trinidad", "Guadeloupe", "Martinique", "Netherlands Antilles",
               "Saint Vincent and the Grenadines", "United States Virgin Islands", "Turks and Caicos Islands", "Grenada",
               "Saint Barthelemy", "Saint Martin", "Anguilla", "Antigua and Barbuda", "Barbados", "Dominica", "Montserrat",
               "Saint Kitts and Nevis", "Saint Lucia"]
PACIFIC = ["Fiji", "Samoa", "Tonga", "Niue", "American Samoa", "Wallis and Futuna Islands"]

# 1920 dataset name -> the region's name in the game (several names fold into one region)
RENAME = {
    "USSR": "Soviet Russia", "Far Eastern SSR": "Soviet Russia", "South Russia": "Soviet Russia",
    "White Russia": "Byelorussia", "East Prussia": "Germany",
    "Chinese Warlords": "Republic of China", "Manchuria": "Republic of China", "Xinjiang": "Republic of China",
    "Hong Kong": "Republic of China",
    "French Indo-China": "French Indochina", "Annam": "French Indochina", "Cochin China": "French Indochina",
    "Malaysia": "British Malaya", "Brunei": "British Malaya", "Rattanakosin Kingdom": "Siam", "Iran": "Persia",
    "Emirate of Bin Shal'an": "Nejd", "Hail": "Nejd", "Trucial Oman": "Trucial States", "Qatar": "Trucial States",
    "Mesopotamia (GB)": "Mesopotamia", "Mandatory Palestine (GB)": "Palestine", "Syria (France)": "Syria",
    "Ottoman Sultanate": "Ottoman Empire", "Sudan": "Anglo-Egyptian Sudan", "Libya (IT)": "Italian Libya",
    "Spanish Morocco": "Morocco", "Rio De Oro": "Spanish Sahara", "Gambia, The": "French West Africa",
    "Guinea-Bissau": "Portuguese Guinea", "Ghana": "Gold Coast", "Togo": "Togoland", "French Cameroons": "Cameroun",
    "Zaire (Belgium)": "Belgian Congo", "Rwanda (Belgium)": "Ruanda-Urundi", "Burundi": "Ruanda-Urundi",
    "Angola": "Portuguese Angola", "Zambia": "Northern Rhodesia", "Zimbabwe": "Southern Rhodesia", "Malawi": "Nyasaland",
    "Mozambique": "Portuguese East Africa", "Botswana": "Bechuanaland", "Union of South Africa": "South Africa",
    "Lesotho": "Basutoland", "Madagascar (France)": "Madagascar", "Tanzania, United Republic of": "Tanganyika",
    "Kenya": "Kenya Colony", "Eritrea": "Italian Eritrea",
    "United Kingdom of Great Britain and Ireland": "United Kingdom", "Luxembourg": "Belgium",
    "Dominion of Newfoundland": "Newfoundland", "Guyana": "British Guiana", "Suriname": "Dutch Guiana",
    "Belize": "British Honduras", "Papua New Guinea": "Papua and New Guinea", "Rapa Nui": "Chile",
    "Empire of Japan": "Empire of Japan", "Yugoslavia": "Kingdom of SCS", "Czechoslovakia": "Czechoslovakia",
}
for _n in WEST_INDIES:
    RENAME[_n] = "West Indies"
for _n in PACIFIC:
    RENAME[_n] = "Pacific Islands"

# (1920 name, modern country id) -> region: occupation zones and edge cases
OVERRIDES = {
    ("Denmark", "grl"): "Greenland",                 # Danish, but its own region in game (like today)
    ("Italy", "tur"): "Ottoman Empire",              # Italian occupation zone in Anatolia
    ("Armenia", "tur"): "Ottoman Empire",            # Sevres borders were never held; 1919 Armenia is around Yerevan
    ("Armenia", "irn"): "Persia",
    ("Azerbaijan", "arm"): "Armenia",
    ("Syria (France)", "tur"): "Ottoman Empire",     # Cilicia: occupied, still Ottoman land
    ("United Kingdom of Great Britain and Ireland", "cyp"): "Cyprus",
    ("Sudan", "ssd"): "Anglo-Egyptian Sudan",
}

# Colonial power (or dominion's crown) of each region: blocs, and shipping lines back to the home country
OWNER = {
    "United Kingdom": ["British Raj", "Ceylon", "Canada", "Newfoundland", "Australia", "New Zealand", "South Africa",
                       "Egypt", "Anglo-Egyptian Sudan", "Kenya Colony", "Uganda", "Tanganyika", "Nyasaland",
                       "Northern Rhodesia", "Southern Rhodesia", "Bechuanaland", "Basutoland", "Swaziland", "Nigeria",
                       "Gold Coast", "Sierra Leone", "British Somaliland", "British Malaya", "British Guiana",
                       "British Honduras", "West Indies", "Palestine", "Mesopotamia", "Cyprus", "Papua and New Guinea",
                       "Pacific Islands"],
    "France": ["French West Africa", "French Equatorial Africa", "Cameroun", "Togoland", "Madagascar", "French Indochina",
               "Algeria", "Tunisia", "Morocco", "French Somaliland", "French Guiana", "Syria"],
    "Netherlands": ["Dutch East Indies", "Dutch Guiana"],
    "Belgium": ["Belgian Congo", "Ruanda-Urundi"],
    "Portugal": ["Portuguese Guinea", "Portuguese Angola", "Portuguese East Africa"],
    "Italy": ["Italian Libya", "Italian Eritrea", "Italian Somaliland"],
    "Spain": ["Spanish Sahara", "Spanish Guinea"],
    "United States": ["Philippines"],
    "Denmark": ["Greenland"],
}
OWNER_OF = {c: o for o, cs in OWNER.items() for c in cs}

BLOCS = [
    ("british_empire", "British Empire", "United Kingdom"),
    ("french_empire", "French Colonial Empire", "France"),
    ("dutch_empire", "Dutch Empire", "Netherlands"),
    ("belgian_empire", "Belgian Empire", "Belgium"),
    ("portuguese_empire", "Portuguese Empire", "Portugal"),
    ("italian_empire", "Italian Empire", "Italy"),
]

TIER1 = {"United Kingdom", "France", "Germany", "Italy", "Spain", "United States", "Canada", "Brazil", "Argentina",
         "Soviet Russia", "Republic of China", "Empire of Japan", "British Raj", "Australia", "South Africa", "Egypt",
         "Ottoman Empire", "Persia", "Mexico", "Poland", "Dutch East Indies", "French West Africa", "Belgian Congo",
         "Ukraine", "Ethiopia", "Algeria", "Sweden", "Siam", "Nigeria"}

# Populations the density spread gets wrong (greater Tibet holds today's Han towns; French Guiana shares France's
# modern figures). The difference goes back to the region holding most of the same modern country.
POP_FIX = {"Tibet": 3.0e6, "French Guiana": 0.045e6}
ATTR_FIX = {"French Guiana": {"continent": "South America", "climate": "tropical"}}

# Ids for regions whose best modern id is taken or would mislead
ID_OVERRIDE = {"Greenland": "grl", "Denmark": "dnk", "Cyprus": "cyp", "Armenia": "arm"}


def load(path):
    return json.load(io.open(os.path.join(ROOT, path), encoding="utf-8"))


def dilate_labels(lab, allowed, steps):
    """Spread labels into unlabelled `allowed` pixels, one 4-neighbour ring per step."""
    for _ in range(steps):
        empty = allowed & (lab == 0)
        if not empty.any():
            break
        fill = np.zeros_like(lab)
        for sh, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            nb = np.roll(lab, sh, axis=ax)
            take = (fill == 0) & (nb > 0)
            fill[take] = nb[take]
        lab = np.where(empty & (fill > 0), fill, lab)
    return lab


def write_import(png_rel, like_rel):
    """A Godot .import for a new texture with the same import settings as an existing one."""
    src = io.open(os.path.join(ROOT, like_rel + ".import"), encoding="utf-8").read()
    params = src[src.index("[params]"):]
    body = ('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://%s"\n\n%s'
            % (png_rel.replace("\\", "/"), params))
    io.open(os.path.join(ROOT, png_rel + ".import"), "w", encoding="utf-8", newline="\n").write(body)


def main():
    gj = sys.argv[1]
    os.makedirs(os.path.join(ROOT, "data/geo", ERA_DIR), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "assets/map", ERA_DIR), exist_ok=True)

    modern = load("data/geo/world_regions.json")["regions"]
    eras = load("data/geo/eras.json")["eras"]["e1919"]
    rid = np.asarray(Image.open(os.path.join(ROOT, "assets/map/world_region_id.png")).convert("RGB"))[:, :, 0].astype(np.int32)
    land = rid > 0
    popl = np.asarray(Image.open(os.path.join(ROOT, "assets/map/world_population.png")).convert("RGBA"))[:, :, 0].astype(np.float32) / 255.0

    # Open ocean (not lakes): flood-fill the non-land from the map's top and bottom edges at quarter size
    qs = np.asarray(Image.fromarray((~land).astype(np.uint8) * 255).resize((W // 4, H // 4), Image.Resampling.BOX), np.uint8) > 200
    oc = np.zeros_like(qs)
    oc[0, :] = qs[0, :]
    oc[-1, :] = qs[-1, :]
    # Seas joined to the ocean by straits narrower than a map pixel (the Caspian stays a lake, as in the game)
    for lon, lat in ((18.0, 35.0), (5.0, 40.0), (34.0, 43.0), (36.5, 46.0), (19.0, 57.0), (20.0, 62.0), (24.5, 59.8),
                     (38.0, 20.0), (51.0, 27.0), (38.0, 65.5), (-80.0, 59.0), (125.0, 37.0), (-90.0, 25.0), (24.0, 37.5)):
        qx = int((lon + 180.0) / 360.0 * (W // 4))
        qy = int((LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * (H // 4))
        if qs[qy, qx]:
            oc[qy, qx] = True
    for _ in range(4000):
        g = oc | np.roll(oc, 1, 0) | np.roll(oc, -1, 0) | np.roll(oc, 1, 1) | np.roll(oc, -1, 1)
        g &= qs
        if (g == oc).all():
            break
        oc = g
    ocean = np.asarray(Image.fromarray(oc.astype(np.uint8) * 255).resize((W, H), Image.Resampling.NEAREST), np.uint8) > 0
    ocean = ocean & ~land
    ocean_nb = np.roll(ocean, 1, 0) | np.roll(ocean, -1, 0) | np.roll(ocean, 1, 1) | np.roll(ocean, -1, 1) |         np.roll(ocean, 2, 0) | np.roll(ocean, -2, 0) | np.roll(ocean, 2, 1) | np.roll(ocean, -2, 1)
    print("ocean px", int(ocean.sum()))

    feat, names = rasterize(gj, W, H)
    feat = np.where(land, feat, 0)
    feat = dilate_labels(feat, land, 6)

    # Feature -> region name, with (feature, modern) overrides
    region_names = []
    region_index = {}

    def reg(name):
        if name not in region_index:
            region_index[name] = len(region_names) + 1
            region_names.append(name)
        return region_index[name]

    feat_reg = np.zeros(len(names) + 1, np.int32)
    for i, n in enumerate(names):
        if n:
            feat_reg[i + 1] = reg(RENAME.get(n, n))
    lab = feat_reg[feat]
    for (fname, mid), rname in OVERRIDES.items():
        fids = [i + 1 for i, n in enumerate(names) if n == fname]
        midx = next((r["index"] + 1 for r in modern if r["id"] == mid), None)
        if midx is None:
            continue
        m = np.isin(feat, fids) & (rid == midx)
        lab[m] = reg(rname)
    # Modern-country fallback for anything still unassigned (unnamed polygons, uncovered islands)
    dom = {}
    for r in modern:
        m = (rid == r["index"] + 1) & (lab > 0)
        if m.any():
            v, c = np.unique(lab[m], return_counts=True)
            dom[r["index"] + 1] = int(v[np.argmax(c)])
    # Unnamed 1920 polygons count as unassigned too
    unnamed = [i + 1 for i, n in enumerate(names) if not n]
    lab[np.isin(feat, unnamed) & (lab == 0)] = 0
    miss = land & (lab == 0)
    for midx, ridx in dom.items():
        lab[miss & (rid == midx)] = ridx
    print("unassigned land after fallback:", int((land & (lab == 0)).sum()))

    # Fold regions too small to play (< MIN_PX) into the neighbour they share the most border with
    MIN_PX = 250
    keep_small = {"Cyprus", "Palestine", "French Somaliland", "Spanish Guinea", "Portuguese Guinea", "Togoland",
                  "Luxembourg", "Swaziland", "Basutoland", "West Indies", "Pacific Islands"}
    while True:
        cnt = Counter(lab[land].tolist())
        small = [k for k, c in cnt.items() if c < MIN_PX and region_names[k - 1] not in keep_small]
        if not small:
            break
        k = min(small, key=lambda q: cnt[q])
        m = lab == k
        nbc = Counter()
        for sh, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            nb = np.roll(lab, sh, axis=ax)
            e = m & (nb > 0) & (nb != k)
            nbc.update(nb[e].tolist())
        if nbc:
            tgt = nbc.most_common(1)[0][0]
        else:
            ys, xs = np.nonzero(m)
            cy, cx = ys.mean(), xs.mean()
            best, tgt = 1e18, None
            for q, c in cnt.items():
                if q == k or c < MIN_PX:
                    continue
                qy, qx = np.nonzero(lab == q)
                d = np.min((qy - cy) ** 2 + np.minimum(np.abs(qx - cx), W - np.abs(qx - cx)) ** 2)
                if d < best:
                    best, tgt = d, q
        print(f"  fold {region_names[k - 1]} ({cnt[k]} px) -> {region_names[tgt - 1]}")
        lab[m] = tgt

    used = sorted(set(lab[land].tolist()))
    # --- per-region statistics -----------------------------------------------------------------
    lat_row = LAT_MAX - (np.arange(H) + 0.5) / H * (LAT_MAX - LAT_MIN)
    area_w = np.cos(np.radians(lat_row))[:, None] * np.ones((1, W), np.float32)
    dens_w = (np.power(10.0, popl * 4.0) - 0.999) * area_w
    m_by_idx = {r["index"] + 1: r for r in modern}
    pop_px = np.zeros((H, W), np.float64)
    gdp_px = np.zeros((H, W), np.float64)
    for midx, r in m_by_idx.items():
        m = rid == midx
        wsum = float(dens_w[m].sum())
        if wsum <= 0:
            continue
        row = eras.get(r["id"], {})
        pop_px[m] = dens_w[m] / wsum * float(row.get("pop", 0.0))
        gdp_px[m] = dens_w[m] / wsum * float(row.get("gdp", 0.0))

    regions = []
    order = sorted(used, key=lambda k: -float(pop_px[lab == k].sum()))
    taken = set()
    new_index = {}
    for k in order:
        name = region_names[k - 1]
        m = lab == k
        ys, xs = np.nonzero(m)
        n = len(ys)
        # Modern members by population share
        mv, mc = np.unique(rid[m], return_counts=True)
        mem_pop = {int(a): float(pop_px[m & (rid == a)].sum()) for a in mv}
        mem_px = {int(a): int(c) for a, c in zip(mv, mc)}
        tot_pop = max(1.0, sum(mem_pop.values()))
        best_mod = m_by_idx[max(mem_px, key=lambda a: mem_px[a])]
        rid_s = ID_OVERRIDE.get(name) or best_mod["id"]
        if rid_s in taken:
            rid_s = (name.replace(" ", "").lower()[:3])
            while rid_s in taken:
                rid_s = rid_s[:2] + chr(ord(rid_s[2]) + 1 if rid_s[2] < "z" else 97)
        taken.add(rid_s)

        def wavg(key):
            return sum(float(m_by_idx[a][key]) * p for a, p in mem_pop.items()) / tot_pop

        cl = Counter()
        cont = Counter()
        for a, c in mem_px.items():
            cl[m_by_idx[a]["climate"]] += c
            cont[m_by_idx[a]["continent"]] += c
        # Centre: the deepest interior pixel near the population centroid (labels and the camera use it)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        wrap = (x1 - x0) > W * 0.6
        sub = m[y0:y1, x0:x1] if not wrap else m[y0:y1, :]
        dist = np.zeros(sub.shape, np.int32)
        cur = sub.copy()
        for d in range(1, 60):
            er = cur & np.roll(cur, 1, 0) & np.roll(cur, -1, 0) & np.roll(cur, 1, 1) & np.roll(cur, -1, 1)
            dist[cur & ~er] = d
            if not er.any():
                break
            cur = er
        dist[cur] = d
        wp = pop_px[m]
        cy = float((ys * wp).sum() / max(1e-9, wp.sum())) if wp.sum() > 0 else float(ys.mean())
        cx = float((xs * wp).sum() / max(1e-9, wp.sum())) if wp.sum() > 0 else float(xs.mean())
        sy, sx = np.nonzero(sub)
        gy, gx = sy + y0, (sx + (x0 if not wrap else 0))
        dxw = np.minimum(np.abs(gx - cx), W - np.abs(gx - cx))
        score = dist[sy, sx].astype(np.float64) - 0.015 * np.sqrt((gy - cy) ** 2 + dxw ** 2)
        j = int(np.argmax(score))
        uc = [round((gx[j] + 0.5) / W, 5), round((gy[j] + 0.5) / H, 5)]
        if wrap:
            bx0, bx1 = 0.0, 1.0
        else:
            bx0, bx1 = x0 / W, x1 / W
        bounds = [round(bx0, 5), round(y0 / H, 5), round(bx1, 5), round(y1 / H, 5)]
        uv_w, uv_h = bounds[2] - bounds[0], bounds[3] - bounds[1]
        # Districts: the modern cities inside this region, weighted by their country's population
        dl = []
        for a in mem_px:
            r = m_by_idx[a]
            for du, dv, dw in r["districts"]:
                px_, py_ = min(W - 1, int(du * W)), min(H - 1, int(dv * H))
                if lab[py_, px_] == k:
                    dl.append((float(dw) * max(1.0, mem_pop.get(a, 0.0)) ** 0.5, du, dv))
        dl.sort(reverse=True)
        districts = []
        for wgt, du, dv in dl:
            if all((du - e[0]) ** 2 + (dv - e[1]) ** 2 > 0.004 ** 2 for e in districts):
                districts.append([round(du, 5), round(dv, 5), 0.0])
            if len(districts) >= 8:
                break
        if not districts:
            districts = [[uc[0], uc[1], 1.0]]
        for i, e in enumerate(districts):
            e[2] = round(1.0 - i * (0.9 / max(1, len(districts))), 3)
        coast = m & ocean_nb
        pop = float(pop_px[m].sum())
        regions.append({
            "id": rid_s, "code": rid_s.upper(), "index": len(regions), "name": name,
            "continent": cont.most_common(1)[0][0], "is_island": False, "climate": cl.most_common(1)[0][0],
            "density": round(wavg("density"), 3), "infrastructure": round(wavg("infrastructure"), 3),
            "response_capacity": round(wavg("response_capacity"), 3),
            "synthetic_pop": int(round(max(pop, 20000.0))), "has_air_hub": False,
            "has_sea_hub": bool(int(coast.sum()) >= 6),
            "label_tier": 1 if (name in TIER1) else (2 if (pop >= 4e6 or n >= 9000) else 3),
            "uv_center": uc, "uv_bounds": bounds, "uv_radius": round(max(0.008, math.hypot(uv_w * 0.62, uv_h * 0.62)), 5),
            "districts": districts, "land_links": [], "sea_links": [], "air_links": [],
            "gdp_usd": int(round(float(gdp_px[m].sum()))), "gdp_year": 1919,
            "gdp_source": "estimate, today's US$", "pop_source": "estimate for 1919 (tools/eras)",
            "owner": OWNER_OF.get(name, ""),
            "_k": k, "_mod": best_mod["id"],
        })
        regions[-1].update(ATTR_FIX.get(name, {}))
        new_index[k] = len(regions)  # index + 1

    by_name = {r["name"]: r for r in regions}
    by_k = {r["_k"]: r for r in regions}
    for name, target in POP_FIX.items():
        r = by_name.get(name)
        if not r:
            continue
        host = max((q for q in regions if q is not r and q["_mod"] == r["_mod"] or (q is not r and q["id"] == r["_mod"])),
                   key=lambda q: q["synthetic_pop"], default=None)
        f = target / max(1.0, r["synthetic_pop"])
        dpop = r["synthetic_pop"] - target
        dgdp = r["gdp_usd"] * (1.0 - f)
        r["synthetic_pop"] = int(target)
        r["gdp_usd"] = int(r["gdp_usd"] * f)
        if host:
            host["synthetic_pop"] += int(dpop)
            host["gdp_usd"] += int(dgdp)
            print(f"  population fix: {name} -> {target / 1e6:.2f}M, {dpop / 1e6:.2f}M back to {host['name']}")
    # Land links from shared borders (at least a few pixels long)
    pair = Counter()
    for sh, ax in ((1, 0), (1, 1)):
        nb = np.roll(lab, sh, axis=ax)
        e = land & (nb > 0) & (nb != lab) & (lab > 0)
        a, b = lab[e], nb[e]
        lo, hi = np.minimum(a, b), np.maximum(a, b)
        pair.update(zip(lo.tolist(), hi.tolist()))
    for (a, b), c in pair.items():
        if c >= 4 and a in by_k and b in by_k:
            by_k[a]["land_links"].append(by_k[b]["id"])
            by_k[b]["land_links"].append(by_k[a]["id"])
    for r in regions:
        r["land_links"] = sorted(set(r["land_links"]))
        r["is_island"] = len(r["land_links"]) == 0

    # Sea links: today's sea links between the regions holding each end's harbour, shipping lines from colonies
    # to their colonial power, and the nearest harbours for any coast left without a line
    mod_by_id = {r["id"]: r for r in modern}

    def harbour_region(mr):
        d = mr["districts"][0]
        px_, py_ = min(W - 1, int(d[0] * W)), min(H - 1, int(d[1] * H))
        return by_k.get(int(lab[py_, px_]))

    links = defaultdict(set)
    for mr in modern:
        ra = harbour_region(mr)
        if not ra or not ra["has_sea_hub"]:
            continue
        for sid in mr.get("sea_links", []):
            rb = harbour_region(mod_by_id[sid]) if sid in mod_by_id else None
            if rb and rb is not ra and rb["has_sea_hub"]:
                links[ra["id"]].add(rb["id"])
                links[rb["id"]].add(ra["id"])
    for r in regions:
        o = by_name.get(r["owner"]) if r["owner"] else None
        if o and r["has_sea_hub"] and o["has_sea_hub"]:
            links[r["id"]].add(o["id"])
            links[o["id"]].add(r["id"])
    harb = [r for r in regions if r["has_sea_hub"]]
    for r in harb:
        if len(links[r["id"]]) >= 2:
            continue
        cu, cv = r["uv_center"]
        near = sorted((min(abs(q["uv_center"][0] - cu), 1 - abs(q["uv_center"][0] - cu)) ** 2 + (q["uv_center"][1] - cv) ** 2, q["id"])
                      for q in harb if q is not r)
        for _, qid in near[:3]:
            links[r["id"]].add(qid)
            links[qid].add(r["id"])
    for r in regions:
        r["sea_links"] = sorted(links[r["id"]])

    # --- textures -------------------------------------------------------------------------------
    lut = np.zeros(max(region_index.values()) + 2, np.int32)
    for k, idx1 in new_index.items():
        lut[k] = idx1
    nid = lut[lab]
    id_rgb = np.zeros((H, W, 3), np.uint8)
    id_rgb[:, :, 0] = nid.astype(np.uint8)
    out_dir = os.path.join("assets/map", ERA_DIR)
    Image.fromarray(id_rgb, "RGB").save(os.path.join(ROOT, out_dir, "world_region_id.png"), compress_level=6)

    hw, hh = W // 2, H // 2
    hit = np.asarray(Image.fromarray(nid.astype(np.uint8), "L").resize((hw, hh), Image.Resampling.NEAREST), np.uint8).copy()
    for _ in range(7):
        ocean = hit == 0
        p = np.pad(hit, 1, mode="edge")
        fill = np.zeros_like(hit)
        for nb in (p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]):
            take = (fill == 0) & (nb > 0)
            fill[take] = nb[take]
        hit[ocean] = fill[ocean]
    hit_rgb = np.zeros((hh, hw, 3), np.uint8)
    hit_rgb[:, :, 0] = hit
    Image.fromarray(hit_rgb, "RGB").save(os.path.join(ROOT, out_dir, "world_hit_id.png"), compress_level=6)

    # Border mask: modern coast/relief/land; the border channel redrawn for 1919
    mask = np.asarray(Image.open(os.path.join(ROOT, "assets/map/world_border_mask.png")).convert("RGBA")).copy()
    g_old = mask[:, :, 1].astype(np.float32) / 255.0
    p_id = np.pad(nid, 1, mode="edge")
    n_up, n_dn, n_lf, n_rt = p_id[:-2, 1:-1], p_id[2:, 1:-1], p_id[1:-1, :-2], p_id[1:-1, 2:]
    diff = (((n_up > 0) & (n_up != nid)) | ((n_dn > 0) & (n_dn != nid)) | ((n_lf > 0) & (n_lf != nid)) | ((n_rt > 0) & (n_rt != nid)))
    b1 = ((nid > 0) & diff).astype(np.float32)
    bs = np.clip(np.asarray(Image.fromarray((b1 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.55)), np.float32) / 128.0, 0, 1)
    mask[:, :, 1] = np.clip(bs * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(mask, "RGBA").save(os.path.join(ROOT, out_dir, "world_border_mask.png"), compress_level=6)

    # Base: take today's borders out of the base map, draw 1919's in
    base = np.asarray(Image.open(os.path.join(ROOT, "assets/map/world_base.png")).convert("RGB")).astype(np.float32)
    line = np.array([52.0, 64.0, 76.0])
    b = (g_old * 0.42)[..., None]
    base = (base - line * b) / np.maximum(1e-3, 1.0 - b)
    bn = (bs * 0.42)[..., None]
    base = base * (1.0 - bn) + line * bn
    Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB").save(os.path.join(ROOT, out_dir, "world_base.png"), compress_level=6)

    for fn, like in (("world_region_id.png", "assets/map/world_region_id.png"), ("world_hit_id.png", "assets/map/world_hit_id.png"),
                     ("world_border_mask.png", "assets/map/world_border_mask.png"), ("world_base.png", "assets/map/world_base.png")):
        write_import(os.path.join(out_dir, fn), like)

    for r in regions:
        r.pop("_k", None)
        r.pop("_mod", None)
    doc = {"schema_version": 1, "projection": "equirectangular 180W-180E, 82.5N-56.5S", "era": "e1919",
           "source": "historical-basemaps world_1920.geojson (aourednik, GPL-3.0); populations and GDP: tools/eras",
           "total_synthetic_pop": sum(r["synthetic_pop"] for r in regions), "region_count": len(regions), "regions": regions}
    io.open(os.path.join(ROOT, "data/geo", ERA_DIR, "world_regions.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    blocs = []
    for bid, bname, lead in BLOCS:
        if lead not in by_name:
            continue
        mem = [by_name[lead]["id"]] + [by_name[c]["id"] for c in OWNER.get(lead, []) if c in by_name]
        if len(mem) >= 3:
            blocs.append({"id": bid, "name": bname, "lead": by_name[lead]["id"], "members": mem})
    io.open(os.path.join(ROOT, "data/geo", ERA_DIR, "blocs.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps({"schema_version": 1, "blocs": blocs}, indent=2, ensure_ascii=False) + "\n")

    print(f"{len(regions)} regions, world {doc['total_synthetic_pop'] / 1e9:.3f} bn")
    for r in regions[:200]:
        print(f"  {r['id']} {r['name'][:26]:26s} {r['synthetic_pop'] / 1e6:7.2f}M  land {len(r['land_links']):2d} sea {len(r['sea_links']):2d} tier {r['label_tier']} {'island' if r['is_island'] else ''} {r['continent']}")


if __name__ == "__main__":
    main()
