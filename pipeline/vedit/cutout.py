"""Cut-out layouts (Brand Kit/layouts L5-L10): the speaker's room is removed and they're placed on a new background.

Person masks come from Apple Vision person segmentation (built into macOS, no download):
pipeline/tools/person_cutout.swift is compiled once into the scratch dir. Masks are cached per (source, in, out).

Scene keys (edit.json) for these layouts:
  layout: same_world | inside | word_behind | framed_card | notes_beside | living
    same_world    L5  graphic top half, you on the bottom half over a background (no room, no divider)
    inside        L6  graphic full screen, you standing inside it (person_pos br | bl | center)
    word_behind   L7  like same_world + a huge word behind your head (behind_text)
    framed_card   L8  background page, graphic in a rounded card at the top, you below
    notes_beside  L9  graphic top; bottom half: handwritten notes left, you right (notes: ["line", ...])
    living        L10 like same_world, but the background moves (default aurora)
  cut_bg: dots | dark | paper | ruled | slate | blueprint | aurora | pencils | particles | <image/video path>
  cut_rim: auto | glow | white | none      auto = white outline + soft shadow on light bgs, glow on dark
  cut_glow: "#4DA3FF"                     glow colour (dark bgs)
  person_scale: 0.30                      inside: person height as a share of the screen height
  graphic_y: 0.36                         inside: vertical centre of a non-9:16 graphic (share of the screen height)
  person_pos: br | bl | center            where your face sits horizontally
  face_zoom: 1.0                          same_world / word_behind / living: person size vs the bottom half
  behind_text: "AIRDROP"                  word_behind (also allowed on same_world / living)
  behind_color: "#FFFFFF@0.22"
  notes: ["Bluetooth = find", ...]        notes_beside (first line gets the highlighter)
  divider: runner | snake | plane | dots   same_world / word_behind / living / notes_beside: ST3 living divider
  end_fx: vanish | vanish_card            EN1: speaker blows away as particles after the last frame (+ sound);
                                          vanish_card: the dots then gather into a follow card (DP, name, Follow)
  vanish_sound: vanish_sand               Brand Kit/sfx name: vanish_sand | vanish_chime (creator's picks) | vanish_sparkle
  card_sound: card_ding                   sound as the card appears: card_ding (1st choice) | card_soft (2nd, A/B after
                                          a few videos) | card_swell (3rd) | card_pop (rejected) | none
  card_name / card_handle / card_dp       follow card text and DP image (default DP = cut from the speaker's head)
"""
import hashlib
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import config, stfx, util

LAYOUTS = ("same_world", "inside", "word_behind", "framed_card", "notes_beside", "living")
LIGHT_BGS = {"paper", "ruled", "pencils"}
FONTS = config.ENGINES / "remotion" / "public"
CACHE = config.SCRATCH / "cutout"
LOOP = 12.0          # animated backgrounds loop seamlessly every 12 s


# ---------------------------------------------------------------- masks
def _binary():
    src = config.ROOT / "pipeline" / "tools" / "person_cutout.swift"
    out = config.SCRATCH / "bin" / "person_cutout"
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["swiftc", "-O", str(src), "-o", str(out)], check=True, capture_output=True)
    return out


