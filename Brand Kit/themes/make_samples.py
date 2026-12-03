"""Render 2 sample frames (1080x960, the top half of our split layout) for every named theme.

    python3 "Brand Kit/themes/make_samples.py"      -> Brand Kit/themes/<id>_<name>/{a_hook,b_step}.png + catalog.jpg

Frame A = hook (headline + keyboard with a swipe path). Frame B = a step (label + diagram + focus card).
Same content in every theme, so the themes are easy to compare. Rendered with headless Chrome (HTML/CSS/SVG),
the same kind of drawing our Remotion agents do.
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "fonts"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H = 1080, 960

ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]


def key_pos(c, x0=120, y0=0, kw=84, kh=96, gap=0):
    for r, row in enumerate(ROWS):
        if c in row:
            i = row.index(c)
            return x0 + r * kw * 0.5 + i * kw + kw / 2, y0 + r * kh + kh / 2
    raise KeyError(c)


def keyboard_svg(t, y0=520, word="magic"):
    kw, kh = 84, 96
    keys = []
    for r, row in enumerate(ROWS):
        for i, c in enumerate(row):
            x = 120 + r * kw * 0.5 + i * kw
            y = y0 + r * kh
            on = c in word
            keys.append(f'<rect x="{x + 5}" y="{y + 5}" width="{kw - 10}" height="{kh - 12}" rx="{t["key_r"]}" '
                        f'fill="{t["key_on"] if on else t["key_bg"]}" stroke="{t["key_line"]}" stroke-width="2"/>'
                        f'<text x="{x + kw / 2}" y="{y + kh / 2 + 10}" text-anchor="middle" font-family="{t["mono"]}" '
                        f'font-size="30" fill="{t["key_ink_on"] if on else t["key_ink"]}">{c.upper()}</text>')
    pts = [key_pos(c, y0=y0) for c in word]
    # a wobbly "finger" path + the straight "perfect" path
    wob = " ".join(f"{x + (8 if i % 2 else -8):.0f},{y + (6 if i % 2 else -6):.0f}" for i, (x, y) in enumerate(pts))
    ideal = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    return (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">{"".join(keys)}'
            f'<polyline points="{wob}" fill="none" stroke="{t["swipe"]}" stroke-width="16" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="0.55" {t.get("swipe_fx", "")}/>'
            f'<polyline points="{ideal}" fill="none" stroke="{t["accent"]}" stroke-width="6" stroke-linecap="round" '
            f'stroke-linejoin="round" stroke-dasharray="{t.get("ideal_dash", "0")}"/>'
            + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{t["accent"]}"/>' for x, y in pts)
            + "</svg>")


def trie_svg(t):
    nodes = {"root": (300, 300)}
    lv1 = "ABM"; lv2 = ["MA", "MI", "MO"]; lv3 = ["MAG", "MAN", "MAF"]
    for i, c in enumerate(lv1):
        nodes[c] = (130 + i * 170, 440)
    for i, c in enumerate(lv2):
        nodes[c] = (330 + (i - 1) * 140, 580)
    for i, c in enumerate(lv3):
        nodes[c] = (190 + (i - 1) * 140, 720)
    edges = [("root", c) for c in lv1] + [("M", c) for c in lv2] + [("MA", c) for c in lv3]
    cut = {"B", "MO", "MAF", "A"}
    out = [f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">']
    for a, b in edges:
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        dead = b in cut
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{t["cut"] if dead else t["line"]}" '
                   f'stroke-width="4" stroke-dasharray="{"10 10" if dead else "0"}" opacity="{0.45 if dead else 1}"/>')
    for k, (x, y) in nodes.items():
        dead = k in cut
        lit = k in ("root", "M", "MA", "MAG")
        lab = "•" if k == "root" else k[-1]
        out.append(f'<circle cx="{x}" cy="{y}" r="36" fill="{t["node_on"] if lit else t["node_bg"]}" '
                   f'stroke="{t["cut"] if dead else (t["accent"] if lit else t["line"])}" stroke-width="4" '
                   f'opacity="{0.45 if dead else 1}" {t.get("node_fx", "") if lit else ""}/>'
                   f'<text x="{x}" y="{y + 11}" text-anchor="middle" font-family="{t["mono"]}" font-size="30" '
                   f'font-weight="700" fill="{t["node_ink_on"] if lit else t["ink"]}" opacity="{0.45 if dead else 1}">{lab}</text>')
    out.append("</svg>")
    return "".join(out)


FONT_CSS = f"""
@font-face {{font-family: Head; src: url('file://{FONTS}/Montserrat-Black.ttf');}}
@font-face {{font-family: Pop; src: url('file://{FONTS}/Poppins-ExtraBold.ttf');}}
@font-face {{font-family: Hand; src: url('file://{FONTS}/Caveat[wght].ttf');}}
@font-face {{font-family: Marker; src: url('file://{FONTS}/PermanentMarker-Regular.ttf');}}
"""

# ---------- the themes ----------
T = {}
T["A_midnight_grid"] = dict(
    name="Midnight Grid", ref="telotree + our AirDrop video",
    bg="radial-gradient(circle at 50% 35%, #1b1640 0%, #0b0b12 60%)",
    pattern="radial-gradient(#2c2c44 1.6px, transparent 1.6px) 0 0/36px 36px",
    ink="#F4F4F8", muted="#8B8BA3", accent="#8C6BFF", head="Pop", mono="Menlo",
    key_bg="#12121c", key_on="#2a2156", key_line="#3a3a55", key_ink="#8B8BA3", key_ink_on="#fff", key_r=12,
    swipe="#ffffff", swipe_fx='style="filter:drop-shadow(0 0 12px #8C6BFF)"',
    line="#d9d9e6", cut="#55556a", node_bg="#12121c", node_on="#2a2156", node_ink_on="#fff",
    node_fx='style="filter:drop-shadow(0 0 14px #8C6BFF)"',
    label="pill", emph="glow", card="glass")
T["B_blueprint"] = dict(
    name="Blueprint", ref="devmonk.preetam (System Design · Zomato)",
    bg="#0d1a3d", pattern="linear-gradient(#1b2d63 1px, transparent 1px) 0 0/40px 40px, "
                          "linear-gradient(90deg, #1b2d63 1px, transparent 1px) 0 0/40px 40px",
    ink="#E7EEFF", muted="#7f93c9", accent="#4DE1FF", head="Head", mono="Menlo",
    key_bg="#0f2150", key_on="#123a6b", key_line="#4DE1FF", key_ink="#7f93c9", key_ink_on="#4DE1FF", key_r=6,
    swipe="#FFD23F", line="#4DE1FF", cut="#ff5a7a", node_bg="#0f2150", node_on="#123a6b", node_ink_on="#4DE1FF",
    label="header", emph="tag", card="blueprint")
T["C_paper_studio"] = dict(
    name="Paper Studio", ref="zoomedinside_ (AirTag / Find My)",
    bg="linear-gradient(180deg, #f3efe7, #e7e1d6)", pattern="none",
    ink="#111111", muted="#8a8478", accent="#E3342F", head="Head", mono="Menlo",
    key_bg="#fbfaf7", key_on="#ffffff", key_line="#d8d2c6", key_ink="#9a948a", key_ink_on="#111", key_r=16,
    swipe="#111111", line="#2a2a2a", cut="#c9c2b6", node_bg="#fbfaf7", node_on="#ffffff", node_ink_on="#E3342F",
    node_fx='style="filter:drop-shadow(0 10px 14px rgba(0,0,0,.18))"',
    label="none", emph="marker", card="soft")
T["D_zine"] = dict(
    name="Zine", ref="itsfiskzy (Reel Kit) — neo-brutalist editorial",
    bg="#F1ECE2", pattern="radial-gradient(rgba(0,0,0,.07) 1px, transparent 1px) 0 0/5px 5px",
    ink="#111111", muted="#6b655b", accent="#FF4A1C", head="Head", mono="Menlo",
    key_bg="#fffdf8", key_on="#FF4A1C", key_line="#111", key_ink="#111", key_ink_on="#fff", key_r=4,
    swipe="#111111", line="#111", cut="#b3ab9e", node_bg="#fffdf8", node_on="#FF4A1C", node_ink_on="#fff",
    label="meta", emph="sticker", card="brutal")
T["E_dashboard"] = dict(
    name="Dashboard", ref="cookin.code",
    bg="#0A0C10", pattern="none",
    ink="#F2F4F7", muted="#7a8494", accent="#22C55E", head="Pop", mono="Menlo",
    key_bg="#12161d", key_on="#0f2a1b", key_line="#232a35", key_ink="#6b7584", key_ink_on="#22C55E", key_r=10,
    swipe="#3B82F6", line="#3a4454", cut="#EF4444", node_bg="#12161d", node_on="#0f2a1b", node_ink_on="#22C55E",
    label="caption", emph="select", card="dash")
T["F_gold_console"] = dict(
    name="Gold Console", ref="speedy_devv (how touchscreens/keyboards work)",
    bg="radial-gradient(circle at 50% 30%, #13213d 0%, #070b14 70%)", pattern="none",
    ink="#EDEFF5", muted="#8590a6", accent="#E8B64C", head="Pop", mono="Menlo",
    key_bg="#0d1424", key_on="#2a2210", key_line="#3a3220", key_ink="#7d8699", key_ink_on="#E8B64C", key_r=10,
    swipe="#ffffff", swipe_fx='style="filter:drop-shadow(0 0 10px #E8B64C)"',
    line="#E8B64C", cut="#4a4f5c", node_bg="#0d1424", node_on="#2a2210", node_ink_on="#E8B64C",
    node_fx='style="filter:drop-shadow(0 0 12px #E8B64C)"',
    label="caption", emph="select_gold", card="gold")
T["G_notebook"] = dict(
    name="Notebook", ref="the creator's 'notebook stripes' idea",
    bg="#FBF8EF", pattern="linear-gradient(#bcd0ea 2px, transparent 2px) 0 22px/100% 56px",
    ink="#1d2a44", muted="#6b7a99", accent="#E53935", head="Marker", mono="Hand",
    key_bg="rgba(255,255,255,.6)", key_on="#fff59d", key_line="#1d2a44", key_ink="#1d2a44", key_ink_on="#1d2a44",
    key_r=14, swipe="#1565C0", ideal_dash="2 14",
    line="#1d2a44", cut="#E53935", node_bg="#fff", node_on="#fff59d", node_ink_on="#1d2a44",
    label="hand", emph="highlighter", card="sticky")
T["G2_night_notebook"] = dict(
    name="Night Notebook", ref="dark mode of G (creator's request)",
    bg="#161b26", pattern="linear-gradient(rgba(140,170,220,.16) 2px, transparent 2px) 0 22px/100% 56px",
    ink="#EEF2F8", muted="#93a0b8", accent="#FF6B6B", head="Marker", mono="Hand",
    key_bg="rgba(255,255,255,.04)", key_on="rgba(255,241,118,.22)", key_line="#c9d3e6", key_ink="#c9d3e6",
    key_ink_on="#FFF176", key_r=14, swipe="#64B5F6", ideal_dash="2 14",
    line="#c9d3e6", cut="#FF6B6B", node_bg="#1d2433", node_on="#3b3a25", node_ink_on="#FFF176",
    label="hand_dark", emph="highlighter_dark", card="sticky_dark")

T["H_blue_ink"] = dict(
    name="Blue Ink", ref="websyin (school website, Hinglish)",
    bg="linear-gradient(180deg, #ffffff, #eef0fb)",
    pattern="linear-gradient(rgba(60,70,160,.10) 1.5px, transparent 1.5px) 0 20px/100% 44px",
    ink="#1B1F4B", muted="#7a7fa8", accent="#2B3FD9", head="Pop", mono="Menlo",
    key_bg="#ffffff", key_on="#2B3FD9", key_line="#d9dcf0", key_ink="#7a7fa8", key_ink_on="#ffffff", key_r=12,
    swipe="#1B1F4B", line="#1B1F4B", cut="#c4c8e4", node_bg="#ffffff", node_on="#2B3FD9", node_ink_on="#ffffff",
    node_fx='style="filter:drop-shadow(0 8px 14px rgba(43,63,217,.25))"',
    label="numpill", emph="bluebox", card="saas")


def label_html(t, text, frame):
    k = t["label"]
    if k == "pill":
        return (f'<div style="position:absolute;top:70px;left:0;right:0;text-align:center"><span style="display:inline-block;'
                f'padding:12px 30px;border-radius:40px;background:#fff;color:#2a2156;font:700 26px Menlo;letter-spacing:6px;'
                f'box-shadow:0 0 40px {t["accent"]}">{text}</span></div>')
    if k == "header":
        return (f'<div style="position:absolute;top:40px;left:50px;right:50px;display:flex;justify-content:space-between;'
                f'font:24px Menlo;color:{t["muted"]};letter-spacing:3px;border-bottom:1px solid #2a3d77;padding-bottom:14px">'
                f'<span>HOW IT WORKS · <b style="color:#FFD23F">SWIPE TYPING</b></span><span>@srirajspeaks</span></div>')
    if k == "meta":
        return (f'<div style="position:absolute;top:40px;left:50px;right:50px;display:flex;justify-content:space-between;'
                f'font:24px Menlo;color:{t["ink"]}"><span>// 0{1 if frame == "a" else 2} — {text.lower()}</span>'
                f'<span style="color:{t["accent"]}">STEP {1 if frame == "a" else 2}/3</span></div>')
    if k == "hand":
        return (f'<div style="position:absolute;top:28px;left:90px;font:52px Hand;color:{t["accent"]};transform:rotate(-2deg)">'
                f'{text.title()}</div><div style="position:absolute;top:0;bottom:0;left:70px;width:3px;background:#f2a3a3"></div>')
    if k == "hand_dark":
        return (f'<div style="position:absolute;top:28px;left:90px;font:52px Hand;color:{t["accent"]};transform:rotate(-2deg)">'
                f'{text.title()}</div><div style="position:absolute;top:0;bottom:0;left:70px;width:3px;background:rgba(255,107,107,.5)"></div>')
    if k == "numpill":
        n = 1 if frame == "a" else 2
        return (f'<div style="position:absolute;top:58px;left:0;right:0;text-align:center"><span style="display:inline-flex;'
                f'align-items:center;gap:12px;padding:8px 22px 8px 8px;border-radius:40px;background:#fff;color:{t["ink"]};'
                f'font:800 24px Pop;letter-spacing:2px;box-shadow:0 6px 20px rgba(43,63,217,.18)"><b style="background:{t["accent"]};'
                f'color:#fff;border-radius:20px;padding:4px 12px;font-size:20px">{n}/3</b>{text.split("·")[-1].strip()}</span></div>'
                f'<div style="position:absolute;right:30px;bottom:-40px;font:900 420px Pop;color:transparent;'
                f'-webkit-text-stroke:3px rgba(43,63,217,.12)">0{n}</div>')
    if k == "caption":
        return ""
    return ""


def headline(t, words, key):
    """Headline with the theme's way of stressing one word."""
    e, acc = t["emph"], t["accent"]
    out = []
    for w in words:
        if w != key:
            out.append(w); continue
        if e == "glow":
            out.append(f'<span style="color:{acc};text-shadow:0 0 30px {acc}">{w}</span>')
        elif e == "tag":
            out.append(f'<span style="background:#FFD23F;color:#0d1a3d;padding:0 14px;border-radius:6px">{w}</span>')
        elif e == "marker":
            out.append(f'<span style="background:linear-gradient(transparent 62%, {acc} 62%, {acc} 92%, transparent 92%)">{w}</span>')
        elif e == "sticker":
            out.append(f'<span style="display:inline-block;background:{acc};color:#fff;padding:0 16px;transform:rotate(-3deg);'
                       f'box-shadow:6px 6px 0 #111;border:3px solid #111">{w}</span>')
        elif e in ("select", "select_gold"):
            c = "#3B82F6" if e == "select" else "#E8B64C"
            h = "".join(f'<i style="position:absolute;{p};width:14px;height:14px;background:#fff;border:3px solid {c}"></i>'
                        for p in ("left:-9px;top:-9px", "right:-9px;top:-9px", "left:-9px;bottom:-9px", "right:-9px;bottom:-9px"))
            out.append(f'<span style="position:relative;display:inline-block;padding:0 12px;border:3px solid {c};'
                       f'background:{c}33">{w}{h}</span>')
        elif e == "bluebox":
            out.append(f'<span style="background:{acc};color:#fff;padding:0 14px;border-radius:12px">{w}</span>')
        elif e == "highlighter_dark":
            out.append(f'<span style="background:rgba(255,241,118,.25);color:#FFF176;padding:0 10px;border-radius:6px;transform:rotate(-1deg);display:inline-block;text-shadow:0 0 18px rgba(255,241,118,.6)">{w}</span>')
        elif e == "highlighter":
            out.append(f'<span style="background:#fff176;padding:0 10px;border-radius:6px;transform:rotate(-1deg);display:inline-block">{w}</span>')
    if e == "bluebox":
        out = [f'<i style="font-family:Georgia;font-weight:400;color:{acc}">{w}</i>' if w == "typed." else w for w in out]
    return " ".join(out)


