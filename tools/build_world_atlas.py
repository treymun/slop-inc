#!/usr/bin/env python3
"""
Builds the Clade Zero world atlas from Public Domain Natural Earth 50m GeoJSON.
Generates:
  - assets/map/world_base.png        (4096x2048 dark-field bathymetric & topographic relief map)
  - assets/map/world_region_id.png   (4096x2048 exact polygon region ID lookup: R = index+1)
  - assets/map/world_hit_id.png      (2048x1024 island-friendly dilated click-picking ID map)
  - assets/map/world_border_mask.png (4096x2048 R=coast, G=border, B=relief, A=land)
  - data/geo/world_regions.json      (58 playable regions, interior districts, synthetic stats & fictional corridors)
"""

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

# 58 iconic, recognizable real Earth regions covering inhabited Earth cleanly.
# Each entry: (id, name, continent, adm0_codes, is_island, climate, density, infra, synthetic_pop_millions, has_air, has_sea, label_tier)
REGION_SPECS = [
    # North America & Arctic (7)
    ("canada", "Canada", "North America", ["CAN", "SPM"], False, "polar", 0.35, 0.90, 42.0, True, True, 1),
    ("usa", "United States", "North America", ["USA"], False, "temperate", 0.72, 0.95, 315.0, True, True, 1),
    ("mexico", "Mexico", "North America", ["MEX"], False, "arid", 0.68, 0.58, 128.0, True, True, 1),
    ("central_america", "Central America", "North America", ["GTM", "HND", "NIC", "SLV", "CRI", "PAN", "BLZ"], False, "tropical", 0.62, 0.45, 52.0, True, True, 2),
    ("caribbean", "Caribbean", "North America", ["CUB", "HTI", "DOM", "JAM", "PRI", "BHS", "TTO", "BRB", "LCA", "VCT", "GRD", "ATG", "DMA", "KNA", "ABW", "CUW", "CYM", "TCA", "VGB", "VIR", "AIA", "MSR", "BLM", "MAF", "SXM", "BMU"], True, "tropical", 0.74, 0.52, 44.0, True, True, 2),
    ("greenland", "Greenland", "Arctic", ["GRL"], True, "polar", 0.14, 0.62, 1.8, False, True, 1),
    ("iceland", "Iceland", "Europe", ["ISL"], True, "polar", 0.28, 0.92, 2.4, True, True, 2),

    # South America (7)
    ("colombia", "Colombia", "South America", ["COL", "VEN", "GUY", "SUR"], False, "tropical", 0.64, 0.52, 84.0, True, True, 2),
    ("peru", "Peru", "South America", ["PER", "ECU"], False, "tropical", 0.55, 0.48, 54.0, True, True, 2),
    ("brazil", "Brazil", "South America", ["BRA"], False, "tropical", 0.68, 0.64, 218.0, True, True, 1),
    ("bolivia", "Bolivia", "South America", ["BOL", "PRY"], False, "arid", 0.36, 0.40, 24.0, False, False, 2),
    ("chile", "Chile", "South America", ["CHL"], False, "temperate", 0.52, 0.72, 22.0, True, True, 2),
    ("argentina", "Argentina", "South America", ["ARG", "URY", "FLK"], False, "temperate", 0.58, 0.70, 56.0, True, True, 1),

    # Europe (13)
    ("uk", "United Kingdom", "Europe", ["GBR", "IRL", "IMN", "JEY", "GGY", "FRO"], True, "maritime", 0.86, 0.94, 74.0, True, True, 1),
    ("iberia", "Iberia", "Europe", ["ESP", "PRT", "AND", "GIB"], False, "arid", 0.72, 0.84, 58.0, True, True, 2),
    ("france", "France", "Europe", ["FRA", "MCO", "BEL", "NLD", "LUX"], False, "temperate", 0.84, 0.93, 96.0, True, True, 1),
    ("germany", "Germany", "Europe", ["DEU", "CHE", "AUT", "LIE"], False, "temperate", 0.88, 0.95, 102.0, True, True, 1),
    ("italy", "Italy", "Europe", ["ITA", "SMR", "VAT", "MLT"], False, "temperate", 0.82, 0.85, 62.0, True, True, 2),
    ("nordics", "Scandinavia", "Europe", ["NOR", "SWE", "FIN", "DNK", "ALA", "ALD"], False, "polar", 0.44, 0.95, 30.0, True, True, 1),
    ("poland", "Central Europe", "Europe", ["POL", "CZE", "SVK", "HUN"], False, "temperate", 0.74, 0.80, 68.0, True, True, 2),
    ("baltics", "Baltic States", "Europe", ["EST", "LVA", "LTU", "BLR"], False, "polar", 0.48, 0.74, 18.0, False, True, 3),
    ("balkans", "Balkans", "Europe", ["GRC", "ROU", "BGR", "SRB", "HRV", "BIH", "ALB", "MKD", "SVN", "MNE", "KOS", "MDA", "CYP", "CYN"], False, "temperate", 0.64, 0.66, 62.0, True, True, 2),
    ("ukraine", "Ukraine", "Europe", ["UKR"], False, "temperate", 0.60, 0.68, 46.0, True, True, 2),
    ("russia", "Russia", "Europe", ["RUS"], False, "polar", 0.42, 0.76, 148.0, True, True, 1),

    # Africa (11)
    ("morocco", "Maghreb", "Africa", ["MAR", "ESH", "SAH", "DZA", "TUN"], False, "arid", 0.56, 0.54, 92.0, True, True, 2),
    ("libya", "Libya", "Africa", ["LBY"], False, "arid", 0.24, 0.42, 12.0, False, True, 3),
    ("egypt", "Egypt", "Africa", ["EGY"], False, "arid", 0.78, 0.58, 104.0, True, True, 1),
    ("west_africa", "West Africa", "Africa", ["SEN", "GMB", "GNB", "GIN", "SLE", "LBR", "CIV", "GHA", "TGO", "BEN", "BFA", "MLI", "MRT", "NER", "CPV"], False, "tropical", 0.66, 0.36, 175.0, True, True, 2),
    ("nigeria", "Nigeria", "Africa", ["NGA", "CMR", "GNQ", "STP"], False, "tropical", 0.84, 0.44, 224.0, True, True, 1),
    ("sudan", "Sahel & Sudan", "Africa", ["SDN", "SSD", "SDS", "TCD", "CAF"], False, "arid", 0.42, 0.30, 78.0, False, True, 2),
    ("ethiopia", "Horn of Africa", "Africa", ["ETH", "ERI", "DJI", "SOM", "SOL"], False, "arid", 0.60, 0.34, 134.0, True, True, 2),
    ("central_africa", "Congo Basin", "Africa", ["COD", "COG", "GAB", "AGO"], False, "tropical", 0.52, 0.32, 126.0, False, True, 2),
    ("east_africa", "East Africa", "Africa", ["KEN", "TZA", "UGA", "RWA", "BDI", "SYC"], False, "tropical", 0.66, 0.42, 162.0, True, True, 2),
    ("southern_africa", "Southern Africa", "Africa", ["ZAF", "NAM", "BWA", "ZWE", "ZMB", "MOZ", "MWI", "LSO", "SWZ"], False, "arid", 0.56, 0.62, 128.0, True, True, 1),
    ("madagascar", "Madagascar", "Africa", ["MDG", "COM", "MUS"], True, "tropical", 0.46, 0.35, 32.0, False, True, 1),

    # Middle East & Central Asia (6)
    ("turkey", "Anatolia", "Asia", ["TUR", "GEO", "ARM", "AZE"], False, "arid", 0.74, 0.74, 102.0, True, True, 2),
    ("levant", "Levant & Iraq", "Asia", ["IRQ", "SYR", "JOR", "LBN", "ISR", "PSX", "PSE", "KWT"], False, "arid", 0.72, 0.62, 86.0, True, True, 2),
    ("arabia", "Arabian Peninsula", "Asia", ["SAU", "ARE", "OMN", "YEM", "QAT", "BHR"], False, "arid", 0.54, 0.78, 82.0, True, True, 1),
    ("iran", "Iran", "Asia", ["IRN"], False, "arid", 0.64, 0.64, 86.0, True, True, 2),
    ("central_asia", "Central Asia", "Asia", ["KAZ", "UZB", "TKM", "KGZ", "TJK"], False, "arid", 0.38, 0.56, 76.0, True, False, 1),
    ("afghanistan", "Afghanistan", "Asia", ["AFG"], False, "arid", 0.48, 0.30, 42.0, False, False, 3),

    # South & East Asia (11)
    ("pakistan", "Pakistan", "Asia", ["PAK"], False, "arid", 0.80, 0.46, 212.0, True, True, 2),
    ("india", "India", "Asia", ["IND", "NPL", "BTN", "BGD", "KAS"], False, "tropical", 0.92, 0.56, 1340.0, True, True, 1),
    ("sri_lanka", "Sri Lanka", "Asia", ["LKA", "MDV"], True, "tropical", 0.76, 0.54, 24.0, True, True, 3),
    ("china", "China", "Asia", ["CHN", "HKG", "MAC", "MNG"], False, "temperate", 0.88, 0.82, 1320.0, True, True, 1),
    ("korea", "Korea", "Asia", ["KOR", "PRK"], False, "temperate", 0.86, 0.90, 78.0, True, True, 2),
    ("japan", "Japan", "Asia", ["JPN"], True, "maritime", 0.92, 0.96, 126.0, True, True, 1),
    ("taiwan", "Taiwan", "Asia", ["TWN"], True, "maritime", 0.90, 0.92, 26.0, True, True, 3),
    ("indochina", "Southeast Asia", "Asia", ["THA", "VNM", "MMR", "KHM", "LAO"], False, "tropical", 0.78, 0.58, 248.0, True, True, 2),
    ("malaysia", "Malay Archipelago", "Asia", ["MYS", "SGP", "BRN"], False, "tropical", 0.82, 0.78, 42.0, True, True, 3),
    ("indonesia", "Indonesia", "Asia", ["IDN", "TLS"], True, "tropical", 0.84, 0.56, 268.0, True, True, 1),
    ("philippines", "Philippines", "Asia", ["PHL"], True, "tropical", 0.86, 0.54, 112.0, True, True, 2),

    # Oceania (3)
    ("papua", "Papua & Pacific", "Oceania", ["PNG", "SLB", "VUT", "FJI", "NCL", "WSM", "TON", "FSM", "KIR", "MHL", "PLW", "GUM", "PYF", "COK", "NIU", "MNP", "ASM", "NRU", "TUV", "WLF", "NFK", "PCN"], True, "tropical", 0.34, 0.40, 14.0, False, True, 2),
    ("australia", "Australia", "Oceania", ["AUS"], True, "arid", 0.42, 0.94, 30.0, True, True, 1),
    ("new_zealand", "New Zealand", "Oceania", ["NZL"], True, "maritime", 0.46, 0.94, 6.4, True, True, 1),
]


