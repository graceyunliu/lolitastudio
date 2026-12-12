#!/usr/bin/env python3
"""AGE-461 (Grace, Dec 11): the evidence the take and cut checks in kb/craft/quality-gates.md need and Studio did not make.

A reviewer can only follow a rule it can see. This module makes the pictures and numbers; it never judges (the reviewer does).

  three_frame_sheet   the take's first frame beside the approved start still, a middle frame, the last frame beside the planned end
  moments             where to look closer: the group plan's cuts and the hard jumps of the full-rate scan
  dense_strip         8 frames a second around one moment, with a face crop and a crop of the area that moves most
  light_row           one middle frame of each take of a scene in a row, with the scene's sun
  audio_evidence      loudness onsets aligned to frames, a flag for sound with no visible cause, or "no sound in this take"

Needs only what Studio already needs: ffmpeg and Pillow. The face crop uses OpenCV when it is installed (and the YuNet model in
pipeline/models); without it the strip says so. Python 3.9 compatible.
"""
import array
import glob
import math
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageStat

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

TILE = 480            # width of one tile in a sheet
DENSE_FPS = 8         # quality-gates.md: every frame, or at least 8 a second
SPAN = 1.0            # seconds shown around a moment
FACE_MODEL = os.path.join(os.path.dirname(HERE), "models", "face_detection_yunet_2023mar.onnx")   # YuNet, MIT licence (opencv_zoo)


class EvidenceError(Exception):
    pass


def _tools():
    try:
        import videogen
        return videogen.tool("ffmpeg") or "ffmpeg", videogen.tool("ffprobe") or "ffprobe"
    except Exception:
        return "ffmpeg", "ffprobe"


def clip_info(clip):
    """(fps, frame count, duration seconds) from ffprobe."""
    _ff, probe = _tools()
    r = subprocess.run([probe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate,nb_frames,duration:format=duration",
                        "-of", "default=nw=1", clip], capture_output=True, text=True)
    vals = {}
    for line in r.stdout.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            vals.setdefault(k, v)
    try:
        num, den = vals.get("avg_frame_rate", "0/1").split("/")
        fps = float(num) / float(den) if float(den) else 0.0
    except ValueError:
        fps = 0.0
    try:
        dur = float(vals.get("duration") if vals.get("duration") not in (None, "N/A") else 0)
    except ValueError:
        dur = 0.0
    try:
        total = int(vals.get("nb_frames", "0"))
    except ValueError:
        total = 0
    if fps and not total and dur:
        total = int(round(dur * fps))
    if fps and total and not dur:
        dur = total / fps
    return (fps or 24.0), total, dur


def _frames_to_dir(clip, folder, start, length, fps, width):
    ff, _ = _tools()
    r = subprocess.run([ff, "-v", "error", "-nostdin", "-y", "-ss", f"{max(0.0, start):.3f}", "-t", f"{length:.3f}", "-i", clip, "-an",
                        "-vf", f"fps={fps},scale={width}:-2", "-q:v", "2", os.path.join(folder, "f%03d.jpg")], capture_output=True, text=True)
    if r.returncode:
        raise EvidenceError("ffmpeg could not read the frames: " + r.stderr[-120:])
    return sorted(glob.glob(os.path.join(folder, "f*.jpg")))


def read_frame(clip, t, width=TILE * 2):
    """The frame at time t (clamped to the clip) as a PIL image, or None."""
    fps, total, dur = clip_info(clip)
    t = max(0.0, min(t, max(0.0, (total - 1) / fps if total else dur)))
    ff, _ = _tools()
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "f.jpg")
        subprocess.run([ff, "-v", "error", "-nostdin", "-y", "-ss", f"{t:.3f}", "-i", clip, "-an", "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "2", out],
                       capture_output=True)
        if not os.path.isfile(out):                 # seeking to the very last frame can decode nothing: step back one frame
            subprocess.run([ff, "-v", "error", "-nostdin", "-y", "-ss", f"{max(0.0, t - 1.0 / fps):.3f}", "-i", clip, "-an", "-frames:v", "1",
                            "-vf", f"scale={width}:-2", "-q:v", "2", out], capture_output=True)
        if not os.path.isfile(out):
            return None
        img = Image.open(out).convert("RGB")
        img.load()
        return img


def _fit(img, width=TILE):
    h = max(1, int(img.height * width / img.width))
    return img.resize((width, h))


def _label(img, text):
    out = img.copy()
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, min(out.width, 8 + 7 * len(text)), 16], fill=(0, 0, 0))
    d.text((4, 2), text, fill=(255, 255, 255))
    return out


