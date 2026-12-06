"""Approve an evidence-based test, then measure the published project's result."""
import datetime as dt
import hashlib
import re
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

import audience_jobs


NY = ZoneInfo("America/New_York")
TEXT = ("change", "metric", "bar_reason")


def today():
    return dt.datetime.now(NY).date()


def line(value, limit=500):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"Enter a short value (up to {limit} characters) for each field.")
    return " ".join(value.split())


def whole(value, lo=0):
    if type(value) is int and lo <= value <= 10**12:
        return value
    raise ValueError(f"Enter a whole number of at least {lo}.")


def proposal(root, idea, reading):
    if not isinstance(reading, str):
        raise ValueError("Choose a saved reading.")
    job = next((job for job in audience_jobs.all_jobs(root)
                if job["id"] == reading and job["idea"] == idea and job["state"] == "ready"), None)
    if not job:
        raise ValueError("That reading is unavailable on this idea.")
    return job


def approve(root, idea, reading, edits, replaces):
    job = proposal(root, idea["id"], reading)
    base = (job.get("reading") or {}).get("test")
    if not base or not any(t["name"] == base.get("theme") for t in job["reading"].get("themes") or []):
        raise ValueError("This reading does not have an evidence-backed test to approve.")
    changes = edits if isinstance(edits, dict) else {}
    data = {**base, **{k: changes[k] for k in (*TEXT, "bar", "views_floor", "read_day") if k in changes}}
    bar = data["bar"]
    if type(bar) not in (int, float) or not 0 < bar <= 10**12:
        raise ValueError("Enter a positive target count.")
    days = whole(data["read_day"], 1)
    if days > 365:
        raise ValueError("Choose a read day within one year of release.")
    live = idea.get("test") or {}
    if replaces != live.get("id"):
        raise ValueError("Confirm which current test this replaces.")
    fields = {k: line(data[k]) for k in TEXT}
    ident = hashlib.sha256(repr((idea["id"], reading, fields, bar, days, data["views_floor"])).encode()).hexdigest()[:20]
    return {"id": ident, "from_reading": reading, "source_post": job["post_url"],
            "theme": line(base["theme"]), **fields, "bar": bar, "read_day": days,
            "views_floor": whole(data["views_floor"], 1), "approved_on": today().isoformat()}


def describe_angle(job):
    themes = job["reading"].get("themes") or []
    if not themes:
        return ""
    test = job["reading"].get("test") or {}
    return test.get("change") or themes[0]["ask"]


def _date(value):
    try:
        if type(value) is dt.date:
            return value
        if not isinstance(value, str):
            return None
        return dt.date.fromisoformat(value)
    except ValueError:
        return None


def project_state(p, as_of=None):
    test = p.get("test")
    required = {"id", "change", "metric", "theme", "bar", "views_floor", "read_day"}
    if not isinstance(test, dict) or not required <= test.keys() or not test["id"]:
        return None
    if type(test["read_day"]) is not int or not 1 <= test["read_day"] <= 365:
        return None
    as_of = as_of or today()
    release = p.get("release")
    release = release if isinstance(release, dict) else {}
    released = _date(test.get("released")) or _date(release.get("posted_on"))
    due = released + dt.timedelta(days=test["read_day"]) if released else None
    state = "recorded" if test.get("result") else "ready" if due and as_of >= due else "scheduled" if due else "awaiting_release"
    return {**test, "released": released.isoformat() if released else None,
            "due_on": due.isoformat() if due else None, "state": state,
            "unseen": state == "ready" and test.get("seen_due") != due.isoformat()}


def update_project(p, body, as_of=None):
    as_of = as_of or today()
    current = project_state(p, as_of)
    if not current or body.get("id") != current["id"]:
        raise ValueError("This project does not have that audience test.")
    updated = dict(p["test"])
    action = body.get("action")
    if action == "released":
        released = _date(body.get("released"))
        if not released or released > as_of:
            raise ValueError("Enter a publication date up to today.")
        if current["state"] == "recorded":
            raise ValueError("The publication date is locked with the recorded result.")
        updated.update(released=released.isoformat(), seen_due=None)
    elif action == "seen":
        if current["state"] == "ready":
            updated["seen_due"] = current["due_on"]
    elif action == "result":
        if not current["due_on"] or as_of < dt.date.fromisoformat(current["due_on"]):
            raise ValueError("Record the result on or after the read day.")
        count, views = whole(body.get("count")), whole(body.get("views"))
        if views < current["views_floor"]:
            outcome = "no_read"
        else:
            outcome = "pass" if count >= current["bar"] else "fail"
        updated["result"] = {"count": count, "views": views, "verdict": outcome,
                             "source": "manual", "recorded_on": as_of.isoformat()}
    else:
        raise ValueError("Choose a release date or record a result.")
    return updated


def write_project(path, test):
    """Update only the top-level test block, preserving project annotations."""
    path = Path(path)
    original = path.read_text(encoding="utf-8")
    block = yaml.safe_dump({"test": test}, sort_keys=False, allow_unicode=True)
    pattern = r"(?m)^test:[^\n]*\n(?:^[ \t]+[^\n]*\n)*"
    text, n = re.subn(pattern, lambda _: block, original, count=1)
    audience_jobs.atomic_text(path, text if n else original.rstrip() + "\n\n" + block)


def pin_text(test):
    return (f"Audience Check test approved for this project.\n\n"
            f"Audience request: {test['theme']}\n"
            f"Test one change: {test['change']}\n"
            f"Measure {test['metric']}. Pass at {test['bar']} or more, with at least "
            f"{test['views_floor']} views on day {test['read_day']} after publication.\n"
            f"Reason for the target: {test['bar_reason']}\n"
            f"Source post: {test['source_post']}")
