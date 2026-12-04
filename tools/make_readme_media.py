"""Builds the README images in docs/media/ from the captured screenshots.

Run after CaptureScreenshots has refreshed screenshots/era_modern, era_e2019 and era_e1919:

    python tools/make_readme_media.py [path/to/trailer.webp]

Writes banner.png (title art), one wide shot per era, a set of gameplay shots, full-size shots for the project
site (site/, published to GitHub Pages by .github/workflows/pages.yml), tapes.webp (six found-footage tapes playing
side by side, decoded from assets/ with ffmpeg) and copies the trailer if given.
Fonts come from assets/fonts so the page matches the game's 2019 skin (Oswald, IBM Plex Mono).
"""
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, "screenshots")
OUT = os.path.join(ROOT, "docs", "media")
FONTS = os.path.join(ROOT, "assets", "fonts")

CRIMSON = (200, 16, 46)
INK = (9, 10, 16)
BONE = (236, 230, 218)
MUTED = (150, 150, 160)


def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if weight is not None:
        try:
            f.set_variation_by_axes([weight])
        except OSError:
            pass
    return f


def shot(era, name):
    return Image.open(os.path.join(SHOTS, "era_" + era, name)).convert("RGB")


def cover(img, w, h, focus=(0.5, 0.5)):
    """Scale to fill w x h and crop around a focus point."""
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = min(max(0, round(img.width * focus[0] - w / 2)), img.width - w)
    y = min(max(0, round(img.height * focus[1] - h / 2)), img.height - h)
    return img.crop((x, y, x + w, y + h))


def tracked(draw, xy, text, fnt, fill, spacing):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + spacing
    return x


def banner():
    W, H = 1280, 440
    base = cover(shot("e2019", "07_global_wave_world.png"), W, H, (0.62, 0.42))
    # Darken the left so the title reads, keep the outbreak glowing on the right
    shade = Image.new("L", (W, H))
    sd = ImageDraw.Draw(shade)
    for x in range(W):
        t = min(1.0, max(0.0, (x - 430) / 640.0))
        sd.line([(x, 0), (x, H)], fill=round(238 * (1.0 - t) + 60 * t))
    ink = Image.new("RGB", (W, H), INK)
    img = Image.composite(ink, base, shade)
    # Soft vignette top and bottom
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    for y in range(H):
        e = min(y, H - 1 - y) / 70.0
        vd.line([(0, y), (W, y)], fill=round(150 * max(0.0, 1.0 - e)))
    img = Image.composite(ink, img, vig)
    d = ImageDraw.Draw(img)

    icon = Image.open(os.path.join(ROOT, "assets", "icons", "app_icon.png")).convert("RGBA").resize((96, 96), Image.LANCZOS)
    img.paste(icon, (72, 118), icon)
    title = font("Oswald-Variable.ttf", 118, 700)
    d.text((186, 86), "SLOP", font=title, fill=BONE)
    x = 186 + d.textlength("SLOP ", font=title)
    d.text((x, 86), "INC", font=title, fill=CRIMSON)
    tracked(d, (76, 246), "A GLOBAL OUTBREAK STRATEGY GAME", font("IBMPlexMono-SemiBold.ttf", 20), BONE, 3)
    d.rectangle([76, 290, 76 + 64, 293], fill=CRIMSON)
    sub = font("Barlow-Medium.ttf", 22)
    d.text((76, 312), "Design a plague. Pick where it starts.", font=sub, fill=(205, 200, 196))
    d.text((76, 342), "Reach everyone before the world finds a Cure.", font=sub, fill=(205, 200, 196))
    chip_f = font("Oswald-Variable.ttf", 19, 560)
    cx = 76
    for label in ("1919", "2019", "TODAY"):
        tw = d.textlength(label, font=chip_f)
        d.polygon([(cx, 386), (cx + tw + 30, 386), (cx + tw + 22, 414), (cx - 8, 414)], fill=(34, 26, 30))
        d.text((cx + 11, 386), label, font=chip_f, fill=BONE)
        cx += tw + 46
    img.save(os.path.join(OUT, "banner.png"), optimize=True)


def era_strip():
    """The three eras side by side, each a tall slice of its own map, with its name on it."""
    W, H = 1280, 400
    gap = 6
    cw = (W - 2 * gap) // 3
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    eras = [
        ("e1919", "1919", "After the Great War", (0.50, 0.42)),
        ("e2019", "2019", "Before the pandemic", (0.52, 0.40)),
        ("modern", "TODAY", "Fast labs, tired people", (0.50, 0.40)),
    ]
    big = font("Oswald-Variable.ttf", 46, 680)
    small = font("IBMPlexMono-SemiBold.ttf", 15)
    for i, (era, name, line, focus) in enumerate(eras):
        src = shot(era, "07_global_wave_world.png")
        src = src.crop((0, round(src.height * 0.06), src.width, round(src.height * 0.80)))   # no top bar, no console
        tile = cover(src, cw, H, focus)
        fade = Image.new("L", (cw, H))
        fd = ImageDraw.Draw(fade)
        for y in range(H):
            t = max(0.0, (y - H * 0.55) / (H * 0.45))
            fd.line([(0, y), (cw, y)], fill=round(225 * t))
        tile = Image.composite(Image.new("RGB", (cw, H), INK), tile, fade)
        x0 = i * (cw + gap)
        img.paste(tile, (x0, 0))
        d.rectangle([x0 + 24, H - 108, x0 + 24 + 40, H - 105], fill=CRIMSON)
        d.text((x0 + 22, H - 98), name, font=big, fill=BONE)
        d.text((x0 + 24, H - 36), line.upper(), font=small, fill=(196, 190, 184))
    img.save(os.path.join(OUT, "eras.jpg"), quality=88, optimize=True)


