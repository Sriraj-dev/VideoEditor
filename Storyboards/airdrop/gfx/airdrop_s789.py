"""Shared parts for AirDrop scenes 7, 8, 9 (they cut back-to-back, so the hand-over states must match exactly).

    s7 end  == s8 start : phones + bt_pair() + step_chip("1  Find", BLU)
    s8 end  == s9 start : phones + green_overlays() + mode tags + wifi_link + compare_panel()
"""
from vedit_manim import *  # noqa: F401,F403
from airdrop_base import *  # noqa: F401,F403

BT_ICON_S = 0.7          # size of the Bluetooth badge sitting on the middle of the link
MID = (L_POS + R_POS) / 2
BT_UP = 0.5              # how far the Bluetooth lane moves up in s8 to make room for Wi-Fi


# ---------- step chip (top-left) ----------
def step_chip(text, color):
    c = tag(text, color, size=0.36)
    return c.move_to([SAFE_LEFT + c.width / 2 + 0.05, SAFE_TOP - c.height / 2 - 0.05, 0])


# ---------- Bluetooth lane + badge between the phones ----------
def bt_pair(l, r):
    link = bt_link(l, r)
    icon = bt_icon(s=BT_ICON_S).move_to(MID)
    icon.set_z_index(2)
    return link, icon


# ---------- s8: "accepted" tick badge on a phone's top-right corner ----------
def tick_badge(ph):
    disc = Circle(radius=0.22, stroke_color=GRN, stroke_width=4).set_fill(tint(GRN, 0.45), opacity=1)
    mark = VMobject(stroke_color=WHITE, stroke_width=6).set_points_as_corners(
        [[-0.1, 0.0, 0], [-0.03, -0.08, 0], [0.11, 0.08, 0]])
    b = VGroup(glow(disc, GRN, layers=5, spread=12), mark)
    b.move_to(ph.get_corner(UR) + LEFT * 0.12 + DOWN * 0.12).set_z_index(3)
    return b


# ---------- s8: green outline drawn over a phone (phone itself is never touched) ----------
def green_outline(ph):
    body = ph[0][1]                      # the phone's outline shape
    o = body.copy().set_fill(opacity=0).set_stroke(GRN, width=5 * PHONE_S, opacity=1)
    g = glow(o, GRN, layers=8, spread=20)
    g.set_z_index(1)
    return g


def mode_tags(l, r):
    return VGroup(*[tag("Direct Wi-Fi mode", GRN, size=0.28).next_to(p, DOWN, buff=0.28) for p in (l, r)])


def wifi_half(a, b, width=26):
    """Half of the Wi-Fi channel, same style as wifi_link (used to grow it from both sides)."""
    return glow(Line(a, b, stroke_color=WIFI_COLOR, stroke_width=width, stroke_opacity=0.8), WIFI_COLOR,
                layers=8, spread=30)


# ---------- streams of data dots (positions are a pure function of time, so scenes can hand over) ----------
def stream_xy(t, x0, x1, y, rate, speed, t_on=-1e9, t_off=1e9, jitter=0.0):
    """Positions of the dots of a stream at time t. Dot k leaves x0 at k/rate (only between t_on and t_off)."""
    L = x1 - x0
    out = []
    k_hi = int(np.floor(min(t, t_off) * rate))
    k_lo = int(np.ceil(max(t - L / speed, t_on) * rate))
    for k in range(k_lo, k_hi + 1):
        d = (t - k / rate) * speed
        if 0 <= d <= L:
            dy = jitter * np.sin(k * 2.39996) if jitter else 0
            out.append((k, np.array([x0 + d, y + dy, 0])))
    return out


class Stream(VGroup):
    """A pool of glowing dots driven by a clock (call .tick(dt) from an updater or set .t)."""

    def __init__(self, n, x0, x1, y, rate, speed, t_on=-1e9, t_off=1e9, jitter=0.0, r=0.1, t0=0.0,
                 colors=(YEL, WHITE)):
        super().__init__()
        self.args = dict(x0=x0, x1=x1, y=y, rate=rate, speed=speed, t_on=t_on, t_off=t_off, jitter=jitter)
        self.t = t0
        for i in range(n):
            self.add(packet(colors[i % len(colors)], r=r))
        self.place()

    def place(self):
        pts = stream_xy(self.t, **self.args)
        for i, p in enumerate(self):
            if i < len(pts):
                k, xy = pts[i]
                p.move_to(xy)
            else:
                p.move_to([50, 50, 0])     # parked off-screen
        return self

    def run(self, t_start=None):
        """Start moving with the scene clock."""
        if t_start is not None:
            self.t = t_start

        def upd(m, dt):
            m.t += dt
            m.place()
        self.add_updater(upd)
        return self


# ---------- s8 end / s9 start: "Bluetooth vs Wi-Fi" speed comparison (upper area) ----------
CMP_Y = (1.2, 0.35)       # rows: Bluetooth, Wi-Fi
CMP_X = (-1.55, 3.55)     # lane start / end
CMP_LABEL_X = -2.6


def compare_rows():
    """Static parts: panel, the two row names, the two lanes. Returns (panel, bt_row, wifi_row)."""
    panel = RoundedRectangle(corner_radius=0.25, width=7.7, height=1.85, stroke_color=MUTE, stroke_width=2,
                             stroke_opacity=0.5, fill_color=PANEL, fill_opacity=0.9).move_to([0, sum(CMP_Y) / 2, 0])
    rows = []
    for name, col, y, w in (("Bluetooth", BLU, CMP_Y[0], 4), ("Wi-Fi", GRN, CMP_Y[1], 22)):
        txt = Text(name, font=HEAD, weight=BOLD, color=col).scale(0.34).move_to([CMP_LABEL_X, y, 0])
        lane = Line([CMP_X[0], y, 0], [CMP_X[1], y, 0], stroke_color=col, stroke_width=w,
                    stroke_opacity=0.75 if w > 10 else 0.9)
        rows.append(VGroup(txt, glow(lane, col, layers=6, spread=14 if w > 10 else 8)))
    return panel, rows[0], rows[1]


def compare_dots(t0=0.0):
    """Moving dots for the two lanes: 1 slow dot on Bluetooth, a fast crowd on Wi-Fi. t0 = clock at start."""
    bt = Stream(1, CMP_X[0] + 0.1, CMP_X[1] - 0.1, CMP_Y[0], rate=1 / 4.2, speed=1.2, r=0.07, t0=t0,
                colors=(WHITE,))
    wf = Stream(14, CMP_X[0] + 0.1, CMP_X[1] - 0.1, CMP_Y[1], rate=8, speed=4.5, jitter=0.05, r=0.07, t0=t0)
    for s in (bt, wf):
        s.set_z_index(2)
    return bt, wf
