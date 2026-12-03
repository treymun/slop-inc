"""Turn raw 1919 film renders into old newsreel footage and encode .ogv (the 1919 era's answer to vhs.py).

Run:  python tools/tapes/film.py tools/tapes/tapes_1919.json <tape_id|all> [--frames-only] [--no-audio] [--sheet]
Reads  art_src/tapes/frames_1919/<id>/0001.png ... + meta.json (tape_scene.py with tapes_1919.json)
Writes art_src/tapes/film/<id>/0001.png ... (18 fps), art_src/tapes/audio_1919/<id>.wav,
       assets/tapes_1919/<id>.ogv + index.json, and art_src/tapes/posters_1919/<id>.png

The look: undercranked 18 fps, orthochromatic black-and-white (reds go dark), silent-era toning (blue for night, amber for
lamp light, sepia for day, a sickly green for gas), crushed blacks, grain, dust, hairs, running scratches, gate weave,
flicker, a projector-gate vignette with rounded corners, film burns and splices. Sound is band-limited like an early
optical track with a projector running under it. Deterministic (seeded per film).
"""

import json
import math
import os
import subprocess
import sys
import wave
import zlib

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "art_src", "tapes")
OUT_ASSETS = os.path.join(ROOT, "assets", "tapes_1919")
W, H = 480, 360
OUT_FPS = 18
sys.path.insert(0, HERE)
import tape_audio as TA  # noqa: E402
from vhs import hblur, shift_rows, smooth1d, vblur, ease  # noqa: E402

TINTS = {"sepia": (1.07, 0.95, 0.76), "amber": (1.14, 0.92, 0.6), "night": (0.68, 0.82, 1.08), "gas": (0.9, 1.02, 0.78),
         "rose": (1.1, 0.9, 0.78), "fire": (1.18, 0.86, 0.6)}


def default_tint(spec):
    st, so = spec.get("set"), spec.get("set_opts", {})
    mist = so.get("mist")
    if isinstance(mist, dict) and mist.get("c") and mist["c"][2] < 0.7:
        return "gas"
    if st in ("dugout", "aidpost"):
        return "amber"
    if so.get("time") == "night":
        return "night"
    if so.get("time") == "dusk" or st == "nomansland":
        return "rose"
    return "sepia"