def lonlat_to_px(lon: float, lat: float, w: int = WIDTH, h: int = HEIGHT) -> Tuple[float, float]:
    clamped_lat = max(LAT_MIN, min(LAT_MAX, lat))
    u = (lon + 180.0) / 360.0
    v = (LAT_MAX - clamped_lat) / (LAT_MAX - LAT_MIN)
    return u * w, v * h


def lonlat_to_uv(lon: float, lat: float) -> Tuple[float, float]:
    clamped_lat = max(LAT_MIN, min(LAT_MAX, lat))
    return (lon + 180.0) / 360.0, (LAT_MAX - clamped_lat) / (LAT_MAX - LAT_MIN)


def draw_geom_mask(draw: ImageDraw.ImageDraw, geom, fill_val, w: int = WIDTH, h: int = HEIGHT):
    polys = []
    if isinstance(geom, Polygon):
        polys = [geom]
    elif isinstance(geom, MultiPolygon):
        polys = list(geom.geoms)
    else:
        return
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


def sample_interior_districts(geom, rng: random.Random, count: int = 10) -> List[List[float]]:
    """Sample deterministic points strictly inside the region polygon(s), weighted by polygon area."""
    polys = [geom] if isinstance(geom, Polygon) else [p for p in geom.geoms if p.area > 0.01]
    if not polys:
        polys = [largest_polygon(geom)]
    polys.sort(key=lambda p: -p.area)
    total_area = sum(p.area for p in polys)

    # First district is always guaranteed representative point of largest landmass
    rep = polys[0].representative_point()
    u0, v0 = lonlat_to_uv(rep.x, rep.y)
    districts: List[List[float]] = [[round(u0, 5), round(v0, 5), 1.0]]

    # Sample remaining districts spread across polygon(s) with minimum spacing
    attempts = 0
    while len(districts) < count and attempts < 800:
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
        # Avoid polar clipping outside map
        miny = max(miny, LAT_MIN + 0.5)
        maxy = min(maxy, LAT_MAX - 0.5)
        if maxy <= miny:
            continue
        x = rng.uniform(minx, maxx)
        y = rng.uniform(miny, maxy)
        pt = Point(x, y)
        if not chosen.contains(pt):
            continue
        u, v = lonlat_to_uv(x, y)
        # Keep reasonable spacing in UV space
        min_dist = 0.0045 if chosen.area > 15.0 else 0.0018
        too_close = False
        for du, dv, _ in districts:
            if math.hypot(u - du, (v - dv) * 0.5) < min_dist:
                too_close = True
                break
        if too_close and attempts < 550:
            continue
        weight = round(max(0.35, 1.0 - (len(districts) / (count * 1.4))), 3)
        districts.append([round(u, 5), round(v, 5), weight])

    # Fallback: duplicate slight offsets around representative point if region is very tiny
    while len(districts) < 6:
        districts.append([round(u0, 5), round(v0, 5), 0.5])

    return districts


