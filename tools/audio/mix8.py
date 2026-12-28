"""Make the listening masters from the unprocessed Sound WAV files.

Each source is named <key>/<key>.wav. Keep the private Sound sidecars
outside the source tree. The public game includes the final mixes. Requires
FFmpeg with libvorbis and its ebur128 filter. Set FFMPEG or pass --ffmpeg.
"""
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import wave

DIR = Path(__file__).resolve().parents[2] / "assets/audio"
RATE = 48000
# title, target integrated LUFS, in point, out point (zero means EOF), treatment
PAPER = "highpass=f=48,lowpass=f=7150,equalizer=f=2400:t=q:w=1.1:g=-1.7,extrastereo=m=.66"
CABLE = "highpass=f=38,lowpass=f=15200"
GLASS = "highpass=f=30"
SCORE = {
    "dialtone": ("The Closing Desk", -21.5, 7.72, 90, GLASS + ",acompressor=threshold=.056:ratio=2.8:attack=.5:release=165"),
    "postroom": ("Post Room", -22.0, 0, 0, PAPER + ",equalizer=f=1060:t=q:w=.8:g=-2.4"),
    "nighttrain": ("Train Orders", -23.0, 0, 0, PAPER),
    "vellum": ("Vellum", -24.0, 0, 0, PAPER),
    "uplink": ("First Connections", -22.0, 0, 0, CABLE),
    "standby": ("Please Stand By", -23.0, 14.3, 0, CABLE + ",bass=f=76:g=-3"),
    "deadchannel": ("Last to Leave", -24.0, 0, 0, CABLE),
    "lastseen": ("Last Seen", -22.0, 0, 99.5, GLASS + ",volume='if(lt(t,14),2.4,if(lt(t,21),1+(21-t)*.2,1))':eval=frame"),
    "overprint": ("Overprint", -23.0, 0, 92.5, GLASS),
    "unsent": ("Unsent", -24.0, 5.21, 86, GLASS),
    "blackout": ("Unlit Carriages", -21.0, 10.5, 85, PAPER),
    "interrupt": ("Six on the Line", -21.0, 4.5, 103.3, CABLE),
    "backlog": ("Rain on Glass", -21.0, 0, 101, GLASS),
    "porters": ("The Spare Keys", -23.0, 0, 105, GLASS),
    "admissions": ("Night Register", -22.0, 0, 93.5, GLASS + ",volume='if(lt(t,14),2,if(lt(t,24),1+(24-t)*.1,1))':eval=frame"),
    "ofrecord": ("Of Record", -22.0, 0, 0, GLASS),
    "names": ("Someone to Read the Names", -23.0, 0, 105, GLASS),
}


def run(src, filters, *ending):
    line = [opt.ffmpeg, "-nostdin", "-v", "info", "-hide_banner", "-y",
            "-threads", "1", "-filter_threads", "1", "-nostats", "-i", str(src),
            "-map", "0:a:0", "-map_metadata", "-1", "-af", filters] + list(ending)
    result = subprocess.run(line, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    log = result.stderr.decode("utf8", "replace")
    if result.returncode:
        raise RuntimeError(f"{src} {log[-750:]}")
    return log


def meter(src, filters="anull"):
    line = run(src, filters + ",ebur128=peak=true:framelog=verbose", "-f", "null", "-")
    text = line.rsplit("Summary:", 1)[-1]
    return tuple(float(re.search(key + r":\s*(-?\d+\.?\d*)", text)[1])
                 for key in ("I", "LRA", "Peak"))


def score(key):
    title, target, start, end, effect = SCORE[key]
    src = opt.source / key / (key + ".wav")
    with wave.open(str(src)) as w:
        secs = w.getnframes() / w.getframerate()
    stop = min(secs, end or secs)
    length = stop - start
    head = .65 if start > 0 else .035
    tail = 1.8 if end > 0 else .75
    eq = (f"atrim=start={start}:end={stop},asetpts=PTS-STARTPTS,aresample={RATE},"
          f"{effect},afade=t=in:d={head},afade=t=out:st={length-tail}:d={tail}")
    raw, spread, top = meter(src, eq)
    gain = min(target - raw, -4.9 - top)
    dst = opt.dest / "score" / (key + ".ogg")
    dst.parent.mkdir(parents=True, exist_ok=True)
    run(src, f"{eq},volume={gain:.2f}dB", "-ac", "2", "-c:a", "libvorbis", "-q:a", "5.2",
        "-metadata", "title=" + title, "-metadata", "album=Slop Inc", str(dst))
    loud, lra, peak = meter(dst)
    if peak > -3.4 or not all(map(math.isfinite, (loud, lra, peak))):
        raise ValueError(f"Review {key}: {peak=} {loud=}")
    print(f"{key:14s} {length:6.2f} s {loud:5.1f} LUFS {lra:5.1f} LU {peak:5.1f} dBTP  {gain:+4.1f} dB", flush=True)
    return dict(id=key, title=title, duration=round(length, 2), target=target,
                gain=round(gain, 2), lufs=loud, range_lu=lra, peak_dbtp=peak)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--dest", type=Path, default=DIR)
    parser.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    parser.add_argument("--report", type=Path)
    parser.add_argument("keys", nargs="*")
    opt = parser.parse_args()
    results = [score(key) for key in opt.keys or SCORE.keys()]
    if opt.report:
        opt.report.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
