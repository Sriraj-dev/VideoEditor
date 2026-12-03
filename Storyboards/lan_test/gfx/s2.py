"""Scene 2: two computers joined by one cable, data goes across and comes back.
Canvas: half (graphic on top, speaker below). Mode: cutaway (dark background).
Ends on the two PCs + cable, centred: scene 3 starts from this exact layout.
"""
from vedit_manim import *

DURATION = 7.15

# Shared look for scenes 2-6
PC_X = 2.4          # PCs sit at x = -PC_X and +PC_X
PC_Y = -0.1         # vertical centre of the monitor screen
CABLE = MUTE        # cables are light grey lines
CABLE_W = 8


def monitor(name):
    """Simple monitor icon: blue outlined screen, neck, base, and a label underneath."""
    screen = RoundedRectangle(corner_radius=0.14, width=2.0, height=1.4,
                              stroke_color=BLU, stroke_width=7, fill_color=PANEL, fill_opacity=1)
    neck = Rectangle(width=0.22, height=0.32, stroke_width=0, fill_color=BLU, fill_opacity=1)
    neck.next_to(screen, DOWN, buff=0)
    base = RoundedRectangle(corner_radius=0.05, width=0.9, height=0.12,
                            stroke_width=0, fill_color=BLU, fill_opacity=1).next_to(neck, DOWN, buff=0)
    tag = Text(name, font=HEAD, color=INK, weight=BOLD).scale(0.46).next_to(base, DOWN, buff=0.28)
    return VGroup(screen, neck, base, tag)


def packet():
    """Data packet: small glowing yellow rounded square."""
    core = RoundedRectangle(corner_radius=0.07, width=0.34, height=0.34,
                            stroke_width=0, fill_color=YEL, fill_opacity=1)
    glow = RoundedRectangle(corner_radius=0.14, width=0.62, height=0.62,
                            stroke_width=0, fill_color=YEL, fill_opacity=0.28)
    return VGroup(glow, core)


class S2(Explainer):
    def send(self, path, target_screen, run_time, *extra):
        """Move a packet along the cable, then flash the receiving screen (plus any extra animations)."""
        p = packet().move_to(path.get_start())
        self.play(FadeIn(p, scale=0.5), run_time=0.15)
        self.play(MoveAlongPath(p, path), run_time=run_time, rate_func=rate_functions.ease_in_out_sine)
        self.play(FadeOut(p, scale=0.5),
                  Indicate(target_screen, color=YEL, scale_factor=1.06), *extra, run_time=0.35)

    def construct(self):
        # "Early days" tag at the top
        txt = Text("Early days", font=HEAD, color=YEL, weight=BOLD).scale(0.44)
        pill = RoundedRectangle(corner_radius=0.25, width=txt.width + 0.6, height=txt.height + 0.4,
                                stroke_color=YEL, stroke_width=5, fill_color=PANEL, fill_opacity=1)
        tag = VGroup(pill, txt.move_to(pill)).move_to([0, SAFE_TOP - 0.45, 0])

        pc1 = monitor("PC 1").move_to([-PC_X, 0, 0])
        pc2 = monitor("PC 2").move_to([PC_X, 0, 0])
        for pc in (pc1, pc2):
            pc.shift(UP * (PC_Y - pc[0].get_y()))

        # Cable runs along the desk: from PC 1's base to PC 2's base
        y = pc1[2].get_y()
        cable = Line([pc1[2].get_right()[0], y, 0], [pc2[2].get_left()[0], y, 0],
                     color=CABLE, stroke_width=CABLE_W)

        # 0.5 s: "early on"
        self.at(0.5)
        self.play(FadeIn(tag, shift=DOWN * 0.25), run_time=0.35)

        # 1.2 s: "two computers"
        self.at(1.2)
        self.play(LaggedStart(FadeIn(pc1, shift=RIGHT * 0.4), FadeIn(pc2, shift=LEFT * 0.4),
                              lag_ratio=0.3), run_time=0.6)

        # 3.4 s: "with a cable" -> cable draws from PC 1 to PC 2
        self.at(3.4)
        self.play(Create(cable), run_time=0.6, rate_func=smooth)

        # 4.0 s: "data went through the wire" -> packet PC 1 -> PC 2
        self.at(4.0)
        self.send(cable.copy(), pc2[0], run_time=0.9)    # ends ~5.4 s

        # 5.45 s: "from one machine to the other" -> one comes back PC 2 -> PC 1
        self.at(5.45)
        # as it lands, the tag leaves: PCs + cable stay centred and calm for scene 3
        self.send(cable.copy().reverse_points(), pc1[0], 0.9,
                  FadeOut(tag, shift=UP * 0.2))           # ends ~6.85 s

        # No fade-out at the end (scene 3 continues from this frame), just hold to the exact length
        self.at(DURATION)
