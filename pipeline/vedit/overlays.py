"""Everything that sits on top of the timeline: animated titles, stamps, memes/images,
b-roll cutaways, picture-in-picture and motion-graphics clips (Remotion/Manim with alpha).

Item types (times are on the final timeline):
  {"type":"title","text":"Kya scene hai?","start":0,"end":2,"anim":"slam|typewriter|slide|bounce|glitch",
   "style":"Title|Punch|Marker|Comic|Script|Label","y":500,"color":"yellow"}
  {"type":"stamp","text":"PAKKA ✔","start":3,"dur":1.2,"color":"red","angle":-12}
  {"type":"image","path":"Brand Kit/memes/x.png","start":4,"end":6,"x":"center","y":600,"w":600,"anim":"pop"}
  {"type":"broll","path":"Raw Footage/b.mp4","start":5,"end":8,"src_in":2}
      + "fit":"blur" (show whole frame) and "zoom":[[t,dur,cx,cy,scale]] for screen recordings
      a full-screen Manim/Remotion cutaway (.mp4) is also just a broll item
  {"type":"pip","path":"Raw Footage/c.mp4","start":8,"end":12,"corner":"tr","w":420,"src_in":0}
  {"type":"mograph","path":"<alpha .mov>","start":2,"x":0,"y":0}
  {"type":"source","text":"Source: RBI, 2026","start":3,"end":6}          small fact-source text, bottom-left
  {"type":"progress","color":"yellow","chapters":[{"at":0,"label":"Problem"},{"scene":3,"at":0,"label":"Fix"}]}
        thin progress bar at the top for the whole video + chapter ticks; chapter labels pop in as small titles
"""
from pathlib import Path

from PIL import Image, ImageDraw

from . import config, util
from .captions import header

COLORS = {"white": "&H00FFFFFF", "yellow": "&H0000E5FF", "red": "&H003B30FF", "green": "&H0066FF7A",
          "pink": "&H00B469FF", "blue": "&H00FFB040", "black": "&H00000000", "orange": "&H00228CFF"}


def _src(p):
    p = Path(p)
    return p if p.is_absolute() else config.ROOT / p


def _t(x):
    return util.ass_time(x)


def title_events(it):
    s = config.SAFE
    cx = (s["left"] + s["right"]) // 2
    y = it.get("y", s["top"] + 220)
    a, b = it["start"], it.get("end", it["start"] + 2)
    st = it.get("style", "Title")
    col = r"\c" + COLORS.get(it.get("color", "white"), COLORS["white"])
    text = it["text"].replace("\n", r"\N")   # ASS line break
    anim = it.get("anim", "slam")
    ev = []
    if anim == "slam":
        tag = rf"{{\an5\pos({cx},{y}){col}\fscx260\fscy260\alpha&HFF&\t(0,140,\fscx100\fscy100\alpha&H00&)\t(140,220,\fscx108\fscy108)\t(220,300,\fscx100\fscy100)\fad(0,150)}}"
        ev.append((a, b, st, tag + text))
    elif anim == "typewriter":
        step = min(0.06, (b - a) * 0.5 / max(1, len(text)))
        for i in range(1, len(text) + 1):
            e = a + i * step if i < len(text) else b
            ev.append((a + (i - 1) * step, e, st, rf"{{\an5\pos({cx},{y}){col}}}" + text[:i]
                       + (r"{\alpha&H00&}|" if i < len(text) else "")))
    elif anim == "slide":
        ev.append((a, b, st, rf"{{\an5\move({cx - 700},{y},{cx},{y},0,220){col}\fad(0,150)}}" + text))
    elif anim == "bounce":
        ev.append((a, b, st, rf"{{\an5\move({cx},{y - 300},{cx},{y},0,260){col}\t(260,330,\fscy85\fscx112)\t(330,420,\fscy100\fscx100)\fad(0,150)}}" + text))
    elif anim == "glitch":
        for k, dx in enumerate([14, -18, 9, 0]):
            ev.append((a + k * 0.05, a + (k + 1) * 0.05 if k < 3 else b, st,
                       rf"{{\an5\pos({cx + dx},{y}){col}\fad(0,{150 if k == 3 else 0})}}" + text))
        ev.append((a, a + 0.15, st, rf"{{\an5\pos({cx - 10},{y + 4})\c&H00FFFF00&\alpha&H80&}}" + text))
    else:
        ev.append((a, b, st, rf"{{\an5\pos({cx},{y}){col}\fad(120,120)}}" + text))
    return ev


