"""Slop Inc 8 • expose genuine frames for the surviving record in Blender 5.3.

From project root, e.g.
  blender -b -t 6 -P tools/tapes/stage8.py -- tools/tapes/tapes.json ab_risen
PLATES = output parent. PLATE_WIDTH = even 4:3 master width (1440).
PLATE_SAMPLES = Eevee samples (6). PLATE_TEST = comma-separated frame numbers
for test exposures only. Test output does not signal a complete negative.
"""
import copy
import importlib
import json
import os
import sys
import time
import traceback
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tape_scene as T

FILM = "1919" in T.SPEC_PATH
OUT = Path(os.getenv("PLATES", "builds/plates")) / ("film" if FILM else "vhs")
WIDTH = int(os.getenv("PLATE_WIDTH", "1440"))
SAMPLES = int(os.getenv("PLATE_SAMPLES", "6"))
TEST = [int(x) for x in os.getenv("PLATE_TEST", "").split(",") if x.strip()]
T.SPEC["eevee"] = {}
T.SPEC.pop("lowpoly", None)
T.lowpoly_char = lambda *_: None
native_setup = T.setup_character
native_texture = T.crunch_texture
actors = {}


def cast(spec, frames, name, prefix=None):
    result = native_setup(spec, frames, name, prefix)
    actors[name] = dict(zip(("arm", "meshes", "root", "bp", "mats"), result), spec=spec)
    return result


def weave(meshes, size=256):
    # Preserve principal costume texels. Reserve smaller variations for crowds.
    images = native_texture(meshes, 1024 if "hist" in T.SPEC_PATH else 2048)
    for m in meshes:
        m.data.polygons.foreach_set("use_smooth", [True] * len(m.data.polygons))
    for material, tex in images:
        tex.interpolation = "Linear"
        bs = material.node_tree.nodes.get("Principled BSDF")
        if bs:
            bs.inputs["Roughness"].default_value = .61
            bs.inputs["Specular IOR Level"].default_value = .28
    return images


T.setup_character = cast
T.crunch_texture = weave


def stock(scene):
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .25
    r = scene.render
    r.resolution_x, r.resolution_y = WIDTH, WIDTH * 3 // 4
    r.resolution_percentage = 100
    r.use_motion_blur = False
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 99
    r.use_persistent_data = True
    r.filter_size = 1.32
    r.use_file_extension = True
    r.use_overwrite = False
    r.use_placeholder = False
    scene.eevee.taa_render_samples = SAMPLES
    scene.eevee.shadow_ray_count = 1
    scene.eevee.shadow_step_count = 6
    scene.eevee.use_raytracing = False
    scene.eevee.use_fast_gi = False


def module(name, optional):
    if optional and not Path(__file__).with_name(name + ".py").is_file():
        return None
    return importlib.import_module(name)


