"""The end-of-production debrief (AGE-418): pick-based questions written from this film's own decisions, answers turned
into proposed kb lines, and nothing filed until Grace approves each one.

State lives in <project>/debrief/debrief.yaml. Grace never types: a skipped question is not a yes or a no.
Approved lines are appended to kb/shenmei/debrief-picks.md (one line each, with the film and her picks as the reason).
"""
import csv
import datetime
import os
import re
import sys

import yaml

PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio_files  # noqa: E402

PICKS_FILE = os.path.join(os.path.dirname(PIPE), "kb", "shenmei", "debrief-picks.md")
CAUSES = {"input_still": "the start still", "prompt_abstract": "the prompt was too abstract", "rule_conflict": "rules that clashed",
          "model_limit": "what the model can't do", "reference_copied": "the reference was copied", "sound_picture_conflict": "sound against picture",
          "other": "other"}
CRAFT = (("camera_move", "Camera move"), ("framing", "Framing"), ("emotion", "Emotion"), ("transition_out", "Transition"))


def _dir(project):
    return str(project) if os.path.isabs(str(project)) else os.path.join(PIPE, "projects", str(project))


def _yaml(path):
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def _short(text, n=60):
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    return text if len(text) <= n else text[:n - 1] + "…"


def _shots(directory):
    doc = _yaml(os.path.join(directory, "shots.yaml"))
    return {str(s.get("id")): s for s in (doc.get("shots") or []) if isinstance(s, dict) and s.get("id")}


def _kept_and_tries(directory):
    """-> (shots with a kept take or still, in file order; how many files were made for each shot)"""
    review = _yaml(os.path.join(directory, "review.yaml"))
    rows = next((v for v in review.values() if isinstance(v, dict)), {}) if review else {}
    # a finished film is judged by its kept takes; approved stills stand in only when no take was kept (Dec 16)
    clips = [sid for sid, v in rows.items() if isinstance(v, dict) and v.get("keeper_clip")]
    kept = clips or [sid for sid, v in rows.items() if isinstance(v, dict) and v.get("keeper_still")]
    made = {}
    path = os.path.join(directory, "takes.csv")
    if os.path.isfile(path):
        with open(path, encoding="utf-8", newline="") as fh:
            files = {}
            for r in csv.DictReader(fh):
                if (r.get("shot") or "").strip() and (r.get("file") or "").strip():
                    files[(r["shot"].strip(), os.path.basename(r["file"].strip()))] = 1
            for shot, _f in files:
                made[shot] = made.get(shot, 0) + 1
    return kept, made


def _groups(directory):
    doc = _yaml(os.path.join(directory, "groups.yaml"))
    return {str(g.get("id")): g for g in (doc.get("groups") or []) if isinstance(g, dict) and g.get("id")}


def questions(project):
    """Three questions, two to four options each, all multi-select. Every option names the shot or beat it is about.
    Beat films (Dec 16, review): a kept beat take is labelled by the beat's title, and its shots' camera, framing,
    emotion and transitions count for it."""
    directory = _dir(project)
    shots, groups = _shots(directory), _groups(directory)
    kept, made = _kept_and_tries(directory)

    def label(kid):
        if kid in groups:
            g = groups[kid]
            return f"{kid}: {_short(g.get('title') or g.get('story_purpose') or ', '.join(g.get('shots') or []))}"
        row = shots.get(kid, {})
        return f"{kid}: {_short(row.get('subject_action') or row.get('beat') or row.get('framing'))}"

    def shot_rows(kid):
        if kid in groups:
            return [shots[s] for s in groups[kid].get("shots") or [] if s in shots]
        return [shots[kid]] if kid in shots else []

    out = []
    keep_opts = [{"id": f"keep:{kid}", "shot": kid, "label": label(kid)} for kid in kept[:4] if kid in shots or kid in groups]
    if len(keep_opts) >= 2:
        out.append({"id": "reuse", "prompt": "Which shots would you keep for the next film?", "multi": True, "options": keep_opts})
    counts = {}
    for kid in kept:
        for row in shot_rows(kid):
            for field, name in CRAFT:
                value = str(row.get(field) or "").strip()
                if value:
                    ids = counts.setdefault((field, name, value), [])
                    if kid not in ids:
                        ids.append(kid)
    ranked = sorted(counts.items(), key=lambda kv: (-len(kv[1]), kv[0][2]))[:4]
    if len(ranked) >= 2:
        out.append({"id": "worked", "prompt": "What carried this film?", "multi": True,
                    "options": [{"id": f"worked:{f}:{v}", "shot": ids[0], "label": f"{name}: {_short(v, 40)} ({', '.join(ids[:3])})"}
                                for (f, name, v), ids in ranked]})
    retried = sorted(((n, kid) for kid, n in made.items() if (kid in shots or kid in groups) and n >= 3), reverse=True)[:4]
    if len(retried) >= 2:
        out.append({"id": "avoid", "prompt": "Which choice would you not repeat?", "multi": True,
                    "options": [{"id": f"avoid:{kid}", "shot": kid, "label": f"{label(kid)} ({n} files made before it was settled)"} for n, kid in retried]})
    return out


