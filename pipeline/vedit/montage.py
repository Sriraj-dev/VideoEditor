"""Beat-synced montage: cut clips on the music's beats, with speed ramps on strong beats."""
import librosa
import numpy as np

from . import util


def beats(music, start=0.0, dur=None):
    y, sr = librosa.load(str(music), sr=22050, mono=True, offset=start, duration=dur)
    tempo, frames = librosa.beat.beat_track(y=y, sr=sr, units="frames")
    times = librosa.frames_to_time(frames, sr=sr)
    onset = librosa.onset.onset_strength(y=y, sr=sr)
    strength = onset[np.clip(frames, 0, len(onset) - 1)] if len(frames) else np.array([])
    tempo = float(np.atleast_1d(tempo)[0])
    return tempo, times.tolist(), (strength / (strength.max() or 1)).tolist()


def build(clips, music, total=15.0, beats_per_cut=2, music_start=0.0, ramp_every=4, transition_every=4):
    """Return (segments, info). Each clip is used in order (looping) for one cut;
    every `ramp_every`-th cut gets a speed ramp (fast -> slow-mo on the beat -> fast)."""
    tempo, bt, st = beats(music, music_start, total + 2)
    bt = [t for t in bt if t <= total]
    cut_pts = bt[::beats_per_cut]
    if not cut_pts or cut_pts[0] > 0.05:
        cut_pts = [0.0] + cut_pts
    if cut_pts[-1] < total - 0.3:
        cut_pts.append(total)
    segs, cursor = [], {}
    for i in range(len(cut_pts) - 1):
        out_len = cut_pts[i + 1] - cut_pts[i]
        c = clips[i % len(clips)]
        dur = util.duration(c)
        pos = cursor.get(c, 0.0)
        seg = {"src": str(c), "audio": "mute"}
        if ramp_every and i % ramp_every == ramp_every - 1:
            # speed ramp: 2x, 0.4x (on the hit), 2x  -> uses more source than output time
            parts = [(out_len * 0.3, 2.0), (out_len * 0.4, 0.4), (out_len * 0.3, 2.0)]
            need = sum(o * s for o, s in parts)
            if pos + need > dur:
                pos = max(0, dur - need)
            ramp, t = [], pos
            for o, sp in parts:
                ramp.append([round(t, 3), round(t + o * sp, 3), sp])
                t += o * sp
            seg.update({"in": ramp[0][0], "out": ramp[-1][1], "ramp": ramp,
                        "punch": [[out_len * 0.3, out_len * 0.4, 0.12]]})
            cursor[c] = t
        else:
            if pos + out_len > dur:
                pos = 0.0
            seg.update({"in": round(pos, 3), "out": round(pos + out_len, 3)})
            cursor[c] = pos + out_len
        if transition_every and i and i % transition_every == 0:
            seg["transition"] = {"type": "flash", "dur": 0.12}
        segs.append(seg)
    return segs, {"tempo": tempo, "cuts": cut_pts}