def shoot(tid, spec):
    folder = (OUT / tid).resolve()
    folder.mkdir(exist_ok=True, parents=True)
    if not TEST and (folder / "ready.json").is_file():
        print("ON FILE", tid, flush=True)
        return
    start = time.monotonic()
    actors.clear()
    if "hist_people" in sys.modules:
        sys.modules["hist_people"]._MASKS.clear()
    # Negative directories are immutable between revisions. Use another PLATES
    # for changes to script, geometry, settings, casting or framing.
    camera = "period8" if FILM else ("hatch8" if tid == "ab_risen" else "modern8")
    if Path(T.SPEC_PATH).stem.startswith("tapes_cases"):
        camera="evidence8"
    if tid=="enclosure":
        camera="bell_street8"
    stock_test = os.getenv("PLATE_BASELINE") == "1"
    director = None if stock_test else module(camera, False)
    if director:
        director.prepare(tid, spec)
    if director and hasattr(director,"practicals_only"):
        n, energy, events, head = director.practicals_only(tid,spec)
    else:
        n, energy, events, head = T.build_tape(tid, spec)
    scene = bpy.context.scene
    stock(scene)
    if director:
        director.direct(tid, spec, scene, actors, n)
    casting = None if os.getenv("PLATE_CAST") == "0" else module("cast8", bool(TEST or stock_test))
    if casting:
        if TEST and actors.get("patient"):
            fitting=folder.parent.parent/"fitting.txt"
            choice=fitting.read_text(encoding="utf-8-sig").strip() if fitting.is_file() else os.getenv("PLATE_OUTFIT")
            if choice:
                actors["patient"]["spec"].setdefault("acting",{})["outfit"]=choice
        casting.perform(tid, spec, scene, actors, n, FILM)
    if director and hasattr(director,"postcast"):
        director.postcast(tid, spec, scene, actors, n)
    if os.getenv("PLATE_INSPECT"):
        import runpy
        runpy.run_path(os.environ["PLATE_INSPECT"])["inspect"](scene,actors,n)
    scene.frame_set(1)
    bpy.context.view_layer.update()
    rate = 18 if FILM else 30
    indices = [1 + round(i * T.FPS / rate) for i in range(round(n * rate / T.FPS))]
    if indices[-1] > n:
        indices[-1] = n
    if actors.get("patient"):
        head = T.head_screen(scene.camera, actors["patient"]["bp"], n)
        energy = T.energy_curve(actors["patient"]["bp"], n)
        events = spec.get("fx", {}).get("events") or events
    manifest = dict(id=tid, source=Path(T.SPEC_PATH).name, frames=n, fps=T.FPS,
                    rate=rate, indices=indices, events=events, energy=energy, head=head,
                    width=scene.render.resolution_x, height=scene.render.resolution_y,
                    samples=SAMPLES, scan8=spec.get("scan8", {}), sound8=spec.get("sound8", []),
                    performers=[a["spec"].get("acting", {}) for a in actors.values()],
                    vhs=spec.get("vhs", {}), film=spec.get("film", {}), night=spec.get("night", False))
    (folder / "slate.json").write_text(json.dumps(manifest), encoding="utf-8")
    if os.getenv("PLATE_SAVE"):
        bpy.ops.wm.save_as_mainfile(filepath=str(folder / "stage.blend"), copy=True)
    if os.getenv("PLATE_DRY"):
        print("BLOCKED", tid, round(time.monotonic()-start, 1), flush=True)
        return
    print("CAMERA", tid, len(scene.objects), len(actors), "cast", round(time.monotonic()-start, 1), flush=True)
    r = scene.render
    selected = TEST or indices
    if not TEST and FILM and not os.getenv("PLATE_STILLS"):
        # 18 exposures per second on a 30 Hz performance. Each five-frame
        # block has three distinct marks. Group equal residues to retain
        # EEVEE's scene buffers. All kinetics are baked to authored keys.
        r.filepath=str(folder)+os.sep
        for residue in sorted({frame%5 for frame in selected}):
            part=[frame for frame in selected if frame%5==residue]
            assert part==list(range(part[0],part[-1]+1,5))
            scene.frame_start=part[0]
            scene.frame_end=part[-1]
            scene.frame_step=5
            scene.frame_set(part[0])
            bpy.ops.render.render(animation=True)
    elif not TEST and not FILM:
        r.filepath = str(folder) + os.sep
        scene.frame_start, scene.frame_end, scene.frame_step = 1, n, 1
        bpy.ops.render.render(animation=True)
    else:
        for f in selected:
            p = folder / f"{f:04d}.jpg"
            if p.exists() and not TEST:
                continue
            scene.frame_set(f)
            r.filepath = str(p)
            bpy.ops.render.render(write_still=True)
    for f in selected:
        path = folder / f"{f:04d}.jpg"
        with path.open("rb") as src:
            src.seek(-2, 2)
            if src.read() != b"\xff\xd9":
                raise ValueError(f"Incomplete JPEG exposure {path}")
    if not TEST and not stock_test and casting:
        tmp = folder / "ready.json.tmp"
        tmp.write_text(json.dumps(manifest), encoding="utf-8")
        tmp.replace(folder / "ready.json")
    print("EXPOSED", tid, len(selected), round(time.monotonic()-start, 2), flush=True)


if __name__ == "__main__":
    bad = []
    for tid in (sorted(T.SPEC["tapes"]) if T.WHICH == "all" else T.WHICH.split(",")):
        try:
            shoot(tid, copy.deepcopy(T.SPEC["tapes"][tid]))
        except Exception:
            traceback.print_exc()
            bad.append(tid)
            print("RETAKE", tid, flush=True)
    if bad:
        raise RuntimeError("Retakes required " + ", ".join(bad))

