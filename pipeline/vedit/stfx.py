"""Retention effects (Brand Kit/retention): overlay clips rendered with PIL as RGBA .mov (qtrle), cached in scratch.

  ST2 progress ring   ring_video()     ring around the L2 face bubble that fills with the video's progress
  ST3 living divider  divider_video()  the split line becomes a strip where dots bounce zig-zag and split on collision;
                                       the number of dots grows with the video's progress
  EN1 vanish          vanish_video()   the speaker breaks into particles that blow away (cut-out layouts only)

Progress uses seg["_t0"] (start of this scene in the whole video) and seg["_total"] (whole video length); both are set
by timeline.render(). A scene rendered on its own counts as the whole video.
"""
import hashlib
import math
import subprocess

import numpy as np

from . import config, util

CACHE = config.SCRATCH / "stfx"
PALETTE = [(255, 229, 0), (77, 163, 255), (75, 227, 122), (255, 90, 90), (180, 105, 255), (255, 138, 42)]


def _writer(out, w, h):
    CACHE.mkdir(parents=True, exist_ok=True)
    return subprocess.Popen([util.FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
                             "-s", f"{w}x{h}", "-r", str(config.FPS), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", str(out)],
                            stdin=subprocess.PIPE)


def _key(*a):
    return hashlib.sha1("|".join(f"{x:.3f}" if isinstance(x, float) else str(x) for x in a).encode()).hexdigest()[:14]


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- ST2 progress ring
def ring_video(d, ring, t0, total, dur, color="#FFE500"):
    """(d + 2*ring) square: dim track + an arc from 12 o'clock that reaches 360° at t = total."""
    from PIL import Image, ImageDraw
    D = d + 2 * ring
    out = CACHE / f"ring_{_key(d, ring, t0, total, dur, color)}.mov"
    if out.exists():
        return out
    col = _hex(color); S = 3                                    # supersample for smooth edges
    p = _writer(out, D, D)
    for f in range(int(math.ceil(dur * config.FPS))):
        prog = min(1.0, max(0.0, (t0 + f / config.FPS) / max(total, 0.01)))
        im = Image.new("RGBA", (D * S, D * S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        box = [0, 0, D * S - 1, D * S - 1]            # PIL arcs grow inward: the band [0, ring] stays outside the face
        dr.ellipse([0, 0, D * S - 1, D * S - 1], fill=(14, 14, 18, 255))           # dark ring base
        dr.arc(box, 0, 360, fill=(255, 255, 255, 70), width=ring * S)                # track
        if prog > 0:
            a1 = -90 + 360 * prog
            dr.arc(box, -90, a1, fill=col + (255,), width=ring * S)
            for ang in (-90, a1):                                                   # round caps
                r = (D * S - ring * S) / 2
                cx = D * S / 2 + r * math.cos(math.radians(ang)); cy = D * S / 2 + r * math.sin(math.radians(ang))
                dr.ellipse([cx - ring * S / 2, cy - ring * S / 2, cx + ring * S / 2, cy + ring * S / 2], fill=col + (255,))
        p.stdin.write(im.resize((D, D), Image.LANCZOS).tobytes())
    p.stdin.close(); p.wait()
    return out


# ---------------------------------------------------------------- ST3 living divider
def _dots_sim(W, h, r, t_end, total, seed=11):
    """Deterministic bouncing-dot simulation from t=0. Yields (t, [(x, y, colour, age)]) per frame."""
    rng = np.random.default_rng(seed)
    dots = [dict(x=W * .2, y=h / 2, vx=210.0, vy=95.0, c=PALETTE[0], b=0.0),
            dict(x=W * .8, y=h / 2, vx=-170.0, vy=-80.0, c=PALETTE[1], b=0.0)]
    cool = {}
    dt = 1 / config.FPS
    for f in range(int(math.ceil(t_end * config.FPS)) + 1):
        t = f * dt
        cap = 2 + int(16 * min(1.0, t / max(total, 0.01)))             # more dots as the video goes on
        for d in dots:
            d["x"] += d["vx"] * dt; d["y"] += d["vy"] * dt
            if d["x"] < r or d["x"] > W - r:
                d["vx"] *= -1; d["x"] = min(max(d["x"], r), W - r)
            if d["y"] < r or d["y"] > h - r:
                d["vy"] *= -1; d["y"] = min(max(d["y"], r), h - r)
        born = []
        for i in range(len(dots)):
            for j in range(i + 1, len(dots)):
                a, b = dots[i], dots[j]
                if (a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2 < (2 * r) ** 2 and cool.get((i, j), -1) < t:
                    a["vx"], b["vx"] = b["vx"], a["vx"]
                    cool[(i, j)] = t + 0.5
                    if len(dots) + len(born) < cap:
                        sp = rng.uniform(140, 240) * rng.choice([-1, 1])
                        born.append(dict(x=(a["x"] + b["x"]) / 2, y=h / 2, vx=sp, vy=rng.uniform(60, 110) * rng.choice([-1, 1]),
                                         c=PALETTE[(len(dots) + len(born)) % len(PALETTE)], b=t))
        dots += born
        yield t, [(d["x"], d["y"], d["c"], t - d["b"]) for d in dots]


def divider_video(W, h, t0, dur, total, line="#FFE500"):
    from PIL import Image, ImageDraw
    out = CACHE / f"divider_{_key(W, h, t0, dur, total, line)}.mov"
    if out.exists():
        return out
    r = max(3, h * 0.24); lc = _hex(line); S = 2
    p = _writer(out, W, h)
    for t, dots in _dots_sim(W, h, r, t0 + dur, total):
        if t < t0 - 1e-6:
            continue
        if t > t0 + dur:
            break
        im = Image.new("RGBA", (W * S, h * S), (10, 10, 14, 235)); dr = ImageDraw.Draw(im)
        lw = max(2, int(h * .07)) * S
        dr.rectangle([0, 0, W * S, lw], fill=lc + (255,)); dr.rectangle([0, h * S - lw, W * S, h * S], fill=lc + (255,))
        for (x, y, c, age) in dots:
            pop = 1 + 0.6 * max(0.0, 1 - age / 0.25)                # new dots pop in
            rr = r * S * pop
            dr.ellipse([x * S - rr * 1.8, y * S - rr * 1.8, x * S + rr * 1.8, y * S + rr * 1.8], fill=c + (50,))   # glow
            dr.ellipse([x * S - rr, y * S - rr, x * S + rr, y * S + rr], fill=c + (255,))
        p.stdin.write(im.resize((W, h), Image.LANCZOS).tobytes())
    p.stdin.close(); p.wait()
    return out


def _stick(dr, x, foot_y, hgt, phase, col, w, jump=0.0):
    """Tiny running stickman (side view), feet at foot_y, running right. phase in radians."""
    y0 = foot_y - jump
    hip = (x, y0 - hgt * .42); neck = (x + hgt * .06, y0 - hgt * .78); hr = hgt * .11
    head = (neck[0] + hgt * .03, neck[1] - hr * 1.1)
    leg = hgt * .42; arm = hgt * .3
    def limb(base, ang, L):
        return (base[0] + L * math.sin(ang), base[1] + L * math.cos(ang))
    k = 0.2 if jump > 0 else 1.0                                       # legs tucked while jumping
    for sgn in (1, -1):
        a = 0.75 * math.sin(phase) * sgn * k
        knee = limb(hip, a, leg * .52); foot = limb(knee, a - 0.5 * abs(math.sin(phase)) * k - (0.6 if jump > 0 else 0), leg * .52)
        dr.line([hip, knee, foot], fill=col, width=w, joint="curve")
        b = -0.8 * math.sin(phase) * sgn
        elbow = limb(neck, b + 0.3, arm * .55); hand = limb(elbow, b - 0.9, arm * .5)
        dr.line([(neck[0], neck[1] + hgt * .04), elbow, hand], fill=col, width=w, joint="curve")
    dr.line([hip, neck], fill=col, width=w)
    dr.ellipse([head[0] - hr, head[1] - hr, head[0] + hr, head[1] + hr], outline=col, width=w)


def divider_game_video(W, ch, t0, dur, total, style="runner", line="#FFE500"):
    """Light divider: just the yellow line + one small white thing playing on it (no dark strip).
       runner = stickman runs the line (his position = video progress) and hops over small blocks
       snake  = a thin snake slides along the line eating pellets and growing
       plane  = a paper plane loops along the line leaving a dashed trail"""
    from PIL import Image, ImageDraw
    out = CACHE / f"div_{style}_{_key(W, ch, t0, dur, total, line)}.mov"
    if out.exists():
        return out
    S = 2; lc = _hex(line) + (255,); white = (245, 245, 240, 255); s = W / 1080
    ly = ch / 2                                                       # the divider line sits in the middle of the clip
    lw = max(2, int(5 * s))
    blocks = [W * f for f in (0.18, 0.37, 0.55, 0.74, 0.9)]           # runner obstacles
    rng = np.random.default_rng(3)
    pellets = list(rng.uniform(0.05, 0.95, 12) * W)
    p = _writer(out, W, ch)
    for f in range(int(math.ceil(dur * config.FPS))):
        t = t0 + f / config.FPS; prog = min(1.0, t / max(total, 0.01))
        im = Image.new("RGBA", (W * S, ch * S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        dr.rectangle([0, (ly - lw / 2) * S, W * S, (ly + lw / 2) * S], fill=lc)
        if style == "runner":
            x = 40 * s + prog * (W - 80 * s)
            hgt = 62 * s; jump = 0.0
            for bx in blocks:                                          # hop over each block
                d = (x - bx) / (70 * s)
                if -1 < d < 1:
                    jump = max(jump, hgt * .38 * (1 - d * d))
                bh = 16 * s
                done = x > bx + 20 * s
                dr.rounded_rectangle([(bx - 9 * s) * S, (ly - lw / 2 - bh) * S, (bx + 9 * s) * S, (ly - lw / 2) * S],
                                     radius=3 * S, fill=(255, 255, 255, 90) if done else white)
            dr.rectangle([0, (ly - lw / 2) * S, x * S, (ly + lw / 2) * S], fill=lc)
            dr.rectangle([x * S, (ly - lw / 2) * S, W * S, (ly + lw / 2) * S], fill=lc[:3] + (110,))   # line ahead is dimmer
            _stick(dr, x * S, (ly - lw / 2) * S, hgt * S, t * 14, white, max(2, int(3.2 * s * S)), jump * S)
        elif style == "snake":
            speed = 160 * s; L = (70 + 260 * prog) * s                 # grows with progress
            head = (t * speed) % (W + L)
            pts = []
            for k in range(40):
                xx = head - L * k / 39
                pts.append((xx * S, (ly - 12 * s * math.sin(xx / (38 * s) - t * 3)) * S))
            for px_ in pellets:
                if px_ > head:                                         # pellets behind the head are eaten
                    dr.ellipse([(px_ - 4 * s) * S, (ly - 4 * s) * S, (px_ + 4 * s) * S, (ly + 4 * s) * S], fill=white)
            dr.line(pts, fill=white, width=int(7 * s * S), joint="curve")
            hx, hy = pts[0]
            dr.ellipse([hx - 7 * s * S, hy - 7 * s * S, hx + 7 * s * S, hy + 7 * s * S], fill=white)
        elif style == "plane":
            per = 4.0; u = (t % per) / per
            x = -40 * s + u * (W + 80 * s); y = ly - (22 + 16 * math.sin(u * 2 * math.pi * 2)) * s
            ang = -math.atan2(16 * s * 4 * math.pi * math.cos(u * 4 * math.pi), W + 80 * s)
            for k in range(1, 18, 2):                                  # dashed trail
                uu = u - k * 0.012
                if uu < 0:
                    break
                tx = -40 * s + uu * (W + 80 * s); ty = ly - (22 + 16 * math.sin(uu * 4 * math.pi)) * s
                dr.ellipse([(tx - 2 * s) * S, (ty - 2 * s) * S, (tx + 2 * s) * S, (ty + 2 * s) * S], fill=(255, 255, 255, 150))
            sz = 26 * s
            body = [(sz, 0), (-sz * .7, -sz * .45), (-sz * .35, 0), (-sz * .7, sz * .45)]
            rot = [((x + bx * math.cos(ang) - by * math.sin(ang)) * S, (y + bx * math.sin(ang) + by * math.cos(ang)) * S) for bx, by in body]
            dr.polygon(rot, fill=white)
            dr.line([rot[0], rot[2]], fill=(200, 200, 200, 255), width=max(1, int(2 * s * S)))
        p.stdin.write(im.resize((W, ch), Image.LANCZOS).tobytes())
    p.stdin.close(); p.wait()
    return out


DIVIDERS = ("runner", "snake", "plane", "dots")


def vanish_len(seg):
    """Extra seconds the vanish adds after the scene's last frame."""
    return float(seg.get("vanish_dur", CARD_T["end"] if seg.get("end_fx") == "vanish_card" else 1.2))


def divider_clip(style, W, s, t0, dur, total):
    """-> (clip path, clip height). The clip is centred on the split line."""
    if style == "dots":
        h = int(64 * s) // 2 * 2
        return divider_video(W, h, t0, dur, total), h
    h = int((200 if style == "runner" else 150) * s) // 2 * 2
    return divider_game_video(W, h, t0, dur, total, style), h


# ---------------------------------------------------------------- EN1 vanish
def vanish_video(frame_rgb, mask_l, W, H, x, y, dur, s=1.0, seed=5):
    """Full-canvas RGBA clip: the person (frame + mask, already sized) at (x, y) breaks into blocks that drift up-right."""
    from PIL import Image, ImageDraw
    key = _key(hashlib.sha1(frame_rgb.tobytes()[::97]).hexdigest(), W, H, x, y, dur)
    out = CACHE / f"vanish_{key}.mov"
    if out.exists():
        return out
    rng = np.random.default_rng(seed)
    img = np.asarray(frame_rgb.convert("RGB")); m = np.asarray(mask_l.convert("L"))
    ph, pw = m.shape; B = max(3, int(5 * s))
    gh, gw = ph // B, pw // B
    m_g = m[:gh * B, :gw * B].reshape(gh, B, gw, B).mean(axis=(1, 3))
    col_g = img[:gh * B, :gw * B].reshape(gh, B, gw, B, 3).mean(axis=(1, 3)).astype(int)
    ys, xs = np.nonzero(m_g > 110)
    n = len(xs)
    # launch order: mostly left-to-right with noise (like sand blowing off)
    order = 0.55 * (xs / max(gw, 1)) + 0.45 * rng.random(n)
    launch = order / max(order.max(), 1e-6) * dur * 0.6
    vx = rng.uniform(140, 420, n) * s; vy = -rng.uniform(80, 300, n) * s
    life = dur * 0.45
    still_alpha = np.asarray(mask_l.convert("L"), dtype=np.float32)
    p = _writer(out, W, H)
    for f in range(int(math.ceil(dur * config.FPS))):
        t = f / config.FPS
        gone = np.zeros((gh, gw), bool); gone[ys[t >= launch], xs[t >= launch]] = True
        a = still_alpha.copy()
        a[:gh * B, :gw * B] *= ~np.repeat(np.repeat(gone, B, 0), B, 1)
        a *= min(1.0, max(0.0, (dur * 0.7 - t) / (dur * 0.2)))      # soft edge pixels that never launch fade out too
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        person = Image.fromarray(np.dstack([img, a.clip(0, 255).astype(np.uint8)]), "RGBA")
        canvas.alpha_composite(person, (int(x), int(y)))
        dr = ImageDraw.Draw(canvas)
        k = (t >= launch) & (t < launch + life)
        for i in np.nonzero(k)[0]:
            tt = t - launch[i]; fade = 1 - tt / life
            px = x + xs[i] * B + vx[i] * tt + 30 * s * math.sin(tt * 9 + i)
            py = y + ys[i] * B + vy[i] * tt - 120 * s * tt * tt
            sz = B * (0.4 + 0.6 * fade)
            c = tuple(int(v) for v in col_g[ys[i], xs[i]])
            dr.rectangle([px, py, px + sz, py + sz], fill=c + (int(255 * fade),))
        p.stdin.write(canvas.tobytes())
    p.stdin.close(); p.wait()
    return out


# ---------------------------------------------------------------- EN1 + card: vanish, dots gather, follow card
CARD_T = dict(launch=0.55, gather0=0.85, gather=0.5, pop=1.45, tap=2.2, end=3.0)   # seconds from the vanish start


def _face_dp(frame, mask, size):
    """Round DP cut from the speaker's head (top of the mask)."""
    from PIL import Image, ImageDraw
    m = np.asarray(mask.convert("L")) > 128
    rows = np.nonzero(m.any(1))[0]
    if len(rows) == 0:
        return None
    top = rows[0]; ph = m.shape[0]; band = m[top:top + int(ph * .45)]
    cols = np.nonzero(band.any(0))[0]
    cx = (cols[0] + cols[-1]) / 2 if len(cols) else m.shape[1] / 2
    side = int(min(ph * .62, (cols[-1] - cols[0]) * 1.45 if len(cols) else ph * .5))    # whole head + a bit of shoulders
    y0 = max(0, int(top - side * .06))
    box = (int(cx - side / 2), y0, int(cx + side / 2), y0 + side)
    plain = Image.new("RGB", frame.size, (250, 236, 170))              # soft yellow behind the head instead of the room
    face = Image.composite(frame.convert("RGB"), plain, mask.convert("L")).crop(box).resize((size, size), Image.LANCZOS)
    circ = Image.new("L", (size * 4, size * 4), 0); ImageDraw.Draw(circ).ellipse([0, 0, size * 4 - 1, size * 4 - 1], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0)); out.paste(face, (0, 0), circ.resize((size, size), Image.LANCZOS))
    return out


def follow_card(s, dp, name="Sriraj Speaks", handle="@srirajspeaks", followed=False, press=0.0):
    """White profile card: DP with a yellow ring, name, handle, Follow button (followed=True -> 'Following ✓')."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    F = config.ENGINES / "remotion" / "public"
    cw, chh = int(840 * s), int(300 * s); pad = int(40 * s)
    im = Image.new("RGBA", (cw + 2 * pad, chh + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad + int(14 * s), pad + cw, pad + chh + int(14 * s)], radius=int(44 * s), fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18 * s)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad, pad, pad + cw, pad + chh], radius=int(44 * s), fill=(255, 255, 255, 255))
    ds = int(190 * s); dx, dy = pad + int(40 * s), pad + (chh - ds) // 2
    d.ellipse([dx - 8 * s, dy - 8 * s, dx + ds + 8 * s, dy + ds + 8 * s], fill=(255, 229, 0, 255))
    d.ellipse([dx - 2 * s, dy - 2 * s, dx + ds + 2 * s, dy + ds + 2 * s], fill=(255, 255, 255, 255))
    if dp is not None:
        im.alpha_composite(dp.resize((ds, ds)), (dx, dy))
    tx = dx + ds + int(40 * s)
    d.text((tx, pad + int(52 * s)), name, font=ImageFont.truetype(str(F / "Montserrat-Black.ttf"), int(56 * s)), fill=(17, 17, 17))
    d.text((tx, pad + int(122 * s)), handle, font=ImageFont.truetype(str(F / "Poppins-ExtraBold.ttf"), int(32 * s)), fill=(130, 130, 140))
    bw, bh = int(250 * s), int(68 * s); sc = 1 - 0.08 * press
    bx0 = tx + (bw - bw * sc) / 2; by0 = pad + int(190 * s) + (bh - bh * sc) / 2
    bf = ImageFont.truetype(str(F / "Poppins-ExtraBold.ttf"), int(30 * s))
    if followed:
        d.rounded_rectangle([bx0, by0, bx0 + bw * sc, by0 + bh * sc], radius=int(bh / 2), fill=(236, 236, 240))
        lab, col = "Following ✓", (60, 60, 70)
        lab = "Following"
    else:
        d.rounded_rectangle([bx0, by0, bx0 + bw * sc, by0 + bh * sc], radius=int(bh / 2), fill=(255, 229, 0))
        lab, col = "Follow", (17, 17, 17)
    tw = d.textlength(lab, font=bf)
    tyy = by0 + (bh * sc - 30 * s) / 2 - 6 * s
    if followed:     # draw a small tick after the word (the font has no ✓)
        d.text((bx0 + (bw * sc - tw - 34 * s) / 2, tyy), lab, font=bf, fill=col)
        cx0 = bx0 + (bw * sc + tw - 34 * s) / 2 + 12 * s; cy0 = by0 + bh * sc / 2
        d.line([(cx0, cy0), (cx0 + 8 * s, cy0 + 8 * s), (cx0 + 22 * s, cy0 - 10 * s)], fill=col, width=max(2, int(5 * s)), joint="curve")
    else:
        d.text((bx0 + (bw * sc - tw) / 2, tyy), lab, font=bf, fill=col)
    return im


def vanish_card_video(frame_rgb, mask_l, W, H, x, y, s=1.0, seed=5, name="Sriraj Speaks", handle="@srirajspeaks", dp_path=None):
    """Speaker breaks into dots, the dots swirl into one point, and a follow card pops out there (≈3 s)."""
    from PIL import Image, ImageDraw
    T = CARD_T
    key = _key(hashlib.sha1(frame_rgb.tobytes()[::97]).hexdigest(), W, H, x, y, name, handle, str(dp_path), "card4")
    out = CACHE / f"vcard_{key}.mov"
    if out.exists():
        return out
    rng = np.random.default_rng(seed)
    img = np.asarray(frame_rgb.convert("RGB")); still = np.asarray(mask_l.convert("L"), dtype=np.float32)
    ph, pw = still.shape; B = max(3, int(5 * s)); gh, gw = ph // B, pw // B
    m_g = still[:gh * B, :gw * B].reshape(gh, B, gw, B).mean(axis=(1, 3))
    col_g = img[:gh * B, :gw * B].reshape(gh, B, gw, B, 3).mean(axis=(1, 3)).astype(np.uint8)
    ys, xs = np.nonzero(m_g > 110); n = len(xs)
    keep = rng.random(n) < min(1.0, 9000 / max(n, 1))                 # cap the number of flying dots
    order = 0.55 * (xs / max(gw, 1)) + 0.45 * rng.random(n)
    launch = order / max(order.max(), 1e-6) * T["launch"]
    vx = rng.uniform(140, 420, n) * s; vy = -rng.uniform(80, 300, n) * s
    g0 = T["gather0"] + rng.uniform(0, 0.15, n)
    swirl = rng.uniform(0, 2 * math.pi, n)
    sx0 = x + xs * B; sy0 = y + ys * B
    C = (W / 2, H * 0.5)
    dp = Image.open(dp_path).convert("RGBA") if dp_path else _face_dp(frame_rgb, mask_l, int(190 * s))
    cards = {}
    p = _writer(out, W, H)
    for f in range(int(T["end"] * config.FPS)):
        t = f / config.FPS
        canvas = np.zeros((H, W, 4), np.uint8)
        # the parts of the speaker that haven't blown away yet
        gone = np.zeros((gh, gw), bool); gone[ys[t >= launch], xs[t >= launch]] = True
        a = still.copy(); a[:gh * B, :gw * B] *= ~np.repeat(np.repeat(gone, B, 0), B, 1)
        a *= min(1.0, max(0.0, (T["launch"] + 0.15 - t) / 0.2))
        if a.max() > 0:
            x0, y0 = int(x), int(y); xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + pw), min(H, y0 + ph)
            if xb > xa and yb > ya:
                canvas[ya:yb, xa:xb, :3] = img[ya - y0:yb - y0, xa - x0:xb - x0]
                canvas[ya:yb, xa:xb, 3] = a[ya - y0:yb - y0, xa - x0:xb - x0].clip(0, 255).astype(np.uint8)
        # flying / gathering dots
        act = keep & (t >= launch)
        if act.any() and t < T["pop"] + 0.05:
            tt = (t - launch[act]); i = np.nonzero(act)[0]
            fx = sx0[act] + vx[act] * tt + 30 * s * np.sin(tt * 9 + i)
            fy = sy0[act] + vy[act] * tt - 120 * s * tt * tt
            u = np.clip((t - g0[act]) / T["gather"], 0, 1); u = u * u * (3 - 2 * u)
            rad = (1 - u) * 90 * s; ang = swirl[act] + u * 4
            px = fx * (1 - u) + (C[0] + rad * np.cos(ang)) * u
            py = fy * (1 - u) + (C[1] + rad * np.sin(ang)) * u
            colr = (col_g[ys[act], xs[act]] * (1 - u[:, None]) + np.array([255, 229, 0]) * u[:, None]).astype(np.uint8)
            sz = max(2, int(B * 0.9))
            pxi = px.astype(int); pyi = py.astype(int)
            for ddy in range(sz):
                for ddx in range(sz):
                    xx = pxi + ddx; yy = pyi + ddy; ok = (xx >= 0) & (xx < W) & (yy >= 0) & (yy < H)
                    canvas[yy[ok], xx[ok], :3] = colr[ok]; canvas[yy[ok], xx[ok], 3] = 255
        frame = Image.fromarray(canvas, "RGBA")
        # flash + card
        if t >= T["pop"] - 0.05:
            k = t - T["pop"]
            if k < 0.3:
                fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); r = (40 + 260 * max(0, k) / 0.3) * s
                ImageDraw.Draw(fl).ellipse([C[0] - r, C[1] - r, C[0] + r, C[1] + r], outline=(255, 229, 0, int(255 * (1 - max(0, k) / 0.3))),
                                           width=max(2, int(8 * s)))
                frame.alpha_composite(fl)
            if k >= 0:
                sc = 1 + math.exp(-k * 9) * math.sin(k * 22) * 0.18 if k > 0.05 else k / 0.05 * 0.9
                sc = max(0.05, min(sc, 1.25))
                kt = t - T["tap"]
                state = ("f" if kt < 0 else ("p" if kt < 0.12 else "d"))
                if state not in cards:
                    cards[state] = follow_card(s, dp, name, handle, followed=(state == "d"), press=1.0 if state == "p" else 0.0)
                cd = cards[state]
                cs = cd.resize((max(1, int(cd.width * sc)), max(1, int(cd.height * sc))), Image.BICUBIC)
                frame.alpha_composite(cs, (int(C[0] - cs.width / 2), int(C[1] - cs.height / 2)))
        p.stdin.write(frame.tobytes())
    p.stdin.close(); p.wait()
    return out