def open_debrief(project):
    """Start (or return) the debrief for a project. Called when a cut is locked; never raises."""
    directory = _dir(project)
    path = os.path.join(directory, "debrief", "debrief.yaml")
    doc = _yaml(path)
    if doc.get("questions"):
        return doc
    qs = questions(project)
    if not qs:
        return {}
    doc = {"project": os.path.basename(os.path.normpath(directory)), "opened": datetime.datetime.now().isoformat(timespec="minutes"),
           "questions": qs, "answers": {}, "proposals": []}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    studio_files.write_yaml(path, doc)
    return doc


def _proposal_for(doc, option):
    kind, _, rest = option["id"].partition(":")
    film = doc["project"]
    if kind == "keep":
        return "tested", f"Shot kept for reuse in {film}: {option['label']}"
    if kind == "worked":
        return "taste_for", f"What carried {film}: {option['label']}"
    return "taste_against", f"Not to repeat from {film}: {option['label']}"


def answer(project, picks):
    """picks: {question id: [option ids]}. A question left out or empty is skipped, which is not a no. Replaces earlier answers
    and any proposal still pending; decided proposals stay."""
    directory = _dir(project)
    path = os.path.join(directory, "debrief", "debrief.yaml")
    doc = _yaml(path)
    if not doc.get("questions"):
        return {"ok": False, "msg": "no debrief is open for this project"}
    by_q = {q["id"]: {o["id"]: o for o in q["options"]} for q in doc["questions"]}
    picked = {qid: [o for o in ids if o in by_q[qid]] for qid, ids in (picks or {}).items() if qid in by_q}
    doc["answers"] = {qid: ids for qid, ids in picked.items() if ids}
    decided = [p for p in doc.get("proposals") or [] if p.get("status") != "pending"]
    fresh = []
    # ids never repeat: a dropped pending p2 between decided p1 and p3 must not make a second p3 (code review, Dec 16)
    taken = max([int(p["id"][1:]) for p in decided if str(p.get("id", ""))[1:].isdigit()] + [0])
    for qid, ids in doc["answers"].items():
        for oid in ids:
            option = by_q[qid][oid]
            kind, text = _proposal_for(doc, option)
            if any(p["text"] == text for p in decided):
                continue
            fresh.append({"id": f"p{taken + len(fresh) + 1}", "kind": kind, "text": text, "why": f"Grace picked this at the debrief ({qid})",
                          "shot": option["shot"], "status": "pending"})
    doc["proposals"] = decided + fresh
    studio_files.write_yaml(path, doc)
    return {"ok": True, "proposals": fresh}


