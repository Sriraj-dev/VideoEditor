"""Brand kit for Manim scenes in our 9:16 explainers.

Every custom scene starts with:   from vedit_manim import *
and subclasses Explainer. You get:
  - 1080x1920 @ 30 fps, frame 9 x 16 units (1 unit = 120 px), brand fonts registered
  - colours: YEL, GRN, RED, BLU, PUR, ORG, INK, PANEL, BG
  - SAFE_TOP / SAFE_BOTTOM / SAFE_LEFT / SAFE_RIGHT / SAFE_X (Instagram UI-free area, in units)
  - box(text), label(text), title(text), wrap(text), flow_arrow(a, b), packet_along(path)
  - self.at(t): wait until t seconds into the clip, so things appear exactly when you say them
  - MathTex / Tex work too (TinyTeX is installed)
  - CANVAS (from env VEDIT_CANVAS): which layout the clip is drawn for
        full  1080x1920, frame 9 x 16   graphic is the whole screen (cutaway or overlay)
        half  1080x960,  frame 9 x 8    split layout: graphic fills one half, speaker the other
        pip   1080x1920, frame 9 x 16   graphic full screen, speaker's face bubble bottom-right:
                                        SAFE_BOTTOM is raised so nothing goes under the bubble

Render with:  vedit manim <file.py> <SceneName> [--overlay] [--canvas full|half|pip]
"""
import glob
import os
import textwrap
from pathlib import Path

import manimpango
from manim import *  # noqa: F401,F403

HOME = Path(os.environ.get("VEDIT_HOME") or Path(__file__).resolve().parents[1])
for _f in glob.glob(str(HOME / "Brand Kit" / "fonts" / "*.ttf")):
    manimpango.register_font(_f)

CANVAS = os.environ.get("VEDIT_CANVAS", "full")
HALF = CANVAS == "half"
config.pixel_width, config.pixel_height, config.frame_rate = 1080, (960 if HALF else 1920), 30
config.frame_width, config.frame_height = 9, (8 if HALF else 16)

HEAD, BODY, PUNCH = "Montserrat", "Poppins", "Anton"
YEL, GRN, RED, BLU, PUR, ORG = "#FFE500", "#4BE37A", "#FF5A5A", "#4DA3FF", "#B469FF", "#FF8A2A"
INK, MUTE, PANEL, BG = "#F2F2F2", "#9A9AA6", "#1B1B22", "#0E0E12"
PALETTE = [BLU, YEL, GRN, PUR, ORG, RED]

PX = 120.0  # pixels per unit
if HALF:   # one half of a split screen: small margins; top 200 px may sit under Instagram's top bar
    SAFE_TOP = 4 - 200 / PX          # 2.33
    SAFE_BOTTOM = -4 + 50 / PX       # -3.58
    SAFE_LEFT = -4.5 + 70 / PX       # -3.92
    SAFE_RIGHT = 4.5 - 70 / PX       # 3.92
else:
    SAFE_TOP = 8 - 260 / PX          # 5.83
    SAFE_BOTTOM = 8 - (1040 if CANVAS == "pip" else 1480) / PX   # pip: stay above the face bubble (-0.67)
    SAFE_LEFT = -4.5 + 70 / PX       # -3.92
    SAFE_RIGHT = -4.5 + 930 / PX     # 3.25
SAFE_X = (SAFE_LEFT + SAFE_RIGHT) / 2
SAFE_W = SAFE_RIGHT - SAFE_LEFT


