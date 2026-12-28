"""Bake a small expression cue sheet from the programme WAV or Vorbis mix.
No learned or online alignment service. The mouth follows measured voiced
energy, lip rounding and opening follow the changing resonance bands.
"""
from pathlib import Path
import json
import subprocess
import numpy as np

RATE = 24000
FRAMES = 30
ROOT = Path(__file__).resolve().parents[2]
CUES = json.loads((ROOT / "data/events/station_cues.json").read_text(encoding="utf-8"))["cues"]


def pcm(source):
    import os
    return np.frombuffer(subprocess.check_output([
        os.getenv("FFMPEG", "ffmpeg"), "-nostdin", "-v", "error", "-i", str(source),
        "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"
    ]), "<f4")


def ease(x, low, high):
    u = np.clip((x - low) / (high - low), 0, 1)
    return u*u*(3-2*u)


def soft(z, taps=(1,2,1)):
    return np.convolve(z, np.asarray(taps)/sum(taps), mode="same")


def animate(x):
    # Space the photographs every 1/30s with a 55ms analysis window.
    n = 1320
    step = RATE // FRAMES
    w = np.lib.stride_tricks.sliding_window_view(np.pad(x, n//2), n)[::step]
    w = w * np.hanning(n)
    spectrum = np.abs(np.fft.rfft(w))**2
    freq = np.fft.rfftfreq(n, 1/RATE)
    db = lambda q: 10*np.log10(q+1e-9)
    def band(a,b):
        return db(spectrum[:, (freq>=a) & (freq<b)].sum(1))
    low = band(110,460)
    jaw = band(460,970)
    back = band(760,1550)
    front = band(1610,2550)
    hiss = band(3200,9150)
    volume = band(120,3400)
    level = volume - np.percentile(volume,96)
    active = ease(level, -23., -3.)
    voiced = ease(jaw-hiss, -14., 6.) * active
    # Closed consonants at the quiet edges, open jaw on stressed vowels.
    open_vowel = ease(jaw-low, -12., 7.)
    open_amount = (.14 + .61*open_vowel)*voiced + .14*active
    round_lip = voiced * ease(back-front, 3., 20.) * (1.-open_vowel*.37)
    spread = active * ease(front-back,-3.,10.)
    close = np.maximum(ease(hiss-volume, -12., -1.) * ease(level,-32.,-4.),
                       ease(low-jaw,6.,19.) * active)
    before = (1, 4, 6, 2, 1)
    values = np.stack([soft(open_amount),soft(round_lip,before),soft(spread,before),
                       soft(close),soft(active,(1,2,4,6,7,6,4,2,1))],axis=-1)
    return np.rint(np.clip(values,0.,1.)*100).astype(int).ravel().tolist()


out = {}
for key, cue in CUES.items():
    src = ROOT / ("assets/audio/voice/"+key+".ogg")
    if not src.exists() or cue.get("route"):
        continue
    out[key] = animate(pcm(src))
print(len(out), "editable readings")
(ROOT/"data/events/station_beats.json").write_text(
    "{\n"+",\n".join('  "' + k + '": ' + json.dumps(v, separators=(",",":")) for k,v in out.items())+"\n}\n",
    encoding="utf-8", newline="\n")
