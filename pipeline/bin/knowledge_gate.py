#!/usr/bin/env python3
"""Shared provenance gates for creative work.

Rules in cards and lessons are guidance.  This module turns the small subset that
must never be skipped into a boundary used by every render/prompt entry point.
It does not claim that a file was read: the authored artifact must record that.

    python3 bin/knowledge_gate.py edit <project> [--spec edit/edit.yaml]
    python3 bin/knowledge_gate.py prompt <project>
"""
import argparse
import hashlib
import os
import re
import sys

import yaml
import capability_tasks


PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(PIPE)


class GateError(ValueError):
    pass


def _project_dir(project):
    return project if os.path.isdir(project) else os.path.join(PIPE, "projects", project)


def _project(project_dir):
    path = os.path.join(project_dir, "project.yaml")
    data = yaml.safe_load(open(path, encoding="utf-8")) or {}
    return data.get("project") or data


def _modules(project_dir):
    return set(_project(project_dir).get("modules") or [])


def edit_required_sources(project_dir):
    required = ["pipeline/team/cards/editor.md", "kb/craft/editing.md", "kb/craft/techniques.yaml"]
    if "fight" in _modules(project_dir):
        required += ["kb/craft/fight-rhythm.md", "structure/beat-map.md"]
    return required


def prompt_required_sources(project_dir):
    """The Seedance card's five source groups, resolved to inspectable paths."""
    required = [
        "pipeline/team/cards/seedance_engineer.md",
        "shots.yaml",
        "scenes.yaml",
        "bibles/",
        "project.yaml",
        "prompts.yaml",
        "kb/craft/seedance-prompting.md",
        "pipeline/rules/models.yaml",
        "takes.csv",
        "kb/craft/fight-prompts.md",
        "kb/craft/camera-moves.md",
    ]
    if "fight" in _modules(project_dir):
        required += ["structure/beat-map.md", "kb/craft/action-principles.md", "kb/craft/fight-rhythm.md"]
    return required


def _norm(text):
    return text.replace("`", "").replace("\\", "/").lower()


def _sources_section(text):
    """Return only an explicit Sources read section; prior mentions do not count."""
    match = re.search(r"(?im)^#{1,6}\s+(?:sources\s+read|sources\s+the\s+editor\s+read)\s*$", text)
    if not match:
        return ""
    tail = text[match.end():]
    end = re.search(r"(?m)^#{1,6}\s+", tail)
    return tail[:end.start()] if end else tail


def _named_section(text, name):
    match = re.search(rf"(?im)^#{{1,6}}\s+{re.escape(name)}\s*$", text)
    if not match:
        return ""
    tail = text[match.end():]
    end = re.search(r"(?m)^#{1,6}\s+", tail)
    return tail[:end.start()] if end else tail


def _approved(text):
    matches = re.findall(r"(?im)^\s*(?:[-*]\s*)?approved\s+by\s+grace\s*:\s*(.+?)\s*$", text)
    if not matches:
        return False
    value = matches[-1].strip().lower()
    return value not in ("", "no", "not yet", "pending", "null", "none")


def _mentions(source, section):
    source = _norm(source).rstrip("/")
    section = _norm(section)
    candidates = {source, os.path.basename(source)}
    # Project-relative sources are usually recorded without the project prefix.
    if source.startswith("pipeline/"):
        candidates.add(source[len("pipeline/"):])
    return any(c and c in section for c in candidates)


def validate_edit(project, edit, spec_name="edit spec"):
    """Validate the plan/sources/approval attached to a renderable edit dict."""
    project_dir = _project_dir(project)
    provenance = edit.get("provenance") or {}
    plan = provenance.get("edit_plan")
    problems = []
    if not plan:
        problems.append(f"{spec_name} has no provenance.edit_plan")
        return problems
    plan_path = plan if os.path.isabs(plan) else os.path.join(project_dir, plan)
    if not os.path.isfile(plan_path):
        problems.append(f"edit plan does not exist: {plan}")
        return problems
    text = open(plan_path, encoding="utf-8").read()
    section = _sources_section(text)
    if not section:
        problems.append(f"{plan} has no explicit 'Sources read' section")
    else:
        missing = [s for s in edit_required_sources(project_dir) if not _mentions(s, section)]
        if missing:
            problems.append("edit plan's Sources read section is missing: " + ", ".join(missing))
    if not _approved(text):
        problems.append(f"{plan} has no completed 'Approved by Grace:' line")
    return problems


