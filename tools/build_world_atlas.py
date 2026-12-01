#!/usr/bin/env python3
"""
Builds the Clade Zero v2 Real-World Country Atlas (~178 individual countries) from
Public Domain Natural Earth 50m GeoJSON + Lakes.

Generates:
  - assets/map/world_base.png        (4096x2048 high-contrast tactical silver-slate relief & deep maritime blue ocean)
  - assets/map/world_region_id.png   (4096x2048 exact polygon country ID: R = index+1)
  - assets/map/world_hit_id.png      (2048x1024 island-friendly dilated click-picking ID map)
  - assets/map/world_border_mask.png (4096x2048 R=coast, G=border, B=hillshade, A=land)
  - data/geo/world_regions.json      (~178 real countries, epicenters, spans, districts, synthetic stats & fictional corridors)
"""

import hashlib
import json
import math
import os
import random
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Point, Polygon, MultiPolygon, shape
from shapely.ops import unary_union

WIDTH = 4096
HEIGHT = 2048
LAT_MAX = 82.5
LAT_MIN = -56.5

# Merge micro-territories (<~1px or disputed sub-slivers) cleanly into adjacent real countries
# so there are zero missing landmass holes on the map.
MERGE_INTO = {
    "VAT": "ITA", "SMR": "ITA", "MCO": "FRA", "AND": "ESP", "GIB": "ESP", "LIE": "CHE",
    "IMN": "GBR", "JEY": "GBR", "GGY": "GBR", "FRO": "DNK",
    "ALD": "FIN", "CYN": "CYP", "KAS": "IND", "HKG": "CHN", "MAC": "CHN",
    "SOL": "SOM", "SAH": "MAR", "ESH": "MAR", "PSX": "ISR", "PSE": "ISR",
    "SPM": "CAN", "FLK": "ARG", "BMU": "USA", "GRD": "TTO", "VCT": "TTO",
    "LCA": "BRB", "DMA": "BRB", "ATG": "KNA", "MSR": "KNA", "AIA": "KNA",
    "VGB": "PRI", "VIR": "PRI", "CYM": "JAM", "TCA": "BHS",
    "ABW": "VEN", "CUW": "VEN", "SXM": "PRI", "MAF": "PRI", "BLM": "PRI",
    "GUM": "PHL", "MNP": "PHL", "PLW": "PHL", "FSM": "PNG", "MHL": "PNG",
    "NRU": "PNG", "KIR": "FJI", "TUV": "FJI", "WLF": "FJI", "ASM": "WSM",
    "NIU": "TON", "COK": "NZL", "NFK": "AUS", "ATC": "AUS", "IOA": "AUS",
    "PCN": "PYF", "SHN": "ZAF", "IOT": "MDV", "SYC": "MDG", "COM": "MDG",
    "STP": "GAB", "CPV": "SEN", "MLT": "ITA",
}

# Clean concise display names where Natural Earth uses verbose/abbreviated labels
NAME_OVERRIDES = {
    "USA": "United States",
    "GBR": "United Kingdom",
    "COD": "DR Congo",
    "COG": "Republic of Congo",
    "CAF": "Central African Rep.",
    "DOM": "Dominican Republic",
    "BIH": "Bosnia & Herz.",
    "MKD": "North Macedonia",
    "ARE": "United Arab Emirates",
    "KOR": "South Korea",
    "PRK": "North Korea",
    "CZE": "Czechia",
    "SSD": "South Sudan",
    "SDS": "South Sudan",
    "GNQ": "Equatorial Guinea",
    "GNB": "Guinea-Bissau",
    "CIV": "Ivory Coast",
    "SWZ": "Eswatini",
    "TLS": "Timor-Leste",
    "TTO": "Trinidad & Tobago",
    "PNG": "Papua New Guinea",
    "SLB": "Solomon Islands",
    "NCL": "New Caledonia",
    "PYF": "French Polynesia",
    "PRI": "Puerto Rico",
    "BHS": "Bahamas",
    "GRL": "Greenland",
    "RUS": "Russia",
    "IRN": "Iran",
    "SYR": "Syria",
    "VNM": "Vietnam",
    "LAO": "Laos",
    "TZA": "Tanzania",
    "VEN": "Venezuela",
    "BOL": "Bolivia",
    "MDA": "Moldova",
    "BRN": "Brunei",
    "KNA": "St. Kitts & Antilles",
}

# Island countries / archipelagos (no mainland land borders)
ISLAND_CODES = {
    "GRL", "ISL", "GBR", "IRL", "CUB", "JAM", "HTI", "DOM", "PRI", "BHS", "TTO", "BRB", "KNA",
    "CYP", "MDG", "MUS", "MDV", "LKA", "JPN", "TWN", "PHL", "IDN", "TLS", "BRN", "SGP",
    "PNG", "AUS", "NZL", "FJI", "SLB", "VUT", "NCL", "PYF", "WSM", "TON", "BHR",
}

