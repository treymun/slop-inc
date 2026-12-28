"""Assemble the private Dead Letters film without changing either catalogue."""
import argparse
import json
from pathlib import Path

import av
import cv2 as cv
from cut8 import ASSETS, atomic_copy, check, publish


def install(receipt: Path):
    meta=check(receipt)
    if meta["id"]!="enclosure" or meta["source"]!="tapes_enclosure.json" or meta["medium"]!="vhs":
        raise ValueError("Expected Bell Street camcorder negative")
    if meta["frames"]!=456 or meta["rate"]!=30 or meta["master"]["height"]!=1080:
        raise ValueError("Letter track has changed. Check captions and photo timing.")
    movie=receipt.with_suffix(".ogv")
    photos={16:"enclosure.jpg",316:"enclosed.jpg"}
    folder=ASSETS/"letters"
    folder.mkdir(parents=True,exist_ok=True)
    with av.open(str(movie)) as m:
        for i,frame in enumerate(m.decode(video=0),1):
            if i not in photos:continue
            image=frame.to_ndarray(format="bgr24")
            still=folder/photos.pop(i)
            if image.shape!=(720,960,3) or not cv.imwrite(str(still),image,[cv.IMWRITE_JPEG_QUALITY,97]):
                raise OSError(still)
    if photos:raise ValueError("Missing stills")
    atomic_copy(movie,folder/movie.name)
    signal=meta["scan8"].copy()
    signal.pop("note",None)
    publish(folder/"enclosure.json",json.dumps(signal,indent=2,ensure_ascii=False)+"\n")
    print("Enclosed",movie.name,meta["sha256"])


if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("receipt",type=Path)
    install(args.parse_args().receipt)

