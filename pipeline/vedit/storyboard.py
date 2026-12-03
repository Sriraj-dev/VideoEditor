"""Storyboard page: one card per scene (picture + cut/text/effect/sound/music) with
Approve / Reject / Notes, plus Approve All. Answers are saved to approvals.json by a tiny local server.

    vedit storyboard build <project>     -> Storyboards/<project>/index.html
    vedit storyboard serve <project>     -> http://localhost:8765 (saves answers)
"""
import html
import json
import shutil
import socketserver
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image

from . import config, util

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__ storyboard</title>
<style>
:root{--bg:#0f0f12;--card:#1a1a20;--ink:#f2f2f2;--mute:#9a9aa6;--ok:#22c55e;--no:#ef4444;--acc:#facc15;--line:#2a2a33}
@media (prefers-color-scheme: light){:root:not([data-theme=dark]){--bg:#f6f6f8;--card:#fff;--ink:#16161a;--mute:#5b5b66;--line:#e3e3e8}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 -apple-system,system-ui,sans-serif}
header{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:14px 16px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
h1{font-size:19px;margin:0;flex:1;min-width:200px}.meta{color:var(--mute);font-size:13px}
button{font:inherit;border:1px solid var(--line);background:var(--card);color:var(--ink);padding:8px 14px;border-radius:9px;cursor:pointer}
button.ok{border-color:var(--ok)}button.no{border-color:var(--no)}button.big{background:var(--acc);color:#111;border:0;font-weight:700}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px;padding:16px;max-width:1400px;margin:auto}
.card{background:var(--card);border:2px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}
.card.approved{border-color:var(--ok)}.card.rejected{border-color:var(--no);opacity:.75}
.thumbs{display:flex;gap:2px;background:#000}.thumbs img{flex:1;min-width:0;aspect-ratio:9/16;object-fit:cover}
.body{padding:12px 14px;display:flex;flex-direction:column;gap:6px;flex:1}
.top{display:flex;justify-content:space-between;align-items:baseline}.sid{font-weight:800;font-size:17px}.time{color:var(--mute);font-size:13px}
.what{font-weight:600}dl{margin:0;display:grid;grid-template-columns:70px 1fr;gap:3px 8px;font-size:13.5px}dt{color:var(--mute)}dd{margin:0}
textarea{width:100%;min-height:54px;background:transparent;color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:6px;font:inherit;font-size:13.5px}
.row{display:flex;gap:8px}.row button{flex:1}.status{font-size:12.5px;color:var(--mute)}
.toast{position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:#111;color:#fff;padding:10px 16px;border-radius:10px;display:none}
.song{margin:0 16px;padding:12px 14px;border:1px dashed var(--line);border-radius:12px;max-width:1368px}
@media (min-width:1400px){.song{margin:0 auto}}
</style></head><body>
<header><h1>__TITLE__ <span class="meta">· __SUMMARY__</span></h1>
<span class="meta" id="count"></span>
<button class="big" onclick="approveAll()">Approve All</button><button onclick="save(true)">Save answers</button></header>
<div class="song">__SONG__</div>
<div class="grid" id="grid">__CARDS__</div>
<div class="toast" id="toast"></div>
<script>
const KEY="sb-__PROJECT__";
let state={scenes:{}};
try{state=JSON.parse(localStorage.getItem(KEY))||state}catch(e){}
fetch("approvals.json?"+Date.now()).then(r=>r.ok?r.json():null).then(j=>{if(j&&j.scenes){state=j;paint()}}).catch(()=>{});
function sc(id){return state.scenes[id]||(state.scenes[id]={status:"pending",notes:""})}
function setS(id,s){sc(id).status=s;paint();save()}
function note(id,v){sc(id).notes=v;save()}
function approveAll(){document.querySelectorAll(".card").forEach(c=>{const s=sc(c.dataset.id);if(s.status!=="rejected")s.status="approved"});paint();save(true)}
function paint(){let a=0,r=0,n=0;document.querySelectorAll(".card").forEach(c=>{const s=sc(c.dataset.id);c.className="card "+s.status;
 c.querySelector(".status").textContent=s.status==="approved"?"✅ Approved":s.status==="rejected"?"❌ Rejected":"⏳ Waiting";
 const t=c.querySelector("textarea");if(document.activeElement!==t)t.value=s.notes||"";
 s.status==="approved"?a++:s.status==="rejected"?r++:n++});document.getElementById("count").textContent=`${a} approved · ${r} rejected · ${n} waiting`}
let tm;function save(loud){state.saved_at=new Date().toISOString();try{localStorage.setItem(KEY,JSON.stringify(state))}catch(e){}
 clearTimeout(tm);tm=setTimeout(()=>{fetch("/save",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(state)})
 .then(r=>{if(!r.ok)throw 0;if(loud)toast("Saved ✓ Tell Claude it's done.")})
 .catch(()=>{if(loud){const b=new Blob([JSON.stringify(state,null,1)],{type:"application/json"});const a=document.createElement("a");
 a.href=URL.createObjectURL(b);a.download="approvals.json";a.click();toast("Server not running: downloaded approvals.json")}})},loud?0:400)}
function toast(m){const t=document.getElementById("toast");t.textContent=m;t.style.display="block";setTimeout(()=>t.style.display="none",2600)}
paint();
</script></body></html>"""

CARD = """<div class="card" data-id="{id}"><div class="thumbs">{imgs}</div><div class="body">
<div class="top"><span class="sid">Scene {id}</span><span class="time">{time}</span></div>
<div class="what">{what}</div>
<dl><dt>Cut</dt><dd>{cut}</dd><dt>Text</dt><dd>{text}</dd><dt>Effect</dt><dd>{effect}</dd><dt>Sound</dt><dd>{sound}</dd><dt>Music</dt><dd>{music}</dd></dl>
<div class="status"></div>
<div class="row"><button class="ok" onclick="setS('{id}','approved')">Approve</button><button class="no" onclick="setS('{id}','rejected')">Reject</button></div>
<textarea placeholder="Notes for this scene..." oninput="note('{id}',this.value)"></textarea></div></div>"""


def scene_thumbs(scene, project, n=3):
    """Grab n frames across the scene's range, cropped to 9:16 exactly like the render (face-aware)."""
    from .faces import subject_center_x
    src = Path(scene["src"]); src = src if src.is_absolute() else config.ROOT / src
    info = util.video_info(src)
    a = float(scene.get("in", 0)); b = float(scene.get("out", info["duration"]))
    img_dir = config.STORYBOARDS / project / "img"; img_dir.mkdir(parents=True, exist_ok=True)
    W, H = 360, 640
    if scene.get("fit") == "blur":
        fh = min(H, int(round(W * info["height"] / info["width"] / 2) * 2))
        vf = (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=12:2,"
              f"eq=brightness=-0.18[bg];[b]scale={W}:{fh}[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    elif info["width"] / info["height"] > W / H + 0.01:
        fx = scene.get("focus_x")
        if fx is None:
            fx = subject_center_x(src)
        sw = int(round(info["width"] * H / info["height"] / 2) * 2)
        x = int(min(max(fx * sw - W / 2, 0), sw - W))
        vf = f"scale={sw}:{H},crop={W}:{H}:{x}:0"
    else:
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    paths = []
    for k in range(n):
        t = a + (b - a) * (k + 0.5) / n
        p = img_dir / f"s{scene['id']}_{k}.jpg"
        util.ff("-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf", vf, "-q:v", "4", p)
        paths.append(p)
    return paths


def build(project):
    sb = config.STORYBOARDS / project
    plan = json.loads((sb / "edit.json").read_text(encoding="utf-8"))
    cards, t = [], 0.0
    for s in plan["scenes"]:
        thumbs = s.get("thumbs") or [str(p) for p in scene_thumbs(s, project)]
        dur = sum((b - a) / sp for a, b, sp in (s.get("ramp") or [[s.get("in", 0), s["out"], s.get("speed", 1)]]))
        dur += float((s.get("freeze") or {}).get("dur", 0))
        sbd = s.get("board", {})
        e = lambda k: html.escape(str(sbd.get(k, "—")))
        imgs = "".join(f'<img src="{html.escape(Path(p).relative_to(sb).as_posix())}?v={int(Path(p).stat().st_mtime)}" alt="">'
                       for p in thumbs)
        cards.append(CARD.format(id=s["id"], imgs=imgs, time=f"{t:.1f}s – {t + dur:.1f}s",
                                 what=e("what"), cut=e("cut"), text=e("text"), effect=e("effect"),
                                 sound=e("sound"), music=e("music")))
        t += dur
    song = plan.get("audio", {}).get("instagram_song")
    song_html = ("🎵 <b>Song to add in Instagram:</b> " + html.escape(f"{song['title']} — {song['artist']}") +
                 f" · start at <b>{html.escape(song.get('start', '0:00'))}</b> · {html.escape(song.get('why', ''))}"
                 if song else "🎵 Song: to be picked")
    page = (PAGE.replace("__TITLE__", html.escape(plan.get("title", project)))
            .replace("__SUMMARY__", html.escape(f"{len(plan['scenes'])} scenes · ~{t:.0f}s · {plan.get('idea', '')}"))
            .replace("__PROJECT__", project).replace("__SONG__", song_html).replace("__CARDS__", "\n".join(cards)))
    out = sb / "index.html"
    out.write_text(page, encoding="utf-8")
    return out


def serve(project, port=8765):
    sb = config.STORYBOARDS / project

    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=str(sb), **k)

        def do_POST(self):
            if self.path != "/save":
                self.send_error(404); return
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n) or b"{}")
            (sb / "approvals.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")

        def log_message(self, *a):
            pass

    class Server(ThreadingHTTPServer):
        def server_bind(self):          # skip the slow reverse-DNS lookup that hangs on macOS
            socketserver.TCPServer.server_bind(self)
            self.server_name, self.server_port = "127.0.0.1", self.server_address[1]

    srv = Server(("127.0.0.1", port), H)
    print(f"Storyboard: http://127.0.0.1:{port}/  (answers save to {sb / 'approvals.json'})", flush=True)
    srv.serve_forever()
