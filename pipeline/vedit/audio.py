"""Audio: gentle voice cleanup, wind/engine muting, SFX placement, music with ducking, -14 LUFS export."""
import json
import re
from pathlib import Path

from . import config, util

# Gentle on purpose: light denoise, rumble cut, soft compression, a touch of presence. No RNN (sounds robotic).
VOICE_CHAIN = ("highpass=f=85,lowpass=f=15000,afftdn=nr=8:nf=-42:tn=1,"
               "equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1.0:g=2,"
               "deesser=i=0.3,acompressor=threshold=-21dB:ratio=2.5:attack=12:release=180:makeup=2")


def speech_regions(words, gap=0.6, pad=0.15):
    regs = []
    for w in words:
        a, b = w["start"] - pad, w["end"] + pad
        if regs and a - regs[-1][1] < gap:
            regs[-1][1] = max(regs[-1][1], b)
        else:
            regs.append([max(0, a), b])
    return regs


def gate_expr(regions, floor=0.0):
    """volume expression: 1 inside speech, `floor` elsewhere (kills wind/engine between lines)."""
    if not regions:
        return "1"
    on = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in regions)
    return f"if({on},1,{floor})"


def measure_loudness(path):
    r = util.run([util.FFMPEG, "-hide_banner", "-i", path, "-af",
                  f"loudnorm=I={config.TARGET_LUFS}:TP={config.TRUE_PEAK}:LRA=11:print_format=json",
                  "-f", "null", "-"], check=False)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    return json.loads(m.group(0)) if m else None


def integrated_lufs(path):
    r = util.run([util.FFMPEG, "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true",
                  "-f", "null", "-"], check=False)
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(i[-1]) if i else None, float(tp[-1]) if tp else None)


def loudnorm_filter(path_or_stats):
    st = measure_loudness(path_or_stats) if isinstance(path_or_stats, (str, Path)) else path_or_stats
    return (f"loudnorm=I={config.TARGET_LUFS}:TP={config.TRUE_PEAK}:LRA=11:"
            f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:measured_LRA={st['input_lra']}:"
            f"measured_thresh={st['input_thresh']}:offset={st['target_offset']}:linear=true")


def peak_db(path):
    r = util.run([util.FFMPEG, "-hide_banner", "-i", path, "-af", "volumedetect", "-f", "null", "-"], check=False)
    m = re.search(r"max_volume: (-?[\d.]+) dB", r.stderr)
    return float(m.group(1)) if m else 0.0


def mix(video, out, sfx=(), music=None, music_start=0.0, music_db=None, words=None, mute_noise=False,
        clean=True, preview=False, project="misc"):
    """Build the final audio and mux onto video. Two-pass loudnorm to -14 LUFS.

    sfx: [{"path": ..., "at": seconds, "gain_db": optional, "name": "whoosh"}]
    """
    whooshes = [s for s in sfx if "whoosh" in (s.get("name", "") + str(s["path"])).lower()]
    if len(whooshes) > config.MAX_WHOOSH:
        raise ValueError(f"{len(whooshes)} whooshes; style rule allows max {config.MAX_WHOOSH}")
    total = util.duration(video)
    info = util.video_info(video)
    inputs = ["-i", video]
    fc = []
    voice_peak = -6.0
    if info["has_audio"]:
        chain = VOICE_CHAIN if clean else "anull"
        if mute_noise and words:
            chain += f",volume='{gate_expr(speech_regions(words))}':eval=frame"
        split = ",asplit=2[voice][vkey]" if music else "[voice]"
        fc.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,{chain}{split}")
        voice_peak = peak_db(video)
    else:
        fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{total}[voice]")
        if music:
            fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{total}[vkey]")
    mixes = ["[voice]"]
    idx = 1
    for k, s in enumerate(sfx):
        p = Path(s["path"]); p = p if p.is_absolute() else config.ROOT / p
        inputs += ["-i", p]
        # keep every SFX under the voice
        g = s.get("gain_db")
        if g is None:
            g = min(0, (voice_peak - config.SFX_BELOW_VOICE_DB) - peak_db(p))
        d = int(s["at"] * 1000)
        fc.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g:.1f}dB,adelay={d}|{d}[s{k}]")
        mixes.append(f"[s{k}]")
        idx += 1
    if music:
        if music_db is None:
            # music sits a fixed gap UNDER the voice (webcam voices can be very quiet, so a fixed gain is not safe)
            voice_lufs = (integrated_lufs(video)[0] or -23.0) if info["has_audio"] else -23.0
            music_db = round((voice_lufs - config.MUSIC_BELOW_VOICE_LU) - (integrated_lufs(music)[0] or -14.0), 1)
        inputs += ["-stream_loop", "-1", "-ss", f"{music_start:.2f}", "-i", music]
        fc.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{total:.3f},"
                  f"volume={music_db}dB,afade=t=in:d=0.4,afade=t=out:st={max(0, total - 1.2):.2f}:d=1.2[mus]")
        # duck music under voice
        fc.append("[mus][vkey]sidechaincompress=threshold=0.025:ratio=8:attack=25:release=350:makeup=1[duck]")
        mixes.append("[duck]")
        idx += 1
    fc.append(f"{''.join(mixes)}amix=inputs={len(mixes)}:normalize=0:duration=first,"
              f"alimiter=limit=0.95:level=false[mixed]")
    pre = util.tmp(".wav", project)
    util.ff(*inputs, "-filter_complex", ";".join(fc), "-map", "[mixed]", "-t", f"{total:.3f}",
            "-c:a", "pcm_s24le", "-ar", "48000", pre)
    # pass 2: loudness to -14 LUFS
    util.ff("-i", video, "-i", pre, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-af", loudnorm_filter(pre) + ",aresample=48000", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
            "-movflags", "+faststart", util.guard_raw(out))
    return out
