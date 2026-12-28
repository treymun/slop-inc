"""Cut the complete answer intervals for the photographs inside Dead Letters.

The original two films are the source of every possible pair of prints.
On a slower computer, decoding a 49-picture sheet to
display a single print could take hundreds of milliseconds. Store a
small table of byte positions followed by the actual JPEGs. Only the
selected exposure needs to enter memory, even on the first visit.
"""
import argparse
import json
import math
import re
import struct

import av
import cv2 as cv
import numpy as np

from contact8 import BASE, digest


DEST = BASE / "letters" / "proofs"
INDEX = DEST / "index.json"
WIDTH, HEIGHT = 288, 216


def pairs():
    spec = (BASE.parent / "src/ui/DeadLetters.gd").read_text(encoding="utf8")
    expr = r'"id":"(\w+)"[^{}]*?"a":(\[.*?\]), "b":(\[.*?\]), "margin":([.0-9]+)'
    rows = re.findall(expr, spec)
    assert len(rows) == 7, rows
    for key, a, b, margin in rows:
        for eye, half in enumerate((a,b)):
            source, tick = json.loads(half)
            group, name = source.split(":")
            folder = BASE / ("tapes_1919" if group == "film" else "tapes")
            meta = json.loads((folder / "index.json").read_bytes())[name]
            rate = meta["scan8"]["rate"]
            number = round((tick-1)*rate/30)
            radius = math.ceil(float(margin)*rate) + 1
            assert 0 <= number-radius and number+radius < round(meta["seconds"]*rate)
            yield f"{key}_{eye}", folder / (name+".ogv"), rate, number, radius, source


def expose(file, rate, target, radius):
    prints = []
    with av.open(str(file)) as media:
        stream = media.streams.video[0]
        stream.codec_context.thread_count = 1
        assert float(stream.average_rate) == rate
        for position, frame in enumerate(media.decode(video=0)):
            cell = position - target + radius
            if cell < 0:
                continue
            if cell > radius*2:
                break
            picture = cv.resize(frame.to_ndarray(format="bgr24"), (WIDTH, HEIGHT),
                                interpolation=cv.INTER_AREA)
            ok, data = cv.imencode(".jpg", picture, [cv.IMWRITE_JPEG_QUALITY, 95])
            assert ok
            prints.append(data.tobytes())
    assert len(prints) == radius*2+1
    # Signature, rate, first frame and number of records are four u32s.
    # Store the end position too, so the last read works like every other.
    head = struct.pack("<4sIII", b"SLP8", rate, target-radius, len(prints))
    pos = [len(head)+4*(len(prints)+1)]
    for picture in prints:
        pos.append(pos[-1]+len(picture))
    return head + struct.pack(f"<{len(pos)}I", *pos) + b"".join(prints)


def verify(file, rate, centre, radius):
    data = file.read_bytes()
    n = radius*2 + 1
    assert struct.unpack_from("<4sIII", data) == (b"SLP8", rate, centre-radius, n)
    offsets = struct.unpack_from(f"<{n+1}I", data, 16)
    assert offsets[0] == 16+4*(n+1) and offsets[-1] == len(data)
    for a,b in zip(offsets,offsets[1:]):
        assert 0 < b-a < 262144
        assert cv.imdecode(np.frombuffer(data[a:b], np.uint8), 1).shape == (HEIGHT,WIDTH,3)


def run(check):
    cv.setNumThreads(1)
    index = json.loads(INDEX.read_bytes()) if INDEX.exists() else {}
    fresh = {}
    for name, file, rate, centre, radius, source in pairs():
        photo = DEST / (name+".bin")
        entry = dict(source=source, rate=rate, centre=centre, radius=radius, negative=digest(file))
        old = index.get(name,{})
        current = photo.is_file() and old.get("image") == digest(photo)
        if not current or any(value != old.get(key) for key, value in entry.items()):
            if check:
                raise ValueError("Missing or changed negative "+name)
            photo.parent.mkdir(exist_ok=True,parents=True)
            photo.write_bytes(expose(file, rate, centre, radius))
            print("Printed", name, source, centre, radius*2+1)
        entry["image"] = digest(photo)
        verify(photo,rate,centre,radius)
        fresh[name] = entry
    assert len(fresh)==14
    if check:
        assert fresh == index
    else:
        INDEX.write_text(json.dumps(fresh,indent=2)+"\n",encoding="utf8",newline="\n")
    print(sum(item["radius"]*2+1 for item in fresh.values()), "exposures in 14 proof files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    run(parser.parse_args().check)
