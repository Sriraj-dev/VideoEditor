"""Scene 6: your data never leaves the room (LAN is local and fast).
Canvas: half (graphic top, speaker bottom). Cutaway. 8.2 s.
"""
from vedit_manim import *

DURATION = 8.2
ROOM_C = np.array([-1.65, -0.45, 0])   # where the phones sit after the zoom-out


# ---------- helpers ----------
def phone(color=BLU):
    """Outline phone icon: body, screen line, little speaker slot."""
    body = RoundedRectangle(corner_radius=0.12, width=0.62, height=1.05,
                            stroke_color=color, stroke_width=6, fill_color=PANEL, fill_opacity=1)
    slot = Line(LEFT * 0.09, RIGHT * 0.09, stroke_color=color, stroke_width=5).move_to(body.get_top() + DOWN * 0.12)
    btn = Circle(radius=0.045, stroke_color=color, stroke_width=4).move_to(body.get_bottom() + UP * 0.12)
    return VGroup(body, slot, btn)


def packet():
    """Small glowing yellow rounded square = a data packet."""
    halo = RoundedRectangle(corner_radius=0.08, width=0.34, height=0.34, stroke_width=0,
                            fill_color=YEL, fill_opacity=0.28)
    core = RoundedRectangle(corner_radius=0.05, width=0.2, height=0.2, stroke_width=0,
                            fill_color=YEL, fill_opacity=1)
    return VGroup(halo, core)


def cloud(color=MUTE):
    parts = [Circle(radius=r).move_to(p) for r, p in
             [(0.45, [-0.55, 0, 0]), (0.62, [0.05, 0.22, 0]), (0.45, [0.65, 0, 0]),
              (0.4, [0.05, -0.15, 0])]]
    base = RoundedRectangle(corner_radius=0.3, width=1.9, height=0.6).move_to([0.05, -0.2, 0])
    shape = Union(*parts, base)
    shape.set_stroke(color, 6).set_fill(PANEL, 1)
    return shape


def badge(text, color):
    t = Text(text, font=HEAD, weight=BOLD, color=BG).scale(0.46)
    r = RoundedRectangle(corner_radius=0.2, width=t.width + 0.5, height=t.height + 0.36,
                         stroke_width=0, fill_color=color, fill_opacity=1)
    return VGroup(r, t.move_to(r))


