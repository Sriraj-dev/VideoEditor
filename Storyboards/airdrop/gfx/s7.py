"""AirDrop scene 7: step 1 = FIND. The left phone sends Bluetooth rings; nearby phones light up as the rings
reach them; the right phone answers and a Bluetooth lane joins the two.

Starts exactly where s6 ends (phones + combo_links + labels + title); ends holding
phones + bt_link + Bluetooth badge + chip "1 Find" (s8 starts from that).
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vedit_manim import *
from airdrop_base import *
from airdrop_s789 import *

DURATION = 14.14

# Bluetooth rings from the left phone: (start time, max radius). Short "searching" rings first,
# then long rings (from "figure out" at 9.0) that reach the other phones.
R0, V_SHORT, V_LONG = 0.55, 1.6, 2.2
RINGS = [(4.15, 1.7), (5.35, 1.7), (6.55, 1.7), (7.55, 1.7), (8.8, 6.6), (10.0, 6.6)]

# extra nearby phones (small, dim until a ring reaches them)
EXTRA_POS = [(-3.2, 0.85), (0.3, 0.75), (3.2, 1.0)]
EXTRA_S = 0.75


def ring_at(t):
    """All rings visible at time t, as one VGroup."""
    g = VGroup()
    for t0, rmax in RINGS:
        v = V_LONG if rmax > 3 else V_SHORT
        rad = R0 + (t - t0) * v
        if t < t0 or rad > rmax:
            continue
        a = (1 - (rad - R0) / (rmax - R0)) ** 1.3
        c = Circle(radius=rad, stroke_color=BT_COLOR, stroke_width=5, stroke_opacity=0.9 * a).move_to(L_POS)
        h = Circle(radius=rad, stroke_color=BT_COLOR, stroke_width=22, stroke_opacity=0.16 * a).move_to(L_POS)
        g.add(h, c)
    return g


def touch_time(pos, half=0.4):
    """When the first long ring touches something at `pos`."""
    d = np.linalg.norm(np.array(pos[:2]) - L_POS[:2]) - half
    t0 = next(t for t, m in RINGS if m > 3)
    return t0 + (d - R0) / V_LONG


def dim(g, k):
    for m in g.get_family():
        m.set_stroke(opacity=m.get_stroke_opacity() * k)
        m.set_fill(opacity=m.get_fill_opacity() * k)
    return g


class S7(Explainer):
    bg = "polish"

    def construct(self):
        # ---- start state (same as the end of s6) ----
        l, r = base_phones()
        combo = combo_links(l, r)
        labels = combo_labels(combo)
        ttl = combo_title()
        self.add(l, r, combo, labels, ttl)

        # Bluetooth rings run on their own clock for the whole clip (drawn under everything)
        clock = {"t": 0.0}
        rings = VGroup().set_z_index(-5)

        def upd(m, dt):
            clock["t"] += dt
            m.become(ring_at(clock["t"])).set_z_index(-5)
        rings.add_updater(upd)
        self.add(rings)

        # ---- 0.3: clear to the two isolated phones, step chip "1 Find" ----
        self.at(0.3)
        chip = step_chip("1  Find", BLU)
        self.play(FadeOut(ttl, shift=UP * 0.15, run_time=0.5), FadeOut(labels, run_time=0.45),
                  FadeOut(combo, run_time=0.55),
                  Succession(Wait(0.45), FadeIn(chip, shift=RIGHT * 0.15, run_time=0.4,
                                                rate_func=rate_functions.ease_out_back)))

        # ---- "figure out what are the other devices" (4.36-5.91): rings start, faint phones appear ----
        extras = VGroup(*[dim(phone(MUTE, EXTRA_S), 0.45).move_to([x, y, 0]) for x, y in EXTRA_POS])
        self.at(5.55)
        self.play(LaggedStart(*[FadeIn(e, scale=0.85) for e in extras], lag_ratio=0.3, run_time=0.8))

        # ---- "AirDrop uses Bluetooth" (6.94-7.71) ----
        head = Text("Bluetooth = find", font=HEAD, weight=BOLD, color=BT_COLOR).scale(0.5)
        head = VGroup(glow(head.copy().set_stroke(BT_COLOR, 2), BT_COLOR, layers=4, spread=8, opacity=0.35), head)
        head.move_to([0.35, SAFE_TOP - head.height / 2 - 0.12, 0])
        self.at(7.5)
        self.play(FadeIn(head, shift=DOWN * 0.15), run_time=0.45)

        # ---- 9.0-11.65: the long ring lights each phone as it reaches it (left to right) ----
        hits = [(touch_time(p), "extra", e) for p, e in zip(EXTRA_POS, extras)]
        hits.append((touch_time(R_POS, 0.45), "main", r))
        hits.sort(key=lambda h: h[0])
        for t_hit, kind, ph in hits:
            self.at(t_hit)
            if kind == "extra":
                lit = phone(BT_COLOR, EXTRA_S).move_to(ph)
                self.play(FadeOut(ph, run_time=0.3), FadeIn(lit, run_time=0.3),
                          Flash(ph.get_center(), color=BT_COLOR, flash_radius=0.65, line_length=0.18, num_lines=10,
                                run_time=0.45))
                extras.submobjects[extras.submobjects.index(ph)] = lit
                self.remove(ph)
            else:
                pulse = green_outline(ph)          # outline overlay, recoloured to bright blue
                pulse.set_stroke(BT_COLOR)
                pulse[1].set_stroke(WHITE)
                self.play(FadeIn(pulse, rate_func=there_and_back, run_time=0.5),
                          Flash(ph.get_center(), color=BT_COLOR, flash_radius=1.05, line_length=0.25, num_lines=12,
                                run_time=0.5))
                self.remove(pulse)

        # ---- "and once these two devices" (12.45-13.52): the Bluetooth lane joins left and right ----
        link, icon = bt_pair(l, r)
        self.at(12.2)
        self.play(Create(link, run_time=0.55),
                  FadeIn(icon, scale=0.4, rate_func=rate_functions.ease_out_back, run_time=0.5))
        self.play(FadeOut(extras, scale=0.9), FadeOut(head, shift=UP * 0.15), run_time=0.5)

        # hold the end state (s8 starts from it)
        self.at(DURATION)
        pad = round(DURATION * 30) / 30 - self.renderer.time
        if pad > 0.001:
            self.wait(pad)