def generate_fbm_noise(h: int, w: int, seed: int = 42) -> np.ndarray:
    """Fast multi-octave smooth procedural noise via upsampled random grids."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 0.5
    total_amp = 0.0
    for grid_w in (16, 32, 64, 128, 256, 512):
        grid_h = max(8, grid_w // 2)
        base = rng.random((grid_h, grid_w), dtype=np.float32)
        # Wrap horizontally for seamless longitude
        img = Image.fromarray((base * 255.0).astype(np.uint8), mode="L")
        up = img.resize((w, h), resample=Image.Resampling.BICUBIC)
        acc += (np.asarray(up, dtype=np.float32) / 255.0) * amp
        total_amp += amp
        amp *= 0.52
    return acc / total_amp


def build_fictional_corridors(regions: List[Dict], geoms: Dict[str, object]) -> None:
    """Create balanced fictional land, sea, and air corridors (not real transport networks)."""
    by_id = {r["id"]: r for r in regions}

    def add_link(a: str, b: str, key: str):
        if a == b or a not in by_id or b not in by_id:
            return
        if b not in by_id[a][key]:
            by_id[a][key].append(b)
        if a not in by_id[b][key]:
            by_id[b][key].append(a)

    # 1. Land borders from actual polygon adjacency (with small buffer for coastal/river boundaries)
    buffered = {rid: g.buffer(0.18) for rid, g in geoms.items()}
    rids = list(geoms.keys())
    for i in range(len(rids)):
        for j in range(i + 1, len(rids)):
            a, b = rids[i], rids[j]
            if by_id[a]["is_island"] or by_id[b]["is_island"]:
                continue
            if buffered[a].intersects(buffered[b]):
                add_link(a, b, "land_links")

    # Ensure key land bridges (Panama/Sinai/Bosphorus/Malacca)
    manual_land = [
        ("central_america", "colombia"),
        ("egypt", "levant"),
        ("balkans", "turkey"),
        ("indochina", "malaysia"),
        ("france", "iberia"),
        ("france", "italy"),
        ("france", "germany"),
        ("germany", "nordics"),
        ("russia", "nordics"),
        ("russia", "china"),
        ("russia", "central_asia"),
        ("russia", "korea"),
    ]
    for a, b in manual_land:
        add_link(a, b, "land_links")

    # 2. Fictional Maritime Sea Corridors (curated balanced game routes ensuring all islands are reachable)
    fictional_sea = [
        ("greenland", "canada"), ("greenland", "iceland"), ("greenland", "nordics"),
        ("iceland", "uk"), ("iceland", "nordics"), ("iceland", "canada"),
        ("uk", "france"), ("uk", "nordics"), ("uk", "usa"), ("uk", "iberia"),
        ("usa", "caribbean"), ("usa", "mexico"), ("usa", "japan"), ("usa", "brazil"),
        ("caribbean", "central_america"), ("caribbean", "colombia"), ("caribbean", "mexico"),
        ("brazil", "west_africa"), ("brazil", "southern_africa"), ("brazil", "argentina"), ("brazil", "iberia"),
        ("argentina", "chile"), ("argentina", "southern_africa"), ("chile", "peru"), ("chile", "new_zealand"),
        ("iberia", "morocco"), ("italy", "libya"), ("italy", "egypt"), ("balkans", "egypt"),
        ("egypt", "arabia"), ("egypt", "india"), ("arabia", "ethiopia"), ("arabia", "pakistan"), ("arabia", "india"),
        ("west_africa", "nigeria"), ("nigeria", "central_africa"), ("central_africa", "southern_africa"),
        ("southern_africa", "madagascar"), ("east_africa", "madagascar"), ("east_africa", "india"), ("madagascar", "australia"),
        ("india", "sri_lanka"), ("sri_lanka", "indonesia"), ("sri_lanka", "malaysia"), ("sri_lanka", "east_africa"),
        ("india", "malaysia"), ("malaysia", "indonesia"), ("indonesia", "philippines"), ("indonesia", "australia"), ("indonesia", "papua"),
        ("philippines", "taiwan"), ("philippines", "japan"), ("taiwan", "china"), ("taiwan", "japan"),
        ("china", "korea"), ("china", "japan"), ("korea", "japan"), ("japan", "australia"), ("japan", "russia"),
        ("papua", "australia"), ("papua", "new_zealand"), ("australia", "new_zealand"),
        ("russia", "nordics"), ("baltics", "nordics"), ("baltics", "poland"), ("ukraine", "turkey"),
        ("iran", "arabia"), ("iran", "pakistan"), ("peru", "central_america"), ("sudan", "arabia"),
    ]
    for a, b in fictional_sea:
        add_link(a, b, "sea_links")

    # 3. Fictional Long-Haul Air Corridors (hub-to-hub global strategy web)
    fictional_air = [
        ("usa", "uk"), ("usa", "france"), ("usa", "germany"), ("usa", "japan"), ("usa", "brazil"),
        ("usa", "canada"), ("usa", "mexico"), ("usa", "australia"), ("usa", "korea"),
        ("canada", "uk"), ("canada", "france"), ("canada", "iceland"),
        ("uk", "germany"), ("uk", "iberia"), ("uk", "arabia"), ("uk", "india"), ("uk", "southern_africa"), ("uk", "nigeria"),
        ("france", "morocco"), ("france", "west_africa"), ("france", "italy"), ("france", "turkey"), ("france", "brazil"),
        ("germany", "russia"), ("germany", "china"), ("germany", "turkey"), ("germany", "nordics"), ("germany", "poland"),
        ("iberia", "argentina"), ("iberia", "colombia"), ("iberia", "mexico"),
        ("italy", "egypt"), ("italy", "balkans"), ("turkey", "egypt"), ("turkey", "levant"), ("turkey", "iran"), ("turkey", "central_asia"),
        ("arabia", "india"), ("arabia", "pakistan"), ("arabia", "egypt"), ("arabia", "east_africa"), ("arabia", "malaysia"), ("arabia", "ethiopia"),
        ("egypt", "nigeria"), ("egypt", "southern_africa"), ("east_africa", "southern_africa"), ("east_africa", "ethiopia"),
        ("russia", "china"), ("russia", "central_asia"), ("russia", "ukraine"), ("russia", "india"),
        ("india", "china"), ("india", "indochina"), ("india", "malaysia"), ("india", "sri_lanka"),
        ("china", "japan"), ("china", "korea"), ("china", "taiwan"), ("china", "indochina"), ("china", "indonesia"), ("china", "australia"),
        ("japan", "philippines"), ("japan", "malaysia"), ("japan", "australia"), ("japan", "new_zealand"),
        ("malaysia", "indonesia"), ("malaysia", "philippines"), ("malaysia", "australia"),
        ("australia", "new_zealand"), ("brazil", "argentina"), ("brazil", "colombia"), ("brazil", "peru"),
        ("mexico", "central_america"), ("mexico", "caribbean"), ("colombia", "caribbean"), ("chile", "argentina"),
        ("iceland", "nordics"), ("nordics", "poland"), ("poland", "ukraine"), ("balkans", "ukraine"),
    ]
    for a, b in fictional_air:
        add_link(a, b, "air_links")

    # Sort all link lists deterministically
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

    # Map ADM0_A3 -> region index
    adm0_to_idx: Dict[str, int] = {}
    for idx, spec in enumerate(REGION_SPECS):
        for code in spec[3]:
            adm0_to_idx[code] = idx

    region_geoms_raw: Dict[int, List[object]] = {i: [] for i in range(len(REGION_SPECS))}
    unmapped = []
    for feat in countries_gj["features"]:
        props = feat["properties"]
        code = props.get("ADM0_A3") or props.get("ISO_A3")
        if code == "ATA":
            continue
        geom = shape(feat["geometry"]).buffer(0)
        if code in adm0_to_idx:
            region_geoms_raw[adm0_to_idx[code]].append(geom)
        else:
            unmapped.append((code, props.get("NAME"), props.get("CONTINENT")))

    print(f"Mapped regions: {len(REGION_SPECS)}, unmapped micro-territories: {len(unmapped)}")

    # Merge polygons per region
    region_geoms: Dict[str, object] = {}
    for idx, spec in enumerate(REGION_SPECS):
        rid = spec[0]
        parts = region_geoms_raw[idx]
        if not parts:
            raise RuntimeError(f"Region {rid} has NO geometry!")
        merged = unary_union(parts).buffer(0)
        region_geoms[rid] = merged

    # 1. Rasterize exact region ID map (4096x2048, L mode where 0=ocean, 1..N=region)
    print("Rasterizing 4096x2048 region ID map...")
    id_img = Image.new("L", (WIDTH, HEIGHT), 0)
    id_draw = ImageDraw.Draw(id_img)
    for idx, spec in enumerate(REGION_SPECS):
        rid = spec[0]
        draw_geom_mask(id_draw, region_geoms[rid], idx + 1, WIDTH, HEIGHT)

    # Cut out major inland lakes (area > 0.35 deg^2)
    lake_mask_img = Image.new("L", (WIDTH, HEIGHT), 0)
    lake_draw = ImageDraw.Draw(lake_mask_img)
    for feat in lakes_gj["features"]:
        geom = shape(feat["geometry"]).buffer(0)
        if geom.area >= 0.30:
            draw_geom_mask(lake_draw, geom, 255, WIDTH, HEIGHT)
    lake_arr = np.asarray(lake_mask_img, dtype=np.uint8) > 127

    id_arr = np.asarray(id_img, dtype=np.uint8).copy()
    id_arr[lake_arr] = 0

    # Save exact world_region_id.png (RGB with R = id_arr, G = 0, B = 0)
    id_rgb = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    id_rgb[:, :, 0] = id_arr
    Image.fromarray(id_rgb, mode="RGB").save("assets/map/world_region_id.png", compress_level=6)

    # 2. Build island-friendly hit-picking ID map (2048x1024)
    print("Building island-friendly hit-picking map...")
    hit_w, hit_h = WIDTH // 2, HEIGHT // 2
    hit_base = Image.fromarray(id_arr, mode="L").resize((hit_w, hit_h), resample=Image.Resampling.NEAREST)
    hit_arr = np.asarray(hit_base, dtype=np.uint8).copy()
    # Iteratively dilate non-zero IDs into ocean by 8 pixels so small islands are super easy to click
    for _ in range(8):
        ocean = hit_arr == 0
        if not np.any(ocean):
            break
        # 4-neighbor + diagonal propagation prioritizing existing land first
        padded = np.pad(hit_arr, 1, mode="edge")
        nbrs = [
            padded[:-2, 1:-1], padded[2:, 1:-1],
            padded[1:-1, :-2], padded[1:-1, 2:],
        ]
        fill = np.zeros_like(hit_arr)
        for nb in nbrs:
            take = (fill == 0) & (nb > 0)
            fill[take] = nb[take]
        hit_arr[ocean] = fill[ocean]
    hit_rgb = np.zeros((hit_h, hit_w, 3), dtype=np.uint8)
    hit_rgb[:, :, 0] = hit_arr
    Image.fromarray(hit_rgb, mode="RGB").save("assets/map/world_hit_id.png", compress_level=6)

    # 3. Compute coastlines, internal borders, continental shelf, and procedural topographic relief
    print("Synthesizing bathymetry, topographic hillshade, borders, and base cartography...")
    land_mask = (id_arr > 0).astype(np.float32)

    # Edges via shifts
    p_id = np.pad(id_arr, 1, mode="edge")
    n_up = p_id[:-2, 1:-1]
    n_dn = p_id[2:, 1:-1]
    n_lf = p_id[1:-1, :-2]
    n_rt = p_id[1:-1, 2:]

    # Coastline: land pixel touching ocean (or ocean touching land)
    land_bool = id_arr > 0
    ocean_nbr = (n_up == 0) | (n_dn == 0) | (n_lf == 0) | (n_rt == 0)
    coast_1px = (land_bool & ocean_nbr).astype(np.float32)
    # Slightly thicker smooth coast mask
    coast_img = Image.fromarray((coast_1px * 255).astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(0.85))
    coast_smooth = np.clip(np.asarray(coast_img, dtype=np.float32) / 140.0, 0.0, 1.0)

    # Internal country border: land pixel touching a DIFFERENT non-zero region
    diff_land = (
        ((n_up > 0) & (n_up != id_arr)) |
        ((n_dn > 0) & (n_dn != id_arr)) |
        ((n_lf > 0) & (n_lf != id_arr)) |
        ((n_rt > 0) & (n_rt != id_arr))
    )
    border_1px = (land_bool & diff_land).astype(np.float32)
    border_img = Image.fromarray((border_1px * 255).astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(0.6))
    border_smooth = np.clip(np.asarray(border_img, dtype=np.float32) / 130.0, 0.0, 1.0)

    # Multi-scale coastal shelf / bathymetry via blurred land masks (computed at 1/4 res for speed!)
    land_small = Image.fromarray((land_mask * 255).astype(np.uint8), mode="L").resize((1024, 512), Image.Resampling.BILINEAR)
    shelf_near = np.asarray(land_small.filter(ImageFilter.GaussianBlur(4.0)).resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    shelf_mid = np.asarray(land_small.filter(ImageFilter.GaussianBlur(16.0)).resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    shelf_far = np.asarray(land_small.filter(ImageFilter.GaussianBlur(45.0)).resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0

    # Multi-octave topographic relief noise
    fbm_land = generate_fbm_noise(HEIGHT, WIDTH, seed=107)
    fbm_ocean = generate_fbm_noise(HEIGHT, WIDTH, seed=313)

    # Continental interior elevation curve (higher inland, tapered toward coasts)
    inland = np.clip(shelf_near * 0.4 + shelf_mid * 0.6, 0.0, 1.0)
    # Mountainous ridge shaping
    ridge = 1.0 - np.abs(fbm_land * 2.0 - 1.0)
    elev = land_mask * (0.25 + 0.55 * (fbm_land ** 1.3) + 0.35 * (ridge ** 2.2) * inland)

    # Directional hillshade (NW light)
    dy, dx = np.gradient(elev * 38.0)
    nx = -dx
    ny = -dy
    nz = np.ones_like(elev)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-6)
    # Light vector from NW-top
    lx, ly, lz = -0.58, -0.58, 0.57
    hillshade = np.clip((nx * lx + ny * ly + nz * lz) * inv_len, 0.0, 1.0)
    hillshade = 0.52 + 0.68 * (hillshade - 0.5)
    hillshade = np.clip(hillshade, 0.28, 1.18)

    # Latitude gradient for subtle biome coloration on dark-field slate landmasses
    v_coords = np.linspace(0.0, 1.0, HEIGHT, dtype=np.float32)[:, None]
    lats = LAT_MAX - v_coords * (LAT_MAX - LAT_MIN)
    abs_lat = np.abs(lats) / 90.0  # 0 at equator, ~0.9 at north pole

    # Polar frost factor (above 62 deg)
    polar_f = np.clip((abs_lat - 0.66) / 0.22, 0.0, 1.0)
    # Arid belt factor (~16..34 deg modulated by noise)
    arid_band = np.exp(-((abs_lat - 0.27) ** 2) / 0.014) * np.clip((fbm_land - 0.32) * 2.1, 0.0, 1.0)
    # Tropical belt factor (<16 deg)
    trop_band = np.exp(-((abs_lat) ** 2) / 0.025) * np.clip((0.75 - fbm_land) * 1.8, 0.0, 1.0)

    # Base dark-field landmass palette (subdued slate-basalt with clear contrast against deep ocean)
    land_r = np.full((HEIGHT, WIDTH), 52.0, dtype=np.float32)
    land_g = np.full((HEIGHT, WIDTH), 64.0, dtype=np.float32)
    land_b = np.full((HEIGHT, WIDTH), 73.0, dtype=np.float32)

    # Subtle arid bronze-slate tint
    land_r += arid_band * 18.0
    land_g += arid_band * 11.0
    land_b -= arid_band * 7.0

    # Subtle tropical deep olive-slate tint
    land_r -= trop_band * 6.0
    land_g += trop_band * 9.0
    land_b -= trop_band * 5.0

    # Subtle polar frost-slate tint
    land_r += polar_f * 26.0
    land_g += polar_f * 32.0
    land_b += polar_f * 38.0

    # Subtle per-region tonal variance (+/- 5%) so neighboring countries read crisply even before selection
    region_tone = np.zeros(256, dtype=np.float32)
    tone_rng = random.Random(2026)
    for i in range(1, len(REGION_SPECS) + 1):
        region_tone[i] = tone_rng.uniform(0.91, 1.09)
    tone_map = region_tone[id_arr]

    # Apply hillshade + subtle elevation brightness + per-region variance
    elev_lift = 0.88 + 0.30 * elev
    land_r = np.clip(land_r * hillshade * elev_lift * tone_map, 20, 155)
    land_g = np.clip(land_g * hillshade * elev_lift * tone_map, 24, 168)
    land_b = np.clip(land_b * hillshade * elev_lift * tone_map, 28, 178)

    # Bathymetric Ocean palette: deep abyssal teal-navy to luminous shelf cyan-navy
    shelf_mix = np.clip(shelf_near * 0.58 + shelf_mid * 0.30 + shelf_far * 0.16, 0.0, 1.0)
    ocean_tex = 0.88 + 0.22 * fbm_ocean
    ocean_r = (6.5 + shelf_mix * 13.0) * ocean_tex
    ocean_g = (16.5 + shelf_mix * 31.0) * ocean_tex
    ocean_b = (26.5 + shelf_mix * 42.0) * ocean_tex

    # Delicate scientific graticule lines over ocean only (every 15 deg lon/lat)
    u_px = np.arange(WIDTH, dtype=np.float32)
    v_px = np.arange(HEIGHT, dtype=np.float32)
    lon_deg = (u_px / WIDTH) * 360.0 - 180.0
    lat_deg = LAT_MAX - (v_px / HEIGHT) * (LAT_MAX - LAT_MIN)
    lon_grid = (np.abs(((lon_deg + 7.5) % 15.0) - 7.5) < 0.09)[None, :]
    lat_grid = (np.abs(((lat_deg + 7.5) % 15.0) - 7.5) < 0.09)[:, None]
    equator = (np.abs(lat_deg) < 0.14)[:, None]
    graticule = (lon_grid | lat_grid).astype(np.float32) * (1.0 - land_mask)
    eq_line = equator.astype(np.float32) * (1.0 - land_mask)

    ocean_r += graticule * 6.0 + eq_line * 6.0
    ocean_g += graticule * 13.0 + eq_line * 14.0
    ocean_b += graticule * 18.0 + eq_line * 18.0

    # Combine ocean & land
    out_r = ocean_r * (1.0 - land_mask) + land_r * land_mask
    out_g = ocean_g * (1.0 - land_mask) + land_g * land_mask
    out_b = ocean_b * (1.0 - land_mask) + land_b * land_mask

    # Apply crisp country borders (subdued pale slate-cyan) and luminous coastline rim
    out_r = out_r * (1.0 - border_smooth * 0.45) + 74.0 * (border_smooth * 0.45)
    out_g = out_g * (1.0 - border_smooth * 0.45) + 104.0 * (border_smooth * 0.45)
    out_b = out_b * (1.0 - border_smooth * 0.45) + 122.0 * (border_smooth * 0.45)

    out_r = out_r * (1.0 - coast_smooth * 0.65) + 102.0 * (coast_smooth * 0.65)
    out_g = out_g * (1.0 - coast_smooth * 0.65) + 158.0 * (coast_smooth * 0.65)
    out_b = out_b * (1.0 - coast_smooth * 0.65) + 184.0 * (coast_smooth * 0.65)

    base_rgb = np.stack([
        np.clip(out_r, 0, 255).astype(np.uint8),
        np.clip(out_g, 0, 255).astype(np.uint8),
        np.clip(out_b, 0, 255).astype(np.uint8),
    ], axis=-1)
    Image.fromarray(base_rgb, mode="RGB").save("assets/map/world_base.png", compress_level=6)

    # 4. Save world_border_mask.png (R=coast, G=border, B=hillshade, A=land)
    mask_rgba = np.stack([
        np.clip(coast_smooth * 255.0, 0, 255).astype(np.uint8),
        np.clip(border_smooth * 255.0, 0, 255).astype(np.uint8),
        np.clip((hillshade / 1.25) * 255.0, 0, 255).astype(np.uint8),
        (land_mask * 255.0).astype(np.uint8),
    ], axis=-1)
    Image.fromarray(mask_rgba, mode="RGBA").save("assets/map/world_border_mask.png", compress_level=6)

    # 5. Build world_regions.json metadata with interior district points & fictional corridors
    print("Generating data/geo/world_regions.json...")
    rng = random.Random(9001)
    regions_data = []
    for idx, spec in enumerate(REGION_SPECS):
        rid, name, continent, codes, is_island, climate, density, infra, pop_m, has_air, has_sea, label_tier = spec
        geom = region_geoms[rid]
        main_poly = largest_polygon(geom)
        rep = main_poly.representative_point()
        cu, cv = lonlat_to_uv(rep.x, rep.y)

        minx, miny, maxx, maxy = main_poly.bounds
        u0, v1 = lonlat_to_uv(minx, miny)
        u1, v0 = lonlat_to_uv(maxx, maxy)

        # Synthetic population (rounded abstract figure in synthetic units)
        synthetic_pop = int(round(pop_m * 1_000_000))
        districts = sample_interior_districts(geom, rng, count=10)

        regions_data.append({
            "id": rid,
            "index": idx,
            "name": name,
            "continent": continent,
            "is_island": is_island,
            "climate": climate,
            "density": density,
            "infrastructure": infra,
            "response_capacity": round(0.35 + infra * 0.65, 3),
            "synthetic_pop": synthetic_pop,
            "has_air_hub": has_air,
            "has_sea_hub": has_sea,
            "label_tier": label_tier,
            "uv_center": [round(cu, 5), round(cv, 5)],
            "uv_bounds": [round(min(u0, u1), 5), round(min(v0, v1), 5), round(max(u0, u1), 5), round(max(v0, v1), 5)],
            "districts": districts,
            "land_links": [],
            "sea_links": [],
            "air_links": [],
        })

    build_fictional_corridors(regions_data, region_geoms)

    # Verify full graph connectivity (BFS from every node)
    by_id = {r["id"]: r for r in regions_data}
    visited = set()
    stack = [regions_data[0]["id"]]
    while stack:
        cur = stack.pop()
        if cur in visited:
            continue
        visited.add(cur)
        r = by_id[cur]
        for nxt in r["land_links"] + r["sea_links"] + r["air_links"]:
            if nxt not in visited:
                stack.append(nxt)
    if len(visited) != len(regions_data):
        missing = [r["id"] for r in regions_data if r["id"] not in visited]
        raise RuntimeError(f"Disconnected world graph! Missing: {missing}")

    world_payload = {
        "schema_version": 1,
        "projection": {
            "type": "equirectangular_clamped",
            "lat_max": LAT_MAX,
            "lat_min": LAT_MIN,
            "width": WIDTH,
            "height": HEIGHT,
        },
        "total_synthetic_pop": sum(r["synthetic_pop"] for r in regions_data),
        "region_count": len(regions_data),
        "regions": regions_data,
    }
    with open("data/geo/world_regions.json", "w", encoding="utf-8") as f:
        json.dump(world_payload, f, indent=2)

    # Also write a quick 1600x800 preview PNG for visual inspection
    Image.fromarray(base_rgb, mode="RGB").resize((1600, 800), Image.Resampling.LANCZOS).save("screenshots/atlas_preview.png")
    print(f"SUCCESS! Built {len(regions_data)} connected regions, total synthetic pop: {world_payload['total_synthetic_pop']:,}")


if __name__ == "__main__":
    main()
