"""Synthesised sound effects (made from scratch here, so no licence worries).

record_scratch, camera_shutter, typewriter, light_switch, buzzer, riser, whoosh, pop, ding, boom
"""
import numpy as np
import soundfile as sf

from . import config

SR = 48000
rng = np.random.default_rng(7)


def _env(n, a=0.005, r=0.1):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e


def _noise(n):
    return rng.uniform(-1, 1, n)


def _bp(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def _norm(x, peak=0.9):
    return x / (np.abs(x).max() or 1) * peak


def record_scratch():
    n = int(0.55 * SR); t = np.arange(n) / SR
    rate = 1 + 0.9 * np.sin(2 * np.pi * 3.2 * t)
    ph = np.cumsum(rate) / SR
    tone = np.sin(2 * np.pi * 420 * ph) * 0.4 + _bp(_noise(n), 800, 5000) * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * t))
    return _norm(tone * np.minimum(1, t / 0.01) * np.clip((0.55 - t) / 0.1, 0, 1))


def camera_shutter():
    def click(d=0.03, lo=1500, hi=9000):
        n = int(d * SR); return _bp(_noise(n), lo, hi) * _env(n, 0.0005, 0.008)
    out = np.zeros(int(0.25 * SR))
    c1, c2 = click(), click(0.04, 900, 7000)
    out[:len(c1)] += c1
    o = int(0.09 * SR); out[o:o + len(c2)] += c2 * 0.8
    return _norm(out)


def typewriter(keys=10, gap=0.11):
    out = np.zeros(int((keys * gap + 0.4) * SR))
    for k in range(keys):
        n = int(0.025 * SR)
        c = _bp(_noise(n), 2000, 8000) * _env(n, 0.0003, 0.005)
        o = int((k * gap + rng.uniform(-0.015, 0.015)) * SR)
        out[max(0, o):max(0, o) + n] += c * rng.uniform(0.7, 1)
    n = int(0.35 * SR); t = np.arange(n) / SR   # carriage-return bell
    bell = np.sin(2 * np.pi * 2200 * t) * np.exp(-t / 0.12) * 0.5
    o = int(keys * gap * SR); out[o:o + n] += bell
    return _norm(out)


def light_switch():
    n = int(0.08 * SR)
    c = _bp(_noise(n), 1000, 6000) * _env(n, 0.0003, 0.006) + np.sin(2 * np.pi * 180 * np.arange(n) / SR) * _env(n, 0.001, 0.01) * 0.6
    return _norm(c)


def buzzer():
    n = int(0.7 * SR); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 150 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 151.5 * t)) * 0.5
    return _norm(_bp(s, 80, 3000) * np.minimum(1, t / 0.01) * np.clip((0.7 - t) / 0.05, 0, 1), 0.7)


def riser(d=2.5):
    n = int(d * SR); t = np.arange(n) / SR
    f = 200 * (8 ** (t / d))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * 0.3 + _bp(_noise(n), 2000, 12000) * (t / d) ** 2 * 0.7
    return _norm(s * (t / d) ** 1.5)


def whoosh(d=0.6):
    n = int(d * SR); t = np.arange(n) / SR
    x = _noise(n); out = np.zeros(n); win = 2048
    for i in range(0, n, win // 2):                           # moving band-pass sweep
        c = 400 + 4000 * np.sin(np.pi * min(1, i / n))
        seg = x[i:i + win]
        if len(seg) < 64: break
        out[i:i + len(seg)] += _bp(seg, c * 0.6, c * 1.6) * np.hanning(len(seg))
    return _norm(out * np.sin(np.pi * t / d) ** 2)


def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 30) + 200
    return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.03))


def ding():
    n = int(1.0 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * a for f, a in [(1320, 1), (2640, 0.4), (3960, 0.15)])
    return _norm(s * np.exp(-t / 0.3) * np.minimum(1, t / 0.002), 0.7)


def boom():
    n = int(1.2 * SR); t = np.arange(n) / SR
    f = 120 * np.exp(-t * 4) + 35
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + _bp(_noise(n), 30, 300) * 0.4
    return _norm(s * np.exp(-t / 0.35) * np.minimum(1, t / 0.003))


ALL = dict(record_scratch=record_scratch, camera_shutter=camera_shutter, typewriter=typewriter,
           light_switch=light_switch, buzzer=buzzer, riser=riser, whoosh=whoosh, pop=pop, ding=ding, boom=boom)


def generate_all(out_dir=config.SFX):
    out_dir.mkdir(parents=True, exist_ok=True)
    made = []
    for name, fn in ALL.items():
        x = fn()
        st = np.stack([x, x], 1).astype(np.float32)
        p = out_dir / f"{name}.wav"
        sf.write(p, st, SR, subtype="PCM_16")
        made.append(p)
    return made
