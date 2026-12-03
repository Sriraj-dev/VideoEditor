"""Smart placement: move titles, stamps, memes, PiP and motion graphics so they never cover a face,
never overlap captions or each other, and stay inside Instagram's safe area. Works in 1080x1920 space."""
import subprocess
from pathlib import Path

from PIL import Image

from . import config, util
from .faces import faces_between, overlaps

STYLE_SIZE = {"Title": 150, "Punch": 118, "Comic": 110, "Marker": 96, "Script": 90, "Label": 64, "Cap": 88}


def _src(p):
    p = Path(p)
    return p if p.is_absolute() else config.ROOT / p


def _inter(a, b):
    l, t = max(a[0], b[0]), max(a[1], b[1])
    r, bt = min(a[2], b[2]), min(a[3], b[3])
    return max(0, r - l) * max(0, bt - t)


def text_rect(text, size, cx, cy, k=0.56):
    w = min(config.SAFE["right"] - config.SAFE["left"], len(text) * size * k + 70)
    h = size * 1.25
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def alpha_bbox(mov, at=None):
    """Bounding box of the visible (non-transparent) part of a motion-graphics clip.
    Union over several moments, because diagrams build up over time."""
    d = util.duration(mov)
    times = [at] if at is not None else [d * k for k in (0.3, 0.55, 0.8, 0.93)]
    boxes = []
    for t in times:
        png = util.tmp(".png")
        util.ff("-ss", f"{t:.2f}", "-i", mov, "-frames:v", "1", "-vf", "alphaextract", png)
        bb = Image.open(png).convert("L").point(lambda v: 255 if v > 20 else 0).getbbox()
        if bb:
            boxes.append(bb)
    if not boxes:
        return (0, 0, config.W, config.H)
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


class Placer:
    def __init__(self, face_track, taken=(), lanes=()):
        self.ft = face_track or []
        self.taken = list(taken)      # (start, end, rect)
        self.lanes = list(lanes)      # caption lane while someone speaks: keep free if possible
        self.s = config.SAFE

    def cost(self, rect, a, b):
        c = 0.0
        for f in faces_between(self.ft, a, b):
            fx, fy, fw, fh = f
            fr = (fx - 30, fy - 30, fx + fw + 30, fy + fh + 30)
            c += _inter(rect, fr) * 10
        for (ta, tb, tr) in self.taken:
            if ta < b and a < tb:
                c += _inter(rect, tr) * 3
        for (ta, tb, tr) in self.lanes:
            if ta < b and a < tb:
                c += _inter(rect, tr) * 2
        s = self.s   # outside safe area
        out = (max(0, s["left"] - rect[0]) + max(0, rect[2] - s["right"])) * (rect[3] - rect[1]) \
            + (max(0, s["top"] - rect[1]) + max(0, rect[3] - s["bottom"])) * (rect[2] - rect[0])
        return c + out * 5

    def best(self, cands, a, b):
        scored = [(self.cost(r, a, b), i, r, extra) for i, (r, extra) in enumerate(cands)]
        scored.sort(key=lambda x: (x[0], x[1]))
        c, _, r, extra = scored[0]
        self.taken.append((a, b, r))
        return r, extra, c

    def ys(self, h, want=None):
        s = self.s
        top, bot = s["top"] + h / 2, s["bottom"] - h / 2
        base = [top, top + 140, config.H * 0.40, config.H * 0.52, bot - 140, bot]
        return ([want] if want is not None else []) + base


def caption_lanes(words, gap=0.6):
    """Where captions want to sit (default lane) during speech."""
    s = config.SAFE
    y = s["bottom"] - 260
    lanes = []
    for w in words:
        if lanes and w["start"] - lanes[-1][1] < gap:
            lanes[-1][1] = w["end"]
        else:
            lanes.append([w["start"], w["end"]])
    return [(a, b, (s["left"], y - 80, s["right"], y + 80)) for a, b in lanes]


def place(items, face_track, caption_rects=(), words=()):
    """Mutates item positions. Returns [(start, end, rect, label)] for QC."""
    pl = Placer(face_track, caption_rects, caption_lanes(words) if words else ())
    report = []
    s = config.SAFE
    cx = (s["left"] + s["right"]) / 2
    for it in items:
        typ = it["type"]
        a = it["start"]; b = it.get("end", a + it.get("dur", 2))
        if typ in ("title", "stamp"):
            size = 120 if typ == "stamp" else STYLE_SIZE.get(it.get("style", "Title"), 120)
            h = size * 1.25 + (40 if typ == "stamp" else 0)
            k = 0.72 if typ == "stamp" else 0.56
            cands = [(text_rect(it["text"], size, cx, y, k), y) for y in pl.ys(h, it.get("y"))]
            r, y, c = pl.best(cands, a, b)
            it["y"] = int(y); it["x"] = int(cx)
        elif typ == "image":
            p = _src(it["path"])
            iw = it.get("w", 600)
            with Image.open(p) as im:
                ih = iw * im.height / im.width
            cands = [((cx - iw / 2, y - ih / 2, cx + iw / 2, y + ih / 2), y) for y in pl.ys(ih, it.get("y"))]
            r, y, c = pl.best(cands, a, b)
            it["y"] = int(y - ih / 2); it["x"] = "center"
        elif typ == "pip":
            bd = it.get("border", 8)
            want = it.get("corner", "tr")
            cands = []
            for f in (1.0, 0.8, 0.65):
                pw = int(it.get("w", 420) * f) // 2 * 2; ph = pw * 16 / 9
                W2, H2 = pw + 2 * bd, ph + 2 * bd
                corners = {"tr": (config.W - 170 - W2, 300), "tl": (60, 300),
                           "br": (config.W - 170 - W2, config.H - 470 - H2), "bl": (60, config.H - 470 - H2)}
                for k in [want] + [k for k in corners if k != want]:
                    x, y = corners[k]
                    cands.append(((x, y, x + W2, y + H2), (k, pw)))
            r, (k, pw), c = pl.best(cands, a, b)
            it["corner"] = k; it["w"] = pw
        elif typ == "mograph":
            bx0, by0, bx1, by1 = alpha_bbox(_src(it["path"]))
            cands = [((bx0, by0, bx1, by1), (1.0, 0, 0))]
            for k in [k for k in (1.0, 0.85, 0.75, 0.55) if k >= it.get("min_scale", 0.55)]:   # shrink if needed
                x0, y0, x1, y1 = bx0 * k, by0 * k, bx1 * k, by1 * k
                for xc in (cx, s["left"] + (x1 - x0) / 2, s["right"] - (x1 - x0) / 2):
                    dx = xc - (x0 + x1) / 2
                    for yc in pl.ys(y1 - y0):
                        dy = yc - (y0 + y1) / 2
                        cands.append(((x0 + dx, y0 + dy, x1 + dx, y1 + dy), (k, int(dx), int(dy))))
            r, (k, dx, dy), c = pl.best(cands, a, b)
            it["scale"] = k; it["x"] = int(it.get("x", 0) + dx); it["y"] = int(it.get("y", 0) + dy)
        elif typ == "source":
            w = len(it["text"]) * 38 * 0.56 + 40; h = 58
            cands = [((s["left"], y - h, s["left"] + w, y), y) for y in (s["bottom"] - 12, s["top"] + 60 + h)]
            r, y, c = pl.best(cands, a, b)
            it["y"] = int(y); it["x"] = s["left"]
        else:
            continue
        report.append({"start": a, "end": b, "rect": r, "what": f"{typ}:{it.get('text', Path(str(it.get('path', ''))).name)}"})
    return report