def stamp_events(it):
    """Rubber-stamp look: bold red text inside a red box, slams in rotated."""
    s = config.SAFE
    cx = it.get("x", (s["left"] + s["right"]) // 2)
    y = it.get("y", int(config.H * 0.42))
    a = it["start"]; b = a + it.get("dur", 1.2)
    col = COLORS.get(it.get("color", "red"), COLORS["red"])
    ang = it.get("angle", -12)
    fs = 110
    w = int(min(s["right"] - s["left"], len(it["text"]) * fs * 0.72 + 70)); h = int(fs * 1.35)
    anim = (rf"\frz{ang}\fscx300\fscy300\alpha&HFF&\t(0,110,\fscx100\fscy100\alpha&H00&)"
            rf"\t(110,170,\fscx94\fscy94)\t(170,230,\fscx100\fscy100)\fad(0,140)\shad0")
    box_anim = anim.replace(r"\alpha&HFF&", r"\3a&HFF&").replace(r"\alpha&H00&", r"\3a&H00&")
    box = (rf"{{\an5\pos({cx},{y}){box_anim}\bord9\3c{col}\1a&HFF&\p1}}"
           f"m 0 0 l {w} 0 l {w} {h} l 0 {h}{{\\p0}}")
    text = (rf"{{\an5\pos({cx},{y}){anim}\fn{config.FONT_ROLES['clean']}\fs{fs}\c{col}\bord3\3c&H00FFFFFF&}}"
            + it["text"])
    return [(a, b, "Cap", box), (a, b, "Cap", text)]


def source_events(it):
    s = config.SAFE
    x = it.get("x", s["left"]); y = it.get("y", s["bottom"] - 12)
    tag = (rf"{{\an1\pos({x},{y})\fn{config.FONT_ROLES['bold']}\fs38\c&H00F0F0F0&\3c&H000000&\4c&H000000&"
           rf"\3a&H70&\4a&H70&\bord8\shad0\fad(200,200)}}")
    return [(it["start"], it.get("end", it["start"] + it.get("dur", 3)), "Label", tag + it["text"])]


def write_ass(items, out_ass, base_ass=None):
    """Titles/stamps go into an ASS file (optionally appended to the captions file)."""
    body = []
    if base_ass and Path(base_ass).exists():
        body = Path(base_ass).read_text(encoding="utf-8").rstrip("\n").split("\n")
    else:
        body = header().rstrip("\n").split("\n")
    for it in items:
        typ = it["type"]
        evs = (title_events(it) if typ == "title" else stamp_events(it) if typ == "stamp"
               else source_events(it) if typ == "source" else [])
        for a, b, st, txt in evs:
            body.append(f"Dialogue: 5,{_t(a)},{_t(b)},{st},,0,0,0,,{txt}")
    Path(out_ass).write_text("\n".join(body) + "\n", encoding="utf-8")
    return out_ass


def round_mask(w, h, r, project="misc"):
    p = util.tmp(".png", project)
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    im.save(p)
    return p


def border_png(w, h, r, project="misc"):
    """White rounded frame with soft shadow, used behind picture-in-picture."""
    p = util.tmp(".png", project)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=(255, 255, 255, 255))
    im.save(p)
    return p


