"""AirDrop scene 9: summary. Starts from the end of s8, clears to the phones, shows
"Bluetooth -> find / Wi-Fi -> send" with a faint Bluetooth lane and Wi-Fi channel between the phones.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vedit_manim import *
from airdrop_base import *
from airdrop_s789 import *

DURATION = 4.70
S8_END, WF_START, BT_START = 23.58, 20.6, 22.1   # from s8: lets the comparison dots carry on seamlessly


def faint(g, k=0.4):
    """Dim a glowing group but keep its glow fall-off."""
    for m in g.get_family():
        m.set_stroke(opacity=m.get_stroke_opacity() * k)
    return g


def summary_row(name, color, word):
    t1 = Text(name, font=HEAD, weight=BOLD, color=color).scale(0.5)
    arrow = Arrow(LEFT * 0.45, RIGHT * 0.45, buff=0, color=INK, stroke_width=7, tip_length=0.2,
                  max_tip_length_to_length_ratio=0.5)
    t2 = Text(word, font=HEAD, weight=BOLD, color=INK).scale(0.5)
    return VGroup(t1, arrow, t2)


class S9(Explainer):
    bg = "polish"

    def construct(self):
        # ---- start state (same as the end of s8) ----
        l, r = base_phones()
        outs = VGroup(green_outline(l), green_outline(r))
        tags = mode_tags(l, r)
        wl = wifi_link(l, r).set_z_index(-2)
        wl_label = tag("Direct Wi-Fi link", GRN, size=0.3).move_to(MID + DOWN * 0.6)
        chip = step_chip("2  Send", GRN)
        panel, bt_row, wf_row = compare_rows()
        bt_dot, wf_dots = compare_dots()
        bt_dot.t, wf_dots.t = S8_END - BT_START, S8_END - WF_START
        bt_dot.place(); wf_dots.place()
        self.add(l, r, outs, tags, wl, wl_label, chip, panel, bt_row, wf_row, bt_dot.run(), wf_dots.run())

        # ---- 0.3: clear everything except the phones ----
        self.at(0.3)
        self.play(*[FadeOut(m) for m in (outs, tags, wl, wl_label, chip, panel, bt_row, wf_row, bt_dot, wf_dots)],
                  run_time=0.45)
        for s in (bt_dot, wf_dots):
            s.clear_updaters()

        # ---- summary card: Bluetooth -> find / Wi-Fi -> send ----
        rows = VGroup(summary_row("Bluetooth", BLU, "find"), summary_row("Wi-Fi", GRN, "send"))
        for row in rows:
            row.arrange(RIGHT, buff=0.3)
        # line the arrows up in one column
        ax = 0.35
        for row in rows:
            row.shift(RIGHT * (ax - row[1].get_x()))
        rows.arrange(DOWN, buff=0.45, aligned_edge=ORIGIN)
        for row in rows:
            row.shift(RIGHT * (ax - row[1].get_x()))
        card = RoundedRectangle(corner_radius=0.3, width=rows.width + 1.0, height=rows.height + 0.7,
                                stroke_color=MUTE, stroke_width=3, stroke_opacity=0.6, fill_color=PANEL,
                                fill_opacity=0.92).move_to(rows)
        VGroup(card, rows).move_to([0, 1.0, 0])
        card_g = glow(card, INK, layers=5, spread=12, opacity=0.25)

        # faint lanes between the phones: Bluetooth above, Wi-Fi below
        bl = faint(bt_link(l, r), 0.55).shift(UP * 0.3)
        wf = faint(wifi_link(l, r, width=16), 0.45).shift(DOWN * 0.15)
        bl.set_z_index(-2); wf.set_z_index(-2)

        self.at(0.55)
        self.play(FadeIn(card_g, scale=0.95, run_time=0.35),
                  LaggedStart(FadeIn(rows[0], shift=UP * 0.15), Create(bl), lag_ratio=0.3, run_time=0.5))
        self.play(LaggedStart(FadeIn(rows[1], shift=UP * 0.15), Create(wf), lag_ratio=0.3, run_time=0.5))

        # ---- "combines" (1.29) "both these technologies" (1.86-2.53): both rows pulse together ----
        self.at(1.75)
        self.play(rows.animate(rate_func=there_and_back).scale(1.08), run_time=0.6)

        # hold (no fade at the end)
        self.at(DURATION)
        pad = round(DURATION * 30) / 30 - self.renderer.time
        if pad > 0.001:
            self.wait(pad)
