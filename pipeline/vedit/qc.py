"""Quality check before showing anything: format, length, loudness, text vs faces, frame sheet."""
from pathlib import Path

from . import audio, config, frames, util
from .faces import track, overlaps


def check(video, placements=None, project="misc", every=1.0, expect_preview=False):
    info = util.video_info(video)
    issues, ok = [], []
    W, H = (config.W, config.H)
    if expect_preview:
        W, H = int(W * config.PREVIEW_SCALE), int(H * config.PREVIEW_SCALE)
    (ok if (info.get("width"), info.get("height")) == (W, H) else issues).append(
        f"size {info.get('width')}x{info.get('height')} (want {W}x{H})")
    (ok if abs(info.get("fps", 0) - config.FPS) < 0.05 else issues).append(f"fps {info.get('fps', 0):.2f}")
    d = info["duration"]
    if d > config.MAX_REEL_SEC:
        issues.append(f"length {d:.1f}s is over {config.MAX_REEL_SEC}s, split into parts")
    else:
        ok.append(f"length {d:.1f}s")
    if info["has_audio"]:
        i, tp = audio.integrated_lufs(video)
        if i is None or abs(i - config.TARGET_LUFS) > 1.0:
            issues.append(f"loudness {i} LUFS (want {config.TARGET_LUFS})")
        else:
            ok.append(f"loudness {i:.1f} LUFS")
        if tp is not None and tp > config.TRUE_PEAK + 0.5:
            issues.append(f"true peak {tp} dBFS too hot")
    # text-on-face check (scaled to video size)
    if placements:
        sx = info["width"] / config.W
        ft = track(video, every=0.5)
        bad = []
        for p in placements:
            l, t, r, b = [v * sx for v in p["rect"]]
            for tt, boxes in ft:
                if p["start"] <= tt <= p["end"] and any(overlaps(bx, (l, t, r, b), margin=0) for bx in boxes):
                    bad.append(f"{p.get('what', 'caption')}@{p['start']:.1f}s")
                    break
        # items overlapping each other at the same time
        clash = []
        for i, p in enumerate(placements):
            for q in placements[i + 1:]:
                if p["start"] < q["end"] and q["start"] < p["end"]:
                    a, c = p["rect"], q["rect"]
                    if min(a[2], c[2]) - max(a[0], c[0]) > 10 and min(a[3], c[3]) - max(a[1], c[1]) > 10:
                        clash.append(f"{p.get('what', 'caption')} x {q.get('what', 'caption')}@{q['start']:.1f}s")
        (issues if bad else ok).append(f"on face: {bad}" if bad else f"nothing on faces ({len(placements)} items checked)")
        (issues if clash else ok).append(f"overlapping: {clash}" if clash else "no overlapping text/graphics")
    sheet, fr = frames.review(video, project, every)
    return {"ok": ok, "issues": issues, "sheet": str(sheet), "frames": [str(f) for _, f in fr]}