def mask_video(src, a, b):
    """Grayscale (white = person) mask video for src[a:b] at config.FPS, frame k = time a + k/FPS. Cached."""
    import numpy as np
    from PIL import Image
    src = Path(src)
    key = hashlib.sha1(f"{src.resolve()}|{src.stat().st_mtime}|{a:.3f}|{b:.3f}".encode()).hexdigest()[:16]
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / f"{src.stem}_{key}_mask.mkv"
    if out.exists():
        return out
    tmp = Path(tempfile.mkdtemp(dir=CACHE))
    try:
        (tmp / "f").mkdir(); (tmp / "m").mkdir()
        util.ff("-ss", f"{a:.3f}", "-i", str(src), "-t", f"{b - a:.3f}", "-vf", f"fps={config.FPS}", str(tmp / "f" / "%05d.png"))
        subprocess.run([str(_binary()), str(tmp / "f"), str(tmp / "m")], check=True, capture_output=True)
        names = sorted(p.name for p in (tmp / "m").glob("*.png"))
        ms = [np.asarray(Image.open(tmp / "m" / n).convert("L"), dtype=np.float32) for n in names]
        w, h = ms[0].shape[1], ms[0].shape[0]
        p = subprocess.Popen([util.FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray",
                              "-s", f"{w}x{h}", "-r", str(config.FPS), "-i", "-", "-c:v", "ffv1", "-pix_fmt", "gray", str(out)],
                             stdin=subprocess.PIPE)
        for i in range(len(ms)):     # smooth over 3 frames so the edges don't flicker
            m = ms[max(0, i - 1)] * .15 + ms[i] * .7 + ms[min(len(ms) - 1, i + 1)] * .15
            p.stdin.write(m.astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


# ---------------------------------------------------------------- backgrounds
def _dots(w, h, base=(14, 14, 18), dot=(40, 40, 52), glow=(30, 70, 190)):
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGB", (w, h), base); d = ImageDraw.Draw(im); g = max(20, w // 27)
    for x in range(g // 2, w, g):
        for y in range(g // 2, h, g):
            d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=dot)
    if glow:     # soft colour glow behind where the speaker stands
        import numpy as np
        gl = Image.new("RGB", (w, h), (0, 0, 0))
        ImageDraw.Draw(gl).ellipse([w * .15, h * .5, w * .85, h * 1.05], fill=glow)
        soft = np.asarray(gl.filter(ImageFilter.GaussianBlur(w // 6)), dtype=float)
        im = Image.fromarray(np.clip(np.asarray(im, dtype=float) + soft * .45, 0, 255).astype("uint8"))
    return im


def _static(name, w, h):
    from PIL import Image, ImageDraw
    import numpy as np
    if name == "dots":
        return _dots(w, h)
    if name == "dark":
        return Image.new("RGB", (w, h), (14, 14, 18))
    if name == "paper":      # theme C cream studio: light centre, darker edges
        yy, xx = np.mgrid[0:h, 0:w]
        r = np.sqrt(((xx - w / 2) / (w * .75)) ** 2 + ((yy - h * .42) / (h * .75)) ** 2).clip(0, 1)[..., None]
        a, b = np.array([247, 244, 238]), np.array([221, 213, 199])
        return Image.fromarray((a * (1 - r) + b * r).astype("uint8"))
    if name == "ruled":      # theme H white page with faint lines
        im = Image.new("RGB", (w, h), (250, 250, 252)); d = ImageDraw.Draw(im); g = max(30, w // 19)
        for y in range(0, h, g):
            d.line([0, y, w, y], fill=(226, 230, 240), width=2)
        return im
    if name == "slate":      # theme G2 night notebook
        im = Image.new("RGB", (w, h), (32, 36, 44)); d = ImageDraw.Draw(im); g = max(30, w // 18)
        for y in range(0, h, g):
            d.line([0, y, w, y], fill=(52, 58, 70), width=2)
        d.line([int(w * .083), 0, int(w * .083), h], fill=(150, 70, 70), width=3)
        return im
    if name == "blueprint":  # theme B
        im = Image.new("RGB", (w, h), (10, 25, 60)); d = ImageDraw.Draw(im); g = max(30, w // 18)
        for x in range(0, w, g):
            d.line([x, 0, x, h], fill=(25, 50, 100), width=1)
        for y in range(0, h, g):
            d.line([0, y, w, y], fill=(25, 50, 100), width=1)
        return im
    raise ValueError(f"unknown cut_bg '{name}'")


def _sprites(s):
    """Pencils and small notebooks (RGBA) for the 'pencils' background."""
    from PIL import Image, ImageDraw, ImageFilter
    out = []
    def pencil(body, L=int(300 * s), T=int(34 * s)):
        im = Image.new("RGBA", (L + 20, T + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y0 = 10
        d.rectangle([10, y0, 10 + int(L * .1), y0 + T], fill=(240, 150, 160))                      # eraser
        d.rectangle([10 + int(L * .1), y0, 10 + int(L * .15), y0 + T], fill=(190, 190, 195))      # metal band
        d.rectangle([10 + int(L * .15), y0, 10 + int(L * .8), y0 + T], fill=body)                 # body
        d.line([10 + int(L * .15), y0 + T // 2, 10 + int(L * .8), y0 + T // 2], fill=tuple(int(c * .88) for c in body), width=2)
        d.polygon([(10 + int(L * .8), y0), (10 + L, y0 + T // 2), (10 + int(L * .8), y0 + T)], fill=(235, 200, 150))  # wood
        d.polygon([(10 + int(L * .94), y0 + T * .35), (10 + L, y0 + T // 2), (10 + int(L * .94), y0 + T * .65)], fill=(60, 60, 64))
        return im
    def notebook(cover, W_=int(170 * s), H_=int(220 * s)):
        im = Image.new("RGBA", (W_ + 20, H_ + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([10, 10, 10 + W_, 10 + H_], radius=int(12 * s), fill=cover)
        d.rounded_rectangle([10 + int(W_ * .2), 10 + int(H_ * .15), 10 + int(W_ * .85), 10 + int(H_ * .32)], radius=6, fill=(255, 255, 255, 230))
        for k in range(5):
            y = 10 + int(H_ * .08) + k * int(H_ * .2)
            d.ellipse([4, y, 16, y + 12], fill=(200, 200, 205))
        return im
    def paper(W_=int(160 * s), H_=int(200 * s)):
        im = Image.new("RGBA", (W_ + 20, H_ + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([10, 10, 10 + W_, 10 + H_], fill=(255, 255, 255))
        for y in range(10 + int(H_ * .15), 10 + H_, int(H_ * .1)):
            d.line([20, y, W_, y], fill=(200, 215, 240), width=2)
        return im
    for spr in (pencil((255, 200, 40)), pencil((70, 130, 230)), pencil((230, 80, 70)), notebook((60, 90, 200)),
                notebook((240, 120, 60)), paper(), pencil((255, 200, 40)), notebook((40, 160, 120)), paper()):
        sh = Image.new("RGBA", spr.size, (0, 0, 0, 0)); sh.putalpha(spr.getchannel("A").point(lambda v: v * .22))
        sh = sh.filter(ImageFilter.GaussianBlur(8 * s))
        c = Image.new("RGBA", (spr.width + 30, spr.height + 30), (0, 0, 0, 0)); c.alpha_composite(sh, (14, 18)); c.alpha_composite(spr, (0, 0))
        out.append(c)
    return out


def _animated(name, w, h):
    """12 s seamless loop as mp4 (cached)."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    out = CACHE / f"bg_{name}_{w}x{h}.mp4"
    if out.exists():
        return out
    CACHE.mkdir(parents=True, exist_ok=True)
    n = int(LOOP * config.FPS)
    lw, lh = (w // 4, h // 4) if name == "aurora" else (w, h)
    p = subprocess.Popen([util.FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{lw}x{lh}", "-r", str(config.FPS), "-i", "-", "-vf", f"scale={w}:{h}:flags=bicubic",
                          "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    TAU = 2 * math.pi
    rng = np.random.default_rng(7)
    if name == "pencils":
        spr = _sprites(w / 1080)
        base = _static("paper", w, h).convert("RGBA")
        objs = [dict(s=spr[i % len(spr)], x=rng.uniform(-.05, .95) * w, y0=rng.uniform(0, 1), k=int(rng.integers(1, 3)),
                     r0=rng.uniform(0, 360), ra=rng.uniform(6, 18), blur=(i % 3 == 0)) for i in range(11)]
        for o in objs:
            if o["blur"]:
                o["s"] = o["s"].filter(ImageFilter.GaussianBlur(3))
    if name == "particles":
        pts = [(rng.uniform(0, w), rng.uniform(0, 1), int(rng.integers(1, 3)), rng.uniform(1.5, 4) * w / 1080, rng.uniform(.3, 1))
               for _ in range(70)]
    for f in range(n):
        t = f / config.FPS; ph = TAU * t / LOOP
        if name == "aurora":
            im = Image.new("RGB", (lw, lh), (10, 10, 20)); d = ImageDraw.Draw(im)
            for (cx, cy, r, col, k) in [(.2, .3, .28, (120, 60, 230), 1), (.8, .25, .26, (30, 120, 255), 2),
                                        (.55, .75, .32, (230, 60, 160), 1), (.15, .85, .22, (30, 200, 200), 2)]:
                x = (cx + .12 * math.sin(ph * k + cx * 6)) * lw; y = (cy + .1 * math.cos(ph * k + cy * 5)) * lh; rr = r * lw
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)
            im = im.filter(ImageFilter.GaussianBlur(lw / 7))
        elif name == "pencils":
            im = base.copy()
            for o in objs:
                span = h + 400
                y = (o["y0"] * span - (span / LOOP) * o["k"] * t) % span - 200
                rot = o["r0"] + o["ra"] * math.sin(ph + o["r0"])
                sp = o["s"].rotate(rot, expand=True, resample=Image.BICUBIC)
                im.alpha_composite(sp, (int(o["x"] - sp.width / 2), int(y - sp.height / 2)))
            im = im.convert("RGB")
        elif name == "particles":
            im = Image.new("RGB", (w, h), (12, 12, 20)); d = ImageDraw.Draw(im)
            for (x, y0, k, r, a_) in pts:
                y = (y0 * (h + 40) - (h + 40) / LOOP * k * t) % (h + 40) - 20
                xx = x + 14 * math.sin(ph * k + x)
                c = tuple(int(v * a_) for v in (120, 180, 255))
                d.ellipse([xx - r, y - r, xx + r, y + r], fill=c)
            im = im.filter(ImageFilter.GaussianBlur(1))
        else:
            raise ValueError(f"unknown animated bg '{name}'")
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    return out


def background(spec, w, h):
    """-> (path, is_video, is_light)"""
    if spec in ("aurora", "pencils", "particles"):
        return _animated(spec, w, h), True, spec in LIGHT_BGS
    if spec in ("dots", "dark", "paper", "ruled", "slate", "blueprint"):
        out = CACHE / f"bg_{spec}_{w}x{h}.png"
        if not out.exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            _static(spec, w, h).save(out)
        return out, False, spec in LIGHT_BGS
    p = Path(spec)
    p = p if p.is_absolute() else config.ROOT / p
    vid = p.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv")
    return p, vid, False


# ---------------------------------------------------------------- pngs for card / notes
def _card_pngs(cw, ch, r, s):
    from PIL import Image, ImageDraw, ImageFilter
    m = CACHE / f"card_mask_{cw}x{ch}_{r}.png"; fr = CACHE / f"card_frame_{cw}x{ch}_{r}.png"
    if not m.exists():
        big = Image.new("L", (cw * 2, ch * 2), 0); ImageDraw.Draw(big).rounded_rectangle([0, 0, cw * 2 - 1, ch * 2 - 1], radius=r * 2, fill=255)
        big.resize((cw, ch), Image.LANCZOS).save(m)
        pad = int(60 * s); b = max(4, int(14 * s))
        im = Image.new("RGBA", (cw + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([pad, pad + int(18 * s), pad + cw, pad + ch + int(18 * s)], radius=r, fill=(60, 45, 25, 60))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22 * s)))
        ImageDraw.Draw(im).rounded_rectangle([pad - b, pad - b, pad + cw + b, pad + ch + b], radius=r + b, fill=(255, 255, 255, 255))
        im.save(fr)
    return m, fr, int(60 * s)


def _notes_png(lines, w, h, light, s):
    from PIL import Image, ImageDraw, ImageFont
    key = hashlib.sha1(("|".join(lines) + f"{w}{h}{light}").encode()).hexdigest()[:10]
    out = CACHE / f"notes_{key}.png"
    if out.exists():
        return out
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(str(FONTS / "Caveat[wght].ttf"), int(78 * s))
    ink = (30, 30, 40, 255) if light else (240, 240, 230, 255)
    y = int(40 * s)
    for i, ln in enumerate(lines):
        if i == 0:
            tw = d.textlength(ln, font=f)
            hl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ImageDraw.Draw(hl).rectangle([int(10 * s), y + int(52 * s), int(10 * s + tw + 16 * s), y + int(92 * s)], fill=(255, 229, 0, 120))
            im.alpha_composite(hl)
        d.text((int(18 * s), y), ln, font=f, fill=ink)
        y += int(96 * s)
    im.save(out)
    return out


def _fade_png(w, h, edge=0.2):
    import numpy as np
    from PIL import Image
    out = CACHE / f"fade_{w}x{h}.png"
    if not out.exists():
        y = np.linspace(0, 1, h)
        a = np.clip(np.minimum(y, 1 - y) / edge, 0, 1)
        a = a * a * (3 - 2 * a)
        Image.fromarray(np.repeat((a * 255).astype("uint8")[:, None], w, 1)).save(out)
    return out


# ---------------------------------------------------------------- filter graph
def _vanish_frame(seg, src, seg_len, pw, ph, dur):
    """Speaker frame + mask at the moment the vanish starts, sized pw x ph."""
    from PIL import Image
    ramp = seg["_ramp"]; m0 = min(r[0] for r in ramp)
    t_left = dur; ts = ramp[-1][1]                     # walk back `dur` output-seconds through the ramp
    for ra, rb, sp in reversed(ramp):
        span = (rb - ra) / sp
        if t_left <= span:
            ts = rb - t_left * sp; break
        t_left -= span; ts = ra
    tmp = CACHE / "vanish_tmp"; tmp.mkdir(parents=True, exist_ok=True)
    util.ff("-ss", f"{ts:.3f}", "-i", str(src), "-frames:v", "1", str(tmp / "f.png"))
    util.ff("-ss", f"{max(0, ts - m0):.3f}", "-i", str(mask_video(src, m0, max(r[1] for r in ramp))), "-frames:v", "1", str(tmp / "m.png"))
    f = Image.open(tmp / "f.png").convert("RGB").resize((pw, ph), Image.LANCZOS)
    m = Image.open(tmp / "m.png").convert("L").resize((pw, ph), Image.LANCZOS)
    return f, m


def compose(seg, info, seg_len, W, H, fc, extra, src=None):
    """[sv] = raw speaker frames, [cm] = their mask. Builds the layout and returns the output label."""
    lay = seg["layout"]
    s = W / config.W
    band = H // 2 // 2 * 2
    FPS = config.FPS
    # EN1 vanish happens AFTER the last frame of the scene (the scene gets vanish_dur longer)
    van = seg.get("end_fx") in ("vanish", "vanish_card") and src is not None
    tv = seg_len
    if van:
        seg_len = seg_len + stfx.vanish_len(seg)

    def inp(args):
        idx = 1 + extra.count("-i")
        extra.extend(args)
        return idx

    def even(v):
        return max(2, int(round(v / 2)) * 2)

    # background (full canvas)
    default_bg = {"living": "aurora", "framed_card": "ruled", "notes_beside": "slate"}.get(lay, "dots")
    bgp, bvid, light = background(seg.get("cut_bg") or default_bg, W, H)
    bi = inp(["-stream_loop", "-1", "-i", str(bgp)] if bvid else ["-loop", "1", "-framerate", str(FPS), "-i", str(bgp)])
    fc.append(f"[{bi}:v]fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,format=rgba,"
              f"trim=duration={seg_len:.3f},setpts=PTS-STARTPTS[cbg]")
    cur = "[cbg]"

    # graphic
    if seg.get("graphic"):
        from .timeline import _src
        gi = inp(["-i", str(_src(seg["graphic"]))])
        if lay == "inside":     # fit the whole graphic (a half-canvas clip is not zoomed), centred a bit high
            gi_info = util.video_info(_src(seg["graphic"]))
            gW = W; gH = even(min(H, W * gi_info["height"] / gi_info["width"]))
        elif lay == "framed_card":
            gW = even(W - 2 * 70 * s); gH = even(gW * 960 / 1080)
        else:
            gW, gH = W, band
        fc.append(f"[{gi}:v]trim=start={float(seg.get('graphic_in', 0)):.3f},setpts=PTS-STARTPTS,fps={FPS},"
                  f"scale={gW}:{gH}:force_original_aspect_ratio=increase,crop={gW}:{gH},setsar=1,format=rgba,"
                  f"tpad=stop_mode=clone:stop_duration={seg_len + 1:.3f},trim=duration={seg_len:.3f}[cg]")
        if lay == "framed_card":
            r = int(36 * s)
            mpng, frpng, pad = _card_pngs(gW, gH, r, s)
            mi = inp(["-loop", "1", "-framerate", str(FPS), "-i", str(mpng)])
            fi = inp(["-loop", "1", "-framerate", str(FPS), "-i", str(frpng)])
            cy = int(70 * s)
            fc.append(f"[{mi}:v]format=gray,trim=duration={seg_len:.3f}[cmk];[cg][cmk]alphamerge[cgr];"
                      f"[{fi}:v]format=rgba,trim=duration={seg_len:.3f}[cfr];"
                      f"{cur}[cfr]overlay={(W - gW) // 2 - pad}:{cy - pad}[c1];[c1][cgr]overlay={(W - gW) // 2}:{cy}[c2]")
            cur = "[c2]"; card_bottom = cy + gH + int(30 * s)
        elif lay == "inside" and gH < H:     # soft-fade the graphic's top/bottom edges into the background
            gy = int(min(max(H * float(seg.get("graphic_y", 0.36)) - gH / 2, 0), H - gH))
            fi = inp(["-loop", "1", "-framerate", str(FPS), "-i", str(_fade_png(gW, gH))])
            fc.append(f"[{fi}:v]format=gray,trim=duration={seg_len:.3f}[cfm];[cg][cfm]alphamerge[cgf];{cur}[cgf]overlay=0:{gy}[c1]")
            cur = "[c1]"
        else:
            fc.append(f"{cur}[cg]overlay=0:0[c1]"); cur = "[c1]"

    # big word behind the person
    txt = seg.get("behind_text")
    if txt:
        fs = int(seg.get("behind_size", 330) * s)
        col = seg.get("behind_color", "0x111111@0.10" if light else "0xFFFFFF@0.22").replace("#", "0x")
        safe = str(txt).replace("\\", "").replace("'", "").replace(":", "")
        ty = band + int(80 * s) if lay != "inside" else int(H * .55)
        fc.append(f"{cur}drawtext=fontfile='{FONTS / 'Anton-Regular.ttf'}':text='{safe}':fontsize={fs}:fontcolor={col}:"
                  f"x=(w-text_w)/2:y={ty}[ct]")
        cur = "[ct]"

    # notes
    if lay == "notes_beside":
        npng = _notes_png(seg.get("notes") or [], int(W * .48), H - band, light, s)
        ni = inp(["-loop", "1", "-framerate", str(FPS), "-i", str(npng)])
        fc.append(f"[{ni}:v]format=rgba,trim=duration={seg_len:.3f}[cn];{cur}[cn]overlay={int(70 * s)}:{band}[cnt]")
        cur = "[cnt]"

    # ST3 living divider (same_world / word_behind / living / notes_beside), under the person
    if seg.get("divider") in stfx.DIVIDERS and lay in ("same_world", "word_behind", "living", "notes_beside"):
        dv, dh = stfx.divider_clip(seg["divider"], W, s, float(seg.get("_t0", 0)), seg_len, float(seg.get("_total", seg_len)))
        di = inp(["-i", str(dv)])
        fc.append(f"[{di}:v]format=rgba[cdv];{cur}[cdv]overlay=0:{band - dh // 2}:eof_action=pass[cdd]")
        cur = "[cdd]"

    # person size + place
    iw, ih = info["width"], info["height"]
    if lay == "inside":
        ph = H * float(seg.get("person_scale", 0.30)); pos = seg.get("person_pos", "br")
    elif lay == "framed_card":
        ph = H - card_bottom if seg.get("graphic") else H * .5; pos = seg.get("person_pos", "center")
    elif lay == "notes_beside":
        ph = band * .95; pos = seg.get("person_pos", "br")
    else:   # same_world, word_behind, living
        ph = band * float(seg.get("face_zoom", 1.0)); pos = seg.get("person_pos", "center")
    ph = even(ph); pw = even(iw * ph / ih)
    face_x = {"br": .70, "bl": .30, "center": .50, "c": .50, "r": .70, "l": .30}.get(pos, .5) * W
    fx = seg.get("focus_x", seg.get("_auto_focus", 0.5))
    x = int(face_x - fx * pw); y = H - ph
    fc.append(f"[sv]fps={FPS},scale={pw}:{ph},setsar=1,format=rgba[cps];"
              f"[cm]fps={FPS},format=gray,scale={pw}:{ph},gblur=sigma={max(0.6, 1.2 * s):.2f}[cpm];"
              f"[cps][cpm]alphamerge,split=3[cp0][cp1][cp2]")
    en = f":enable='lt(t,{tv:.3f})'" if van else ""
    rim = seg.get("cut_rim", "auto")
    if rim == "auto":
        rim = "white" if light else "glow"
    # soft shadow (light backgrounds) or nothing
    if light:
        fc.append(f"[cp1]alphaextract,gblur=sigma={24 * s:.1f},lut=c0='val*0.26'[csa];"
                  f"color=c=0x3C2D19:s={pw}x{ph}:r={FPS}:d={seg_len:.3f},format=rgba[csc];[csc][csa]alphamerge[csh];"
                  f"{cur}[csh]overlay={x - int(26 * s)}:{y + int(16 * s)}{en}[cs]")
        cur = "[cs]"
    else:
        fc.append("[cp1]nullsink")
    if rim == "white":
        fc.append(f"[cp2]alphaextract,dilation,dilation,dilation,gblur=sigma={1.6 * s:.2f}[cra];"
                  f"color=c=0xFFFFFF:s={pw}x{ph}:r={FPS}:d={seg_len:.3f},format=rgba[crc];[crc][cra]alphamerge[crm];"
                  f"{cur}[crm]overlay={x}:{y}{en}[cr]")
        cur = "[cr]"
    elif rim == "glow":
        col = seg.get("cut_glow", "#4DA3FF").replace("#", "0x")
        fc.append(f"[cp2]alphaextract,dilation,dilation,dilation,dilation,gblur=sigma={8 * s:.1f},lut=c0='min(255,val*1.5)'[cra];"
                  f"color=c={col}:s={pw}x{ph}:r={FPS}:d={seg_len:.3f},format=rgba[crc];[crc][cra]alphamerge[crm];"
                  f"{cur}[crm]overlay={x}:{y}{en}[cr]")
        cur = "[cr]"
    else:
        fc.append("[cp2]nullsink")
    if van:      # EN1: freeze the speaker at tv and blow them away as particles
        dur = seg_len - tv
        fr, mk = _vanish_frame(seg, src, seg_len, pw, ph, 1.0 / FPS)
        if seg["end_fx"] == "vanish_card":
            dp = seg.get("card_dp")
            vv = stfx.vanish_card_video(fr, mk, W, H, x, y, s, name=seg.get("card_name", "Sriraj Speaks"),
                                        handle=seg.get("card_handle", "@srirajspeaks"),
                                        dp_path=str(config.ROOT / dp) if dp and not str(dp).startswith("/") else dp)
        else:
            vv = stfx.vanish_video(fr, mk, W, H, x, y, dur, s)
        vi = inp(["-i", str(vv)])
        fc.append(f"{cur}[cp0]overlay={x}:{y}{en}[cpv];[{vi}:v]format=rgba,setpts=PTS-STARTPTS+{tv:.3f}/TB[cvn];"
                  f"[cpv][cvn]overlay=0:0:eof_action=pass,trim=duration={seg_len:.3f},format=yuv420p[lay]")
        return "[lay]"
    fc.append(f"{cur}[cp0]overlay={x}:{y},trim=duration={seg_len:.3f},format=yuv420p[lay]")
    return "[lay]"