def wrap(text, width=18):
    """Balanced wrap: lines of similar length, no lonely last word."""
    if "\n" in text or len(text) <= width:
        return text
    n = -(-len(text) // width)
    w = -(-len(text) // n) + 2
    lines = textwrap.wrap(text, w)
    while len(lines) > n and w < width + 6:
        w += 1; lines = textwrap.wrap(text, w)
    return "\n".join(lines) or text


def label(text, size=0.42, color=INK, font=BODY, width=22):
    """Text that wraps onto centred lines."""
    lines = [Text(l, font=font, color=color).scale(size) for l in wrap(text, width).split("\n")]
    return VGroup(*lines).arrange(DOWN, buff=0.14 * size / 0.42)


def title(text, color=YEL, size=0.62):
    t = label(text, size=size, color=color, font=HEAD, width=20)
    if t.width > SAFE_W:
        t.scale_to_fit_width(SAFE_W)
    return t.move_to([SAFE_X, SAFE_TOP - t.height / 2 - 0.1, 0])


def box(text, color=BLU, min_w=0, size=0.42, width=16, fill=PANEL):
    t = label(text, size=size, width=width)
    r = RoundedRectangle(corner_radius=0.22, width=max(t.width + 0.7, min_w), height=t.height + 0.55,
                         stroke_color=color, stroke_width=7, fill_color=fill, fill_opacity=0.95)
    return VGroup(r, t.move_to(r))


def flow_arrow(a, b, color=INK, buff=0.12):
    return Arrow(a.get_critical_point(DOWN if b.get_y() < a.get_y() - 0.3 else RIGHT if b.get_x() > a.get_x() else LEFT),
                 b.get_critical_point(UP if b.get_y() < a.get_y() - 0.3 else LEFT if b.get_x() > a.get_x() else RIGHT),
                 buff=buff, color=color, stroke_width=11, max_tip_length_to_length_ratio=0.4, tip_length=0.28)


def packet_along(scene, path, color=YEL, run_time=1.2):
    """A glowing dot that travels along a path (arrow/curve): shows data/energy moving."""
    dot = Dot(radius=0.14, color=color).set_glow_factor(1) if hasattr(Dot, "set_glow_factor") else Dot(radius=0.14, color=color)
    halo = Circle(radius=0.26, stroke_width=0, fill_color=color, fill_opacity=0.3)
    g = VGroup(halo, dot).move_to(path.get_start())
    scene.add(g)
    scene.play(MoveAlongPath(g, path), run_time=run_time, rate_func=rate_functions.ease_in_out_sine)
    scene.remove(g)


class Explainer(Scene):
    """Base scene. bg = "dark" (full-screen cutaway) or "none" (transparent overlay, use --overlay)."""
    bg = "dark"

    def setup(self):
        if self.bg == "dark":
            self.camera.background_color = BG

    def at(self, t):
        """Wait until `t` seconds from the start of this clip (sync with the voice)."""
        now = self.renderer.time
        if t > now + 1 / 30:
            self.wait(t - now)

    def end(self, total=None, fade=0.25):
        if total:
            self.at(total - fade)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=fade)


class Flow(Explainer):
    """Data-driven flowchart: steps appear one by one (vertical chain or a cycle), then a 'packet' runs through.
    Set class attributes STEPS, TITLE, TIMES, LAYOUT ("vertical"|"cycle"), PACKET, TOTAL before rendering."""
    STEPS, TITLE, TIMES, LAYOUT, PACKET, TOTAL, COLORS = ["A", "B", "C"], "", None, "vertical", True, None, None

    def construct(self):
        steps = self.STEPS
        n = len(steps)
        times = self.TIMES or [0.3 + i * 0.9 for i in range(n)]
        cols = self.COLORS or [PALETTE[i % len(PALETTE)] for i in range(n)]
        top = SAFE_TOP
        if self.TITLE:
            t = title(self.TITLE)
            self.play(FadeIn(t, shift=DOWN * 0.3), run_time=0.3)
            top = t.get_bottom()[1] - 0.6
        sz = 0.5 if n <= 4 else 0.42
        boxes = VGroup(*[box(s, color=c, size=sz, width=20) for s, c in zip(steps, cols)])
        if self.LAYOUT != "cycle":        # same width for a tidy column
            w = max(b[0].width for b in boxes)
            boxes = VGroup(*[box(s, color=c, size=sz, width=20, min_w=w) for s, c in zip(steps, cols)])
        arrows = []
        if self.LAYOUT == "cycle":
            r = min(SAFE_W / 2 - 0.9, (top - SAFE_BOTTOM) / 2 - 0.9)
            cy = (top + SAFE_BOTTOM) / 2
            for i, b in enumerate(boxes):
                ang = PI / 2 - TAU * i / n
                b.move_to([SAFE_X + r * np.cos(ang), cy + r * np.sin(ang), 0])
                if b.width > r * 1.3:
                    b.scale_to_fit_width(r * 1.3)
            for i in range(n):
                a, b = boxes[i], boxes[(i + 1) % n]
                arrows.append(CurvedArrow(a.get_center(), b.get_center(), angle=-TAU / (n + 1), color=INK, stroke_width=7)
                              .scale(0.55, about_point=(a.get_center() + b.get_center()) / 2))
        else:
            gap = 0.95
            boxes.arrange(DOWN, buff=gap)
            avail = top - SAFE_BOTTOM
            boxes.scale(min(avail / boxes.height, SAFE_W / boxes.width, 1.3))   # use the space, but stay inside
            if boxes.width > SAFE_W:
                boxes.scale_to_fit_width(SAFE_W)
            boxes.move_to([SAFE_X, (top + SAFE_BOTTOM) / 2, 0])
            arrows = [flow_arrow(boxes[i], boxes[i + 1]) for i in range(n - 1)]
        for i, b in enumerate(boxes):
            self.at(times[i] - 0.25)
            anims = [FadeIn(b, scale=0.6)]
            if i > 0 and (self.LAYOUT != "cycle" or True):
                anims.insert(0, GrowArrow(arrows[i - 1]) if isinstance(arrows[i - 1], Arrow) else Create(arrows[i - 1]))
            self.play(*anims, run_time=0.35)
        if self.LAYOUT == "cycle":
            self.play(Create(arrows[-1]), run_time=0.3)
        if self.PACKET:
            for a in arrows:
                packet_along(self, a, run_time=0.45)
        self.wait(0.6)
        if self.TOTAL:
            self.end(self.TOTAL)


# =====================================================================================================
# POLISH KIT (2026-11-27): the "premium" Manim look. Use these instead of drawing flat outline icons.
#   glow(m)                neon glow behind any shape (stacked soft strokes)
#   tint(c, a)             colour mixed toward the background (for soft fills)
#   Backdrop()             subtle radial light + faint dot grid (add first, or use bg = "polish")
#   pc(), laptop(), phone(), router(), server(), cloud(), switch_box()   ONE shared icon set, glowing
#   node_on(icon, color)   light an icon up (stroke + glow change colour), node_off(icon) back
#   packet(color)          glowing data packet (core + halo)
#   wire(a, b)             soft cable between two icons;  send(scene, a, b, ...) packet with a fading trail
#   tag(text, color)       pill-shaped label (IP addresses, names)
# Rules of the look: dark background with depth, fills = tint of the stroke colour (never flat grey),
# 1-2 accent colours per scene, everything that "carries data" glows, motion eased (smooth / ease_out_back).
# =====================================================================================================

def tint(c, a=0.18):
    """`c` mixed toward the background: a soft fill that matches the outline."""
    return interpolate_color(ManimColor(BG), ManimColor(c), a)


def glow(m, color=None, layers=10, spread=26, opacity=0.9):
    """Neon glow: soft, wider copies of the outline behind `m`. Returns VGroup(glow, m)."""
    color = color or m.get_stroke_color()
    halo = VGroup()
    for i in range(layers):
        k = (i + 1) / layers
        c = m.copy().set_fill(opacity=0).set_stroke(color, width=m.get_stroke_width() + spread * k,
                                                     opacity=opacity * (1 - k) ** 1.6 / layers * 3)
        halo.add(c)
    return VGroup(halo, m)


class Backdrop(VGroup):
    """Depth instead of a flat colour: soft radial light in the middle, dark edges, faint dot grid."""
    def __init__(self, color=BLU, center=ORIGIN, grid=True):
        super().__init__()
        fw, fh = config.frame_width, config.frame_height
        n = 48   # many faint layers = smooth light, no visible rings
        for i in range(n):
            k = i / (n - 1)
            self.add(Circle(radius=0.3 + k * max(fw, fh) * 0.7, stroke_width=0,
                            fill_color=color, fill_opacity=0.0075 * (1 - k) ** 0.8).move_to(center))
        if grid:
            dots = VGroup(*[Dot([x, y, 0], radius=0.018, color=INK, fill_opacity=0.10)
                            for x in np.arange(-fw / 2 + 0.25, fw / 2, 0.5)
                            for y in np.arange(-fh / 2 + 0.25, fh / 2, 0.5)])
            self.add(dots)
        self.set_z_index(-100)


def _device(shape, color, inner=()):
    """Outline + tinted fill + glow; `inner` = detail shapes drawn on top."""
    shape.set_stroke(color, width=5).set_fill(tint(color, 0.22), opacity=1)
    g = glow(shape, color)
    dev = VGroup(g, *inner)
    dev.color_ = color
    return dev


def pc(color=BLU, s=1.0):
    """Desktop computer: glowing screen with a lit display, stand and base."""
    scr = RoundedRectangle(corner_radius=0.1, width=1.3, height=0.85)
    disp = RoundedRectangle(corner_radius=0.06, width=1.1, height=0.66, stroke_width=0,
                            fill_color=color, fill_opacity=0.16).move_to(scr)
    shine = Polygon(disp.get_corner(UL) + RIGHT * 0.05 + DOWN * 0.05, disp.get_corner(UL) + RIGHT * 0.42 + DOWN * 0.05,
                    disp.get_corner(UL) + RIGHT * 0.18 + DOWN * 0.6, disp.get_corner(UL) + RIGHT * 0.05 + DOWN * 0.6,
                    stroke_width=0, fill_color=WHITE, fill_opacity=0.06)
    neck = Rectangle(width=0.14, height=0.18, stroke_width=0, fill_color=color, fill_opacity=0.6).next_to(scr, DOWN, buff=0)
    base = RoundedRectangle(corner_radius=0.05, width=0.6, height=0.08, stroke_width=0,
                            fill_color=color, fill_opacity=0.8).next_to(neck, DOWN, buff=0)
    d = _device(scr, color, (disp, shine, neck, base))
    return d.scale(s)


def laptop(color=BLU, s=1.0):
    lid = RoundedRectangle(corner_radius=0.08, width=1.2, height=0.78)
    disp = RoundedRectangle(corner_radius=0.05, width=1.04, height=0.62, stroke_width=0,
                            fill_color=color, fill_opacity=0.16).move_to(lid)
    deck = Polygon([-0.78, 0, 0], [0.78, 0, 0], [0.66, 0.1, 0], [-0.66, 0.1, 0], stroke_width=0,
                   fill_color=color, fill_opacity=0.8).next_to(lid, DOWN, buff=0.02)
    return _device(lid, color, (disp, deck)).scale(s)


def phone(color=BLU, s=1.0, icon=None):
    """Phone; icon = "hotspot" | "wifi" | None."""
    body = RoundedRectangle(corner_radius=0.16, width=0.72, height=1.3)
    disp = RoundedRectangle(corner_radius=0.1, width=0.6, height=1.08, stroke_width=0,
                            fill_color=color, fill_opacity=0.16).move_to(body)
    notch = RoundedRectangle(corner_radius=0.03, width=0.2, height=0.06, stroke_width=0,
                             fill_color=BG, fill_opacity=1).move_to(body.get_top() + DOWN * 0.11)
    inner = [disp, notch]
    if icon:
        inner.append(wifi_icon(GRN if icon == "hotspot" else color, 0.5).move_to(body.get_center() + DOWN * 0.02))
    return _device(body, color, inner).scale(s)


def wifi_icon(color=GRN, s=1.0):
    dot = Dot(radius=0.07, color=color)
    arcs = VGroup(*[Arc(radius=r, start_angle=PI / 4, angle=PI / 2, color=color, stroke_width=7)
                    .move_arc_center_to(dot.get_center()) for r in (0.2, 0.36, 0.52)])
    return VGroup(glow(VGroup(*arcs), color, layers=4, spread=8), dot).scale(s)


def router(color=GRN, s=1.0):
    body = RoundedRectangle(corner_radius=0.14, width=1.6, height=0.55)
    leds = VGroup(*[Dot(radius=0.05, color=color) for _ in range(4)]).arrange(RIGHT, buff=0.16).move_to(body)
    ants = VGroup(*[RoundedRectangle(corner_radius=0.04, width=0.09, height=0.6, stroke_width=0, fill_color=color,
                                     fill_opacity=0.85).next_to(body, UP, buff=0).shift(RIGHT * dx).rotate(-dx * 0.25)
                    for dx in (-0.5, 0.5)])
    return _device(body, color, (glow(leds, color, layers=3, spread=6), ants)).scale(s)


def switch_box(color=None, s=1.0):
    color = color or MUTE
    body = RoundedRectangle(corner_radius=0.12, width=1.3, height=0.48)
    ports = VGroup(*[RoundedRectangle(corner_radius=0.02, width=0.12, height=0.1, stroke_width=0, fill_color=color,
                                      fill_opacity=0.9) for _ in range(5)]).arrange(RIGHT, buff=0.08).move_to(body)
    return _device(body, color, (ports,)).scale(s)


def server(color=PUR, s=1.0):
    units = VGroup(*[RoundedRectangle(corner_radius=0.08, width=1.1, height=0.36) for _ in range(3)]).arrange(DOWN, buff=0.06)
    leds = VGroup(*[Dot(radius=0.045, color=GRN).move_to(u.get_right() + LEFT * 0.18) for u in units])
    for u in units:
        u.set_stroke(color, width=5).set_fill(tint(color, 0.22), opacity=1)
    return VGroup(glow(units, color), leds).scale(s)


def cloud(color=INK, s=1.0, text=None):
    parts = [Circle(radius=r).move_to([x, y, 0]) for r, x, y in ((0.42, -0.45, 0), (0.55, 0.05, 0.18), (0.4, 0.55, 0))]
    base = RoundedRectangle(corner_radius=0.3, width=1.8, height=0.6).move_to([0.05, -0.12, 0])
    shape = Union(*parts, base)
    inner = [label(text, size=0.3, color=color, font=HEAD).move_to(shape).shift(DOWN * 0.05)] if text else []
    return _device(shape, color, inner).scale(s)


def node_on(icon, color=YEL):
    """Animation: light an icon up (outline + glow change colour)."""
    return icon[0].animate.set_stroke(color)


def node_off(icon):
    return icon[0].animate.set_stroke(icon.color_)


def packet(color=YEL, r=0.13):
    core = RoundedRectangle(corner_radius=0.05, width=r * 2, height=r * 2, stroke_width=0, fill_color=color, fill_opacity=1)
    halos = VGroup(*[Circle(radius=r * k, stroke_width=0, fill_color=color, fill_opacity=0.13 / k)
                     for k in (1.6, 2.4, 3.4)])
    return VGroup(halos, core)


def wire(a, b, color=MUTE, width=4, opacity=0.55):
    """Soft cable between two mobjects/points (edge to edge)."""
    pa = a if isinstance(a, np.ndarray) else a.get_center()
    pb = b if isinstance(b, np.ndarray) else b.get_center()
    ln = Line(pa, pb, stroke_color=color, stroke_width=width, stroke_opacity=opacity)
    if not isinstance(a, np.ndarray):
        ln.put_start_and_end_on(pa + (pb - pa) * min(0.45, (max(a.width, a.height) * 0.42) / np.linalg.norm(pb - pa)),
                                pb)
    if not isinstance(b, np.ndarray):
        s, e = ln.get_start(), ln.get_end()
        ln.put_start_and_end_on(s, e - (e - s) * min(0.45, (max(b.width, b.height) * 0.42) / np.linalg.norm(e - s)))
    return ln


def send(scene, a, b, color=YEL, run_time=0.8, trail=True, light=True, path=None):
    """Glowing packet from a to b (mobjects or points) with a fading comet trail; the target flashes on arrival."""
    pa = a if isinstance(a, np.ndarray) else a.get_center()
    pb = b if isinstance(b, np.ndarray) else b.get_center()
    path = path or Line(pa, pb)
    p = packet(color).move_to(path.get_start())
    extra = []
    if trail:
        tr = TracedPath(p.get_center, stroke_color=color, stroke_width=7, dissipating_time=0.35, stroke_opacity=[0, 0.9])
        scene.add(tr); extra.append(tr)
    scene.add(p)
    scene.play(MoveAlongPath(p, path), run_time=run_time, rate_func=rate_functions.ease_in_out_cubic)
    scene.remove(p)
    if light and not isinstance(b, np.ndarray):
        scene.play(Flash(pb, color=color, line_length=0.18, flash_radius=max(b.width, b.height) * 0.6,
                         num_lines=10, run_time=0.35))
    for e in extra:
        scene.remove(e)


def tag(text, color=GRN, size=0.3):
    t = Text(text, font=HEAD, weight=BOLD, color=color).scale(size)
    pill = RoundedRectangle(corner_radius=t.height * 0.9, width=t.width + 0.36, height=t.height + 0.26,
                            stroke_color=color, stroke_width=3, fill_color=tint(color, 0.18), fill_opacity=1)
    return VGroup(glow(pill, color, layers=4, spread=8, opacity=0.35), t.move_to(pill))


def keyboard(color=BLU, s=1.0):
    """Keyboard: glowing body with 3 rows of keys and a space bar."""
    body = RoundedRectangle(corner_radius=0.12, width=1.5, height=0.72)
    keys = VGroup()
    for row, y in enumerate((0.17, 0.0)):
        for i in range(7):
            keys.add(RoundedRectangle(corner_radius=0.02, width=0.13, height=0.11, stroke_width=0, fill_color=color,
                                      fill_opacity=0.75).move_to([-0.54 + i * 0.18 + row * 0.04, y, 0]))
    keys.add(RoundedRectangle(corner_radius=0.03, width=0.7, height=0.1, stroke_width=0, fill_color=color,
                              fill_opacity=0.75).move_to([0, -0.18, 0]))
    return _device(body, color, (keys,)).scale(s)


def mouse(color=BLU, s=1.0):
    """Computer mouse seen from above: rounded body, button split, scroll wheel."""
    body = RoundedRectangle(corner_radius=0.3, width=0.62, height=0.95)
    split = Line([0, 0.47, 0], [0, 0.08, 0], stroke_color=color, stroke_width=3, stroke_opacity=0.8)
    btn = Line([-0.31, 0.08, 0], [0.31, 0.08, 0], stroke_color=color, stroke_width=3, stroke_opacity=0.8)
    wheel = RoundedRectangle(corner_radius=0.04, width=0.08, height=0.18, stroke_width=0, fill_color=color,
                             fill_opacity=0.9).move_to([0, 0.27, 0])
    return _device(body, color, (split, btn, wheel)).scale(s)


def speaker(color=BLU, s=1.0):
    """Speaker box: tweeter + woofer."""
    body = RoundedRectangle(corner_radius=0.12, width=0.72, height=1.0)
    tw = Circle(radius=0.08, stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=0.5).move_to([0, 0.27, 0])
    wf = Circle(radius=0.22, stroke_color=color, stroke_width=4, fill_color=color, fill_opacity=0.18).move_to([0, -0.15, 0])
    cap = Dot([0, -0.15, 0], radius=0.06, color=color)
    return _device(body, color, (tw, wf, cap)).scale(s)


def battery(level=1.0, s=1.0, outline=INK):
    """Battery (horizontal) filled to `level` (0..1); fill goes green -> orange -> red as it drains."""
    body = RoundedRectangle(corner_radius=0.12, width=1.3, height=0.62, stroke_color=outline, stroke_width=5)
    body.set_fill(tint(outline, 0.1), opacity=1)
    nub = RoundedRectangle(corner_radius=0.04, width=0.1, height=0.26, stroke_width=0, fill_color=outline,
                           fill_opacity=0.9).next_to(body, RIGHT, buff=0.03)
    lv = max(0.0, min(1.0, level))
    c = interpolate_color(ManimColor(ORG), ManimColor(GRN), (lv - 0.5) * 2) if lv > 0.5 else \
        interpolate_color(ManimColor(RED), ManimColor(ORG), lv * 2)
    fw = max(0.02, 1.12 * lv)
    fill = RoundedRectangle(corner_radius=0.05, width=fw, height=0.44, stroke_width=0, fill_color=c, fill_opacity=1)
    fill.move_to(body.get_left() + RIGHT * (0.09 + fw / 2))
    return VGroup(glow(body, c, layers=6, spread=16), nub, glow(fill, c, layers=3, spread=8, opacity=0.5)).scale(s)


def clock(color=YEL, s=1.0):
    """Clock face with two hands (hands = last item, rotate it about the centre)."""
    face = Circle(radius=0.36, stroke_color=color, stroke_width=5).set_fill(tint(color, 0.18), opacity=1)
    hands = VGroup(Line(ORIGIN, UP * 0.24, stroke_color=color, stroke_width=5),
                   Line(ORIGIN, RIGHT * 0.17, stroke_color=color, stroke_width=5), Dot(radius=0.04, color=color))
    return VGroup(glow(face, color, layers=5, spread=12), hands).scale(s)


_old_setup = Explainer.setup


def _setup(self):
    _old_setup(self)
    if self.bg == "polish":
        self.camera.background_color = BG
        self.add(Backdrop(getattr(self, "backdrop_color", BLU)))


Explainer.setup = _setup
