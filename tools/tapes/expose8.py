r"""A single-camera work list for Slop Inc. Run from the Godot project root.
Usage
  python tools/tapes/expose8.py queue film rush01 hi_versailles --test 1,53,143
  python tools/tapes/expose8.py queue vhs master01 hi_notredame --samples 8
  python tools/tapes/expose8.py run "C:\Blender\blender.exe"
  python tools/tapes/expose8.py status
Set SLOP_EXPOSURES to a local scratch directory outside the project.
The runner exits once no more work is queued or a 'hold' file is present.
A new take is required for artistic revisions. Never overwrite an existing shot.
"""
import argparse
import hashlib
import json
import os
import subprocess
from datetime import datetime,timezone
from pathlib import Path
import sys
import time
import re

ROOT=Path(__file__).resolve().parents[2]
TOOLS=ROOT/'tools'/'tapes'
WORK=Path(os.environ.get("SLOP_EXPOSURES",ROOT.parent/"v8"/"exposures")).resolve()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def store(path,obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding="utf-8")
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dest(take,era,tid):
    return WORK/take/era/tid


def sources(era):
    return {tid:f.name for f in sorted(TOOLS.glob("tapes*.json")) if ("1919" in f.name)==(era=="film")
            for tid in read(f).get("tapes",{})}


def job(name):
    return WORK/"jobs"/(name+".json")


def queue(p):
    db=sources(p.era)
    assert re.fullmatch(r"[a-zA-Z0-9_-]{1,28}",p.take)
    assert p.take.lower() not in ("jobs","logs","hold")
    assert p.width>0 and p.width%8==0
    assert p.samples>0
    test=[int(f) for f in p.test.split(",") if f.strip()]
    assert all(x>0 for x in test)
    if p.camera!="main":
        assert p.era=="vhs" and p.ids==["hi_notredame"] and not test
    for tid in p.ids:
        assert tid in db, f"No such shot {tid} on {p.era}"
        name=f"{p.take}-{p.era}-{tid}"
        if job(name).exists() or dest(p.take,p.era,tid).exists():
            print(name,"already on record")
            continue
        entry=dict(name=name,take=p.take,era=p.era,tid=tid,script=db[tid],width=p.width,camera=p.camera,
                   samples=p.samples,test=test,queued=now(),created=time.time_ns(),
                   priority=p.priority if p.priority is not None else (-1 if test else 10),state="queued")
        store(job(name),entry)
        print("Queued",name)