# Tier 1 always-visible major map labels at world zoom
TIER1_CODES = {
    "USA", "CAN", "MEX", "BRA", "ARG", "COL", "PER", "GRL", "GBR", "FRA", "ESP", "DEU", "ITA",
    "POL", "UKR", "SWE", "NOR", "RUS", "TUR", "EGY", "DZA", "MAR", "NGA", "ETH", "COD", "ZAF",
    "MDG", "SAU", "IRN", "KAZ", "PAK", "IND", "CHN", "JPN", "IDN", "PHL", "THA", "VNM", "AUS", "NZL",
}

# Global Air Hub nations (intercontinental fictional air routes)
MAJOR_AIR_HUBS = [
    "USA", "CAN", "MEX", "BRA", "ARG", "COL", "CHL", "PER", "GBR", "FRA", "DEU", "ESP", "ITA",
    "NLD", "CHE", "SWE", "POL", "TUR", "RUS", "EGY", "MAR", "ZAF", "NGA", "KEN", "ETH",
    "SAU", "ARE", "QAT", "IND", "PAK", "CHN", "JPN", "KOR", "TWN", "THA", "VNM", "SGP", "MYS",
    "IDN", "PHL", "AUS", "NZL", "ISL", "IRL", "PRT", "GRC", "AUT", "NOR", "FIN", "DNK",
]

# Polar / Arid / Tropical / Maritime climate overrides by code
POLAR_CODES = {"GRL", "ISL", "NOR", "SWE", "FIN", "RUS", "CAN", "EST", "LVA", "LTU", "BLR"}
ARID_CODES = {
    "MAR", "DZA", "TUN", "LBY", "EGY", "MRT", "MLI", "NER", "TCD", "SDN", "ERI", "DJI", "SOM",
    "NAM", "BWA", "ZAF", "SAU", "YEM", "OMN", "ARE", "QAT", "BHR", "KWT", "IRQ", "JOR", "SYR",
    "ISR", "LBN", "IRN", "AFG", "PAK", "TKM", "UZB", "KAZ", "MNG", "MEX", "AUS", "ESP", "TUR", "CHL", "PER",
}
MARITIME_CODES = {"GBR", "IRL", "NZL", "JPN", "TWN", "DNK", "NLD", "BEL", "PRT", "KOR"}


def lonlat_to_px(lon: float, lat: float, w: int = WIDTH, h: int = HEIGHT) -> Tuple[float, float]:
    clamped_lat = max(LAT_MIN, min(LAT_MAX, lat))
    u = (lon + 180.0) / 360.0
    v = (LAT_MAX - clamped_lat) / (LAT_MAX - LAT_MIN)
    return u * w, v * h


def lonlat_to_uv(lon: float, lat: float) -> Tuple[float, float]:
    clamped_lat = max(LAT_MIN, min(LAT_MAX, lat))
    return (lon + 180.0) / 360.0, (LAT_MAX - clamped_lat) / (LAT_MAX - LAT_MIN)


def draw_geom_mask(draw: ImageDraw.ImageDraw, geom, fill_val, w: int = WIDTH, h: int = HEIGHT):
    polys = [geom] if isinstance(geom, Polygon) else (list(geom.geoms) if isinstance(geom, MultiPolygon) else [])
    for poly in polys:
        ext = [lonlat_to_px(x, y, w, h) for x, y in poly.exterior.coords]
        if len(ext) >= 3:
            draw.polygon(ext, fill=fill_val)
        for interior in poly.interiors:
            hole = [lonlat_to_px(x, y, w, h) for x, y in interior.coords]
            if len(hole) >= 3:
                draw.polygon(hole, fill=0)


def largest_polygon(geom) -> Polygon:
    if isinstance(geom, Polygon):
        return geom
    if isinstance(geom, MultiPolygon):
        return max(geom.geoms, key=lambda p: p.area)
    raise ValueError(f"Unsupported geom type {type(geom)}")


