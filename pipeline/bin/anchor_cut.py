#!/usr/bin/env python3
"""AGE-461 item 7: the anchor cut. A cut of known quality (rules/anchor-cut.yaml) goes through the independent checker with every
round of cuts it scores. The first verdict is the baseline; later verdicts are recorded beside it. If the checker's verdict or its
blocker count moves, or a measured dimension changes on the same file, the round's standard has moved and the round is redone
(quality-gates.md section 2).

The ledger is reports/anchor-cut-ledger.jsonl (one JSON row per scoring). Python 3.9 compatible.
"""
import datetime
import json
import os
import subprocess
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import studio_files  # noqa: E402
PIPE = os.path.dirname(HERE)


def config(pipe=PIPE):
    path = os.path.join(pipe, "rules", "anchor-cut.yaml")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as fh:
        row = (yaml.safe_load(fh) or {}).get("anchor") or {}
    file = row.get("file")
    if not file:
        return None
    full = file if os.path.isabs(file) else os.path.join(pipe, file)
    return dict(row, path=full) if os.path.isfile(full) else None


def interval_strips(render, out_dir, every=2.0, ffmpeg="ffmpeg"):
    """Evidence strips for a cut with no map: 5 frames at 10 a second every `every` seconds, in the shape edit_review uses."""
    import take_evidence as te
    ffmpeg = te._tools()[0]
    _fps, _n, dur = te.clip_info(render)
    os.makedirs(out_dir, exist_ok=True)
    strips, t, i = [], 0.0, 1
    while t < dur - 0.2 and i <= 12:
        out = os.path.join(out_dir, f"anchor-strip-{i:02}.jpg")
        r = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-y", "-ss", f"{t:.3f}", "-i", render, "-vf", "fps=10,scale=220:-2,setsar=1,tile=5x1",
                            "-frames:v", "1", out], capture_output=True, timeout=60)
        if r.returncode == 0 and os.path.isfile(out):
            strips.append({"strip": i, "time": round(t, 3), "start": round(t, 3), "label": f"anchor cut at {t:.1f} s", "file": out})
        t += every
        i += 1
    return strips


def ledger_path(pipe=PIPE):
    return os.path.join(pipe, "reports", "anchor-cut-ledger.jsonl")


def read_ledger(pipe=PIPE):
    path = ledger_path(pipe)
    if not os.path.isfile(path):
        return []
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass
    return rows


def flags_by_dimension(report):
    return {k: len(v.get("findings") or []) for k, v in (report.get("dimensions") or {}).items()}


def drift(rows, tolerance=1):
    """Compare the newest row with the baseline (the first). -> {"drifted": bool, "reasons": [str]}"""
    if len(rows) < 2:
        return {"drifted": False, "reasons": []}
    base, now = rows[0], rows[-1]
    reasons = []
    if base["verdict"] != now["verdict"]:
        reasons.append(f"the anchor's verdict moved from {base['verdict']} to {now['verdict']}")
    if abs(int(base["blockers"]) - int(now["blockers"])) > tolerance:
        reasons.append(f"the anchor's blockers moved from {base['blockers']} to {now['blockers']}")
    for k, n in (now.get("flags") or {}).items():
        if k in (base.get("flags") or {}) and base["flags"][k] != n:
            reasons.append(f"the measured {k.replace('_', ' ')} flags on the same file moved from {base['flags'][k]} to {n} (the measuring changed)")
    return {"drifted": bool(reasons), "reasons": reasons}


def check_round(directory, maker, pipe=PIPE, checker=None):
    """Score the anchor cut with the independent checker, record it, and say whether the standard has drifted.
    Returns None when there is no anchor file here or the scoring did not finish (nothing is recorded then)."""
    cfg = config(pipe)
    if not cfg:
        return None
    import cut_check
    import edit_review
    render = cfg["path"]
    strips = interval_strips(render, os.path.join(os.path.dirname(render), "qc", "anchor"))
    result = (checker or edit_review.independent_cut_check)(directory, strips, {"length": None, "segments": []}, maker)
    if result.get("status") != "done":
        return None
    flags = flags_by_dimension(cut_check.report(render, None, None, None))
    row = {"at": datetime.datetime.now().isoformat(timespec="seconds"), "anchor": cfg.get("label") or os.path.basename(render),
           "verdict": result["verdict"], "blockers": len(result.get("blockers") or []), "flags": flags}
    os.makedirs(os.path.dirname(ledger_path(pipe)), exist_ok=True)
    studio_files.append_jsonl(ledger_path(pipe), row)
    rows = read_ledger(pipe)
    verdict = drift(rows, int(cfg.get("blocker_tolerance", 1)))
    return dict(row, rounds_recorded=len(rows), **verdict)


def rebaseline(pipe=PIPE):
    """Start the anchor's record again (after an intended change to the checker or the measuring). The old ledger is kept, renamed."""
    path = ledger_path(pipe)
    if os.path.isfile(path):
        os.replace(path, path + ".before-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
