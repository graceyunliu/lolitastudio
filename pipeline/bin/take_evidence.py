#!/usr/bin/env python3
"""AGE-461 (Grace, Dec 11): the evidence the take and cut checks in kb/craft/quality-gates.md need and Studio did not make.

A reviewer can only follow a rule it can see. This module makes the pictures and numbers; it never judges (the reviewer does).

  three_frame_sheet   the take's first frame beside the approved start still, a middle frame, the last frame beside the planned end
  moments             where to look closer: the group plan's cuts and the hard jumps of the full-rate scan
  dense_strip         8 frames a second around one moment, with a face crop and a crop of the area that moves most
  light_row           one middle frame of each take of a scene in a row, with the scene's sun
  audio_evidence      loudness onsets aligned to frames, a flag for sound with no visible cause, or "no sound in this take"

Python 3.9 compatible.
"""
import json
import os
import re
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

TILE = 480            # width of one tile in a sheet
DENSE_FPS = 8         # quality-gates.md: every frame, or at least 8 a second
SPAN = 1.0            # seconds shown around a moment


class EvidenceError(Exception):
    pass


def _bgr_to_pil(frame):
    return Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))


def read_frame(clip, t):
    """The frame at time t (clamped to the clip) as a PIL image, or None."""
    cap = cv2.VideoCapture(clip)
    try:
        fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        n = int(round(max(0.0, t) * fps))
        if total:
            n = min(n, total - 1)
        cap.set(cv2.CAP_PROP_POS_FRAMES, n)
        ok, frame = cap.read()
        if not ok and total and n > 0:           # the last frame sometimes does not decode by seeking
            cap.set(cv2.CAP_PROP_POS_FRAMES, n - 1)
            ok, frame = cap.read()
        return _bgr_to_pil(frame) if ok else None
    finally:
        cap.release()


