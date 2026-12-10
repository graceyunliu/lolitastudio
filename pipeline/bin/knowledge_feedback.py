"""Durable, attributable evidence for Studio's supervised taste loop."""
from __future__ import annotations

import datetime
import json
import os

import yaml

from studio_files import append_jsonl


def _project_dir(project, pipe):
    return str(project) if os.path.isabs(str(project)) else os.path.join(pipe, "projects", str(project))


def _project_id(project):
    return os.path.basename(os.path.normpath(str(project)))


def _read_yaml(path):
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def _used_sources(directory):
    provenance = _read_yaml(os.path.join(directory, "source", "source-provenance.yaml"))
    return sorted({str(row.get("path")) for row in provenance.get("used") or [] if row.get("path")})


def record(project, event, *, task=None, capability=None, sources=None, detail=None, pipe):
    """Append one decision event. Loading or retrieving knowledge is never evidence."""
    directory = _project_dir(project, pipe)
    paths = sorted(set(sources if sources is not None else _used_sources(directory)))
    if not paths:
        return None
    row = {
        "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "project": _project_id(project),
        "event": str(event),
        "sources": paths,
    }
    if task:
        row["task"] = str(task)
    if capability:
        row["capability"] = str(capability)
    if detail:
        row["detail"] = str(detail)[:1000]
    prior = events(project, pipe)
    signature = {key: row.get(key) for key in ("event", "task", "capability", "sources", "detail")}
    if prior and {key: prior[-1].get(key) for key in signature} == signature:
        return prior[-1]
    append_jsonl(os.path.join(directory, "learning", "knowledge-feedback.jsonl"), row)
    return row


def events(project, pipe):
    path = os.path.join(_project_dir(project, pipe), "learning", "knowledge-feedback.jsonl")
    rows = []
    if os.path.isfile(path):
        for line in open(path, encoding="utf-8"):
            try:
                row = json.loads(line)
                if isinstance(row, dict):
                    rows.append(row)
            except ValueError:
                continue
    return rows


def project_health(project, pipe):
    """Small UI summary; canonical lifecycle changes remain separately approved."""
    rows = events(project, pipe)
    selected = next((row for row in reversed(rows) if row.get("event") == "selected"), None)
    sources = list((selected or {}).get("sources") or [])
    survived = []
    for row in rows:
        if row.get("event") == "survived" and row.get("capability") not in survived:
            survived.append(row.get("capability"))
    return {
        "sources": sources,
        "source_count": len(sources),
        "survived": survived,
        "latest_event": rows[-1].get("event") if rows else None,
        "event_count": len(rows),
    }


def recent_picked_sources(project, pipe, count=3):
    """Library items behind the story direction Grace picked in her last `count` projects (Dec 10, no repeats).
    Projects count in the order their direction was picked; projects with no pick don't use a slot. A project in
    the same series (same universe) as this one is exempt and does not use a slot: Studio looks back to the last `count`
    projects outside the series (Grace, Dec 10). -> (paths, [project ids])"""
    directory = _project_dir(project, pipe)
    me = os.path.basename(os.path.normpath(directory))
    def universe(d):
        cfg = _read_yaml(os.path.join(d, "project.yaml"))
        value = (cfg.get("project") or cfg).get("universe")
        return str(value).strip() if value else ""
    mine = universe(directory)
    root = os.path.join(pipe, "projects")
    picks = []
    for name in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        other = os.path.join(root, name)
        if name == me or name.startswith(("_", ".")) or not os.path.isfile(os.path.join(other, "project.yaml")):
            continue
        chosen = [row for row in events(other, pipe) if row.get("event") == "selected" and row.get("capability") == "develop_source"]
        if chosen:
            picks.append((chosen[-1].get("at") or "", name, other, chosen[-1].get("sources") or []))
    picks.sort(reverse=True)
    paths, used = set(), []
    for _at, name, other, sources in picks:
        if mine and universe(other) == mine:
            continue
        if len(used) == count:
            break
        paths.update(sources)
        used.append(name)
    return sorted(paths), used


def aggregate(pipe):
    """Aggregate observed evidence without mutating the lifecycle registry."""
    projects = os.path.join(pipe, "projects")
    by_source = {}
    if os.path.isdir(projects):
        for project in sorted(os.listdir(projects)):
            directory = os.path.join(projects, project)
            if not os.path.isdir(directory):
                continue
            for row in events(directory, pipe):
                for source in row.get("sources") or []:
                    item = by_source.setdefault(source, {"source": source, "projects": set(), "selected": 0, "survived": 0, "released": 0})
                    item["projects"].add(project)
                    if row.get("event") in ("selected", "survived", "released"):
                        item[row["event"]] += 1
    return [{**row, "projects": sorted(row["projects"])} for row in by_source.values()]
