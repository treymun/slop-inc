"""Develop, audition and assemble the approved prints.

From project root:
    python tools/tapes/cut8.py proof ../v8/exposures/window4/vhs/ab_risen
    python tools/tapes/cut8.py print ../v8/exposures/window4/vhs/ab_risen
    python tools/tapes/cut8.py check ../v8/prints/window4/vhs/ab_risen.json
    python tools/tapes/cut8.py install ../v8/prints/window4/vhs/ab_risen.json
Use a new negative directory per take. No input paths are resolved from
the network and no installation happens as a side effect of a transfer.
"""
from pathlib import Path
import argparse, hashlib, json, os, shutil, tempfile

HERE=Path(__file__).resolve().parent
GAME=HERE.parents[1]
ASSETS=GAME/"assets"
OUTPUT=GAME.parent/"v8"/"prints"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def publish(path,text):
    temp=path.with_suffix(path.suffix+".tmp")
    temp.write_text(text,encoding="utf-8",newline="\n")
    temp.replace(path)


def digest(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def develop(plate,output=OUTPUT,preview=False):
    from field8 import develop as mix
    from transfer8 import finish
    import cv2 as cv
    meta=read(plate/"ready.json")
    tid=meta["id"]
    stock="film" if "1919" in meta["source"] else "vhs"
    if plate.name!=tid or plate.parent.name!=stock or meta.get("calibration"):
        raise ValueError(f"Not a production negative {plate}")
    if not preview and (meta["width"],meta["height"])!=(1440,1080):
        raise ValueError(f"Expected 4:3 1080 master for {tid}")
    if not preview:
        # Check the dimensions of every source JPEG before final assembly,
        # including any exposures which may predate a resume.
        for number in meta["indices"]:
            image=cv.imread(str(plate/f"{number:04d}.jpg"),cv.IMREAD_GRAYSCALE)
            if image is None or image.shape!=(1080,1440):
                raise ValueError(f"Wrong camera or height {plate}#{number}")
    dest=output/plate.parent.parent.name/stock
    dest.mkdir(parents=True,exist_ok=True)
    ext=".mp4" if preview else ".ogv"
    out=dest/(tid+ext)
    audio=mix(plate)
    report=finish(plate,audio,out,preview)
    thumb=dest/(tid+(".preview.jpg" if preview else ".jpg"))
    shutil.copyfile(report["poster"],thumb)
    report["poster"]=thumb.name
    report["sha256"]=digest(out)
    report["still_sha256"]=digest(thumb)
    report["audio_sha256"]=digest(audio)
    report["take"]=plate.parent.parent.name
    report["master"]={k:meta[k] for k in ("width","height","samples","frames")}
    report["cues"]=meta["sound8"]
    receipt=dest/(tid+(".preview.json" if preview else ".json"))
    publish(receipt,json.dumps(report,indent=1,ensure_ascii=False)+"\n")
    print(receipt,round(report["bytes"]/1024**2,2),"MiB",report["medium"],report["quality"],
          "REVIEW RATE" if report["over_budget"] else "decoded",flush=True)
    return receipt


def check(receipt,full=True):
    from transfer8 import _verify
    import cv2 as cv
    d=read(receipt)
    tid=d["id"]
    stock="film" if "1919" in d["source"] else "vhs"
    if d["preview"] or d.get("calibration") or tid!=receipt.stem or stock!=receipt.parent.name:
        raise ValueError(f"Refusing to install preview or mismatched path {receipt}")
    if (stock=="film")!=(d["medium"]=="film") or d["scan8"]["revision"]!=8:
        raise ValueError(f"Media mismatch {receipt}")
    movie,still=receipt.with_suffix(".ogv"),receipt.with_suffix(".jpg")
    if digest(movie)!=d["sha256"] or movie.stat().st_size!=d["bytes"]:
        raise ValueError(f"Movie altered since decoding {movie}")
    if digest(still)!=d["still_sha256"] or cv.imread(str(still)).shape[:2]!=(240,320):
        raise ValueError(f"Still altered since transfer {still}")
    if full:
        import math
        peak,_=_verify(movie,d["rate"],d["frames"],False)
        if 20*math.log10(max(peak,1.e-7))> -1.5:
            raise ValueError(f"Unexpected peak in {movie}")
    return d


def atomic_copy(src,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        p=Path(tmp)/src.name
        shutil.copyfile(src,p)
        if digest(p)!=digest(src):
            raise OSError(f"Copy failed {src}")
        os.replace(p,dest)


def install(receipts):
    """Validate the entire supplied group before touching the asset tree.
    Call only after artistic review in motion. Preserve Godot UIDs and all
    released tape identities, dates and unlock relationships.
    """
    groups={}
    records=[]
    visited=set()
    for r in receipts:
        d=check(r)
        era=r.parent.name
        stock="tapes_1919" if era=="film" else "tapes"
        tid=d["id"]
        if (era,tid) in visited:
            raise ValueError(f"Two approved takes for {tid}, {era}")
        visited.add((era,tid))
        path=ASSETS/stock/"index.json"
        if path not in groups:
            groups[path]=read(path)
        source=Path(d["source"]).name
        if source in ("tapes_cases.json","tapes_cases_1919.json"):
            fresh=read(HERE/source)["tapes"][tid]
            info=fresh["case8"]
            number=int(info["number"])
            if any(other!=tid and item["no"]==number for other,item in groups[path].items()):
                raise ValueError(f"Duplicate tape number {number} in {stock}")
            groups[path][tid]=dict(no=number,date=info.get("date","Undated"),music="",
                                   label=fresh["label"],title8=fresh["label"],
                                   case8=info["case"],source8=info["source"])
        record=groups[path][tid]
        record["scan8"]=d["scan8"]
        record["seconds"]=d["seconds"]
        # Two projection cues deliberately leave the pit empty. The unanswered
        # signal and the last turn of the gramophone have their own endings.
        if era=="film" and tid in ("ev_extinction","ev_collapse"):
            record["music"]=""
        if not record.get("case8"):
            from recording_notes8 import fields
            record.update(fields(era,tid,d["scan8"]))
        records.append((r,ASSETS/stock/(tid+".ogv"),ASSETS/"tape_thumbs"/era/(tid+".jpg")))
    for r,m,t in records:
        atomic_copy(r.with_suffix(".ogv"),m)
        atomic_copy(r.with_suffix(".jpg"),t)
        print("Installed",m.relative_to(GAME),flush=True)
    for p,data in groups.items():
        publish(p,json.dumps(data,ensure_ascii=False,indent=1)+"\n")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("operation",choices=("proof","print","install","check"))
    ap.add_argument("path",type=Path,nargs="+")
    ap.add_argument("--output",type=Path,default=OUTPUT)
    opts=ap.parse_args()
    if opts.operation=="install":
        install(opts.path)
    elif opts.operation=="check":
        for r in opts.path:
            d=check(r)
            print(r,d["frames"],d["peak_dbfs"])
    else:
        for p in opts.path:
            develop(p.resolve(),opts.output.resolve(),opts.operation=="proof")

