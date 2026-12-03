"""Look at footage properly: frames every N seconds + labelled contact sheets."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import config, util


def extract(video, out_dir, every=1.0, width=360):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("f_*.jpg"):
        old.unlink()
    util.ff("-i", video, "-vf", f"fps=1/{every},scale={width}:-2", "-q:v", "3", out_dir / "f_%04d.jpg")
    frames = sorted(out_dir.glob("f_*.jpg"))
    return [(i * every, f) for i, f in enumerate(frames)]


def _font(size):
    f = config.FONTS / "Poppins-ExtraBold.ttf"
    return ImageFont.truetype(str(f), size) if f.exists() else ImageFont.load_default()


def contact_sheet(frames, out, cols=6, label=""):
    if not frames:
        return None
    w, h = Image.open(frames[0][1]).size
    rows = (len(frames) + cols - 1) // cols
    top = 50 if label else 0
    sheet = Image.new("RGB", (cols * w, rows * (h + 28) + top), (18, 18, 18))
    d = ImageDraw.Draw(sheet)
    if label:
        d.text((10, 10), label, fill=(255, 220, 0), font=_font(26))
    for k, (t, f) in enumerate(frames):
        x, y = (k % cols) * w, top + (k // cols) * (h + 28)
        sheet.paste(Image.open(f), (x, y))
        d.text((x + 6, y + h + 2), f"{t:5.1f}s", fill=(230, 230, 230), font=_font(18))
    sheet.save(out, quality=85)
    return out


def review(video, project="misc", every=1.0):
    """Frames every `every` s for a clip + a contact sheet; returns sheet path and frame list."""
    name = Path(video).stem
    d = config.SCRATCH / project / "frames" / name
    frames = extract(video, d, every)
    sheet = contact_sheet(frames, d / "sheet.jpg", label=f"{name}  ({len(frames)} frames, every {every}s)")
    return sheet, frames
