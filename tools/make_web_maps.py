"""Write the web build's map textures into assets/map/web/.

WebGL leaves a canvas shader only 8 texture slots, but world_map.gdshader uses 12 on desktop.
Under the Compatibility renderer (the web build) it reads these packed copies instead
(see WEB_PACKED in the shader and WorldMapView._setup_gpu_map):

  world_base.png          RGB base colour, A = region id      (replaces world_region_id)
  spread_ranks.png        RGB arrival ranks, A = spread id in the first 800 rows (replaces spread_id)
  world_hd_pack_8k.png    R relief (ETOPO), G rivers, B sea depth, A sea-floor hillshade, 8192 x 4096
                          (replaces world_relief_hd, world_rivers_hd, world_bathy)
  world_detail_8k.png     half-size world_detail (the 16k originals are too big for a browser)

The era_1919 atlas gets its own base and spread_ranks. The outputs are regenerable and gitignored; this also
writes their .import settings (ids must stay lossless with their alpha untouched; the 8k maps use Basis
Universal, which keeps the download small). Run from the repo root before tools/build_web.sh:
  python tools/make_web_maps.py
"""
import os
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
SRC = "assets/map"
OUT = "assets/map/web"


def half(path):
    im = Image.open(path)
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)


# import settings that differ from Godot's defaults
LOSSLESS_IDS = {"compress/mode": 0, "mipmaps/generate": "false", "process/fix_alpha_border": "false",
                "process/premult_alpha": "false", "detect_3d/compress_to": 0}
BASIS_8K = {"compress/mode": 4, "compress/high_quality": "true", "compress/uastc_level": 1,
            "compress/rdo_quality_loss": 1.0, "mipmaps/generate": "true", "process/fix_alpha_border": "false",
            "detect_3d/compress_to": 0}


def save(im, path, params, mipmaps=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, optimize=True)
    p = dict(params)
    if mipmaps is not None:
        p["mipmaps/generate"] = mipmaps
    lines = ['[remap]', '', 'importer="texture"', 'type="CompressedTexture2D"', '', '[params]', '']
    lines += [f"{k}={v}" for k, v in p.items()]
    with open(path + ".import", "w", newline="") as f:
        f.write(chr(10).join(lines) + chr(10))
    print(path, im.size, im.mode)


for atlas in ("", "era_1919"):
    src = os.path.join(SRC, atlas)
    out = os.path.join(OUT, atlas)
    if not os.path.exists(os.path.join(src, "world_base.png")):
        continue
    base = Image.open(os.path.join(src, "world_base.png")).convert("RGB")
    region = Image.open(os.path.join(src, "world_region_id.png")).getchannel("R")
    assert region.size == base.size
    save(Image.merge("RGBA", (*base.split(), region)), os.path.join(out, "world_base.png"), LOSSLESS_IDS, "true")

    ranks = Image.open(os.path.join(src, "spread_ranks.png")).convert("RGB")
    sid = Image.open(os.path.join(src, "spread_id.png")).convert("L")
    alpha = Image.new("L", ranks.size, 0)
    alpha.paste(sid, (0, 0))
    save(Image.merge("RGBA", (*ranks.split(), alpha)), os.path.join(out, "spread_ranks.png"), LOSSLESS_IDS)

relief = half(os.path.join(SRC, "world_relief_hd.png")).convert("L")
river = Image.open(os.path.join(SRC, "world_rivers_hd.png")).getchannel("R")
bathy = Image.open(os.path.join(SRC, "world_bathy.png"))
assert relief.size == river.size == bathy.size == (8192, 4096)
save(Image.merge("RGBA", (relief, river, bathy.getchannel("R"), bathy.getchannel("G"))),
     os.path.join(OUT, "world_hd_pack_8k.png"), BASIS_8K)

save(half(os.path.join(SRC, "world_detail.png")), os.path.join(OUT, "world_detail_8k.png"), BASIS_8K)
