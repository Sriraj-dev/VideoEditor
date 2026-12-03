"""Timeline renderer. An edit is a list of segments (from an edit.json) -> one 9:16 video.

Segment keys (times in seconds):
  src, in, out                 source clip and range (src relative to project root or absolute)
  speed: 1.0                   constant speed, or
  ramp: [[a, b, speed], ...]   speed ramp in source time (e.g. slow-mo in the middle)
  audio: keep | mute | duck    mute = drop camera sound (wind/engine)
  focus_x: 0..1 | null         horizontal subject position for 9:16 crop (null = auto face)
  punch: [[t, dur, amount]]    punch-in zoom (amount 0.15 = 15%), t relative to segment output
  shake: [[t, dur, px]]        camera shake
  bw: "all" | [[t, dur]]       black & white snap
  freeze: {dur, style}         freeze last frame: style plain | bw | polaroid
  transition: {type, dur}      transition INTO this segment: cut | flash | fade | fadeblack | whip | zoom | slide | pixel
  fit: fill | blur             blur = show the WHOLE frame (e.g. landscape screen recording) over a blurred copy
  zoom: [[t, dur, cx, cy, scale]]  smooth zoom into a spot (cx, cy = 0..1 of the picture), e.g. a button
                               on a screen recording; t relative to segment output, eases in/out
  layout: full | split | pip   how the speaker shares the screen with a graphic (Manim/3D clip):
    split  graphic on one half (1080x960), speaker's face on the other half
    pip    graphic full screen (1080x1920), speaker's face in a round bubble
  graphic: path                the graphic clip (opaque mp4/mov); plays from graphic_in, holds its last frame
  graphic_in: 0                start offset inside the graphic clip (s)
  graphic_pos: top | bottom    split only: where the graphic goes (default top)
  face_y: 0..1 | null          vertical face position in the shot (null = auto detect)
  face_zoom: 1.0               split only: zoom into the speaker half (1.2 = tighter on the face)
  pip_pos: br | bl | tr | tl   pip only: bubble corner (default br)
  pip_size: 360                pip only: bubble diameter in px
  pip_progress: true           pip only: ST2 ring around the bubble fills with the whole video's progress
  divider: line | runner | snake | plane | dots   split / same_world / living / notes_beside: ST3 living divider
  end_fx: vanish | vanish_card cut-out layouts only: EN1 speaker breaks into particles after the last frame;
                               vanish_card = the dots gather into a follow card (keys in cutout.py)
  layout: same_world | inside | word_behind | framed_card | notes_beside | living
                               cut-out layouts (room removed, Brand Kit/layouts L5-L10): keys in cutout.py
"""
import json
from pathlib import Path

from . import config, cutout, stfx, util
from .faces import subject_center_x, subject_center_y

XFADE = {"flash": "fadewhite", "fade": "fade", "fadeblack": "fadeblack", "whip": "smoothleft",
         "zoom": "zoomin", "slide": "slideup", "pixel": "pixelize", "circle": "circleopen", "wipe": "wipeleft"}


def _src(p):
    p = Path(p)
    return p if p.is_absolute() else config.ROOT / p


def _atempo(speed):
    """atempo only takes 0.5..2 per filter; chain for other values."""
    out, s = [], speed
    while s > 2.0:
        out.append("atempo=2.0"); s /= 2
    while s < 0.5:
        out.append("atempo=0.5"); s /= 0.5
    out.append(f"atempo={s:.4f}")
    return ",".join(out)


def _windows(items, kind):
    """Build an ffmpeg expression that is 0..1 inside effect windows (smooth in/out)."""
    terms = []
    for it in items:
        t, d = it[0], it[1]
        ramp = min(0.12, d / 3)
        if kind == "punch":
            amt = it[2] if len(it) > 2 else 0.15
            # ease in over `ramp`, hold, ease out
            terms.append(f"{amt}*clip(min((T-{t})/{ramp},({t + d}-T)/{ramp}),0,1)")
    return "+".join(terms) if terms else "0"


