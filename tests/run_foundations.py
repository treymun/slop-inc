"""Run save, record and civic regression probes under fresh headless profiles.

    python tests/run_foundations.py
    python tests/run_foundations.py office live --godot PATH_TO_GODOT

The live probe runs three matched policies in all three eras. No assets are
downloaded. Use a working Godot 4.8 project with its normal imports.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

PROJECT = Path(__file__).resolve().parents[1]
PROBES = ("clock", "free_play", "airwaves", "writer", "record", "office", "live", "field", "field_live", "workshop", "memory", "replay", "stats", "wire", "station", "preferences", "case_recordings", "archive_cues", "dead_letters", "returns", "reader", "audio", "recovery")


def find_engine():
    local = Path(os.environ.get("LOCALAPPDATA", ".")) / "Programs/Godot/4.8-stable/Godot_v4.8-stable_win64_console.exe"
    return os.getenv("GODOT") or shutil.which("godot") or shutil.which("godot4") or (str(local) if local.is_file() else None)


def run(godot, lab, name):
    profile = lab / "profile" / name
    profile.mkdir(parents=True)
    env = dict(os.environ, APPDATA=str(profile), XDG_DATA_HOME=str(profile),
               FOUNDATION=str(lab), CIVIC_QA="1")
    if os.name != "nt":
        env["HOME"] = str(profile)
    options = {}
    if os.name == "nt":
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = subprocess.SW_HIDE
        options.update(creationflags=subprocess.CREATE_NO_WINDOW, startupinfo=si)
    command = [godot, "--headless", "--audio-driver", "Dummy", "--quit-after", "1800",
               "--log-file", str(lab / (name + ".log")), "--script", f"res://tests/foundations/{name}.gd"]
    job = subprocess.run(command, env=env, cwd=PROJECT, timeout=360,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         encoding="utf8", errors="replace", **options)
    lines = job.stdout
    if job.returncode != 0 or "ERROR:" in lines or not re.search(r"failures\s+0\b", lines):
        print(lines[-5000:])
        raise SystemExit(f"{name} failed")
    for line in lines.splitlines():
        if "failures " in line or "TRACE " in line:
            print(f"{name}   {line}")
    if name == "live":
        traces = [json.loads(line) for line in (lab / "live.jsonl").read_text(encoding="utf8").splitlines()]
        if len(traces) != 9:
            raise SystemExit("Missing matched policy runs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probes", nargs="*", metavar="probe", help=", ".join(PROBES))
    parser.add_argument("--godot", default=find_engine())
    args = parser.parse_args()
    if not args.godot:
        parser.error("Set GODOT or supply --godot with the path to Godot 4.8")
    selected = args.probes or PROBES
    if len(set(selected)) != len(selected) or not set(selected).issubset(PROBES):
        parser.error("Choose each probe at most once from " + ", ".join(PROBES))
    with TemporaryDirectory(prefix="lab-") as root:
        for name in selected:
            run(args.godot, Path(root).resolve(), name)


if __name__ == "__main__":
    main()

