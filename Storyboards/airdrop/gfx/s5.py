"""Scene 5 (18.46 s, half canvas): the other way to talk - a Wi-Fi router makes a small LAN, no internet needed.
Starts: phones + Bluetooth link/icon (end of s4). Ends: phones + router + 2 links + LAN box + label + crossed cloud.
s6 starts from s5_end_state()."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vedit_manim import *
from airdrop_base import *

DURATION = 18.46
ROUTER_S = 0.95


# ---------- helpers (also imported by s6 so its first frame matches our last frame) ----------
def make_router():
    return router(WIFI_COLOR, ROUTER_S).move_to(TOP_POS)


def link_ends(rt, ph):
    """Start (router bottom corner) and end (just above the phone top) of a router -> phone link."""
    side = LEFT if ph.get_x() < 0 else RIGHT
    a = rt.get_bottom() + side * 0.45 + UP * 0.05
    b = ph.get_top() + UP * 0.12 - side * 0.12
    return a, b


def router_link(rt, ph):
    a, b = link_ends(rt, ph)
    return glow(Line(a, b, stroke_color=WIFI_COLOR, stroke_width=10, stroke_opacity=0.85), WIFI_COLOR,
                layers=6, spread=18)


def lan_box():
    """Dashed rounded hexagon round router + phones (narrow at the top so the corners stay free for the cloud)."""
    pts = [[-1.0, 2.2, 0], [1.0, 2.2, 0], [3.4, -0.3, 0], [3.4, -2.5, 0], [-3.4, -2.5, 0], [-3.4, -0.3, 0]]
    shape = Polygon(*pts, stroke_color=INK, stroke_width=4, stroke_opacity=0.7).round_corners(0.35)
    return DashedVMobject(shape, num_dashes=70, dashed_ratio=0.55)


def lan_label():
    return tag("Local Area Network", WIFI_COLOR, size=0.42).move_to([0, -2.5, 0])


def crossed_cloud():
    """Small internet cloud top-right (outside the LAN) + red cross + 'No internet' tag."""
    cl = cloud(MUTE, 0.7).move_to([3.1, 1.85, 0])
    c = cl.get_center()
    x = VGroup(Line(c + UL * 0.4, c + DR * 0.4), Line(c + UR * 0.4, c + DL * 0.4)).set_stroke(RED, 9)
    x = glow(x, RED, layers=5, spread=12)
    t = tag("No internet", RED, size=0.3).next_to(cl, DOWN, buff=0.12)
    t.shift(RIGHT * min(0, SAFE_RIGHT - t.get_right()[0]))
    return cl, x, t


def s5_end_state(l, r):
    rt = make_router()
    cl, x, t = crossed_cloud()
    return VGroup(rt, router_link(rt, l), router_link(rt, r), lan_box(), lan_label(), cl, x, t)


class S5(Explainer):
    bg = "polish"

    def construct(self):
        l, r = base_phones()
        a, b = inner_points(l, r)
        bt = bt_link(l, r)
        bti = bt_icon().move_to((a + b) / 2)
        self.add(bt, bti, l, r)          # exact start state, no intro

        # "What are the other ways" - Bluetooth goes away
        self.at(0.2)
        self.play(FadeOut(bt), FadeOut(bti, scale=0.6), run_time=0.6)

        # "The router." - router pops in at the top of the triangle
        rt = make_router()
        self.at(4.0)
        self.play(FadeIn(rt, scale=0.4, rate_func=rate_functions.ease_out_back), run_time=0.6)

        # "connect these two devices" - green links draw router -> each phone
        ll, rl = router_link(rt, l), router_link(rt, r)
        self.at(4.9)
        self.play(Create(ll), run_time=0.6)
        self.at(5.6)
        self.play(Create(rl), run_time=0.6)

        # "Wi-Fi router" - rings pulse out of the router once
        self.at(7.45)
        rings = VGroup(*[Circle(radius=0.5, stroke_color=WIFI_COLOR, stroke_width=6).move_to(rt) for _ in range(3)])
        self.play(LaggedStart(*[
            ring.animate(rate_func=rate_functions.ease_out_sine).scale(3.2).set_stroke(opacity=0)
            for ring in rings], lag_ratio=0.25), rt.animate(rate_func=there_and_back).scale(1.1), run_time=1.2)
        self.remove(rings)

        # "small local area network" - dashed LAN box + label
        box_ = lan_box()
        lbl = lan_label()
        self.at(9.95)
        self.play(Create(box_), run_time=0.9)
        self.play(FadeIn(lbl, shift=UP * 0.15), run_time=0.4)

        # "all the devices ... share the information with each other" - dot L -> router -> R, then back
        la, lb = link_ends(rt, l)
        ra, rb = link_ends(rt, r)
        self.at(11.45)
        send(self, l, rt, path=Line(lb, la), run_time=0.7)
        send(self, rt, r, path=Line(ra, rb), run_time=0.7)
        self.at(13.75)
        send(self, r, rt, path=Line(rb, ra), run_time=0.7)
        send(self, rt, l, path=Line(la, lb), run_time=0.7)

        # "without ever going to the internet" - crossed cloud top-right, outside the LAN
        cl, x, t = crossed_cloud()
        self.at(16.3)
        self.play(FadeIn(cl, scale=0.6, rate_func=rate_functions.ease_out_back), run_time=0.45)
        self.play(Create(x), FadeIn(t, shift=UP * 0.1), run_time=0.45)

        # "just via the router" - router pulses once, then hold (no fade: s6 continues from here)
        self.at(17.55)
        self.play(rt.animate(rate_func=there_and_back).scale(1.1), run_time=0.5)
        self.at(DURATION)
        pad = round(DURATION * 30) / 30 - self.renderer.time   # land on the nearest whole frame
        if pad > 0.001:
            self.wait(pad)
