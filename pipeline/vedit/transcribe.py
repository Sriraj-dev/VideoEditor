"""Hindi/Hinglish transcription with whisper.cpp -> word-level JSON in Roman script.

Runs the model on short chunks (default 20 s, cut at pauses) so long clips stay accurate,
then joins words with absolute timestamps.
"""
import json
import re
import subprocess
from pathlib import Path

from . import config, util
from .translit import to_roman, has_devanagari

# English-first Hinglish (the creator's explainers): whisper in "en" keeps English exact and writes Hindi in Roman.
ENGLISH_FIRST_PROMPT = ("So today we will understand how this works. Matlab basically, yeh kaise kaam karta hai, "
                        "samjhe? Let's get started.")
# Hindi-first Hinglish (funny reels)
HINGLISH_PROMPT = ("Haan bhai, aaj hum baat karenge. Kya scene hai, chalo shuru karte hain. "
                   "Matlab ekdum mast tha, sach mein yaar.")

FILLERS = {"um", "umm", "ummm", "uh", "uhh", "uhm", "hmm", "hmmm", "mm", "aaa", "aah",
           "ah", "er", "erm", "eh", "huh"}
FILLER_RE = re.compile(r"^(a{3,}h*|ah+|u+h+m*|u+m+|h+m+|m{2,}|e+r+m?|aal)$")   # not "aa" (= come)
SOFT_FILLERS = {"matlab", "basically", "like", "actually", "toh", "na"}   # only cut with --aggressive


def extract_wav(src, project="misc"):
    wav = util.tmp(".wav", project)
    util.ff("-i", src, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav)
    return wav


def adaptive_threshold(src):
    """Estimate background vs speech level from 50 ms RMS frames; threshold sits just above the floor."""
    import numpy as np
    import subprocess
    pcm = subprocess.run([util.FFMPEG, "-hide_banner", "-loglevel", "error", "-i", str(src), "-vn", "-ac", "1",
                          "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
    n = 800
    if len(x) < n * 10:
        return -35.0
    fr = x[: len(x) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.abs(fr).max(1) + 1e-9)          # silencedetect works on peaks, so do we
    floor, speech = np.percentile(db, 10), np.percentile(db, 90)
    thr = floor + max(4.0, (speech - floor) * 0.3)
    return float(np.clip(thr, -55, -20))


def silences(src, noise_db=None, min_dur=0.35):
    """Return list of (start, end) silent ranges using ffmpeg silencedetect.
    noise_db=None picks the threshold from the clip's own noise floor (works with wind/traffic)."""
    if noise_db is None:
        noise_db = adaptive_threshold(src)
    r = util.run([util.FFMPEG, "-hide_banner", "-i", src, "-af",
                  f"silencedetect=noise={noise_db}dB:d={min_dur}", "-f", "null", "-"], check=False)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    total = util.duration(src)
    if len(ends) < len(starts):
        ends.append(total)
    return list(zip(starts, ends))


def chunk_points(total, sil, target=20.0, max_len=28.0):
    """Pick cut points near every `target` s, snapped to the middle of a pause."""
    mids = [(a + b) / 2 for a, b in sil]
    pts, cur = [0.0], 0.0
    while total - cur > max_len:
        cands = [m for m in mids if cur + target * 0.6 < m < cur + max_len]
        nxt = min(cands, key=lambda m: abs(m - (cur + target))) if cands else cur + target
        pts.append(nxt)
        cur = nxt
    pts.append(total)
    return list(zip(pts[:-1], pts[1:]))


def _whisper(wav, start, end, model, lang, threads=8, vocab=""):
    base = HINGLISH_PROMPT if lang == "hi" else ENGLISH_FIRST_PROMPT
    out = util.tmp("", "whisper")
    cmd = [config.WHISPER_BIN, "-m", config.WHISPER_MODELS / f"ggml-{model}.bin", "-f", wav,
           "-l", lang, "-ml", "1", "-sow", "-oj", "-of", out, "-t", threads, "-np",
           "-ot", int(start * 1000), "-d", int((end - start) * 1000),
           "--prompt", base + (f" Words: {vocab}." if vocab else "")]
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2000:])
    data = json.loads(Path(str(out) + ".json").read_text(encoding="utf-8", errors="replace"))
    words = []
    for seg in data.get("transcription", []):
        t = seg["text"].strip()
        if not t or t.startswith("[") or t.startswith("("):
            continue
        words.append({"start": seg["offsets"]["from"] / 1000, "end": seg["offsets"]["to"] / 1000, "word": t})
    return words


def transcribe(src, model="small", lang="en", chunk=20.0, project="misc", roman=True, vocab=""):
    """Return list of words: {start, end, word, filler}. Times in seconds.
    lang: "en" = English-first Hinglish (explainers, default; tested 2026-11-27 on mixed speech),
          "hi" = Hindi-first Hinglish (funny reels).
    vocab: topic words to help whisper spell them (e.g. "DNS, server, browser, protein")."""
    wav = extract_wav(src, project)
    total = util.duration(wav)
    sil = silences(wav)
    words = []
    for a, b in chunk_points(total, sil, target=chunk):
        for w in _whisper(wav, a, b, model, lang, vocab=vocab):
            if w["start"] < a - 0.05 or w["start"] >= b:   # keep words inside this chunk only
                continue
            words.append(w)
    # Clean + romanise
    out = []
    for w in words:
        txt = w["word"]
        if roman and has_devanagari(txt):
            txt = to_roman(txt)
        txt = re.sub(r"[^\x00-\x7F\u00C0-\u024F]", "", txt)      # Roman script only
        txt = re.sub(r"\s+", " ", txt).strip()
        if not txt:
            continue
        key = re.sub(r"[^a-z]", "", txt.lower())
        out.append({**w, "word": txt, "filler": key in FILLERS or bool(FILLER_RE.match(key)),
                    "soft_filler": key in SOFT_FILLERS})
    # Merge sub-word pieces whisper sometimes emits (no leading space, very short gap)
    return out


def save(words, path):
    Path(path).write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def apply_spell(words, fixes):
    """Fix how words are spelled in captions. fixes = {"di aantes": "DNS", "bravajar": "browser"}.
    Multi-word keys merge those words into one caption word (timing kept)."""
    if not fixes:
        return words
    norm = lambda t: re.sub(r"[^a-z0-9.]", "", t.lower())
    rules = sorted(((k.lower().split(), v) for k, v in fixes.items()), key=lambda r: -len(r[0]))
    out, i = [], 0
    while i < len(words):
        for keys, val in rules:
            seg = words[i:i + len(keys)]
            if len(seg) == len(keys) and all(norm(w["word"]) == norm(k) for w, k in zip(seg, keys)):
                tail = re.search(r"[,.?!]+$", seg[-1]["word"])
                out.append({**seg[0], "word": val + (tail.group(0) if tail else ""), "end": seg[-1]["end"]})
                i += len(keys)
                break
        else:
            out.append(words[i]); i += 1
    return out
