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


def vanish_sparkle(d=1.3):
    """Soft glittery shimmer: many tiny high bell blips that thin out, over airy hiss."""
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for _ in range(70):
        t0 = rng.uniform(0, d * 0.7); f = rng.uniform(2500, 7000); m = int(0.12 * SR); i = int(t0 * SR)
        if i + m < n:
            tt = np.arange(m) / SR
            x[i:i + m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.03) * rng.uniform(.2, .6) * (1 - t0 / d)
    air = _bp(_noise(n), 4000, 12000) * 0.25 * np.minimum(1, t / 0.08) * np.exp(-t / 0.5)
    return _norm(x + air, 0.7)


def vanish_sand(d=1.2):
    """Gentle sand / dust blowing away: soft filtered noise whose pitch slides down, slow fade."""
    n = int(d * SR); t = np.arange(n) / SR
    out = np.zeros(n); seg = int(0.05 * SR)
    for i in range(0, n, seg):                       # band moves from bright to soft
        k = i / n; lo, hi = 1200 - 900 * k, 6000 - 4500 * k
        out[i:i + seg] = _bp(_noise(seg), lo, hi)
    env = np.minimum(1, t / 0.05) * np.exp(-t / 0.45)
    return _norm(out * env, 0.6)


def vanish_chime(d=1.6):
    """Magic chime: a short rising arpeggio of soft bells (no noise)."""
    n = int(d * SR); x = np.zeros(n)
    for k, f in enumerate([1046.5, 1318.5, 1568.0, 2093.0]):    # C6 E6 G6 C7
        i = int(k * 0.07 * SR); tt = np.arange(n - i) / SR
        x[i:] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt / 0.35) * (0.9 - k * 0.12)
    return _norm(x, 0.6)


def card_pop(d=0.35):
    """Soft bubbly pop for the follow card appearing."""
    n = int(d * SR); t = np.arange(n) / SR
    f = 380 + 900 * np.exp(-t / 0.04)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.07)
    tick = _bp(_noise(n), 3000, 8000) * np.exp(-t / 0.008) * 0.3
    return _norm(body + tick, 0.7)


def card_ding(d=1.2):
    """One soft bell (fits the chime family): the card has arrived."""
    n = int(d * SR); t = np.arange(n) / SR; f = 1568.0
    x = (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2.01 * f * t) + 0.12 * np.sin(2 * np.pi * 3 * f * t))
    return _norm(x * np.minimum(1, t / 0.004) * np.exp(-t / 0.4), 0.45)


def card_swell(d=0.7):
    """Airy shimmer that swells up into the card (like the dust settling), no hard hit."""
    n = int(d * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    air = _bp(_noise(n), 3000, 9000) * 0.5
    tone = np.sin(2 * np.pi * (1200 + 600 * t / d) * t) * 0.25
    return _norm((air + tone) * env, 0.4)


def card_soft(d=0.4):
    """Very soft low 'thup', like a card landing on paper."""
    n = int(d * SR); t = np.arange(n) / SR
    f = 160 + 120 * np.exp(-t / 0.05)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09)
    brush = _bp(_noise(n), 400, 2500) * np.exp(-t / 0.03) * 0.25
    return _norm(body + brush, 0.5)


def tap(d=0.12):
    """Tiny UI tap (the Follow button being pressed)."""
    n = int(d * SR); t = np.arange(n) / SR
    return _norm(_bp(_noise(n), 1500, 6000) * np.exp(-t / 0.012) + np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.02) * .5, 0.5)


ALL = dict(record_scratch=record_scratch, camera_shutter=camera_shutter, typewriter=typewriter,
           light_switch=light_switch, buzzer=buzzer, riser=riser, whoosh=whoosh, pop=pop, ding=ding, boom=boom,
           vanish_sparkle=vanish_sparkle, vanish_sand=vanish_sand, vanish_chime=vanish_chime, card_pop=card_pop, tap=tap,
           card_ding=card_ding, card_swell=card_swell, card_soft=card_soft)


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
