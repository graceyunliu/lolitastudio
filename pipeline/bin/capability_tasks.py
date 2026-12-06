#!/usr/bin/env python3
"""Shared durable task records and knowledge-pack resolution for Studio capabilities.

This module is deliberately executor-neutral. A task is prepared before a model,
provider or deterministic script runs, and completed only after its artifact passes
validation. Events live in each project so restarts do not erase task history.
"""
import datetime
import hashlib
import json
import os
import uuid

import yaml


PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(PIPE)


class CapabilityTaskError(ValueError):
    pass


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def catalog(pipe=PIPE):
    return (_load(os.path.join(pipe, "rules", "capabilities.yaml")).get("capabilities") or {})


def packs(pipe=PIPE):
    return (_load(os.path.join(pipe, "rules", "knowledge-packs.yaml")).get("packs") or {})


def project_dir(project, pipe=PIPE):
    path = project if os.path.isabs(str(project)) else os.path.join(pipe, "projects", str(project))
    if not os.path.isfile(os.path.join(path, "project.yaml")):
        raise CapabilityTaskError(f"project not found: {project}")
    return path


def project_modules(directory):
    data = _load(os.path.join(directory, "project.yaml"))
    return set((data.get("project") or data).get("modules") or [])


def select_pack(capability, directory, model=None, pipe=PIPE):
    cap = catalog(pipe).get(capability)
    if not cap:
        raise CapabilityTaskError(f"unknown capability: {capability}")
    by_model = cap.get("knowledge_pack_by_model") or {}
    if by_model:
        key = str(model or "").lower()
        if "fight" in project_modules(directory) and key.startswith("seedance"):
            return by_model.get("seedance_fight")
        for prefix, name in by_model.items():
            if prefix != "seedance_fight" and key.startswith(prefix):
                return name
        raise CapabilityTaskError(f"{capability} has no knowledge pack for model {model!r}")
    name = cap.get("knowledge_pack")
    if not name:
        raise CapabilityTaskError(f"{capability} has no knowledge pack")
    return name


def _merge_pack(name, all_packs, seen=None):
    seen = set(seen or ())
    if name in seen:
        raise CapabilityTaskError(f"knowledge-pack cycle: {name}")
    row = all_packs.get(name)
    if not row:
        raise CapabilityTaskError(f"unknown knowledge pack: {name}")
    base = {"required": [], "project_inputs": [], "optional_project_inputs": [], "conditional": {}}
    if row.get("extends"):
        base = _merge_pack(row["extends"], all_packs, seen | {name})
    for key in ("required", "project_inputs", "optional_project_inputs"):
        base[key] = list(dict.fromkeys((base.get(key) or []) + (row.get(key) or [])))
    cond = dict(base.get("conditional") or {})
    for key, values in (row.get("conditional") or {}).items():
        cond[key] = list(dict.fromkeys((cond.get(key) or []) + (values or [])))
    base["conditional"] = cond
    return base


def _resolve_path(source, directory, root):
    return os.path.join(root, source) if source.startswith(("kb/", "pipeline/")) else os.path.join(directory, source)


def _files(path):
    if os.path.isfile(path):
        return [path]
    if os.path.isdir(path):
        out = []
        for base, dirs, names in os.walk(path):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            out += [os.path.join(base, n) for n in sorted(names) if not n.startswith(".")]
        return out
    return []


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_pack(name, project, pipe=PIPE):
    directory = project_dir(project, pipe)
    root = os.path.dirname(pipe)
    merged = _merge_pack(name, packs(pipe))
    required_sources = list(merged["required"]) + list(merged["project_inputs"])
    optional_sources = list(merged.get("optional_project_inputs") or [])
    sources = required_sources + optional_sources
    for module in sorted(project_modules(directory)):
        sources += (merged.get("conditional") or {}).get(module, [])
    rows, missing = [], []
    for source in dict.fromkeys(sources):
        path = _resolve_path(source, directory, root)
        found = _files(path)
        if not found and source in required_sources:
            missing.append(source)
            continue
        rows.extend({"source": source, "path": os.path.relpath(f, root), "sha256": _sha(f)} for f in found)
    digest = hashlib.sha256("\n".join(f"{x['path']}:{x['sha256']}" for x in rows).encode()).hexdigest()
    return {"name": name, "sources": rows, "missing": missing, "digest": digest}


def _events_path(directory):
    return os.path.join(directory, "tasks.jsonl")


