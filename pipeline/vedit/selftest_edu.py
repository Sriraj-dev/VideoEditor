"""Explainer self test: a sample "Website kaise khulti hai?" video that uses every explainer piece:
keyword pop-up, checklist, split comparison, Manim flowchart cutaway, custom Manim overlay (LaTeX),
screen-recording zoom (as a scene and as a cutaway), progress bar + chapters, source text.
Everything is built in the scratch folder.

    vedit selftest-edu
"""
import json
import time

from PIL import Image, ImageDraw, ImageFont

from . import config, util
from .selftest import S as S0, _say, make_samples

S = config.SCRATCH / "selftest_edu"

CUSTOM_SCENE = r'''
from vedit_manim import *

class Latency(Explainer):
    """Overlay: how fast the whole thing is."""
    bg = "none"
    def construct(self):
        f = MathTex(r"t < 100\,\text{ms}", color=YEL).scale(1.9)
        sub = label("palak jhapakne se tez", size=0.5, font=HEAD)
        g = VGroup(f, sub).arrange(DOWN, buff=0.3)
        bg = RoundedRectangle(corner_radius=0.3, width=g.width + 0.8, height=g.height + 0.7,
                              fill_color=PANEL, fill_opacity=0.9, stroke_color=YEL, stroke_width=6)
        card = VGroup(bg, g.move_to(bg)).move_to([SAFE_X, 0, 0])
        self.play(FadeIn(bg, scale=0.7), Write(f), run_time=0.6)
        self.play(FadeIn(sub, shift=UP * 0.2), run_time=0.3)
        self.wait(1.4)
        self.end()
'''


