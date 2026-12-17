"""Studio-native reference-video study and concept-card approval."""
from __future__ import annotations

import os
import re

import yaml

import capability_tasks as tasks
import cold_read
import room
from studio_files import atomic_write, take_lock, write_bytes, write_text


SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "grace_signal": {"type": "string"},
        "action": {"type": "string", "enum": ["new_concept", "existing_concept", "not_story_concept"]},
        "duplicate_of": {"type": "string"},
        "concept_id": {"type": "string"},
        "concept_title": {"type": "string"},
        "origin": {"type": "array", "items": {"type": "string"}},
        "means": {"type": "string"},
        "story_uses": {"type": "array", "items": {"type": "string"}},
        "how_to_shoot": {"type": "array", "items": {"type": "string"}},
        "seen_in": {"type": "string"},
        "look_findings": {"type": "array", "items": {"type": "string"}},
        "craft_findings": {"type": "array", "items": {"type": "string"}},
        "limits": {"type": "array", "items": {"type": "string"}},
        "files_opened": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["summary", "grace_signal", "action", "duplicate_of", "concept_id", "concept_title", "origin", "means",
                 "story_uses", "how_to_shoot", "seen_in", "look_findings", "craft_findings", "limits", "files_opened"],
}


def save_upload(project, name, data, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe)
    base = re.sub(r"[^A-Za-z0-9._-]+", "-", os.path.basename(str(name or "reference.mp4")))[:120]
    if not base.lower().endswith((".mp4", ".mov", ".m4v")):
        raise tasks.CapabilityTaskError("Choose an MP4, MOV or M4V reference video.")
    if not data or len(data) > 1024 * 1024 * 500:
        raise tasks.CapabilityTaskError("The reference video is empty or larger than 500 MB.")
    folder = os.path.join(directory, "reference-studies", "inbox")
    os.makedirs(folder, exist_ok=True)
    stem, ext = os.path.splitext(base); path = os.path.join(folder, base); number = 2
    while os.path.exists(path):
        path = os.path.join(folder, f"{stem}-{number}{ext}"); number += 1
    write_bytes(path, data)
    return path