def card_style(t):
    c = t["card"]
    return {
        "glass": "background:rgba(30,24,70,.55);border:1.5px solid #8C6BFF;border-radius:22px;box-shadow:0 0 50px rgba(140,107,255,.35)",
        "blueprint": "background:#0f2150;border:2px solid #4DE1FF;border-radius:10px;box-shadow:0 0 0 999px rgba(5,10,30,.0)",
        "soft": "background:#fff;border-radius:26px;box-shadow:0 30px 60px rgba(0,0,0,.16)",
        "brutal": "background:#fffdf8;border:3px solid #111;border-radius:6px;box-shadow:10px 10px 0 #111",
        "dash": "background:#12161d;border:1.5px solid #232a35;border-radius:18px",
        "gold": "background:rgba(20,18,10,.6);border:2px solid #E8B64C;border-radius:14px;box-shadow:0 0 40px rgba(232,182,76,.35)",
        "saas": "background:#fff;border:1px solid #e3e6f5;border-radius:22px;box-shadow:0 24px 50px rgba(27,31,75,.12)",
        "sticky_dark": "background:#2a2f1e;border:2px dashed #FFF176;border-radius:6px;transform:rotate(2deg);box-shadow:0 10px 24px rgba(0,0,0,.4)",
        "sticky": "background:#fff59d;border-radius:4px;box-shadow:4px 8px 16px rgba(0,0,0,.18);transform:rotate(2deg)",
    }[c]


