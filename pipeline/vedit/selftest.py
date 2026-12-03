"""End-to-end self test. Builds a tiny project in the scratch folder (not in your project folders),
runs storyboard -> approvals -> preview render -> final render -> QC, and checks every feature.

    vedit selftest
"""
import json
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import config, util

S = config.SCRATCH / "selftest"


def _say(text, out):
    aiff = out.with_suffix(".aiff")
    subprocess.run(["say", "-v", "Lekha", "-o", str(aiff), text], check=True)
    util.ff("-i", aiff, "-ar", "48000", "-ac", "2", out)


def make_samples():
    S.mkdir(parents=True, exist_ok=True)
    src = S / "talk.mp4"
    if src.exists():
        return
    _say("उम्म... दोस्तों, आज मैं आपको एक मज़ेदार कहानी बताने वाली हूँ। [[slnc 1200]] सच में यार, ये बहुत कमाल का था। "
         "[[slnc 900]] तो हुआ यूँ कि हम सब गोवा जा रहे थे, और गाड़ी बीच रास्ते में बंद हो गई। [[slnc 1000]] "
         "फिर क्या, सबने धक्का लगाया! [[slnc 800]] लाइक और शेयर ज़रूर करना।", S / "voice.wav")
    d = util.duration(S / "voice.wav")
    face = S / "face.png"
    if not face.exists():   # public-domain NASA portrait (scikit-image sample)
        util.run(["curl", "-sSfL", "-o", face,
                  "https://raw.githubusercontent.com/scikit-image/scikit-image/v0.24.0/skimage/data/astronaut.png"])
    util.ff("-f", "lavfi", "-i", f"gradients=s=1920x1080:c0=0x1d3557:c1=0x457b9d:speed=0.02:d={d}",
            "-loop", "1", "-i", face, "-f", "lavfi", "-i", f"anoisesrc=d={d}:c=brown:a=0.05", "-i", S / "voice.wav",
            "-filter_complex", "[1:v]scale=760:760,format=yuv420p[a];[0:v][a]overlay=x='1150+20*sin(t)':y=160[v];"
            "[3:a][2:a]amix=inputs=2:normalize=0[aud]", "-map", "[v]", "-map", "[aud]", "-t", f"{d}", "-r", "30",
            "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", src)
    util.ff("-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=6", "-c:v", "libx264", "-pix_fmt", "yuv420p", S / "broll1.mp4")
    util.ff("-f", "lavfi", "-i", "mandelbrot=s=1080x1920:r=30", "-t", "6", "-c:v", "libx264", "-pix_fmt", "yuv420p", S / "broll2.mp4")
    util.ff("-f", "lavfi", "-i", "cellauto=s=640x360:r=30:rule=110", "-t", "6", "-vf",
            "scale=1920:1080:flags=neighbor,hue=h=t*40:s=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", S / "broll3.mp4")
    im = Image.new("RGBA", (600, 400), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, 599, 399], 30, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=8)
    f = ImageFont.truetype(str(config.FONTS / "Anton-Regular.ttf"), 80)
    dr.text((300, 200), "MEME\nGOES HERE", font=f, fill=(0, 0, 0), anchor="mm", align="center")
    im.save(S / "meme.png")


