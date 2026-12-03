"""vedit — reel editing pipeline.

  vedit info <video>                         size, fps, length, audio
  vedit look <video> [--every 1]             frames every N s + contact sheet (to review footage)
  vedit transcribe <video> [--model small]   word-level Roman Hinglish JSON
  vedit cut <video> <out> [--words w.json]   cut silences + filler words
  vedit captions <video> <words.json> <out>  burn word-by-word captions (face-aware)
  vedit grade <video> <out> [--look cinematic]
  vedit montage <music> <clip...> --out x.mp4 [--seconds 15]
  vedit mix <video> <out> [--music m.mp3] [--sfx name@sec ...]
  vedit sfx                                  (re)generate the SFX pack in Brand Kit/sfx
  vedit remotion <CompId> --props '{...}' [--canvas full|half|pip] [--out]   render any Remotion composition
  vedit sheet <video> [--at 0.5,2,4.1] [--n 6]   contact sheet of frames (alpha shown over green) to check a clip
  vedit mograph icon|counter|title|lower|bars|keyword|checklist|compare|flow|wireless3d --props '{...}'
  vedit manim <scene.py> <SceneName> [--overlay] [--draft]   custom Manim scene (from vedit_manim import *)
  vedit storyboard build|serve <project>
  vedit render <project> [--final]           preview (default) or final render of APPROVED scenes
  vedit qc <video>                           loudness / size / fps / frame sheet
  vedit selftest                             end-to-end test of every feature (in scratch)
  vedit selftest-edu                         same, for the explainer graphics
"""
import argparse
import json
import sys
from pathlib import Path

from . import config, util


