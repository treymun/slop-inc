"""Make a three-frame contact strip from the actual printed negatives.

Positions stored here are zero-based OGV frame indices. Keep the 18 Hz
and 30 Hz clocks separate all the way to the frame under the pointer.
"""
from pathlib import Path
import argparse
import hashlib
import json

import av
import cv2 as cv
import numpy as np

BASE=Path(__file__).resolve().parents[2]/"assets"
DEST=BASE/"tape_contacts"
INDEX=DEST/"index.json"
WIDTH=192
HEIGHT=144


def digest(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def grade(image):
    # Prefer a legible midtone and some texture in the central 2/3
    # over a scratch, corner burn, video bug or white frame.
    mid=image[17:-19,17:-17].astype('f')
    value=cv.cvtColor(mid,cv.COLOR_BGR2GRAY)
    sharp=float(np.std(cv.Laplacian(value,cv.CV_32F)))
    spread=float(np.std(value))
    return .37*min(1.,sharp/47.)+.51*min(1.,spread/44.)+.12*min(1.,float(value.mean())/62.)


def pictures(file,meta):
    expected=round(meta["seconds"]*meta["scan8"]["rate"])
    thumbs=[]
    with av.open(str(file)) as media:
        stream=media.streams.video[0]
        stream.codec_context.thread_count=1
        assert float(stream.average_rate)==meta["scan8"]["rate"]
        for frame in media.decode(video=0):
            thumbs.append(cv.resize(frame.to_ndarray(format="bgr24"),
                                    (WIDTH,HEIGHT),interpolation=cv.INTER_AREA))
    assert len(thumbs)==expected,(file,len(thumbs),expected)
    picks=[]
    for mark in (.157,.476,.827):
        choices=[]
        for k in range(round((mark-.113)*expected),round((mark+.123)*expected)):
            score=grade(thumbs[k])-.217*abs(k/expected-mark)/.116
            if picks:
                diff=np.mean(cv.absdiff(thumbs[k],thumbs[picks[-1]]))
                score+=.29*min(1.,diff/34.)
            choices.append((score,k))
        picks.append(max(choices)[1])
    return picks,np.hstack([thumbs[i] for i in picks])


def develop(check=False,strict=False):
    cv.setNumThreads(1)
    data=json.loads(INDEX.read_bytes()) if INDEX.exists() else {}
    fresh={}
    total=0
    for era,folder in [("film","tapes_1919"),("vhs","tapes")]:
        base=BASE/folder
        for item,meta in json.loads((base/"index.json").read_bytes()).items():
            if not meta.get("scan8"):continue
            key=era+"/"+item
            src=base/(item+".ogv")
            photo=DEST/(key+".jpg")
            stamp=digest(src)
            d=data.get(key,{})
            if d.get("hash")!=stamp or not photo.exists() or d.get("image")!=digest(photo):
                if check:raise ValueError("Missing or out of date "+key)
                indices,picture=pictures(src,meta)
                photo.parent.mkdir(exist_ok=True,parents=True)
                ok,buf=cv.imencode(".jpg",picture,[cv.IMWRITE_JPEG_QUALITY,95])
                if not ok:raise ValueError(key)
                photo.write_bytes(buf.tobytes())
                d={"indices":indices,"hash":stamp,"image":digest(photo)}
                total+=1
            assert len(d["indices"])==len(set(d["indices"]))==3
            assert 0<min(d["indices"]) and max(d["indices"])<meta["seconds"]*meta["scan8"]["rate"]
            assert cv.imread(str(photo)).shape==(HEIGHT,WIDTH*3,3)
            fresh[key]=d
    if strict:assert len(fresh)==152
    if not check:
        encoded="{\n"+",\n".join("  "+json.dumps(k)+": "+json.dumps(fresh[k]) for k in sorted(fresh))+"\n}\n"
        tmp=INDEX.with_suffix(".tmp")
        tmp.write_text(encoded,encoding="utf-8",newline="\n")
        tmp.replace(INDEX)
    else:
        assert fresh==data
    print(f"{total} new contact strips. {len(fresh)} on file.")


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--check",action="store_true")
    cli.add_argument("--strict",action="store_true")
    args=cli.parse_args()
    develop(args.check,args.strict)