def run():
    t0 = time.time()
    from . import cut, mograph, render, storyboard, transcribe
    # redirect project folders into scratch for the test
    config.STORYBOARDS = S / "Storyboards"; config.EXPORTS = S / "Exports"
    render.config.STORYBOARDS = config.STORYBOARDS; storyboard.config.STORYBOARDS = config.STORYBOARDS
    make_samples()
    print("1/7 transcribe + cut silences/fillers")
    words = transcribe.transcribe(S / "talk.mp4", model="small", lang="hi", project="selftest")
    keep, nw = cut.auto_cut(S / "talk.mp4", S / "talk_cut.mp4", words)
    cw = transcribe.transcribe(S / "talk_cut.mp4", model="small", lang="hi", project="selftest")
    total = util.duration(S / "talk_cut.mp4")
    print(f"   {util.duration(S / 'talk.mp4'):.1f}s -> {total:.1f}s, {len(cw)} words")
    print("2/7 motion graphics")
    icon = mograph.remotion("IconPop", {"icon": "fire", "color": "#FF7A00", "label": "KADAK!"}, S / "icon.mov")
    bars = mograph.manim_bars({"Goa": 12, "Manali": 8, "Jaipur": 5}, "Trips 2026", S / "bars.mov")
    # scene ranges on the cut talk clip
    b1, b2 = min(3.0, total / 5), min(8.0, total / 2)
    def local(a, b):
        return [{**w, "start": w["start"] - a, "end": w["end"] - a, "scene": sid}
                for w in cw if a <= w["start"] < b for sid in [{0: 1, b1: 3, b2: 4}[a]]]
    plan = {
        "title": "Selftest — Goa trip", "idea": "car breaks down; twist = polaroid freeze 'memory unlocked'",
        "emphasis": ["goa", "band", "dhakka", "kamal"],
        "scenes": [
            {"id": 1, "src": str(S / "talk_cut.mp4"), "in": 0, "out": b1, "punch": [[0.2, 0.9, 0.18]],
             "board": {"what": "Hook", "cut": "open on face", "text": "GOA TRIP FAIL (slam)", "effect": "punch-in", "sound": "riser", "music": "intro"}},
            {"id": 2, "src": str(S / "broll3.mp4"), "in": 0, "out": 3.6, "audio": "mute",
             "ramp": [[0, 1.0, 2.0], [1.0, 1.6, 0.4], [1.6, 3.6, 2.0]], "shake": [[0.6, 0.6, 18]],
             "transition": {"type": "whip", "dur": 0.25},
             "board": {"what": "Road b-roll", "cut": "whip", "text": "—", "effect": "speed ramp + shake", "sound": "whoosh", "music": "beat drop"}},
            {"id": 3, "src": str(S / "talk_cut.mp4"), "in": b1, "out": b2, "bw": [[max(0, b2 - b1 - 1.2), 1.2]],
             "freeze": {"dur": 1.0, "style": "polaroid"}, "transition": {"type": "flash", "dur": 0.15},
             "board": {"what": "Story", "cut": "flash", "text": "typewriter", "effect": "B&W snap + polaroid freeze", "sound": "shutter", "music": "dip"}},
            {"id": 4, "src": str(S / "talk_cut.mp4"), "in": b2, "out": total, "punch": [[1.0, 1.0, 0.12]],
             "transition": {"type": "zoom", "dur": 0.3},
             "board": {"what": "Payoff", "cut": "zoom", "text": "stamp + meme", "effect": "PiP + chart", "sound": "buzzer", "music": "full"}},
            {"id": 5, "src": str(S / "broll1.mp4"), "in": 0, "out": 2,
             "board": {"what": "Extra (should be REJECTED)", "cut": "-", "text": "-", "effect": "-", "sound": "-", "music": "-"}},
        ],
        "words": local(0, b1) + local(b1, b2) + local(b2, total + 1),
        "overlays": [
            {"type": "title", "scene": 1, "text": "GOA TRIP FAIL", "start": 0.05, "end": 1.6, "anim": "slam", "color": "yellow"},
            {"type": "mograph", "scene": 1, "path": str(icon), "start": 1.6, "end": 2.8},
            {"type": "title", "scene": 3, "text": "flashback...", "start": 0.2, "end": 2.0, "anim": "typewriter", "style": "Script"},
            {"type": "stamp", "scene": 3, "text": "MEMORY UNLOCKED", "start": b2 - b1 + 0.1, "dur": 0.9, "color": "red"},
            {"type": "image", "scene": 4, "path": str(S / "meme.png"), "start": 0.3, "end": 1.6, "y": 380, "w": 560},
            {"type": "pip", "scene": 4, "path": str(S / "broll1.mp4"), "start": 1.8, "end": 3.6, "corner": "tr", "w": 360},
            {"type": "broll", "scene": 4, "path": str(S / "broll2.mp4"), "start": 3.8, "end": 4.6},
            {"type": "mograph", "scene": 4, "path": str(bars), "start": 4.7, "end": 6.9},
            {"type": "title", "scene": 4, "text": "dhakka power", "start": 2.0, "end": 3.4, "anim": "bounce", "style": "Comic", "y": 520},
        ],
        "sfx": [
            {"scene": 1, "path": str(config.SFX / "riser.wav"), "at": 0.0, "name": "riser"},
            {"scene": 2, "path": str(config.SFX / "whoosh.wav"), "at": 0.0, "name": "whoosh"},
            {"scene": 3, "path": str(config.SFX / "camera_shutter.wav"), "at": b2 - b1, "name": "shutter"},
            {"scene": 4, "path": str(config.SFX / "buzzer.wav"), "at": 0.3, "name": "buzzer"},
        ],
        "grade": {"look": "cinematic", "vignette": True, "grain": True},
        "audio": {"clean": True, "mute_noise": True,
                  "preview_music": str(config.MUSIC / "Funkorama.mp3"), "preview_music_start": 0,
                  "instagram_song": {"title": "(pick from trending list)", "artist": "-", "start": "0:30", "why": "test"}},
        "post": {"caption": "Goa trip pe gaadi band 😭 #selftest", "cover_text": "GOA TRIP\nFAIL", "cover_time": 0.5},
    }
    sb = config.STORYBOARDS / "selftest"; sb.mkdir(parents=True, exist_ok=True)
    (sb / "edit.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
    print("3/7 storyboard page")
    page = storyboard.build("selftest")
    print("   ", page)
    (sb / "approvals.json").unlink(missing_ok=True)
    print("4/7 render must refuse without approvals")
    try:
        render.render_project("selftest", preview=True); raise AssertionError("rendered without approval!")
    except SystemExit as e:
        print("   ok:", e)
    (sb / "approvals.json").write_text(json.dumps({"scenes": {"1": {"status": "approved"}, "2": {"status": "approved"},
        "3": {"status": "approved"}, "4": {"status": "approved"}, "5": {"status": "rejected", "notes": "not needed"}}}))
    print("5/7 quick preview (540x960)")
    t = time.time(); pv = render.render_project("selftest", preview=True); print(f"   {time.time() - t:.0f}s", pv["qc"]["issues"] or "QC clean")
    print("6/7 final render (1080x1920)")
    t = time.time(); fin = render.render_project("selftest", preview=False); print(f"   {time.time() - t:.0f}s")
    print("7/7 QC")
    print(json.dumps(fin["qc"]["ok"] + fin["qc"]["issues"], indent=1))
    from .audio import integrated_lufs
    print("   preview-music loudness:", integrated_lufs(fin["preview_music"]))
    print(f"done in {time.time() - t0:.0f}s ->", fin["main"])
    return fin
