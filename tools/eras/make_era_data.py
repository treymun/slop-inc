"""Builds data/geo/eras.json: each country's population and GDP for the three starting eras.

  1919        rough historical estimates for today's borders (Maddison-style), GDP in today's US$
  2019        World Bank 2019 populations; GDP = 2024 figure x 0.78 (world nominal GDP 2019 vs 2024)
  modern      the atlas's World Bank 2024 figures grown to 2026 by continent; GDP as published (2024)

Countries without an explicit figure fall back to a continent ratio against 2024.
Run:  python tools/eras/make_era_data.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ATLAS = os.path.join(ROOT, "data", "geo", "world_regions.json")
OUT = os.path.join(ROOT, "data", "geo", "eras.json")

# --- 1919 populations, millions, today's borders ---------------------------------------------
POP_1919 = {
    # Asia
    "ind": 250, "chn": 450, "idn": 50, "pak": 23, "bgd": 30, "jpn": 56, "phl": 10.3, "vnm": 17,
    "irn": 10, "tur": 13, "tha": 9.2, "mmr": 13.2, "kor": 11, "prk": 6.3, "irq": 3.0, "afg": 6.5,
    "mys": 3.6, "yem": 3.5, "sau": 2.5, "uzb": 4.5, "npl": 5.6, "syr": 2.0, "twn": 3.7, "lka": 4.5,
    "kaz": 6.0, "gul": 0.3, "khm": 2.4, "jor": 0.25, "tjk": 1.0, "aze": 2.3, "isr": 0.7, "tkm": 1.0,
    "kgz": 1.0, "lao": 0.9, "lbn": 0.6, "omn": 0.5, "geo": 2.6, "mng": 0.65, "arm": 0.9, "tls": 0.4,
    "cyp": 0.31, "btn": 0.2,
    # Europe
    "rus": 89, "deu": 61, "gbr": 44, "fra": 39, "ita": 37.5, "esp": 21.3, "ukr": 26, "pol": 24,
    "rou": 12.5, "nld": 6.8, "bel": 7.7, "cze": 10.0, "prt": 6.0, "swe": 5.9, "grc": 5.0, "hun": 8.0,
    "aut": 6.4, "blr": 5.0, "che": 3.9, "srb": 4.0, "bgr": 4.8, "wbk": 2.5, "dnk": 3.1, "fin": 3.1,
    "nor": 2.6, "svk": 3.0, "irl": 3.1, "hrv": 3.4, "bih": 1.9, "ltu": 2.1, "mda": 2.3, "svn": 1.05,
    "lva": 1.6, "est": 1.1, "isl": 0.095,
    # North America
    "usa": 105, "mex": 14.3, "can": 8.6, "gtm": 1.3, "hti": 2.1, "dom": 0.9, "cub": 2.9, "hnd": 0.8,
    "cbn": 3.3, "nic": 0.64, "slv": 1.2, "cri": 0.45, "pan": 0.45, "blz": 0.045, "grl": 0.014,
    # South America
    "bra": 27, "col": 6.0, "arg": 8.9, "per": 5.0, "ven": 2.4, "chl": 3.75, "ecu": 1.9, "bol": 2.0,
    "pry": 0.7, "ury": 1.4, "guy": 0.3, "sur": 0.11,
    # Africa
    "nga": 18.5, "eth": 9.5, "egy": 13.0, "cod": 9.5, "tza": 4.2, "zaf": 6.9, "ken": 2.6, "sdn": 4.0,
    "ssd": 1.5, "uga": 3.0, "dza": 5.8, "mar": 5.0, "ago": 3.0, "moz": 3.7, "gha": 2.3, "mdg": 3.4,
    "civ": 1.8, "cmr": 2.5, "ner": 1.7, "mli": 2.2, "bfa": 2.5, "mwi": 1.2, "zmb": 1.0, "sen": 1.5,
    "tcd": 1.2, "som": 1.1, "zwe": 1.0, "gin": 1.8, "ben": 1.0, "rwa": 1.6, "bdi": 1.4, "tun": 2.1,
    "sle": 1.5, "tgo": 0.75, "lby": 0.8, "cog": 0.5, "lbr": 0.7, "caf": 0.8, "mrt": 0.3, "eri": 0.4,
    "nam": 0.23, "gab": 0.4, "bwa": 0.15, "lso": 0.5, "gnb": 0.3, "gnq": 0.1, "swz": 0.11, "dji": 0.07,
    # Oceania
    "aus": 5.4, "png": 1.0, "nzl": 1.2, "pac": 0.45,
}
RATIO_1919 = {"Africa": 0.10, "Asia": 0.25, "Europe": 0.62, "North America": 0.25, "South America": 0.13, "Oceania": 0.2}

# GDP per person in 1919, today's US$ (Maddison 1920 in 1990 int$, x ~2.1)
GDPPC_1919 = {
    "usa": 11600, "can": 9000, "gbr": 9500, "deu": 6700, "fra": 6800, "ita": 5400, "nld": 9500,
    "bel": 9000, "che": 10000, "swe": 7000, "dnk": 9500, "nor": 6800, "aus": 11000, "nzl": 11000,
    "arg": 7300, "ury": 7000, "chl": 5800, "jpn": 3600, "rus": 2100, "esp": 5000, "prt": 3000,
    "chn": 1150, "ind": 1330, "pak": 1330, "bgd": 1330, "zaf": 3000, "egy": 2000, "mex": 3800,
    "cub": 4000, "irl": 6000, "aut": 5600, "cze": 5200, "fin": 4300, "isl": 5000, "twn": 2100,
    "kor": 1900, "prk": 1900, "bra": 2000, "ven": 2600, "col": 2900, "per": 2700,
}
GDPPC_1919_CONT = {"Africa": 1250, "Asia": 1300, "Europe": 4500, "North America": 3000, "South America": 3000, "Oceania": 2500}

# --- 2019 populations, millions (World Bank 2019) ---------------------------------------------
POP_2019 = {
    "ind": 1383, "chn": 1407.7, "usa": 328.3, "idn": 270.6, "pak": 225, "bgd": 163, "nga": 203,
    "bra": 211, "rus": 144.4, "eth": 112, "mex": 125, "jpn": 126.6, "egy": 100.4, "phl": 108,
    "cod": 92, "vnm": 96.5, "irn": 85.6, "tur": 83.4, "deu": 83.1, "tha": 71.3, "gbr": 66.8,
    "tza": 58, "fra": 67.4, "zaf": 58.6, "ita": 59.7, "ken": 51.8, "mmr": 53, "col": 50.2,
    "kor": 51.8, "sdn": 42.8, "uga": 44.3, "esp": 47.1, "dza": 43.0, "irq": 39.3, "arg": 44.9,
    "afg": 37.8, "mys": 38.2, "can": 37.6, "yem": 29.2, "mar": 36.5, "ago": 31.8, "ukr": 44.4,
    "pol": 37.97, "uzb": 33.6, "sau": 34.3, "moz": 30.4, "gha": 30.4, "per": 32.5, "mdg": 26.9,
    "civ": 25.7, "npl": 28.6, "cmr": 25.9, "ven": 28.5, "aus": 25.4, "ner": 23.3, "prk": 25.7,
    "syr": 20.4, "mli": 19.7, "bfa": 20.3, "twn": 23.6, "lka": 21.8, "mwi": 18.6, "zmb": 17.9,
    "sen": 18.6, "kaz": 18.5, "tcd": 15.9, "chl": 19.0, "rou": 19.4, "som": 15.4, "gul": 18.3,
    "gtm": 16.6, "ecu": 17.4, "nld": 17.3, "khm": 16.5, "zwe": 15.4, "gin": 12.8, "ben": 11.8,
    "rwa": 12.6, "bdi": 11.5, "bel": 12.1, "bol": 11.5, "tun": 11.7, "ssd": 11.1, "hti": 11.3,
    "jor": 10.1, "dom": 10.7, "cub": 11.3, "cze": 10.67, "hnd": 9.75, "prt": 10.29, "tjk": 9.3,
    "png": 8.8, "swe": 10.28, "grc": 10.72, "aze": 10.0, "isr": 9.05, "hun": 9.77, "aut": 8.88,
    "blr": 9.42, "che": 8.57, "sle": 7.8, "tgo": 8.1, "cbn": 7.7, "tkm": 6.0, "lby": 6.8,
    "kgz": 6.46, "lao": 7.17, "pry": 7.04, "nic": 6.5, "srb": 6.95, "bgr": 6.98, "wbk": 6.6, "slv": 6.3,
    "cog": 5.4, "dnk": 5.81, "lbn": 6.0, "fin": 5.52, "lbr": 4.9, "nor": 5.35, "svk": 5.45,
    "irl": 4.94, "caf": 4.7, "nzl": 4.98, "omn": 4.97, "mrt": 4.5, "cri": 5.05, "pan": 4.25,
    "hrv": 4.07, "geo": 3.72, "eri": 3.5, "mng": 3.23, "ury": 3.46, "bih": 3.30, "arm": 2.96,
    "nam": 2.49, "ltu": 2.79, "pac": 2.4, "gab": 2.24, "bwa": 2.3, "mda": 2.66, "lso": 2.13,
    "gnb": 1.92, "svn": 2.09, "gnq": 1.36, "lva": 1.91, "tls": 1.28, "est": 1.33, "cyp": 1.20,
    "swz": 1.15, "dji": 0.97, "guy": 0.78, "btn": 0.76, "sur": 0.58, "blz": 0.39, "isl": 0.36,
    "grl": 0.056,
}
RATIO_2019 = {"Africa": 0.88, "Asia": 0.96, "Europe": 1.0, "North America": 0.97, "South America": 0.96, "Oceania": 0.95}
GDP_2019_MULT = 0.78

# --- Modern day: 2024 grown two years -----------------------------------------------------------
GROWTH_2026 = {"Africa": 1.048, "Asia": 1.014, "Europe": 0.997, "North America": 1.010, "South America": 1.012, "Oceania": 1.024}


def main() -> None:
    with open(ATLAS, encoding="utf-8") as f:
        regions = json.load(f)["regions"]
    out = {"schema_version": 1, "note": "Generated by tools/eras/make_era_data.py", "eras": {"e1919": {}, "e2019": {}, "modern": {}}}
    tot = {"e1919": 0.0, "e2019": 0.0, "modern": 0.0}
    gdp_tot = {"e1919": 0.0, "e2019": 0.0, "modern": 0.0}
    for r in regions:
        rid, cont = r["id"], r["continent"]
        p24 = float(r["synthetic_pop"])
        g24 = float(r.get("gdp_usd", 0.0))
        p19 = POP_1919[rid] * 1e6 if rid in POP_1919 else p24 * RATIO_1919[cont]
        g19 = p19 * GDPPC_1919.get(rid, GDPPC_1919_CONT[cont])
        p2019 = POP_2019[rid] * 1e6 if rid in POP_2019 else p24 * RATIO_2019[cont]
        pm = p24 * GROWTH_2026[cont]
        out["eras"]["e1919"][rid] = {"pop": int(round(max(p19, 5000.0))), "gdp": int(round(g19))}
        out["eras"]["e2019"][rid] = {"pop": int(round(p2019)), "gdp": int(round(g24 * GDP_2019_MULT))}
        out["eras"]["modern"][rid] = {"pop": int(round(pm)), "gdp": int(round(g24))}
        for k, p, g in (("e1919", p19, g19), ("e2019", p2019, g24 * GDP_2019_MULT), ("modern", pm, g24)):
            tot[k] += p
            gdp_tot[k] += g
    missing = [r["id"] for r in regions if r["id"] not in POP_1919 or r["id"] not in POP_2019]
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    for k in tot:
        print("%-7s population %.3f bn   GDP $%.1f tn" % (k, tot[k] / 1e9, gdp_tot[k] / 1e12))
    if missing:
        print("fallback ratios used for:", missing)


if __name__ == "__main__":
    main()