def main(argv=None):
    ap = argparse.ArgumentParser(prog="vedit", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("info"); p.add_argument("video")
    p = sp.add_parser("look"); p.add_argument("video"); p.add_argument("--every", type=float, default=1.0); p.add_argument("--project", default="misc")
    p = sp.add_parser("transcribe"); p.add_argument("video"); p.add_argument("--model", default="small"); p.add_argument("--lang", default="en", help="en = English-first Hinglish (explainers), hi = Hindi-first"); p.add_argument("--vocab", default="", help="topic words, e.g. 'Bluetooth, WiFi, GHz'"); p.add_argument("--chunk", type=float, default=20); p.add_argument("--out")
    p = sp.add_parser("cut"); p.add_argument("video"); p.add_argument("out"); p.add_argument("--words"); p.add_argument("--min-sil", type=float, default=0.45); p.add_argument("--aggressive", action="store_true"); p.add_argument("--preview", action="store_true")
    p = sp.add_parser("captions"); p.add_argument("video"); p.add_argument("words"); p.add_argument("out"); p.add_argument("--preview", action="store_true")
    p = sp.add_parser("grade"); p.add_argument("video"); p.add_argument("out"); p.add_argument("--look", default="cinematic"); p.add_argument("--preview", action="store_true")
    p = sp.add_parser("montage"); p.add_argument("music"); p.add_argument("clips", nargs="+"); p.add_argument("--out", required=True); p.add_argument("--seconds", type=float, default=15); p.add_argument("--preview", action="store_true")
    p = sp.add_parser("mix"); p.add_argument("video"); p.add_argument("out"); p.add_argument("--music"); p.add_argument("--music-start", type=float, default=0); p.add_argument("--sfx", nargs="*", default=[]); p.add_argument("--words"); p.add_argument("--mute-noise", action="store_true")
    sp.add_parser("sfx")
    p = sp.add_parser("mograph"); p.add_argument("kind", choices=["icon", "counter", "title", "lower", "bars", "keyword", "checklist", "compare", "flow", "wireless3d"]); p.add_argument("--props", default="{}"); p.add_argument("--out"); p.add_argument("--canvas", default="full", choices=["full", "half", "pip"])
    p = sp.add_parser("manim"); p.add_argument("file"); p.add_argument("scene"); p.add_argument("--overlay", action="store_true"); p.add_argument("--draft", action="store_true"); p.add_argument("--out"); p.add_argument("--canvas", default="full", choices=["full", "half", "pip"])
    p = sp.add_parser("remotion"); p.add_argument("comp"); p.add_argument("--props", default="{}"); p.add_argument("--out"); p.add_argument("--canvas", default="full", choices=["full", "half", "pip"])
    p = sp.add_parser("sheet"); p.add_argument("video"); p.add_argument("--at", default=""); p.add_argument("--n", type=int, default=6); p.add_argument("--bg", default="#2a6f3a"); p.add_argument("--out")
    p = sp.add_parser("storyboard"); p.add_argument("action", choices=["build", "serve"]); p.add_argument("project"); p.add_argument("--port", type=int, default=8765)
    p = sp.add_parser("render"); p.add_argument("project"); p.add_argument("--final", action="store_true")
    p = sp.add_parser("qc"); p.add_argument("video"); p.add_argument("--preview", action="store_true")
    sp.add_parser("selftest"); sp.add_parser("selftest-edu")
    a = ap.parse_args(argv)

    if a.cmd == "info":
        print(json.dumps(util.video_info(a.video), indent=1))
    elif a.cmd == "look":
        from . import frames
        sheet, fr = frames.review(a.video, a.project, a.every)
        print(f"{len(fr)} frames -> {sheet}")
    elif a.cmd == "transcribe":
        from . import transcribe
        w = transcribe.transcribe(a.video, model=a.model, lang=a.lang, chunk=a.chunk, vocab=a.vocab)
        out = a.out or str(config.SCRATCH / (Path(a.video).stem + ".words.json"))
        transcribe.save(w, out)
        print(" ".join(x["word"] for x in w)); print(f"\n{len(w)} words -> {out}")
    elif a.cmd == "cut":
        from . import cut, transcribe
        words = transcribe.load(a.words) if a.words else None
        keep, nw = cut.auto_cut(a.video, a.out, words, a.min_sil, a.aggressive, a.preview)
        if nw is not None:
            transcribe.save(nw, Path(a.words).with_suffix(".cut.json"))
        print(f"kept {len(keep)} pieces, {util.duration(a.out):.1f}s (from {util.duration(a.video):.1f}s)")
    elif a.cmd == "captions":
        from . import captions, transcribe
        from .faces import track
        ass = util.tmp(".ass")
        pl = captions.build_ass(transcribe.load(a.words), ass, face_track=track(a.video))
        captions.burn(a.video, ass, a.out, a.preview)
        print(f"{len(pl)} caption groups -> {a.out}")
    elif a.cmd == "grade":
        from . import grade
        grade.apply(a.video, a.out, a.look, a.preview); print(a.out)
    elif a.cmd == "montage":
        from . import montage, timeline
        segs, info = montage.build(a.clips, a.music, a.seconds)
        tmpv = util.tmp(".mov")
        timeline.render(segs, tmpv, a.preview)
        from . import audio
        audio.mix(tmpv, a.out, music=a.music, music_db=-6, clean=False)
        print(f"tempo {info['tempo']:.0f} bpm, {len(segs)} cuts -> {a.out}")
    elif a.cmd == "mix":
        from . import audio, transcribe
        sfx = []
        for s in a.sfx:
            name, at = s.rsplit("@", 1)
            path = config.SFX / f"{name}.wav" if not Path(name).exists() else Path(name)
            sfx.append({"path": str(path), "at": float(at), "name": name})
        words = transcribe.load(a.words) if a.words else None
        audio.mix(a.video, a.out, sfx=sfx, music=a.music, music_start=a.music_start, words=words, mute_noise=a.mute_noise)
        print(a.out)
    elif a.cmd == "sfx":
        from . import sfxgen
        for p in sfxgen.generate_all():
            print(p)
    elif a.cmd == "manim":
        from . import mograph
        print(mograph.manim_scene(a.file, a.scene, a.out, overlay=a.overlay, draft=a.draft, canvas=a.canvas))
    elif a.cmd == "mograph":
        from . import mograph
        props = json.loads(a.props)
        if a.kind == "bars":
            out = mograph.manim_bars(props.get("data", {"A": 10, "B": 25, "C": 18}), props.get("title", "Comparison"), a.out)
        elif a.kind == "flow":
            out = mograph.flow(out=a.out, canvas=a.canvas, **props)
        else:
            comp = {"icon": "IconPop", "counter": "Counter", "title": "KineticTitle", "lower": "LowerThird",
                    "keyword": "KeywordPop", "checklist": "Checklist", "compare": "SplitCompare", "wireless3d": "Wireless3D"}[a.kind]
            out = mograph.remotion(comp, props, a.out, canvas=a.canvas)
        print(out)
    elif a.cmd == "remotion":
        from . import mograph
        print(mograph.remotion(a.comp, json.loads(a.props), a.out, canvas=a.canvas))
    elif a.cmd == "sheet":
        from . import util
        print(util.frame_sheet(a.video, [float(x) for x in a.at.split(",") if x.strip()] or None, a.n, a.bg, a.out))
    elif a.cmd == "storyboard":
        from . import storyboard
        if a.action == "build":
            print(storyboard.build(a.project))
        else:
            storyboard.serve(a.project, a.port)
    elif a.cmd == "render":
        from . import render
        outs = render.render_project(a.project, preview=not a.final)
        print(json.dumps(outs, indent=1, ensure_ascii=False))
    elif a.cmd == "selftest":
        from . import selftest
        selftest.run()
    elif a.cmd == "selftest-edu":
        from . import selftest_edu
        selftest_edu.run()
    elif a.cmd == "qc":
        from . import qc
        print(json.dumps(qc.check(a.video, expect_preview=a.preview), indent=1))


if __name__ == "__main__":
    main()