def clip_info(clip):
    cap = cv2.VideoCapture(clip)
    try:
        fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    finally:
        cap.release()
    return fps, total, (total / fps if fps else 0.0)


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
        row.paste(right.resize((right.width, right.height)), (left.width + 6, 0))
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
    Moments closer than `merge` seconds are one; at most `cap`, earliest first. Times outside the clip are dropped."""
    found = sorted({round(float(t), 2) for t in list(plan_times) + list(jumps) if 0.0 <= float(t) <= duration})
    out = []
    for t in found:
        if out and t - out[-1] < merge:
            continue
        out.append(t)
    if len(out) > cap:                      # keep them spread over the take
        step = len(out) / float(cap)
        out = [out[int(i * step)] for i in range(cap)]
    return out


FACE_MODEL = os.path.join(os.path.dirname(HERE), "models", "face_detection_yunet_2023mar.onnx")   # YuNet, MIT licence (opencv_zoo)
_FACE = {}


def _faces(frame_bgr):
    """Faces as [(x, y, w, h)], largest first. Needs the YuNet model in pipeline/models; without it returns [] and the strip says
    so (the reviewer must not read 'no face crop' as 'no face')."""
    if not os.path.isfile(FACE_MODEL):
        return []
    h, w = frame_bgr.shape[:2]
    det = _FACE.get((w, h))
    if det is None:
        det = cv2.FaceDetectorYN.create(FACE_MODEL, "", (w, h), 0.6, 0.3, 50)
        _FACE[(w, h)] = det
    _ok, found = det.detect(frame_bgr)
    rows = [tuple(int(v) for v in f[:4]) for f in (found if found is not None else [])]
    return sorted(rows, key=lambda f: -f[2] * f[3])


def _crop(frame_bgr, cx, cy, size):
    h, w = frame_bgr.shape[:2]
    half = int(size / 2)
    x0, y0 = max(0, min(w - 2 * half, int(cx) - half)), max(0, min(h - 2 * half, int(cy) - half))
    return frame_bgr[y0:y0 + 2 * half, x0:x0 + 2 * half]


def dense_strip(clip, center, out, fps=DENSE_FPS, span=SPAN):
    """8 frames a second for `span` seconds around `center`, with the time on each tile, then two crops: the largest face found
    on a frame of the window, and the area where the picture moves most between frames (what a hand or a weapon in contact does;
    this is motion, not a hand detector, and the label says so). -> {file, from, to, face, contact}"""
    cap = cv2.VideoCapture(clip)
    try:
        src_fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        dur = total / src_fps if src_fps else 0.0
        t0 = max(0.0, min(center - span / 2.0, max(0.0, dur - span)))
        t0 = round(t0 * fps) / float(fps)          # on the 8 fps grid so a cited time is a time on the strip
        n = max(2, int(round(span * fps)))
        frames, stamps = [], []
        for i in range(n):
            t = t0 + i / float(fps)
            cap.set(cv2.CAP_PROP_POS_FRAMES, min(int(round(t * src_fps)), max(0, total - 1)))
            ok, f = cap.read()
            if ok:
                frames.append(f)
                stamps.append(t)
    finally:
        cap.release()
    if len(frames) < 2:
        raise EvidenceError("could not read the frames around %.2fs" % center)
    tiles = [_label(_fit(_bgr_to_pil(f), 300), f"{t:.2f}s") for f, t in zip(frames, stamps)]
    cols = 4
    rows = (len(tiles) + cols - 1) // cols
    th = tiles[0].height
    sheet = Image.new("RGB", (cols * 300 + (cols - 1) * 4, rows * th + (rows - 1) * 4 + 0), (0, 0, 0))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % cols) * 304, (i // cols) * (th + 4)))
    # the face: the largest one found on any frame of the window (the closest, so the crop is the one worth zooming)
    face_tile, face_at, face_area = None, None, 0
    for f, t in zip(frames, stamps):
        found = _faces(f)
        if found and found[0][2] * found[0][3] > face_area:
            x, y, w, h = found[0]
            face_tile = _crop(f, x + w / 2.0, y + h / 2.0, max(w, h) * 1.8)
            face_at, face_area = t, w * h
    # the contact: the centre of the most motion between two neighbouring frames, shown larger
    grays = [cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (9, 9), 0) for f in frames]
    best, where = 0.0, None
    for i in range(1, len(grays)):
        diff = cv2.absdiff(grays[i], grays[i - 1]).astype(np.float32)
        total_motion = float(diff.sum())
        if total_motion > best:
            ys, xs = np.nonzero(diff > max(12.0, float(np.percentile(diff, 99))))
            if len(xs):
                best, where = total_motion, (i, float(xs.mean()), float(ys.mean()))
    contact_tile, contact_at = None, None
    if where:
        i, cx, cy = where
        contact_tile = _crop(frames[i], cx, cy, min(frames[i].shape[:2]) * 0.45)
        contact_at = stamps[i]
    extras = []
    for tile, label in ((face_tile, f"face {face_at:.2f}s" if face_at is not None else None),
                        (contact_tile, f"most motion {contact_at:.2f}s (not a hand detector)" if contact_at is not None else None)):
        if tile is not None and tile.size:
            extras.append(_label(_fit(_bgr_to_pil(tile), 300), label))
        else:
            extras.append(_blank(300, 300, ("no face found" if os.path.isfile(FACE_MODEL) else "face model not installed") if not extras else "no motion found"))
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
    """[(time, mean absolute difference from the frame before)] on a small grayscale copy of every frame."""
    cap = cv2.VideoCapture(clip)
    out, prev, i = [], None, 0
    try:
        fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
        while True:
            ok, f = cap.read()
            if not ok:
                break
            g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (96, 54)).astype(np.float32)
            out.append((i / fps, float(np.abs(g - prev).mean()) if prev is not None else 0.0))
            prev = g
            i += 1
    finally:
        cap.release()
    return out


def has_audio(clip, ffprobe="ffprobe"):
    r = subprocess.run([ffprobe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type", "-of", "csv=p=0", clip],
                       capture_output=True, text=True)
    return "audio" in r.stdout


def _pcm(clip, ffmpeg="ffmpeg", rate=16000):
    r = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", clip, "-vn", "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"],
                       capture_output=True)
    if r.returncode:
        raise EvidenceError("could not read the sound: " + r.stderr.decode("utf-8", "replace")[-120:])
    return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768.0, rate


def audio_evidence(clip, ffmpeg="ffmpeg", ffprobe="ffprobe", fps=None, transcript=None, motion=None):
    """What a reviewer needs to judge sound (quality-gates.md 1.4): onsets and loudness peaks with the frame they land on, and a
    flag for each onset where the picture does not change (sound with no visible cause). The speech transcript, when there is
    one (`transcript` = [(start, end, text)]), is added by the caller. A take with no audio says so in one line."""
    if not has_audio(clip, ffprobe):
        return {"sound": False, "summary": "no sound in this take", "onsets": [], "unexplained": [], "transcript": []}
    pcm, rate = _pcm(clip, ffmpeg)
    if not len(pcm):
        return {"sound": False, "summary": "no sound in this take", "onsets": [], "unexplained": [], "transcript": []}
    fps = fps or clip_info(clip)[0]
    hop = int(rate * 0.02)
    n = len(pcm) // hop
    rms = np.sqrt(np.mean(pcm[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    floor = float(np.percentile(db, 10))
    onsets = []
    last = -1.0
    for i in range(2, n):
        t = i * 0.02
        if db[i] - db[i - 2] >= 9.0 and db[i] > floor + 12.0 and t - last > 0.15:      # a rise of 9 dB in 40 ms, clearly above the floor
            peak = float(db[i:i + 10].max())
            onsets.append({"time": round(t, 2), "frame": int(round(t * fps)), "peak_db": round(peak, 1)})
            last = t
    motion = motion if motion is not None else motion_by_frame(clip)
    unexplained = []
    for o in onsets:
        lo, hi = max(0, o["frame"] - 3), min(len(motion) - 1, o["frame"] + 3)
        around = [m for _t, m in motion[lo:hi + 1]]
        quiet = [m for _t, m in motion]
        base = float(np.median(quiet)) if quiet else 0.0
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
