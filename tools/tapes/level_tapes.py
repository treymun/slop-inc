"""Measure every symptom tape's soundtrack and write a playback gain per tape, so tapes sit at a similar loudness
without re-encoding them (TapeMonitor applies the gain). The spread is narrowed, not flattened: a tape keeps up to
+-2 dB of its own character around the target, and no gain may push its true peak above -1 dBFS.

Run:  python tools/tapes/level_tapes.py
Writes assets/tapes/levels.json and assets/tapes_1919/levels.json ({"<id>": gain_db}). Re-run after re-encoding tapes.
"""
import json
import os
import re
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TARGET = -18.5
KEEP = 2.0


def measure(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    tail = out[out.rfind("Integrated loudness"):]
    i = float(re.search(r"I:\s+(-?[\d.]+)", tail).group(1))
    p = float(re.search(r"Peak:\s+(-?[\d.]+)", tail).group(1))
    return i, p


def main():
    for folder in ("assets/tapes", "assets/tapes_1919"):
        d = os.path.join(ROOT, folder)
        gains = {}
        for f in sorted(os.listdir(d)):
            if not f.endswith(".ogv"):
                continue
            i, p = measure(os.path.join(d, f))
            want = TARGET + max(-KEEP, min(KEEP, i - TARGET))
            g = min(want - i, -1.0 - p)
            gains[f[:-4]] = round(g, 1)
            print(f"{folder}/{f}: {i:6.1f} LUFS peak {p:5.1f} -> gain {g:+.1f} dB")
        json.dump(gains, open(os.path.join(d, "levels.json"), "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