def append_event(directory, event):
    event = dict(event)
    event.setdefault("at", datetime.datetime.now().astimezone().isoformat(timespec="seconds"))
    with open(_events_path(directory), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
    return event


def prepare(project, capability, scope=None, inputs=None, model=None, runner=None, pipe=PIPE):
    directory = project_dir(project, pipe)
    cap = catalog(pipe).get(capability)
    if not cap:
        raise CapabilityTaskError(f"unknown capability: {capability}")
    pack_name = select_pack(capability, directory, model=model, pipe=pipe)
    pack = resolve_pack(pack_name, directory, pipe=pipe)
    if pack["missing"]:
        raise CapabilityTaskError("missing knowledge-pack inputs: " + ", ".join(pack["missing"]))
    task_id = "task_" + uuid.uuid4().hex[:12]
    task_dir = os.path.join(directory, "tasks", task_id)
    os.makedirs(task_dir, exist_ok=False)
    record = {
        "id": task_id,
        "capability": capability,
        "status": "prepared",
        "scope": scope or {},
        "inputs": inputs or {},
        "owner": cap.get("owner"),
        "runner": runner,
        "model": model,
        "knowledge_pack": pack,
        "artifact_dir": os.path.relpath(task_dir, directory),
    }
    with open(os.path.join(task_dir, "task.yaml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump(record, fh, allow_unicode=True, sort_keys=False)
    append_event(directory, {"task": task_id, "capability": capability, "status": "prepared"})
    return record


def events(project, pipe=PIPE):
    directory = project_dir(project, pipe)
    path = _events_path(directory)
    if not os.path.exists(path):
        return []
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    return out


def task_path(project, task_id, pipe=PIPE):
    directory = project_dir(project, pipe)
    path = os.path.join(directory, "tasks", str(task_id), "task.yaml")
    if not os.path.isfile(path):
        raise CapabilityTaskError(f"task not found: {task_id}")
    return path


def load_task(project, task_id, pipe=PIPE):
    return _load(task_path(project, task_id, pipe))


TRANSITIONS = {
    "prepared": {"running", "cancelled", "failed"},
    "running": {"needs_approval", "completed", "failed", "cancelled"},
    "needs_approval": {"completed", "rejected", "running", "cancelled"},
    "completed": set(), "failed": set(), "cancelled": set(), "rejected": set(),
}


def transition(project, task_id, status, *, detail=None, pipe=PIPE):
    path = task_path(project, task_id, pipe)
    record = _load(path)
    old = record.get("status")
    if status not in TRANSITIONS.get(old, set()):
        raise CapabilityTaskError(f"invalid task transition: {old} -> {status}")
    record["status"] = status
    record["updated_at"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    if detail is not None:
        record["detail"] = detail
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(record, fh, allow_unicode=True, sort_keys=False)
    directory = project_dir(project, pipe)
    append_event(directory, {"task": task_id, "capability": record["capability"], "status": status, "detail": detail})
    return record


def save_artifact(project, task_id, artifact, *, filename="artifact.yaml", pipe=PIPE):
    record = load_task(project, task_id, pipe)
    if record.get("status") != "running":
        raise CapabilityTaskError("artifact can be saved only while a task is running")
    directory = project_dir(project, pipe)
    path = os.path.join(directory, record["artifact_dir"], filename)
    if not os.path.realpath(path).startswith(os.path.realpath(os.path.join(directory, "tasks")) + os.sep):
        raise CapabilityTaskError("artifact path escaped the task directory")
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(artifact, fh, allow_unicode=True, sort_keys=False)
    digest = _sha(path)
    record["artifact"] = {"path": os.path.relpath(path, directory), "sha256": digest}
    with open(task_path(project, task_id, pipe), "w", encoding="utf-8") as fh:
        yaml.safe_dump(record, fh, allow_unicode=True, sort_keys=False)
    append_event(directory, {"task": task_id, "capability": record["capability"], "status": "artifact_saved", "artifact": record["artifact"]})
    return record["artifact"]


def list_tasks(project, pipe=PIPE):
    directory = project_dir(project, pipe)
    base = os.path.join(directory, "tasks")
    if not os.path.isdir(base):
        return []
    out = []
    for name in os.listdir(base):
        path = os.path.join(base, name, "task.yaml")
        if os.path.isfile(path):
            try:
                out.append(_load(path))
            except (OSError, yaml.YAMLError):
                continue
    return sorted(out, key=lambda row: row.get("updated_at") or row.get("id") or "", reverse=True)
