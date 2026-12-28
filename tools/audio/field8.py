"""Continuous location beds and short transport noises for the Windows sound mix.

Build with --source pointing to a folder of original, private Sound takes as
<key>/<key>.wav. No private recording state is needed by the game.
Requires numpy and FFmpeg. Keep the film head distinct from the map score.
"""
import math
from pathlib import Path
import subprocess
import numpy as np
from mix8 import argparse, os, meter, DIR, RATE
import mix8

# take, in/out, lufs, crossfade, filter
SCENES = {
    "paper": ("phoneside", 0.8, 34.3, -30, 2.3, "highpass=f=115,acompressor=threshold=.009:ratio=6:attack=.04:release=95,volume=1.8,alimiter=limit=.072:attack=3:release=100:level=0:latency=1"),
    "desk": ("cablefloor", .3, 38, -30, 2.3, "highpass=f=100"),
    "tower": ("racks", 9.1, 35, -31, 3.3, "highpass=f=80,lowpass=f=4000"),
    "road": ("commute", .4, 41, -29, 2.2, "highpass=f=65"),
    "pave": ("cobbles", .35, 25.8, -28.5, 2.6, "highpass=f=84,lowpass=f=7300"),
    "wind": ("emptyblock", .15, 37.4, -31, 2.85, "highpass=f=80"),
    "rain": ("gutters", .1, 29.75, -27, 3.08, "highpass=f=95,lowpass=f=10400"),
    "tide": ("tideline", .45, 35.55, -27, 2.8, "highpass=f=77,acompressor=threshold=.0065:ratio=6:attack=.03:release=120,volume=3,alimiter=limit=.081:attack=4:release=80:level=0:latency=1"),
    "steam": ("freight", .15, 21.45, -29, 1.73, "highpass=f=86,acompressor=threshold=.02:ratio=4:attack=.1:release=90"),
    "tram": ("tramstop", .2, 27, -28, 2.15, "highpass=f=80"),
    "reel": ("telecine", 3.1, 19.6, -27, 1.32, "highpass=f=110,lowpass=f=8700"),
    "switch": ("squelch", 1.826, 2.32, -26, 0, "highpass=f=125"),
    "knob": ("squelch", 3.65, 4.15, -26, 0, "highpass=f=110"),
    "clamp": ("pressroom", 11.47, 12.50, -25, 0, "highpass=f=92"),
    "paperflip": ("pressroom", 14.28, 15.13, -25, 0, "highpass=f=110"),
    "cut": ("reception", 7.45, 8.2, -26, 0, "highpass=f=95"),
    "start": ("telecine", .756, 1.96, -26, 0, "highpass=f=90"),
    "stop": ("telecine", 20.41, 21.17, -26, 0, "highpass=f=92"),
}


def convert(src, dst, start, end, target, overlap, effect):
    read = [opt.ffmpeg, "-nostdin", "-v", "error", "-threads", "1", "-filter_threads", "1",
            "-i", str(src), "-af", f"atrim=start={start}:end={end},{effect}", "-ar", str(RATE),
            "-ac", "2", "-f", "f32le", "-"]
    arr = np.frombuffer(subprocess.check_output(read), "<f4").copy().reshape(-1, 2)
    if overlap:
        k = round(overlap * RATE)
        fade = np.linspace(0, math.pi / 2, k, endpoint=False).reshape(-1, 1)
        cross = np.cos(fade)*arr[-k:] + np.sin(fade)*arr[:k]
        arr = np.vstack([arr[k:-k], cross])
    else:
        k = min(int(.022*RATE), len(arr)//6)
        tail = np.linspace(0., 1., k).reshape(-1, 1)
        arr[:k] *= tail
        arr[-k:] *= tail[::-1]
    path = opt.work / (dst.stem + ".wav")
    args = [opt.ffmpeg, "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ac", "2",
            "-ar", str(RATE), "-i", "-", "-c:a", "pcm_f32le", str(path)]
    subprocess.run(args, input=arr.astype("<f4").tobytes(), check=True)
    loud, _, peak = meter(path)
    gain = min(target-loud, -7.-peak)
    mix8.run(path, f"volume={gain:.2f}dB", "-ac", "2", "-c:a", "libvorbis", "-q:a", "4.3", str(dst))
    measured, spread, top = meter(dst)
    print(f"{dst.stem:13s} {len(arr)/RATE:6.2f}s  {measured:6.2f} LUFS {spread:4.1f} LU {top:6.2f} dBTP")
    if top >= -5.0:
        raise RuntimeError(f"Review {dst}")


def receiver(dst):
    # A quiet failing receiver. At low signal levels a second, brighter band
    # fades up behind the flickering power supply. Toneless and cyclic.
    gen = np.random.default_rng(771)
    seconds = 14
    count = RATE * seconds
    freq = np.fft.rfftfreq(count, 1/RATE)
    def band(lo, hi):
        spec = np.fft.rfft(gen.normal(size=count))
        spec *= np.minimum(1, freq/lo)**2 * np.minimum(1, hi/np.maximum(1, freq))**3
        out = np.fft.irfft(spec)
        return out / out.std()
    roll = np.interp(np.arange(count), np.linspace(0, count, 36), [0, *gen.uniform(0, 1, 34), 0])
    rough = band(10, 50)
    mid = band(300, 1600)
    mix = mid * (.48 + roll) + np.maximum(0, rough-.34)*roll*band(2200, 4000)*.7
    stereo = np.stack([mix + band(1200, 3900)*.29 for i in range(2)], 1)
    run = [opt.ffmpeg, "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ac", "2",
           "-ar", str(RATE), "-i", "-", "-c:a", "libvorbis", "-q:a", "4.5", str(dst)]
    subprocess.run(run, input=(stereo*.019).astype("<f4").tobytes(), check=True)
    print("carrier", meter(dst))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    ap.add_argument("--dest", type=Path, default=DIR / "locations")
    ap.add_argument("keys", nargs="*")
    opt = ap.parse_args()
    mix8.opt = opt
    opt.dest.mkdir(exist_ok=True, parents=True)
    opt.work.mkdir(exist_ok=True, parents=True)
    if not opt.keys or "carrier" in opt.keys:
        receiver(opt.dest / "carrier.ogg")
    for name in opt.keys or SCENES:
        if name == "carrier":
            continue
        which, *edit = SCENES[name]
        convert(opt.source / which / (which + ".wav"), opt.dest / (name + ".ogg"), *edit)
