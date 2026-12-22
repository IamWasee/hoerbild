"""Synthesises a royalty-free demo track (docs/demo/hoerbild_demo.wav).

Used for the README screenshots, so no third-party music appears in the repo.
96 BPM, D minor, form: intro – verse – chorus – verse – break – chorus – outro.
"""
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 22050
BPM = 96
BEAT = 60 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(7)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def env(n, a=0.01, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e


def tone(f, dur, kind="saw", a=0.01, r=0.3, harm=8):
    n = int(dur * SR)
    t = np.arange(n) / SR
    if kind == "sine":
        y = np.sin(2 * np.pi * f * t)
    else:
        y = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, harm + 1))
    return y * env(n, a, r)


def kick(dur=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def snare(dur=0.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (rng.standard_normal(n) * 0.6 + np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 18)


def hat(dur=0.06):
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    noise = np.diff(noise, prepend=0)  # crude high-pass
    return noise * np.exp(-np.arange(n) / SR * 60)


# D minor progression: Dm – Bb – F – C (one bar each)
CHORDS = [(50, 53, 57), (46, 50, 53), (53, 57, 60), (48, 52, 55)]
BASS = [38, 34, 41, 36]
HOOK = [69, 72, 74, 72, 69, 67, 65, 67]  # eighth-note-ish melody, 2 bars


def add(buf, sig, start, gain):
    i = int(start * SR)
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += gain * sig[: j - i]


def section(buf, t0, bars, drums=0.0, bass=0.0, pads=0.0, hook=0.0, hats=0.0):
    for b in range(bars):
        tb = t0 + b * BAR
        c = CHORDS[b % 4]
        if pads:
            for n in c:
                add(buf, tone(midi(n), BAR, "saw", a=0.3, r=2.5, harm=5), tb, pads)
        if bass:
            for k in (0, 1.5, 2, 3):
                add(buf, tone(midi(BASS[b % 4]), BEAT * 0.9, "saw", 0.005, 0.25, 4),
                    tb + k * BEAT, bass)
        if drums:
            for k in (0, 2.5):
                add(buf, kick(), tb + k * BEAT, drums)
            for k in (1, 3):
                add(buf, snare(), tb + k * BEAT, drums * 0.5)
        if hats:
            for k in range(8):
                add(buf, hat(), tb + k * BEAT / 2, hats)
        if hook:
            for k in range(4):
                n = HOOK[(b % 2) * 4 + k]
                add(buf, tone(midi(n), BEAT * 0.95, "saw", 0.01, 0.4, 6),
                    tb + k * BEAT, hook)
    return t0 + bars * BAR


def main():
    plan = [  # bars, drums, bass, pads, hook, hats
        (4, 0.0, 0.0, 0.10, 0.00, 0.00),   # intro
        (8, 0.7, 0.25, 0.06, 0.00, 0.08),  # verse
        (8, 0.9, 0.35, 0.10, 0.12, 0.15),  # chorus
        (8, 0.7, 0.25, 0.06, 0.00, 0.08),  # verse
        (4, 0.0, 0.15, 0.12, 0.00, 0.00),  # break
        (8, 1.0, 0.35, 0.10, 0.14, 0.18),  # chorus
        (4, 0.0, 0.0, 0.08, 0.05, 0.00),   # outro
    ]
    total = sum(p[0] for p in plan) * BAR + 3
    buf = np.zeros(int(total * SR))
    t = 0.0
    for bars, d, b, p, h, hh in plan:
        t = section(buf, t, bars, d, b, p, h, hh)
    buf = np.tanh(buf * 1.5)
    buf /= np.max(np.abs(buf)) * 1.05
    out = Path(__file__).with_name("demo") / "hoerbild_demo.wav"
    out.parent.mkdir(exist_ok=True)
    sf.write(out, buf.astype(np.float32), SR)
    print(out, f"{len(buf) / SR:.1f} s")


if __name__ == "__main__":
    main()