def _blank(width, height, text):
    img = Image.new("RGB", (width, height), (40, 40, 40))
    ImageDraw.Draw(img).text((8, height // 2 - 6), text, fill=(200, 200, 200))
    return img


def three_frame_sheet(clip, out, start_still=None, end_ref=None, end_label="planned end"):
    """quality-gates.md 1.1: first frame beside the approved start still, a middle frame, the last frame beside the planned end
    (the end still, or the next shot's start still). Rows are labelled with the time; a missing reference is a labelled blank
    and the sheet says so (never silently left out)."""
    fps, total, dur = clip_info(clip)
    if not total:
        raise EvidenceError("the take has no frames")
    times = {"first": 0.0, "middle": dur / 2.0, "last": max(0.0, (total - 1) / fps)}
    rows, missing = [], []
    refs = {"first": (start_still, "approved start still"), "middle": (None, ""), "last": (end_ref, end_label)}
    for key, t in times.items():
        frame = read_frame(clip, t)
        if frame is None:
            raise EvidenceError(f"could not read the {key} frame")
        left = _label(_fit(frame), f"{key} frame  {t:.2f}s")
        path, what = refs[key]
        if key == "middle":
            right = _blank(left.width, left.height, "middle: look for deformation")
        elif path and os.path.isfile(path):
            right = _label(_fit(Image.open(path).convert("RGB")), what)
        else:
            right = _blank(left.width, left.height, f"{what}: none on file")
            missing.append(what)
        h = max(left.height, right.height)
        row = Image.new("RGB", (left.width + right.width + 6, h), (0, 0, 0))
        row.paste(left, (0, 0))
        row.paste(right, (left.width + 6, 0))
        rows.append(row)
    sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows) + 6 * (len(rows) - 1)), (0, 0, 0))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 6
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    sheet.save(out, quality=88)
    return {"file": out, "times": {k: round(v, 3) for k, v in times.items()}, "missing_references": missing}


def moments(duration, plan_times=(), jumps=(), cap=4, merge=0.6):
    """Where the dense strips go: the cuts the group plan puts inside the generation and the hard jumps of the full-rate scan.
    Moments closer than `merge` seconds are one; at most `cap`, spread over the take. Times outside the clip are dropped."""
    found = sorted({round(float(t), 2) for t in list(plan_times) + list(jumps) if 0.0 <= float(t) <= duration})
    out = []
    for t in found:
        if out and t - out[-1] < merge:
            continue
        out.append(t)
    if len(out) > cap:
        step = len(out) / float(cap)
        out = [out[int(i * step)] for i in range(cap)]
    return out


def _cv2():
    try:
        import cv2
        return cv2
    except ImportError:
        return None


_FACE = {}


def faces(img):
    """Faces in a PIL image as [(x, y, w, h)], largest first. Needs OpenCV and the YuNet model; [] without them."""
    cv2 = _cv2()
    if cv2 is None or not os.path.isfile(FACE_MODEL) or not hasattr(cv2, "FaceDetectorYN"):
        return []
    import numpy
    bgr = numpy.asarray(img.convert("RGB"))[:, :, ::-1].copy()
    h, w = bgr.shape[:2]
    det = _FACE.get((w, h))
    if det is None:
        det = cv2.FaceDetectorYN.create(FACE_MODEL, "", (w, h), 0.6, 0.3, 50)
        _FACE[(w, h)] = det
    _ok, found = det.detect(bgr)
    rows = [tuple(int(v) for v in f[:4]) for f in (found if found is not None else [])]
    return sorted(rows, key=lambda f: -f[2] * f[3])


def face_tool_status():
    if _cv2() is None:
        return "OpenCV is not installed (pip install opencv-python-headless numpy)"
    if not os.path.isfile(FACE_MODEL):
        return "face model file is missing from pipeline/models"
    return ""


def _crop(img, cx, cy, size):
    half = max(8, int(size / 2))
    x0 = max(0, min(img.width - 2 * half, int(cx) - half))
    y0 = max(0, min(img.height - 2 * half, int(cy) - half))
    return img.crop((x0, y0, min(img.width, x0 + 2 * half), min(img.height, y0 + 2 * half)))