def decide(project, proposal_id, approve, who=None):
    """One tap. Approving appends one line to kb/shenmei/debrief-picks.md; rejecting changes nothing."""
    directory = _dir(project)
    path = os.path.join(directory, "debrief", "debrief.yaml")
    doc = _yaml(path)
    for p in doc.get("proposals") or []:
        if p["id"] == proposal_id:
            if p.get("status") != "pending":
                return {"ok": False, "msg": f"already {p['status']}"}
            p["status"] = "approved" if approve else "rejected"
            p["decided"] = datetime.datetime.now().isoformat(timespec="minutes")
            if who:
                p["by"] = who
            if approve:
                line = f"- {p['decided'][:10]} [{p['kind']}] {p['text']} ({p['why']})\n"
                old = open(PICKS_FILE, encoding="utf-8").read() if os.path.isfile(PICKS_FILE) else "# Picks from the end-of-film debrief\n\nEach line was approved by Grace with one tap.\n\n"
                studio_files.write_text(PICKS_FILE, old + line)
            studio_files.write_yaml(path, doc)
            return {"ok": True, "status": p["status"]}
    return {"ok": False, "msg": "no such proposal"}


def log_signal(project, kind, **fields):
    """A choice Grace made that no file keeps yet (a story direction picked over others, an edit version kept or undone).
    Soft evidence: shown in the debrief, never written to the kb by itself (AGE-418 part 3)."""
    directory = _dir(project)
    row = {"at": datetime.datetime.now().isoformat(timespec="seconds"), "kind": kind, **fields}
    os.makedirs(os.path.join(directory, "learning"), exist_ok=True)
    studio_files.append_jsonl(os.path.join(directory, "learning", "signals.jsonl"), row)
    return row


def _signal_rows(directory):
    path = os.path.join(directory, "learning", "signals.jsonl")
    if not os.path.isfile(path):
        return []
    import json
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    return out


def signals(project):
    """Plain lines about what Grace kept, rejected and picked in this film, from the takes log and the signals log."""
    directory = _dir(project)
    lines = []
    path = os.path.join(directory, "takes.csv")
    if os.path.isfile(path):
        last = {}
        with open(path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                name = os.path.basename((r.get("file") or "").strip())
                if name and (r.get("type") or "") in ("still", "video"):
                    last[name] = r
        for kind, word in (("video", "takes"), ("still", "stills")):
            rows = [r for r in last.values() if r.get("type") == kind]
            kept = sum(1 for r in rows if (r.get("keeper") or "").strip().lower() in ("yes", "true", "1", "kept"))
            gone = [r for r in rows if (r.get("keeper") or "").strip().lower() in ("no", "rejected", "false")]
            if kept or gone:
                lines.append(f"You kept {kept} {word} and rejected {len(gone)} of {len(rows)} made.")
            causes = {}
            for r in gone:            # the one-tap causes (AGE-461); older free-text reasons count as her own notes
                text = (r.get("failure_reasons") or "").strip()
                if not text:
                    continue
                cause = CAUSES.get(text.split(":", 1)[0].strip(), "your own notes")
                causes[cause] = causes.get(cause, 0) + 1
            if causes:
                lines.append(f"Why {word} were rejected: " + ", ".join(f"{c} {n}" for c, n in sorted(causes.items(), key=lambda kv: -kv[1])) + ".")
    for row in _signal_rows(directory):
        if row.get("kind") == "direction":
            passed = row.get("passed") or []
            lines.append(f"Story: you picked \"{row.get('picked')}\"" + (f" over " + ", ".join(f'"{x}"' for x in passed) if passed else "")
                         + (" and added a remix note." if row.get("remix") else "."))
        elif row.get("kind") == "edit_version":
            if row.get("action") == "approve":
                lines.append(f"Edit: you approved version {row.get('round', 0) + 1}.")
            elif row.get("previous") is not None and row.get("round") is not None and row["round"] < row["previous"]:
                lines.append(f"Edit: you went back from version {row['previous'] + 1} to version {row['round'] + 1}.")
            else:
                lines.append(f"Edit: you kept version {row.get('round', 0) + 1}.")
    return lines


def state(project):
    doc = _yaml(os.path.join(_dir(project), "debrief", "debrief.yaml"))
    if doc:
        doc["signals"] = signals(project)
    return doc
