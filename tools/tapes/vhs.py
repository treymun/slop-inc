"""Turn raw tape renders into found-footage VHS clips (camcorder OSD + analogue tape damage) and encode .ogv.

Run:  python tools/tapes/vhs.py <tapes.json> <tape_id|all> [--frames-only] [--sheet]
Reads  art_src/tapes/frames/<id>/0001.png ... + meta.json (from tape_scene.py)
Writes art_src/tapes/vhs/<id>/0001.png ..., assets/tapes/<id>.ogv (+ index.json) and art_src/tapes/posters/<id>.png

Everything is deterministic (seeded per tape) so re-running gives the same tape.
"""

import json
import math
import os
import subprocess
import zlib
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "art_src", "tapes")
OUT_ASSETS = os.path.join(ROOT, "assets", "tapes")
W, H = 480, 360

# ------------------------------------------------------------------------------------------- camcorder font (5x7)
GLYPHS = {
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11111 00010 00100 00010 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 10001 11001 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 10001 01010 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    ":": "00000 01100 01100 00000 01100 01100 00000", ".": "00000 00000 00000 00000 00000 01100 01100",
    "-": "00000 00000 00000 11111 00000 00000 00000", "/": "00001 00010 00010 00100 01000 01000 10000",
    " ": "00000 00000 00000 00000 00000 00000 00000", ">": "10000 11000 11100 11110 11100 11000 10000",
    "+": "00000 00100 00100 11111 00100 00100 00000",
}


def osd_text(draw, x, y, text, scale=2, col=(255, 255, 255), shadow=(0, 0, 0)):
    cx = x
    for ch in text.upper():
        g = GLYPHS.get(ch, GLYPHS[" "])
        rows = g.split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    px, py = cx + rx * scale, y + ry * scale
                    if shadow:
                        draw.rectangle([px + 1, py + 1, px + scale, py + scale], fill=shadow)
                    draw.rectangle([px, py, px + scale - 1, py + scale - 1], fill=col)
        cx += 6 * scale
    return cx


def text_w(text, scale=2):
    return len(text) * 6 * scale


# ------------------------------------------------------------------------------------------- helpers
def hblur(a, r):
    """Horizontal box blur (radius r, twice = ~gaussian), edge-clamped. a: (H, W) or (H, W, C)."""
    if r <= 0:
        return a
    for _ in range(2):
        pad = np.concatenate([np.repeat(a[:, :1], r + 1, 1), a, np.repeat(a[:, -1:], r, 1)], 1)
        c = np.cumsum(pad, 1, dtype=np.float32)
        a = (c[:, 2 * r + 1:] - c[:, :-(2 * r + 1)]) / (2 * r + 1)
    return a


def vblur(a, r):
    return np.swapaxes(hblur(np.swapaxes(a, 0, 1), r), 0, 1)


def shift_rows(a, off):
    """Shift each row horizontally by off[y] pixels (float), clamp edges. a: (H, W, C)."""
    h, w = a.shape[:2]
    xs = np.arange(w, dtype=np.float32)[None, :] - off[:, None]
    xs = np.clip(xs, 0, w - 1.001)
    x0 = xs.astype(np.int32)
    fr = (xs - x0)[..., None]
    rows = np.arange(h)[:, None]
    return a[rows, x0] * (1 - fr) + a[rows, x0 + 1] * fr


def rgb2yiq(a):
    m = np.array([[0.299, 0.587, 0.114], [0.596, -0.274, -0.322], [0.211, -0.523, 0.312]], np.float32)
    return a @ m.T


def yiq2rgb(a):
    m = np.array([[1.0, 0.956, 0.621], [1.0, -0.272, -0.647], [1.0, -1.106, 1.703]], np.float32)
    return a @ m.T


