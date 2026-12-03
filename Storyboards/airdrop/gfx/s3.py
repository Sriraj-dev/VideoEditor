"""Scene 3: we want wireless -> Bluetooth. BT is low power, built for keyboards, mice, speakers that run for hours.

Start: phones + data cable + "Data cable" label (exact end state of s2).
End:   phones + Bluetooth lane + BT icon (s4 starts from this).
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vedit_manim import *
from airdrop_base import *

DURATION = 15.14
ICON_Y = 1.5          # row of Bluetooth gadgets above the phones


def bt_state(l, r):
    """Bluetooth lane + BT icon in the middle of the lane (shared look with s4/s5)."""
    a, b = inner_points(l, r)
    return bt_link(l, r), bt_icon().move_to((a + b) / 2)


def pop(m, rt=0.35):
    return FadeIn(m, scale=0.5, rate_func=rate_functions.ease_out_back, run_time=rt)


class S3(Explainer):
    bg = "polish"

    def construct(self):
        l, r = base_phones()
        cable = data_cable(l, r)
        cable_lab = Text("Data cable", font=HEAD, weight=BOLD, color=INK).scale(0.42).move_to([0, -2.62, 0])
        self.add(l, r, cable, cable_lab)          # same as s2's last frame
        a, b = inner_points(l, r)

        # "wireless" (1.11): the cable goes away
        self.at(0.95)
        self.play(FadeOut(cable, shift=DOWN * 0.3), FadeOut(cable_lab, shift=DOWN * 0.3), run_time=0.45)

        # "Bluetooth" (3.22): lane draws phone to phone, BT icon pops in the middle
        link, icon = bt_state(l, r)
        self.at(2.85)
        self.play(Create(link, run_time=0.6, rate_func=rate_functions.smooth),
                  Succession(Wait(0.2), pop(icon, 0.45)))
        # one soft blue dot crosses the lane
        self.at(3.75)
        send(self, a, r, BLU, run_time=1.0, path=Line(a, b))

        # "low power mode" (9.20)
        low = tag("Low power", BLU, size=0.5).move_to([0, -0.3, 0])
        self.at(9.05)
        self.play(FadeIn(low, shift=UP * 0.2, scale=0.8, rate_func=rate_functions.ease_out_back), run_time=0.4)

        # gadgets pop in above the phones, each on its word
        kb = keyboard(BLU, s=1.1).move_to([-2.45, ICON_Y, 0])
        ms = mouse(BLU, s=1.1).move_to([0, ICON_Y, 0])
        sp = speaker(BLU, s=1.1).move_to([2.45, ICON_Y, 0])
        self.at(11.75); self.play(pop(kb))      # "keyboards"
        self.at(12.45); self.play(pop(ms))      # "mouse"
        self.at(12.85); self.play(pop(sp))      # "speakers"

        hours = Text("run for hours", font=HEAD, weight=BOLD, color=INK).scale(0.45).move_to([0, 0.5, 0])
        self.at(14.1)                           # "run for hours"
        self.play(FadeIn(hours, shift=UP * 0.15), run_time=0.3)

        # clear back to phones + lane + icon by 15.0
        self.at(14.6)
        self.play(*[FadeOut(m, scale=0.7) for m in (kb, ms, sp, hours, low)], run_time=0.4)
        self.at(DURATION)