def _ease_terms(zooms, T):
    """Per zoom window: smoothstep 0..1 weight (ease in 0.35 s, hold, ease out 0.35 s)."""
    out = []
    for z in zooms:
        t, d = float(z[0]), float(z[1])
        r = min(0.35, d / 3)
        e = f"clip(min(({T}-{t})/{r},({t + d}-{T})/{r}),0,1)"
        out.append((f"({e})*({e})*(3-2*({e}))", z))
    return out


def zoom_filter(zooms, ow, oh):
    """zoompan that glides to (cx, cy) at `scale` inside each window. Input should be 2x for smooth motion."""
    T = f"(in/{config.FPS})"
    terms = _ease_terms(zooms, T)
    z = "1+" + "+".join(f"{(float(zz[4]) - 1):.4f}*{e}" for e, zz in terms)
    cx = "0.5+" + "+".join(f"{(float(zz[2]) - 0.5):.4f}*{e}" for e, zz in terms)
    cy = "0.5+" + "+".join(f"{(float(zz[3]) - 0.5):.4f}*{e}" for e, zz in terms)
    x = f"max(0,min(({cx})*iw-iw/zoom/2,iw-iw/zoom))"
    y = f"max(0,min(({cy})*ih-ih/zoom/2,ih-ih/zoom))"
    return f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={ow}x{oh}:fps={config.FPS}"


def segment_filters(seg, info, preview=False, tag=""):
    s = config.PREVIEW_SCALE if preview else 1
    W, H = int(config.W * s) // 2 * 2, int(config.H * s) // 2 * 2
    f = []
    # 1) reframe to 9:16 around the subject
    iw, ih = info["width"], info["height"]
    zooms = seg.get("zoom") or []
    if seg.get("fit") == "blur":
        # whole picture visible (screen recordings, landscape b-roll) over a dark blurred copy of itself
        fh = min(H, int(round(W * ih / iw / 2) * 2)); fw = W if fh < H else int(round(H * iw / ih / 2) * 2)
        fg = f"scale={fw * 2}:{fh * 2},setsar=1,fps={config.FPS}," + zoom_filter(zooms, fw, fh) if zooms \
            else f"scale={fw}:{fh},setsar=1"
        f.append(f"fps={config.FPS},split[bgs{tag}][fgs{tag}];[bgs{tag}]scale={W // 4}:{H // 4}:force_original_aspect_ratio=increase,"
                 f"crop={W // 4}:{H // 4},boxblur=12:2,eq=brightness=-0.18:saturation=0.8,scale={W}:{H},setsar=1[bgb{tag}];"
                 f"[fgs{tag}]{fg}[fgz{tag}];[bgb{tag}][fgz{tag}]overlay=(W-w)/2:(H-h)/2")
        zooms = []
    elif iw / ih > config.W / config.H + 0.01:
        fx = seg.get("focus_x")
        if fx is None:
            fx = seg["_auto_focus"]
        sh = H
        sw = int(round(iw * H / ih / 2) * 2)
        x = int(min(max(fx * sw - W / 2, 0), sw - W))
        f.append(f"scale={sw}:{sh},crop={W}:{H}:{x}:0")
    else:
        f.append(f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}")
    f.append(f"setsar=1,fps={config.FPS}")
    if zooms:                       # zoom on a normal 9:16 shot (e.g. phone screen recording)
        f.append(f"scale={W * 2}:{H * 2}," + zoom_filter(zooms, W, H))
    # 2) punch-in zooms (zoompan per frame, d=1 keeps timing)
    if seg.get("punch"):
        z = _windows(seg["punch"], "punch").replace("T", "(in/" + str(config.FPS) + ")")
        f.append(f"zoompan=z='1+{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={config.FPS}")
    # 3) shake: overscan crop with jitter inside windows
    if seg.get("shake"):
        amp = max(x[2] if len(x) > 2 else 18 for x in seg["shake"])
        on = "+".join(f"between(t,{a},{a + d})" for a, d, *_ in seg["shake"])
        pad = int(amp * 2 * s) + 2
        f.append(f"scale={W + pad * 2}:{H + pad * 2},"
                 f"crop={W}:{H}:x='{pad}+({on})*{amp * s}*sin(t*83)':y='{pad}+({on})*{amp * s}*cos(t*67)'")
    # 4) black & white
    bw = seg.get("bw")
    if bw == "all":
        f.append("hue=s=0")
    elif bw:
        on = "+".join(f"between(t,{a},{a + d})" for a, d in bw)
        f.append(f"hue=s='if({on},0,1)'")
    return ",".join(f), W, H


