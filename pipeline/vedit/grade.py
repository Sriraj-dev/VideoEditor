"""Cinematic colour grade + light vignette + film grain."""
from pathlib import Path

from . import config, util

LOOKS = {
    # warm skin, teal-ish shadows, gentle contrast — default for reels
    "cinematic": "eq=contrast=1.07:saturation=1.10:gamma=0.98,"
                 "colorbalance=rs=-0.03:gs=-0.01:bs=0.05:rm=0.02:bm=-0.01:rh=0.04:gh=0.01:bh=-0.04",
    "warm": "eq=contrast=1.05:saturation=1.12,colorbalance=rm=0.04:bm=-0.04:rh=0.05:bh=-0.05",
    "moody": "eq=contrast=1.12:saturation=0.85:gamma=0.95,colorbalance=rs=-0.02:bs=0.06:rh=0.02:bh=-0.02",
    "bright": "eq=contrast=1.03:saturation=1.15:brightness=0.02",
    "none": "null",
}


def grade_filter(look="cinematic", vignette=True, grain=True, lut=None):
    f = [LOOKS.get(look, LOOKS["cinematic"])]
    if lut:
        f.append(f"lut3d={util.esc_filter_path(Path(lut))}")
    if vignette:
        f.append("vignette=angle=PI/6.5")        # light
    if grain:
        f.append("noise=c0s=5:c0f=t+u")           # luma-only temporal grain, subtle
    return ",".join(f)


def apply(src, out, look="cinematic", preview=False, **kw):
    util.ff("-i", src, "-vf", grade_filter(look, **kw), *util.enc_args(preview), "-c:a", "copy", util.guard_raw(out))
    return out