class Reel:
    def __init__(self, tid, spec, meta):
        self.tid = tid
        self.spec = spec
        self.f = spec.get("film", {})
        self.meta = meta
        self.n = meta["frames"]
        self.src_fps = meta.get("fps", 30)
        self.m = int(self.n * OUT_FPS / self.src_fps)
        self.energy = np.array(meta.get("energy", [0] * self.n), np.float32)
        self.rng = np.random.default_rng(zlib.crc32(("film" + tid).encode()))
        self.mode = self.f.get("mode", "normal")
        self.violence = self.f.get("violence", 0.2)
        self.tint = np.array(TINTS[self.f.get("tint", default_tint(spec))], np.float32)
        self.exp = None
        self.weave = (smooth1d(self.rng, self.m + 8, 3, 1.1), smooth1d(self.rng, self.m + 8, 3, 0.8))
        self.flick = smooth1d(self.rng, self.m + 8, 1, 0.05)
        self.scratches = self._plan_scratches()
        self.hair = None
        self.damage = []
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u, v = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
        self.vig = np.clip(1.0 - 0.42 * (u * u + v * v) ** 1.25, 0, 1)
        r = 26.0
        cx = np.clip(np.maximum(r - xx, xx - (W - 1 - r)), 0, None)
        cy = np.clip(np.maximum(r - yy, yy - (H - 1 - r)), 0, None)
        self.gate = np.clip(1.0 - (np.sqrt(cx * cx + cy * cy) - r + 1.5), 0, 1)

    def _plan_scratches(self):
        out = []
        for _ in range(int(self.rng.integers(1, 3))):
            f0 = int(self.rng.integers(0, max(1, self.m - 20)))
            out.append({"x": float(self.rng.uniform(40, W - 40)), "f0": f0, "f1": min(self.m, f0 + int(self.rng.integers(25, 90))),
                        "drift": float(self.rng.uniform(-0.4, 0.4)), "bright": bool(self.rng.random() < 0.7)})
        return out

    def src_index(self, k):
        i = int(round(k * self.src_fps / OUT_FPS))
        if self.mode == "insanity" and self.rng.random() < 0.08:
            i = max(0, i - int(self.rng.integers(2, 8)))
        return min(self.n - 1, i)

    def process(self, k, src):
        rng = self.rng
        i = self.src_index(k)
        e = float(self.energy[i])
        a = np.asarray(src.convert("RGB").resize((W, H), Image.BILINEAR), np.float32) / 255.0
        # picture changes for some symptoms
        if self.mode == "nausea":
            yy = np.arange(H, dtype=np.float32)
            a = shift_rows(a, 3.0 * np.sin(yy / 42.0 + k * 0.15) * (0.6 + 0.4 * math.sin(k * 0.08)))
        if self.mode == "heat":
            yy = np.arange(H, dtype=np.float32)
            a = shift_rows(a, 1.4 * np.sin(yy / 7.0 - k * 0.9))
        if self.mode == "insanity" and rng.random() < 0.1:
            z = 1.25
            cw, ch = int(W / z), int(H / z)
            ox, oy = (W - cw) // 2, int((H - ch) * 0.4)
            a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).crop((ox, oy, ox + cw, oy + ch)).resize((W, H)), np.float32) / 255.0
        # orthochromatic stock: blind to red, so blood and lips go dark
        y = a @ np.array([0.10, 0.50, 0.40], np.float32)
        # exposure: the cameraman opens up in the dark, never fully
        mean = float(y.mean())
        target = 0.30 if self.f.get("dark") else 0.38
        if self.exp is None:
            self.exp = mean
        self.exp += (mean - self.exp) * 0.25
        y = y * float(np.clip(target / max(1e-3, self.exp), 0.85, 2.6))
        if self.mode == "flash" and (rng.random() < 0.05 + 0.3 * e):
            y = np.clip(y * 2.4 + 0.3, 0, 1.6)
        # soft lens + halation around highlights
        y = y * 0.82 + vblur(hblur(y, 1), 1) * 0.18
        y = y + vblur(hblur(np.clip(y - 0.75, 0, 1), 6), 6) * 0.6
        # characteristic curve: crushed blacks, rolled-off highlights
        y = np.clip(y, 0, 1.4)
        y = np.clip((y - 0.03) / 0.95, 0, 1.4)
        y = np.where(y > 0.78, 0.78 + (y - 0.78) * 0.35, y)
        y = y * y * (3 - 2 * np.clip(y, 0, 1)) * 0.55 + y * 0.45
        # flicker (the shutter and the lamp), stronger on violent frames
        y = y * (1.0 + float(self.flick[k]) + (0.08 * float(rng.random() < 0.06)))
        # grain: clumpy, finer in the highlights
        g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
        g = np.asarray(Image.fromarray(((g * 0.25 + 0.5) * 255).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255.0 - 0.5
        y = y + g * (0.13 - 0.06 * np.clip(y, 0, 1)) + rng.standard_normal((H, W)).astype(np.float32) * 0.02
        dmg = 0.0
        # dust and specks
        img = Image.fromarray((np.clip(y, 0, 1) * 255).astype(np.uint8), "L")
        d = ImageDraw.Draw(img)
        for _ in range(int(rng.poisson(3 + 6 * self.violence * e))):
            x0, y0, r = int(rng.integers(0, W)), int(rng.integers(0, H)), int(rng.integers(1, 4))
            d.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=int(rng.choice([8, 235])))
            dmg += 0.05
        # a hair caught in the gate for a few frames
        if self.hair is None and rng.random() < 0.025:
            self.hair = [int(rng.integers(3, 8)), float(rng.uniform(60, W - 60)), float(rng.uniform(40, H - 40)), float(rng.uniform(0, 6.28))]
        if self.hair is not None:
            left, hx, hy, ang = self.hair
            pts = [(hx + math.cos(ang + 0.15 * j) * j * 4, hy + math.sin(ang + 0.15 * j) * j * 3 + 6 * math.sin(j * 0.6)) for j in range(16)]
            d.line(pts, fill=12, width=1)
            self.hair[0] -= 1
            if self.hair[0] <= 0:
                self.hair = None
        y = np.asarray(img, np.float32) / 255.0
        # running scratches
        for s in self.scratches:
            if s["f0"] <= k < s["f1"]:
                x = int(s["x"] + s["drift"] * (k - s["f0"]) + rng.normal(0, 0.6)) % W
                amp = 0.35 * (0.5 + 0.5 * rng.random())
                y[:, x] = np.clip(y[:, x] + (amp if s["bright"] else -amp), 0, 1)
                if rng.random() < 0.5:
                    y[:, (x + 1) % W] = np.clip(y[:, (x + 1) % W] + (amp * 0.5 if s["bright"] else -amp * 0.5), 0, 1)
                dmg += 0.1
        # gate weave and the odd frame jump
        dx, dy = float(self.weave[0][k]), float(self.weave[1][k]) + (6.0 * self.violence * e * (rng.random() - 0.5))
        y = np.roll(np.roll(y, int(round(dy)), 0), int(round(dx)), 1)
        # scripted damage: splices (coma), the camera knocked (grab), a film burn (burnout / end_burn)
        n = self.m
        if self.mode == "coma":
            seg = n // 4
            if 0 < k and k % seg < 3:
                y = y * 0.15 + rng.random((H, W)).astype(np.float32) * 0.25
                y[int(rng.integers(0, H - 8)):, :] *= 0.2
                dmg += 1.0
        g0 = self.f.get("grab")
        if g0:
            gk = int(g0 * OUT_FPS / self.src_fps)
            if k >= gk:
                u = (k - gk) / max(1, n - gk)
                y = np.roll(y, int(rng.normal(0, 18 * (1 - u))), 0)
                y = y * (1 - 0.6 * ease(u * 1.4)) + rng.random((H, W)).astype(np.float32) * 0.25 * ease(u * 2)
                dmg += 0.6
        burn = self.f.get("burnout")
        if burn or self.f.get("end_burn"):
            bk = int((burn if burn else self.n - 16) * OUT_FPS / self.src_fps)
            if k >= bk:
                u = (k - bk) / max(1, n - bk)
                y = self.film_burn(y, u)
                dmg += 1.0
        # leader flashes at the loop seam
        if k < 2 or k >= n - 2:
            y = np.clip(y * 0.5 + 0.55 + rng.random((H, W)).astype(np.float32) * 0.15, 0, 1)
            dmg += 1.0
        self.damage.append(round(min(1.0, dmg), 3))
        # projector gate: vignette and rounded corners, then the toning
        y = np.clip(y, 0, 1) * self.vig * self.gate
        rgb = np.clip(y[..., None] * self.tint[None, None, :] + np.array([0.02, 0.016, 0.01], np.float32) * self.gate[..., None], 0, 1)
        return Image.fromarray((rgb * 255).astype(np.uint8))

    def film_burn(self, y, u):
        """The frame sticks in the gate and the lamp burns through it: a blistering hole that eats the picture."""
        rng = self.rng
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        cx, cy = W * 0.55, H * 0.45
        r = 8 + u * u * 420
        wob = 18 * np.sin(np.arctan2(yy - cy, xx - cx) * 7 + u * 9)
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) + wob
        hole = np.clip((r - dist) / 30.0, 0, 1)
        rim = np.clip(1.0 - np.abs(dist - r) / 22.0, 0, 1)
        y = y * (1 - rim * 0.7) + rim * 0.05
        return np.clip(y * (1 - hole) + hole * (0.9 + 0.1 * rng.random((H, W)).astype(np.float32)), 0, 1)


