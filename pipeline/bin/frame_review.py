#!/usr/bin/env python3
"""Frame-by-frame review evidence for edits (editing.md section 0c, L089; spec of Dec 10 2026).

Two full-rate reviews, one lighter:

  a source clip first enters editing      every decoded frame of that exact clip (a replacement clip is a new clip)
  Studio produces the first finished cut  every decoded frame of the assembled render, before it is marked ready
  a later revision of that cut            2 frames a second contact sheets are enough

This module makes the evidence and keeps the record. It never judges: a frame difference or a brightness spike only flags
something to inspect, and the Editor decides whether it is a planned cut, an effect or a defect.

  frame_stats / scan        every frame by number: hard jumps, near-still runs, brightness jumps (kb/craft/fx/frame_scan.py
                            thresholds, kept the same: JUMP 10, STILL 0.9 over 6 frames or more, BRIGHT 20)
  make_sheets / evidence    complete, ordered contact sheets with frame numbers and timestamps; findings drawn on the tiles
  read_findings             each finding matched to the rendered timeline (cuts, effects, planned holds)
  choose_rate               24 fps when every source clip is 24 fps, else 30 unless the project sets one
  ledger                    which exact file (by content, never by name or by an old -check.txt) has been reviewed, and how

    python3 bin/frame_review.py <video> [--mode full|fast] [--out <folder>]    scan one file and write its sheets

Python 3.9 compatible.
"""
import datetime
import glob
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import threading

from studio_files import atomic_write

JUMP = 10.0        # YDIF above this is a cut or a glitch; check each one is a planned cut
STILL = 0.9        # YDIF below this is the same picture
STILL_FRAMES = 6   # a still run this long reads as a photo inside a shot
BRIGHT = 20.0      # brightness change between two frames, on a 0 to 255 scale
FAST_FPS = 2       # revisions: 2 frames a second
LAYOUT = {"portrait": (10, 6, 110), "landscape": (6, 6, 190)}   # columns, rows, tile width
COLORS = {"jump": "0xFF00FF", "still": "0xFF8800", "flash": "0xFF0000"}
LOCK = threading.RLock()


class ReviewError(Exception):
    pass


# ---------------------------------------------------------------- identity and probing
def file_id(path):
    """The file's content, not its name or time: a replacement clip with the same name is a new clip."""
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()[:20]


def _rate(text):
    try:
        a, _, b = str(text).partition("/")
        value = float(a) / float(b or 1)
        return value if value > 0 else None
    except (ValueError, ZeroDivisionError):
        return None


def probe(path, ffprobe="ffprobe"):
    """Width, height and the frame rate of the first video stream. Raises ReviewError on a file with no video."""
    try:
        out = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height,avg_frame_rate,r_frame_rate", "-of", "json", path],
                             capture_output=True, text=True, timeout=60)
        stream = (json.loads(out.stdout or "{}").get("streams") or [None])[0]
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        raise ReviewError("could not read the video: %s" % str(e)[:120])
    if not stream or not stream.get("width"):
        raise ReviewError("the file has no video stream")
    return {"w": int(stream["width"]), "h": int(stream["height"]),
            "fps": _rate(stream.get("avg_frame_rate")) or _rate(stream.get("r_frame_rate"))}


def choose_rate(paths, ffprobe="ffprobe", project=None):
    """(fps, why). A project's own `edit_fps` wins; 24 when every source clip is 24 fps; else the 30 fps fallback."""
    setting = (project or {}).get("edit_fps")
    if isinstance(setting, (int, float)) and not isinstance(setting, bool) and 1 <= setting <= 120:
        return int(setting), "the project sets %d fps" % int(setting)
    rates = []
    for path in paths:
        try:
            rates.append(probe(path, ffprobe)["fps"])
        except ReviewError:
            rates.append(None)
    if rates and all(r and abs(r - 24) < 0.1 for r in rates):
        return 24, "every source clip is 24 fps"
    return 30, "source rates are mixed or unknown" if rates else "no source clips to read"


