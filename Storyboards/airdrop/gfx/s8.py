"""AirDrop scene 8: both phones accept -> Wi-Fi Direct mode -> wide Wi-Fi channel -> flood of data -> BT vs Wi-Fi speed.

Starts exactly where s7 ends (phones + Bluetooth lane + badge + chip "1 Find"); ends holding the
green phones, the Wi-Fi channel and the speed comparison (s9 starts from that).
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vedit_manim import *
from airdrop_base import *
from airdrop_s789 import *

DURATION = 23.58
WF_START, BT_START = 20.6, 22.1     # when the comparison dots start moving (s9 needs these)


class S8(Explainer):
    bg = "polish"

    def construct(self):
        # ---- start state (same as the end of s7) ----
        l, r = base_phones()
        link, icon = bt_pair(l, r)
        chip = step_chip("1  Find", BLU)
        self.add(l, r, link, icon, chip)

        # ---- "accept" (0.02) + "send" (0.68): ticks pop, chip becomes step 2 ----
        ticks = VGroup(tick_badge(l), tick_badge(r))
        self.at(0.1)
        self.play(LaggedStart(*[GrowFromCenter(t, rate_func=rate_functions.ease_out_back) for t in ticks],
                              lag_ratio=0.3, run_time=0.5))
        chip2 = step_chip("2  Send", GRN)
        self.at(0.55)
        self.play(FadeTransform(chip, chip2), run_time=0.4)

        # ---- "special Wi-Fi Direct mode" (3.76-4.98): phones turn green with a pulse ----
        outs = VGroup(green_outline(l), green_outline(r))
        self.at(3.85)
        self.play(FadeIn(outs, run_time=0.5),
                  FadeOut(ticks, run_time=0.4),
                  Flash(l, color=GRN, flash_radius=1.0, line_length=0.25, num_lines=12, run_time=0.6),
                  Flash(r, color=GRN, flash_radius=1.0, line_length=0.25, num_lines=12, run_time=0.6))
        tags = mode_tags(l, r)
        self.at(4.6)
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.15) for t in tags], lag_ratio=0.25, run_time=0.5))

        # ---- "set up another channel over the Wi-Fi" (5.89-7.71) ----
        # Bluetooth lane steps up a little; the wide Wi-Fi channel grows from both phones and meets in the middle.
        self.at(5.75)
        self.play(VGroup(link, icon).animate.shift(UP * BT_UP), run_time=0.35)
        a, b = inner_points(l, r)
        halves = VGroup(wifi_half(a, MID), wifi_half(b, MID))
        halves.set_z_index(-2)
        self.play(*[Create(h, rate_func=rate_functions.ease_out_cubic) for h in halves], run_time=0.7)
        wl = wifi_link(l, r).set_z_index(-2)
        self.remove(halves)
        self.add(wl)
        wl_label = tag("Direct Wi-Fi link", GRN, size=0.3).move_to(MID + DOWN * 0.6)
        self.play(FadeIn(wl_label, shift=UP * 0.12), run_time=0.35)

        # ---- "not over the Bluetooth" (8.20-8.90): the Bluetooth lane goes away ----
        self.at(8.55)
        self.play(FadeOut(link), FadeOut(icon, scale=0.6), run_time=0.45)

        # ---- "share the information ..." (10.56) to "share the information" (19.54): a flood of data ----
        flood = Stream(16, L_POS[0], R_POS[0], L_POS[1], rate=10, speed=5.0, t_on=10.35, t_off=20.0,
                       jitter=0.06, r=0.12, t0=10.3)
        flood.set_z_index(-1)        # slides out from under the left phone, into the right one
        self.at(10.3)
        self.add(flood.run())

        # ---- "much more faster as compared to the Bluetooth channel" (20.48-22.88) ----
        panel, bt_row, wf_row = compare_rows()
        self.at(20.25)
        self.play(FadeIn(panel, run_time=0.3),
                  LaggedStart(FadeIn(wf_row[0], shift=RIGHT * 0.15), Create(wf_row[1]), lag_ratio=0.4,
                              run_time=0.45))
        bt_dot, wf_dots = compare_dots()
        self.at(WF_START)
        self.add(wf_dots.run())
        self.at(BT_START - 0.4)
        self.play(LaggedStart(FadeIn(bt_row[0], shift=RIGHT * 0.15), Create(bt_row[1]), lag_ratio=0.4,
                              run_time=0.4))
        self.at(BT_START)
        self.add(bt_dot.run())

        # hold the end state (no fade: s9 continues from here)
        self.at(DURATION)
        flood.clear_updaters()
        self.remove(flood)