def page(t, frame):
    hf = {"Head": "Head", "Pop": "Pop", "Marker": "Marker"}[t["head"]]
    big = 78 if hf != "Marker" else 74
    if frame == "a":
        lab = label_html(t, "THE QUESTION", "a")
        hl = headline(t, ["14", "letters", "touched.", "Only", "5", "typed.", "How?"], "How?")
        cap = ""
        if t["label"] == "caption":
            cap = ""  # caption themes: the headline itself is the kinetic caption
        body = (f'<div style="position:absolute;top:{150 if t["label"] != "pill" else 170}px;left:80px;right:80px;'
                f'text-align:{"left" if t["card"] in ("brutal", "soft", "sticky", "sticky_dark") else "center"};font:{big}px/1.12 {hf};'
                f'color:{t["ink"]}">{hl}</div>' + keyboard_svg(t))
        if t["card"] == "soft":   # blurred floating cards behind (depth of field)
            body = ('<div style="position:absolute;left:-40px;top:420px;width:260px;height:120px;background:#fff;'
                    'border-radius:20px;filter:blur(6px);opacity:.7"></div><div style="position:absolute;right:-30px;top:60px;'
                    'width:240px;height:110px;background:#fff;border-radius:20px;filter:blur(7px);opacity:.6"></div>') + body
        if t["card"] == "brutal":
            body += (f'<div style="position:absolute;right:70px;top:380px;background:#111;color:#fff;font:700 28px Menlo;'
                     f'padding:10px 18px;transform:rotate(4deg)">MAGIC?</div>')
    else:
        lab = label_html(t, "STEP 1 · DICTIONARY TREE", "b")
        ttl = headline(t, ["Step", "1:", "the", "dictionary", "tree"], "tree") if t["label"] in ("caption", "none") else ""
        body = ""
        if ttl:
            body += (f'<div style="position:absolute;top:70px;left:80px;right:80px;text-align:center;font:62px/1.1 {hf};'
                     f'color:{t["ink"]}">{ttl}</div>')
        body += trie_svg(t)
        num = "lakhs → ~150"
        body += (f'<div style="position:absolute;right:70px;top:380px;width:330px;padding:28px 30px;{card_style(t)}">'
                 f'<div style="font:22px {t["mono"] if t["mono"] != "Hand" else "Hand"};color:{t["muted"]};letter-spacing:2px">'
                 f'{"POSSIBLE WORDS" if t["mono"] != "Hand" else "possible words"}</div>'
                 f'<div style="font:58px/1.15 {hf};color:{t["accent"] if t["card"] not in ("brutal", "sticky") else t["ink"]};margin-top:10px">{num}</div>'
                 f'<div style="font:24px {t["mono"] if t["mono"] != "Hand" else "Hand"};color:{t["muted"]};margin-top:12px">'
                 f'dead branches cut ✂</div></div>')
    return (f'<html><head><style>{FONT_CSS} html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}'
            f'body{{background:{t["pattern"] if t["pattern"] != "none" else "none"}, {t["bg"]};position:relative}}'
            f'</style></head><body>{lab}{body}</body></html>')


