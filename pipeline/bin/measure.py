#!/usr/bin/env python3
"""Clip measures (auto-edit R4, Nov 30 2026), with ffmpeg and plain Python (Studio's Python 3.9; nothing to install).

    python3 bin/measure.py <project> [clip ...]      measure (cached) and print one line per clip

Per tenth of a second: change (mean difference from the frame before), brightness, warmth (red minus blue) and detail
(mean edge strength), from a small colour copy of the clip (48x84 or 84x48). From those: dead stretches (almost nothing
moves for 1 s), peaks (the biggest moments, at least 1 s apart), candidate impacts, possible jumps (a change far above its neighbours: the
model may have cut inside the clip) and how well a clip's last frame meets every other clip's first frame. When
tools/analyze.py's richer media/qc/material.json is newer than the clip, its camera moves and peaks are kept beside.
Measures only point where to look (editing.md 0b); they never decide a cut on their own.
Cache: edit/material.json, by file size, date and measure version, so a clip is measured once.
"""
import array
import json
import math
import os
import statistics
import subprocess
import sys
import threading

VERSION = 3
RATE = 10
_LOCK = threading.Lock()


def _frames(path, ffmpeg, w, h):
    r = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", path, "-an", "-vf", f"fps={RATE},scale={w}:{h}:flags=area",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", "replace")[-300:])
    n = w * h * 3
    b = r.stdout
    return [b[i:i + n] for i in range(0, len(b) - n + 1, n)]


def _probe_wh(path, ffprobe):
    r = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        w, h = r.stdout.strip().split("\n")[0].split(",")[:2]
        return int(w), int(h)
    except ValueError:
        return 9, 16


