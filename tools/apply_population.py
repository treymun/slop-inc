"""Write real populations into data/geo/world_regions.json (synthetic_pop).

Source: World Bank, indicator SP.POP.TOTL (CC BY 4.0), most recent year per country.
Fetch: https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?format=json&per_page=20000&date=2020:2024
Usage: python tools/apply_population.py <path-to-saved-worldbank-json>

Grouped regions (island groups, folded micro-states) sum their members (`member_codes`).
Places the World Bank doesn't report get documented estimates (ESTIMATES below).
"""

import io
import json
import sys

WB_ALIAS = {"KOS": "XKX"}
ESTIMATES = {
    "TWN": (23_400_000, "Taiwan national statistics, 2024"),
    "ESH": (590_000, "UN estimate"),
    "PSX": (5_500_000, "UN estimate"),
    "CYN": (390_000, "estimate"),
    "SOL": (4_500_000, "estimate"),
}


def main():
    meta, rows = json.load(open(sys.argv[1], encoding="utf-8"))
    latest = {}
    for r in rows:
        code = r.get("countryiso3code") or ""
        v = r.get("value")
        if not code or v is None:
            continue
        yr = int(r["date"])
        if code not in latest or yr > latest[code][1]:
            latest[code] = (float(v), yr)
    path = "data/geo/world_regions.json"
    doc = json.load(io.open(path, encoding="utf-8"))
    missing = []
    changes = []
    for reg in doc["regions"]:
        codes = reg.get("member_codes", [reg["code"]])
        total = 0.0
        srcs = set()
        for c in codes:
            wc = WB_ALIAS.get(c, c)
            if wc in latest:
                total += latest[wc][0]
                srcs.add("World Bank %d" % latest[wc][1])
            elif c in ESTIMATES:
                total += ESTIMATES[c][0]
                srcs.add(ESTIMATES[c][1])
            else:
                missing.append((reg["id"], c))
        if total <= 0:
            continue
        old = reg["synthetic_pop"]
        reg["synthetic_pop"] = int(round(total, -3))
        reg["pop_source"] = ", ".join(sorted(srcs))
        changes.append((reg["id"], old, reg["synthetic_pop"]))
    doc["total_synthetic_pop"] = sum(r["synthetic_pop"] for r in doc["regions"])
    io.open(path, "w", encoding="utf-8", newline="\n").write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    changes.sort(key=lambda x: -abs(x[2] - x[1]))
    for cid, a, b in changes[:15]:
        print(f"{cid}: {a:,} -> {b:,}")
    print("missing:", missing)
    print("world total:", f"{doc['total_synthetic_pop']:,}")


if __name__ == "__main__":
    main()