def _browser_frames():
    """Fake screen recording: a browser where a URL gets typed, then the page loads."""
    W, H = 1920, 1080
    f_ui = ImageFont.truetype(str(config.FONTS / "Poppins-ExtraBold.ttf"), 44)
    f_big = ImageFont.truetype(str(config.FONTS / "Montserrat-Black.ttf"), 120)
    url = "google.com"
    states = [(url[:i], False) for i in range(0, len(url) + 1, 2)] + [(url, False), (url, True)]
    paths = []
    for i, (typed, loaded) in enumerate(states):
        im = Image.new("RGB", (W, H), (245, 246, 250))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, 150], fill=(222, 225, 232))
        for k, c in enumerate([(255, 95, 87), (255, 189, 46), (39, 201, 63)]):
            d.ellipse([40 + k * 50, 55, 76 + k * 50, 91], fill=c)
        d.rounded_rectangle([260, 40, 1500, 110], 35, fill=(255, 255, 255), outline=(180, 180, 190), width=3)
        d.text((300, 75), "https://" + typed + ("" if loaded else "|"), font=f_ui, fill=(30, 30, 30), anchor="lm")
        if loaded:
            d.text((W // 2, 470), "Google", font=f_big, fill=(66, 133, 244), anchor="mm")
            d.rounded_rectangle([560, 600, 1360, 690], 45, outline=(190, 190, 200), width=4, fill=(255, 255, 255))
        else:
            d.text((W // 2, 560), "loading..." if typed == url else "", font=f_ui, fill=(150, 150, 160), anchor="mm")
        p = S / f"ui_{i:02d}.png"; im.save(p); paths.append(p)
    return paths


def make_samples_edu():
    S.mkdir(parents=True, exist_ok=True)
    make_samples()          # reuses face.png from the main selftest
    if not (S / "talk.mp4").exists():
        _say("क्या आपने कभी सोचा है, कि गूगल डॉट कॉम टाइप करते ही, वेबसाइट कैसे खुल जाती है? [[slnc 700]] "
             "सबसे पहले आपका ब्राउज़र डी एन एस से पूछता है, कि इस नाम का आई पी एड्रेस क्या है। [[slnc 500]] "
             "डी एन एस को इंटरनेट की फ़ोनबुक समझो। [[slnc 600]] फिर ब्राउज़र उस सर्वर को रिक्वेस्ट भेजता है, "
             "और सर्वर पेज वापस भेज देता है। [[slnc 500]] और ये सब होता है, सौ मिलीसेकंड से भी कम में! [[slnc 500]] "
             "ऐसी और चीज़ें जानने के लिए, फॉलो करो।", S / "voice.wav")
        d = util.duration(S / "voice.wav")
        util.ff("-f", "lavfi", "-i", f"gradients=s=1920x1080:c0=0x1d3557:c1=0x2a9d8f:speed=0.02:d={d}",
                "-loop", "1", "-i", S0 / "face.png", "-i", S / "voice.wav",
                "-filter_complex", "[1:v]scale=760:760,format=yuv420p[a];[0:v][a]overlay=x='600+20*sin(t)':y=200[v]",
                "-map", "[v]", "-map", "2:a", "-t", f"{d}", "-r", "30", "-c:v", "libx264", "-crf", "20",
                "-pix_fmt", "yuv420p", "-c:a", "aac", S / "talk.mp4")
    if not (S / "screen.mp4").exists():
        frames = _browser_frames()
        _say("पहले एड्रेस बार में गूगल डॉट कॉम टाइप करो, और एंटर दबाओ।", S / "screen_vo.wav")
        vo = util.duration(S / "screen_vo.wav")
        per = (vo + 0.6) * 0.6 / (len(frames) - 1)
        lst = S / "ui.txt"
        lst.write_text("".join(f"file '{p}'\nduration {per if i < len(frames) - 1 else (vo + 0.6) * 0.4:.3f}\n"
                               for i, p in enumerate(frames)) + f"file '{frames[-1]}'\n")
        util.ff("-f", "concat", "-safe", "0", "-i", lst, "-i", S / "screen_vo.wav", "-vf", "fps=30,format=yuv420p",
                "-af", "apad", "-t", f"{vo + 0.6:.2f}", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", S / "screen.mp4")


def _find(words, *keys, default=None, after=0.0):
    for w in words:
        t = w["word"].lower().strip(".,?!")
        if w["start"] >= after and any(t.startswith(k) for k in keys):
            return w["start"]
    return default


def run():
    t0 = time.time()
    from . import cut, mograph, render, storyboard, transcribe
    config.STORYBOARDS = S / "Storyboards"; config.EXPORTS = S / "Exports"
    render.config.STORYBOARDS = config.STORYBOARDS; storyboard.config.STORYBOARDS = config.STORYBOARDS
    make_samples_edu()
    print("1/6 transcribe + cut")
    vocab = "DNS, browser, server, request, IP address, Google.com, internet, phonebook"
    words = transcribe.transcribe(S / "talk.mp4", model="small", lang="hi", project="selftest_edu", vocab=vocab)
    cut.auto_cut(S / "talk.mp4", S / "talk_cut.mp4", words)
    cw = transcribe.transcribe(S / "talk_cut.mp4", model="small", lang="hi", project="selftest_edu", vocab=vocab)
    total = util.duration(S / "talk_cut.mp4")
    print(f"   {util.duration(S / 'talk.mp4'):.1f}s -> {total:.1f}s:", " ".join(w["word"] for w in cw))
    # scene boundaries from the words (fallback = fractions)
    b1 = (_find(cw, "sabse", "pehle", "pahle", default=total * 0.22) or total * 0.22) - 0.1
    b2 = (_find(cw, "phir", "fir", default=total * 0.55, after=b1 + 1) or total * 0.55) - 0.1
    b3 = (_find(cw, "aisi", "aise", "aasi", "follow", default=total * 0.88, after=b2 + 1) or total * 0.88) - 0.1
    t_dns = _find(cw, "dns", "di", default=b1 + 0.8, after=b1) or b1 + 0.8
    t_phone = _find(cw, "phon", "fon", default=b1 + 3, after=b1) or b1 + 3
    t_fast = _find(cw, "sau", "so", "100", "mili", default=b2 + 3, after=b2 + 1) or b2 + 3
    print(f"   scenes at 0 / {b1:.1f} / {b2:.1f} / {b3:.1f}; dns {t_dns:.1f}, phonebook {t_phone:.1f}, fast {t_fast:.1f}")

    print("2/6 graphics (Remotion + Manim)")
    kw = mograph.remotion("KeywordPop", {"word": "DNS", "sub": "internet ki phonebook", "dur": 2.0}, S / "kw.mov")
    s3 = b2 - b1
    cmp_ = mograph.remotion("SplitCompare", {"heading": "Same idea!", "top": {"title": "Phonebook", "points": ["Naam -> Number"], "color": "#4DA3FF", "mark": "none"},
                                             "bottom": {"title": "DNS", "points": ["google.com -> 142.250.1.1"], "color": "#FFE500", "mark": "none"},
                                             "times": [0.1, 0.7], "dur": 2.6}, S / "compare.mov")
    s4 = b3 - b2
    flow = mograph.flow(["Browser", "DNS: IP kya hai?", "Server", "Page wapas"], title="Website kaise khulti hai",
                        times=[0.2, 0.8, 1.4, 2.0], total=min(4.2, s4 - 0.3), out=S / "flow.mp4")
    (S / "latency.py").write_text(CUSTOM_SCENE)
    lat = mograph.manim_scene(S / "latency.py", "Latency", S / "latency.mov", overlay=True)
    chk = mograph.remotion("Checklist", {"title": "Recap", "items": ["DNS se IP", "Server ko request", "Page wapas"],
                                          "times": [0.3, 0.8, 1.3], "dur": max(2.2, total - b3 - 0.2)}, S / "check.mov")

    def local(a, b, sid):
        return [{**w, "start": w["start"] - a, "end": w["end"] - a, "scene": sid} for w in cw if a <= w["start"] < b]
    scr = S / "screen.mp4"; sd = util.duration(scr)
    plan = {
        "title": "Selftest — Website kaise khulti hai", "idea": "explainer test: every explainer graphic",
        "emphasis": ["dns", "server", "phonebook"],
        "spell": {"di aantes": "DNS", "d n s": "DNS", "dns": "DNS", "bravajar": "browser", "sarvar": "server",
                  "rikvist": "request", "intaranedh": "internet", "phonbut": "phonebook", "pech": "page",
                  "bhapas": "wapas", "kholo": "follow", "vep saip": "website", "taip": "type", "aasi": "aisi",
                  "chije": "cheezein", "seknt": "second"},
        "scenes": [
            {"id": 1, "src": str(S / "talk_cut.mp4"), "in": 0, "out": b1, "punch": [[0.1, 1.0, 0.12]],
             "board": {"what": "Hook question", "cut": "open on face", "text": "Website kaise khulti hai?", "effect": "punch-in", "sound": "-", "music": "-"}},
            {"id": 2, "src": str(scr), "in": 0, "out": sd, "fit": "blur",
             "zoom": [[0.2, sd * 0.55, 0.32, 0.08, 2.4], [sd * 0.62, sd * 0.36, 0.5, 0.5, 1.4]],
             "transition": {"type": "slide", "dur": 0.25},
             "board": {"what": "Screen recording", "cut": "slide", "text": "-", "effect": "zoom to address bar, then page", "sound": "voice", "music": "-"}},
            {"id": 3, "src": str(S / "talk_cut.mp4"), "in": b1, "out": b2, "transition": {"type": "fade", "dur": 0.2},
             "board": {"what": "DNS explained", "cut": "fade", "text": "keyword DNS", "effect": "phonebook vs DNS cutaway", "sound": "ding", "music": "-"}},
            {"id": 4, "src": str(S / "talk_cut.mp4"), "in": b2, "out": b3,
             "board": {"what": "Server + speed", "cut": "cut", "text": "source", "effect": "Manim flow + <100ms overlay", "sound": "pop", "music": "-"}},
            {"id": 5, "src": str(S / "talk_cut.mp4"), "in": b3, "out": total,
             "board": {"what": "Recap + CTA", "cut": "cut", "text": "checklist", "effect": "-", "sound": "-", "music": "-"}},
        ],
        "words": local(0, b1, 1) + local(b1, b2, 3) + local(b2, b3, 4) + local(b3, total + 1, 5),
        "overlays": [
            {"type": "progress", "color": "yellow", "chapters": [{"scene": 1, "at": 0, "label": "Sawaal"},
                                                                 {"scene": 3, "at": 0, "label": "DNS"},
                                                                 {"scene": 4, "at": 0, "label": "Server"}]},
            {"type": "title", "scene": 1, "text": "Website kaise khulti hai?", "start": 0.1, "end": b1 - 0.1, "anim": "slide", "style": "Punch", "color": "yellow"},
            {"type": "mograph", "scene": 3, "path": str(kw), "min_scale": 0.85, "start": max(0, t_dns - b1 - 0.1), "end": max(0, t_dns - b1 - 0.1) + 2.0},
            {"type": "broll", "scene": 3, "path": str(cmp_), "graphic": True, "start": max(2.2, t_phone - b1 - 0.2), "end": min(s3, max(2.2, t_phone - b1 - 0.2) + 2.6)},
            {"type": "broll", "scene": 4, "path": str(flow), "graphic": True, "start": 0.1, "end": min(4.3, s4 * 0.6)},
            {"type": "mograph", "scene": 4, "path": str(lat), "start": max(0, t_fast - b2 - 0.2), "end": min(s4, max(0, t_fast - b2 - 0.2) + 2.3)},
            {"type": "source", "scene": 4, "text": "Source: Cloudflare Learning Center", "start": max(0, t_fast - b2 - 0.2), "end": s4},
            {"type": "mograph", "scene": 5, "path": str(chk), "min_scale": 0.85, "start": 0.1, "end": total - b3},
        ],
        "sfx": [
            {"scene": 3, "path": str(config.SFX / "ding.wav"), "at": max(0, t_dns - b1 - 0.1), "name": "ding"},
            {"scene": 4, "path": str(config.SFX / "pop.wav"), "at": max(0, t_fast - b2 - 0.2), "name": "pop"},
        ],
        "grade": {"look": "bright", "vignette": False, "grain": False},
        "audio": {"clean": True, "preview_music": str(config.MUSIC / "Inspired.mp3"), "preview_music_start": 0},
        "post": {"caption": "Website kaise khulti hai? #tech #explained", "cover_text": "WEBSITE\nKAISE KHULTI?", "cover_time": 0.4},
    }
    # screen-recording cutaway with zoom while the voice keeps going (between the flowchart and the 100 ms card)
    ca, cb = min(4.3, s4 * 0.6) + 0.05, t_fast - b2 - 0.25
    if cb - ca > 0.6:
        plan["overlays"].append({"type": "broll", "scene": 4, "path": str(scr), "src_in": sd - (cb - ca) - 0.05, "fit": "blur",
                                 "zoom": [[0, cb - ca, 0.5, 0.45, 1.6]], "start": ca, "end": cb})
    sb = config.STORYBOARDS / "selftest_edu"; sb.mkdir(parents=True, exist_ok=True)
    (sb / "edit.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
    print("3/6 storyboard page")
    print("   ", storyboard.build("selftest_edu"))
    (sb / "approvals.json").write_text(json.dumps({"scenes": {str(i): {"status": "approved"} for i in range(1, 6)}}))
    print("4/6 preview render")
    t = time.time(); pv = render.render_project("selftest_edu", preview=True)
    print(f"   {time.time() - t:.0f}s", pv["qc"]["issues"] or "QC clean")
    print("5/6 final render")
    t = time.time(); fin = render.render_project("selftest_edu", preview=False); print(f"   {time.time() - t:.0f}s")
    print("6/6 QC")
    print(json.dumps(fin["qc"]["ok"] + fin["qc"]["issues"], indent=1))
    print(f"done in {time.time() - t0:.0f}s ->", fin["main"])
    return fin