# ---------------------------------------------------------------- the scan
def frame_stats(path, ffmpeg="ffmpeg"):
    """[(time, brightness, difference from the frame before)] for every decoded frame, in order."""
    fd, meta = tempfile.mkstemp(suffix=".txt")
    os.close(fd)
    try:
        run = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", path, "-an", "-vf",
                              "scale=180:-2,signalstats,metadata=print:file=" + meta, "-f", "null", "-"],
                             capture_output=True, timeout=900)
        if run.returncode:
            raise ReviewError("the scan failed: %s" % run.stderr.decode("utf-8", "replace")[-160:])
        with open(meta, encoding="utf-8") as fh:
            text = fh.read()
    except subprocess.SubprocessError as e:
        raise ReviewError("the scan failed: %s" % str(e)[:120])
    finally:
        if os.path.exists(meta):
            os.remove(meta)
    frames = []
    for block in re.split(r"(?m)^(?=frame:)", text):
        t = re.match(r"frame:\d+\s+pts:-?\d+\s+pts_time:(-?[\d.]+)", block)
        y = re.search(r"lavfi\.signalstats\.YAVG=([\d.]+)", block)
        d = re.search(r"lavfi\.signalstats\.YDIF=([\d.]+)", block)
        if t and y and d:
            frames.append((float(t.group(1)), float(y.group(1)), float(d.group(1))))
    return frames


def scan(frames):
    """Findings by frame number (0 is the first decoded frame).
    jumps  [(frame, time, YDIF)]; stills [(first, last, count)]; flashes [(frame, time, brightness change)].
    A still run that continues through the final frame is reported too."""
    jumps = [(i, round(t, 3), round(d)) for i, (t, y, d) in enumerate(frames) if d > JUMP]
    stills, start = [], None
    for i, (t, y, d) in enumerate(frames):
        if d < STILL:
            start = i if start is None else start
        else:
            if start is not None and i - start >= STILL_FRAMES:
                stills.append((start, i - 1, i - start))
            start = None
    if start is not None and len(frames) - start >= STILL_FRAMES:
        stills.append((start, len(frames) - 1, len(frames) - start))
    flashes = [(i, round(frames[i][0], 3), round(frames[i][1] - frames[i - 1][1])) for i in range(1, len(frames))
               if abs(frames[i][1] - frames[i - 1][1]) > BRIGHT]
    return {"jumps": jumps, "stills": stills, "flashes": flashes}


def _clusters(items, gap=2):
    """Group sorted (frame, ...) rows whose frames are within `gap` frames of each other."""
    out = []
    for row in items:
        if out and row[0] - out[-1][-1][0] <= gap:
            out[-1].append(row)
        else:
            out.append([row])
    return out