def render_segment(seg, out, preview=False):
    src = _src(seg["src"])
    info = util.video_info(src)
    if "_auto_focus" not in seg:
        seg["_auto_focus"] = subject_center_x(src) if info["width"] / info["height"] > 0.6 else 0.5
    a, b = float(seg.get("in", 0)), float(seg.get("out", info["duration"]))
    ramp = seg.get("ramp") or [[a, b, float(seg.get("speed", 1.0))]]
    audio_mode = seg.get("audio", "keep")
    has_a = info["has_audio"] and audio_mode != "mute"
    fc, vl, al = [], [], []
    extra = []
    is_cut = seg.get("layout") in cutout.LAYOUTS
    if is_cut:     # person mask for the whole source range, trimmed/sped like the video below
        extra += ["-i", str(cutout.mask_video(src, min(r[0] for r in ramp), max(r[1] for r in ramp)))]
        m0 = min(r[0] for r in ramp)
    for i, (ra, rb, sp) in enumerate(ramp):
        fc.append(f"[0:v]trim={ra:.3f}:{rb:.3f},setpts=(PTS-STARTPTS)/{sp}[pv{i}]")
        vl.append(f"[pv{i}]")
        if is_cut:
            fc.append(f"[1:v]trim=start={ra - m0:.3f}:end={rb - m0:.3f},setpts=(PTS-STARTPTS)/{sp}[mv{i}]")
        dur_out = (rb - ra) / sp
        if has_a and not (audio_mode == "ramp_mute" and sp != 1):
            fc.append(f"[0:a]atrim={ra:.3f}:{rb:.3f},asetpts=PTS-STARTPTS,{_atempo(sp)},"
                      f"aformat=sample_rates=48000:channel_layouts=stereo[pa{i}]")
        else:
            fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{dur_out:.3f}[pa{i}]")
        al.append(f"[pa{i}]")
    n = len(ramp)
    inter = "".join(v + a_ for v, a_ in zip(vl, al))
    fc.append(f"{inter}concat=n={n}:v=1:a=1[cv][ca]")
    if is_cut:
        fc.append("".join(f"[mv{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[cm]")
    vf, W, H = segment_filters(seg, info, preview)
    # split_crop "wide": landscape footage -> fill the speaker half straight from the source (full height),
    # instead of cropping the 9:16 frame again (much less zoom on webcam/landscape recordings)
    seg["_raw_split"] = (seg.get("layout") == "split" and seg.get("split_crop") == "wide"
                         and info["width"] / info["height"] > 1.2)
    fc.append(f"[cv]{'null' if seg['_raw_split'] or is_cut else vf}[sv]")
    vout, aout = "[sv]", "[ca]"
    if seg.get("layout") in ("split", "pip"):
        seg_len = sum((rb - ra) / sp for ra, rb, sp in ramp)
        vout = _layout(seg, src, info, a, b, seg_len, W, H, fc, extra, preview)
    elif is_cut:
        seg_len = sum((rb - ra) / sp for ra, rb, sp in ramp)
        seg["_ramp"] = ramp
        vout = cutout.compose(seg, info, seg_len, W, H, fc, extra, src)
        if seg.get("end_fx") in ("vanish", "vanish_card"):   # EN1: silence for the vanish + its sounds
            vd = stfx.vanish_len(seg); tv = seg_len
            snd = [(seg.get("vanish_sound", "vanish_sand"), 0.0, 0.6)]
            if seg["end_fx"] == "vanish_card":
                cs = seg.get("card_sound", "card_ding")              # card_ding | card_swell | card_soft | card_pop | none
                if cs != "none":
                    snd.append((cs, stfx.CARD_T["pop"] - (0.35 if cs == "card_swell" else 0.0), 0.55))
                snd.append(("tap", stfx.CARD_T["tap"], 0.5))
            labs = []
            for k, (nm, at, vol) in enumerate(snd):
                wi = 1 + extra.count("-i"); extra += ["-i", str(config.BRAND / "sfx" / f"{nm}.wav")]
                ms = int((tv + at) * 1000)
                fc.append(f"[{wi}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[vs{k}]")
                labs.append(f"[vs{k}]")
            fc.append(f"{aout}apad=pad_dur={vd:.3f}[cpd];[cpd]{''.join(labs)}amix=inputs={len(labs) + 1}:duration=first:normalize=0[cam]")
            aout = "[cam]"; seg_len += vd
    fr = seg.get("freeze")
    if fr:
        d = float(fr.get("dur", 1.0))
        style = fr.get("style", "plain")
        fc.append(f"{vout}split[m][last]")
        seg_len = sum((rb - ra) / sp for ra, rb, sp in ramp)
        frz = (f"[last]tpad=stop_mode=clone:stop_duration={d + 0.1:.3f},"
               f"trim=start={seg_len:.3f}:duration={d:.3f},setpts=PTS-STARTPTS")
        if style in ("bw", "polaroid"):
            frz += ",hue=s=0" if style == "bw" else ",eq=saturation=0.85:contrast=1.05"
        fc.append(frz + "[fz0]")
        if style == "polaroid":
            pw = int(W * 0.78) // 2 * 2
            fc.append("[fz0]split[bg][fg]")
            fc.append(f"[bg]boxblur=20:2,eq=brightness=-0.12[bgb]")
            fc.append(f"[fg]scale={pw}:-2,pad=iw+{int(36 * W / 1080)}:ih+{int(150 * W / 1080)}:"
                      f"{int(18 * W / 1080)}:{int(18 * W / 1080)}:color=0xF6F2E8,format=rgba,"
                      f"rotate=-0.06:c=none:ow=rotw(-0.06):oh=roth(-0.06)[pol]")
            fc.append("[bgb][pol]overlay=(W-w)/2:(H-h)/2-40:format=auto,format=yuv420p[fz]")
        else:
            fc.append("[fz0]null[fz]")
        fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{d:.3f}[fza]")
        fc.append(f"[m]{aout}[fz][fza]concat=n=2:v=1:a=1[fv][fa]")
        vout, aout = "[fv]", "[fa]"
    fc.append(f"{vout}format=yuv420p[ov]")
    util.ff("-i", src, *extra, "-filter_complex", ";".join(fc), "-map", "[ov]", "-map", aout,
            "-c:v", "libx264", "-preset", "veryfast" if preview else "medium", "-crf", "16",
            "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", util.guard_raw(out))
    return out


def _bubble_pngs(d, ring, color):
    """Circle alpha mask (d x d) and a ring disc (d+2*ring) for the face bubble, cached in scratch."""
    from PIL import Image, ImageDraw
    (config.SCRATCH / "misc").mkdir(parents=True, exist_ok=True)
    m = str(config.SCRATCH / "misc" / f"_bubble_mask_{d}.png")
    r = str(config.SCRATCH / "misc" / f"_bubble_ring_{d}_{ring}_{color.strip('#')}.png")
    if not Path(m).exists():
        big = Image.new("L", (d * 4, d * 4), 0)
        ImageDraw.Draw(big).ellipse([0, 0, d * 4 - 1, d * 4 - 1], fill=255)
        big.resize((d, d), Image.LANCZOS).save(m)
    if not Path(r).exists():
        D = d + 2 * ring
        big = Image.new("RGBA", (D * 4, D * 4), (0, 0, 0, 0))
        ImageDraw.Draw(big).ellipse([0, 0, D * 4 - 1, D * 4 - 1], fill=color)
        big.resize((D, D), Image.LANCZOS).save(r)
    return m, r


def _divider(seg, top, bot, band, W, s, seg_len, fc, extra):
    """Stack graphic + speaker halves with the divider: a yellow line, or ST3 living dots."""
    if seg.get("divider") in stfx.DIVIDERS:
        dv, h = stfx.divider_clip(seg["divider"], W, s, float(seg.get("_t0", 0)), seg_len, float(seg.get("_total", seg_len)))
        idx = 1 + extra.count("-i"); extra += ["-i", str(dv)]
        fc.append(f"{top}{bot}vstack=inputs=2[stk];[{idx}:v]format=rgba[dvd];[stk][dvd]overlay=0:{band - h // 2}:eof_action=pass[lay]")
        return "[lay]"
    line = max(2, int(6 * s))
    fc.append(f"{top}{bot}vstack=inputs=2,drawbox=x=0:y={band - line // 2}:w={W}:h={line}:color=0xFFE500@1:t=fill[lay]")
    return "[lay]"


def _layout(seg, src, info, a, b, seg_len, W, H, fc, extra, preview):
    """Combine the speaker shot [sv] with a graphic clip: split screen or face bubble. Returns the new video label."""
    lay = seg["layout"]
    s = W / config.W
    extra += ["-i", str(_src(seg["graphic"]))]
    gi = float(seg.get("graphic_in", 0))
    gW, gH = (W, H // 2 // 2 * 2) if lay == "split" else (W, H)
    fc.append(f"[1:v]trim=start={gi:.3f},setpts=PTS-STARTPTS,fps={config.FPS},scale={gW}:{gH}:force_original_aspect_ratio=increase,"
              f"crop={gW}:{gH},setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration={seg_len + 1:.3f},trim=duration={seg_len:.3f}[gfx]")
    fy = seg.get("face_y")
    if fy is None:
        fy = subject_center_y(src, a, b)
    if lay == "split" and seg.get("_raw_split"):
        band = gH
        z = max(1.0, float(seg.get("face_zoom", 1.0)))
        sh = int(band * z) // 2 * 2
        sw = int(info["width"] * sh / info["height"]) // 2 * 2
        fx = seg.get("focus_x", seg.get("_auto_focus", 0.5))
        x0 = int(min(max(fx * sw - W / 2, 0), sw - W))
        y0 = int(min(max(fy * sh - band * 0.45, 0), sh - band))
        fc.append(f"[sv]fps={config.FPS},scale={sw}:{sh},crop={W}:{band}:{x0}:{y0},setsar=1[fb]")
        top, bot = ("[gfx]", "[fb]") if seg.get("graphic_pos", "top") == "top" else ("[fb]", "[gfx]")
        return _divider(seg, top, bot, band, W, s, seg_len, fc, extra)
    if lay == "split":
        band = gH
        z = float(seg.get("face_zoom", 1.0))
        cw, ch = int(W / z) // 2 * 2, int(band / z) // 2 * 2
        y0 = int(min(max(fy * H - ch * 0.42, 0), H - ch))      # face a bit above the middle of its half
        fc.append(f"[sv]crop={cw}:{ch}:{(W - cw) // 2}:{y0},scale={W}:{band},setsar=1[fb]")
        top, bot = ("[gfx]", "[fb]") if seg.get("graphic_pos", "top") == "top" else ("[fb]", "[gfx]")
        return _divider(seg, top, bot, band, W, s, seg_len, fc, extra)
    # pip: round face bubble over a full-screen graphic
    d = int(seg.get("pip_size", 360) * s) // 2 * 2
    ring = max(2, int(8 * s))
    side = int(W * 0.62) // 2 * 2                                  # head + shoulders
    cy = int(min(max(fy * H - side * 0.45, 0), H - side))
    mask, ringpng = _bubble_pngs(d, ring, "#FFE500")
    extra += ["-loop", "1", "-i", mask, "-loop", "1", "-i", ringpng]
    m = int(60 * s)
    pos = seg.get("pip_pos", "br")
    x = W - d - m - ring if pos[1] == "r" else m + ring
    y = int(H - d - 470 * s) if pos[0] == "b" else int(300 * s)   # clear of Instagram's top/bottom UI
    fc.append(f"[sv]crop={side}:{side}:{(W - side) // 2}:{cy},scale={d}:{d},setsar=1,format=rgba[fsq];"
              f"[2:v]format=gray,scale={d}:{d}[msk];[fsq][msk]alphamerge[fbub];[3:v]format=rgba[ring]")
    if seg.get("pip_progress"):     # ST2: the ring fills up with the whole video's progress
        pr = max(ring, int(16 * s))
        rv = stfx.ring_video(d, pr, float(seg.get("_t0", 0)), float(seg.get("_total", seg_len)), seg_len,
                             seg.get("pip_ring_color", "#FFE500"))
        ri = 1 + extra.count("-i"); extra += ["-i", str(rv)]
        fc.append(f"[ring]trim=end_frame=1,nullsink;[{ri}:v]format=rgba[pring];"
                  f"[gfx][pring]overlay={x - pr}:{y - pr}:eof_action=pass[g1];[g1][fbub]overlay={x}:{y}:shortest=1,format=yuv420p[lay]")
        return "[lay]"
    fc.append(f"[gfx][ring]overlay={x - ring}:{y - ring}:shortest=1[g1];[g1][fbub]overlay={x}:{y}:shortest=1,format=yuv420p[lay]")
    return "[lay]"


def join(parts, transitions, out, preview=False):
    """Join rendered segments. transitions[i] = transition INTO part i (i>=1)."""
    durs = [util.duration(p) for p in parts]
    args = []
    for p in parts:
        args += ["-i", p]
    # same timebase / format everywhere, otherwise xfade refuses to link
    fc = [f"[{i}:v]setpts=PTS-STARTPTS,fps={config.FPS},format=yuv420p,settb=AVTB[in{i}];"
          f"[{i}:a]aresample=48000,asetpts=PTS-STARTPTS[ia{i}]" for i in range(len(parts))]
    v, a, L = "[in0]", "[ia0]", durs[0]
    for i in range(1, len(parts)):
        tr = transitions[i] or {"type": "cut"}
        typ, d = tr.get("type", "cut"), float(tr.get("dur", 0.3))
        if typ == "cut" or typ not in XFADE:
            fc.append(f"{v}{a}[in{i}][ia{i}]concat=n=2:v=1:a=1[vc{i}][a{i}];[vc{i}]settb=AVTB[v{i}]")
            L += durs[i]
        else:
            d = min(d, durs[i] / 2, L / 2)
            fc.append(f"{v}[in{i}]xfade=transition={XFADE[typ]}:duration={d:.3f}:offset={L - d:.3f},settb=AVTB[v{i}]")
            fc.append(f"{a}[ia{i}]acrossfade=d={d:.3f}[a{i}]")
            L += durs[i] - d
        v, a = f"[v{i}]", f"[a{i}]"
    if len(parts) == 1:
        util.ff("-i", parts[0], "-c", "copy", out)
        return out
    fc.append(f"{v}fps={config.FPS}[vfinal]")          # constant 30 fps, no dropped frames at joins
    v = "[vfinal]"
    util.ff(*args, "-filter_complex", ";".join(fc), "-map", v, "-map", a, "-c:v", "libx264",
            "-preset", "veryfast" if preview else "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            "-c:a", "pcm_s16le", util.guard_raw(out))
    return out


def _seg_len(seg):
    a = float(seg.get("in", 0))
    b = float(seg["out"]) if "out" in seg else util.video_info(_src(seg["src"]))["duration"]
    ramp = seg.get("ramp") or [[a, b, float(seg.get("speed", 1.0))]]
    van = stfx.vanish_len(seg) if seg.get("end_fx") in ("vanish", "vanish_card") and seg.get("layout") in cutout.LAYOUTS else 0
    return sum((rb - ra) / sp for ra, rb, sp in ramp) + float((seg.get("freeze") or {}).get("dur", 0)) + van


def render(segments, out, preview=False, project="misc"):
    work = util.tmpdir("segments", project)
    parts = []
    lens = [_seg_len(sg) for sg in segments]
    for i, seg in enumerate(segments):         # where each scene starts in the whole video (ST2 ring, ST3 dots)
        seg["_t0"], seg["_total"] = sum(lens[:i]), sum(lens)
    for i, seg in enumerate(segments):
        p = work / f"seg{i:03d}.mov"
        render_segment(seg, p, preview)
        parts.append(p)
    return join(parts, [s.get("transition") for s in segments], out, preview)


def load_edit(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
