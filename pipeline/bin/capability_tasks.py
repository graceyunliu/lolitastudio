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
import pickle
import uuid

import yaml
import studio_config
import task_pack
import pack_libraries
from studio_files import append_jsonl, write_yaml


PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(PIPE)


class CapabilityTaskError(ValueError):
    pass


_CACHE = {}   # path -> (size, mtime_ns, ctime_ns, ino, parsed); a task folder with hundreds of files was re-parsed on every /api/state


def _load(path):
    st = os.stat(path)
    key = (st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_ino)
    hit = _CACHE.get(path)
    if hit is not None and hit[0] == key:
        return pickle.loads(hit[1])
    with open(path, encoding="utf-8") as fh:
        v = yaml.load(fh, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {}
    # Dec 16: the cache keeps the parsed file pickled; unpickling gives each caller its own copy several times
    # faster than copy.deepcopy (478 task files were deep-copied twice on every page load)
    _CACHE[path] = (key, pickle.dumps(v, pickle.HIGHEST_PROTOCOL))
    return v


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


def project_setting(config):
    pr = config.get("project") or config
    setting = pr.get("setting")
    if setting in ("period", "modern"):
        return setting
    return "period" if "historical" in (pr.get("modules") or []) else None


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
    base = {"required": [], "project_inputs": [], "optional_project_inputs": [], "by_need": [], "conditional": {}, "when": []}
    if row.get("extends"):
        base = _merge_pack(row["extends"], all_packs, seen | {name})
    for key in ("required", "project_inputs", "optional_project_inputs", "by_need"):
        base[key] = list(dict.fromkeys((base.get(key) or []) + (row.get(key) or [])))
    cond = dict(base.get("conditional") or {})
    for key, values in (row.get("conditional") or {}).items():
        cond[key] = list(dict.fromkeys((cond.get(key) or []) + (values or [])))
    base["conditional"] = cond
    base["when"] = base["when"] + (row.get("when") or [])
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


def resolve_pack(name, project, pipe=PIPE, *, model=None, phase=None, group=None):
    directory = project_dir(project, pipe)
    root = os.path.dirname(pipe)
    merged = _merge_pack(name, packs(pipe))
    required_sources = list(merged["required"]) + list(merged["project_inputs"])
    optional_sources = list(merged.get("optional_project_inputs") or [])
    if merged["when"]:
        import lgc
        raw = _load(os.path.join(directory, "project.yaml"))
        facts = raw if "project" in raw else {"project": raw}
        shots = task_pack._shots(directory)
        if group:
            selected = next((g for g in task_pack._groups(directory) if str(g.get("id")) == str(group)), {})
            shots = task_pack.group_shots(directory, selected)
        matches = lgc.active_lessons(facts, shots, phase, lessons=merged["when"], model=model, strict=True)
        required_sources.extend(path for rule, _ in matches for path in rule["files"])
    selective = set(merged["by_need"])
    if pack_libraries.FIGHT_LIBRARY in selective:
        required_sources.append(pack_libraries.FIGHT_RULES)
    required_sources.extend(merged["by_need"])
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
        rows.extend({"source": source, "path": os.path.relpath(f, root), "sha256": _sha(f),
                     **({"by_need": True} if source in selective or source == pack_libraries.FIGHT_RULES else {})} for f in found)
    digest = hashlib.sha256("\n".join(f"{x['path']}:{x['sha256']}" for x in rows).encode()).hexdigest()
    return {"name": name, "sources": rows, "missing": missing, "digest": digest}


def _events_path(directory):
    return os.path.join(directory, "tasks.jsonl")


def append_event(directory, event):
    event = dict(event)
    event.setdefault("at", datetime.datetime.now().astimezone().isoformat(timespec="seconds"))
    append_jsonl(_events_path(directory), event)
    return event


SCOPE_SKIP = ("decision_at",)


def scope_shots_digest(directory, group_id):
    """Fingerprint of one group's own shots in shots.yaml (their content, not the file): a prompt task for G12 is not
    out of date because S09 changed (Dec 7, 罗真与杨也: a decision saved on S09 blocked approval of G12's prompt)."""
    try:
        groups = (yaml.safe_load(open(os.path.join(directory, "groups.yaml"), encoding="utf-8")) or {})
        rows = groups.get("groups") if isinstance(groups, dict) else groups
        ids = next((list(g.get("shots") or []) for g in rows or [] if str(g.get("id")) == str(group_id)), None)
        shots = (yaml.safe_load(open(os.path.join(directory, "shots.yaml"), encoding="utf-8")) or {}).get("shots") or []
    except (OSError, yaml.YAMLError, AttributeError):
        return None
    if ids is None:
        return None
    mine = [{k: v for k, v in s.items() if k not in SCOPE_SKIP} for s in shots if isinstance(s, dict) and s.get("id") in ids]
    return hashlib.sha256(json.dumps(mine, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def prepare(project, capability, scope=None, inputs=None, model=None, runner=None, pipe=PIPE):
    directory = project_dir(project, pipe)
    cap = catalog(pipe).get(capability)
    if not cap:
        raise CapabilityTaskError(f"unknown capability: {capability}")
    pack_name = select_pack(capability, directory, model=model, pipe=pipe)
    pack_context = {"model": model, "phase": cap.get("phase"), "group": (scope or {}).get("group")}
    pack = resolve_pack(pack_name, directory, pipe=pipe, **pack_context)
    pack["trigger_context"] = pack_context
    if pack["missing"]:
        raise CapabilityTaskError("missing knowledge-pack inputs: " + ", ".join(pack["missing"]))
    if (scope or {}).get("group"):
        pack["scope"] = {"group": scope["group"], "shots_sha256": scope_shots_digest(directory, scope["group"])}
    task_id = "task_" + uuid.uuid4().hex[:12]
    task_dir = os.path.join(directory, "tasks", task_id)
    os.makedirs(task_dir, exist_ok=False)
    if (scope or {}).get("group") and pack_name in task_pack.SCOPED_PACKS and studio_config.get("LGC_TASK_SCOPE") != "0":   # usage budget slice 2: the task reads its own small files
        try:
            pack = task_pack.scope_pack(pack, directory, os.path.dirname(pipe), scope["group"], task_dir)
            if pack.get("scoped_files"):
                grp = next((g for g in task_pack._groups(directory) if str(g.get("id")) == str(scope["group"])), None)
                pack["scope"] = dict(pack.get("scope") or {}, looks_sha256=task_pack.looks_digest(directory, grp) if grp else None)
        except Exception as exc:   # never block a task on the scoping: fall back to reading the whole files
            pack = dict(pack, scope_error=f"{type(exc).__name__}: {exc}")
            pack.pop("scoped_files", None); pack.pop("read_sources", None)
    if any(row.get("by_need") for row in pack["sources"]):
        try:
            pack = pack_libraries.materialize(pack, directory, os.path.dirname(pipe), scope or {},
                                              inputs, task_dir, project_modules(directory))
        except (OSError, ValueError, yaml.YAMLError) as exc:
            raise CapabilityTaskError(f"Could not prepare selective knowledge: {exc}") from exc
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
    write_yaml(os.path.join(task_dir, "task.yaml"), record)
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


def _evidence_path(path, directory, root):
    root = os.path.realpath(root)
    raw = str(path)
    if os.path.isabs(raw):
        value = os.path.realpath(raw)
    else:
        # Pack manifests use repository-relative paths while the Claude process
        # runs in a project directory. Accept either representation, preferring
        # a repository path when it names a real source there.
        from_root = os.path.realpath(os.path.join(root, raw))
        value = from_root if os.path.exists(from_root) else os.path.realpath(os.path.join(directory, raw))
    try:
        return os.path.relpath(value, root)
    except ValueError:
        return value


def execution_receipt(project, task_id, tool_evidence, *, injected_sources=None, required_sources=None, only_sources=None, required_reads=None, receipt_file="execution.yaml", reads_optional=False, pipe=PIPE):
    """Prove required pack reads from observed tool calls, not the model's prose. reads_optional (Dec 11): every file the seat needed is
    printed in its prompt (injected_sources), so a call with no Read at all is not a failure; a file still left to open must be opened."""
    directory = project_dir(project, pipe)
    root = os.path.dirname(pipe)
    task = load_task(project, task_id, pipe)
    injected = {_evidence_path(path, directory, root) for path in (injected_sources or [])}
    observed = []
    for row in tool_evidence or []:
        if not isinstance(row, dict) or not row.get("tool"):
            continue
        item = {"tool": str(row["tool"])}
        if row.get("path"):
            item["path"] = _evidence_path(row["path"], directory, root)
        item["ok"] = row.get("ok") is True
        observed.append(item)
    read_paths = {row.get("path") for row in observed if row.get("ok") and row.get("tool") in ("Read", "Grep") and row.get("path")}
    kp = task.get("knowledge_pack") or {}
    required = set(kp["read_sources"]) if kp.get("read_sources") else {row["path"] for row in kp.get("sources") or []}
    must_open = {_evidence_path(path, directory, root) for path in (required_reads or [])}
    explicit = {_evidence_path(path, directory, root) for path in (required_sources or [])} | must_open
    required.update(explicit)
    # a video cannot be read as text: the reviewer looks at the frame sheets cut from it (those stay required), so the clip itself is not
    # a required read. Without this every video review failed on Dec 8 ("agent skipped required knowledge: ...mp4") and Keep stayed off.
    required = {r for r in required if not str(r).lower().endswith((".mp4", ".mov"))}
    # Dec 8: a second seat inside one task (the Production designer drawing floor plans) was held to every file of the whole task,
    # including ones that did not exist yet or that its prompt already carries. only_sources limits the proof to what that seat needs.
    if only_sources is not None:
        required = {_evidence_path(path, directory, root) for path in only_sources} | explicit
    opened = {row.get("path") for row in observed if row.get("ok") and row.get("tool") == "Read"}
    missing = sorted((required - read_paths - injected) | (must_open - opened))
    selection = kp.get("library_selection") or {}
    selected_ids = {row["id"] for row in selection.get("moves") or []}
    opened_cards = []
    catalog = selection.get("move_catalog")
    indexed_cards = {}
    if catalog:
        catalog_file = os.path.join(root, catalog["path"])
        if not os.path.isfile(catalog_file) or _sha(catalog_file) != catalog["sha256"]:
            raise CapabilityTaskError("Move card catalog changed during the task.")
        with open(catalog_file, encoding="utf-8") as handle:
            indexed_cards = json.load(handle)
    for cid, row in indexed_cards.items():
        path = row["path"]
        if path not in read_paths or cid in selected_ids:
            continue
        full = os.path.join(root, path)
        if not os.path.isfile(full) or _sha(full) != row["sha256"]:
            raise CapabilityTaskError(f"Requested move card changed during the task: {cid}")
        opened_cards.append({"id": cid, "why": ["opened by the seat from the index"]})
    if opened_cards:
        accumulated = {row["id"]: row for row in [*(selection.get("opened_on_demand") or []), *opened_cards]}
        selection["opened_on_demand"] = list(accumulated.values())
        write_yaml(os.path.join(directory, task["artifact_dir"], "task.yaml"), task)
    tools = sorted({row["tool"] for row in observed})
    receipt = {"task": task_id, "required_sources": sorted(required), "injected_sources": sorted(injected),
               "observed": observed, "tools_used": tools, "opened_move_cards": opened_cards, "missing_sources": missing, "ok": not missing and (bool(read_paths) or reads_optional)}
    write_yaml(os.path.join(directory, task["artifact_dir"], receipt_file), receipt)
    if missing:
        raise CapabilityTaskError("agent skipped required knowledge: " + ", ".join(missing[:8]))
    if not read_paths and not reads_optional:
        raise CapabilityTaskError("agent completed no successful Read or Grep tool during the production task")
    return receipt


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
    write_yaml(path, record)
    directory = project_dir(project, pipe)
    append_event(directory, {"task": task_id, "capability": record["capability"], "status": status, "detail": detail})
    return record


def set_progress(project, task_id, text, *, pipe=PIPE):
    """Which seat and which round a running task is on (Grace, Dec 10: a 43-minute step showed only "working").
    Written on the task record; not a status change and not an event."""
    try:
        path = task_path(project, task_id, pipe)
        record = _load(path)
    except (CapabilityTaskError, OSError):
        return None                        # progress is a courtesy; it never stops the task
    if record.get("status") != "running":
        return record
    record["progress"] = {"text": str(text), "at": datetime.datetime.now().astimezone().isoformat(timespec="seconds")}
    write_yaml(path, record)
    return record


def save_artifact(project, task_id, artifact, *, filename="artifact.yaml", pipe=PIPE):
    record = load_task(project, task_id, pipe)
    if record.get("status") != "running":
        raise CapabilityTaskError("artifact can be saved only while a task is running")
    directory = project_dir(project, pipe)
    path = os.path.join(directory, record["artifact_dir"], filename)
    if not os.path.realpath(path).startswith(os.path.realpath(os.path.join(directory, "tasks")) + os.sep):
        raise CapabilityTaskError("artifact path escaped the task directory")
    write_yaml(path, artifact)
    digest = _sha(path)
    record["artifact"] = {"path": os.path.relpath(path, directory), "sha256": digest}
    write_yaml(task_path(project, task_id, pipe), record)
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


def close_interrupted(pipe=PIPE):
    """At Studio start, any task still prepared or running belongs to a process that no longer exists (tasks run in
    Studio's own threads). Mark each failed with a plain reason so Studio stops showing it as working forever
    (Dec 6: a visual bibles task sat at "running" for over half an hour after a restart). -> [(project, task_id)]"""
    closed = []
    root = os.path.join(pipe, "projects")
    for name in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        directory = os.path.join(root, name)
        if not os.path.isfile(_events_path(directory)) or not os.path.isfile(os.path.join(directory, "project.yaml")):
            continue
        latest = {}
        for event in events(name, pipe):
            if event.get("task"):
                latest[event["task"]] = event.get("status")
        for task_id, status in latest.items():
            if status in ("prepared", "running"):
                try:
                    transition(name, task_id, "failed", detail="interrupted: Studio restarted while it was working", pipe=pipe)
                    closed.append((name, task_id))
                except (CapabilityTaskError, OSError, ValueError):
                    pass
    return closed
