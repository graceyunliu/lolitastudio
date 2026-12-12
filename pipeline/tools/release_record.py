#!/usr/bin/env python3
"""A release record for one project: what was made, what it cost, and which checks it passed (AGE-437).

Read-only. Everything comes from files the project already has:
  project.yaml   title, shape, target length, budget cap
  takes.csv      every still and take: tool, cost, and whether it was kept
  review.yaml    the approved still and kept take per shot, and any recorded override
  structure/stills-check*.md   what the stills check said about each still

It prints plain lines, grouped: made, cost, waste, checks, overrides, and what this record cannot see. It does not
judge the film and it does not write anything.

Usage: python3 pipeline/tools/release_record.py <project> [<project> ...]
"""
import csv
import os
import sys

PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PIPE, "bin"))

import judge_agreement as JA  # noqa: E402


def _load_yaml(path):
    import yaml
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def _num(text):
    try:
        return float(text or 0)
    except (TypeError, ValueError):
        return 0.0


def _rows(directory):
    """takes.csv with one row per file: a still logged as a candidate and later decided counts once, at its last state;
    its cost is the largest logged for it (a decision row often repeats the file with no cost)."""
    path = os.path.join(directory, "takes.csv")
    if not os.path.isfile(path):
        return []
    by_file = {}
    with open(path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            name = os.path.basename((r.get("file") or "").strip())
            kind = (r.get("type") or "").strip()
            if not name or kind not in ("still", "video"):
                continue
            row = by_file.setdefault(name, {"file": name, "type": kind, "shot": r.get("shot"), "tool": (r.get("tool") or "").strip(),
                                            "cost": 0.0, "credits": 0.0, "keeper": ""})
            row["cost"] = max(row["cost"], _num(r.get("cost_usd")))
            row["credits"] = max(row["credits"], _num(r.get("credits")))
            row["keeper"] = (r.get("keeper") or "").strip().lower()
    return list(by_file.values())


def _state(row):
    return "kept" if row["keeper"] == "yes" else "rejected" if row["keeper"] == "no" else "undecided"


def record(directory):
    """-> dict of plain numbers and lists; `lines()` turns it into the printed record."""
    project = (_load_yaml(os.path.join(directory, "project.yaml")).get("project") or {})
    rows = _rows(directory)
    out = {"title": project.get("title") or os.path.basename(os.path.normpath(directory)),
           "shape": project.get("aspect_ratio"), "target_seconds": project.get("target_seconds"),
           "budget": project.get("budget_cap_usd"), "made": {}, "cost": {}, "tools": {}}
    for kind in ("still", "video"):
        mine = [r for r in rows if r["type"] == kind]
        states = {s: [r for r in mine if _state(r) == s] for s in ("kept", "rejected", "undecided")}
        out["made"][kind] = {"all": len(mine), **{s: len(v) for s, v in states.items()}}
        out["cost"][kind] = {"all": round(sum(r["cost"] for r in mine), 2),
                             "kept": round(sum(r["cost"] for r in states["kept"]), 2),
                             "credits": round(sum(r["credits"] for r in mine))}
        tools = {}
        for r in mine:
            tools[r["tool"] or "unknown"] = tools.get(r["tool"] or "unknown", 0) + 1
        out["tools"][kind] = dict(sorted(tools.items(), key=lambda kv: -kv[1]))
    out["total"] = round(sum(r["cost"] for r in rows), 2)
    out["kept_total"] = round(sum(r["cost"] for r in rows if _state(r) == "kept"), 2)

    review = _load_yaml(os.path.join(directory, "review.yaml"))
    shots = next((v for v in review.values() if isinstance(v, dict)), {}) if review else {}
    out["shots"] = {"reviewed": len(shots),
                    "with_still": sum(1 for v in shots.values() if isinstance(v, dict) and v.get("keeper_still")),
                    "with_take": sum(1 for v in shots.values() if isinstance(v, dict) and v.get("keeper_clip"))}
    out["overrides"] = sorted(f"{sid}: {key}" + (f" ({val.get('reason')})" if isinstance(val, dict) and val.get("reason") else "")
                              for sid, v in shots.items() if isinstance(v, dict)
                              for key, val in v.items() if key.endswith("override") and val)

    verdicts = JA.check_verdicts(directory)
    kept_stills = sorted({v["keeper_still"] for v in shots.values() if isinstance(v, dict) and v.get("keeper_still")})
    by_verdict = {"KEEP": [], "FIX": [], "REDO": [], "not checked": []}
    for name in kept_stills:
        by_verdict[verdicts[name][0] if name in verdicts else "not checked"].append(name)
    out["checks"] = by_verdict
    return out


def _money(x):
    return f"${x:,.2f}"


def lines(rec):
    made, cost = rec["made"], rec["cost"]
    head = f"# Release record: {rec['title']}"
    facts = ", ".join(str(x) for x in (rec["shape"], f"{rec['target_seconds']} s target" if rec["target_seconds"] else None) if x)
    out = [head] + ([facts] if facts else []) + [""]

    out.append("## Made")
    for kind, word in (("still", "Stills"), ("video", "Takes")):
        m = made[kind]
        if not m["all"]:
            out.append(f"- {word}: none logged")
            continue
        tools = ", ".join(f"{n} from {t}" for t, n in rec["tools"][kind].items())
        out.append(f"- {word}: {m['all']} made, {m['kept']} kept, {m['rejected']} rejected, {m['undecided']} never decided ({tools})")
    s = rec["shots"]
    out.append(f"- Shots: {s['reviewed']} reviewed, {s['with_still']} with an approved still, {s['with_take']} with a kept take")

    out += ["", "## Cost"]
    budget = rec["budget"]
    out.append(f"- Total logged: {_money(rec['total'])}" + (f" of a {_money(float(budget))} cap" if budget else ""))
    for kind, word in (("still", "Stills"), ("video", "Takes")):
        c, m = cost[kind], made[kind]
        if not m["all"]:
            continue
        per = f"; {_money(c['all'] / m['kept'])} per kept one" if m["kept"] else ""
        credits = f"; {c['credits']:,} Dreamina credits" if c["credits"] else ""
        out.append(f"- {word}: {_money(c['all'])}{per}{credits}")
    if rec["total"]:
        spent_elsewhere = rec["total"] - rec["kept_total"]
        out.append(f"- Spent on work that was not kept: {_money(spent_elsewhere)} ({spent_elsewhere / rec['total']:.0%} of the total)")

    out += ["", "## Checks on the approved stills"]
    c = rec["checks"]
    n = sum(len(v) for v in c.values())
    if not n:
        out.append("- No approved still on record")
    else:
        out.append(f"- {len(c['KEEP'])} of {n} approved stills had a KEEP from the stills check")
        for verdict in ("FIX", "REDO"):
            if c[verdict]:
                out.append(f"- Approved although the check said {verdict}: " + ", ".join(c[verdict]))
        if c["not checked"]:
            out.append("- Approved with no check verdict on record: " + ", ".join(c["not checked"]))

    out += ["", "## Overrides on record"]
    out += [f"- {line}" for line in rec["overrides"]] or ["- None recorded"]

    out += ["", "## What this record cannot see",
            "- Claude usage by the seats (planning, checks, reviews): it is not in the take log",
            "- Take reviews and the final-cut lock: they live in task records and edit files this tool does not read yet",
            "- Whether the film is good: this is a record of work and checks, not a judgment"]
    return out


def write_record(directory, name=None):
    """Write release/release-record.md for a project: the record plus how often the stills check agreed with Grace
    (AGE-437, AGE-431). Called when a cut is locked. Returns the file path."""
    import studio_files
    rec = record(directory)
    text = lines(rec) + [""] + JA.report("How often the stills check and Grace agreed", JA.agreement(directory))
    path = os.path.join(directory, "release", "release-record.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    studio_files.write_text(path, "\n".join(text) + "\n")
    return path


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__.strip().splitlines()[-1])
        return 2
    for i, name in enumerate(argv):
        directory = name if os.path.isdir(name) else os.path.join(PIPE, "projects", name)
        if not os.path.isdir(directory):
            print(f"No project folder: {name}")
            return 1
        print(("\n" if i else "") + "\n".join(lines(record(directory))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
