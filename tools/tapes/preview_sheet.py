"""Tile tape preview frames:  python tools/tapes/preview_sheet.py <out.png> <tape_id> [...]"""
import os
import sys

from PIL import Image, ImageDraw

out, ids = sys.argv[1], sys.argv[2:]
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "art_src", "tapes", "frames")
rows = []
for t in ids:
    ims = []
    for i in range(8):
        p = os.path.join(src, t, f"preview_{i}.png")
        if os.path.exists(p):
            ims.append(Image.open(p).convert("RGB").resize((240, 180)))
    if not ims:
        continue
    r = Image.new("RGB", (240 * 4, 180 * 2 + 14), (0, 0, 0))
    for i, im in enumerate(ims):
        r.paste(im, (240 * (i % 4), 14 + 180 * (i // 4)))
    ImageDraw.Draw(r).text((4, 1), t, fill=(255, 255, 0))
    rows.append(r)
sheet = Image.new("RGB", (960, sum(r.height for r in rows)))
y = 0
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height
sheet.save(out)
print(out, sheet.size)
