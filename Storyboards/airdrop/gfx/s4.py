"""Scene 4: Bluetooth drains the battery and is slow (~2 Mbps, 1 GB takes about an hour).

Start: phones + Bluetooth lane + BT icon (exact end state of scene 3).
End:   the same, nothing else (tags + trickle fade out in the last 0.6 s).
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vedit_manim import *
from airdrop_base import *

DURATION = 11.53


def bt_state(l, r):
    """Bluetooth lane + BT icon in the middle of the lane (shared look with s3/s5)."""
    a, b = inner_points(l, r)
    return bt_link(l, r), bt_icon().move_to((a + b) / 2)


class S4(Explainer):
    bg = "polish"

    def construct(self):
        l, r = base_phones()
        link, icon = bt_state(l, r)
        self.add(l, r, link, icon)
        a, b = inner_points(l, r)

        # --- battery that drains (top area) -------------------------------------------------
        level = ValueTracker(1.0)
        bat = always_redraw(lambda: battery(level.get_value(), s=1.15).move_to(TOP_POS + LEFT * 0.45))
        pct = always_redraw(lambda: Text(f"{round(level.get_value() * 100)}%", font=HEAD, weight=BOLD,
                                         color=INK).scale(0.48).next_to(bat, RIGHT, buff=0.35))
        self.at(1.2)   # "consuming your battery"
        self.play(FadeIn(bat, scale=0.6, rate_func=rate_functions.ease_out_back),
                  FadeIn(pct, shift=LEFT * 0.2), run_time=0.4)
        self.play(level.animate.set_value(0.7), run_time=1.9, rate_func=linear)          # steady drain
        self.at(3.6)   # "discharged very quickly": crash to empty
        self.play(level.animate.set_value(0.04), run_time=0.55, rate_func=rate_functions.ease_in_quad)
        bat.clear_updaters(); pct.clear_updaters()     # freeze it empty, then a little "dead" shake
        self.play(Wiggle(VGroup(bat, pct), scale_value=1.08, rotation_angle=0.03 * TAU), run_time=0.45)
        self.play(FadeOut(bat, scale=0.6), FadeOut(pct, scale=0.6), run_time=0.35)

        # --- slow trickle of small blue dots along the BT lane ------------------------------
        n, speed = 5, 0.55                       # 5 dots, 0.55 units/s: deliberately slow
        L = b[0] - a[0]
        clock_t = ValueTracker(0.0)
        fade = ValueTracker(0.0)                 # master opacity for the trickle
        dots = VGroup(*[packet(interpolate_color(ManimColor(BLU), ManimColor(WHITE), 0.55), r=0.08) for _ in range(n)])

        def place(g, dt):
            clock_t.increment_value(dt)
            for i, d in enumerate(g):
                u = ((clock_t.get_value() * speed + i * L / n) % L) / L     # 0..1 along the lane
                edge = min(1.0, u / 0.08, (1 - u) / 0.08)                  # soft in/out at the phones
                d.move_to(a + RIGHT * u * L)
                k = fade.get_value() * edge
                d[1].set_fill(opacity=k)
                for j, h in enumerate(d[0]):
                    h.set_fill(opacity=k * 0.13 / (1.6, 2.4, 3.4)[j])

        dots.add_updater(place)
        place(dots, 0)
        icon.set_z_index(2)                      # dots slide under the BT icon
        self.add(dots)
        self.at(6.1)   # "speed of a Bluetooth"
        self.play(fade.animate.set_value(1), run_time=0.5)

        # --- tags above the lane ------------------------------------------------------------
        speed_tag = tag("~2 Mbps", BLU, size=0.5).move_to([0, -0.3, 0])     # right above the BT icon
        self.at(7.35)  # "two Mbps"
        self.play(FadeIn(speed_tag, shift=UP * 0.2, scale=0.8, rate_func=rate_functions.ease_out_back), run_time=0.4)

        clk = clock(YEL, s=0.95)
        time_tag = tag("1 GB ≈ 1 hour", YEL, size=0.5)
        badge = VGroup(clk, time_tag).arrange(RIGHT, buff=0.22).move_to([0, 0.75, 0])  # stacked above the speed tag
        self.at(9.2)   # "an hour"
        self.play(FadeIn(clk, scale=0.5, rate_func=rate_functions.ease_out_back),
                  FadeIn(time_tag, shift=LEFT * 0.2), run_time=0.4)
        hands = clk[1]
        self.play(Rotate(hands[0], -TAU, about_point=clk[0].get_center()),
                  Rotate(hands[1], -TAU / 12, about_point=clk[0].get_center()),
                  run_time=1.2, rate_func=smooth)

        # --- clean exit: back to phones + lane + icon ---------------------------------------
        self.at(DURATION - 0.6)
        self.play(FadeOut(speed_tag), FadeOut(badge), fade.animate.set_value(0), run_time=0.55)
        dots.clear_updaters(); self.remove(dots)
        self.at(DURATION + 0.015)   # 346 frames = 11.53 s