def require_edit(project, edit, spec_name="edit spec"):
    problems = validate_edit(project, edit, spec_name)
    if problems:
        raise GateError("Render blocked by the knowledge gate:\n- " + "\n- ".join(problems))
    return True


def prompt_check(project):
    """Return required prompt sources and whether the project currently has them."""
    project_dir = _project_dir(project)
    rows = []
    for source in prompt_required_sources(project_dir):
        if source.startswith("kb/") or source.startswith("pipeline/"):
            path = os.path.join(ROOT, source)
        else:
            path = os.path.join(project_dir, source)
        rows.append({"source": source, "exists": os.path.exists(path)})
    return rows


# groups.yaml holds every group's prompt and approvals, so approving one group's prompt rewrote the file and made every
# other staged or approved prompt fail this check (Dec 7, 罗真与杨也: 8 prompts in a row refused "knowledge pack changed").
# takes.csv and jobs.jsonl change with every still and take. A group's own plan is written into its prompt; these
# files as a whole are not compared.
VOLATILE = ("groups.yaml", "takes.csv", "jobs.jsonl", "review.yaml")   # logs and every group's approvals


def _changed_sources(pack, current, project_dir=None):
    """Sources whose content changed (or appeared or went) since the task, apart from the volatile project files, and
    apart from shots.yaml when the task's own group's shots are unchanged (pack scope, capability_tasks.scope_shots_digest)."""
    old = {r.get("path"): r.get("sha256") for r in pack.get("sources") or []}
    new = {r.get("path"): r.get("sha256") for r in current.get("sources") or []}
    out = sorted(p for p in set(old) | set(new) if old.get(p) != new.get(p) and not str(p).endswith(VOLATILE))
    scope = pack.get("scope") or {}
    if project_dir and scope.get("shots_sha256") and any(str(p).endswith("shots.yaml") for p in out) \
            and capability_tasks.scope_shots_digest(project_dir, scope.get("group")) == scope["shots_sha256"]:
        out = [p for p in out if not str(p).endswith("shots.yaml")]
    if project_dir and scope.get("looks_sha256") and scope.get("group"):   # a person's hair or costume changed on another group's shot
        try:
            import task_pack
            grp = next((g for g in task_pack._groups(project_dir) if str(g.get("id")) == str(scope["group"])), None)
            if grp is not None and task_pack.looks_digest(project_dir, grp) != scope["looks_sha256"]:
                out.append("looks of the people in this group (another shot's hair or costume changed)")
        except Exception:
            pass
    return out


def prompt_sha256(prompt):
    return hashlib.sha256((prompt or "").encode("utf-8")).hexdigest()


def validate_prompt(project, unit, prompt, provenance):
    """Validate the durable provenance stored beside a shot/group prompt."""
    project_dir = _project_dir(project)
    provenance = provenance or {}
    problems = []
    for field in ("author", "authored_at"):
        if not provenance.get(field):
            problems.append(f"{unit} prompt_provenance has no {field}")
    pack = provenance.get("knowledge_pack")
    if isinstance(pack, dict) and pack.get("name") and pack.get("digest"):
        try:
            current = capability_tasks.resolve_pack(pack["name"], project_dir, **(pack.get("trigger_context") or {}))
            if current["missing"]:
                problems.append("knowledge pack is missing: " + ", ".join(current["missing"]))
            elif current["digest"] != pack["digest"] and _changed_sources(pack, current, project_dir):
                problems.append(f"{unit} knowledge pack changed after the prompt task: " + ", ".join(_changed_sources(pack, current, project_dir)[:4]))
        except (OSError, ValueError) as exc:
            problems.append(f"{unit} knowledge pack cannot be verified: {exc}")
    else:
        missing_files = [row["source"] for row in prompt_check(project_dir) if not row["exists"]]
        if missing_files:
            problems.append("project is missing required prompt sources: " + ", ".join(missing_files))
        sources = provenance.get("sources_read") or []
        if not isinstance(sources, list):
            problems.append(f"{unit} prompt_provenance.sources_read must be a list")
            sources = []
        source_text = "\n".join(str(x) for x in sources)
        missing_read = [s for s in prompt_required_sources(project_dir) if not _mentions(s, source_text)]
        if missing_read:
            problems.append("sources_read is missing: " + ", ".join(missing_read))
        if provenance.get("before_sending") is not True:
            problems.append(f"{unit} prompt_provenance.before_sending is not true")
    expected = provenance.get("resolved_prompt_sha256")
    actual = prompt_sha256(prompt)
    if not expected:
        problems.append(f"{unit} prompt_provenance has no resolved_prompt_sha256 (current: {actual})")
    elif expected != actual:
        problems.append(f"{unit} prompt changed after its check (recorded {expected[:12]}, current {actual[:12]})")
    return problems