def gameplay():
    picks = [
        ("e2019", "03_origin_selection.png", "origin"),
        ("e2019", "06_evolution_symptoms_unfurling.png", "evolution"),
        ("modern", "07c_globe_view.png", "globe"),
        ("e2019", "08_world_statistics.png", "world"),
        ("e1919", "07b_europe_organic_spread.png", "spread_1919"),
        ("e2019", "10b_news_front_pages.png", "news"),
        ("modern", "11_campaign_result_playback.png", "results"),
        ("e1919", "01_main_menu.png", "menu_1919"),
        ("e2019", "07k_event_tape.png", "event_tape"),
        ("e1919", "07k_event_tape.png", "event_tape_1919"),
    ]
    for era, name, out in picks:
        im = shot(era, name)
        im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
        im.save(os.path.join(OUT, out + ".jpg"), quality=86, optimize=True)


def site_shots():
    """Extra shots for the project site (site/): each era's world map at full size for the hero, and a few more."""
    picks = [
        ("modern", "07_global_wave_world.png", "era_modern"),
        ("e2019", "07_global_wave_world.png", "era_2019"),
        ("e1919", "07_global_wave_world.png", "era_1919"),
        ("modern", "04c_city_zoom.png", "city_zoom"),
        ("e1919", "04c_city_zoom.png", "city_zoom_1919"),
        ("modern", "02_campaign_setup.png", "setup"),
        ("modern", "05c_evolution_disease_overview.png", "disease"),
        ("e1919", "10b_news_front_pages.png", "news_1919"),
        ("modern", "07i_reach_mode.png", "reach"),
    ]
    for era, name, out in picks:
        im = shot(era, name)
        if out.startswith("era_"):
            # the hero sits behind the page's own bar and console: drop the game's top bar and console
            im = im.crop((0, round(im.height * 0.045), im.width, round(im.height * 0.875)))
        im.save(os.path.join(OUT, out + ".jpg"), quality=84, optimize=True, progressive=True)


# The reel on the README: (tape file under assets/, seconds to skip past the tape's lead-in)
REEL = [
    ("tapes/ev_lockdown.ogv", 0.4), ("tapes/hi_notredame.ogv", 0.4), ("tapes_1919/hi_versailles.ogv", 0.2),
    ("tapes_1919/ev_cure.ogv", 0.2), ("tapes/hi_250.ogv", 0.4), ("tapes_1919/hi_suffrage.ogv", 0.2),
]


def tape_reel(seconds=4.6, fps=12, tw=400, th=300, gap=6):
    """Six tapes in a 3 x 2 grid, looping together as an animated WebP."""
    cols, rows = 3, 2
    W, H = cols * tw + (cols - 1) * gap, rows * th + (rows - 1) * gap
    n = round(seconds * fps)
    with tempfile.TemporaryDirectory() as tmp:
        tiles = []
        for k, (rel, skip) in enumerate(REEL):
            d = os.path.join(tmp, str(k))
            os.makedirs(d)
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(skip), "-i",
                            os.path.join(ROOT, "assets", rel), "-t", str(seconds), "-an",
                            "-vf", "fps=%d,scale=%d:%d:flags=lanczos" % (fps, tw, th), os.path.join(d, "%04d.png")],
                           check=True)
            fr = sorted(os.listdir(d))
            tiles.append([os.path.join(d, f) for f in fr])
        frames = []
        for i in range(n):
            im = Image.new("RGB", (W, H), INK)
            for k, fr in enumerate(tiles):
                src = Image.open(fr[min(i, len(fr) - 1)]).convert("RGB")
                im.paste(src, ((k % cols) * (tw + gap), (k // cols) * (th + gap)))
            frames.append(im)
        frames[0].save(os.path.join(OUT, "tapes.webp"), save_all=True, append_images=frames[1:],
                       duration=round(1000 / fps), loop=0, quality=70, method=4)


def main():
    os.makedirs(OUT, exist_ok=True)
    banner()
    era_strip()
    gameplay()
    site_shots()
    tape_reel()
    if len(sys.argv) > 1:
        shutil.copyfile(sys.argv[1], os.path.join(OUT, "trailer.webp"))
    for f in sorted(os.listdir(OUT)):
        print("%-28s %7.0f KB" % (f, os.path.getsize(os.path.join(OUT, f)) / 1024))


if __name__ == "__main__":
    main()
