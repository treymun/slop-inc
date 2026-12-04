"""Builds data/geo/cities.json: the cities the map names when you zoom in close.

Source (public domain, not kept in the repo): Natural Earth 10m populated places (simple), from
https://naciscdn.org/naturalearth/10m/cultural/ne_10m_populated_places_simple.zip

Usage (from the repo root): python tools/build_cities.py <ne_10m_populated_places_simple.dbf>

Keeps national capitals and every place of 150,000 people or more (about 2,500), biggest first. Each entry is
[name, longitude, latitude, population, capital (1/0)]; the map shows them by population as you zoom in.
"""

import json
import struct
import sys

MIN_POP = 150_000
# The source mostly uses English names (Munich, Cologne) but keeps a few local ones; the map stays in English
ENGLISH = {"København": "Copenhagen", "Antwerpen": "Antwerp", "Göteborg": "Gothenburg", "Nürnberg": "Nuremberg"}


def read_dbf(path):
    data = open(path, "rb").read()
    n_rec = struct.unpack("<I", data[4:8])[0]
    hdr_len, rec_len = struct.unpack("<HH", data[8:12])
    descs = []
    off = 32
    while data[off] != 0x0D:
        descs.append((data[off:off + 11].split(b"\x00")[0].decode("ascii").lower(), data[off + 16]))
        off += 32
    for r in range(n_rec):
        p = hdr_len + r * rec_len + 1
        row = {}
        for name, flen in descs:
            row[name] = data[p:p + flen].decode("utf-8", "replace").strip()
            p += flen
        yield row


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    out = []
    for r in read_dbf(sys.argv[1]):
        try:
            pop = int(float(r["pop_max"] or 0))
            lat = float(r["latitude"])
            lon = float(r["longitude"])
        except ValueError:
            continue
        cap = 1 if r.get("adm0cap", "0").startswith("1") else 0
        if pop < MIN_POP and not cap:
            continue
        if not (-56.5 < lat < 82.5):
            continue
        name = r["name"] or r["nameascii"]
        if any(ord(ch) > 0xFF for ch in name):   # beyond Latin-1 (Ōsaka, Łódź): not every map font has the glyphs
            name = r["nameascii"] or name
        name = ENGLISH.get(name, name)
        name = " ".join(name.split())             # the source has "St.  Petersburg", "Washington,  D.C."
        out.append([name, round(lon, 3), round(lat, 3), pop, cap])
    out.sort(key=lambda c: -c[3])
    kept = []                                    # the source lists a few places twice (Vila Velha, Al Hillah)
    for c in out:
        if not any(k[0] == c[0] and abs(k[1] - c[1]) < 0.5 and abs(k[2] - c[2]) < 0.5 for k in kept):
            kept.append(c)
    out = kept
    with open("data/geo/cities.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"source": "Natural Earth 10m populated places (public domain)", "cities": out}, f, ensure_ascii=False, separators=(",", ":"))
    print("cities", len(out), "capitals", sum(c[4] for c in out))


if __name__ == "__main__":
    main()
