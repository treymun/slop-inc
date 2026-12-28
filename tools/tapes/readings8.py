"""Dead Letters. Edit decisions for an optional reading at the archive desk.

Pass the private production sound directory as --takes. Only the encoded
performances are needed at runtime. All timings below are seconds in the
isolated originals. Keep breaths at the joins and leave room at the desk.
"""
import argparse
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from field8 import ROOT, SR, Stage, band, edge, gain, scale, speed


def read(takes, name):
    folder = "vale_" + name
    with wave.open(str(takes / folder / (folder + ".wav")), "rb") as f:
        assert f.getframerate() == SR and f.getsampwidth() == 2
        raw = np.frombuffer(f.readframes(f.getnframes()), "<i2")
        return raw.reshape(-1, f.getnchannels()).mean(1) / 32768.


def cut(voice, start, end, rate=1., clarity=0.):
    take = voice[round(start*SR):round(end*SR)]
    take = edge(speed(take, rate), .027, .049)
    take = band(take, 89, 13900)
    if clarity:
        take += clarity * band(take, 1400, 5500)
    return take


def level(voice, points):
    t = np.arange(len(voice)) / SR
    db = np.interp(t, *np.asarray(points).T)
    return voice * gain(db)


def shaped(track, factor=.32):
    # Use the louder sections of the reading as a reference. Leave quiet
    # breaths alone. A soft knee only catches plosives and close sibilants.
    block = int(SR * .05)
    blocks = track[:len(track)//block*block].reshape(-1, block)
    rms = np.sqrt(np.mean(blocks*blocks, axis=1))
    v = track / max(.00001, np.quantile(rms, .87))
    return np.tanh(v*factor) / factor


def lay(m, at, reader, pan, db=0., send=.20):
    v = shaped(reader)
    # Ease across room-tone changes on the off-mic passages.
    w = 480
    x = np.pad(v, (0, (-len(v)) % w)).reshape(-1, w)
    floor = np.sqrt(np.mean(x*x,axis=1))
    activity = np.pad(floor, 5)
    near = np.max(np.lib.stride_tricks.sliding_window_view(activity,11),axis=1)
    amount = np.clip(near*8. + .36, .46, 1.)
    v *= np.interp(np.arange(len(v)), np.arange(len(near))*w, amount)
    m.add(1 + at*30., v, -4. + db, pan, send)


def perform(takes, name, length):
    m = Stage(dict(id=name, source="Vale", rate=30, indices=range(round(length*30))))
    voice = lambda n: read(takes, n)
    if name == "pipes":
        x = level(voice(name), [(0,0),(9,0),(11,1),(16,1),(17,4.3),(20.5,4.3),(21.7,1.4)])
        lay(m, 0, cut(x,0,24.5), -.06)
    elif name == "cup":
        x = level(voice("cup2"), [(0,-3.7),(1.45,-3.7),(1.88,0),(19,0),(23,.8)])
        y = np.r_[cut(x,0,11.87),cut(x,13.02,24.8)]
        lay(m, 0, y, .055)
    elif name == "latch":
        x = voice(name)
        first = cut(x,0,12.19)
        last = level(x,[(12,9.9),(15.25,9.9),(15.88,3.3),(18.1,5.1),(22,6.7),(24.5,7.4)])
        join = cut(last,12.19,25.3,1.,.26)
        lay(m, 0, np.r_[first,join], -.05)
    elif name == "turn":
        x = level(voice("turn2"),[(0,0),(5,0),(9,1),(12.7,3.1),(14.9,3.1),(15.36,0),
                                  (17.1,0),(17.57,3.9),(21,1.3),(21.64,3.7)])
        lay(m, 0, np.r_[cut(x,0,10.31),cut(x,11.99,24.49)], .07)
    elif name == "wire":
        x = level(voice(name), [(0,1.5),(7.5,1.5),(8,-1.),(16.15,-1.),(16.84,0.5),(23,2.3)])
        lay(m, 0, cut(x,0,23.9), .065)
    elif name == "bell":
        x = level(voice(name), [(0,0),(5,0),(8,1.1),(11.55,.2),(19,.55),(20.3,2.4),(21.6,2.4),(22,0)])
        lay(m, 0, cut(x,0,24.4), -.045)
    else:
        # Dictated in two hands. Keep Kit's original salutation and use
        # the second pass for the unguarded last line and little hum.
        a, b = voice("face_kit"), voice("face_kit2")
        lay(m, .04, cut(a,0,1.87,1.048), -.15, -1.3)
        lay(m, 1.69, cut(b,1.78,7.23,.994), -.15)
        lay(m, 6.85, cut(voice("face_edie"),7.90,19.5), .15, .10)
        lay(m, 18.21, cut(b,7.26,13.5,.982), -.12, -.35)
    return m


LENGTH = dict(pipes=24.8, cup=24.1, latch=25.6, turn=23.3, wire=24.2, bell=24.9, face=24.7)

def dress(m):
    # Through one wall, two dates. The pipes and the door are a little to
    # the right from Kit's desk, to the left from Edie's. The last letter
    # opens the wall. No projection noise or automatic playback.
    early = m.tid in ("cup", "turn", "wire")
    wall = -.42 if early else .45
    t = m.clock
    low = m.noise(m.duration, 92, 240)
    air = m.noise(m.duration, 310, 4700)
    murmur = .53 + .14*np.sin(1.67*t) + .08*np.sin(.56*t)
    m.add(1, low*murmur, -34., -wall*.46, .02)
    m.add(1, air*(.38+.35*murmur), -41., wall*.38, .01)
    offset = {"pipes":.03, "cup":.04, "latch":.13, "turn":.21, "wire":.22, "bell":.17, "face":.085}[m.tid]
    m.fx("envelope",1.,-24.5,-wall,1.15+offset,1.75+offset,1.11-offset,0,.17,168,6300)
    def f(s):
        return 1 + s*30
    if m.tid == "pipes":
        for s, db, h in ((4.96,-25,363),(5.13,-27,357),(20.88,-26,360)):
            m.modal(f(s),h,.38,db,wall,.56,(1.,1.49,2.75,4.14),.52)
            m.fx("spigot",f(s),db-3,wall,.72,1.28,.74,.198,.6,109,3690)
        m.fx("envelope",f(8.78),-29.,-.21,1.72,2.34,.75,.18)
    elif m.tid == "cup":
        m.fx("writing",f(4.98),-30.,.31,1.8,2.9,1.,.378,.46,188,5300)
        m.modal(f(11.74),362,.48,-27.,wall,.52,(1.,1.49,2.75,4.14),.56)
        m.fx("enamel",f(18.96),-22.,wall,0,.51,.73,.09,.32,101,5500)
        m.modal(f(18.97),875,.54,-31.,wall,.45,(1.,1.68,2.76),.37)
    elif m.tid == "latch":
        m.fx("hinge",f(12.34),-23.,wall,.01,1.32,.78,.7,.35,98,4100)
        m.fx("envelope",f(15.5),-27.,wall,2.53,3.19,1.04,.444,.22,153,5800)
        m.fx("lock",f(24.79),-24.,wall,0.,.75,.84,.286,.52,123,2900)
    elif m.tid == "turn":
        for s, amp, p in ((10.10,-30.,-.51),(10.37,-30.,-.24),(10.48,-34.,.35)):
            m.fx("soles",f(s),amp,p,.75,1.39,.69+.04*p,.30,.77,78,1403)
            m.modal(f(s),138,.37,amp-1.,p,.61,(1.,2.7,4.13),.89)
        m.fx("writing",f(18.72),-27.,.30,1.71,3.2,.9,.47,.29,212,5300)
    elif m.tid == "wire":
        # A fading signal under the intake of breath. No obscured names.
        tuning = np.interp(t,[0,6.7,7.7,8.6,10.8,15.58,16.58,17.5,23],[0,0,1,.25,.08,.12,.8,0,0])
        m.add(1,m.noise(m.duration,850,4880)*tuning,-32.,wall,.14)
        m.add(1,np.sin(2*np.pi*(485*t + .23*t**3))*tuning**5,-48.,wall,.11)
        m.fx("envelope",f(11.92),-27.,wall,1.25,2.29,.89,.2,.35,95,4100)
    elif m.tid == "bell":
        m.fx("envelope",f(11.48),-28.,.35,2.58,3.54,.84,.394,.42)
        # Let a single bell answer, not the signal to stay inside.
        m.modal(f(16.53),917,1.28,-36.,.52,.25,(1.,1.54,2.15,3.47),1.04)
        m.fx("keychain",f(24.),-32.,.5,2.38,3.21,.85,.202,.67,210,3600)
    elif m.tid == "face":
        m.fx("keychain",f(6.84),-25.,-.11,.40,1.49,1.,.389,.32,134,4320)
        m.fx("hinge",f(13.93),-28.,.32,.06,1.15,1.,.65,.59,153,4540)
        # Air, a brief warmth of sun through the open door.
        lane = np.interp(t,[0,13.65,15.56,18.92,20.15,23.6,24.58],[0,0,1,.75,.58,.62,0])
        m.add(1,m.noise(m.duration,102,1858)*lane,-27.,-.46,.27)
        m.add(1,m.noise(m.duration,221,3527)*lane,-34.,.37,.31)
    m.space(.48 if early else .37, .015 if early else .011, .42, 3790)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--takes", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=ROOT / "assets/letters")
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("letters", nargs="*")
    args = ap.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    for name in args.letters or LENGTH:
        m = perform(args.takes, name, LENGTH[name])
        if not args.dry:
            dress(m)
        with tempfile.TemporaryDirectory() as folder:
            mix = Path(folder) / "desk.wav"
            m.finish(mix, -21., -3.)
            dest = args.out / (name + ".ogg")
            subprocess.run([args.ffmpeg,"-loglevel","error","-y","-i",str(mix),
                            "-c:a","libvorbis","-q:a","6","-ar","48000",str(dest)],check=True)


if __name__ == "__main__":
    main()