def shoot(html, png):
    hp = png.with_suffix(".html")
    hp.write_text(html, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    f"--window-size={W},{H}", f"--screenshot={png}", f"file://{hp}"],
                   check=True, capture_output=True)
    hp.unlink()


def catalog(dirs):
    tw, th, pad, top = 432, 384, 24, 70
    sheet = Image.new("RGB", (pad + 2 * (tw + pad) + 0, len(dirs) * (th + top) + pad), "#151515")
    sheet = Image.new("RGB", (2 * tw + 3 * pad, len(dirs) * (th + top + pad) + pad), "#151515")
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(str(FONTS / "Poppins-ExtraBold.ttf"), 34)
    y = pad
    for key, t in dirs:
        d.text((pad, y), f"{key.split('_')[0]} · {t['name']}", font=f, fill="#ffffff")
        for i, fr in enumerate(("a_hook", "b_step")):
            im = Image.open(HERE / key / f"{fr}.png").convert("RGB").resize((tw, th))
            sheet.paste(im, (pad + i * (tw + pad), y + top - 14))
        y += th + top + pad
    sheet.save(HERE / "catalog.jpg", quality=88)


if __name__ == "__main__":
    for key, t in T.items():
        d = HERE / key
        d.mkdir(exist_ok=True)
        shoot(page(t, "a"), d / "a_hook.png")
        shoot(page(t, "b"), d / "b_step.png")
        print("ok", key)
    catalog(list(T.items()))
    print(HERE / "catalog.jpg")