def smooth1d(rng, n, corr, amp):
    """Correlated noise along one axis (random walk filtered)."""
    v = rng.standard_normal(n).astype(np.float32)
    k = max(1, int(corr))
    v = np.convolve(v, np.ones(k) / k, mode="same")
    return v / (np.std(v) + 1e-6) * amp


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------------------------------- the tape
class Tape:
    def __init__(self, tid, spec, meta):
        self.tid = tid
        self.spec = spec
        self.v = spec.get("vhs", {})
        self.meta = meta
        self.n = meta["frames"]
        self.fps = meta.get("fps", 30)
        self.energy = np.array(meta.get("energy", [0] * self.n), np.float32)
        self.rng = np.random.default_rng(zlib.crc32(tid.encode()))
        self.mode = self.v.get("mode", "normal")
        self.violence = self.v.get("violence", 0.2)
        self.prev = None
        self.agc = None
        self.roll_events = self._plan_rolls()
        self.base_tc = self.rng.integers(60, 3400)  # tape counter start (s)
        # colour cast: tungsten homes are warm, hospitals / offices green-white fluorescent
        warm = spec.get("set") in ("living", "bedroom", "kitchen", "bathroom")
        self.cast = np.array([1.06, 1.0, 0.88] if warm else [0.95, 1.03, 0.97], np.float32)

    # -- events
    def _plan_rolls(self):
        """Vertical-hold losses on the most violent moments (scaled by tape violence)."""
        ev = []
        if self.violence < 0.35:
            return ev
        e = self.energy
        last = -99
        for f in range(2, self.n - 8):
            if e[f] > 0.78 and e[f] >= e[f - 1] and e[f] >= e[f + 1] and f - last > 40:
                if self.rng.random() < self.violence:
                    ev.append((f, int(6 + 10 * self.violence + self.rng.integers(0, 6)), float(self.rng.uniform(0.25, 1.0))))
                    last = f
        return ev

    def tracking(self, f):
        """How badly the tracking is off on frame f (0..1)."""
        n = self.n
        t = 0.08 + 0.04 * math.sin(f * 0.07)
        t += self.violence * 0.55 * float(self.energy[min(f, n - 1)]) ** 1.5
        # loop seam: noisy head and tail so the loop hides itself
        t = max(t, 0.9 * (1 - ease(f / 6.0)), 0.9 * ease((f - (n - 7)) / 6.0))
        g = self.v.get("grab")
        if g and f >= g:
            t = max(t, 0.6 + 0.4 * ease((f - g) / 10.0))
        s = self.v.get("signal_loss")
        if s and f >= s:
            t = max(t, ease((f - s) / 12.0))
        if self.v.get("end_glitch") and f > n - 14:
            t = max(t, ease((f - (n - 14)) / 6.0))
        if self.mode == "insanity":
            t += 0.25 * float(self.rng.random() < 0.12)
        return min(1.0, t)

    # -- OSD
    def clock(self, f):
        """Ticking time-of-day + date for frame f (coma tapes jump days at each cut)."""
        date = self.v.get("date", "MAR 14 1997")
        hh, mm, rest = self.v.get("time", "9:00:00 AM").split(":")
        ss, ap = rest.split()
        secs = int(hh) % 12 * 3600 + int(mm) * 60 + int(ss) + (43200 if ap == "PM" else 0)
        if self.mode == "coma":
            seg = min(3, f * 4 // self.n)
            jumps = [0, 7, 19, 41]
            mon, day, yr = date.split()
            day = int(day) + jumps[seg]
            months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL"]
            mi = months.index(mon)
            dim = [31, 28, 31, 30, 31, 30, 31]
            while day > dim[mi]:
                day -= dim[mi]
                mi += 1
            date = f"{months[mi]} {day:02d} {yr}"
            secs += seg * 1260 + (f - seg * self.n // 4) // self.fps
        else:
            secs += f // self.fps
            # "cuts": [[frame, seconds skipped], ...] - the camera was paused and started again (a night in a time-lapse)
            for (cf, jump) in self.v.get("cuts", []):
                if f >= cf:
                    secs += int(jump)
        secs %= 86400
        h24 = secs // 3600
        ap = "AM" if h24 < 12 else "PM"
        h12 = h24 % 12 or 12
        return date, f"{h12}:{(secs // 60) % 60:02d}:{secs % 60:02d} {ap}"

    def osd(self, img, f):
        d = ImageDraw.Draw(img)
        night = self.mode == "nightshot"
        col = (235, 235, 235)
        # REC + blinking dot (top-left)
        if (f // 15) % 2 == 0:
            d.ellipse([22, 22, 34, 34], fill=(230, 30, 30))
        osd_text(d, 40, 21, "REC", 2, col)
        # tape speed + battery (top-right)
        osd_text(d, W - 116, 21, "SP", 2, col)
        bx, by = W - 76, 21
        d.rectangle([bx + 1, by + 1, bx + 41, by + 15], fill=(0, 0, 0))
        d.rectangle([bx, by, bx + 40, by + 14], outline=col, width=2)
        d.rectangle([bx + 40, by + 4, bx + 44, by + 10], fill=col)
        bars = 3 if self.violence < 0.5 else (1 if (f // 20) % 2 else 2)
        for k in range(bars):
            d.rectangle([bx + 4 + k * 12, by + 4, bx + 13 + k * 12, by + 10], fill=col)
        if night:
            osd_text(d, 22, 44, "NIGHTSHOT", 2, (220, 255, 220))
        # date + time (bottom-left) - burned in, as camcorders did. "clock": false leaves them off: the event tapes
        # (ev_*) happen on the campaign's own date, so TapeMonitor draws the clock over the picture in the game
        if self.v.get("clock", True):
            date, tm = self.clock(f)
            osd_text(d, 24, H - 64, date, 2, col)
            osd_text(d, 24, H - 42, tm, 2, col)
        # tape counter (bottom-right)
        tc = self.base_tc + f // self.fps
        osd_text(d, W - 24 - text_w(f"{tc // 3600}:{(tc // 60) % 60:02d}:{tc % 60:02d}"), H - 42,
                 f"{tc // 3600}:{(tc // 60) % 60:02d}:{tc % 60:02d}", 2, col)

    # -- the analogue chain
    def process(self, f, src):
        rng = self.rng
        n = self.n
        a = np.asarray(src.convert("RGB").resize((W, H), Image.BILINEAR), np.float32) / 255.0

        # mode-specific picture changes before the signal chain
        if self.mode == "nausea":
            yy = np.arange(H, dtype=np.float32)
            wob = 3.5 * np.sin(yy / 40.0 + f * 0.09) * (0.6 + 0.4 * math.sin(f * 0.05))
            a = shift_rows(a, wob)
        if self.mode == "heat":
            yy = np.arange(H, dtype=np.float32)
            a = shift_rows(a, 1.6 * np.sin(yy / 7.0 - f * 0.6) + 0.8 * np.sin(yy / 3.1 + f * 0.9))
        if self.mode == "insanity" and f > 6:
            # digital zoom crash-ins
            z = 1.0 + 0.35 * float(rng.random() < 0.08) + 0.12 * math.sin(f * 0.21) ** 8
            if z > 1.01:
                cw, ch = int(W / z), int(H / z)
                ox, oy = (W - cw) // 2, int((H - ch) * 0.4)
                a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).crop((ox, oy, ox + cw, oy + ch)).resize(
                    (W, H), Image.NEAREST), np.float32) / 255.0
        if self.mode == "nightshot":
            y = a @ np.array([0.3, 0.59, 0.11], np.float32)
            y = np.clip((y - 0.02) * 1.6, 0, 1) ** 0.8
            y = y + vblur(hblur(y, 6), 6) * 0.45 * (y > 0.6)
            a = np.stack([y * 0.32, y * 1.0, y * 0.42], -1)
        else:
            a = a * self.cast
            lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
            a = lum[..., None] + (a - lum[..., None]) * 0.95          # camcorder CCD colour
            a = 0.5 + (a - 0.5) * 1.12                                 # a touch more contrast than the render
            a = 0.022 + np.clip(a, 0, 1.6) * 0.96                      # lifted (never true) blacks
            a = np.where(a > 0.84, 0.84 + (a - 0.84) * 0.4, a)        # soft highlight knee

        # auto-exposure (AGC) pumping
        mean = float(a.mean())
        if self.mode == "flash" and rng.random() < 0.07 + 0.25 * float(self.energy[min(f, n - 1)]):
            a = np.clip(a * 2.6 + 0.25, 0, 1.6)
            mean = 0.9
        target = 0.36 if self.mode != "nightshot" else 0.3
        if self.agc is None:
            self.agc = mean
        self.agc += (mean - self.agc) * 0.12
        gain = np.clip(target / max(1e-3, self.agc), 0.75, 1.5)
        a = a * (0.65 + 0.35 * gain)

        # burned-in OSD
        img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
        self.osd(img, f)
        a = np.asarray(img, np.float32) / 255.0

        trk = self.tracking(f)

        # ---- YIQ signal chain
        yiq = rgb2yiq(a)
        Y, I, Q = yiq[..., 0], yiq[..., 1], yiq[..., 2]
        Yb = hblur(Y, 1)
        Y = Yb + 0.55 * (Yb - hblur(Yb, 3))                        # edge-enhancement ringing
        Y = np.roll(Y, 1, axis=1) * 0.25 + Y * 0.75
        I = hblur(I, 5)
        Q = hblur(Q, 6)
        I = np.repeat(I[::2], 2, 0)[:H]                              # half vertical chroma resolution
        Q = np.repeat(Q[::2], 2, 0)[:H]
        I = np.roll(I, 4, 1)                                         # chroma delay (colour sits right of edges)
        Q = np.roll(Q, 5, 1)
        cn = smooth1d(rng, H, 3, 0.018)[:, None] + hblur(rng.standard_normal((H, W)).astype(np.float32), 8) * 0.03
        I = I * 0.9 + cn
        Q = Q * 0.9 + np.roll(cn, 7, 0) * 0.8
        # luma noise + snow streaks
        Y = Y + rng.standard_normal((H, W)).astype(np.float32) * (0.022 + 0.03 * trk)
        Y = Y + hblur(rng.standard_normal((H, W)).astype(np.float32), 3) * (0.02 + 0.05 * trk)
        yiq = np.stack([Y, I, Q], -1)

        # ---- timebase errors: per-line jitter + tracking band + head switching
        off = smooth1d(rng, H, 2, 0.45) + smooth1d(rng, H, 40, 0.8)
        band_y = (f * (3.3 + 4 * trk) + 97) % (H + 80) - 40
        bh = 10 + 40 * trk
        yy = np.arange(H, dtype=np.float32)
        inband = np.exp(-((yy - band_y) / bh) ** 2)
        off += inband * (rng.standard_normal(H).astype(np.float32) * 9 * trk + 14 * trk)
        if trk > 0.45:  # whole-frame skew when tracking is very bad
            off += (yy / H) ** 2 * 18 * (trk - 0.45) * rng.uniform(-1, 1)
        hs = int(5 + 3 * trk)
        off[-hs:] += np.linspace(8, 22, hs) * (1 if f % 2 else 0.8)
        yiq = shift_rows(yiq, off)
        # noise inside the tracking band (white specks / dashes)
        band_rows = np.where(inband * trk > 0.25)[0]
        Yc = yiq[..., 0]
        for r in band_rows:
            k = int(rng.integers(2, 14))
            xs = rng.integers(0, W - 60, k)
            ls = rng.integers(6, 60, k)
            for x0, ln in zip(xs, ls):
                Yc[r, x0:x0 + ln] = np.clip(Yc[r, x0:x0 + ln] + rng.uniform(0.3, 0.9), 0, 1.2)
        # random dropouts anywhere
        for _ in range(int(rng.poisson(1.2 + 6 * trk))):
            r, x0, ln = int(rng.integers(0, H)), int(rng.integers(0, W - 40)), int(rng.integers(4, 40))
            Yc[r, x0:x0 + ln] = rng.choice([0.05, 1.0])
        Yc[-hs:] = Yc[-hs:] * 0.7 + rng.random((hs, W)).astype(np.float32) * 0.35
        yiq[..., 0] = Yc

        # ---- temporal smear (VHS ghosting) - heavier on violent frames
        e = float(self.energy[min(f, n - 1)])
        if self.prev is not None:
            k = 0.12 + 0.3 * self.violence * e
            yiq = yiq * (1 - k) + self.prev * k
        self.prev = yiq.copy()
        if self.violence * e > 0.35:
            sm = hblur(yiq[..., 0], int(2 + 6 * self.violence * e))
            yiq[..., 0] = yiq[..., 0] * 0.6 + np.roll(sm, int(3 + 5 * e), 1) * 0.4

        rgb = yiq2rgb(yiq)

        # ---- V-hold roll on violent events
        for (rf, dur, amp) in self.roll_events:
            if rf <= f < rf + dur:
                u = (f - rf) / dur
                dy = int(math.sin(u * math.pi) * H * 0.55 * amp + u * H * 0.25 * amp)
                rgb = np.roll(rgb, -dy, 0)
                seam = (H - dy) % H
                vbi = slice(max(0, seam - 6), min(H, seam + 8))
                rgb[vbi] = 0.02
                if seam + 2 < H:
                    rgb[seam + 2, ::24] = 0.9
        g = self.v.get("grab")
        if g and f >= g:
            u = (f - g) / max(1, n - g)
            dy = int((u * 1.6 % 1.0) * H)
            rgb = np.roll(rgb, -dy, 0) * (1 - 0.7 * ease(u * 1.5)) + rng.random((H, W, 1)).astype(np.float32) * 0.5 * ease(u * 2)
        s = self.v.get("signal_loss")
        if s and f >= s:
            u = ease((f - s) / max(1, (n - s) * 0.6))
            snow = rng.random((H, W, 1)).astype(np.float32)
            snow = hblur(snow, 1)
            rgb = rgb * (1 - u) + snow * u * 0.85
            if f >= s + (n - s) * 0.7:
                blue = np.zeros_like(rgb)
                blue[...] = (0.06, 0.12, 0.72)
                img = Image.fromarray((blue * 255).astype(np.uint8))
                dd = ImageDraw.Draw(img)
                osd_text(dd, 34, 30, "PLAY >", 3, (235, 235, 235), None)
                rgb = np.asarray(img, np.float32) / 255.0 + rng.standard_normal((H, W, 1)).astype(np.float32) * 0.02
        if self.v.get("end_glitch") and f > n - 9:
            rgb = np.roll(rgb, int(rng.integers(-60, 60)), 1)
            rgb = rgb * 0.4 + rng.random((H, W, 1)).astype(np.float32) * 0.6
        for (cf, _jump) in self.v.get("cuts", []):
            # pause / record: the picture rolls in through a few frames of noise
            ph = f - cf
            if 0 <= ph < 4:
                rgb = np.roll(rgb, int(H * (ph + 1) * 0.21), 0) * 0.45 + rng.random((H, W, 1)).astype(np.float32) * 0.45
        if self.mode == "coma":
            # cuts between time-lapse segments: a few frames of rolling noise
            seg_len = n // 4
            ph = f % seg_len
            if 0 < f and ph < 4:
                rgb = np.roll(rgb, int(H * (ph + 1) * 0.21), 0) * 0.45 + rng.random((H, W, 1)).astype(np.float32) * 0.45
        if self.mode == "insanity" and rng.random() < 0.04:
            rgb = 1.0 - rgb * 0.9

        # ---- optics: vignette + a soft focus breath
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        vig = 1.0 - 0.28 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4
        rgb = rgb * vig[..., None]
        if self.mode != "insanity" and (f // 37) % 5 == 3:
            rgb = rgb * 0.7 + hblur(vblur(rgb, 1), 1) * 0.3

        return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))


def build(tid, spec, frames_only=False):
    fdir = os.path.join(SRC, "frames", tid)
    meta = json.load(open(os.path.join(fdir, "meta.json"), encoding="utf-8"))
    out = os.path.join(SRC, "vhs", tid)
    os.makedirs(out, exist_ok=True)
    tape = Tape(tid, spec, meta)
    insanity_hold = 0
    last_src = None
    track = []
    for f in range(meta["frames"]):
        p = os.path.join(fdir, f"{f + 1:04d}.png")
        src = Image.open(p)
        if tape.mode == "insanity":
            # stutter: hold or skip back a few frames now and then
            if insanity_hold > 0 and last_src is not None:
                src = last_src
                insanity_hold -= 1
            elif tape.rng.random() < 0.06:
                insanity_hold = int(tape.rng.integers(2, 6))
            last_src = src
        im = tape.process(f, src)
        track.append(round(tape.tracking(f), 3))
        im.save(os.path.join(out, f"{f + 1:04d}.png"))
    rolls = [[int(a), int(b), float(c)] for (a, b, c) in tape.roll_events]
    json.dump({"tracking": track, "rolls": rolls, "fps": meta.get("fps", 30), "frames": meta["frames"]},
              open(os.path.join(out, "track.json"), "w"))
    os.makedirs(OUT_ASSETS, exist_ok=True)
    poster_f = int(meta["frames"] * 0.45)
    os.makedirs(os.path.join(SRC, "posters"), exist_ok=True)
    Image.open(os.path.join(out, f"{poster_f:04d}.png")).save(os.path.join(SRC, "posters", f"{tid}.png"))
    if not frames_only:
        encode(tid)


def encode(tid):
    out = os.path.join(SRC, "vhs", tid)
    fps = json.load(open(os.path.join(out, "track.json"), encoding="utf-8")).get("fps", 30)
    ogv = os.path.join(OUT_ASSETS, f"{tid}.ogv")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(out, "%04d.png")]
    wav = os.path.join(SRC, "audio", f"{tid}.wav")
    if os.path.exists(wav):
        cmd += ["-i", wav, "-c:a", "libvorbis", "-q:a", "2", "-ac", "1", "-shortest"]
    cmd += ["-c:v", "libtheora", "-q:v", "5", "-pix_fmt", "yuv420p", ogv]
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)
    print(f"{tid}: {os.path.getsize(ogv) // 1024} KB{' +audio' if os.path.exists(wav) else ''}", flush=True)


