"""Compose inspect_anim.py renders into one sheet:  python tools/tapes/strip.py <prefix> [<prefix> ...] <out.png>"""
import os
import sys

from PIL import Image

prefixes, out = sys.argv[1:-1], sys.argv[-1]
rows = []
for p in prefixes:
    for v in ("front", "side"):
        ims = [Image.open(f"{p}_{v}_{i}.png").convert("RGB") for i in range(8) if os.path.exists(f"{p}_{v}_{i}.png")]
        if not ims:
            continue
        w, h = ims[0].size
        r = Image.new("RGB", (w * len(ims), h), (0, 0, 0))
        for i, im in enumerate(ims):
            r.paste(im, (w * i, 0))
        rows.append(r)
W = max(r.width for r in rows)
sheet = Image.new("RGB", (W, sum(r.height for r in rows)), (0, 0, 0))
y = 0
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height
sheet.save(out)
print(out, sheet.size)
