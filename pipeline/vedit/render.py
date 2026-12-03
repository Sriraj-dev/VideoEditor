"""Render a project from its approved edit plan.

Storyboards/<project>/edit.json      the plan (scenes, overlays, sfx, captions, music)
Storyboards/<project>/approvals.json your Approve/Reject/Notes answers from the storyboard page

Only APPROVED scenes are rendered. Two outputs:
  Exports/<project>/<project>.mp4               no music (add the trending song in the Instagram app)
  Exports/<project>/<project>_preview_music.mp4 same edit + copyright-free music, just to feel it
  Exports/<project>/post/caption.txt, cover.jpg
"""
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import audio, captions, config, grade, layout, overlays, qc, timeline, util
from .faces import track


def approved_scenes(project):
    sb = config.STORYBOARDS / project
    plan = json.loads((sb / "edit.json").read_text(encoding="utf-8"))
    ap_file = sb / "approvals.json"
    if not ap_file.exists():
        raise SystemExit(f"No approvals yet for '{project}'. Open the storyboard and press Approve first.")
    ap = json.loads(ap_file.read_text(encoding="utf-8"))
    status = {str(k): v.get("status") for k, v in ap.get("scenes", {}).items()}
    scenes = [s for s in plan["scenes"] if status.get(str(s["id"])) == "approved"]
    if not scenes:
        raise SystemExit("Nothing approved, nothing to render.")
    return plan, scenes, ap


def _shift(items, scene_starts, kept_ids):
    """Overlay/sfx items are written per scene (scene id + local time); map to the final timeline."""
    out = []
    for it in items:
        sid = it.get("scene")
        if sid is not None:
            if sid not in kept_ids:
                continue
            off = scene_starts[sid]
            it = dict(it)
            for k in ("start", "end", "at"):
                if k in it:
                    it[k] = it[k] + off
        out.append(it)
    return out


def render_project(project, preview=False):
    plan, scenes, ap = approved_scenes(project)
    work = util.tmpdir("render", project)
    # 1) timeline
    tl = work / "timeline.mov"
    timeline.render(scenes, tl, preview=preview, project=project)
    # scene start times on the final timeline (xfade overlaps shorten things)
    starts, t = {}, 0.0
    for s in scenes:
        tr = s.get("transition") or {}
        if starts and tr.get("type", "cut") != "cut":
            t -= float(tr.get("dur", 0.3))
        starts[s["id"]] = max(0, t)
        segdur = sum((b - a) / sp for a, b, sp in (s.get("ramp") or [[s.get("in", 0), s["out"], s.get("speed", 1)]]))
        t += segdur + float((s.get("freeze") or {}).get("dur", 0))
    kept = set(starts)
    items = _shift(plan.get("overlays", []), starts, kept)
    items = expand_progress(items, starts, util.duration(tl))
    sfx = _shift(plan.get("sfx", []), starts, kept)
    words = _shift(plan.get("words", []), starts, kept) if plan.get("words") else []
    from .transcribe import apply_spell
    words = apply_spell(words, plan.get("spell", {}))
    words, items = quiet_during_graphics(words, items)
    # 2) captions + titles (ASS) with face avoidance
    ass = work / "text.ass"
    placements = []
    ft = track(tl, every=0.5)
    sx = config.W / util.video_info(tl)["width"]
    ft = [(tt, [tuple(int(v * sx) for v in b) for b in bs]) for tt, bs in ft]
    # graphics first (titles/stamps/memes/PiP/motion graphics): away from faces and each other ...
    placements = layout.place(items, ft, words=words)
    # ... then captions move around faces AND those graphics
    if words:
        obstacles = [(p["start"], p["end"], p["rect"]) for p in placements]
        # caption_y (px on 1080x1920): preferred caption centre, e.g. 960 = on the divider of a split layout
        placements += captions.build_ass(words, ass, face_track=ft, emphasis=plan.get("emphasis", []),
                                         obstacles=obstacles, y=plan.get("caption_y"))
    overlays.write_ass(items, ass, base_ass=ass if words else None)
    # 3) overlays + grade + text in one pass
    extra_inputs, fc = overlays.overlay_graph(items, preview, project)
    g = plan.get("grade", {})
    vf_tail = (grade.grade_filter(g.get("look", "cinematic"), g.get("vignette", True), g.get("grain", True), g.get("lut"))
               + f",subtitles={util.esc_filter_path(ass)}:fontsdir={util.esc_filter_path(config.FONTS)},format=yuv420p")
    graph = ";".join([f"[0:v]null[base]"] + fc + [f"[ovl]{vf_tail}[vout]"])
    vid = work / "video.mp4"
    util.ff("-i", tl, *extra_inputs, "-filter_complex", graph, "-map", "[vout]", "-map", "0:a",
            "-t", f"{util.duration(tl):.3f}", *util.enc_args(preview), "-c:a", "pcm_s16le", vid)
    # 4) audio: clean mix (no music) + preview with free music
    out_dir = (config.SCRATCH / project / "preview") if preview else (config.EXPORTS / project)
    out_dir.mkdir(parents=True, exist_ok=True)
    main = out_dir / f"{project}{'_PREVIEW' if preview else ''}.mp4"
    am = plan.get("audio", {})
    audio.mix(vid, main, sfx=sfx, music=None, words=words, mute_noise=am.get("mute_noise", False),
              clean=am.get("clean", True), preview=preview, project=project)
    outs = {"main": str(main)}
    fm = am.get("preview_music")
    if fm:
        pm = out_dir / f"{project}{'_PREVIEW' if preview else ''}_preview_music.mp4"
        mp = Path(fm); mp = mp if mp.is_absolute() else config.ROOT / mp
        audio.mix(vid, pm, sfx=sfx, music=mp, music_start=am.get("preview_music_start", 0), words=words,
                  music_db=am.get("music_db"),   # None = auto, 22 LU under the voice
                  mute_noise=am.get("mute_noise", False), clean=am.get("clean", True), preview=preview, project=project)
        outs["preview_music"] = str(pm)
    # 5) post folder
    if not preview:
        post = out_dir / "post"; post.mkdir(exist_ok=True)
        (post / "caption.txt").write_text(plan.get("post", {}).get("caption", "") + "\n\n" + song_note(plan), encoding="utf-8")
        make_cover(main, post / "cover.jpg", plan.get("post", {}).get("cover_time", 1.0),
                   plan.get("post", {}).get("cover_text", ""))
        outs["post"] = str(post)
    # 6) QC
    report = qc.check(main, placements, project=project, expect_preview=preview)
    outs["qc"] = report
    outs["placements"] = [{**p, "rect": [int(v) for v in p["rect"]]} for p in placements]
    outs["faces"] = [(round(t, 1), b) for t, b in ft]
    (config.SCRATCH / project / "last_render.json").write_text(json.dumps(outs, indent=1))
    return outs


