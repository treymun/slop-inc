"""Finish the trailer: Godot movie-writer frames + ElevenLabs score/SFX -> 1080p H.264 MP4.

Usage:  python tools/trailer/edit.py [out.mp4]
Reads art_src/trailer/raw/f########.png + f.wav (tools/trailer/trailer.tscn), score_a.mp3, boom.mp3, static.mp3.

Audio is mixed here (numpy) so every level change is a smooth ramp:
- the score leads; under the VHS-tape shot (13-17 s) it dips and the game's own tape audio comes up
- a burst of tape static on every cut (the cuts flash VHS static on screen)
- a sub boom lands on the end card
Video: lanczos upscale to 1080p, light sharpening, a gentle contrast/saturation grade.
"""

import glob
import os
import re
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, "..", "..", "art_src", "trailer"))
DUR = 30.0
SR = 48000
CUTS = [3.0, 9.0, 13.0, 17.0, 21.0, 26.6]
GLITCHES = [22.6]          # the collapse cinematic's flash, turned into a deliberate VHS static hit
TAPE = (13.0, 17.0)
END_HIT = 26.6


def decode(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def place(buf, clip, t, gain, align_peak=False):
    start = int(t * SR)
    if align_peak:
        env = np.abs(clip).mean(1)
        k = 480
        env = np.convolve(env, np.ones(k) / k, mode="same")
        start -= int(np.argmax(env[:int(1.5 * SR)]))
    s0, s1 = max(0, start), min(len(buf), start + len(clip))
    if s1 > s0:
        buf[s0:s1] += clip[s0 - start:s1 - start] * gain


def ramp(n, segments, default):
    """Piecewise gain curve with 0.25 s smoothstep ramps: segments = [(t0, t1, gain_inside)]."""
    t = np.arange(n) / SR
    g = np.full(n, default, np.float32)
    for (a, b, v) in segments:
        r = 0.25
        up = np.clip((t - (a - r)) / r, 0, 1)
        dn = np.clip(((b + r) - t) / r, 0, 1)
        w = np.minimum(up, dn)
        w = w * w * (3 - 2 * w)
        g = g * (1 - w) + v * w
    return g[:, None]


def mix():
    n = int(DUR * SR)
    out = np.zeros((n, 2), np.float32)
    score = decode(os.path.join(SRC, "score_a.mp3"))[:n]
    # score dips to 55% under the tape shot
    out[:len(score)] += score * ramp(len(score), [(TAPE[0], TAPE[1], 0.55)], 1.0) * 0.95
    game_path = os.path.join(SRC, "raw", "f.wav")
    if os.path.exists(game_path):
        game = decode(game_path)[:n]
        # the game sits low under the score, and carries the tape shot (tape audio + the tapes' own score)
        out[:len(game)] += game * ramp(len(game), [(TAPE[0], TAPE[1], 1.0)], 0.22)
    st = decode(os.path.join(SRC, "static.mp3"))
    for c in CUTS + GLITCHES:
        place(out, st[:int(0.35 * SR)] * np.linspace(1, 0, int(0.35 * SR), dtype=np.float32)[:, None] if len(st) >= int(0.35 * SR) else st,
              c - 0.02, 0.32)
    boom = decode(os.path.join(SRC, "boom.mp3"))
    idx = np.where(np.abs(boom).mean(1) > 0.02)[0]
    boom = boom[idx[0]:] if len(idx) else boom
    place(out, boom, END_HIT, 0.62)
    # soft knee limiter + fade out
    peak = np.max(np.abs(out)) + 1e-9
    out = out / max(1.0, peak / 0.98)
    out = np.tanh(out * 1.15) / np.tanh(1.15)
    f = int(1.0 * SR)
    out[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    out *= 0.70 / (np.max(np.abs(out)) + 1e-9)   # ~-14 LUFS, where streaming sites play trailers
    path = os.path.join(SRC, "mix.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    return path


def glitch_frames(frames):
    """VHS static over the few frames of each GLITCHES hit (originals kept in raw/orig/ so reruns don't stack)."""
    from PIL import Image
    rng = np.random.default_rng(7)
    os.makedirs(os.path.join(SRC, "raw", "orig"), exist_ok=True)
    for g in GLITCHES:
        f0 = int(round(g * 30))
        for k, amt in enumerate((0.85, 0.6, 0.38, 0.18)):
            if f0 + k >= len(frames):
                break
            path = frames[f0 + k]
            orig = os.path.join(SRC, "raw", "orig", os.path.basename(path))
            if not os.path.exists(orig):
                Image.open(path).save(orig)
            im = np.asarray(Image.open(orig).convert("RGB"), np.float32) / 255.0
            h, w, _ = im.shape
            n = rng.random(((h + 1) // 2, (w + 2) // 3)).repeat(2, 0).repeat(3, 1)[:h, :w, None]
            bands = (rng.random((h // 9 + 1, 1)) > 0.8).repeat(9, 0)[:h, :, None]
            noise = np.clip(n * np.array([0.92, 0.96, 1.0]) + bands * 0.5, 0, 1)
            shift = np.roll(im, int(rng.integers(-40, 40)), axis=1)
            outp = shift * (1 - amt) + noise * amt
            mode = Image.open(orig).mode
            Image.fromarray((np.clip(outp, 0, 1) * 255).astype(np.uint8)).convert(mode).save(path)


def encode(pattern, start, audio, out, vf, rate_args):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-start_number", start, "-i", pattern,
           "-i", audio, "-vf", vf, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow"] + rate_args + [
           "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
           "-t", str(DUR), out]
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SRC, "SlopInc_Trailer.mp4")
    frames = sorted(f for f in glob.glob(os.path.join(SRC, "raw", "f*.png")))
    glitch_frames(frames)
    if not frames:
        raise SystemExit("no frames recorded")
    m = re.search(r"f(\d+)\.png$", frames[0])
    pattern = os.path.join(SRC, "raw", f"f%0{len(m.group(1))}d.png")
    audio = mix()
    vf = (f"trim=0:{DUR},setpts=PTS-STARTPTS,scale=1920:1080:flags=lanczos,unsharp=5:5:0.45,"
          f"eq=contrast=1.05:saturation=1.07:gamma=0.98,fade=t=out:st={DUR - 0.5}:d=0.5,format=yuv420p")
    start = str(int(m.group(1)))
    # master (high quality) + share copy sized for upload limits (~23 MB: 6.0 Mbps video, two-pass)
    encode(pattern, start, audio, out, vf, ["-crf", "18"])
    share = out.replace(".mp4", "_share.mp4")
    passlog = os.path.join(SRC, "x264pass")
    for pas in (1, 2):
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-start_number", start, "-i", pattern,
               "-i", audio, "-vf", vf, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
               "-b:v", "6000k", "-maxrate", "9000k", "-bufsize", "12000k", "-pass", str(pas), "-passlogfile", passlog,
               "-profile:v", "high", "-pix_fmt", "yuv420p"]
        cmd += (["-an", "-f", "mp4", os.devnull] if pas == 1 else
                ["-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", str(DUR), share])
        subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)
    for f in glob.glob(passlog + "*"):
        os.remove(f)
    for pth in (out, share):
        print(pth, os.path.getsize(pth) // 1024, "KB")


if __name__ == "__main__":
    main()
