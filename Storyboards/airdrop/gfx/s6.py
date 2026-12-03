"""Scene 6 (6.54 s, half canvas): what is AirDrop doing? It combines Bluetooth + Wi-Fi.
Starts: s5's last frame (router LAN). Ends: phones + combo_links() + combo_labels() + combo_title()."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vedit_manim import *
from airdrop_base import *
from s5 import s5_end_state

DURATION = 6.54


class S6(Explainer):
    bg = "polish"

    def construct(self):
        l, r = base_phones()
        lan = s5_end_state(l, r)
        self.add(lan, l, r)                # exact s5 end frame, no intro

        # "So, what exactly is this AirDrop doing?" - the router network clears away
        self.at(0.15)
        self.play(FadeOut(lan, scale=0.96), run_time=0.6)

        # a small "?" between the phones while the question hangs
        q = Text("?", font=HEAD, weight=BOLD, color=YEL).scale(0.95).move_to((l.get_center() + r.get_center()) / 2)
        q = VGroup(glow(q.copy().set_stroke(YEL, 3), YEL, layers=4, spread=10, opacity=0.5), q)
        self.at(1.0)
        self.play(FadeIn(q, scale=0.5, rate_func=rate_functions.ease_out_back), run_time=0.45)

        # "AirDrop technically..." - title in, "?" out
        ttl = combo_title()
        self.at(2.6)
        self.play(FadeOut(q, scale=0.6), FadeIn(ttl, shift=DOWN * 0.2), run_time=0.6)

        # "combines" - Bluetooth lane first...
        combo = combo_links(l, r)
        bt_line, bti, wifi_line, wfi = combo
        btl, wfl = combo_labels(combo)
        self.at(3.72)
        self.play(Create(bt_line, run_time=0.45),
                  FadeIn(bti, scale=0.4, rate_func=rate_functions.ease_out_back, run_time=0.45),
                  FadeIn(btl, shift=UP * 0.1, run_time=0.4))
        # "...these two technologies" - then the Wi-Fi lane just below it
        self.at(4.22)
        self.play(Create(wifi_line, run_time=0.45),
                  FadeIn(wfi, scale=0.4, rate_func=rate_functions.ease_out_back, run_time=0.45),
                  FadeIn(wfl, shift=DOWN * 0.1, run_time=0.4))

        # hold the end state (s7 starts from it)
        self.at(DURATION)
        pad = round(DURATION * 30) / 30 - self.renderer.time
        if pad > 0.001:
            self.wait(pad)
