"""Scene 4: wires go away -> router -> Wi-Fi radio waves -> phone hotspot becomes the router.
Canvas: half (graphic top, speaker bottom). Cutaway. 10.7 s."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "pipeline"))
from vedit_manim import *

DURATION = 10.7
HUB = np.array([0.0, -1.4, 0])      # centre of the network (below the label area)
RX, RY = 2.95, 1.65                  # ellipse the 5 devices sit on


# ---------- icons (shared look with scenes 2-6) ----------
def monitor():
    """Simple computer: blue outline screen + stand."""
    screen = RoundedRectangle(corner_radius=0.08, width=0.95, height=0.62, stroke_color=BLU, stroke_width=6,
                              fill_color=PANEL, fill_opacity=1)
    neck = Line(screen.get_bottom(), screen.get_bottom() + DOWN * 0.16, color=BLU, stroke_width=6)
    base = Line(LEFT * 0.22, RIGHT * 0.22, color=BLU, stroke_width=6).move_to(neck.get_end())
    return VGroup(screen, neck, base).scale(1.45)


def grey_box():
    """Scene 3's central box (the switch)."""
    return RoundedRectangle(corner_radius=0.12, width=1.1, height=0.75, stroke_color=MUTE, stroke_width=6,
                            fill_color=PANEL, fill_opacity=1).scale(1.45)


def router():
    """Router: wide box with status lights + 2 antennas."""
    body = RoundedRectangle(corner_radius=0.12, width=1.35, height=0.5, stroke_color=INK, stroke_width=6,
                            fill_color=PANEL, fill_opacity=1)
    lights = VGroup(*[Dot(radius=0.05, color=GRN) for _ in range(3)]).arrange(RIGHT, buff=0.14).move_to(body)
    ant_l = Line(body.get_corner(UL) + RIGHT * 0.25, body.get_corner(UL) + RIGHT * 0.1 + UP * 0.55,
                 color=INK, stroke_width=6)
    ant_r = Line(body.get_corner(UR) + LEFT * 0.25, body.get_corner(UR) + LEFT * 0.1 + UP * 0.55,
                 color=INK, stroke_width=6)
    g = VGroup(body, lights, ant_l, ant_r)
    return g.scale(1.45).move_to(HUB)


def phone():
    """Phone with a hotspot icon on screen."""
    body = RoundedRectangle(corner_radius=0.14, width=0.7, height=1.2, stroke_color=INK, stroke_width=6,
                            fill_color=PANEL, fill_opacity=1)
    dot = Dot(radius=0.06, color=GRN).move_to(body.get_center() + DOWN * 0.08)
    arcs = VGroup(*[Arc(radius=r, start_angle=PI / 4, angle=PI / 2, color=GRN, stroke_width=5)
                    .move_arc_center_to(dot.get_center()) for r in (0.16, 0.28)])
    speaker = Line(LEFT * 0.1, RIGHT * 0.1, color=MUTE, stroke_width=4).move_to(body.get_top() + DOWN * 0.12)
    return VGroup(body, dot, arcs, speaker).scale(1.3).move_to(HUB)


def device_spots(n=5):
    """Positions around the hub, first one at the top."""
    return [HUB + np.array([RX * np.cos(PI / 2 + TAU * i / n), RY * np.sin(PI / 2 + TAU * i / n), 0])
            for i in range(n)]


def radio_rings(n=3, r_max=4.1, period=1.5):
    """Green rings that keep growing out of the hub and fading (runs by itself via an updater)."""
    rings = VGroup(*[Circle(radius=0.01, stroke_color=GRN, stroke_width=6).move_to(HUB) for _ in range(n)])
    rings.clock = 0.0

    def tick(g, dt):
        g.clock += dt
        for k, c in enumerate(g):
            phase = ((g.clock / period) + k / n) % 1.0
            r = 0.9 + phase * (r_max - 0.9)
            c.become(Circle(radius=r, stroke_color=GRN, stroke_width=6 * (1 - phase) + 1)
                     .stretch(RY / RX * 1.15, 1).move_to(HUB)
                     .set_stroke(opacity=min(1.0, 3 * phase) * (1 - phase)))
    rings.add_updater(tick)
    return rings


class S4(Explainer):
    def construct(self):
        # ---- Start exactly where scene 3 ended: 5 cabled computers around a grey box ----
        spots = device_spots()
        devices = VGroup(*[monitor().move_to(p) for p in spots])
        hub = grey_box().move_to(HUB)
        cables = VGroup(*[Line(HUB, d.get_center(), color=MUTE, stroke_width=5)
                          .set_length(np.linalg.norm(d.get_center() - HUB) - 1.15).move_to((HUB + d.get_center()) / 2)
                          for d in devices])
        self.add(cables, devices, hub)

        # ---- "those wires": cables snap away ----
        self.at(1.1)
        self.play(LaggedStart(*[FadeOut(c, scale=0.3) for c in cables], lag_ratio=0.12), run_time=0.5)

        # ---- "a router": grey box becomes a router ----
        self.at(1.72)
        rt = router()
        self.play(ReplacementTransform(hub, rt), run_time=0.5)
        self.play(rt.animate(rate_func=there_and_back).scale(1.12), run_time=0.5)   # small "pop", keeps colours

        # ---- "radio waves": rings pulse out to every device ----
        self.at(4.4)
        rings = radio_rings()
        self.add(rings)
        self.bring_to_front(devices, rt)
        self.play(LaggedStart(*[devices[i][0].animate.set_stroke(GRN) for i in range(5)], lag_ratio=0.15),
                  run_time=0.9)
        self.play(*[devices[i][0].animate.set_stroke(BLU) for i in range(5)], run_time=0.4)

        # ---- label: Wi-Fi = radio waves ----
        self.at(6.0)
        wifi = label("Wi-Fi = radio waves", size=0.72, color=GRN, font=HEAD)
        wifi.move_to([0, SAFE_TOP - wifi.height / 2 - 0.15, 0])
        self.play(FadeIn(wifi, shift=DOWN * 0.25), run_time=0.35)

        # ---- "phone's hotspot": router becomes a phone, rings keep going ----
        self.at(7.7)
        ph = phone()
        self.play(ReplacementTransform(rt, ph), run_time=0.55)
        self.bring_to_front(ph)

        # ---- "literally becomes the router": the big takeaway ----
        self.at(8.8)
        hot = label("Hotspot =\nyour phone is the router", size=0.64, color=YEL, font=HEAD)
        hot.move_to([0, SAFE_TOP - hot.height / 2 - 0.1, 0])
        self.play(FadeOut(wifi, shift=UP * 0.25), FadeIn(hot, scale=1.25), run_time=0.4)
        self.play(Indicate(hot, color=YEL, scale_factor=1.08), run_time=0.6)

        self.end(DURATION)
