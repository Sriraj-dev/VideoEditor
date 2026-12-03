"""s2: "without internet" -> crossed-out cloud; "data cable" -> dotted line becomes a U-shaped cable under the
phones; "share whatever information" -> glowing dots zip along the cable both ways. Ends on phones + cable."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vedit_manim import *
from airdrop_base import *

DURATION = 13.19


def no_internet():
    """Small cloud with a red slash + caption."""
    c = cloud(MUTE, s=0.65)
    slash = Line(c.get_corner(DL) + LEFT * 0.05, c.get_corner(UR) + RIGHT * 0.05, stroke_color=RED, stroke_width=7)
    cap = Text("No internet", font=HEAD, weight=BOLD, color=RED).scale(0.38).next_to(c, DOWN, buff=0.14)
    return VGroup(c, glow(slash, RED, layers=4, spread=10), cap).move_to(TOP_POS)


class S2(Explainer):
    bg = "polish"

    def zip(self, path, extra=(), rt=0.5):
        """One fast glowing dot along `path` with a short trail; small flash at the end."""
        dot = packet(YEL, r=0.1).move_to(path.get_start())
        trail = TracedPath(dot.get_center, stroke_color=YEL, stroke_width=6, dissipating_time=0.22,
                           stroke_opacity=[0, 0.9])
        self.add(trail, dot)
        self.play(MoveAlongPath(dot, path, run_time=rt, rate_func=rate_functions.ease_in_out_sine), *extra)
        self.remove(dot)
        return trail, path.get_end()

    def construct(self):
        l, r = base_phones()
        link = dotted_link(l, r)
        self.add(l, r, link)               # same as s1_base end state

        # "without internet" (4.15)
        self.at(3.95)
        cl = no_internet()
        self.play(FadeIn(cl, scale=0.6, rate_func=rate_functions.ease_out_back), run_time=0.45)

        # "data cable" (7.33): dotted line out, cable draws left -> right under the phones
        self.at(7.15)
        cable = data_cable(l, r)
        glow_wire, pl, pr = cable
        lab = Text("Data cable", font=HEAD, weight=BOLD, color=INK).scale(0.42).move_to([0, -2.62, 0])
        self.play(FadeOut(link, run_time=0.3),
                  FadeIn(pl, shift=DOWN * 0.1, run_time=0.25),
                  Create(glow_wire, run_time=1.0, rate_func=rate_functions.smooth),
                  Succession(Wait(0.85), FadeIn(pr, shift=DOWN * 0.1, run_time=0.25)),
                  Succession(Wait(0.6), FadeIn(lab, shift=UP * 0.1, run_time=0.4)))

        # "connect ... share whatever information" (8.4 - 12.5): dots zip both ways
        self.at(8.3)
        fwd = cable.path
        back = cable.path.copy().reverse_points()
        last = None
        for i in range(7):
            extra = []
            if last:
                extra.append(Flash(last[1], color=YEL, line_length=0.12, flash_radius=0.22, num_lines=8, run_time=0.3))
            if i == 6:
                extra.append(FadeOut(cl, run_time=0.4))      # cloud gone before the end
            if last:
                self.remove(last[0])
            last = self.zip(fwd if i % 2 == 0 else back, extra, rt=0.55)
        self.play(Flash(last[1], color=YEL, line_length=0.12, flash_radius=0.22, num_lines=8), run_time=0.3)
        self.remove(last[0])
        self.at(DURATION)                  # hold phones + cable + label
