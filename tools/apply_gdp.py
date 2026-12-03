"""Write real GDP (current US$) into data/geo/world_regions.json.

Source: World Bank, indicator NY.GDP.MKTP.CD (CC BY 4.0), most recent year per country.
Fetch: https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.CD?format=json&per_page=20000&date=2018:2024
Usage: python tools/apply_gdp.py <path-to-saved-worldbank-json>

Countries the World Bank doesn't report get documented estimates (see ESTIMATES below).
"""

import io
import json
import sys

# ISO3 codes where the World Bank uses a different code
WB_ALIAS = {"KOS": "XKX"}

# Not in the World Bank series: published estimates (US$, year, source)
ESTIMATES = {
    "TWN": (7.95e11, 2024, "IMF World Economic Outlook estimate"),
    "PRK": (3.0e10, 2023, "Bank of Korea estimate"),
    "ERI": (2.6e9, 2023, "IMF estimate"),
    "SSD": (5.3e9, 2024, "IMF estimate"),
    # Uninhabited / research-station territories: nominal placeholder so the game has a value
    "ATF": (5.0e7, 2024, "placeholder (no resident economy)"),
    "HMD": (1.0e7, 2024, "placeholder (no resident economy)"),
    "SGS": (1.0e7, 2024, "placeholder (no resident economy)"),
}


def main():
    meta, rows = json.load(open(sys.argv[1], encoding="utf-8"))
    best = {}
    for r in rows:
        c, v = r["countryiso3code"], r["value"]
        if not c or v is None:
            continue
        y = int(r["date"])
        if c not in best or y > best[c][0]:
            best[c] = (y, float(v))
    path = "data/geo/world_regions.json"
    doc = json.load(io.open(path, encoding="utf-8"))
    flagged = []
    for reg in doc["regions"]:
        code = reg["code"]
        wb = WB_ALIAS.get(code, code)
        if wb in best:
            y, v = best[wb]
            reg["gdp_usd"] = round(v)
            reg["gdp_year"] = y
            reg["gdp_source"] = "World Bank"
        elif code in ESTIMATES:
            v, y, src = ESTIMATES[code]
            reg["gdp_usd"] = round(v)
            reg["gdp_year"] = y
            reg["gdp_source"] = src
            flagged.append(code)
        else:
            raise SystemExit(f"no GDP for {code} {reg['name']}")
    io.open(path, "w", encoding="utf-8", newline="\n").write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    total = sum(r["gdp_usd"] for r in doc["regions"])
    print(f"GDP written for {len(doc['regions'])} countries, world total ${total / 1e12:.1f}T; estimates: {flagged}")


if __name__ == "__main__":
    main()
