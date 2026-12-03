"""s1_base: background layer for the hook. Phones + dotted line; a white dot runs back and forth (calm loop).
The stickmen clip is overlaid on top, so keep everything above the phones empty."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vedit_manim import *
from airdrop_base import *

DURATION = 16.0
TRIP = 0.85      # travel time; + 0.35 s arrival flash = ~1.2 s per trip


class S1Base(Explainer):
    bg = "polish"

    def construct(self):
        l, r = base_phones()
        link = dotted_link(l, r)
        self.add(l, r, link)               # start state at frame 0, no intro
        a, b = link.get_start(), link.get_end()

        for i in range(13):                # 13 trips end at ~15.6 s, last 0.4 s is calm
            src, dst = (a, b) if i % 2 == 0 else (b, a)
            dot = packet(WHITE, r=0.1).move_to(src)
            trail = TracedPath(dot.get_center, stroke_color=WHITE, stroke_width=6, dissipating_time=0.3,
                               stroke_opacity=[0, 0.8])
            self.add(trail, dot)
            self.play(MoveAlongPath(dot, Line(src, dst)), run_time=TRIP, rate_func=rate_functions.ease_in_out_sine)
            self.remove(dot)
            self.play(Flash(dst, color=WHITE, line_length=0.12, flash_radius=0.22, num_lines=8), run_time=0.35)
            self.remove(trail)
        self.at(DURATION)                  # hold phones + dotted line
