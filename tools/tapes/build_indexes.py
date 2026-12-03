"""Rebuild both tape indexes from every spec file.

vhs.py and film.py each rewrite their index from the one spec they were run with, so a run on the real-events
spec (tapes_hist*.json) would drop every trait and event tape, and the other way round. Run this after any tape
build to list them all:

    python tools/tapes/build_indexes.py

assets/tapes/index.json       <- tapes.json + tapes_hist.json            (1997 camcorder tapes, 2019 and today)
assets/tapes_1919/index.json  <- tapes_1919.json + tapes_hist_1919.json  (old films, 1919)

Numbering follows spec order, so the trait and event tapes keep their numbers and the real-event tapes (hi_*)
come after them. A tape whose .ogv hasn't been encoded yet is left out, as before.
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import film  # noqa: E402
import vhs  # noqa: E402


def merged(*names):
    out = {"tapes": {}}
    for n in names:
        spec = json.load(open(os.path.join(HERE, n), encoding="utf-8"))
        for tid, t in spec["tapes"].items():
            out["tapes"][tid] = copy.deepcopy(t)
    return out


def main():
    cam = merged("tapes.json", "tapes_hist.json")
    for tid, t in cam["tapes"].items():
        if tid.startswith("hi_"):
            t.setdefault("music", "archive")
    vhs.write_index(cam)

    old = merged("tapes_1919.json", "tapes_hist_1919.json")
    for tid, t in old["tapes"].items():
        if tid.startswith("hi_"):
            t.setdefault("film", {}).setdefault("music", "newsreel")
    film.write_index(old)

    for path in (vhs.OUT_ASSETS, film.OUT_ASSETS):
        idx = json.load(open(os.path.join(path, "index.json"), encoding="utf-8"))
        kinds = {}
        for tid in idx:
            k = tid.split("_")[0]
            kinds[k] = kinds.get(k, 0) + 1
        print(os.path.relpath(os.path.join(path, "index.json"), os.path.dirname(os.path.dirname(HERE))), len(idx), kinds)


if __name__ == "__main__":
    main()
