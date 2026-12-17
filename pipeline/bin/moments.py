"""Weekly moments, the store (AGE-452). Spec: docs/specs/weekly-moments-2026-12-10/tech-spec.md sections 2 and 6.

One entry per moment, kept across weeks in demand_research/moments/moments.yaml (gitignored). Each weekly report.json
from the miner adds a week to a moment: its support and up to three sample comments. A moment is shown only once it
clears the evidence bar; under it, support is counted quietly. Grace decides with one tap (Make this, Later, Not for me)
and every decision records who made it. Sample text older than 30 days is deleted (YouTube API policy); likes, dates,
links and counts stay.

Matching a new want to an earlier moment or to a Video idea is a separate step (AGE-453). `add_report` takes its answer
as `matches` ({index in report.moments: "same_as:M003" | "idea:V07" | "dismissed:M002" | "new"}); without it every
moment in the report is new, except one whose title equals an open moment's title.
"""
import datetime
import os
import sys

import yaml

PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio_files  # noqa: E402

HOME = os.path.join(PIPE, "demand_research", "moments")
MIN_PEOPLE = 3           # the evidence bar, as in the Audience check
KEEP_DAYS = 30           # sample text is deleted after this
STATES = ("building_up", "shown", "later", "dismissed", "picked", "matched_idea")
DISMISS_REASONS = ("Not my style", "Too big for AI", "Seen it everywhere", "Just not feeling it")
DECISIONS = {"make": "picked", "later": "later", "dismiss": "dismissed"}


def _now(now=None):
    return (now or datetime.datetime.now(datetime.timezone.utc)).isoformat(timespec="seconds")


def _path(home, name):
    return os.path.join(home or HOME, name)


def load(home=None):
    path = _path(home, "moments.yaml")
    if not os.path.isfile(path):
        return {"moments": []}
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {"moments": []}


def save(doc, home=None):
    os.makedirs(home or HOME, exist_ok=True)
    studio_files.write_yaml(_path(home, "moments.yaml"), doc)


def _next_id(doc):
    nums = [int(m["id"][1:]) for m in doc["moments"] if str(m.get("id", "")).startswith("M") and m["id"][1:].isdigit()]
    return f"M{max(nums, default=0) + 1:03d}"


def clears_bar(m):
    """At least MIN_PEOPLE commenters across weeks, and at least one sample among its run's 20 most liked."""
    if m.get("support_total", 0) < MIN_PEOPLE:
        return False
    for week in m.get("weeks") or []:
        top = week.get("top20_likes")
        for s in week.get("samples") or []:
            if top is None or (s.get("likes") or 0) >= top:
                return True
    return False


def _refresh(m):
    m["support_total"] = sum(int(w.get("support") or 0) for w in m.get("weeks") or [])
    if m["state"] == "building_up" and clears_bar(m):
        m["state"] = "shown"
    return m


def add_report(report, matches=None, home=None, now=None):
    """Merge one weekly report. Idempotent on the run date. -> {"added": [ids], "updated": [ids], "ideas": {idea: n}}"""
    doc = load(home)
    run = (report.get("run") or {})
    run_date = str(run.get("date") or "")
    if not run_date:
        raise ValueError("the report has no run date")
    # a run with no moments leaves no week behind, so the run file counts too (code review, Dec 16)
    if run_date in {w.get("run_date") for m in doc["moments"] for w in m.get("weeks") or []} \
            or os.path.isfile(os.path.join(_path(home, "runs"), f"{run_date}.yaml")):
        return {"added": [], "updated": [], "ideas": {}, "skipped": f"run {run_date} already read"}
    stamp = _now(now)
    by_id = {m["id"]: m for m in doc["moments"]}
    by_title = {m["title"]: m for m in doc["moments"] if m["state"] not in ("dismissed",)}
    out = {"added": [], "updated": [], "ideas": {}}
    for i, rm in enumerate(report.get("moments") or []):
        week = {"run_date": run_date, "support": int(rm.get("support") or 0), "top20_likes": run.get("top20_likes"),
                "samples": [{k: s.get(k) for k in ("text", "likes", "date", "video", "url")} for s in (rm.get("samples") or [])[:3]],
                "fetched_at": stamp}
        kind, _, ref = str((matches or {}).get(i, "new")).partition(":")
        m = by_id.get(ref) if kind in ("same_as", "dismissed") else None
        if kind == "new" and rm.get("title") in by_title:
            m = by_title[rm["title"]]
        if m is None:
            m = {"id": _next_id(doc), "state": "building_up", "weeks": [], "idea_id": None,
                 "dismiss_reason": "", "decided_by": None, "decided_at": None, "later_new_support": False}
            if kind == "idea":
                m.update(state="matched_idea", idea_id=ref)
            doc["moments"].append(m)
            by_id[m["id"]] = m
            out["added"].append(m["id"])
        else:
            out["updated"].append(m["id"])
        for key in ("title", "want", "angle", "lane", "tag", "tag_note", "ai_note"):
            if rm.get(key):
                m[key] = rm[key]
        m["weeks"].append(week)
        if m["state"] == "later" and week["support"] > 0:
            m["later_new_support"] = run_date          # back under New for this week only
        if m["state"] == "matched_idea" and m.get("idea_id"):
            out["ideas"][m["idea_id"]] = out["ideas"].get(m["idea_id"], 0) + week["support"]
        _refresh(m)
    runs = {"run": run, "summary": report.get("summary", ""), "cant_make": report.get("cant_make") or [],
            "videos": report.get("videos") or [], "fetched_at": stamp}
    os.makedirs(_path(home, "runs"), exist_ok=True)
    studio_files.write_yaml(os.path.join(_path(home, "runs"), f"{run_date}.yaml"), runs)
    cleanup(doc, home, now)
    save(doc, home)
    return out


