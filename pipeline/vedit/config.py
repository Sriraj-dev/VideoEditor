"""Project paths and house style. Change style here, every tool follows it."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # VideoEditor/
ENGINES = ROOT / "engines"
RAW = ROOT / "Raw Footage"                           # never edited, read-only input
STORYBOARDS = ROOT / "Storyboards"
EXPORTS = ROOT / "Exports"
BRAND = ROOT / "Brand Kit"
FONTS = BRAND / "fonts"
MUSIC = BRAND / "music"
SFX = BRAND / "sfx"
MEMES = BRAND / "memes"
LUTS = BRAND / "luts"

# Temp files live OUTSIDE the project.
SCRATCH = Path(os.environ.get("VEDIT_SCRATCH", Path.home() / ".cache" / "vedit-scratch"))
SCRATCH.mkdir(parents=True, exist_ok=True)

WHISPER_BIN = ENGINES / "bin" / "whisper-cli"
WHISPER_MODELS = ENGINES / "models"

# ---- House style -------------------------------------------------------
W, H, FPS = 1080, 1920, 30
MAX_REEL_SEC = 60
TARGET_REEL_SEC = (30, 45)
TARGET_LUFS = -14.0
TRUE_PEAK = -1.0

# Instagram safe area for 1080x1920 (keep text inside this box).
# Top ~250px: username/progress; bottom ~420px: caption, audio, buttons; right ~140px: like/comment rail.
SAFE = dict(left=70, right=W - 150, top=260, bottom=H - 440)

PREVIEW_SCALE = 0.5            # quick previews are 540x960
MAX_WHOOSH = 2
MUSIC_BELOW_VOICE_LU = 22     # background music this many LU under the voice (before ducking)
SFX_BELOW_VOICE_DB = 6         # SFX peaks at least this much under voice

# Font roles -> family names (files in Brand Kit/fonts). Mixed styles, not one plain font.
FONT_ROLES = {
    "punch": "Anton",              # big hook words
    "bold": "Poppins ExtraBold",   # caption body
    "marker": "Permanent Marker",  # handwritten emphasis
    "comic": "Bangers",            # jokes / memes
    "clean": "Montserrat Black",   # labels, stamps
    "script": "Caveat",            # soft asides
}