def require_prompt(project, unit, prompt, provenance):
    problems = validate_prompt(project, unit, prompt, provenance)
    if problems:
        raise GateError("Submission blocked by the prompt knowledge gate:\n- " + "\n- ".join(problems))
    return True


def before_sending_count():
    """Number of live checklist rows; the chat gate follows the KB instead of copying it."""
    path = os.path.join(ROOT, "kb", "craft", "seedance-prompting.md")
    with open(path, encoding="utf-8") as fh:
        section = _named_section(fh.read(), "Before sending")
    return len(re.findall(r"(?m)^\s*[-*]\s+\S", section))


def validate_chat_prompt(project, text):
    """Validate the human review block attached to a one-off chat prompt."""
    project_dir = _project_dir(project)
    problems = []
    sources = _sources_section(text)
    if not sources:
        problems.append("chat prompt has no explicit 'Sources read' section")
    else:
        missing = [source for source in prompt_required_sources(project_dir) if not _mentions(source, sources)]
        if missing:
            problems.append("Sources read is missing: " + ", ".join(missing))
    checklist = _named_section(text, "Before sending")
    if not checklist:
        problems.append("chat prompt has no 'Before sending' checklist")
    else:
        rows = re.findall(r"(?im)^\s*[-*]\s*\[(x|missing)\]\s+.+$", checklist)
        expected = before_sending_count()
        if len(rows) < expected:
            problems.append(f"Before sending has {len(rows)} checked or missing rows; the current KB list has {expected}")
    return problems


def require_chat_prompt(project, text):
    problems = validate_chat_prompt(project, text)
    if problems:
        raise GateError("Chat prompt blocked by the knowledge gate:\n- " + "\n- ".join(problems))
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    ep = sub.add_parser("edit")
    ep.add_argument("project")
    ep.add_argument("--spec", default="edit/edit.yaml")
    pp = sub.add_parser("prompt")
    pp.add_argument("project")
    pp.add_argument("unit", nargs="?")
    pp.add_argument("--prompt-file")
    pp.add_argument("--chat", action="store_true", help="validate the Sources read and Before sending review block on a one-off chat prompt")
    args = ap.parse_args(argv)
    project_dir = _project_dir(args.project)
    if args.command == "edit":
        spec_path = args.spec if os.path.isabs(args.spec) else os.path.join(project_dir, args.spec)
        edit = yaml.safe_load(open(spec_path, encoding="utf-8")) or {}
        problems = validate_edit(project_dir, edit, os.path.relpath(spec_path, project_dir))
        if problems:
            print("BLOCKED")
            print("\n".join("- " + p for p in problems))
            return 1
        print("PASS: approved edit plan and current sources recorded")
        return 0
    rows = prompt_check(project_dir)
    print("Seedance prompt sources (reopen these for this prompt; earlier session reading does not count):")
    for row in rows:
        print(("[ ] " if row["exists"] else "[MISSING] ") + row["source"])
    if args.prompt_file:
        with open(args.prompt_file, encoding="utf-8") as fh:
            prompt = fh.read()
        print("Resolved prompt SHA-256:", prompt_sha256(prompt))
        if args.chat:
            problems = validate_chat_prompt(project_dir, prompt)
            if problems:
                print("BLOCKED")
                print("\n".join("- " + problem for problem in problems))
                return 1
            print("PASS: current sources and complete Before sending checklist recorded")
    return 1 if any(not row["exists"] for row in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