def build(tid, spec, frames_only=False, audio=True):
    fdir = os.path.join(SRC, "frames_1919", tid)
    meta = json.load(open(os.path.join(fdir, "meta.json"), encoding="utf-8"))
    out = os.path.join(SRC, "film", tid)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".png"):
            os.remove(os.path.join(out, f))
    reel = Reel(tid, spec, meta)
    for k in range(reel.m):
        i = reel.src_index(k)
        src = Image.open(os.path.join(fdir, f"{i + 1:04d}.png"))
        reel.process(k, src).save(os.path.join(out, f"{k + 1:04d}.png"))
    json.dump({"damage": reel.damage, "fps": OUT_FPS, "frames": reel.m, "src_fps": reel.src_fps, "src_frames": reel.n},
              open(os.path.join(out, "track.json"), "w"))
    os.makedirs(os.path.join(SRC, "posters_1919"), exist_ok=True)
    Image.open(os.path.join(out, f"{int(reel.m * 0.45):04d}.png")).save(os.path.join(SRC, "posters_1919", f"{tid}.png"))
    if audio:
        mix(tid, spec)
    if not frames_only:
        encode(tid)


# ------------------------------------------------------------------------------------------------ sound
def mix(tid, spec):
    SR = TA.SR
    meta = json.load(open(os.path.join(SRC, "frames_1919", tid, "meta.json"), encoding="utf-8"))
    trk = json.load(open(os.path.join(SRC, "film", tid, "track.json"), encoding="utf-8"))
    fps = meta.get("fps", 30)
    n_frames = meta["frames"]
    dur = n_frames / fps
    N = int(dur * SR)
    au = spec.get("audio", {})
    fl = spec.get("film", {})
    rng = np.random.default_rng(zlib.crc32(("snd" + tid).encode()))
    out = np.zeros(N, np.float32)
    if au.get("bed"):
        b = TA.load(au["bed"])
        off = int(rng.integers(0, max(1, len(b) // 3)))
        out += np.concatenate([b[off:], b, b, b])[:N] * TA.db(au.get("bed_db", -14))
    events = meta.get("events", [])
    for cue in au.get("cues", []):
        name, when, gdb = cue[0], cue[1], cue[2]
        align = cue[3] if len(cue) > 3 else "start"
        jit = cue[4] if len(cue) > 4 else 0.0
        frames = events if when == "events" else ([events[int(when[2:])]] if isinstance(when, str) and when.startswith("ev") and events else [when])
        for j, fr in enumerate(frames):
            if not isinstance(fr, (int, float)):
                continue
            nm = name.split("|")[j % len(name.split("|"))] if "|" in name else name
            a = TA.pitch(TA.trim_lead(TA.load(nm)), 1.0 + jit * float(rng.uniform(-1, 1)))
            start = int(fr / fps * SR)
            if align == "peak":
                env = np.convolve(np.abs(a), np.ones(400) / 400, mode="same")
                start -= int(np.argmax(env))
            s0, s1 = max(0, start), min(N, start + len(a))
            if s1 > s0:
                out[s0:s1] += a[s0 - start:s1 - start] * TA.db(gdb)
    t = np.arange(N) / SR
    # early optical sound: narrow band, compressed, a little distortion
    sig = np.tanh(out * 1.8) / 1.8
    win = int(0.1 * SR)
    rms = np.sqrt(np.convolve(sig ** 2, np.ones(win) / win, mode="same") + 1e-8)
    sig = sig * np.convolve(np.clip(0.13 / rms, 0.4, 2.0), np.ones(win * 3) / (win * 3), mode="same")
    sig = TA.fft_filter(sig, lo=160, hi=4200, order=3)
    dev = 0.002 * np.sin(2 * np.pi * 1.1 * t + rng.uniform(0, 6)) + 0.0008 * np.sin(2 * np.pi * 18.0 * t)
    src_t = np.clip(np.cumsum(1.0 + dev) - 1.0, 0, N - 1)
    sig = np.interp(src_t, np.arange(N), sig)
    # the projector under it all, hiss and pops; pops follow the picture's damage
    proj = TA.load("projector")
    sig += np.concatenate([proj, proj, proj, proj])[:N] * TA.db(-24)
    sig += TA.fft_filter(rng.standard_normal(N).astype(np.float32), lo=300, hi=6000) * TA.db(-36)
    dmg = np.array(trk["damage"], np.float32)
    d_s = np.interp(t * OUT_FPS, np.arange(len(dmg)), dmg)
    pops = (rng.random(N) < 0.0006 + 0.004 * d_s) * rng.uniform(-0.5, 0.5, N)
    sig += TA.fft_filter(pops.astype(np.float32), lo=200, hi=5000) * 1.5
    # scripted endings
    burn = fl.get("burnout") or (n_frames - 16 if fl.get("end_burn") else None)
    if burn:
        s = int(burn / fps * SR)
        k = np.clip((t[s:] - t[s]) / max(0.2, (dur - t[s]) * 0.6), 0, 1)
        flap = (np.sign(np.sin(2 * np.pi * 12 * t[s:])) * 0.08 + TA.fft_filter(rng.standard_normal(N - s), lo=400, hi=5000) * 0.12)
        sig[s:] = sig[s:] * (1 - k) + flap * k
    g = fl.get("grab")
    if g:
        s = int(g / fps * SR)
        k = np.clip((t[s:] - t[s]) / 0.6, 0, 1)
        sig[s:] = sig[s:] * (1 - 0.75 * k) + TA.fft_filter(rng.standard_normal(N - s), lo=200, hi=5000) * 0.12 * k
    if fl.get("mode") == "coma":
        seg = n_frames // 4
        for kk in range(1, 4):
            s = int(kk * seg / fps * SR)
            e = min(N, s + int(0.16 * SR))
            sig[s:e] = TA.fft_filter(rng.standard_normal(e - s), lo=300, hi=4000) * 0.2
    fade = int(0.06 * SR)
    sig[:fade] *= np.linspace(0, 1, fade)
    sig[-fade:] *= np.linspace(1, 0, fade)
    # level by loudness, not by the loudest pop: aim for -20 dBFS RMS, then a soft limiter keeps peaks under -1 dBFS
    rms_all = float(np.sqrt(np.mean(sig ** 2)) + 1e-9)
    # per-film trim (event films: bring them to about -18 LUFS; the 43 older films have no trim_db and are unchanged)
    sig = sig * (TA.db(-20 + float(spec.get("audio", {}).get("trim_db", 0.0))) / rms_all)
    lim = TA.db(-1)
    sig = np.tanh(sig / lim) * lim
    os.makedirs(os.path.join(SRC, "audio_1919"), exist_ok=True)
    with wave.open(os.path.join(SRC, "audio_1919", f"{tid}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(sig, -1, 1) * 32767).astype(np.int16).tobytes())
    print(f"{tid}: audio {dur:.1f}s", flush=True)


def encode(tid):
    out = os.path.join(SRC, "film", tid)
    os.makedirs(OUT_ASSETS, exist_ok=True)
    ogv = os.path.join(OUT_ASSETS, f"{tid}.ogv")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(OUT_FPS), "-i", os.path.join(out, "%04d.png")]
    wav = os.path.join(SRC, "audio_1919", f"{tid}.wav")
    if os.path.exists(wav):
        cmd += ["-i", wav, "-c:a", "libvorbis", "-q:a", "2", "-ac", "1", "-shortest"]
    cmd += ["-c:v", "libtheora", "-q:v", "6", "-pix_fmt", "yuv420p", ogv]
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)
    print(f"{tid}: {os.path.getsize(ogv) // 1024} KB{' +audio' if os.path.exists(wav) else ''}", flush=True)


def sheet(ids, path):
    rows = []
    for tid in ids:
        out = os.path.join(SRC, "film", tid)
        fs = sorted(x for x in os.listdir(out) if x.endswith(".png"))
        picks = [fs[int(2 + i * (len(fs) - 5) / 5)] for i in range(6)]
        r = Image.new("RGB", (240 * 6, 180))
        for i, p in enumerate(picks):
            r.paste(Image.open(os.path.join(out, p)).resize((240, 180)), (240 * i, 0))
        rows.append(r)
    s = Image.new("RGB", (240 * 6, 180 * len(rows)))
    for i, r in enumerate(rows):
        s.paste(r, (0, 180 * i))
    s.save(path)


def write_index(spec):
    """assets/tapes_1919/index.json: reel number, date and score per film (read by src/ui/TapeMonitor.gd in 1919)."""
    idx = {}
    for i, (tid, t) in enumerate(spec["tapes"].items()):
        if not os.path.exists(os.path.join(OUT_ASSETS, f"{tid}.ogv")):
            continue
        fl = t.get("film", {})
        idx[tid] = {"no": i + 1, "date": fl.get("date", "1919"), "music": fl.get("music", "trench_lament" if i < 15 else "trench_dread")}
        if t.get("for") or t.get("label"):
            # a shared Transmission / Abilities film: shown for every trait it lists (TapeMonitor.film_for), with its label;
            # an event film (ev_*) has a label and no "for" (the game plays it by id)
            idx[tid]["label"] = t.get("label", tid.upper())
        if t.get("for"):
            idx[tid]["for"] = t["for"]
    os.makedirs(OUT_ASSETS, exist_ok=True)
    json.dump(idx, open(os.path.join(OUT_ASSETS, "index.json"), "w", encoding="utf-8"), indent=1)


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    which = sys.argv[2]
    ids = list(spec["tapes"].keys()) if which == "all" else which.split(",")
    ids = [i for i in ids if os.path.exists(os.path.join(SRC, "frames_1919", i, "meta.json")) and
           os.path.exists(os.path.join(SRC, "frames_1919", i, f"{spec['tapes'][i]['frames']:04d}.png"))]
    for tid in ids:
        if "--encode-only" in sys.argv:
            encode(tid)
        elif "--audio-only" in sys.argv:
            mix(tid, spec["tapes"][tid])
            encode(tid)
        else:
            build(tid, spec["tapes"][tid], "--frames-only" in sys.argv, "--no-audio" not in sys.argv)
    sheet_out = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--sheet=")), None)
    if ("--sheet" in sys.argv or sheet_out) and ids:
        sheet(ids, sheet_out or os.path.join(SRC, "film_sheet.png"))
    write_index(spec)


if __name__ == "__main__":
    main()
