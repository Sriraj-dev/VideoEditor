"""Scene 3: five computers + a switch = a network -> it's all in one place, so it's a LAN.

Canvas: half (1080x960, frame 9 x 8 units), cutaway. Duration 9.05 s.
Shared look with scenes 2-6: monitors = BLU outline, cables = light grey, packets = glowing YEL squares.
"""
from vedit_manim import *

DURATION = 9.05
CABLE = "#C8C8D0"          # light grey cable (shared look across scenes)

# ---------- helpers ----------

def monitor(letter):
    """Simple monitor icon: outlined screen with a letter, a neck and a base."""
    screen = RoundedRectangle(corner_radius=0.1, width=1.05, height=0.72,
                              stroke_color=BLU, stroke_width=6, fill_color=BG, fill_opacity=1)
    neck = Line(screen.get_bottom(), screen.get_bottom() + DOWN * 0.16, color=BLU, stroke_width=6)
    base = Line(LEFT * 0.26, RIGHT * 0.26, color=BLU, stroke_width=6).move_to(neck.get_end())
    name = Text(letter, font=HEAD, weight=BOLD, color=INK).scale(0.42).move_to(screen)
    return VGroup(screen, neck, base, name)


def switch_box():
    """Small grey central box (switch/hub) with a row of port dots."""
    body = RoundedRectangle(corner_radius=0.1, width=1.0, height=0.46,
                            stroke_color=MUTE, stroke_width=5, fill_color=PANEL, fill_opacity=1)
    ports = VGroup(*[Dot(radius=0.045, color=MUTE) for _ in range(5)]).arrange(RIGHT, buff=0.1).move_to(body)
    return VGroup(body, ports)


def packet():
    """Data packet: small glowing yellow rounded square."""
    core = RoundedRectangle(corner_radius=0.05, width=0.24, height=0.24,
                            stroke_width=0, fill_color=YEL, fill_opacity=1)
    halo = RoundedRectangle(corner_radius=0.1, width=0.46, height=0.46,
                            stroke_width=0, fill_color=YEL, fill_opacity=0.28)
    return VGroup(halo, core)


def edge_point(pc, toward, d=0.5):
    """A point just outside a monitor's screen, in the direction of `toward`."""
    c = pc[0].get_center()
    v = toward - c
    return c + v / np.linalg.norm(v) * d


# ---------- scene ----------

class S3(Explainer):
    def construct(self):
        cy = -0.75                      # centre of the network (below the label row)
        hub_pos = np.array([0, cy, 0])
        spots = {                       # where each PC sits around the switch
            "A": [-2.85, cy + 0.25, 0],
            "B": [0, cy + 1.6, 0],
            "C": [2.85, cy + 0.25, 0],
            "D": [1.75, cy - 1.55, 0],
            "E": [-1.75, cy - 1.55, 0],
        }
        pcs = {k: monitor(k) for k in spots}

        # Start state = scene 2's end: two PCs left/right, joined by one cable, centred.
        pcs["A"].move_to([-2.5, cy, 0])
        pcs["C"].move_to([2.5, cy, 0])
        old_cable = Line(pcs["A"][0].get_right(), pcs["C"][0].get_left(), color=CABLE, stroke_width=6)
        self.add(old_cable, pcs["A"], pcs["C"])

        # Final spots (screen centred on the spot)
        def place(k):
            return pcs[k].copy().shift(np.array(spots[k]) - pcs[k][0].get_center())
        hub = switch_box().move_to(hub_pos)

        # ~0.6 s "five computers": the two slide out, three more pop in, switch appears
        self.at(0.4)
        for k in ["B", "D", "E"]:
            pcs[k].shift(np.array(spots[k]) - pcs[k][0].get_center())
        self.play(
            FadeOut(old_cable, run_time=0.25),
            Transform(pcs["A"], place("A")), Transform(pcs["C"], place("C")),
            FadeIn(hub, scale=0.5),
            LaggedStart(*[FadeIn(pcs[k], scale=0.4) for k in ["B", "D", "E"]], lag_ratio=0.25),
            run_time=0.6,
        )

        # Cables from every PC to the switch (drawn behind both)
        cables = {k: Line(edge_point(pcs[k], hub_pos, 0.42), hub.get_center(),
                          color=CABLE, stroke_width=6) for k in spots}
        for c in cables.values():
            c.set_z_index(-1)
        self.play(LaggedStart(*[Create(cables[k]) for k in "ABCDE"], lag_ratio=0.15), run_time=0.75)

        # ~2.0 s "any one ... to any other": packet A -> switch -> D, then C -> switch -> B
        def hop(src, dst, t0):
            self.at(t0)
            p = packet().set_z_index(5)
            path = VMobject().set_points_as_corners([
                edge_point(pcs[src], hub_pos), hub_pos, edge_point(pcs[dst], hub_pos)])
            p.move_to(path.get_start())
            self.play(FadeIn(p, scale=0.5), pcs[src][0].animate.set_stroke(YEL), run_time=0.12)
            self.play(MoveAlongPath(p, path), hub[0].animate.set_stroke(YEL),
                      run_time=0.75, rate_func=rate_functions.ease_in_out_sine)
            self.play(FadeOut(p, scale=0.5), pcs[src][0].animate.set_stroke(BLU), hub[0].animate.set_stroke(MUTE),
                      Indicate(pcs[dst], color=YEL, scale_factor=1.12), run_time=0.3)

        hop("A", "D", 1.9)
        hop("C", "B", 3.1)

        # "that's a network" (spoken ~4.73-4.98): label pops at the top
        word = Text("Network", font=HEAD, weight=BOLD, color=YEL).scale(0.62)
        word.move_to([SAFE_X, SAFE_TOP - 0.38, 0])
        self.at(4.55)
        self.play(FadeIn(word, scale=0.5), run_time=0.35)

        # ~7.0 s "Local Area Network": dashed yellow box around all five + label becomes the full name
        everything = VGroup(*pcs.values(), hub)
        area = DashedVMobject(
            RoundedRectangle(corner_radius=0.3, width=everything.width + 0.45, height=everything.height + 0.4,
                             stroke_color=YEL, stroke_width=5).move_to(everything),
            num_dashes=60)
        full = Text("LAN = Local Area Network", font=HEAD, weight=BOLD, color=INK).scale(0.55)
        if full.width > SAFE_W:
            full.scale_to_fit_width(SAFE_W)
        full.move_to(word)
        # character index (spaces don't count): L A N = L o c a l A r e a N e t w o r k
        full[0:3].set_color(YEL)                    # "LAN" in yellow from the start
        self.at(6.95)
        self.play(Create(area), ReplacementTransform(word, full[13:20]),
                  FadeIn(full[0:13], shift=DOWN * 0.15), run_time=0.45)
        # light up L, A, N as each word is said (local 7.43, area 7.82, network 8.13)
        for i, t in [(4, 7.45), (9, 7.8), (13, 8.1)]:
            self.at(t)
            self.play(full[i].animate.set_color(YEL).scale(1.25), run_time=0.15)
            self.play(full[i].animate.scale(1 / 1.25), run_time=0.1)

        # Hold to the end (no fade: scene 4 picks up from here)
        self.at(DURATION)
