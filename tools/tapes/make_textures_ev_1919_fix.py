"""Corrected textures for the 1919 event films (quality pass): written as evf2_*.png beside the originals, which stay as
make_textures_ev_1919.py paints them. Uses that script's painters (its own generators only run as __main__).

Run:  python tools/tapes/make_textures_ev_1919_fix.py [out_dir]
  evf2_calendar.png      the farmhouse calendar: November 1918 began on a Friday (the 11th, the Armistice, was a
                         Monday); the old one started it on the Saturday. Day initials added (French, Monday first).
  evf2_poster_cover.png  the street poster: "COVER YOUR COUGH" is a modern slogan; 1918 health boards wrote
                         "cover up each cough and sneeze".
"""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_textures_ev_1919 as T  # noqa: E402

if len(sys.argv) > 1:
    T.OUT = sys.argv[1]


def calendar():
    w, h = 96, 128
    a = T.fill(w, h, (222, 212, 186), T.noise(w, h, 2, 2), 0.1)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle([4, 4, w - 5, 40], fill=(120, 50, 40))
    T.centred(d, w, 8, "NOVEMBRE", T.font("timesbd.ttf|arialbd.ttf", 15), (232, 222, 196))
    T.centred(d, w, 24, "1918", T.font("timesbd.ttf|arialbd.ttf", 14), (232, 222, 196))
    f = T.font("arial.ttf", 9)
    fb = T.font("arialbd.ttf|arial.ttf", 8)
    for c, ch in enumerate("LMMJVSD"):
        d.text((9 + c * 12, 43), ch, font=fb, fill=(120, 50, 40))
    for r in range(5):
        for c in range(7):
            n = r * 7 + c - 3          # Friday the 1st
            if 1 <= n <= 30:
                d.text((8 + c * 12, 54 + r * 12), str(n), font=f, fill=(150, 40, 32) if c == 6 else (40, 34, 30))
    d.text((8, 116), "Moulin Bastide", font=T.font("ariali.ttf|arial.ttf", 9), fill=(80, 60, 50))
    T.save("evf2_calendar.png", np.asarray(img, np.float32))


def poster_cover():
    T._poster("evf2_poster_cover.png", 160, 224, [(12, "COVER UP", "impact.ttf|arialbd.ttf", 34), (54, "EACH", "impact.ttf|arialbd.ttf", 40),
                                                  (100, "COUGH AND", "impact.ttf|arialbd.ttf", 30), (138, "SNEEZE", "impact.ttf|arialbd.ttf", 40),
                                                  (188, "Influenza spreads", "timesi.ttf|times.ttf", 16)],
              bg=(206, 196, 168), tear=0.16, seed=5)


if __name__ == "__main__":
    calendar()
    poster_cover()
    print("wrote evf2_calendar.png, evf2_poster_cover.png to", T.OUT)