def _concept_inventory(root):
    folder = os.path.join(root, "kb", "story", "concepts")
    rows = []
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if name == "README.md" or not name.endswith(".md"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as fh:
            text = fh.read()
        title = re.search(r"^#\s+(.+)$", text, re.M)
        rows.append({"id": name[:-3], "title": title.group(1).strip() if title else name[:-3]})
    return rows


def run(project, video, why_saved, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe); root = os.path.dirname(pipe)
    task = tasks.prepare(project, "study_craft_reference", scope={"reference": os.path.basename(video)},
                         inputs={"video": os.path.relpath(video, directory), "why_saved": why_saved}, runner="studio_reference_study", pipe=pipe)
    tasks.transition(project, task["id"], "running", pipe=pipe)
    task_dir = os.path.join(directory, task["artifact_dir"])
    sheets, duration = cold_read.frame_sheets(video, task_dir, fps=1.0, per_sheet=12, width=420)
    if not sheets:
        return tasks.transition(project, task["id"], "failed", detail="Studio could not read frames from this video.", pipe=pipe)
    seat = room.seat_map().get("creative_director") or {"id": "creative_director", "name": "Creative director"}
    system = os.path.join(task_dir, "system.md")
    card = os.path.join(pipe, "team", (seat.get("card") or "cards/creative_director.md"))
    card_text = open(card, encoding="utf-8").read() if os.path.isfile(card) else ""
    write_text(system, card_text + "\n\nStudy the supplied frame sheets and the assigned knowledge pack. Grace's note and the frames are the only evidence about this reference. Propose knowledge; do not edit files. Do not infer dialogue or sound you cannot observe.\n")
    paths = "\n".join(row["file"] for row in sheets)
    root_paths = (task["knowledge_pack"].get("read_sources") or [row["path"] for row in task["knowledge_pack"]["sources"]])
    knowledge = "\n".join(os.path.join(root, path) for path in root_paths)
    prompt = f"""Study this reference video from {len(sheets)} frame sheets ({duration:.1f} seconds):
{paths}

Reopen every source in the assigned knowledge pack:
{knowledge}

Grace's reason for saving it:
{why_saved.strip() or '(Grace has not supplied a reason; mark this as a limit and be conservative.)'}

Existing concept cards:
{yaml.safe_dump(_concept_inventory(root), allow_unicode=True, sort_keys=False)}

Decide whether the reference introduces one genuinely new reusable story concept, duplicates an existing concept, or is only a look/craft reference. A new concept id must be lowercase kebab-case. Separate story concept, look, and craft findings. Cite only observable evidence and Grace's note. "How to shoot" should point to relevant craft ideas, not turn one example into a universal rule. List every frame sheet opened and every limitation.
"""
    result = room.call_seat(seat, "task", prompt, system, directory, room=str(project), turn=task["id"], response_schema=SCHEMA)
    if result.get("status") != "ok":
        return tasks.transition(project, task["id"], "failed", detail=result.get("error") or result.get("status"), pipe=pipe)
    try:
        tasks.execution_receipt(project, task["id"], (result.get("meta") or {}).get("tool_evidence") or [],
                                injected_sources=[card], required_sources=[row["file"] for row in sheets], pipe=pipe)
    except tasks.CapabilityTaskError as exc:
        return tasks.transition(project, task["id"], "failed", detail=str(exc), pipe=pipe)
    artifact = result["artifact"]
    if artifact.get("action") == "new_concept":
        cid = str(artifact.get("concept_id") or "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", cid) or os.path.exists(os.path.join(root, "kb", "story", "concepts", cid + ".md")):
            return tasks.transition(project, task["id"], "failed", detail="The proposed concept id is invalid or already exists.", pipe=pipe)
        if not all((artifact.get(key) or []) for key in ("origin", "story_uses", "how_to_shoot")) or not artifact.get("means") or not artifact.get("seen_in"):
            return tasks.transition(project, task["id"], "failed", detail="The proposed concept card is incomplete.", pipe=pipe)
    tasks.save_artifact(project, task["id"], artifact, pipe=pipe)
    return tasks.transition(project, task["id"], "needs_approval", detail="Reference study ready for review; the KB has not changed.", pipe=pipe)


def _card(artifact):
    origins = ", ".join(str(x) for x in artifact.get("origin") or [])
    uses = "\n".join(f"- {x}" for x in artifact.get("story_uses") or [])
    shoot = "\n".join(f"- {x}" for x in artifact.get("how_to_shoot") or [])
    return f"""---
id: {artifact['concept_id']}
kind: story_concept
origin: [{origins}]
---

# {artifact['concept_title']}

**Means:** {artifact['means']}

**Story uses**
{uses}

**How to shoot**
{shoot}

**Seen in**
- {artifact['seen_in']}
"""


# AGE-418 part 4: before a reference study is filed, three pick questions written from the study itself. Picks only, no
# typing; a skipped question is not a yes.
INTERVIEW = (("pulled", "What pulled you in?", ("look_findings", "craft_findings")),
             ("use", "Where would you use it?", ("story_uses",)),
             ("moves", "Which of these should the team be able to propose?", ("how_to_shoot",)))


def interview_questions(artifact):
    out = []
    for qid, prompt, keys in INTERVIEW:
        options = [str(x) for key in keys for x in (artifact.get(key) or []) if str(x).strip()][:4]
        if options:
            out.append({"id": qid, "prompt": prompt, "options": options})
    return out


def _interview_path(directory, task):
    return os.path.join(directory, task["artifact_dir"], "interview.yaml")


def save_picks(project, task_id, picks, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe)
    task = tasks.load_task(project, task_id, pipe)
    if task.get("capability") != "study_craft_reference" or task.get("status") != "needs_approval":
        raise tasks.CapabilityTaskError("only a reference study waiting for review takes picks")
    with open(os.path.join(directory, (task.get("artifact") or {}).get("path") or ""), encoding="utf-8") as fh:
        artifact = yaml.safe_load(fh) or {}
    allowed = {q["id"]: set(q["options"]) for q in interview_questions(artifact)}
    clean = {qid: [x for x in (picks or {}).get(qid) or [] if x in allowed[qid]] for qid in allowed}
    clean = {qid: v for qid, v in clean.items() if v}
    write_text(_interview_path(directory, task), yaml.safe_dump({"picks": clean}, allow_unicode=True, sort_keys=False))
    return {"ok": True, "picks": clean}


def overlay(directory, task, artifact):
    """The staged study is never edited; Grace's picks lie beside it."""
    art = dict(artifact or {})
    path = _interview_path(directory, task)
    picks = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            picks = (yaml.safe_load(fh) or {}).get("picks") or {}
    art["interview"] = {"questions": interview_questions(artifact), "picks": picks}
    return art


def approve(project, task_id, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe); root = os.path.dirname(pipe)
    task = tasks.load_task(project, task_id, pipe)
    if task.get("capability") != "study_craft_reference" or task.get("status") != "needs_approval":
        raise tasks.CapabilityTaskError("only a staged reference study can be approved")
    ref = task.get("artifact") or {}
    with open(os.path.join(directory, ref.get("path") or ""), encoding="utf-8") as fh:
        artifact = yaml.safe_load(fh) or {}
    picks = overlay(directory, task, artifact)["interview"]["picks"]
    if picks:                              # what Grace picked is what gets filed; an unanswered question changes nothing
        artifact["grace_picks"] = picks
        if picks.get("use"):
            artifact["story_uses"] = picks["use"]
        if picks.get("moves"):
            artifact["how_to_shoot"] = picks["moves"]
    study_path = os.path.join(directory, "learning", "reference-studies", task_id + ".yaml")
    os.makedirs(os.path.dirname(study_path), exist_ok=True)
    with take_lock(study_path):
        atomic_write(study_path, yaml.safe_dump({"study": artifact, "provenance": {"task": task_id, "knowledge_pack": task.get("knowledge_pack")}}, allow_unicode=True, sort_keys=False), recover=True)
    detail = "Reference study saved; no new story concept was needed."
    if artifact.get("action") == "new_concept":
        path = os.path.join(root, "kb", "story", "concepts", artifact["concept_id"] + ".md")
        if os.path.exists(path):
            raise tasks.CapabilityTaskError("a concept card with this id now exists; review the study again")
        write_text(path, _card(artifact))
        detail = f"Approved and added concept card {artifact['concept_id']}."
    return tasks.transition(project, task_id, "completed", detail=detail, pipe=pipe)
