"""Word-by-word captions (ASS) with mixed fonts, pop animation, safe-area and face avoidance."""
import re
from pathlib import Path

from . import config, util
from .faces import faces_between, overlaps

# ASS colours are &HAABBGGRR
WHITE, YELLOW, GREEN, PINK, BLACK = "&H00FFFFFF", "&H0000E5FF", "&H0066FF7A", "&H00B469FF", "&H00000000"

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{bold},88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,7,3,5,0,0,0,1
Style: Punch,{punch},118,&H0000E5FF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,8,4,5,0,0,0,1
Style: Marker,{marker},96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,-4,1,6,3,5,0,0,0,1
Style: Comic,{comic},110,&H0066FF7A,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,7,4,5,0,0,0,1
Style: Title,{punch},150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,9,5,5,0,0,0,1
Style: Label,{clean},64,&H00FFFFFF,&H00FFFFFF,&H00000000,&HC8000000,-1,0,0,0,100,100,1,0,3,14,0,5,0,0,0,1
Style: Script,{script},90,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,5,2,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def header():
    r = config.FONT_ROLES
    return HEADER.format(W=config.W, H=config.H, bold=r["bold"], punch=r["punch"], marker=r["marker"],
                         comic=r["comic"], clean=r["clean"], script=r["script"])


def group_words(words, max_words=3, max_chars=16, max_gap=0.45):
    groups, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or len(" ".join(x["word"] for x in cur + [w])) > max_chars
                    or w["start"] - cur[-1]["end"] > max_gap or re.search(r"[.?!,]$", cur[-1]["word"])):
            groups.append(cur)
            cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    return groups


def is_emphasis(word, emphasis):
    k = re.sub(r"[^\w]", "", word.lower())
    return k in emphasis or word.isupper() and len(word) > 2 or word.endswith("!")


def _hit(rect, faces, obstacles):
    if any(overlaps(f, rect) for f in faces):
        return True
    return any(min(rect[2], o[2]) - max(rect[0], o[0]) > 0 and min(rect[3], o[3]) - max(rect[1], o[1]) > 0
               for o in obstacles)


def choose_y(width, height, faces, default_y, obstacles=()):
    """Pick a vertical centre inside the safe area that covers no face and no graphic."""
    s = config.SAFE
    cx = (s["left"] + s["right"]) / 2
    cands = [default_y, s["bottom"] - 90, int(config.H * 0.58), s["top"] + 120, int(config.H * 0.45),
             int(config.H * 0.32), int(config.H * 0.68)]
    xs = [cx, s["left"] + width / 2, s["right"] - width / 2]
    for y in cands:
        for x in xs:
            rect = (x - width / 2, y - height / 2, x + width / 2, y + height / 2)
            if not _hit(rect, faces, obstacles):
                return (int(x), y), rect
    best = None                # no perfect spot: never on a face, and cover as little graphic as possible
    for y in cands:
        for x in xs:
            rect = (x - width / 2, y - height / 2, x + width / 2, y + height / 2)
            if _hit(rect, faces, ()):
                continue
            area = sum(max(0, min(rect[2], o[2]) - max(rect[0], o[0])) * max(0, min(rect[3], o[3]) - max(rect[1], o[1]))
                       for o in obstacles)
            if best is None or area < best[0]:
                best = (area, (int(x), y), rect)
    if best:
        return best[1], best[2]
    y = cands[1]
    return (int(cx), y), (cx - width / 2, y - height / 2, cx + width / 2, y + height / 2)


def build_ass(words, out_ass, face_track=None, emphasis=(), y=None, style_cycle=("Cap", "Cap", "Marker"),
              obstacles=()):
    """obstacles: [(start, end, rect)] graphics already placed; captions move around them."""
    """One event per spoken word: the whole group is shown, the current word pops and changes colour."""
    s = config.SAFE
    cx = (s["left"] + s["right"]) // 2
    default_y = y or int(s["bottom"] - 260)
    emphasis = {e.lower() for e in emphasis}
    lines = [header()]
    placements = []
    # start a new caption group whenever a graphic appears/leaves, so each group can find its own free spot
    edges = sorted({t for (oa, ob, _) in obstacles for t in (oa, ob)})
    groups = []
    for g in group_words(words):
        cur = [g[0]]
        for w in g[1:]:
            if any(cur[-1]["start"] < t <= w["start"] + 0.05 for t in edges):
                groups.append(cur); cur = []
            cur.append(w)
        groups.append(cur)
    for gi, g in enumerate(groups):
        base = style_cycle[gi % len(style_cycle)]
        faces = faces_between(face_track, g[0]["start"], g[-1]["end"]) if face_track else []
        nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else 1e9
        a_, b_ = g[0]["start"], min(nxt, max(g[-1]["end"], g[-1]["start"] + 0.25))
        for (oa, ob, _) in obstacles:        # a graphic arrives during the last word: end the caption just before it
            if b_ - 0.2 < oa < b_ and oa > g[-1]["start"] + 0.12:
                b_ = oa
        obs = [r for (oa, ob, r) in obstacles if oa < b_ and a_ < ob]
        width = min(s["right"] - s["left"], len(" ".join(x["word"] for x in g)) * 88 * 0.62 + 60)
        (gx, gy), rect = choose_y(width, 150, faces, default_y, obs)
        placements.append({"start": a_, "end": b_, "y": gy, "rect": rect, "what": "caption"})
        for wi, w in enumerate(g):
            start = w["start"]
            end = g[wi + 1]["start"] if wi + 1 < len(g) else b_
            parts = []
            for wj, x in enumerate(g):
                txt = x["word"].upper() if base != "Marker" else x["word"]
                emph = is_emphasis(x["word"], emphasis)
                if wj == wi:
                    tag = (r"{\c" + YELLOW + r"&\t(0,70,\fscx118\fscy118)\t(70,150,\fscx106\fscy106)}")
                    if emph:
                        tag = (r"{\fn" + config.FONT_ROLES["punch"] + r"\fs118\c" + YELLOW
                               + r"&\t(0,70,\fscx125\fscy125)\t(70,160,\fscx110\fscy110)}")
                elif wj < wi:
                    tag = r"{\c" + WHITE + "&}"
                else:
                    tag = r"{\c" + WHITE + r"&\alpha&H40&}"
                parts.append(tag + txt + r"{\r" + base + "}")
            pos = rf"{{\an5\pos({gx},{gy})"
            if wi == 0:
                pos += r"\fad(60,0)"
            pos += "}"
            lines.append(f"Dialogue: 1,{util.ass_time(start)},{util.ass_time(end)},{base},,0,0,0,,{pos}"
                         + " ".join(parts))
    Path(out_ass).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return placements


def burn(video, ass, out, preview=False, extra_vf=None):
    vf = f"subtitles={util.esc_filter_path(ass)}:fontsdir={util.esc_filter_path(config.FONTS)}"
    if extra_vf:
        vf = extra_vf + "," + vf
    util.ff("-i", video, "-vf", vf, *util.enc_args(preview), "-c:a", "copy", util.guard_raw(out))
    return out