def _motion_center(a, b):
    """(total change, x, y) of where the picture changed most between two frames, on a small grey copy."""
    ga, gb = a.convert("L").resize((160, 90)), b.convert("L").resize((160, 90))
    diff = ImageChops.difference(ga, gb)
    total = ImageStat.Stat(diff).sum[0]
    mask = diff.point(lambda v: 255 if v > 24 else 0)
    box = mask.getbbox()
    if not box:
        return total, None, None
    sx, sy = a.width / 160.0, a.height / 90.0
    return total, (box[0] + box[2]) / 2.0 * sx, (box[1] + box[3]) / 2.0 * sy


def dense_strip(clip, center, out, fps=DENSE_FPS, span=SPAN):
    """8 frames a second for `span` seconds around `center`, with the time on each tile, then two crops: the largest face found
    on any frame of the window, and the area where the picture moves most between frames (what a hand or a weapon in contact does;
    this is motion, not a hand detector, and the label says so). -> {file, from, to, face, contact}"""
    _f, total, dur = clip_info(clip)
    t0 = max(0.0, min(center - span / 2.0, max(0.0, dur - span)))
    t0 = round(t0 * fps) / float(fps)             # on the 8 fps grid so a cited time is a time on the strip
    with tempfile.TemporaryDirectory() as tmp:
        paths = _frames_to_dir(clip, tmp, t0, span, fps, 720)
        frames = [Image.open(p).convert("RGB") for p in paths]
        for im in frames:
            im.load()
    stamps = [t0 + i / float(fps) for i in range(len(frames))]
    if len(frames) < 2:
        raise EvidenceError("could not read the frames around %.2fs" % center)
    tiles = [_label(_fit(f, 300), f"{t:.2f}s") for f, t in zip(frames, stamps)]
    cols = 4
    rows = (len(tiles) + cols - 1) // cols
    th = tiles[0].height
    sheet = Image.new("RGB", (cols * 304 - 4, rows * (th + 4) - 4), (0, 0, 0))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % cols) * 304, (i // cols) * (th + 4)))
    face_tile, face_at, face_area = None, None, 0
    for f, t in zip(frames, stamps):
        found = faces(f)
        if found and found[0][2] * found[0][3] > face_area:
            x, y, w, h = found[0]
            face_tile, face_at, face_area = _crop(f, x + w / 2.0, y + h / 2.0, max(w, h) * 1.8), t, w * h
    best, where = 0.0, None
    for i in range(1, len(frames)):
        total_motion, cx, cy = _motion_center(frames[i - 1], frames[i])
        if cx is not None and total_motion > best:
            best, where = total_motion, (i, cx, cy)
    contact_tile, contact_at = None, None
    if where:
        i, cx, cy = where
        contact_tile, contact_at = _crop(frames[i], cx, cy, min(frames[i].size) * 0.45), stamps[i]
    extras = []
    if face_tile is not None:
        extras.append(_label(_fit(face_tile, 300), f"face {face_at:.2f}s"))
    else:
        status = face_tool_status()
        extras.append(_blank(300, 300, "no face found" if not status else "no face crop: " + status[:34]))
    if contact_tile is not None:
        extras.append(_label(_fit(contact_tile, 300), f"most motion {contact_at:.2f}s (not a hand detector)"))
    else:
        extras.append(_blank(300, 300, "no motion found"))
    full = Image.new("RGB", (sheet.width, sheet.height + 6 + max(e.height for e in extras)), (0, 0, 0))
    full.paste(sheet, (0, 0))
    x = 0
    for e in extras:
        full.paste(e, (x, sheet.height + 6))
        x += e.width + 4
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    full.save(out, quality=88)
    return {"file": out, "from": round(stamps[0], 3), "to": round(stamps[-1], 3), "face": face_at, "contact": contact_at}


def light_row(clips, out, sun_text=""):
    """quality-gates.md 1.3: a middle frame of every take of one scene in one row, and the scene's sun, so a light jump between takes
    shows. `clips` is [(label, path)]. None when there is only one take."""
    tiles = []
    for label, path in clips:
        if not os.path.isfile(path):
            continue
        fps, total, dur = clip_info(path)
        frame = read_frame(path, dur / 2.0) if total else None
        if frame is not None:
            tiles.append(_label(_fit(frame, 320), label[:44]))
    if len(tiles) < 2:
        return None
    cols = min(3, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    th = max(t.height for t in tiles)
    head = 22
    sheet = Image.new("RGB", (cols * 324, head + rows * (th + 4)), (0, 0, 0))
    ImageDraw.Draw(sheet).text((6, 5), ("scene light: " + sun_text) if sun_text else "scene light: not set in scenes.yaml", fill=(255, 255, 255))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % cols) * 324, head + (i // cols) * (th + 4)))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    sheet.save(out, quality=88)
    return {"file": out, "takes": len(tiles)}


def sun_text(scene):
    s = (scene or {}).get("sun") or {}
    if not isinstance(s, dict) or not s:
        return ""
    return ", ".join(f"{k} {v}" for k, v in s.items() if v not in (None, ""))


def motion_by_frame(clip):
    """[(time, mean absolute difference from the frame before)] on a 96x54 grey copy of every frame."""
    ff, _ = _tools()
    fps, _t, _d = clip_info(clip)
    r = subprocess.run([ff, "-v", "error", "-nostdin", "-i", clip, "-an", "-vf", "scale=96:54,format=gray", "-f", "rawvideo", "-"], capture_output=True)
    if r.returncode:
        raise EvidenceError("could not read the picture: " + r.stderr.decode("utf-8", "replace")[-100:])
    size, data = 96 * 54, r.stdout
    out, prev = [], None
    for i in range(len(data) // size):
        cur = data[i * size:(i + 1) * size]
        out.append((i / fps, (sum(abs(a - b) for a, b in zip(cur, prev)) / float(size)) if prev is not None else 0.0))
        prev = cur
    return out


def has_audio(clip):
    _ff, probe = _tools()
    r = subprocess.run([probe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type", "-of", "csv=p=0", clip], capture_output=True, text=True)
    return "audio" in r.stdout


def _pcm(clip, rate=16000):
    ff, _ = _tools()
    r = subprocess.run([ff, "-v", "error", "-nostdin", "-i", clip, "-vn", "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"], capture_output=True)
    if r.returncode:
        raise EvidenceError("could not read the sound: " + r.stderr.decode("utf-8", "replace")[-120:])
    samples = array.array("h")
    samples.frombytes(r.stdout[:len(r.stdout) // 2 * 2])
    if sys.byteorder == "big":
        samples.byteswap()
    return samples, rate


def audio_evidence(clip, fps=None, transcript=None, motion=None):
    """What a reviewer needs to judge sound (quality-gates.md 1.4): onsets and loudness peaks with the frame they land on, and a
    flag for each onset where the picture does not change (sound with no visible cause). The speech transcript, when there is
    one (`transcript` = [(start, end, text)]), is added by the caller. A take with no audio says so in one line."""
    silent = {"sound": False, "summary": "no sound in this take", "onsets": [], "unexplained": [], "transcript": []}
    if not has_audio(clip):
        return silent
    pcm, rate = _pcm(clip)
    hop = int(rate * 0.02)
    n = len(pcm) // hop
    if not n:
        return silent
    db = []
    for i in range(n):
        seg = pcm[i * hop:(i + 1) * hop]
        ms = sum(s * s for s in seg) / float(hop) / (32768.0 ** 2)
        db.append(10 * math.log10(ms + 1e-12))
    floor = sorted(db)[max(0, int(n * 0.1) - 1)]
    fps = fps or clip_info(clip)[0]
    onsets, last = [], -1.0
    for i in range(2, n):
        t = i * 0.02
        if db[i] - db[i - 2] >= 9.0 and db[i] > floor + 12.0 and t - last > 0.15:      # a rise of 9 dB in 40 ms, clearly above the floor
            onsets.append({"time": round(t, 2), "frame": int(round(t * fps)), "peak_db": round(max(db[i:i + 10]), 1)})
            last = t
    motion = motion if motion is not None else motion_by_frame(clip)
    base = sorted(m for _t, m in motion)[len(motion) // 2] if motion else 0.0
    unexplained = []
    for o in onsets:
        around = [m for _t, m in motion[max(0, o["frame"] - 3):o["frame"] + 4]]
        if around and max(around) < max(0.8, base * 1.5):
            unexplained.append(o["time"])
    return {"sound": True, "summary": f"{len(onsets)} sound onsets; {len(unexplained)} with no visible change in the picture",
            "onsets": onsets[:40], "unexplained": unexplained[:40], "transcript": [list(x) for x in (transcript or [])]}


def audio_lines(ev):
    """The evidence as lines the reviewer reads."""
    if not ev.get("sound"):
        return [ev.get("summary") or "no sound in this take"]
    out = [ev["summary"]]
    for t in ev.get("transcript") or []:
        out.append(f"speech {t[0]:.2f}s to {t[1]:.2f}s: {t[2]}")
    for o in ev.get("onsets") or []:
        out.append(f"sound onset at {o['time']:.2f}s (frame {o['frame']}, peak {o['peak_db']} dB)" + ("  NO VISIBLE CAUSE" if o["time"] in ev.get("unexplained", []) else ""))
    return out