def overlay_graph(items, preview=False, project="misc"):
    """Return (extra ffmpeg inputs, filter snippets) for image/broll/pip/mograph overlays.
    Base video label is [base]; final label is [ovl]."""
    s = config.PREVIEW_SCALE if preview else 1
    W, H = int(config.W * s) // 2 * 2, int(config.H * s) // 2 * 2
    inputs, fc = [], []
    cur = "[base]"
    idx = 1  # input 0 is the timeline
    for k, it in enumerate(items):
        typ = it["type"]
        if typ == "progress":
            D = float(it["total"])
            bh, by = max(2, int(10 * s)) // 2 * 2, int(it.get("y", 232) * s)
            col = it.get("color", "yellow")
            col = {"yellow": "0xFFE500", "green": "0x4BE37A", "blue": "0x4DA3FF", "white": "0xFFFFFF"}.get(col, col)
            inputs += ["-f", "lavfi", "-t", f"{D:.3f}", "-i", f"color=c={col}:s={W}x{bh}:r={config.FPS}"]
            ticks = "".join(f",drawbox=x={int(W * c['t'] / D) - 2}:y={by - 3}:w=4:h={bh + 6}:color=white@0.9:t=fill"
                            for c in it.get("chapters_abs", []) if 0 < c["t"] < D)
            fc.append(f"{cur}drawbox=x=0:y={by}:w={W}:h={bh}:color=white@0.25:t=fill[pt{k}]")
            fc.append(f"[pt{k}][{idx}:v]overlay=x='-w+w*t/{D:.3f}':y={by}:eof_action=pass{ticks}[x{k}]")
            cur = f"[x{k}]"; idx += 1
            continue
        if typ not in ("image", "broll", "pip", "mograph"):
            continue
        a, b = it["start"], it.get("end", it["start"] + it.get("dur", 2))
        p = _src(it["path"])
        if typ == "image":
            inputs += ["-loop", "1", "-t", f"{b + 0.1:.3f}", "-i", p]
        else:
            inputs += ["-ss", f"{it.get('src_in', 0):.3f}", "-t", f"{b - a + 0.1:.3f}", "-i", p]
        lab = f"[o{k}]"
        if typ == "broll":
            if it.get("fit") == "blur" or it.get("zoom"):     # screen recording cutaway: whole frame + zoom
                from .timeline import segment_filters
                seg = {"fit": it.get("fit", "fill"), "zoom": it.get("zoom"), "focus_x": it.get("focus_x", 0.5)}
                vf, _, _ = segment_filters(seg, util.video_info(p), preview, tag=f"b{k}")
                fc.append(f"[{idx}:v]setpts=PTS-STARTPTS,{vf},setpts=PTS-STARTPTS+{a}/TB{lab}")
            else:
                fc.append(f"[{idx}:v]{util.fit_916(preview)},setpts=PTS-STARTPTS+{a}/TB{lab}")
            fc.append(f"{cur}{lab}overlay=0:0:enable='between(t,{a},{b})':eof_action=pass[x{k}]")
        elif typ == "pip":
            pw = int(it.get("w", 420) * s) // 2 * 2
            ph = int(pw * 16 / 9) // 2 * 2
            bd = int(it.get("border", 8) * s)
            r = int(it.get("round", 36) * s)
            mask = round_mask(pw, ph, r, project)
            frame = border_png(pw + 2 * bd, ph + 2 * bd, r + bd, project)
            inputs += ["-loop", "1", "-i", mask, "-loop", "1", "-t", f"{b - a + 0.1:.3f}", "-i", frame]
            midx, fidx = idx + 1, idx + 2
            fc.append(f"[{idx}:v]scale={pw}:{ph}:force_original_aspect_ratio=increase,crop={pw}:{ph},"
                      f"fps={config.FPS},format=rgba[pv{k}];[{midx}:v]format=gray,scale={pw}:{ph}[pm{k}];"
                      f"[pv{k}][pm{k}]alphamerge[pa{k}];[{fidx}:v]format=rgba[pf{k}];"
                      f"[pf{k}][pa{k}]overlay={bd}:{bd}:shortest=1,setpts=PTS-STARTPTS+{a}/TB{lab}")
            idx += 1
            m = int(60 * s)
            corner = it.get("corner", "tr")
            x = f"W-w-{int(170 * s)}" if "r" in corner else f"{m}"
            y = f"{int(300 * s)}" if "t" in corner else f"H-h-{int(470 * s)}"
            fc.append(f"{cur}{lab}overlay={x}:{y}:enable='between(t,{a},{b})':eof_action=pass[x{k}]")
            idx += 1
        elif typ == "image":
            iw = int(it.get("w", 600) * s)
            x = "(W-w)/2" if it.get("x", "center") == "center" else str(int(it["x"] * s))
            y = str(int(it.get("y", 700) * s))
            pop = it.get("anim", "pop") == "pop"
            sc = (f"scale=w='{iw}*min(1,0.6+0.4*(t-{a})/0.12)':h=-2:eval=frame" if pop else f"scale={iw}:-2")
            fc.append(f"[{idx}:v]format=rgba,{sc}{lab}")
            fc.append(f"{cur}{lab}overlay={x}:{y}:enable='between(t,{a},{b})':eof_action=pass[x{k}]")
        elif typ == "mograph":
            k = s * it.get("scale", 1.0)
            fc.append(f"[{idx}:v]scale=trunc(iw*{k}/2)*2:trunc(ih*{k}/2)*2,setpts=PTS-STARTPTS+{a}/TB{lab}")
            fc.append(f"{cur}{lab}overlay={int(it.get('x', 0) * s)}:{int(it.get('y', 0) * s)}:"
                      f"enable='between(t,{a},{b})':eof_action=pass[x{k}]")
        cur = f"[x{k}]"
        idx += 1
    fc.append(f"{cur}null[ovl]")
    return inputs, fc
