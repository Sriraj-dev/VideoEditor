"""Small helpers: run ffmpeg, probe media, temp paths."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import config

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"


def run(cmd, quiet=True, check=True):
    cmd = [str(c) for c in cmd]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"Command failed ({r.returncode}): {' '.join(cmd[:6])}...\n{r.stderr[-3000:]}")
    if not quiet:
        print(r.stdout)
    return r


def ff(*args, check=True):
    """Run ffmpeg with sane defaults."""
    return run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *args], check=check)


def probe(path):
    r = run([FFPROBE, "-v", "error", "-show_format", "-show_streams", "-of", "json", path])
    return json.loads(r.stdout)


def duration(path):
    return float(probe(path)["format"]["duration"])


def video_info(path):
    d = probe(path)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    info = {"duration": float(d["format"]["duration"]), "has_audio": a is not None}
    if v:
        num, den = v.get("avg_frame_rate", "0/1").split("/")
        rot = 0
        for sd in v.get("side_data_list", []) or []:
            rot = int(sd.get("rotation", 0) or 0)
        w, h = int(v["width"]), int(v["height"])
        if abs(rot) in (90, 270):
            w, h = h, w
        info.update(width=w, height=h, fps=float(num) / float(den or 1) if float(den or 1) else 0)
    return info


def tmp(suffix="", project="misc"):
    d = config.SCRATCH / project
    d.mkdir(parents=True, exist_ok=True)
    f = tempfile.NamedTemporaryFile(dir=d, suffix=suffix, delete=False)
    f.close()
    return Path(f.name)


def tmpdir(name, project="misc"):
    d = config.SCRATCH / project / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return d


def guard_raw(out_path):
    """Never write into Raw Footage."""
    out = Path(out_path).resolve()
    if config.RAW.resolve() in out.parents:
        raise PermissionError(f"Refusing to write into Raw Footage: {out}")
    return out


def enc_args(preview=False):
    """Video encode settings. Preview = fast hardware encode, half size."""
    if preview:
        return ["-c:v", "h264_videotoolbox", "-b:v", "4M", "-pix_fmt", "yuv420p"]
    return ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart"]


def fit_916(preview=False):
    """Scale + crop to fill 9:16 at house size."""
    s = config.PREVIEW_SCALE if preview else 1
    w, h = int(config.W * s) // 2 * 2, int(config.H * s) // 2 * 2
    return f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps={config.FPS}"


def ass_time(t):
    t = max(0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def esc_filter_path(p):
    """Escape a path for use inside an ffmpeg filter argument."""
    return str(p).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace(" ", "\\ ").replace(",", "\\,")


def frame_sheet(video, times=None, n=6, bg="#2a6f3a", out=None):
    """One PNG with frames at `times` (or n evenly spaced), each labelled with its time. Transparent clips are
    shown over `bg` so you can see what is see-through. Used to LOOK at a clip before handing it over."""
    info = video_info(video)
    d = info["duration"]
    times = times or [d * (k + 0.5) / n for k in range(n)]
    out = Path(out or tmp("_sheet.png"))
    w = 300
    h = int(round(w * info["height"] / info["width"] / 2) * 2)
    tiles = []
    for k, t in enumerate(times):
        p = tmp(f"_t{k}.png")
        ff("-f", "lavfi", "-i", f"color=c={bg}:s={info['width']}x{info['height']}", "-ss", f"{min(t, d - 0.05):.3f}", "-i", video,
           "-filter_complex", f"[1]setpts=PTS-STARTPTS[v];[0][v]overlay=shortest=1,scale={w}:{h},drawtext=text='{t:.2f}s':x=8:y=8:fontsize=22:"
           f"fontcolor=white:box=1:boxcolor=black@0.6", "-frames:v", "1", p)
        tiles.append(p)
    args = []
    for p in tiles:
        args += ["-i", p]
    cols = min(len(tiles), 6)
    rows = -(-len(tiles) // cols)
    layout = "|".join(f"{(i % cols) * w}_{(i // cols) * h}" for i in range(len(tiles)))
    if len(tiles) == 1:
        ff(*args, out)
    else:
        ff(*args, "-filter_complex", f"xstack=inputs={len(tiles)}:layout={layout}:fill=black", out)
    for p in tiles:
        Path(p).unlink(missing_ok=True)
    return out