def read_findings(found, frames, fps, timeline=None, edit=None):
    """Each finding read against the rendered timeline: a cut the plan made, an effect it placed, a hold it planned, or
    something to inspect. This only sorts; the Editor decides whether an item is intended or a defect."""
    fps = fps or 30.0
    tol = 1.5 / fps
    segments = (timeline or {}).get("segments") or []
    specs = (edit or {}).get("segments") or []
    cuts, effects, holds = [], [], []
    for i, seg in enumerate(segments):
        if i:
            cuts.append((float(seg["start"]), "the cut into segment %d" % (i + 1)))
            if abs(float(seg.get("land", seg["start"])) - float(seg["start"])) > 1e-6:
                cuts.append((float(seg["land"]), "the landing of segment %d" % (i + 1)))
        for effect in seg.get("effects") or []:
            effects.append((float(effect["t"]), str(effect["key"]).replace("_", " ")))
        spec = specs[i] if i < len(specs) else {}
        start = float(seg["start"])
        freeze = spec.get("freeze")
        if isinstance(freeze, dict):
            at = start + float(freeze.get("at") or 0)
            holds.append((at, at + float(freeze.get("dur") or 0), "a planned freeze in segment %d" % (i + 1)))
        if spec.get("hold_end"):
            holds.append((float(seg["end"]) - float(spec["hold_end"]), float(seg["end"]),
                          "the planned hold on the last frame of segment %d" % (i + 1)))
        if spec.get("hits"):
            try:
                import edit_engine
                for event in edit_engine.impact_events(spec, int(round(fps))):
                    if event[3]:
                        holds.append((start + event[1] / fps, start + (event[1] + event[3]) / fps,
                                      "a planned impact hold in segment %d" % (i + 1)))
            except Exception:
                pass
    rows = []

    def match(t0, t1):
        for t, label in cuts:
            if t0 - tol <= t <= t1 + tol:
                return "planned", label
        for t, label in effects:
            if t0 - tol <= t <= t1 + 0.4:
                return "planned", "the planned %s" % label
        return None

    for group in _clusters(found["jumps"]):
        t0, t1 = group[0][1], group[-1][1]
        hit = match(t0, t1)
        rows.append({"kind": "jump", "frame": group[0][0], "last_frame": group[-1][0], "time": t0,
                     "detail": "picture changes by %d (frames %d to %d)" % (max(g[2] for g in group), group[0][0], group[-1][0]),
                     "verdict": hit[0] if hit else "inspect", "why": hit[1] if hit else "no cut or effect was planned here"})
    for group in _clusters(found["flashes"], 6):
        t0, t1 = group[0][1], group[-1][1]
        peak = max(group, key=lambda g: abs(g[2]))[2]
        hit = match(t0, t1)
        rows.append({"kind": "flash", "frame": group[0][0], "last_frame": group[-1][0], "time": t0,
                     "detail": "brightness moves by %+d (frames %d to %d)" % (peak, group[0][0], group[-1][0]),
                     "verdict": hit[0] if hit else "inspect", "why": hit[1] if hit else "no effect was planned here"})
    for first, last, count in found["stills"]:
        t0, t1 = frames[first][0], frames[last][0]
        hold = next((h for h in holds if h[0] - tol <= t0 and t1 <= h[1] + tol + 1.0 / fps), None)
        rows.append({"kind": "still", "frame": first, "last_frame": last, "time": t0,
                     "detail": "%d frames with no change (%.2f to %.2f s)" % (count, t0, t1),
                     "verdict": "planned" if hold else "inspect", "why": hold[2] if hold else "no hold was planned here"})
    return sorted(rows, key=lambda r: (r["time"], r["kind"]))


# ---------------------------------------------------------------- the sheets
def _windows(found, kind):
    if kind == "jump":
        return [(g[0][0], g[-1][0]) for g in _clusters(found["jumps"])]
    if kind == "flash":
        return [(g[0][0], g[-1][0]) for g in _clusters(found["flashes"], 6)]
    return [(a, b) for a, b, _ in found["stills"]]


