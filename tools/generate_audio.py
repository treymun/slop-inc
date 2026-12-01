#!/usr/bin/env python3
"""
Original procedural/DSP soundtrack & bio-telemetry SFX generator for Clade Zero.
Generates seamless looping dark-field music tracks (mastered to OGG Vorbis via ffmpeg)
and crisp bio-lab interface/gameplay sound effects (WAV).
"""

import math
import os
import subprocess
import wave
import numpy as np

SR = 44100


def write_wav(path: str, samples: np.ndarray) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    peak = float(np.max(np.abs(samples)))
    if peak > 0.96:
        samples = samples * (0.96 / peak)
    pcm = np.clip(samples * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2 if pcm.ndim == 2 else 1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def wav_to_ogg(wav_path: str, ogg_path: str) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-i", wav_path, "-c:a", "libvorbis", "-q:a", "5", ogg_path],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    os.remove(wav_path)


def env_ad(n: int, attack_s: float, decay_curve: float = 2.0) -> np.ndarray:
    t = np.linspace(0.0, 1.0, n, dtype=np.float32)
    a_n = max(1, int(attack_s * SR))
    e = np.ones(n, dtype=np.float32)
    if a_n < n:
        e[:a_n] = np.linspace(0.0, 1.0, a_n, dtype=np.float32)
        dec = np.linspace(1.0, 0.0, n - a_n, dtype=np.float32) ** decay_curve
        e[a_n:] = dec
    return e


def make_sfx():
    os.makedirs("assets/audio/sfx", exist_ok=True)

    # 1. ui_click: crisp clinical glass tick
    n = int(0.075 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    sig = (np.sin(2 * np.pi * 1480 * t) * 0.45 + np.sin(2 * np.pi * 2960 * t) * 0.25) * env_ad(n, 0.002, 4.5)
    write_wav("assets/audio/sfx/ui_click.wav", sig * 0.55)

    # 2. ui_open: sleek rising bio-scanner sweep
    n = int(0.18 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    freq = np.linspace(420.0, 960.0, n)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sig = (np.sin(phase) * 0.5 + np.sin(phase * 1.5) * 0.2) * env_ad(n, 0.015, 2.2)
    write_wav("assets/audio/sfx/ui_open.wav", sig * 0.50)

    # 3. ui_close: soft descending latch
    n = int(0.16 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    freq = np.linspace(780.0, 340.0, n)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sig = np.sin(phase) * env_ad(n, 0.01, 2.5)
    write_wav("assets/audio/sfx/ui_close.wav", sig * 0.48)

    # 4. collect_mp: juicy liquid pop + crystalline fifth chime
    n = int(0.32 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    pop_f = 340.0 + 780.0 * np.exp(-t * 28.0)
    pop_p = 2 * np.pi * np.cumsum(pop_f) / SR
    pop = np.sin(pop_p) * np.exp(-t * 24.0) * 0.65
    chime = (np.sin(2 * np.pi * 880 * t) * 0.45 + np.sin(2 * np.pi * 1318.5 * t) * 0.35 + np.sin(2 * np.pi * 1760 * t) * 0.18) * env_ad(n, 0.018, 2.6)
    write_wav("assets/audio/sfx/collect_mp.wav", (pop + chime * 0.72) * 0.75)

    # 5. evolve_purchase: deep organic resonance triad + luminous shimmer
    n = int(0.62 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    sig = np.zeros(n, dtype=np.float32)
    for f, amp in [(146.83, 0.45), (220.0, 0.35), (293.66, 0.30), (440.0, 0.24), (554.37, 0.22), (880.0, 0.14)]:
        sig += np.sin(2 * np.pi * f * t) * amp
    sig *= env_ad(n, 0.025, 2.0)
    write_wav("assets/audio/sfx/evolve_purchase.wav", sig * 0.70)

    # 6. arrival_ping: directional sonar ping
    n = int(0.35 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    sig = (np.sin(2 * np.pi * 1174.66 * t) * 0.55 + np.sin(2 * np.pi * 2349.32 * t) * 0.2) * env_ad(n, 0.005, 3.2)
    write_wav("assets/audio/sfx/arrival_ping.wav", sig * 0.45)

    # 7. mutation_shift: eerie crystalline genetic drift
    n = int(0.55 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    fm = np.sin(2 * np.pi * (330.0 + 95.0 * np.sin(2 * np.pi * 14.0 * t)) * t)
    hi = np.sin(2 * np.pi * 622.25 * t) * 0.4 + np.sin(2 * np.pi * 932.33 * t) * 0.25
    sig = (fm * 0.45 + hi) * env_ad(n, 0.03, 1.9)
    write_wav("assets/audio/sfx/mutation_shift.wav", sig * 0.62)

    # 8. alert_alarm: restrained scientific two-tone chime
    n = int(0.50 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    half = n // 2
    s1 = np.sin(2 * np.pi * 698.46 * t[:half]) * env_ad(half, 0.008, 2.2)
    s2 = np.sin(2 * np.pi * 523.25 * t[: n - half]) * env_ad(n - half, 0.008, 2.2)
    sig = np.concatenate([s1, s2])
    write_wav("assets/audio/sfx/alert_alarm.wav", sig * 0.58)

    # 9. victory_stinger: dramatic triumphant dark-sci-fi chord swell
    n = int(1.9 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    sig = np.zeros(n, dtype=np.float32)
    for f, a in [(73.42, 0.5), (146.83, 0.4), (220.0, 0.32), (293.66, 0.28), (369.99, 0.24), (440.0, 0.20), (587.33, 0.16)]:
        sig += np.sin(2 * np.pi * f * t + 0.004 * np.sin(2 * np.pi * 2.5 * t)) * a
    sig *= env_ad(n, 0.18, 1.5)
    write_wav("assets/audio/sfx/victory_stinger.wav", sig * 0.72)

    # 10. defeat_stinger: solemn surgical minor resolution
    n = int(1.8 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    sig = np.zeros(n, dtype=np.float32)
    for f, a in [(65.41, 0.5), (130.81, 0.4), (196.0, 0.30), (233.08, 0.26), (311.13, 0.20)]:
        sig += np.sin(2 * np.pi * f * t) * a
    sig *= env_ad(n, 0.12, 1.8)
    write_wav("assets/audio/sfx/defeat_stinger.wav", sig * 0.68)
    print("Generated 10 SFX WAV files.")


def make_loop_track(name: str, duration_s: float, root_hz: float, pulse_bpm: float, notes_ratios: list, intensity: float) -> None:
    """Synthesizes a lush seamless stereo dark-field electronic ambient loop."""
    n = int(duration_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    left = np.zeros(n, dtype=np.float32)
    right = np.zeros(n, dtype=np.float32)

    # Integer-cycle frequencies so loop seam at t=0 / t=duration is 100% phase-seamless!
    def snap_freq(f: float) -> float:
        return round(f * duration_s) / duration_s

    # Deep dark sub-bass + detuned stereo Fifth pad
    f0 = snap_freq(root_hz)
    f1 = snap_freq(root_hz * 1.5)
    f2 = snap_freq(root_hz * 2.0)
    f3 = snap_freq(root_hz * 1.2) # minor third atmospheric shadow
    slow_lfo = 0.72 + 0.28 * np.sin(2 * np.pi * (2.0 / duration_s) * t)
    slow_lfo2 = 0.70 + 0.30 * np.cos(2 * np.pi * (3.0 / duration_s) * t)

    left += np.sin(2 * np.pi * f0 * t) * 0.30 * slow_lfo
    right += np.sin(2 * np.pi * f0 * t) * 0.30 * slow_lfo
    left += np.sin(2 * np.pi * f1 * t) * 0.16 * slow_lfo2
    right += np.sin(2 * np.pi * snap_freq(f1 * 1.003) * t) * 0.16 * slow_lfo2
    left += np.sin(2 * np.pi * f2 * t) * 0.11 * slow_lfo
    right += np.sin(2 * np.pi * f3 * t) * 0.10 * slow_lfo2

    # Soft biological sub-heartbeat / telemetry pulse
    beat_s = 60.0 / pulse_bpm
    num_beats = int(duration_s / beat_s)
    for b in range(num_beats):
        start = int(b * beat_s * SR)
        plen = min(int(0.32 * SR), n - start)
        if plen <= 0:
            continue
        pt = np.arange(plen, dtype=np.float32) / SR
        p_sig = np.sin(2 * np.pi * (root_hz * (1.0 + 0.6 * np.exp(-pt * 18.0))) * pt) * np.exp(-pt * 9.0) * (0.24 * intensity)
        left[start:start + plen] += p_sig
        right[start:start + plen] += p_sig

        # Subtle crystalline arpeggio/radar overtone on selected beats
        if b % 2 == 0:
            ratio = notes_ratios[(b // 2) % len(notes_ratios)]
            nf = root_hz * 4.0 * ratio
            nlen = min(int(1.2 * SR), n - start)
            nt = np.arange(nlen, dtype=np.float32) / SR
            ping = (np.sin(2 * np.pi * nf * nt) * 0.55 + np.sin(2 * np.pi * nf * 2.0 * nt) * 0.18) * np.exp(-nt * 3.4) * (0.14 * intensity)
            pan = 0.35 if (b % 4 == 0) else 0.65
            left[start:start + nlen] += ping * (1.0 - pan)
            right[start:start + nlen] += ping * pan

    stereo = np.stack([left, right], axis=-1)
    # Gentle edge crossfade guarantee
    fade = int(0.05 * SR)
    ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)[:, None]
    stereo[:fade] *= ramp
    stereo[-fade:] *= ramp[::-1]

    wav_p = f"assets/audio/music/{name}.wav"
    ogg_p = f"assets/audio/music/{name}.ogg"
    write_wav(wav_p, stereo * 0.72)
    wav_to_ogg(wav_p, ogg_p)
    print(f"Mastered {ogg_p} ({duration_s:.0f}s stereo OGG)")


def main():
    make_sfx()
    # 3 distinct atmospheric music loops
    make_loop_track("menu_ambient", 24.0, 55.0, 60.0, [1.0, 1.2, 1.5, 1.8, 1.5, 1.2], 0.72)
    make_loop_track("gameplay_tension", 24.0, 61.74, 75.0, [1.0, 1.189, 1.498, 1.335, 1.587, 1.189], 0.88)
    make_loop_track("endgame_crisis", 20.0, 65.41, 105.0, [1.0, 1.059, 1.498, 1.587, 1.335, 1.059], 1.15)
    print("ALL AUDIO ASSETS COMPLETE!")


if __name__ == "__main__":
    main()