def cleanup(doc=None, home=None, now=None):
    """Delete sample text older than KEEP_DAYS, and old runs' per-video comment counts. Likes, dates, links stay."""
    own = doc is None
    doc = load(home) if own else doc
    limit = (now or datetime.datetime.now(datetime.timezone.utc)) - datetime.timedelta(days=KEEP_DAYS)
    gone = 0
    for m in doc["moments"]:
        for w in m.get("weeks") or []:
            when = datetime.datetime.fromisoformat(w["fetched_at"])
            if when < limit:
                for s in w.get("samples") or []:
                    if s.get("text"):
                        s["text"] = None
                        gone += 1
    rdir = _path(home, "runs")
    if os.path.isdir(rdir):
        for name in sorted(os.listdir(rdir)):
            path = os.path.join(rdir, name)
            with open(path, encoding="utf-8") as fh:
                run = yaml.safe_load(fh) or {}
            if run.get("fetched_at") and datetime.datetime.fromisoformat(run["fetched_at"]) < limit and any("new_comments" in v for v in run.get("videos") or []):
                run["videos"] = [{k: v for k, v in row.items() if k != "new_comments"} for row in run["videos"]]
                studio_files.write_yaml(path, run)
    if own:
        save(doc, home)
    return gone


def decide(moment_id, decision, who, reason="", home=None, now=None):
    """make, later or dismiss. `who` is required: Grace in the UI, or the script or agent that decided."""
    if decision not in DECISIONS:
        return {"ok": False, "msg": f"unknown decision {decision}"}
    if not who:
        return {"ok": False, "msg": "a decision records who made it"}
    if decision == "dismiss" and reason and reason not in DISMISS_REASONS:
        return {"ok": False, "msg": "unknown reason"}
    doc = load(home)
    m = next((x for x in doc["moments"] if x["id"] == moment_id), None)
    if not m:
        return {"ok": False, "msg": "no such moment"}
    m.update(state=DECISIONS[decision], decided_by=who, decided_at=_now(now), later_new_support=False,
             dismiss_reason=reason if decision == "dismiss" else "")
    save(doc, home)
    return {"ok": True, "state": m["state"]}


def _label(m):
    weeks = [w for w in m.get("weeks") or [] if w.get("support")]
    run = len(weeks)
    return "new" if run <= 1 else f"Seen {run} weeks"


def rows(filter="new", home=None):
    """The Weekly moments list. new: shown and undecided, or a Later with new support in the latest run."""
    doc = load(home)
    latest = max((w["run_date"] for m in doc["moments"] for w in m.get("weeks") or []), default=None)
    out = []
    for m in doc["moments"]:
        is_new = m["state"] == "shown" or (m["state"] == "later" and m.get("later_new_support") == latest)
        keep = {"new": is_new, "later": m["state"] == "later", "making": m["state"] == "picked",
                "dismissed": m["state"] == "dismissed", "all": m["state"] != "building_up"}.get(filter, False)
        if keep:
            out.append({**{k: m.get(k) for k in ("id", "title", "want", "angle", "lane", "tag", "state", "idea_id", "dismiss_reason",
                                                 "decided_by", "decided_at")},
                        "people": m.get("support_total", 0), "label": _label(m),
                        "trend": [w.get("support", 0) for w in (m.get("weeks") or [])[-6:]]})
    return sorted(out, key=lambda r: -r["people"])
