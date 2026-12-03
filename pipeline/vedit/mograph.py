"""Motion graphics renderers -> transparent .mov clips the overlay layer can use.

Remotion: IconPop, Counter, KineticTitle, LowerThird (funny reels)
          KeywordPop, Checklist, SplitCompare (explainers)
          Wireless3D (Three.js 3D via @remotion/three; any comp named *3D renders with --gl=angle)
Manim:    BarRace (bar charts), flow() flowcharts/cycles, manim_scene() for any custom scene
          written with `from vedit_manim import *` (see pipeline/vedit_manim.py).
Overlay (transparent .mov) -> use as a "mograph" item (placed off faces automatically).
Full-screen cutaway (opaque .mp4) -> use as a "broll" item (voice keeps playing).
"""
import os
import json
import shutil
import subprocess
from pathlib import Path

from . import config, util

REMOTION = config.ENGINES / "remotion"
MANIM_BIN = config.ENGINES / "venv" / "bin" / "manim"


def _sync_fonts():
    pub = REMOTION / "public"; pub.mkdir(exist_ok=True)
    for f in config.FONTS.glob("*.ttf"):
        dst = pub / f.name
        if not dst.exists():
            shutil.copy(f, dst)


def remotion(comp, props, out=None, frames=None, project="misc", canvas="full"):
    """canvas half -> renders 1080x960 for the split layout (components read useVideoConfig().height)."""
    _sync_fonts()
    out = Path(out or util.tmp(f"_{comp}.mov", project)).resolve()  # remotion runs in engines/remotion
    cmd = ["npx", "remotion", "render", "src/index.ts", comp, str(out), "--codec=prores",
           "--prores-profile=4444", "--pixel-format=yuva444p10le", "--image-format=png",
           f"--props={json.dumps(props)}", "--log=error"]
    if frames:
        cmd.append(f"--frames=0-{frames - 1}")
    if canvas == "half":
        cmd.append("--height=960")
    if comp.endswith("3D"):          # Three.js needs a real GPU-backed WebGL context in headless Chrome
        cmd.append("--gl=angle")
    r = subprocess.run(cmd, cwd=REMOTION, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2500:] or r.stdout[-2500:])
    return out


MANIM_TEMPLATE = '''
from manim import *
import manimpango, glob
for _f in glob.glob({fonts!r} + '/*.ttf'): manimpango.register_font(_f)
config.pixel_width, config.pixel_height, config.frame_rate = 1080, 1920, 30
config.frame_width = 9; config.frame_height = 16
DATA = {data}
TITLE = {title!r}
class BarRace(Scene):
    def construct(self):
        names, vals = list(DATA.keys()), list(DATA.values())
        mx = max(vals) or 1
        cols = [YELLOW, "#7AFF66", "#FF6B6B", "#4DA3FF", "#B469FF", ORANGE]
        t = Text(TITLE, font="Anton").scale(0.9).to_edge(UP, buff=2.6)
        self.play(Write(t), run_time=0.5)
        bars, labels, nums = VGroup(), VGroup(), VGroup()
        for i, (n, v) in enumerate(zip(names, vals)):
            y = 2.0 - i * 1.5
            b = Rectangle(width=0.01, height=0.9, fill_color=cols[i % 6], fill_opacity=1, stroke_width=0).move_to([-3.2, y, 0], aligned_edge=LEFT)
            lab = Text(n, font="Poppins").scale(0.5).next_to(b, UP, buff=0.1, aligned_edge=LEFT)
            bars.add(b); labels.add(lab)
        self.play(*[FadeIn(l, shift=RIGHT * 0.3) for l in labels], run_time=0.4)
        anims = []
        for i, (b, v) in enumerate(zip(bars, vals)):
            w = 6.2 * v / mx
            anims.append(b.animate.stretch_to_fit_width(w).move_to(b.get_left() + RIGHT * w / 2))
            num = Text(f"{{v:,}}", font="Anton").scale(0.7).move_to([-3.2 + w + 0.55, b.get_y(), 0])
            nums.add(num)
        self.add(bars)
        self.play(*anims, run_time=1.4, rate_func=rate_functions.ease_out_cubic)
        self.play(*[FadeIn(n, scale=1.4) for n in nums], run_time=0.35)
        self.wait(0.8)
'''


