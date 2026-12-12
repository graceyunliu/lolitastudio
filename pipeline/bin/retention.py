#!/usr/bin/env python3
"""AGE-461 item 8 (kb/craft/quality-gates.md section 4): where viewers drop off, next to what the cut check found.

Import a TikTok retention curve (a CSV exported from the post's analytics, or pasted text with one "second, percent" pair a line),
store it in release/retention.json, find the steepest drops, name which part of the cut each falls in (opening, middle, end) and set
each beside the cut-check findings within 1 s of it. Writes release/post-log-retention.md, which also counts as the learn gate's
post log. Studio records and lines up; it does not decide why viewers left.

    python3 bin/retention.py <project> <file.csv | ->        # '-' reads the pasted text from stdin

Python 3.9 compatible.
"""
import csv
import datetime
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import studio_files  # noqa: E402

OPENING_END = 5.0      # quality-gates.md: a drop around 3 to 5 s points to the opening
DROP = 4.0             # percentage points lost between two neighbouring points that count as a drop
NEAR = 1.0             # seconds either side of a drop in which a cut-check finding is "next to" it


def parse(text):
    """[(second, percent of viewers still watching)] from a CSV (any header names) or lines like `3s 62%` or `3, 62`.
    Percent may be 0 to 1 or 0 to 100. A time like 0:07 counts as seconds. Raises ValueError when fewer than 3 points are found."""
    points = []
    for raw in re.split(r"[\r\n]+", text):
        cells = [c.strip().strip('"') for c in re.split(r"[,\t;]|\s{2,}", raw) if c.strip()]
        if len(cells) < 2:
            m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*s?\s+(\d+(?:\.\d+)?)\s*%?\s*$", raw)
            cells = list(m.groups()) if m else cells
        if len(cells) < 2:
            continue
        t = _seconds(cells[0])
        v = _percent(cells[1])
        if t is not None and v is not None:
            points.append((t, v))
    if len(points) < 3:
        raise ValueError("found fewer than 3 'second, percent' rows; paste the retention table from the post's TikTok analytics")
    points.sort()
    if max(v for _t, v in points) <= 1.0:
        points = [(t, v * 100.0) for t, v in points]
    return points


def _seconds(cell):
    m = re.match(r"^(\d+):(\d{1,2})$", cell)
    if m:
        return int(m.group(1)) * 60 + int(m.group(2))
    m = re.match(r"^(\d+(?:\.\d+)?)\s*s?$", cell, re.I)
    return float(m.group(1)) if m else None


def _percent(cell):
    m = re.match(r"^(\d+(?:\.\d+)?)\s*%?$", cell)
    return float(m.group(1)) if m else None


def drops(points, threshold=DROP, top=5):
    """The steepest falls between neighbouring points: [{time, lost, from, to, part}], biggest first."""
    end = points[-1][0]
    rows = []
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        lost = v0 - v1
        if lost >= threshold:
            part = "opening" if t1 <= OPENING_END else "end" if t1 >= end * 0.8 else "middle"
            rows.append({"time": round(t1, 2), "lost": round(lost, 1), "from": round(v0, 1), "to": round(v1, 1), "part": part})
    return sorted(rows, key=lambda r: -r["lost"])[:top]


PART_POINTS_TO = {"opening": "the opening (first seconds, hook)", "middle": "the rhythm of the middle", "end": "the ending or the payoff"}


def latest_cut_check(project_dir):
    files = sorted(glob.glob(os.path.join(project_dir, "media", "qc", "*-cutcheck.json")), key=os.path.getmtime)
    if not files:
        files = sorted(glob.glob(os.path.join(project_dir, "**", "qc", "*-cutcheck.json"), recursive=True), key=os.path.getmtime)
    if not files:
        return None
    with open(files[-1], encoding="utf-8") as fh:
        return json.load(fh)


def line_up(found, cut):
    """Each drop with the cut-check findings within NEAR seconds of it, from the dimension the drop's part points to first."""
    out = []
    for d in found:
        near = []
        for dim, body in ((cut or {}).get("dimensions") or {}).items():
            for f in body.get("findings") or []:
                if abs(float(f["time"]) - d["time"]) <= NEAR:
                    near.append({"dimension": dim, "time": f["time"], "finding": f["finding"]})
        out.append(dict(d, points_to=PART_POINTS_TO[d["part"]], cut_check_near=near))
    return out


def import_curve(project_dir, text, source="pasted"):
    points = parse(text)
    found = drops(points)
    cut = latest_cut_check(project_dir)
    rows = line_up(found, cut)
    release = os.path.join(project_dir, "release")
    os.makedirs(release, exist_ok=True)
    record = {"imported": datetime.datetime.now().isoformat(timespec="seconds"), "source": source, "points": points,
              "drops": rows, "cut_checked": (cut or {}).get("render")}
    studio_files.write_json(os.path.join(release, "retention.json"), record, indent=None)
    lines = ["# Retention (TikTok)", "", f"Imported {record['imported']} ({source}). {len(points)} points, {points[0][0]:.0f} s to {points[-1][0]:.0f} s; "
             f"{points[-1][1]:.0f}% still watching at the end.", ""]
    if cut is None:
        lines.append("No cut-check report was found for this project, so the drops below are not lined up with findings.")
        lines.append("")
    if not rows:
        lines.append(f"No fall of {DROP:.0f} points or more between neighbouring points.")
    for r in rows:
        lines.append(f"- {r['time']:.1f} s: lost {r['lost']:.1f} points ({r['from']:.0f}% to {r['to']:.0f}%), in the {r['part']}; this points to {r['points_to']}.")
        for n in r["cut_check_near"]:
            lines.append(f"  - cut check {n['dimension'].replace('_', ' ')} at {n['time']:.2f} s: {n['finding']}")
        if cut is not None and not r["cut_check_near"]:
            lines.append("  - no cut-check finding within 1 s: the cut check did not see this one (worth looking at by hand)")
    lines += ["", "Compare with the cut check's findings over several posts to learn which dimensions really cost viewers."]
    studio_files.write_text(os.path.join(release, "post-log-retention.md"), "\n".join(lines) + "\n")
    return record


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    import lgc
    d = lgc.load(argv[0])[0]
    text = sys.stdin.read() if argv[1] == "-" else open(argv[1], encoding="utf-8").read()
    rec = import_curve(d, text, "file" if argv[1] != "-" else "pasted")
    print(f"{len(rec['points'])} points; {len(rec['drops'])} drops written to release/post-log-retention.md")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
