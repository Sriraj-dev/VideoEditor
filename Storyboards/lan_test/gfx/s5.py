"""Scene 5: how the router knows who's who (local addresses + packets, router = postman).
Canvas: half (1080x960, graphic top half). Mode: cutaway. Duration 17.15 s.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "pipeline"))
from vedit_manim import *  # noqa: E402,F401,F403

DURATION = 17.15

# ---------- layout (half canvas: x -3.92..3.92, y -3.58..2.33) ----------
ROUTER_POS = np.array([0, 0.95, 0])
PLAYER_Y = -1.75
PLAYERS = [("You", -2.8, "192.168.1.5"), ("Friend 1", 0.0, "192.168.1.6"), ("Friend 2", 2.8, "192.168.1.7")]


# ---------- helpers ----------
def phone(w=0.72, h=1.15, color=BLU):
    """Simple phone icon: blue outline, dark screen, little speaker slot."""
    body = RoundedRectangle(corner_radius=0.12, width=w, height=h, stroke_color=color, stroke_width=6,
                            fill_color=PANEL, fill_opacity=1)
    slot = Line(LEFT * w * 0.15, RIGHT * w * 0.15, stroke_color=color, stroke_width=4).move_to(body.get_top() + DOWN * 0.11)
    dot = Circle(radius=0.035, stroke_width=3, stroke_color=color).move_to(body.get_bottom() + UP * 0.1)
    return VGroup(body, slot, dot)


def packet(size=0.3):
    """Data packet: small glowing yellow rounded square."""
    core = RoundedRectangle(corner_radius=0.06, width=size, height=size, stroke_width=0, fill_color=YEL, fill_opacity=1)
    glow = RoundedRectangle(corner_radius=0.12, width=size * 1.9, height=size * 1.9, stroke_width=0,
                            fill_color=YEL, fill_opacity=0.25)
    return VGroup(glow, core)


def tag(text):
    """IP address tag under a player."""
    t = Text(text, font=BODY, color=INK).scale(0.42)
    r = RoundedRectangle(corner_radius=0.14, width=t.width + 0.3, height=t.height + 0.28, stroke_color=GRN,
                         stroke_width=5, fill_color=PANEL, fill_opacity=1)
    return VGroup(r, t.move_to(r))


def magnifier(r=0.3):
    lens = Circle(radius=r, stroke_color=INK, stroke_width=7, fill_color=INK, fill_opacity=0.08)
    handle = Line(ORIGIN, (DOWN + RIGHT) * r * 0.9, stroke_color=INK, stroke_width=10)
    handle.shift(lens.point_at_angle(-PI / 4) - handle.get_start())
    return VGroup(lens, handle)


def ring_pulse(center, n=3, color=GRN):
    """Radio rings expanding out of the hotspot."""
    rings = [Circle(radius=0.55, stroke_color=color, stroke_width=5).move_to(center) for _ in range(n)]
    return LaggedStart(*[AnimationGroup(r.animate(rate_func=linear).scale(2.0).set_stroke(opacity=0), )
                         for r in rings], lag_ratio=0.3), rings


class S5(Explainer):
    def construct(self):
        # --- the hotspot phone (router) in the centre top, players below ---
        router = phone(0.92, 1.35).move_to(ROUTER_POS)
        router_name = Text("Router (hotspot)", font=BODY, color=BLU).scale(0.42).next_to(router, RIGHT, buff=0.3)

        players, names, links = [], [], []
        for name, x, _ in PLAYERS:
            p = phone().move_to([x, PLAYER_Y, 0])
            n = Text(name, font=BODY, color=INK).scale(0.42).next_to(p, DOWN, buff=0.14)
            players.append(p); names.append(n)
        # faint paths router -> each player (packets travel along these)
        start = router.get_bottom() + DOWN * 0.08
        for p in players:
            links.append(DashedLine(start, p.get_top() + UP * 0.08, dash_length=0.12, stroke_color=MUTE,
                                    stroke_width=3, stroke_opacity=0.6))

        self.play(FadeIn(router, scale=0.7), FadeIn(router_name), run_time=0.3)
        self.play(LaggedStart(*[FadeIn(VGroup(p, n), shift=UP * 0.2) for p, n in zip(players, names)], lag_ratio=0.25),
                  *[Create(l) for l in links], run_time=0.45)

        # --- "who's who?": a question mark over each player ---
        self.at(0.75)
        qs = [Text("?", font=HEAD, weight=BOLD, color=ORG).scale(0.7).next_to(p, UP, buff=0.14) for p in players]
        self.play(LaggedStart(*[FadeIn(q, scale=0.4) for q in qs], lag_ratio=0.2), run_time=0.5)
        pulse, rings = ring_pulse(router.get_center())
        self.add(*rings)
        self.bring_to_front(router)
        self.play(pulse, *[Wiggle(q) for q in qs], run_time=1.0)
        self.remove(*rings)

        # --- router hands out local addresses: a yellow dot flies down, tag pops ---
        tags = [tag(ip).next_to(n, DOWN, buff=0.16) for n, (_, _, ip) in zip(names, PLAYERS)]
        for i, t_pop in enumerate([2.55, 7.6, 8.9]):
            self.at(t_pop - 0.45)
            dot = packet(0.2).move_to(links[i].get_start())
            self.add(dot)
            self.play(dot.animate.move_to(players[i].get_center()), FadeOut(qs[i], scale=0.5), run_time=0.4,
                      rate_func=rate_functions.ease_in_sine)
            self.remove(dot)
            self.play(FadeIn(tags[i], scale=0.5, rate_func=rate_functions.ease_out_back),
                      Indicate(players[i][0], color=GRN, scale_factor=1.12), run_time=0.35)

        # --- a game move "jump!" at You, broken into small packets ---
        you = players[0]
        self.at(10.0)
        move = box("jump!", color=ORG, size=0.42).next_to(you, UP, buff=0.2)
        self.play(FadeIn(move, scale=0.5, shift=UP * 0.1), run_time=0.35)
        self.at(11.25)
        pk = VGroup(*[packet() for _ in range(3)]).arrange(RIGHT, buff=0.22).move_to(move)
        self.play(ReplacementTransform(VGroup(move.copy()), pk[0]), FadeOut(move),
                  *[GrowFromPoint(p, move.get_center()) for p in pk[1:]], run_time=0.5)
        self.play(pk.animate.arrange(RIGHT, buff=0.28).move_to(move), run_time=0.3)
        lead = pk[-1]

        # --- each packet carries an address: show it on the lead packet ---
        self.at(12.5)
        addr = Text("to: 192.168.1.6", font=BODY, color=YEL).scale(0.42)
        bar = Text("|", font=BODY, color=MUTE).scale(0.42)
        what = Text("jump!", font=BODY, color=ORG).scale(0.42)
        info_txt = VGroup(addr, bar, what).arrange(RIGHT, buff=0.12)
        info = VGroup(RoundedRectangle(corner_radius=0.14, width=info_txt.width + 0.28, height=info_txt.height + 0.3,
                                       stroke_color=YEL, stroke_width=4, fill_color=PANEL, fill_opacity=1),
                      info_txt)
        info_txt.move_to(info[0])
        info.next_to(pk, UP, buff=0.22).set_x(SAFE_LEFT + 0.03 + info.width / 2)
        # little yellow tail tying the label to the lead packet (follows both when they move)
        tail = always_redraw(lambda: Line([lead.get_x(), info.get_bottom()[1], 0], lead.get_top(),
                                          stroke_color=YEL, stroke_width=4))
        self.play(FadeIn(info, shift=LEFT * 0.2), Indicate(lead, scale_factor=1.3, color=YEL), run_time=0.4)
        self.add(tail)

        # --- lead packet travels You -> router, router reads the address ---
        self.at(13.6)
        at_router = router.get_left() + LEFT * 0.42
        self.play(lead.animate.move_to(at_router),
                  info.animate.set_y(at_router[1] + 0.75),
                  run_time=0.6, rate_func=rate_functions.ease_in_out_sine)
        self.at(14.05)
        lens = magnifier().move_to(lead.get_center() + UR * 0.08)
        self.play(FadeIn(lens, scale=0.5), run_time=0.3)
        self.play(lens.animate.shift(LEFT * 0.12), Indicate(addr, color=YEL, scale_factor=1.15), run_time=0.45)

        # --- delivers it to Friend 1 (.6), Friend 1 flashes ---
        self.at(15.0)
        f1 = players[1]
        self.remove(tail)
        self.play(FadeOut(lens), FadeOut(info), run_time=0.2)
        self.play(lead.animate.move_to(f1.get_center()), run_time=0.45, rate_func=rate_functions.ease_in_sine)
        self.remove(lead)
        flash = f1[0].copy().set_stroke(GRN, width=10)
        self.play(Indicate(f1, color=GRN, scale_factor=1.15), Indicate(tags[1], color=GRN),
                  ShowPassingFlash(flash, time_width=0.6), run_time=0.4)

        # --- like a postman: label + quick packets to everyone ---
        self.at(15.95)
        postman = box("Router = postman", color=YEL, size=0.42, width=10)
        postman.next_to(router, RIGHT, buff=0.25)
        trips = []
        for k, (a, b) in enumerate([(you.get_center(), router.get_center()),
                                     (router.get_center(), players[2].get_center()),
                                     (router.get_center(), you.get_center()),
                                     (router.get_center(), f1.get_center())]):
            d = pk[k] if k < 2 else packet()
            d.move_to(a if k >= 2 else d.get_center())
            path = Line(d.get_center(), b)
            trips.append(Succession(MoveAlongPath(d, path, run_time=0.4, rate_func=rate_functions.ease_in_out_sine),
                                     FadeOut(d, scale=0.3, run_time=0.12)))
        self.play(AnimationGroup(FadeOut(router_name), FadeIn(postman, scale=0.6), run_time=0.25),
                  LaggedStart(*trips, lag_ratio=0.25, run_time=0.85))

        self.end(DURATION)
