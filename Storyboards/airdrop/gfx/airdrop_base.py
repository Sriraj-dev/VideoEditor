"""Shared layout for every AirDrop Manim scene (half canvas 1080x960, frame 9 x 8 units, 1 unit = 120 px).

The two phones NEVER move between scenes: every scene starts by adding them with base_phones() (no intro
animation), so cuts between clips are invisible. Pixel centre = (540 + 120*x, 480 - 120*y).

    from vedit_manim import *
    from airdrop_base import *
"""
from vedit_manim import *  # noqa: F401,F403

PHONE_S = 1.25
L_POS = np.array([-2.6, -1.3, 0])     # px (228, 636)
R_POS = np.array([2.6, -1.3, 0])      # px (852, 636)
TOP_POS = np.array([0, 1.45, 0])      # router / icons row: px (540, 306)
PHONE_COLOR = BLU
BT_COLOR = BLU
WIFI_COLOR = GRN


def base_phones():
    """(left, right) kit phones at their fixed spots. Add with scene.add(*base_phones()), no animation."""
    return phone(PHONE_COLOR, PHONE_S).move_to(L_POS), phone(PHONE_COLOR, PHONE_S).move_to(R_POS)


def inner_points(l, r, dy=0):
    """Points on the inner edges of the phones (where links start/end)."""
    return l.get_right() + RIGHT * 0.12 + UP * dy, r.get_left() + LEFT * 0.12 + UP * dy


def dotted_link(l, r, color=INK):
    a, b = inner_points(l, r)
    return DashedLine(a, b, dash_length=0.08, dashed_ratio=0.45, stroke_color=color, stroke_width=4,
                      stroke_opacity=0.55)


def bt_icon(color=BT_COLOR, s=1.0):
    """Bluetooth rune inside a glowing circle."""
    h = 0.5
    rune = VMobject(stroke_color=WHITE, stroke_width=6).set_points_as_corners([
        [-0.17, 0.13, 0], [0.17, -0.15, 0], [0, -h / 2 - 0.03, 0], [0, h / 2 + 0.03, 0], [0.17, 0.15, 0],
        [-0.17, -0.13, 0]])
    ring = Circle(radius=0.42, stroke_color=color, stroke_width=5).set_fill(tint(color, 0.35), opacity=1)
    return VGroup(glow(ring, color), rune).scale(s)


def bt_link(l, r):
    """Thin blue Bluetooth lane between the phones."""
    a, b = inner_points(l, r)
    return glow(Line(a, b, stroke_color=BT_COLOR, stroke_width=4), BT_COLOR, layers=5, spread=10)


def wifi_link(l, r, width=26):
    """Wide glowing green Wi-Fi channel between the phones."""
    a, b = inner_points(l, r)
    return glow(Line(a, b, stroke_color=WIFI_COLOR, stroke_width=width, stroke_opacity=0.8), WIFI_COLOR,
                layers=8, spread=30)


class Ref(Explainer):
    """Reference still: backdrop + phones + dotted link (for the stickman overlay to line up with)."""
    bg = "polish"

    def construct(self):
        l, r = base_phones()
        self.add(l, r, dotted_link(l, r))
        self.wait(0.2)


def data_cable(l, r, color=INK):
    """U-shaped data cable: from the bottom of the left phone, down, along the bottom, up into the right phone.
    Returns VGroup(glowing cable, left plug, right plug). `.path` = the bare cable curve (left -> right),
    use it for MoveAlongPath / send(path=...)."""
    plug_w, plug_h, low = 0.26, 0.2, -3.05
    plugs = VGroup()
    for p in (l, r):
        plug = RoundedRectangle(corner_radius=0.05, width=plug_w, height=plug_h, stroke_color=color, stroke_width=3,
                                fill_color=tint(color, 0.45), fill_opacity=1)
        plugs.add(plug.next_to(p.get_bottom(), DOWN, buff=0.02))
    xl, xr, y0, rad = l.get_center()[0], r.get_center()[0], plugs[0].get_bottom()[1], 0.45
    path = VMobject()
    path.set_points_as_corners([[xl, y0, 0], [xl, low + rad, 0]])
    path.append_points(ArcBetweenPoints([xl, low + rad, 0], [xl + rad, low, 0], angle=PI / 2).points)
    path.append_points(Line([xl + rad, low, 0], [xr - rad, low, 0]).points)
    path.append_points(ArcBetweenPoints([xr - rad, low, 0], [xr, low + rad, 0], angle=PI / 2).points)
    path.append_points(Line([xr, low + rad, 0], [xr, y0, 0]).points)
    wire_ = path.copy().set_stroke(color, width=7, opacity=0.85).set_fill(opacity=0)
    g = VGroup(glow(wire_, color, layers=5, spread=12, opacity=0.5), plugs[0], plugs[1])
    g.path = path
    return g


def combo_links(l, r):
    """AirDrop = both lanes at once (s6 end, s7 start). Returns VGroup(bt_line, bt_icon, wifi_line, wifi_icon_small).
    Blue Bluetooth lane 0.2 above the phones' middle, green Wi-Fi lane 0.2 below it (0.4 apart). The two icons sit
    off-centre (BT at x=-0.9 on the blue lane, Wi-Fi at x=+0.9 on the green lane) so they don't collide."""
    a1, b1 = inner_points(l, r, dy=0.2)
    bt_line = glow(Line(a1, b1, stroke_color=BT_COLOR, stroke_width=4), BT_COLOR, layers=5, spread=10)
    bti = bt_icon(s=0.65).move_to([-0.9, a1[1], 0])
    a2, b2 = inner_points(l, r, dy=-0.2)
    wifi_line = glow(Line(a2, b2, stroke_color=WIFI_COLOR, stroke_width=14, stroke_opacity=0.8), WIFI_COLOR,
                     layers=6, spread=18)
    ring = Circle(radius=0.28, stroke_color=WIFI_COLOR, stroke_width=4).set_fill(tint(WIFI_COLOR, 0.35), opacity=1)
    w = wifi_icon(WHITE, 0.4)
    w.shift(-w[1].get_center() + DOWN * 0.1)      # wifi dot a bit below the ring centre so the arcs sit centred
    wfi = VGroup(glow(ring, WIFI_COLOR, layers=6, spread=14), w).move_to([0.9, a2[1], 0])
    return VGroup(bt_line, bti, wifi_line, wfi)


def combo_labels(combo):
    """Small 'Bluetooth' (blue, above the blue lane, right half) and 'Wi-Fi' (green, below the green lane, left half)."""
    bt_line, _, wifi_line, _ = combo
    y_bt, y_wf = bt_line[1].get_y(), wifi_line[1].get_y()
    btl = Text("Bluetooth", font=HEAD, weight=BOLD, color=BT_COLOR).scale(0.36).move_to([0.9, y_bt + 0.3, 0])
    wfl = Text("Wi-Fi", font=HEAD, weight=BOLD, color=WIFI_COLOR).scale(0.36).move_to([-0.9, y_wf - 0.3, 0])
    return VGroup(btl, wfl)


def combo_title():
    """'AirDrop = Bluetooth + Wi-Fi' on one line at the top (yellow, kit title look)."""
    t = label("AirDrop = Bluetooth + Wi-Fi", size=0.56, color=YEL, font=HEAD, width=40)
    if t.width > SAFE_W:
        t.scale_to_fit_width(SAFE_W)
    return t.move_to([SAFE_X, SAFE_TOP - t.height / 2 - 0.1, 0])