def manim_bars(data, title, out=None, project="misc"):
    work = util.tmpdir(f"manim_bars_{os.getpid()}", project)
    (work / "scene.py").write_text(MANIM_TEMPLATE.format(data=json.dumps(data), title=title, fonts=str(config.FONTS)))
    env = {**__import__("os").environ, "PATH": f"{config.ENGINES / 'venv' / 'bin'}:/opt/homebrew/bin:/usr/bin:/bin"}
    r = subprocess.run([str(MANIM_BIN), "-qh", "--transparent", "--format=mov", "--media_dir", str(work / "media"),
                        "--disable_caching", "scene.py", "BarRace"], cwd=work, capture_output=True, text=True, env=env)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2500:])
    mov = next((work / "media").rglob("BarRace.mov"))
    out = Path(out or util.tmp("_bars.mov", project))
    shutil.move(mov, out)
    return out


def _manim_env():
    import os
    venv = config.ENGINES / "venv" / "bin"
    tex = config.ENGINES / "TinyTeX" / "bin" / "universal-darwin"
    return {**os.environ, "PATH": f"{venv}:{tex}:/opt/homebrew/bin:/usr/bin:/bin",
            "PYTHONPATH": str(config.ROOT / "pipeline"), "VEDIT_HOME": str(config.ROOT)}


def manim_scene(file, scene, out=None, overlay=False, project="misc", draft=False, canvas="full"):
    """Render any Manim scene. overlay=True -> transparent .mov (sits on top of the speaker);
    overlay=False -> full-screen .mp4 cutaway with the dark brand background.
    draft=True renders at low quality/fps for a fast look.
    canvas: full (1080x1920) | half (1080x960, split layout) | pip (full, keeps the face-bubble corner free)."""
    file = Path(file).resolve()
    # own folder per call: parallel agents must not wipe each other's renders
    work = util.tmpdir(f"manim_{file.stem}_{scene}_{os.getpid()}", project)
    ext = "mov" if overlay else "mp4"
    cmd = [str(MANIM_BIN), "-ql" if draft else "-qh", "--media_dir", str(work / "media"), "--disable_caching",
           "--format", ext]
    if overlay:
        cmd.append("--transparent")
    if draft:
        cmd += ["--frame_rate", "15"]
    env = {**_manim_env(), "VEDIT_CANVAS": canvas}
    r = subprocess.run(cmd + [str(file), scene], cwd=file.parent, capture_output=True, text=True, env=env)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-3000:] or r.stdout[-3000:])
    res = max((work / "media").rglob(f"{scene}.{ext}"), key=lambda q: q.stat().st_mtime)
    out = Path(out or util.tmp(f"_{scene}.{ext}", project))
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(res, out)
    shutil.rmtree(work, ignore_errors=True)
    return out


FLOW_TEMPLATE = """from vedit_manim import *
class FlowScene(Flow):
    STEPS = {steps!r}
    TITLE = {title!r}
    TIMES = {times!r}
    LAYOUT = {layout!r}
    PACKET = {packet!r}
    TOTAL = {total!r}
    bg = {bg!r}
"""


def flow(steps, title="", times=None, layout="vertical", packet=True, total=None, overlay=False, out=None,
         project="misc", canvas="full"):
    """Flowchart that builds step by step. times[i] = when step i appears (s), to match the voice.
    layout: vertical (A -> B -> C) or cycle (loop back to start)."""
    work = util.tmpdir(f"manim_flow_{os.getpid()}", project)
    f = work / "flow_scene.py"
    f.write_text(FLOW_TEMPLATE.format(steps=list(steps), title=title, times=times, layout=layout, packet=packet,
                                      total=total, bg="none" if overlay else "dark"))
    return manim_scene(f, "FlowScene", out, overlay=overlay, project=project, canvas=canvas)