def generate_fbm_noise(h: int, w: int, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 0.5
    total_amp = 0.0
    for grid_w in (16, 32, 64, 128, 256, 512):
        grid_h = max(8, grid_w // 2)
        base = rng.random((grid_h, grid_w), dtype=np.float32)
        img = Image.fromarray((base * 255.0).astype(np.uint8), mode="L")
        up = img.resize((w, h), resample=Image.Resampling.BICUBIC)
        acc += (np.asarray(up, dtype=np.float32) / 255.0) * amp
        total_amp += amp
        amp *= 0.52
    return acc / total_amp


def sample_interior_districts(geom, rng: random.Random, count: int = 8) -> List[List[float]]:
    polys = [geom] if isinstance(geom, Polygon) else [p for p in geom.geoms if p.area > 0.005]
    if not polys:
        polys = [largest_polygon(geom)]
    polys.sort(key=lambda p: -p.area)
    total_area = sum(p.area for p in polys)
    rep = polys[0].representative_point()
    u0, v0 = lonlat_to_uv(rep.x, rep.y)
    districts: List[List[float]] = [[round(u0, 5), round(v0, 5), 1.0]]

    attempts = 0
    while len(districts) < count and attempts < 450:
        attempts += 1
        pick = rng.random() * total_area
        acc = 0.0
        chosen = polys[0]
        for p in polys:
            acc += p.area
            if acc >= pick:
                chosen = p
                break
        minx, miny, maxx, maxy = chosen.bounds
        miny = max(miny, LAT_MIN + 0.3)
        maxy = min(maxy, LAT_MAX - 0.3)
        if maxy <= miny:
            continue
        x = rng.uniform(minx, maxx)
        y = rng.uniform(miny, maxy)
        if not chosen.contains(Point(x, y)):
            continue
        u, v = lonlat_to_uv(x, y)
        min_d = 0.0035 if chosen.area > 8.0 else 0.0010
        if any(math.hypot(u - du, (v - dv) * 0.5) < min_d for du, dv, _ in districts) and attempts < 300:
            continue
        weight = round(max(0.35, 1.0 - (len(districts) / (count * 1.4))), 3)
        districts.append([round(u, 5), round(v, 5), weight])

    while len(districts) < 5:
        districts.append([round(u0, 5), round(v0, 5), 0.5])
    return districts


def synthetic_pop_from_tier(code: str, area: float, raw_hint: int) -> int:
    """Generates clean, entirely synthetic population figures in believable game tiers."""
    h = int(hashlib.md5(f"cladezero_syn_{code}".encode()).hexdigest()[:8], 16)
    jitter = 0.86 + ((h % 1000) / 1000.0) * 0.28 # +/- 14% synthetic variance
    # Round into coarse synthetic tiers rather than copying real-world census figures
    if raw_hint >= 800_000_000:
        base = 1_240_000_000
    elif raw_hint >= 200_000_000:
        base = 245_000_000
    elif raw_hint >= 100_000_000:
        base = 132_000_000
    elif raw_hint >= 60_000_000:
        base = 76_000_000
    elif raw_hint >= 35_000_000:
        base = 46_000_000
    elif raw_hint >= 18_000_000:
        base = 25_000_000
    elif raw_hint >= 8_000_000:
        base = 12_500_000
    elif raw_hint >= 3_000_000:
        base = 5_400_000
    elif raw_hint >= 800_000:
        base = 1_800_000
    else:
        base = 620_000
    syn = int(round((base * jitter) / 50_000.0)) * 50_000
    return max(250_000, syn)


def infer_climate(code: str, lat: float) -> str:
    if code in POLAR_CODES or abs(lat) >= 59.0:
        return "polar"
    if code in MARITIME_CODES:
        return "maritime"
    if code in ARID_CODES:
        return "arid"
    if abs(lat) <= 21.0:
        return "tropical"
    return "temperate"


def build_corridors(regions: List[Dict], geoms: Dict[str, object], land_mask_small: np.ndarray):
    """Builds exact Shapely real-world land adjacencies + curated fictional sea & air networks."""
    by_id = {r["id"]: r for r in regions}
    code_to_id = {r["code"]: r["id"] for r in regions}

    def add_link(a: str, b: str, key: str):
        if a == b or a not in by_id or b not in by_id:
            return
        if b not in by_id[a][key]:
            by_id[a][key].append(b)
        if a not in by_id[b][key]:
            by_id[b][key].append(a)

    # 1. Real-world land adjacencies via Shapely spatial bounds + buffered intersection
    bounds_map = {r["id"]: geoms[r["id"]].bounds for r in regions}
    buf_map = {r["id"]: geoms[r["id"]].buffer(0.14) for r in regions}
    n = len(regions)
    for i in range(n):
        a = regions[i]["id"]
        ba = bounds_map[a]
        for j in range(i + 1, n):
            b = regions[j]["id"]
            bb = bounds_map[b]
            # Fast AABB reject
            if ba[2] + 0.35 < bb[0] or bb[2] + 0.35 < ba[0] or ba[3] + 0.35 < bb[1] or bb[3] + 0.35 < ba[1]:
                continue
            if buf_map[a].intersects(buf_map[b]):
                # Islands on shared landmasses (Haiti/DR, UK/Ireland, PNG/Indonesia, Malaysia/Brunei) share land!
                add_link(a, b, "land_links")

    # Key narrow strait bridges/tunnels
    for c1, c2 in [("GBR", "FRA"), ("DNK", "SWE"), ("SGP", "MYS"), ("ESP", "MAR"), ("EGY", "ISR"), ("EGY", "JOR"), ("TUR", "GRC"), ("MYS", "IDN")]:
        if c1 in code_to_id and c2 in code_to_id:
            add_link(code_to_id[c1], code_to_id[c2], "land_links")

    # Detect coastal countries cleanly (any country whose dilated bounding touches ocean)
    # Plus all islands naturally have sea hubs
    sh, sw = land_mask_small.shape
    for r in regions:
        if r["is_island"]:
            r["has_sea_hub"] = True
            continue
        # Sample polygon exterior vertices to see if any vertex is near ocean
        g = geoms[r["id"]]
        polys = [g] if isinstance(g, Polygon) else list(g.geoms)
        touches_ocean = False
        for poly in polys[:3]:
            coords = list(poly.exterior.coords)
            step = max(1, len(coords) // 40)
            for lon, lat in coords[::step]:
                px, py = lonlat_to_px(lon, lat, sw, sh)
                ix, iy = int(min(sw - 1, max(0, px))), int(min(sh - 1, max(0, py)))
                y0, y1 = max(0, iy - 3), min(sh, iy + 4)
                x0, x1 = max(0, ix - 3), min(sw, ix + 4)
                if np.any(land_mask_small[y0:y1, x0:x1] == 0):
                    touches_ocean = True
                    break
            if touches_ocean:
                break
        r["has_sea_hub"] = touches_ocean

    # 2. Fictional Sea Corridors: connect each coastal/island country to 2-3 nearest coastal/sea-hub neighbors
    coastal = [r for r in regions if r["has_sea_hub"]]
    for r in coastal:
        u1, v1 = r["uv_center"]
        dists = []
        for other in coastal:
            if other["id"] == r["id"]:
                continue
            u2, v2 = other["uv_center"]
            du = min(abs(u1 - u2), 1.0 - abs(u1 - u2))
            dv = (v1 - v2) * 0.55
            d = math.hypot(du, dv)
            dists.append((d, other["id"]))
        dists.sort(key=lambda x: x[0])
        # Connect to nearest 3 coastal neighbors (islands get 4 for fair reachability)
        k_links = 4 if r["is_island"] else 2
        for _, oid in dists[:k_links]:
            add_link(r["id"], oid, "sea_links")

    # Curated trans-oceanic maritime trunk lanes (Atlantic, Pacific, Indian, Arctic)
    trunk_sea = [
        ("GRL", "ISL"), ("GRL", "CAN"), ("GRL", "NOR"), ("ISL", "GBR"), ("ISL", "NOR"),
        ("USA", "GBR"), ("USA", "ESP"), ("USA", "JPN"), ("USA", "BRA"), ("USA", "CUB"),
        ("BRA", "PRT"), ("BRA", "SEN"), ("BRA", "ZAF"), ("ARG", "ZAF"), ("CHL", "NZL"),
        ("GBR", "ZAF"), ("FRA", "DZA"), ("ITA", "EGY"), ("EGY", "SAU"), ("EGY", "IND"),
        ("MDG", "ZAF"), ("MDG", "TZA"), ("MDG", "IND"), ("MDG", "AUS"), ("MUS", "MDG"), ("MUS", "IND"),
        ("IND", "LKA"), ("IND", "SGP"), ("IND", "ARE"), ("SGP", "IDN"), ("SGP", "AUS"), ("SGP", "CHN"),
        ("JPN", "AUS"), ("JPN", "PHL"), ("JPN", "TWN"), ("JPN", "KOR"), ("JPN", "RUS"),
        ("AUS", "NZL"), ("AUS", "PNG"), ("AUS", "FJI"), ("NZL", "FJI"), ("FJI", "WSM"), ("FJI", "TON"), ("FJI", "PYF"),
        ("CUB", "MEX"), ("CUB", "JAM"), ("JAM", "COL"), ("BHS", "USA"), ("PRI", "DOM"), ("TTO", "VEN"),
    ]
    for c1, c2 in trunk_sea:
        if c1 in code_to_id and c2 in code_to_id:
            add_link(code_to_id[c1], code_to_id[c2], "sea_links")

    # 3. Fictional Air Corridors: Major global hubs + regional feeders
    air_hub_ids = [code_to_id[c] for c in MAJOR_AIR_HUBS if c in code_to_id]
    for r in regions:
        r["has_air_hub"] = (r["id"] in air_hub_ids) or (r["synthetic_pop"] >= 14_000_000)

    # Connect major global hubs into a clean intercontinental mesh (each hub -> 5-7 strategic destinations)
    hub_rng = random.Random(2028)
    for hid in air_hub_ids:
        u1, v1 = by_id[hid]["uv_center"]
        # Pick 3 nearest hubs + 3 distant intercontinental hubs
        near = []
        far = []
        for oid in air_hub_ids:
            if oid == hid:
                continue
            u2, v2 = by_id[oid]["uv_center"]
            d = math.hypot(min(abs(u1 - u2), 1.0 - abs(u1 - u2)), (v1 - v2) * 0.55)
            if by_id[oid]["continent"] == by_id[hid]["continent"]:
                near.append((d, oid))
            else:
                far.append((d, oid))
        near.sort()
        far.sort()
        for _, oid in near[:2]:
            add_link(hid, oid, "air_links")
        if far:
            # Sample 3 intercontinental links cleanly
            picks = far[:2] + ([far[hub_rng.randrange(len(far))]] if len(far) > 2 else [])
            for _, oid in picks:
                add_link(hid, oid, "air_links")

    # Secondary air-capable nations link to their nearest 2 major hubs
    for r in regions:
        if r["has_air_hub"] and r["id"] not in air_hub_ids:
            u1, v1 = r["uv_center"]
            dists = sorted(
                (math.hypot(min(abs(u1 - by_id[h]["uv_center"][0]), 1.0 - abs(u1 - by_id[h]["uv_center"][0])), (v1 - by_id[h]["uv_center"][1]) * 0.55), h)
                for h in air_hub_ids
            )
            for _, hid in dists[:2]:
                add_link(r["id"], hid, "air_links")

    # Ensure 100% full connectivity across all ~178 nations!
    while True:
        visited = set()
        stack = [regions[0]["id"]]
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            cr = by_id[cur]
            for nxt in cr["land_links"] + cr["sea_links"] + cr["air_links"]:
                if nxt not in visited:
                    stack.append(nxt)
        if len(visited) == len(regions):
            break
        # Connect first unvisited country to closest visited country via sea/air
        unvis = [r for r in regions if r["id"] not in visited]
        target = unvis[0]
        u1, v1 = target["uv_center"]
        best = min(
            (math.hypot(min(abs(u1 - by_id[vid]["uv_center"][0]), 1.0 - abs(u1 - by_id[vid]["uv_center"][0])), (v1 - by_id[vid]["uv_center"][1]) * 0.55), vid)
            for vid in visited
        )
        link_type = "sea_links" if target["has_sea_hub"] else "air_links"
        if link_type == "air_links":
            target["has_air_hub"] = True
        add_link(target["id"], best[1], link_type)

    for r in regions:
        r["land_links"].sort()
        r["sea_links"].sort()
        r["air_links"].sort()


def main():
    os.makedirs("assets/map", exist_ok=True)
    os.makedirs("data/geo", exist_ok=True)

    print("Loading Natural Earth 50m GeoJSON...")
    with open("tools/ne_50m_admin_0_countries.geojson", "r", encoding="utf-8") as f:
        countries_gj = json.load(f)
    with open("tools/ne_50m_lakes.geojson", "r", encoding="utf-8") as f:
        lakes_gj = json.load(f)

    # Normalize SDS -> SSD
    raw_by_code: Dict[str, Dict] = {}
    for ft in countries_gj["features"]:
        p = ft["properties"]
        code = p.get("ADM0_A3") or p.get("ISO_A3")
        if code == "ATA":
            continue
        if code == "SDS":
            code = "SSD"
        g = shape(ft["geometry"]).buffer(0)
        if g.bounds[3] < LAT_MIN + 0.5:
            continue
        target = MERGE_INTO.get(code, code)
        if target not in raw_by_code:
            raw_by_code[target] = {
                "code": target,
                "name": NAME_OVERRIDES.get(target, p.get("NAME") or p.get("ADMIN") or target),
                "continent": p.get("CONTINENT", "Other"),
                "pop_hint": int(p.get("POP_EST") or 0),
                "geoms": [],
            }
        raw_by_code[target]["geoms"].append(g)
        if target == code:
            raw_by_code[target]["name"] = NAME_OVERRIDES.get(target, p.get("NAME") or p.get("ADMIN") or target)
            raw_by_code[target]["continent"] = p.get("CONTINENT", raw_by_code[target]["continent"])
            raw_by_code[target]["pop_hint"] = max(raw_by_code[target]["pop_hint"], int(p.get("POP_EST") or 0))

    # Keep all visible real countries (area >= 0.04 or iconic islands), merge any residual tiny speck into nearest
    kept_codes = []
    tiny_codes = []
    merged_geoms: Dict[str, object] = {}
    for code, info in raw_by_code.items():
        mg = unary_union(info["geoms"]).buffer(0)
        merged_geoms[code] = mg
        if mg.area >= 0.045 or code in ISLAND_CODES or code in ("LUX", "SGP", "BHR", "BRN"):
            kept_codes.append(code)
        else:
            tiny_codes.append(code)

    # Absorb any remaining tiny uninhabited rocks into nearest kept country
    for tc in tiny_codes:
        pt = merged_geoms[tc].representative_point()
        best_c = min(kept_codes, key=lambda kc: pt.distance(merged_geoms[kc].representative_point()))
        merged_geoms[best_c] = unary_union([merged_geoms[best_c], merged_geoms[tc]]).buffer(0)

    kept_codes.sort()
    assert len(kept_codes) <= 250, f"Too many regions for 8-bit ID map: {len(kept_codes)}"
    print(f"Real-world individual countries kept: {len(kept_codes)}")

    # 1. Rasterize 4096x2048 exact country ID map (1..N)
    print("Rasterizing 4096x2048 real-world country ID map...")
    id_img = Image.new("L", (WIDTH, HEIGHT), 0)
    id_draw = ImageDraw.Draw(id_img)
    for idx, code in enumerate(kept_codes):
        draw_geom_mask(id_draw, merged_geoms[code], idx + 1, WIDTH, HEIGHT)

    # Cut out major inland lakes
    lake_img = Image.new("L", (WIDTH, HEIGHT), 0)
    lake_draw = ImageDraw.Draw(lake_img)
    for ft in lakes_gj["features"]:
        g = shape(ft["geometry"]).buffer(0)
        if g.area >= 0.28:
            draw_geom_mask(lake_draw, g, 255, WIDTH, HEIGHT)
    id_arr = np.asarray(id_img, dtype=np.uint8).copy()
    id_arr[np.asarray(lake_img, dtype=np.uint8) > 127] = 0

    id_rgb = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    id_rgb[:, :, 0] = id_arr
    Image.fromarray(id_rgb, mode="RGB").save("assets/map/world_region_id.png", compress_level=6)

    # 2. Island-friendly dilated click-picking map (2048x1024)
    print("Building island-friendly click-picking map...")
    hit_w, hit_h = WIDTH // 2, HEIGHT // 2
    hit_arr = np.asarray(Image.fromarray(id_arr, mode="L").resize((hit_w, hit_h), Image.Resampling.NEAREST), dtype=np.uint8).copy()
    for _ in range(7):
        ocean = hit_arr == 0
        padded = np.pad(hit_arr, 1, mode="edge")
        fill = np.zeros_like(hit_arr)
        for nb in (padded[:-2, 1:-1], padded[2:, 1:-1], padded[1:-1, :-2], padded[1:-1, 2:]):
            take = (fill == 0) & (nb > 0)
            fill[take] = nb[take]
        hit_arr[ocean] = fill[ocean]
    hit_rgb = np.zeros((hit_h, hit_w, 3), dtype=np.uint8)
    hit_rgb[:, :, 0] = hit_arr
    Image.fromarray(hit_rgb, mode="RGB").save("assets/map/world_hit_id.png", compress_level=6)

    # 3. Synthesize HIGH-CONTRAST Plague Inc-inspired Tactical Silver-Slate Relief & Deep Maritime Blue Ocean!
    print("Rendering 4096x2048 tactical silver-slate topographic relief & deep maritime ocean...")
    land_mask = (id_arr > 0).astype(np.float32)

    p_id = np.pad(id_arr, 1, mode="edge")
    n_up, n_dn, n_lf, n_rt = p_id[:-2, 1:-1], p_id[2:, 1:-1], p_id[1:-1, :-2], p_id[1:-1, 2:]
    land_bool = id_arr > 0
    coast_1px = (land_bool & ((n_up == 0) | (n_dn == 0) | (n_lf == 0) | (n_rt == 0))).astype(np.float32)
    coast_smooth = np.clip(np.asarray(Image.fromarray((coast_1px * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.85)), dtype=np.float32) / 135.0, 0.0, 1.0)

    diff_land = (
        ((n_up > 0) & (n_up != id_arr)) |
        ((n_dn > 0) & (n_dn != id_arr)) |
        ((n_lf > 0) & (n_lf != id_arr)) |
        ((n_rt > 0) & (n_rt != id_arr))
    )
    border_1px = (land_bool & diff_land).astype(np.float32)
    border_smooth = np.clip(np.asarray(Image.fromarray((border_1px * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.55)), dtype=np.float32) / 128.0, 0.0, 1.0)

    # Multi-scale continental shelf glow
    land_small_img = Image.fromarray((land_mask * 255).astype(np.uint8), mode="L").resize((1024, 512), Image.Resampling.BILINEAR)
    land_mask_small = (np.asarray(land_small_img, dtype=np.uint8) > 127).astype(np.uint8)
    shelf_near = np.asarray(land_small_img.filter(ImageFilter.GaussianBlur(3.5)).resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    shelf_mid = np.asarray(land_small_img.filter(ImageFilter.GaussianBlur(15.0)).resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    shelf_far = np.asarray(land_small_img.filter(ImageFilter.GaussianBlur(42.0)).resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0

    fbm_land = generate_fbm_noise(HEIGHT, WIDTH, seed=107)
    fbm_ocean = generate_fbm_noise(HEIGHT, WIDTH, seed=313)

    # Sculpted mountain relief + crisp NW hillshade
    inland = np.clip(shelf_near * 0.4 + shelf_mid * 0.6, 0.0, 1.0)
    ridge = 1.0 - np.abs(fbm_land * 2.0 - 1.0)
    elev = land_mask * (0.22 + 0.50 * (fbm_land ** 1.35) + 0.42 * (ridge ** 2.4) * inland)

    dy, dx = np.gradient(elev * 44.0)
    nx, ny, nz = -dx, -dy, np.ones_like(elev)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-6)
    hillshade = np.clip((nx * -0.58 + ny * -0.58 + nz * 0.57) * inv_len, 0.0, 1.0)
    hillshade = np.clip(0.72 + 0.52 * (hillshade - 0.5), 0.48, 1.18)

    # Subtle realistic biome shading on crisp pale titanium-silver land (so arterial crimson infection EXPLODES!)
    v_coords = np.linspace(0.0, 1.0, HEIGHT, dtype=np.float32)[:, None]
    lats = LAT_MAX - v_coords * (LAT_MAX - LAT_MIN)
    abs_lat = np.abs(lats) / 90.0

    polar_f = np.clip((abs_lat - 0.64) / 0.22, 0.0, 1.0)
    arid_band = np.exp(-((abs_lat - 0.27) ** 2) / 0.015) * np.clip((fbm_land - 0.30) * 2.0, 0.0, 1.0)
    trop_band = np.exp(-((abs_lat) ** 2) / 0.024) * np.clip((0.76 - fbm_land) * 1.7, 0.0, 1.0)

    # Clean tactile cool silver-stone landmass (152, 161, 169) — high contrast for red spread & crisp borders!
    land_r = np.full((HEIGHT, WIDTH), 152.0, dtype=np.float32)
    land_g = np.full((HEIGHT, WIDTH), 160.0, dtype=np.float32)
    land_b = np.full((HEIGHT, WIDTH), 166.0, dtype=np.float32)

    # Subtle desert sand-stone warmth
    land_r += arid_band * 18.0
    land_g += arid_band * 11.0
    land_b -= arid_band * 12.0

    # Subtle rainforest cool sage-slate
    land_r -= trop_band * 14.0
    land_g += trop_band * 4.0
    land_b -= trop_band * 10.0

    # Subtle polar snow-silver lift
    land_r += polar_f * 26.0
    land_g += polar_f * 30.0
    land_b += polar_f * 34.0

    # Subtle per-country tonal step (+/- 4.5%) so adjacent countries distinguish crisply
    tone_lut = np.ones(256, dtype=np.float32)
    trng = random.Random(7777)
    for i in range(1, len(kept_codes) + 1):
        tone_lut[i] = trng.uniform(0.955, 1.045)
    tmap = tone_lut[id_arr]

    elev_lift = 0.90 + 0.22 * elev
    land_r = np.clip(land_r * hillshade * elev_lift * tmap, 88, 224)
    land_g = np.clip(land_g * hillshade * elev_lift * tmap, 94, 230)
    land_b = np.clip(land_b * hillshade * elev_lift * tmap, 98, 235)

    # Deep maritime slate-navy ocean (#101f2f -> #1f3c56 along shelves) — classic Plague Inc command contrast!
    shelf_mix = np.clip(shelf_near * 0.56 + shelf_mid * 0.30 + shelf_far * 0.16, 0.0, 1.0)
    ocean_tex = 0.92 + 0.16 * fbm_ocean
    ocean_r = (14.0 + shelf_mix * 20.0) * ocean_tex
    ocean_g = (28.0 + shelf_mix * 36.0) * ocean_tex
    ocean_b = (44.0 + shelf_mix * 48.0) * ocean_tex

    # Ultra-subtle nautical graticule over ocean only (every 20 deg)
    lon_deg = (np.arange(WIDTH, dtype=np.float32) / WIDTH) * 360.0 - 180.0
    lat_deg = LAT_MAX - (np.arange(HEIGHT, dtype=np.float32) / HEIGHT) * (LAT_MAX - LAT_MIN)
    g_lon = (np.abs(((lon_deg + 10.0) % 20.0) - 10.0) < 0.08)[None, :]
    g_lat = (np.abs(((lat_deg + 10.0) % 20.0) - 10.0) < 0.08)[:, None]
    grat = (g_lon | g_lat).astype(np.float32) * (1.0 - land_mask)
    ocean_r += grat * 5.0
    ocean_g += grat * 10.0
    ocean_b += grat * 15.0

    out_r = ocean_r * (1.0 - land_mask) + land_r * land_mask
    out_g = ocean_g * (1.0 - land_mask) + land_g * land_mask
    out_b = ocean_b * (1.0 - land_mask) + land_b * land_mask

    # Crisp dark-slate country borders & razor-sharp coastal shoreline
    out_r = out_r * (1.0 - border_smooth * 0.42) + 52.0 * (border_smooth * 0.42)
    out_g = out_g * (1.0 - border_smooth * 0.42) + 64.0 * (border_smooth * 0.42)
    out_b = out_b * (1.0 - border_smooth * 0.42) + 76.0 * (border_smooth * 0.42)

    out_r = out_r * (1.0 - coast_smooth * 0.58) + 20.0 * (coast_smooth * 0.58)
    out_g = out_g * (1.0 - coast_smooth * 0.58) + 34.0 * (coast_smooth * 0.58)
    out_b = out_b * (1.0 - coast_smooth * 0.58) + 48.0 * (coast_smooth * 0.58)

    base_rgb = np.stack([
        np.clip(out_r, 0, 255).astype(np.uint8),
        np.clip(out_g, 0, 255).astype(np.uint8),
        np.clip(out_b, 0, 255).astype(np.uint8),
    ], axis=-1)
    Image.fromarray(base_rgb, mode="RGB").save("assets/map/world_base.png", compress_level=6)

    mask_rgba = np.stack([
        np.clip(coast_smooth * 255.0, 0, 255).astype(np.uint8),
        np.clip(border_smooth * 255.0, 0, 255).astype(np.uint8),
        np.clip((hillshade / 1.25) * 255.0, 0, 255).astype(np.uint8),
        (land_mask * 255.0).astype(np.uint8),
    ], axis=-1)
    Image.fromarray(mask_rgba, mode="RGBA").save("assets/map/world_border_mask.png", compress_level=6)

    # 4. Build world_regions.json metadata with epicenter, UV span radius, interior districts, & corridors
    print("Generating data/geo/world_regions.json for all real-world countries...")
    rng = random.Random(9001)
    regions_data = []
    geoms_by_id: Dict[str, object] = {}

    for idx, code in enumerate(kept_codes):
        info = raw_by_code[code]
        rid = code.lower()
        geom = merged_geoms[code]
        geoms_by_id[rid] = geom
        main_poly = largest_polygon(geom)
        rep = main_poly.representative_point()
        cu, cv = lonlat_to_uv(rep.x, rep.y)

        # Bounds across whole geometry (clamped to avoid antimeridian wrap distortion for Russia/Fiji)
        b_poly = main_poly if (geom.bounds[2] - geom.bounds[0] > 220.0) else geom
        minx, miny, maxx, maxy = b_poly.bounds
        u0, v1 = lonlat_to_uv(minx, miny)
        u1, v0 = lonlat_to_uv(maxx, maxy)
        uv_w = abs(u1 - u0)
        uv_h = abs(v1 - v0)
        uv_radius = round(max(0.008, math.hypot(uv_w * 0.62, uv_h * 0.62)), 5)

        syn_pop = synthetic_pop_from_tier(code, geom.area, info["pop_hint"])
        climate = infer_climate(code, rep.y)
        is_island = code in ISLAND_CODES

        # Synthetic density & infrastructure tiers
        dens = round(min(0.95, max(0.15, math.log10(max(1.0, syn_pop / max(0.25, geom.area * 1200.0))) * 0.22)), 2)
        cont = info["continent"]
        infra_base = 0.86 if cont == "Europe" else (0.82 if cont in ("North America", "Oceania") else (0.64 if cont == "Asia" else (0.58 if cont == "South America" else 0.40)))
        if code in ("JPN", "KOR", "SGP", "TWN", "AUS", "NZL", "ARE", "ISR", "QAT", "SAU", "USA", "CAN", "ZAF", "CHL"):
            infra_base = max(infra_base, 0.86)
        if code in ("HTI", "AFG", "YEM", "SOM", "SSD", "TCD", "NER", "CAF", "MDG"):
            infra_base = min(infra_base, 0.34)
        infra = round(max(0.24, min(0.96, infra_base + rng.uniform(-0.07, 0.07))), 2)

        tier = 1 if code in TIER1_CODES else (2 if (geom.area >= 4.0 or syn_pop >= 20_000_000 or is_island) else 3)
        districts = sample_interior_districts(geom, rng, count=8)

        regions_data.append({
            "id": rid,
            "code": code,
            "index": idx,
            "name": info["name"],
            "continent": cont,
            "is_island": is_island,
            "climate": climate,
            "density": dens,
            "infrastructure": infra,
            "response_capacity": round(0.32 + infra * 0.68, 3),
            "synthetic_pop": syn_pop,
            "has_air_hub": False,
            "has_sea_hub": False,
            "label_tier": tier,
            "uv_center": [round(cu, 5), round(cv, 5)],
            "uv_bounds": [round(min(u0, u1), 5), round(min(v0, v1), 5), round(max(u0, u1), 5), round(max(v0, v1), 5)],
            "uv_radius": uv_radius,
            "districts": districts,
            "land_links": [],
            "sea_links": [],
            "air_links": [],
        })

    build_corridors(regions_data, geoms_by_id, land_mask_small)

    world_payload = {
        "schema_version": 2,
        "projection": {"type": "equirectangular_clamped", "lat_max": LAT_MAX, "lat_min": LAT_MIN, "width": WIDTH, "height": HEIGHT},
        "total_synthetic_pop": sum(r["synthetic_pop"] for r in regions_data),
        "region_count": len(regions_data),
        "regions": regions_data,
    }
    with open("data/geo/world_regions.json", "w", encoding="utf-8") as f:
        json.dump(world_payload, f, indent=2)

    Image.fromarray(base_rgb, mode="RGB").resize((1600, 800), Image.Resampling.LANCZOS).save("screenshots/atlas_preview.png")
    print(f"SUCCESS! Built {len(regions_data)} real-world countries, total synthetic pop: {world_payload['total_synthetic_pop']:,}")


if __name__ == "__main__":
    main()
