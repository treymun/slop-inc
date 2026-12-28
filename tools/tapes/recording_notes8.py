"""Readable cue sheets for the archive. The editor's clock is 30 Hz.
The projector receives a timestamp locked to the nearest actual source frame.
"""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
NOTES=Path(__file__).with_suffix(".json")


def book():
    return json.loads(NOTES.read_bytes())


def fields(era,tid,scan,table=None):
    if table is None:
        table=book()
    k=era+"/"+tid
    if k not in table:
        raise ValueError("Missing source card "+k)
    origin,receipt,lines=table[k]
    hz=int(scan["rate"])
    frames=round(hz*scan["duration"])
    if not (2<=len(origin)<=36 and 20<=len(receipt)<=210 and 2<=len(lines)<=10):
        raise ValueError("Invalid source card "+k)
    subtitles=[]
    last=-1
    for f,note in lines:
        stamp=round((f-1)*hz/30)
        if (type(f)!=int or not last<stamp<frames or len(note)>52
                or not note.strip() or note.strip()!=note):
            raise ValueError(f"Invalid line in {k} at frame {f}: {note}")
        subtitles.append({"at":round(stamp/hz,6),"text":note})
        last=stamp
    return {"source8":origin,"receipt8":receipt,"captions":subtitles}


def validate(apply=False):
    # Use an explicit mode to revise a line on a previously installed film.
    # A case transcript is part of its original case and lives separately.
    from cut8 import publish
    all_notes=book()
    seen=set()
    count=0
    lines=0
    dirty={}
    for era,folder in [("vhs","tapes"),("film","tapes_1919")]:
        p=ROOT/"assets"/folder/"index.json"
        index=json.loads(p.read_bytes())
        changed=False
        for tid,entry in index.items():
            if entry.get("case8") or not entry.get("scan8"):
                continue
            lookup=era+"/"+tid
            data=fields(era,tid,entry["scan8"],all_notes)
            if data["receipt8"] in seen:
                raise ValueError("Reused receipt in "+lookup)
            seen.add(data["receipt8"])
            count+=1
            lines+=len(data["captions"])
            if any(data[key]!=entry.get(key) for key in data):
                if not apply:
                    raise ValueError("Outdated labels in "+lookup)
                entry.update(data)
                changed=True
        if changed:
            dirty[p]=index
    for path,index in dirty.items():
        publish(path,json.dumps(index,ensure_ascii=False,indent=1)+"\n")
    print(f"{count} source cards, {lines} cue points, {len(dirty)} updated indexes.")


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--apply",action="store_true")
    validate(p.parse_args().apply)