def single(j, blender, threads):
    name=j['name']
    plate=dest(j['take'],j['era'],j['tid'])
    env={k:v for k,v in os.environ.items() if not k.startswith("PLATE_")}
    env.update(PLATES=str(WORK/j['take']),PLATE_WIDTH=str(j['width']),
               PLATE_SAMPLES=str(j['samples']),OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",
               PYTHONUNBUFFERED="1")
    camera=j.get("camera","main")
    if camera!="main":
        env["PLATE_INSPECT"]=str(TOOLS/"modern8_phoneplate.py")
        if camera=="commuter":
            env["QUAY_COMMUTER"]="1"
        else:
            env.pop("QUAY_COMMUTER",None)
    if j["test"]:
        env['PLATE_TEST']=','.join(map(str,j["test"]))
    args=[blender,"-b","-t",str(threads),"--python-exit-code","2","-P",
          "tools/tapes/stage8.py","--","tools/tapes/"+j["script"],j["tid"]]
    start=time.monotonic()
    j.update(state="running",started=now())
    store(job(name),j)
    print(now(),"Starting",name,flush=True)
    try:
        scripts=[*TOOLS.glob("*.py"), TOOLS/j["script"]]
        snap={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(scripts)}
        store(WORK/"logs"/(name+"-scripts.json"),snap)
        with (WORK/"logs"/(name+".log")).open("wb") as log:
            result=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=env,
                               creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        j["exit_code"]=result.returncode
        result.check_returncode()
        d=read(plate/("slate.json" if j['test'] else "ready.json"))
        frames=j['test'] or d['indices']
        assert all(1<=x<=d["frames"] for x in frames), "test frames out of range"
        assert all((plate/f"{x:04d}.jpg").is_file() for x in frames)
        if camera=="main":
            assert d["width"]==j["width"] and d["height"]==j["width"]*3//4
        else:
            assert (d["width"],d["height"],len(frames))==(112,196,150)
            import imageio_ffmpeg
            ff=imageio_ffmpeg.get_ffmpeg_exe()
            roll=plate/(camera+".png")
            subprocess.run([ff,"-v","error","-threads","2","-start_number","1","-i",str(plate/"%04d.jpg"),
                            "-vf","tile=15x10","-frames:v","1","-threads","2",str(roll)],check=True,
                            creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            j["roll"]=str(roll)
        assert d["samples"]==j["samples"]
        assert d["id"]==j["tid"]
        j["exposures"]=len(frames)
        j["state"]="test" if j["test"] else "exposed"
    except Exception as ex:
        j.update(state="failed",reason=repr(ex))
    j.update(elapsed_s=round(time.monotonic()-start,3),ended=now())
    store(job(name),j)
    print(now(),j["state"],name,j["elapsed_s"],"s",flush=True)
    return j["state"]!="failed"


def list_jobs():
    entries=[read(f) for f in (WORK/"jobs").glob("*.json")]
    return sorted(entries,key=lambda j:(j['priority'],j["created"]))


def run(p):
    log=WORK/"render.lock"
    with log.open('x') as f:
        f.write(str(os.getpid()))
    try:
        executed=0
        good=True
        last=time.monotonic()
        while not (WORK/"hold").exists() and (not p.max or executed<p.max):
            item=next((o for o in list_jobs() if o["state"]=="queued"),None)
            if item is None:
                if time.monotonic()-last < p.linger:
                    time.sleep(1.)
                    continue
                break
            good=single(item,p.blender,p.threads) and good
            executed+=1
            last=time.monotonic()
        return 0 if good else 2
    finally:
        log.unlink()


def status(p):
    entries=list_jobs()
    for state in ("running","queued","failed","test","exposed"):
        a=[j for j in entries if j['state']==state]
        names=[]
        if state not in ('test','exposed') or p.all:
            for j in a:
                name=j["name"]
                if state=='running':
                    out=dest(j["take"],j["era"],j["tid"])
                    if (out/"slate.json").exists():
                        goal=len(j["test"] or read(out/"slate.json")["indices"])
                        name+=f" {len(list(out.glob('[0-9]*.jpg')))}/{goal}"
                names.append(name)
        print(state,len(a),' '.join(names))
    if (WORK/"hold").exists():
        print("ON HOLD")
    print("runner", (WORK/"render.lock").read_text() if (WORK/"render.lock").exists() else "off")


def main():
    for p in ("jobs","logs"):
        (WORK/p).mkdir(parents=True,exist_ok=True)
    args=argparse.ArgumentParser()
    modes=args.add_subparsers(required=True)
    p=modes.add_parser("queue")
    p.add_argument("era",choices=("film","vhs"))
    p.add_argument("take")
    p.add_argument("ids",nargs="+")
    p.add_argument("--width",type=int,default=1440)
    p.add_argument("--samples",type=int,default=6)
    p.add_argument("--test",default="")
    p.add_argument("--camera",choices=("main","north_bank","commuter"),default="main")
    p.add_argument("--priority",type=int)
    p.set_defaults(func=queue)
    p=modes.add_parser("run")
    p.add_argument("blender",nargs="?",default="blender")
    p.add_argument("--threads",type=int,default=6)
    p.add_argument("--max",type=int,default=0)
    p.add_argument("--linger",type=float,default=0.,help="Keep the camera available for this many seconds between shots.")
    p.set_defaults(func=run)
    p=modes.add_parser("status")
    p.add_argument("--all",action="store_true")
    p.set_defaults(func=status)
    opts=args.parse_args()
    return opts.func(opts)


if __name__=="__main__":
    sys.exit(main())