def sheet(ids, path):
    rows = []
    for tid in ids:
        out = os.path.join(SRC, "vhs", tid)
        fs = sorted(x for x in os.listdir(out) if x.endswith(".png"))
        picks = [fs[int(i * (len(fs) - 1) / 5)] for i in range(6)]
        r = Image.new("RGB", (240 * 6, 180))
        for i, p in enumerate(picks):
            r.paste(Image.open(os.path.join(out, p)).resize((240, 180)), (240 * i, 0))
        rows.append(r)
    s = Image.new("RGB", (240 * 6, 180 * len(rows)))
    for i, r in enumerate(rows):
        s.paste(r, (0, 180 * i))
    s.save(path)


def write_index(spec):
    """assets/tapes/index.json: tape number + label date per tape (read by src/ui/TapeMonitor.gd); shared tapes list
    the trait ids they stand for ("for") and a place label."""
    idx = {}
    for i, (tid, t) in enumerate(spec["tapes"].items()):
        if not os.path.exists(os.path.join(OUT_ASSETS, f"{tid}.ogv")):
            continue
        mon, day, yr = t.get("vhs", {}).get("date", "JAN 01 1997").split()
        idx[tid] = {"no": i + 1, "date": f"{mon} {int(day)} '{yr[2:]}",
                    "music": t.get("music", "lullaby" if i < 15 else "dread")}
        if t.get("for"):
            # a Transmission / Abilities tape: shown for every trait it lists, labelled with its place
            idx[tid]["for"] = t["for"]
            idx[tid]["label"] = t.get("label", tid.upper())
        elif t.get("label"):
            # an event tape (ev_*): no trait list, just its label
            idx[tid]["label"] = t["label"]
        if t.get("vhs", {}).get("clock", True) is False:
            # no burned-in clock: the game draws the campaign date and this start time, ticking (TapeMonitor)
            idx[tid]["clock"] = t["vhs"].get("time", "9:00:00 AM")
            if t["vhs"].get("cuts"):
                idx[tid]["cuts"] = t["vhs"]["cuts"]
    os.makedirs(OUT_ASSETS, exist_ok=True)
    json.dump(idx, open(os.path.join(OUT_ASSETS, "index.json"), "w", encoding="utf-8"), indent=1)


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    which = sys.argv[2]
    ids = list(spec["tapes"].keys()) if which == "all" else which.split(",")
    ids = [i for i in ids if os.path.exists(os.path.join(SRC, "frames", i, "0001.png"))]
    for tid in ids:
        if "--encode-only" in sys.argv:
            encode(tid)
        else:
            build(tid, spec["tapes"][tid], "--frames-only" in sys.argv)
    if "--sheet" in sys.argv:
        sheet(ids, os.path.join(SRC, "vhs_sheet.png"))
    write_index(spec)


if __name__ == "__main__":
    main()
