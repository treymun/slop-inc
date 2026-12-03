"""Turn Blender icon renders (<work>/<icon>.png, 320px) into assets/icons/node_<icon>.png (192px).

Usage: python tools/finish_trait_icons.py <work_dir>
Trims to a fixed square around the centre, downsamples with Lanczos and a light sharpen.
"""
import glob
import os
import sys

from PIL import Image, ImageFilter


def main():
    work = sys.argv[1]
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    n = 0
    for p in sorted(glob.glob(os.path.join(work, "*.png"))):
        name = os.path.splitext(os.path.basename(p))[0]
        im = Image.open(p).convert("RGBA")
        # Crop tightly around the object (alpha), centre it in a square with a small margin
        bb = im.split()[3].point(lambda v: 255 if v > 12 else 0).getbbox() or (0, 0, im.width, im.height)
        cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        half = max(bb[2] - bb[0], bb[3] - bb[1]) / 2 * 1.08
        im = im.crop((int(cx - half), int(cy - half), int(cx + half), int(cy + half)))
        im = im.resize((192, 192), Image.Resampling.LANCZOS)
        rgb = im.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1.0, percent=60, threshold=2))
        out = Image.merge("RGBA", (*rgb.split(), im.split()[3]))
        out.save(os.path.join("assets/icons", "node_%s.png" % name), optimize=True)
        n += 1
    print("icons written:", n)


if __name__ == "__main__":
    main()