def quiet_during_graphics(words, items):
    """Full-screen diagrams/cards (broll with "graphic": true) carry their own text, so captions and
    chapter labels step aside: captions are hidden there, and a chapter label waits until the graphic ends."""
    wins = [(it["start"], it["end"]) for it in items if it["type"] == "broll" and it.get("graphic")]
    if not wins:
        return words, items
    inside = lambda a, b: any(a < we and ws < b for ws, we in wins)
    words = [w for w in words if not inside(w["start"] + 0.05, w["end"] - 0.05)]
    out = []
    for it in items:
        if it["type"] in ("title", "stamp", "source", "image", "mograph") and not it.get("on_graphic"):
            a, b = it["start"], it.get("end", it["start"] + it.get("dur", 2))
            for ws, we in wins:
                if a < we and ws < b:
                    d = b - a
                    a = we + 0.05; b = a + min(d, 1.8)
            it = dict(it, start=a, end=b)
            if "dur" in it:
                it["dur"] = b - a
        out.append(it)
    return words, out


def expand_progress(items, starts, total):
    """Progress bar: chapter times -> absolute; each chapter label becomes a small title at its start."""
    out = []
    for it in items:
        if it["type"] != "progress":
            out.append(it); continue
        it = dict(it, total=total, start=0, end=total)
        ch = []
        for c in it.get("chapters", []):
            if c.get("scene") is not None and c["scene"] not in starts:
                continue          # chapter's scene was rejected
            t = starts.get(c.get("scene"), 0) + float(c.get("at", 0))
            ch.append({"t": t, "label": c.get("label", "")})
        it["chapters_abs"] = ch
        out.append(it)
        for i, c in enumerate(ch):
            if c["label"]:
                out.append({"type": "title", "text": f"{i + 1}/{len(ch)}  {c['label']}", "style": "Label", "anim": "slide",
                            "start": c["t"] + 0.05, "end": min(total, c["t"] + 1.8), "y": 330})
    return out


def song_note(plan):
    s = plan.get("audio", {}).get("instagram_song")
    if not s:
        return ""
    return (f"🎵 Add in Instagram app: \"{s.get('title')}\" — {s.get('artist')}\n"
            f"   Start the song at {s.get('start', '0:00')} ({s.get('why', '')})")


def make_cover(video, out, t=1.0, text=""):
    raw = util.tmp(".png")
    util.ff("-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", raw)
    im = Image.open(raw).convert("RGB").resize((config.W, config.H))
    if text:
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(str(config.FONTS / "Anton-Regular.ttf"), 150)
        s = config.SAFE
        y = s["top"] + 300
        for line in text.split("\n"):
            w = d.textlength(line, font=f)
            d.text(((config.W - w) / 2, y), line, font=f, fill=(255, 229, 0), stroke_width=10, stroke_fill=(0, 0, 0))
            y += 170
    im.save(out, quality=92)
    return out
