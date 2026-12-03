"""Find faces over time so text never sits on someone's face, and so reframing keeps the subject centred."""
import cv2
import numpy as np

from . import config

MODEL = config.ENGINES / "models" / "face_detection_yunet_2023mar.onnx"
_DET = None


def _detector(w, h):
    global _DET
    if _DET is None:
        _DET = cv2.FaceDetectorYN.create(str(MODEL), "", (w, h), 0.7, 0.3, 50)
    _DET.setInputSize((w, h))
    return _DET


def detect(frame):
    """Faces as (x, y, w, h) in the frame's pixels (YuNet DNN detector)."""
    h, w = frame.shape[:2]
    scale = min(1.0, 640 / max(h, w))
    small = cv2.resize(frame, (int(w * scale), int(h * scale))) if scale < 1 else frame
    sh, sw = small.shape[:2]
    _, faces = _detector(sw, sh).detect(small)
    if faces is None:
        return []
    return [(int(f[0] / scale), int(f[1] / scale), int(f[2] / scale), int(f[3] / scale)) for f in faces]


def track(video, every=0.5):
    """Return [(t, [(x,y,w,h), ...]), ...] in the video's own pixel space."""
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    step = max(1, int(round(fps * every)))
    out = []
    for i in range(0, n, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, fr = cap.read()
        if not ok:
            break
        out.append((i / fps, detect(fr)))
    cap.release()
    return out


def faces_between(track_data, a, b, pad=0.25):
    boxes = []
    for t, bs in track_data:
        if a - pad <= t <= b + pad:
            boxes += bs
    return boxes


def overlaps(box, rect, margin=30):
    x, y, w, h = box
    l, t, r, btm = rect
    return not (x + w + margin < l or x - margin > r or y + h + margin < t or y - margin > btm)


def subject_center_x(video, samples=12):
    """Median face centre x (0..1) for smart 9:16 crop. Falls back to centre."""
    cap = cv2.VideoCapture(str(video))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w = cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1
    xs = []
    for i in np.linspace(0, max(0, n - 1), samples).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, fr = cap.read()
        if ok:
            for x, y, bw, bh in detect(fr):
                xs.append((x + bw / 2) / w)
    cap.release()
    return float(np.median(xs)) if xs else 0.5


def subject_center_y(video, a=0.0, b=None, samples=8):
    """Median face centre y (0..1 of frame height) between a and b seconds. Falls back to 0.36 (typical talking head)."""
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    h = cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 1
    i0, i1 = int(a * fps), min(n - 1, int((b if b is not None else n / fps) * fps))
    ys = []
    for i in np.linspace(i0, max(i0, i1), samples).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, fr = cap.read()
        if ok:
            for x, y, bw, bh in detect(fr):
                ys.append((y + bh / 2) / h)
    cap.release()
    return float(np.median(ys)) if ys else 0.36