class S6(Explainer):
    def construct(self):
        # ---- the LAN: hotspot phone in the middle, 3 players around it ----
        hot = phone(GRN)
        players = VGroup(phone(), phone(), phone())
        hot.move_to(ROOM_C + UP * 0.05)
        for p, off in zip(players, [LEFT * 1.45 + UP * 0.95, RIGHT * 1.45 + UP * 0.95, DOWN * 1.35]):
            p.move_to(ROOM_C + off)
        hot_tag = Text("Hotspot", font=BODY, color=GRN).scale(0.3).next_to(hot, RIGHT, buff=0.12)
        lan = VGroup(players, hot, hot_tag)

        # Start big and centred, then shrink into the room at 1.4 s
        start_scale = 1.35
        lan.scale(start_scale).move_to([0, -0.55, 0])

        # Radio rings that keep pulsing out of the hotspot
        rings = VGroup(*[Circle(radius=0.1, stroke_color=GRN, stroke_width=5) for _ in range(3)])
        clock = {"t": 0.0}

        def ring_upd(g, dt):
            clock["t"] += dt
            s = hot.height / 1.05   # current zoom of the group
            for i, c in enumerate(g):
                k = ((clock["t"] / 1.4) + i / 3) % 1
                c.become(Circle(radius=(0.45 + 0.9 * k) * s, stroke_color=GRN,
                                stroke_width=5, stroke_opacity=0.75 * (1 - k)).move_to(hot))
        rings.add_updater(ring_upd)

        # Packets ping-pong between the hotspot and each player
        packets = VGroup(*[packet() for _ in range(3)])

        def pk_upd(g):
            for i, pk in enumerate(g):
                k = ((clock["t"] / 1.0) + i * 0.67) % 2
                a = k if k <= 1 else 2 - k            # 0 -> 1 -> 0
                a = 0.22 + 0.56 * rate_functions.ease_in_out_sine(a)   # stay in the gap, not under a phone
                p = hot.get_center() + (players[i].get_center() - hot.get_center()) * a
                pk.move_to(p)
        packets.add_updater(pk_upd)
        packets.set_z_index(5)   # keep packets above phones (play() re-adds the moving group on top)

        self.add(rings)
        self.play(LaggedStart(FadeIn(hot, scale=0.6), *[FadeIn(p, scale=0.6) for p in players],
                              FadeIn(hot_tag), lag_ratio=0.15), run_time=0.6)
        self.add(packets)

        # ---- 1.4 s "your data never leaves the room": zoom out, room wraps the group ----
        self.at(1.3)
        room = RoundedRectangle(corner_radius=0.35, width=4.25, height=4.05,
                                stroke_color=INK, stroke_width=6).move_to(ROOM_C + DOWN * 0.15)
        room_lbl = Text("Your room", font=HEAD, weight=BOLD, color=INK).scale(0.42)
        room_lbl.next_to(room, UP, buff=0.14).align_to(room, LEFT).shift(RIGHT * 0.15)
        self.play(lan.animate.scale(1 / start_scale).move_to(ROOM_C + DOWN * 0.15), run_time=0.6)
        self.play(Create(room), FadeIn(room_lbl, shift=DOWN * 0.2), run_time=0.5)
        caption = Text("Data never leaves the room", font=BODY, weight=BOLD, color=YEL).scale(0.5)
        caption.move_to([SAFE_X, SAFE_BOTTOM + caption.height / 2 + 0.05, 0])
        self.play(FadeIn(caption, shift=UP * 0.2), run_time=0.35)

        # ---- 3.0 s "internet": faded cloud far right/top, dashed path that gets crossed ----
        self.at(3.0)
        cl = cloud().scale(0.95).move_to([2.55, 1.35, 0])
        cl_lbl = Text("Internet", font=BODY, color=MUTE).scale(0.36).move_to(cl.get_center() + DOWN * 0.05)
        cloud_g = VGroup(cl, cl_lbl).set_opacity(0.55)
        path = DashedLine(room.get_right() + UP * 0.9, cl.get_left() + DOWN * 0.25,
                          dash_length=0.18, stroke_color=MUTE, stroke_width=6)
        self.play(FadeIn(cloud_g, shift=LEFT * 0.3), Create(path), run_time=0.45)

        self.at(3.45)
        mid = (path.get_start() + path.get_end()) / 2
        cross = VGroup(Line(UL, DR), Line(UR, DL)).set_stroke(RED, 11).scale(0.28).move_to(mid)
        self.play(GrowFromCenter(cross), path.animate.set_stroke(RED, opacity=0.6), run_time=0.3)

        # ---- 6.0 s "so fast": latency badges ----
        self.at(6.35)
        fast = badge("~2 ms", GRN).move_to([2.55, -0.55, 0])
        fast_arrow = Arrow(fast.get_left(), room.get_right() + DOWN * 0.1, buff=0.12, color=GRN,
                           stroke_width=8, tip_length=0.22)
        slow = badge("~50 ms", RED).next_to(cl, DOWN, buff=0.2)
        self.play(FadeIn(fast, scale=0.6), GrowArrow(fast_arrow), FadeIn(slow, scale=0.6), run_time=0.35)

        # ---- 7.3 s "no lag": pop ----
        self.at(7.55)
        nolag = Text("No lag!", font=PUNCH, color=GRN).scale(0.75).next_to(fast, DOWN, buff=0.35)
        self.play(FadeIn(nolag, scale=1.6), run_time=0.2)
        self.play(nolag.animate.scale(1.12), rate_func=there_and_back, run_time=0.2)

        self.end(DURATION)
