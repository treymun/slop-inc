import os, sys
from PIL import Image
root, out = sys.argv[1], sys.argv[2]
ids = sys.argv[3].split(",")
kind = sys.argv[4] if len(sys.argv) > 4 else "preview"
rows = []
for tid in ids:
    d = os.path.join(root, tid)
    if kind == "preview":
        fs = [os.path.join(d, f"preview_{i}.png") for i in range(8)]
    else:
        al = sorted(x for x in os.listdir(d) if x.endswith(".png"))
        fs = [os.path.join(d, al[int(i * (len(al) - 1) / 7)]) for i in range(8)]
    r = Image.new("RGB", (200 * 8, 150))
    for i, p in enumerate(fs):
        if os.path.exists(p):
            r.paste(Image.open(p).convert("RGB").resize((200, 150)), (200 * i, 0))
    rows.append(r)
s = Image.new("RGB", (1600, 150 * len(rows)))
for i, r in enumerate(rows):
    s.paste(r, (0, 150 * i))
s.save(out)
