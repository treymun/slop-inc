"""Fetch the pinned MakeHuman CC0 data for Blender. No add-on required.

Optional offline development step, never required to play the executable.
Set SLOP_HUMANS to a directory outside the project, or pass it as a path.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import time
from urllib.request import urlopen
from urllib.parse import quote

INPUTS = json.loads(Path(__file__).with_name("cast8_inputs.json").read_text(encoding="utf-8"))
SYSTEM = "https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip"
CORE = "https://raw.githubusercontent.com/makehumancommunity/mpfb2/" + INPUTS["pin"] + "/src/mpfb/data/"


def verify(path, digest):
    if not path.is_file():
        return False
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest() == digest


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("location",nargs="?",type=Path,default=os.getenv("SLOP_HUMANS","builds/actor-data"))
    ap.add_argument("--check",action="store_true",help="verify locally without downloading")
    args=ap.parse_args()
    dest=args.location.resolve()
    def acquire(item):
        name,digest=item
        path=(dest/name).resolve()
        if dest not in path.parents:
            raise ValueError("Unknown destination")
        if verify(path,digest):
            return
        if path.exists() or args.check:
            raise ValueError(f"Missing or changed file {path}")
        path.parent.mkdir(exist_ok=True,parents=True)
        url=SYSTEM if name=="system.zip" else CORE+quote(name)
        for attempt in range(3):
            try:
                with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
                    archive=Path(tmp)/"data.tmp"
                    with urlopen(url,timeout=100) as src, archive.open("wb") as out:
                        shutil.copyfileobj(src,out)
                    if not verify(archive,digest):
                        raise ValueError(f"Upstream data changed for {name}")
                    archive.replace(path)
                return
            except OSError:
                if attempt==2:
                    raise
                time.sleep(1.5+attempt*2)
    records=list(INPUTS["sha256"].items())
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(acquire,records))
    print(f"Verified {len(records)} MakeHuman inputs in {dest}")


if __name__=="__main__":
    main()