def make_sheets(path, folder, mode, info, frames, found, ffmpeg="ffmpeg"):
    """Complete, ordered contact sheets. 'full' holds every decoded frame; 'fast' two a second. Every tile carries its
    frame number and timestamp; findings are outlined (magenta jump, orange still run, red flash)."""
    cols, rows, width = LAYOUT["landscape" if info["w"] > info["h"] else "portrait"]
    per = cols * rows
    prefix = "frames" if mode == "full" else "frames-2fps"
    os.makedirs(folder, exist_ok=True)
    for old in glob.glob(os.path.join(folder, prefix + "-*.jpg")):
        os.remove(old)
    boxes = ""
    for kind in ("still", "jump", "flash"):
        wins = _windows(found, kind)
        if wins:
            enable = "+".join("between(n,%d,%d)" % (a, b) for a, b in wins[:60])
            boxes += "drawbox=x=0:y=0:w=iw:h=ih:color=%s@0.95:t=3:enable='%s'," % (COLORS[kind], enable)
    label = r"%{n}  %{pts\:hms}"
    vf = ("scale=%d:-2,%sdrawtext=text='%s':x=2:y=2:fontsize=%d:fontcolor=white:box=1:boxcolor=black@0.6,%stile=%dx%d"
          % (width, boxes, label, max(10, width // 10), "fps=%d," % FAST_FPS if mode == "fast" else "", cols, rows))
    run = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-y", "-i", path, "-an", "-vf", vf, "-fps_mode", "passthrough", "-q:v", "4",
                          os.path.join(folder, prefix + "-%03d.jpg")], capture_output=True, timeout=900)
    if run.returncode:
        raise ReviewError("the sheets failed: %s" % run.stderr.decode("utf-8", "replace")[-160:])
    files = sorted(glob.glob(os.path.join(folder, prefix + "-*.jpg")))
    sheets, n, fps = [], len(frames), info["fps"] or 30
    for k, f in enumerate(files):
        if mode == "full":
            first, last = min(k * per, n - 1), min(n, (k + 1) * per) - 1
        else:
            first = min(n - 1, int(round(k * per * fps / FAST_FPS)))
            last = min(n - 1, int(round(((k + 1) * per - 1) * fps / FAST_FPS)))
        sheets.append({"file": f, "first_frame": first, "last_frame": last, "t0": round(frames[first][0], 3),
                       "t1": round(frames[last][0], 3), "bytes": os.path.getsize(f)})
    return sheets, per


def evidence(path, folder, mode, ffmpeg="ffmpeg", ffprobe="ffprobe", timeline=None, edit=None):
    """Sheets and findings for one file. status is 'complete' only when every frame (or every sampled frame) is on a sheet;
    a failed scan or missing sheets leave it 'incomplete' or 'failed', and the review that relies on it incomplete."""
    rec = {"mode": mode, "status": "failed", "file": path, "error": None,
           "made_at": datetime.datetime.now().isoformat(timespec="seconds")}
    try:
        rec["id"] = file_id(path)
        cache = os.path.join(folder, "evidence-%s.json" % mode)
        try:
            with open(cache, encoding="utf-8") as fh:
                old = json.load(fh)
            if old.get("id") == rec["id"] and old.get("status") == "complete" and all(os.path.isfile(s["file"]) for s in old["sheets"]):
                found = {"jumps": [tuple(x) for x in old["findings"]["jumps"]], "stills": [tuple(x) for x in old["findings"]["stills"]],
                         "flashes": [tuple(x) for x in old["findings"]["flashes"]]}
                old["read"] = read_findings(found, [(t, 0, 0) for t in old["times"]], old.get("fps"), timeline, edit)
                return old
        except (OSError, ValueError, KeyError):
            pass
        info = probe(path, ffprobe)
        frames = frame_stats(path, ffmpeg)
        if not frames:
            raise ReviewError("no frames were decoded")
        fps = info["fps"] or (len(frames) / max(frames[-1][0] + 1.0 / 30, 0.1))
        info["fps"] = fps
        found = scan(frames)
        sheets, per = make_sheets(path, folder, mode, info, frames, found, ffmpeg)
        if mode == "full":
            expected = [int(math.ceil(len(frames) / float(per)))]
        else:
            tiles = int(round(frames[-1][0] * FAST_FPS)) + 1
            expected = sorted({int(math.ceil(max(tiles + d, 1) / float(per))) for d in (-1, 0, 1)})
        rec.update(frames=len(frames), fps=round(fps, 3), duration=round(frames[-1][0], 3), size=[info["w"], info["h"]],
                   per_sheet=per, sheets=sheets, thresholds={"jump": JUMP, "still": STILL, "still_frames": STILL_FRAMES, "bright": BRIGHT},
                   findings=found, times=[round(t, 3) for t, _, _ in frames])
        if len(sheets) in expected and all(s["bytes"] > 0 for s in sheets):
            rec["status"] = "complete"
        else:
            rec["status"] = "incomplete"
            rec["error"] = "expected %s sheets, made %d" % ("/".join(str(x) for x in expected), len(sheets))
        rec["read"] = read_findings(found, frames, fps, timeline, edit)
        if rec["status"] == "complete":
            atomic_write(cache, json.dumps(rec, ensure_ascii=False))
    except (ReviewError, OSError, subprocess.SubprocessError) as e:
        rec["error"] = str(e)[-300:]
    return rec


def summary(rec):
    """A record without the per-frame times, for storing on a round and sending to the page."""
    return {k: v for k, v in (rec or {}).items() if k != "times"} if rec else None


# ---------------------------------------------------------------- the record of what was reviewed
def ledger_file(edir):
    return os.path.join(edir, "frame-reviews.json")


def read_ledger(edir):
    try:
        with open(ledger_file(edir), encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    data.setdefault("clips", {})
    data.setdefault("cuts", {})
    return data


def update_ledger(edir, change):
    with LOCK:
        data = read_ledger(edir)
        change(data)
        os.makedirs(edir, exist_ok=True)
        atomic_write(ledger_file(edir), json.dumps(data, ensure_ascii=False, indent=1))
        return data


def cut_mode(data, lineage):
    """'full' until a full-frame review of this cut's lineage is done; then 'fast'. Decided from the record of reviews of this
    lineage, never from a -check.txt file or a version label."""
    done = any(r.get("mode") == "full" and r.get("review") == "done" for r in data["cuts"].get(lineage) or [])
    return "fast" if done else "full"


def pending_clips(data, clips):
    """[(name, path, id)] for source clips with no completed first-pass review, judged by content."""
    out, seen = [], set()
    for name, path in clips:
        try:
            ident = file_id(path)
        except OSError:
            continue
        if ident in seen:
            continue
        seen.add(ident)
        if ((data["clips"].get(ident) or {}).get("review") or {}).get("status") != "done":
            out.append((name, path, ident))
    return out


def record_review(edir, lineage, cut, clips, outcome, opened, round_index=None):
    """Mark what one Editor review completed. `cut` is the cut's evidence record, `clips` the clip records it covered."""
    stamp = datetime.datetime.now().isoformat(timespec="seconds")

    def change(data):
        data["cuts"].setdefault(lineage, []).append({"id": cut.get("id"), "file": os.path.basename(cut.get("file") or ""), "mode": cut.get("mode"),
                                                       "frames": cut.get("frames"), "review": "done", "at": stamp, "round": round_index,
                                                       "opened": opened, "outcome": outcome})
        for rec in clips:
            data["clips"][rec["id"]] = {"name": os.path.basename(rec.get("file") or ""), "frames": rec.get("frames"), "fps": rec.get("fps"),
                                        "review": {"status": "done", "at": stamp, "opened": len(rec.get("sheets") or []), "outcome": outcome}}
    update_ledger(edir, change)


# ---------------------------------------------------------------- the command line
def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    path = argv[1]
    mode = argv[argv.index("--mode") + 1] if "--mode" in argv else "full"
    out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.splitext(path)[0] + "-frames"
    rec = evidence(path, out, mode)
    print("%s: %s, %s frames at %s fps" % (os.path.basename(path), rec["status"], rec.get("frames"), rec.get("fps")))
    if rec.get("error"):
        print("error:", rec["error"])
    for row in rec.get("read") or []:
        print("  %-7s %6.2f s  frame %-4d %s (%s: %s)" % (row["verdict"].upper(), row["time"], row["frame"], row["detail"], row["kind"], row["why"]))
    print("%d sheets in %s" % (len(rec.get("sheets") or []), out))
    sys.exit(0 if rec["status"] == "complete" else 1)


if __name__ == "__main__":
    main(sys.argv)
