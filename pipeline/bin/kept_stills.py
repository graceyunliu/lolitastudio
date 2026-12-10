#!/usr/bin/env python3
"""AGE-444: which stills the "Approve N stills the check kept" button approves, and which shots it skips and why.

One answer per shot that has no approved start frame: the newest start still whose own picture the stills check marked
KEEP. "Its own picture" is the exact-image record the approval route already demands (stillscheck.image_verdict: the
file is listed in a check's .stills.json with verdict KEEP and its sha1 still matches), so nothing listed here is
refused at approval for its check. Before this the page worked it out from the shot's one summary verdict and a file
name built from the report's Still cell, so a shot with several candidates (c7 KEEP, c8 FIX, c8 fix c1 KEEP) was missed.

Newest is never by file date (a copy or a test run touches dates): the still's last row in takes.csv, then the check
report that judged it (by the report's name), then the name.

A shot is listed under "skipped" when a check said KEEP but one click must not approve it:
  - a newer start still has not been checked (the check is older than the still);
  - the kept picture changed after its check;
  - Grace rejected the kept still;
  - the KEEP is only in a report without an exact-image record (checks from before Dec 9).
Shots with no KEEP anywhere are not listed: there is nothing the check kept.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def _records(d):
    """{(shot, still name): (report order, report file, entry)} from every stills-check*.stills.json; the newest report wins."""
    import lgc
    out = {}
    folder = os.path.join(d, "structure")
    try:
        names = sorted((f for f in os.listdir(folder) if f.startswith("stills-check") and f.endswith(".md")), key=lgc._check_order)
    except OSError:
        return out
    for i, f in enumerate(names):
        try:
            man = json.load(open(os.path.join(folder, f[:-3] + ".stills.json"), encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(man, dict):
            for name, e in man.items():
                if isinstance(e, dict) and isinstance(e.get("shot"), str):
                    out[e["shot"], name] = (i, f, e)
    return out


def plan(d, shots, *, rejected=None):
    """shots: rows like Studio's page state: id, status, keeper_still, end_frame_file, chain_from, stills (paths),
    check (the shot's summary verdict, optional). -> {"approve": [{shot, file, name, report}],
    "skipped": [{shot, name, why}]}, both in shot order."""
    import lgc
    rec = _records(d)
    rej = lgc.rejected_names(d) if rejected is None else set(rejected)
    order = lgc._takes_order(d)
    approve, skipped = [], []
    for s in shots or []:
        sid = s.get("id")
        if not sid or s.get("keeper_still") or s.get("status") == "cut" or s.get("chain_from") is not None:
            continue                     # approved already, cut, or its start is the previous clip's last frame
        end = os.path.basename(str(s.get("end_frame_file") or ""))
        rows = []                        # (newness, name, path, state): state KEEP, FIX, REDO, changed, unchecked
        for f in s.get("stills") or []:
            name = os.path.basename(f)
            if name == end or lgc.still_tag(name)[0] == "end" or os.path.splitext(name)[1].lower() not in lgc.IMGX:
                continue
            r = rec.get((sid, name))
            if r is None or r[2].get("verdict") not in ("KEEP", "FIX", "REDO"):
                state = "unchecked"
            else:
                try:
                    state = r[2]["verdict"] if r[2].get("sha1") == lgc._sha1(f) else "changed"
                except OSError:
                    continue
            rows.append(((order.get(name, -1), r[0] if r else -1, name), name, f, state, r[1] if r else None))
        rows.sort(key=lambda x: x[0])
        live = [x for x in rows if x[1] not in rej]
        keeps = [x for x in live if x[3] == "KEEP"]
        if keeps:
            k = keeps[-1]
            newer = [x for x in live if x[0] > k[0] and x[3] in ("unchecked", "changed")]
            if newer:
                skipped.append({"shot": sid, "name": k[1], "why": f"the check is older than a newer still ({newer[-1][1]}): check that one first"})
            else:
                approve.append({"shot": sid, "file": k[2], "name": k[1], "report": "structure/" + k[4]})
            continue
        was = [x for x in rows if rec.get((sid, x[1]), (0, 0, {}))[2].get("verdict") == "KEEP"]
        if any(x[1] in rej and x[3] == "KEEP" for x in was):
            x = [x for x in was if x[1] in rej and x[3] == "KEEP"][-1]
            skipped.append({"shot": sid, "name": x[1], "why": "you rejected the still the check kept"})
        elif any(x[3] == "changed" for x in was):
            x = [x for x in was if x[3] == "changed"][-1]
            skipped.append({"shot": sid, "name": x[1], "why": "the picture changed after its check: check it again"})
        else:
            c = s.get("check") or {}
            if c.get("verdict") == "KEEP" and not c.get("stale") and live:
                skipped.append({"shot": sid, "name": c.get("still") or "", "why": "its check has no record of the exact picture (an older check): run the stills check again"})
    return {"approve": approve, "skipped": skipped}
