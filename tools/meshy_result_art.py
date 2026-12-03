"""Generate the result-screen models (victory / defeat) with Meshy. Reuses the specimen pipeline helpers.

Usage:  python tools/meshy_result_art.py <path-to-key-file> <out_dir>
"""

import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
import meshy_specimens as ms  # noqa: E402

ms.SPECIMENS = {
    "result_victory": (
        "Planet Earth completely overgrown by dark red organic biological growth, thick veiny tendrils and fleshy "
        "nodules covering the continents, oceans dark, ominous, isolated sphere object"
    ),
    "result_defeat": (
        "A small glass medicine vial with a metal crimp cap, filled with glowing pale blue liquid, lying next to a "
        "clean hypodermic syringe, clinical, isolated objects"
    ),
}

if __name__ == "__main__":
    ms.main()