def impact_candidates(rows, jumps):
    """Find bright motion spikes within a one-second window, away from possible cuts."""
    jump_times = set(jumps)
    half_window = RATE // 2
    spacing = math.ceil(.3 * RATE)
    candidates = []
    for i in range(1, len(rows)):
        row = rows[i]
        if row["t"] in jump_times or row["luma"] - rows[i - 1]["luma"] < 2:
            continue
        nearby = rows[max(1, i - half_window):i] + rows[i + 1:i + half_window + 1]
        changes = [sample["change"] for sample in nearby if sample["t"] not in jump_times]
        if len(changes) < half_window:
            continue
        excess = row["change"] - statistics.mean(changes)
        if excess >= 2 * max(1, statistics.pstdev(changes)):
            candidates.append((i, excess))

    # Keep the strongest nearby spike and rank the remaining candidates in thirds.
    selected, blocked = [], set()
    for i, _ in sorted(candidates, key=lambda candidate: -candidate[1]):
        if i not in blocked:
            selected.append(i)
            blocked.update(range(i - spacing + 1, i + spacing))
    return sorted(({"t": rows[i]["t"], "strength": 3 - rank * 3 // len(selected)}
                   for rank, i in enumerate(selected)), key=lambda hit: hit["t"])


def measure_clip(path, ffmpeg="ffmpeg", ffprobe="ffprobe"):
    sw, sh = _probe_wh(path, ffprobe)
    w, h = (48, 84) if sh >= sw else (84, 48)
    fr = _frames(path, ffmpeg, w, h)
    rows, prev, gray_first, gray_last = [], None, None, None
    for k, f in enumerate(fr):
        a = array.array("B", f)
        r_, g_, b_ = a[0::3], a[1::3], a[2::3]
        gray = [(r_[i] * 299 + g_[i] * 587 + b_[i] * 114) // 1000 for i in range(len(r_))]
        n = len(gray)
        luma = sum(gray) / n
        warm = (sum(r_) - sum(b_)) / n
        det = 0
        for y in range(h):
            row = y * w
            for x in range(w - 1):
                det += abs(gray[row + x + 1] - gray[row + x])
        for y in range(h - 1):
            row = y * w
            for x in range(w):
                det += abs(gray[row + w + x] - gray[row + x])
        det /= n
        ch = sum(abs(gray[i] - prev[i]) for i in range(n)) / n if prev else 0.0
        rows.append({"t": round(k / RATE, 2), "change": round(ch, 2), "luma": round(luma, 1), "warm": round(warm, 1), "detail": round(det, 2)})
        if gray_first is None:
            gray_first = gray
        prev = gray_last = gray
    dur = len(rows) / RATE
    chs = sorted(r["change"] for r in rows[1:]) or [0.0]
    med = chs[len(chs) // 2]
    # dead stretches: change under 35% of the clip's median for 1 s or more
    dead, run = [], None
    lim = 0.35 * med if med else 0.3
    for r in rows[1:]:
        if r["change"] < lim:
            run = run if run is not None else r["t"]
        else:
            if run is not None and r["t"] - run >= 1.0:
                dead.append([run, r["t"]])
            run = None
    if run is not None and dur - run >= 1.0:
        dead.append([run, round(dur, 2)])
    # peaks: the biggest smoothed changes, 1 s apart
    sm = []
    for i in range(len(rows)):
        w_ = rows[max(1, i - 2): i + 3]
        sm.append(sum(x["change"] for x in w_) / max(len(w_), 1))
    order = sorted(range(1, len(rows)), key=lambda i: -sm[i])
    peaks = []
    for i in order:
        if all(abs(rows[i]["t"] - p["t"]) >= 1.0 for p in peaks):
            peaks.append({"t": rows[i]["t"], "score": round(sm[i] / (med or 1), 2)})
        if len(peaks) == 3:
            break
    # possible jumps: one frame's change 4x its neighbours' median and above 12
    jumps = []
    for i in range(2, len(rows) - 2):
        nb = sorted([rows[i - 2]["change"], rows[i - 1]["change"], rows[i + 1]["change"], rows[i + 2]["change"]])
        loc = (nb[1] + nb[2]) / 2
        if rows[i]["change"] > 12 and rows[i]["change"] > 4 * max(loc, 1.0):
            jumps.append(rows[i]["t"])
    return {"duration": round(dur, 2), "rows": rows, "median_change": round(med, 2), "dead": dead, "peaks": sorted(peaks, key=lambda p: p["t"]),
            "jumps": jumps, "hits": impact_candidates(rows, jumps),
            "luma": round(sum(r["luma"] for r in rows) / max(len(rows), 1), 1),
            "warm": round(sum(r["warm"] for r in rows) / max(len(rows), 1), 1),
            "first": gray_first, "last": gray_last, "size": [w, h]}


def match(last, first):
    """How well one clip's last frame meets another's first (1 = the same picture)."""
    if not last or not first or len(last) != len(first):
        return 0.0
    return round(1 - sum(abs(a - b) for a, b in zip(last, first)) / (255.0 * len(last)), 3)


def cache_file(edir):
    return os.path.join(edir, "material.json")


def load(edir):
    f = cache_file(edir)
    if os.path.exists(f):
        try:
            return json.load(open(f, encoding="utf-8"))
        except ValueError:
            pass
    return {"measure_version": VERSION, "clips": {}}


def measure_clips(edir, clip_paths, ffmpeg="ffmpeg", ffprobe="ffprobe", analyze_json=None):
    """Measures the clips not yet measured (or changed since), writes edit/material.json, returns it and how many ran."""
    with _LOCK:
        m = load(edir)
        if m.get("measure_version") != VERSION:
            m = {"measure_version": VERSION, "clips": {}}
        ran = 0
        for p in clip_paths:
            st = os.stat(p)
            name = os.path.basename(p)
            c = m["clips"].get(name)
            if c and c.get("size_bytes") == st.st_size and c.get("mtime") == int(st.st_mtime):
                continue
            r = measure_clip(p, ffmpeg, ffprobe)
            r.update({"size_bytes": st.st_size, "mtime": int(st.st_mtime)})
            m["clips"][name] = r
            ran += 1
        if analyze_json and os.path.exists(analyze_json):
            try:
                A = json.load(open(analyze_json, encoding="utf-8"))
                for name, c in m["clips"].items():
                    a = (A.get("clips") or {}).get(name)
                    if a and os.path.getmtime(analyze_json) >= c.get("mtime", 0):
                        c["analyze"] = a.get("summary")
            except ValueError:
                pass
        names = list(m["clips"])
        m["matches"] = sorted(({"out_of": a, "into": b, "similarity": match(m["clips"][a]["last"], m["clips"][b]["first"])}
                               for a in names for b in names if a != b), key=lambda x: -x["similarity"])[:40]
        if ran or not os.path.exists(cache_file(edir)):
            os.makedirs(edir, exist_ok=True)
            tmp = cache_file(edir) + ".part"
            json.dump(m, open(tmp, "w", encoding="utf-8"))
            os.replace(tmp, cache_file(edir))
        return m, ran


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import lgc, edit_model
    d, p, *_ = lgc.load(argv[1])
    clips = argv[2:] or sorted(f for f in os.listdir(p["_clips"]) if f.endswith(".mp4"))
    m, ran = measure_clips(edit_model.edit_dir(d, p.get("_version")), [os.path.join(p["_clips"], c) for c in clips],
                           analyze_json=os.path.join(p["_vroot"], "qc", "material.json"))
    for c in clips:
        x = m["clips"][os.path.basename(c)]
        print(f"{c}: {x['duration']} s, dead {x['dead']}, peaks {[pk['t'] for pk in x['peaks']]}, "
              f"candidate hits {[hit['t'] for hit in x['hits']]}, jumps {x['jumps']}")
    print(f"measured {ran}, reused {len(clips) - ran}")


if __name__ == "__main__":
    main(sys.argv)
