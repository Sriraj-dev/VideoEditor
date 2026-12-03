"""Cut silences and filler words ("umm", "uh"...) and remap word timings to the new timeline."""
from . import util
from .transcribe import silences


def keep_ranges(total, sil, words=None, min_sil=0.45, pad=0.10, aggressive=False):
    cuts = []
    for a, b in sil:
        if b - a >= min_sil:
            cuts.append((a + pad, b - pad))
    for w in words or []:
        if w.get("filler") or (aggressive and w.get("soft_filler")):
            cuts.append((w["start"] - 0.02, w["end"] + 0.02))
    cuts = sorted((max(0, a), min(total, b)) for a, b in cuts if b > a)
    merged = []
    for a, b in cuts:
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    keep, cur = [], 0.0
    for a, b in merged:
        if a - cur > 0.08:
            keep.append((cur, a))
        cur = b
    if total - cur > 0.08:
        keep.append((cur, total))
    return keep


def remap_words(words, keep):
    """Move word times onto the cut timeline; drop words that were cut."""
    out, offset_map = [], []
    t = 0.0
    for a, b in keep:
        offset_map.append((a, b, t))
        t += b - a
    for w in words:
        if w.get("filler"):
            continue
        mid = (w["start"] + w["end"]) / 2
        for a, b, newstart in offset_map:
            if a <= mid <= b:
                out.append({**w, "start": newstart + max(0, w["start"] - a),
                            "end": newstart + min(b, w["end"]) - a})
                break
    return out


def render_cut(src, keep, out, preview=False, video=True):
    """Concatenate keep ranges with tiny audio fades so cuts don't click."""
    info = util.video_info(src)
    parts, labels = [], []
    for i, (a, b) in enumerate(keep):
        if video and "width" in info:
            parts.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}]")
            labels.append(f"[v{i}]")
        if info["has_audio"]:
            d = b - a
            parts.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,"
                         f"afade=t=in:d=0.015,afade=t=out:st={max(0, d - 0.02):.3f}:d=0.02[a{i}]")
            labels.append(f"[a{i}]")
    nv = 1 if video and "width" in info else 0
    na = 1 if info["has_audio"] else 0
    fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(keep)}:v={nv}:a={na}"
    maps = []
    if nv:
        fc += "[v]" if not na else "[v][a]"
        maps += ["-map", "[v]"]
    if na:
        fc += "" if nv else "[a]"
        maps += ["-map", "[a]"]
    util.ff("-i", src, "-filter_complex", fc, *maps, *util.enc_args(preview), "-c:a", "aac", "-b:a", "192k",
            util.guard_raw(out))
    return out


def auto_cut(src, out, words=None, min_sil=0.45, aggressive=False, preview=False):
    total = util.duration(src)
    sil = silences(src)
    keep = keep_ranges(total, sil, words, min_sil=min_sil, aggressive=aggressive)
    render_cut(src, keep, out, preview=preview)
    new_words = remap_words(words, keep) if words else None
    return keep, new_words
