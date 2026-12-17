#!/usr/bin/env python3
"""Run durable agent capabilities through Studio's shared task boundary.

Initial pilot: write_group_prompt. The result is staged for approval; it never
silently changes groups.yaml or submits a paid generation.
"""
import argparse
import copy
import json
import os
import re
import subprocess
import sys
import time

import yaml

import capability_tasks as tasks
import plan_names
import room
import knowledge_gate
import prompt_context
import knowledge_retrieval
import knowledge_feedback
import library_labels
import reference_study
from studio_files import atomic_write, take_lock, write_text

_s = plan_names._s


PROMPT_LEAKS = [   # Dec 7, 罗真与杨也: every sent prompt opened with routing, credits, .env and rules/ paths; the video model reads all of it
    (r"credits?", "credits"), (r"seedance_dreamina|DREAMINA_MODEL|\bprovider\b|Dreamina", "model routing"),
    (r"\.env\b|\.ya?ml\b|rules/|masters/|media/|\.jsonl?\b|takes\.csv", "file names or paths"),
    (r"\.(png|jpe?g|webp|mp4)\b", "image or video file names"), (r"`", "code formatting"),
    (r"\bStudio\b|\bGrace\b|Script Supervisor|creative.director|production designer|\bengineer\b", "people or tools behind the scenes"),
    (r"本版|上一版|重做|_v\d\b|\bv1\b|revision|rejected take", "revision history"),
]


def group_look_problems(directory, group, prompt):
    """Ruled-out looks (bible `never:` per character and scene) found in a beat's prompt, as sentences."""
    try:
        import images, lgc
        shots = {s.get("id"): s for s in (lgc.load_shots(directory) if hasattr(lgc, "load_shots") else [])}
        if not shots:
            import yaml
            shots = {s.get("id"): s for s in (yaml.safe_load(open(os.path.join(directory, "shots.yaml"), encoding="utf-8")) or {}).get("shots") or []}
        pairs = []
        for sid in group.get("shots") or []:
            s = shots.get(sid) or {}
            pairs += [(w, s.get("scene")) for w in images.frame_people(directory, s) if (w, s.get("scene")) not in pairs]
        return [f"It says \"{ph}\" for {w}, which the character bible rules out in scene {sc}." for w, sc, ph in images.look_violations(directory, pairs, prompt)]
    except Exception:
        return []


def prompt_problems(prompt, limit=None):
    """What in a staged video prompt would be wrong to send: over the provider's length, or text the video model should
    never read (routing, credits, files, people, revision notes). -> list of plain sentences, empty when it is clean."""
    import re
    text = str(prompt or "")
    out = []
    if limit and len(text) > limit:
        out.append(f"It is {len(text)} characters; the video model takes at most {limit}.")
    if len(text.strip()) < 200:      # Dec 7, G08/G09 send-backs: the engineer's structured result came back as "test"
        out.append(f"It is only {len(text.strip())} characters; a beat prompt describes every shot, the people, the light and the camera.")
    hits = []
    for pattern, name in PROMPT_LEAKS:
        m = re.search(pattern, text, re.I)
        if m and name not in hits:
            hits.append(name)
            out.append(f"It contains {name} (\"{text[max(0, m.start() - 12):m.end() + 12].strip()}\"), which the video model would read as part of the shot.")
    return out


PROMPT_LIMITS = {"seedance_dreamina": 4000}   # characters the provider accepts in one prompt (Dreamina: params.prompt <= 4000)

PROMPT_SCHEMA = {
    "type": "object",
    "properties": {
        "prompt": {"type": "string"},
        # Dec 7: items of any shape (the engineer often writes {decision, source} objects); Studio turns them into text.
        # String-only items made the CLI give up with error_max_structured_output_retries on G02, G07 and G10.
        "decisions_used": {"type": "array"},
        "open_risks": {"type": "array"},
    },
    "required": ["prompt", "decisions_used", "open_risks"],
}


def _as_lines(items):
    out = []
    for x in items or []:
        if isinstance(x, dict):
            out.append("; ".join(f"{k}: {v}" for k, v in x.items()))
        else:
            out.append(str(x))
    return out

DIRECTION_SCHEMA = {
    "type": "object",
    "properties": {
        "story_purpose": {"type": "string"},
        "viewer_feeling": {"type": "string"},
        "non_negotiables": {"type": "array", "items": {"type": "string"}},
        "reasoning": {"type": "string"},
    },
    "required": ["story_purpose", "viewer_feeling", "non_negotiables", "reasoning"],
}

VIDEO_REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "continuity_issues": {"type": "array"},
        "action_and_camera_issues": {"type": "array"},
        "identity_and_prop_issues": {"type": "array"},
        "recommendation": {"type": "string", "enum": ["keep", "revise", "reject"]},
        "cause": {"type": "string", "enum": ["input_still", "prompt_abstract", "rule_conflict", "model_limit", "reference_copied",
                                              "sound_picture_conflict", "other", "none"],
                  "description": "Why the take failed (kb/craft/quality-gates.md 1.5); 'none' only when the recommendation is keep."},
        "cause_note": {"type": "string"},
        "sound_review": {"type": "string", "description": "What the sound evidence shows, or exactly 'no sound in this take'."},
        "revision_brief": {"type": "string"},
        "sources_cited": {"type": "array", "items": {"type": "string"}},
        "evidence": {"type": "array", "items": {"type": "object", "properties": {
            "time": {"type": "number"}, "observation": {"type": "string"},
        }, "required": ["time", "observation"]}},
    },
    "required": ["summary", "continuity_issues", "action_and_camera_issues", "identity_and_prop_issues", "recommendation", "cause", "sound_review", "revision_brief", "sources_cited", "evidence"],
}

TAKE_CAUSES = ("input_still", "prompt_abstract", "rule_conflict", "model_limit", "reference_copied", "sound_picture_conflict", "other")


def take_checker_record(artifact, duration, fps, maker, reviewer="script_supervisor"):
    """Validate the observable evidence before a take review can reach Grace."""
    evidence = artifact.get("evidence") or []
    if maker == reviewer:
        raise tasks.CapabilityTaskError("the maker cannot check its own take")
    if not evidence:
        raise tasks.CapabilityTaskError("the checker returned no timestamped evidence")
    last_sample = (max(1, int(duration * fps + 0.999)) - 1) / fps
    try:
        valid = all(0 <= float(row["time"]) <= last_sample + 0.001 and
                    abs(float(row["time"]) * fps - round(float(row["time"]) * fps)) < 0.01 and
                    str(row["observation"]).strip() for row in evidence)
    except (KeyError, TypeError, ValueError):
        valid = False
    if not valid:
        raise tasks.CapabilityTaskError("the checker cited invalid timestamp evidence")
    return {"maker": maker, "reviewer": reviewer, "independent": True, "frame_rate": fps, "evidence": evidence}


def complete_frame_sheets(sheets, duration, fps, per_sheet=12):
    frames = max(1, int(duration * fps + 0.999))
    expected = (frames + per_sheet - 1) // per_sheet
    if len(sheets) != expected:
        return False
    for index, row in enumerate(sheets):
        if abs(float(row.get("start", -1)) - index * per_sheet / fps) > 0.02:
            return False
    return float(sheets[-1].get("end", -1)) >= duration - 0.02


def take_maker(directory, clip):
    import csv
    try:
        with open(os.path.join(directory, "takes.csv"), encoding="utf-8") as source:
            row = next((item for item in csv.DictReader(source)
                        if os.path.basename(str(item.get("file") or "")) == os.path.basename(clip)), None)
    except OSError:
        row = None
    if not row or not str(row.get("tool") or "").strip():
        raise tasks.CapabilityTaskError("the take has no recorded maker provenance in takes.csv")
    return "generator:" + str(row["tool"]).strip()

FINISH_SCHEMAS = {
    "finish_and_release": {
        "seat": "copywriter", "schema": {"type": "object", "properties": {
            "title": {"type": "string"}, "caption": {"type": "string"},
            "hashtags": {"type": "array", "items": {"type": "string"}},
            "disclosure": {"type": "string"}, "posting_checklist": {"type": "array", "items": {"type": "string"}},
        }, "required": ["title", "caption", "hashtags", "disclosure", "posting_checklist"]},
        "instruction": "Prepare the final release package for the approved cut. Preserve the project's audience promise and do not invent claims not supported by the project.",
    },
    "promote_learning": {
        "seat": "asset_librarian", "schema": {"type": "object", "properties": {
            "observations": {"type": "array", "items": {"type": "string"}},
            "proposed_lessons": {"type": "array", "items": {"type": "object", "properties": {
                "target": {"type": "string"}, "find": {"type": "string"}, "replace": {"type": "string"}, "evidence": {"type": "string"}},
                "required": ["target", "find", "replace", "evidence"]}},
            "kb_updates": {"type": "array", "items": {"type": "object", "properties": {
                "target": {"type": "string"}, "find": {"type": "string"}, "replace": {"type": "string"}, "evidence": {"type": "string"}},
                "required": ["target", "find", "replace", "evidence"]}},
            "lifecycle_transitions": {"type": "array", "items": {"type": "object", "properties": {
                "id": {"type": "string"}, "from": {"type": "string"}, "to": {"type": "string"},
                "evidence": {"type": "string"}, "project": {"type": "string"},
                "approved_use_delta": {"type": "integer", "minimum": 0},
                "rejected_use_delta": {"type": "integer", "minimum": 0}},
                "required": ["id", "from", "to", "evidence", "approved_use_delta", "rejected_use_delta"]}},
            "do_not_promote": {"type": "array", "items": {"type": "string"}},
        }, "required": ["observations", "proposed_lessons", "kb_updates", "lifecycle_transitions", "do_not_promote"]},
        "instruction": "Turn this project's production evidence and feedback into conservative learning proposals. Separate one-off observations from reusable lessons. Lifecycle changes must cite attributable approved or rejected use, and may promote or demote. Do not edit canonical KB or rules.",
    },
}

# The plan step must hand over a plan that passes Studio's own plan gate (lgc.py: every REQ field, and scene,
# camera_setup and blocking on every shot where someone performs, with no blocking flags). Before Dec 7 it asked for
# neither emotion nor blocking, so an approved plan still stopped at NEXT (Grace, Dec 7 04:52).
PLAN_INSTRUCTION = """Create an executable shot and generation-group plan from the approved script and bibles.

Every shot needs: id, time ([start, end] seconds), beat, tier, framing, composition, camera, subject_action, emotion, set,
scene, transition_out, motion_prompt, locks, risk_tags, notes.
- emotion: a map of on-screen character id to the feeling they play (for example {luozhen: held back, yangye: guilty}).
  Use an empty map {} only when no one performs in the shot (an empty room, a black card, an object, an animal alone).
- On every shot with a non-empty emotion also give camera_setup (a camera name from that scene's blocking map) and
  blocking: character id -> {start: mark, end: mark (only if they move), facing: another character id or a mark}.
- scene must equal the id of a blocking map.
- A shot the edit makes instead of the camera (a black card, a title card, text on black) gets make: edit; it needs no
  still, clip or blocking. Put the card's words in caption.
- caption: on-screen text the viewer reads over a shot (a time card such as 五年后, an episode end line); not dialogue.

Recurring props: read the approved script and propose recurring_props as [{scene, props: [{id, description, aliases,
room, mark, size, fixed, initial_state, state_changes: [{shot, new_state}]}]}]. Include objects visible in two or more planned
shots or named in dialogue. Give each one a single description and a room when known, plus a mark if useful.
Give every prop an approximate physical size in plain words (e.g. about 1.2 m tall including the plinth).
Set fixed: true for objects that stay in position in a room, and fixed: false for movable props.
For fixed props, use the room master alone for placement and orientation. The prop reference is the isolated object.
Put the prop id in refs on every shot that shows it; a shot that does not mention a prop is taken not to show it. For a prop
that changes state, set initial_state and record each change using the shot id. Studio fills in the state on every shot that shows it. Preserve approved prop ids. Never propose approval or a master file. Return [] when none.

blocking_maps: one per set, the top-down plan the blocking refers to. Each map:
  {id: the same value the shots use as scene, cast: {character id: name}, line: [mark, mark] (the 180-degree line
  between the two people talking), marks: {name: [x, y] metres}, cameras: {name: {at: [x, y], facing: degrees
  (0 east, 90 north), lens: mm, height: metres}}}.
Keep every camera on one side of the line within a scene. First appearance of a character should read as a medium
or closer (within about 6 m of camera). Put each person inside the frame of their camera setup, on the third the
composition names. Use the project's aspect ratio for framing.

Geography (Dec 7): the Production designer's floor plans are given to you below. Every camera shot also needs
  room: the id of a room in its scene's floor plan,
  camera_move: one of static, push_in, pull_out, pan, tilt, follow, track, orbit, crane, handheld, rack_focus, reveal,
    through_door, whip_pan,
  connection: how this shot joins the shot before it: same_room, same_shot, follow, pan_reveal, through_door,
    match_action, title_card (a card sits between), insert (a close-up or detail with no room visible) or scene_change.
A cut between two different rooms of one scene is only allowed with follow, pan_reveal, through_door or match_action, and
only through a door in the floor plan; write that camera move into motion_prompt (for example "the camera follows her
through the archway into the next room"). If the story does not need two rooms, put both shots in one room. Do not
invent rooms or doors the floor plan lacks.

Every group needs id, title, shots, and anchor: the id of the group's shot whose start still opens the take (one of
its shots; everyone who appears in the group must be in that shot). Put any description of what anchors the group in
reason_for_group, not in anchor."""


# Story directions (Grace, Dec 10 2026, after luozhen-yangye-3 turned a finished modern script into a past-life fantasy).
# She chooses the mode when she sends a story in: keep it as written (one faithful brief, no directions), or also see
# Studio's suggestions (her version is card 1; each suggestion keeps her setting and genre and differs in one way).
STORY_MODES = ("keep", "suggest")
STORY_LIBRARIES = ("story",)
DIFFERS_BY = ("point_of_view", "structure", "shown_or_withheld")
_TEXTS = {"type": "array", "items": {"type": "string"}}
# AGE-394: add-ons the Showrunner may suggest; keep in step with ui.MODULES (tests/test_module_suggestions.py checks it)
MODULE_NAMES = ("dialogue", "fight", "historical", "character_continuity", "high_risk_motion", "etsy_listing")
_SUGGESTED_MODULES = {"type": "array", "items": {"type": "object", "properties": {
    "module": {"type": "string", "enum": list(MODULE_NAMES)}, "reason": {"type": "string"}}, "required": ["module", "reason"]}}
MODULES_NOTE = """
suggested_modules: if this story needs a Studio add-on the project does not have yet (dialogue when people speak on
screen, fight for a staged fight, historical for a real period, character_continuity for the same faces across shots,
high_risk_motion for big fast moves, etsy_listing for a shop loop), list it with one plain line why. Grace applies it
with one tap. Leave the list empty when nothing is missing; never list an add-on the project already has."""
_USED = {"type": "array", "items": {"type": "object", "properties": {
    "path": {"type": "string"}, "library": {"type": "string"}, "why": {"type": "string"}}, "required": ["path", "library", "why"]}}
DEVELOP_KEEP_SCHEMA = {"type": "object", "properties": {
    "title": {"type": "string"}, "premise": {"type": "string"}, "source_brief": {"type": "string"},
    "creative_constraints": _TEXTS, "open_questions": _TEXTS, "suggested_modules": _SUGGESTED_MODULES},
    "required": ["title", "premise", "source_brief", "creative_constraints", "open_questions"]}
DEVELOP_KEEP_INSTRUCTION = """Grace chose: keep my story as written. Write one faithful source brief of her story exactly as written:
the same plot, characters, ending, setting and genre. Do not propose directions or alternatives and do not add story
events. Clarify and organise what production needs. Put anything the source leaves undecided that only she can settle
in open_questions.""" + MODULES_NOTE
DEVELOP_SUGGEST_SCHEMA = {"type": "object", "properties": {
    "title": {"type": "string"},
    "source_setting": {"type": "string", "enum": ["period", "modern"]},
    "source_genre": {"type": "string"},
    "yours": {"type": "object", "properties": {"title": {"type": "string"}, "hook": {"type": "string"},
              "premise": {"type": "string"}, "source_brief": {"type": "string"}}, "required": ["title", "hook", "premise", "source_brief"]},
    "suggestions": {"type": "array", "minItems": 1, "maxItems": 2, "items": {"type": "object", "properties": {
        "id": {"type": "string"}, "title": {"type": "string"}, "hook": {"type": "string"}, "premise": {"type": "string"},
        "source_brief": {"type": "string"}, "setting": {"type": "string", "enum": ["period", "modern"]}, "genre": {"type": "string"},
        "differs_by": {"type": "string", "enum": list(DIFFERS_BY)}, "difference": {"type": "string"},
        "used": _USED, "invented": _TEXTS},
        "required": ["id", "title", "hook", "premise", "source_brief", "setting", "genre", "differs_by", "difference", "used", "invented"]}},
    "library_gap": {"type": "string"},
    "creative_constraints": _TEXTS, "open_questions": _TEXTS, "suggested_modules": _SUGGESTED_MODULES},
    "required": ["title", "source_setting", "source_genre", "yours", "suggestions", "library_gap", "creative_constraints", "open_questions"]}
DEVELOP_SUGGEST_INSTRUCTION = """Grace chose: suggest other directions too.
Card 1 is her story as written (yours): a faithful brief with nothing added.
Then write one or two Studio suggestions. Every suggestion keeps her setting ({setting}) and her genre. Changing the
setting or the genre is not a valid difference (for example turning a realist modern story into fantasy, past lives,
rebirth or the supernatural, or moving it to another era). Give source_genre for her story and genre for each
suggestion in the same words when they match.
Each suggestion differs from her version and from the other suggestion in one of: point of view, structure, or what is
shown or withheld (differs_by). Say how in one line (difference).""" + MODULES_NOTE


def story_mode(config):
    value = (config.get("project") or config).get("story_mode") if isinstance(config, dict) else None
    return value if value in STORY_MODES else None


def save_story_mode(project, mode, pipe=tasks.PIPE):
    if mode not in STORY_MODES:
        raise tasks.CapabilityTaskError("Choose Keep my story as written, or Suggest other directions too.")
    path = os.path.join(tasks.project_dir(project, pipe), "project.yaml")
    with take_lock(path):
        with open(path, encoding="utf-8") as fh:
            config = yaml.safe_load(fh) or {}
        config.setdefault("project", {})["story_mode"] = mode
        atomic_write(path, yaml.safe_dump(config, allow_unicode=True, sort_keys=False), recover=True)


SETTING_SCHEMA = {"type": "object", "properties": {"setting": {"type": "string", "enum": ["period", "modern"]},
                  "why": {"type": "string"}}, "required": ["setting", "why"]}


def state_setting(project, directory, source_text, pipe=tasks.PIPE):
    """The Showrunner reads the source and says period or modern, before Studio looks anything up (Dec 10)."""
    seat = _seat("showrunner")
    card = os.path.join(pipe, "team", seat["card"])
    system = os.path.join(directory, "tasks", "setting-system.md")
    os.makedirs(os.path.dirname(system), exist_ok=True)
    _write_system(system, card, "Answer only with the structured result.")
    prompt = ("Read Grace's source below. Is the story set in the past (period: 古装, historical, wuxia or xianxia worlds, "
              "any earlier era) or in the present day (modern)? Judge the source as written; do not suggest changing it.\n\n"
              + source_text[:20000])
    result = room.call_seat(seat, "task", prompt, system, directory, room=str(project), turn="state-setting", response_schema=SETTING_SCHEMA)
    if result.get("status") != "ok":
        raise tasks.CapabilityTaskError("The Showrunner could not read period or modern from the source. Try again.")
    return result.get("artifact") or {}


PREPRODUCTION = {
    "develop_source": {
        "seat": "showrunner",
        "schema": {
            "type": "object", "properties": {
                "title": {"type": "string"},
                "directions": {"type": "array", "minItems": 2, "maxItems": 3, "items": {"type": "object", "properties": {
                    "id": {"type": "string"}, "title": {"type": "string"}, "hook": {"type": "string"},
                    "premise": {"type": "string"}, "source_brief": {"type": "string"},
                    "setting": {"type": "string", "enum": ["period", "modern"]},
                    "used": {"type": "array", "minItems": 3, "items": {"type": "object", "properties": {
                        "path": {"type": "string"}, "library": {"type": "string"}, "why": {"type": "string"}}, "required": ["path", "library", "why"]}},
                    "invented": {"type": "array", "items": {"type": "string"}}},
                    "required": ["id", "title", "hook", "premise", "source_brief", "used", "invented", "setting"]}},
                "creative_constraints": {"type": "array", "items": {"type": "string"}},
                "open_questions": {"type": "array", "items": {"type": "string"}},
            }, "required": ["title", "directions", "creative_constraints", "open_questions"],
        },
        "instruction": "Develop two or three materially different story directions. Preserve canon, cite the supplied library candidates actually used, and clearly mark every important invention. Suggest period or modern for each direction so Grace can confirm it. Do not collapse the options into one answer.",
    },
    "design_structure": {
        "seat": "showrunner",
        "schema": {
            "type": "object", "properties": {
                "logline": {"type": "string"},
                "beats": {"type": "array", "items": {"type": "object"}},
                "characters": {"type": "array", "items": {"type": "string"}},
                "sets": {"type": "array", "items": {"type": "string"}},
                "dialogue_notes": {"type": "array", "items": {"type": "string"}},
            }, "required": ["logline", "beats", "characters", "sets", "dialogue_notes"],
        },
        "instruction": "Turn the approved source brief into one coherent structured script. Each beat needs id, time, story purpose, visible action, characters, and location. Include dialogue only when needed.",
    },
    "build_bibles": {
        "seat": "production_designer",
        "schema": {
            "type": "object", "properties": {
                "project_look": {"type": "object"},
                "characters": {"type": "object"},
                "scenes": {"type": "array", "items": {"type": "object"}},
                "open_questions": {"type": "array", "items": {"type": "string"}},
            }, "required": ["project_look", "characters", "scenes", "open_questions"],
        },
        "instruction": ("Build the visual production bibles from the approved script: project look, reusable character identity/costume "
                        "prompt lines, and scene/set geography. Do not invent story beats. Plan costume for this episode only; do not "
                        "ask Grace to lock a look for a whole series. Every character in two or more beats, animals included, gets a "
                        "full appearance description for its reference picture; never skip or postpone a reference to save cost. "
                        "Any question for Grace goes in open_questions, nowhere else (Grace, Dec 10)."),
    },
    "plan_shots": {
        "seat": "cinematographer",
        "schema": {
            "type": "object", "properties": {
                "shots": {"type": "array", "items": {"type": "object"}},
                "groups": {"type": "array", "items": {"type": "object"}},
                "blocking_maps": {"type": "array", "items": {"type": "object"}},
                "recurring_props": {"type": "array", "items": {"type": "object", "properties": {
                    "scene": {"type": ["integer", "string"]},
                    "props": {"type": "array", "items": {"type": "object"}},
                }, "required": ["scene", "props"]}},
            }, "required": ["shots", "groups", "blocking_maps", "recurring_props"],
        },
        "instruction": PLAN_INSTRUCTION,
    },
}


def _insert_staging():
    """AGE-445: the staging step sits between the visual bibles and the shot plan (the order of this dict is the order of the steps)."""
    import staging_step
    plan = PREPRODUCTION.pop("plan_shots")
    PREPRODUCTION["staging"] = {"seat": staging_step.SEAT, "schema": staging_step.sheet_schema([]), "instruction": staging_step.INSTRUCTION}
    PREPRODUCTION["plan_shots"] = plan


_insert_staging()


def _merge_blocking_maps(scenes_doc, maps):
    """scenes.yaml with each blocking map merged into the set it names (matched on id, then on the scene number)."""
    doc = dict(scenes_doc or {})
    rows = [dict(row) for row in (doc.get("scenes") or [])]
    for m in maps or []:
        key = m.get("id")
        row = next((r for r in rows if r.get("id") is not None and str(r.get("id")) == str(key)), None)
        row = row or next((r for r in rows if r.get("scene") is not None and str(r.get("scene")) == str(key)), None)
        if row is None:
            row = {}
            rows.append(row)
        if isinstance(row.get("staging"), dict) and not m.get("staging"):
            continue                       # AGE-445: a staged scene keeps its approved sheet; the plan does not redraw it
        row["id"] = key
        for field in ("cast", "line", "marks", "cameras", "aspect", "shapes", "props", "floor_plan", "master", "staging"):
            if m.get(field) is not None:
                row[field] = m[field]
    doc["scenes"] = rows
    return doc


def _merge_floor_plans(scenes_doc, plans):
    """Apply floor plans by scene id and preserve the user's master choices by room id."""
    doc = dict(scenes_doc or {})
    rows = [dict(row) for row in (doc.get("scenes") or [])]
    for fp in plans or []:
        key = fp.get("id", fp.get("scene"))
        row = next((r for r in rows if r.get("id") is not None and str(r.get("id")) == str(key)), None)
        if row is None:
            row = {"id": key}
            rows.append(row)
        existing = {str(room["id"]): room["master"] for room in (row.get("floor_plan") or {}).get("rooms") or []
                    if room.get("id") is not None and room.get("master")}
        rooms = [dict(room) for room in fp.get("rooms") or []]
        for room in rooms:
            if str(room.get("id")) in existing:
                room["master"] = existing[str(room["id"])]
        row["floor_plan"] = {"rooms": rooms, "doors": fp.get("doors") or []}
    doc["scenes"] = rows
    return doc


def missing_reference_problems(directory, config):
    """Recurring characters without an approved reference picture (Grace, Dec 10): two or more beats of the
    structured script, animals included. The plan fails on these and no seat can waive them for cost."""
    import lgc
    out = []
    for name, n in lgc.recurring_without_reference(directory, config):
        if lgc.in_bible(name, directory):
            out.append(f"{name} appears in {n} beats and has no approved reference picture. Approve Studio's candidate on "
                       f"References, or upload one for {name}.")
        else:
            out.append(f"{name} appears in {n} beats but is not in the character bible, so Studio can't make a reference. "
                       f"Redo Visual bibles with {name} in it, or upload a picture for {name} on References.")
    return out


_OUT_OF_FRAME = re.compile(r"^(.*?) is (?:behind the camera|out of frame (?:left|right) at the start)$")
_BLOCKING_MSG = re.compile(r"flips screen side|unknown (?:mark|camera setup|scene)|no camera setup")


APPROVAL_FIELDS = ("time", "beat", "framing", "composition", "camera", "subject_action", "set", "scene")


def shot_missing(p, s):
    """The ONE list of required fields, used by the plan check and by approval (Dec 11: Review said "Validated and ready" and approval refused,
    because approval wanted a scene, set and framing on two black title cards). A shot the edit makes (a black card, a title card) needs only its
    time and beat: it has no room, no camera and nothing to still."""
    if s.get("make") == "edit":
        return [f for f in ("time", "beat") if not s.get(f)]
    import lgc
    miss = list(lgc._missing(p, s))
    return miss + [f for f in APPROVAL_FIELDS if not s.get(f) and f not in miss]


def plan_problems(directory, artifact, advice=None):
    """What stops this staged plan (empty list = passes). Dec 10, 11:42 pm (Grace): the gate blocks on three things only:
    a shot missing required fields, a camera setup or place that is not on its scene's sheet, and a screen-side flip across a cut.
    Everything else (framing, who is in frame, moves, props, costume, the links between scenes, group length, setup count) is advice:
    it goes into `advice` when a list is passed, is dropped otherwise, never blocks and never triggers repair. Framing and staging are
    judged at the stills check."""
    import blocking
    out = []
    adv = advice if advice is not None else []
    shots = artifact.get("shots") or []
    p = _load(os.path.join(directory, "project.yaml")) if os.path.isfile(os.path.join(directory, "project.yaml")) else {}
    # Dec 10: a wrong scene or room name is reported once, with the names that exist; the room, camera and prop checks
    # that would only repeat it wait until the names are right (in luozhen-yangye-3, 11 of 38 problems were one mix-up)
    naming = plan_names.name_problems(artifact, project_names(directory, artifact))
    for s in shots:
        miss = shot_missing(p, s)
        if miss:
            out.append(f"{s.get('id')} lacks {', '.join(miss)}")
        if s.get("emotion") and not (s.get("scene") and s.get("camera_setup") and s.get("blocking")):
            out.append(f"{s.get('id')} has people but no scene, camera_setup and blocking")
    try:
        import videogen
        model = ((p.get("project") or {}).get("video_model"))
        model = model[0] if isinstance(model, list) and model else model
        hi = videogen.duration_range(model, default=(0, 999))[1]   # Dec 10: the selected Dreamina model decides
        model_name = videogen.dreamina_selected() if str(model) == "seedance_dreamina" else str(model or "the video model")
    except Exception:
        hi, model_name = 999, "the video model"
    by_shot = {str(s.get("id")): s for s in shots}
    for g in artifact.get("groups") or []:
        ts = [by_shot[str(i)].get("time") for i in g.get("shots") or [] if str(i) in by_shot]
        ts = [x for x in ts if isinstance(x, list) and len(x) == 2]
        if ts and max(x[1] for x in ts) - min(x[0] for x in ts) > hi:   # Dec 7: G11 (17 s) could not be sent to a 15 s model
            adv.append(f"group {g.get('id')}: {max(x[1] for x in ts) - min(x[0] for x in ts):g} s is longer than the video model allows ({model_name}: {hi} s); split it")
        if str(g.get("anchor")) not in [str(x) for x in g.get("shots") or []]:
            out.append(f"group {g.get('id')}: anchor must be one of its shot ids, not {str(g.get('anchor'))[:40]!r}")
    if naming:
        return out + naming                # the room, camera and prop checks run once the names are right (the review says so)
    try:
        scenes_doc = _load(os.path.join(directory, "scenes.yaml")) if os.path.isfile(os.path.join(directory, "scenes.yaml")) else {}
        merged = _merge_floor_plans(_merge_blocking_maps(scenes_doc, artifact.get("blocking_maps")), artifact.get("floor_plans"))
        import geography
        import prop_checks
        try:
            merged = prop_checks.merge_proposals(merged, artifact.get("recurring_props") or [])
            adv.extend(prop_checks.plan_problems(merged, shots))
        except ValueError as exc:
            adv.append(str(exc))
        if geography.required(p):
            all_by_id = {r["id"]: r for r in merged["scenes"] if r.get("id") is not None}
            for sid, msg in geography.lint(all_by_id, [s for s in shots if s.get("status") != "cut"]):
                adv.append(f"{sid}: {msg}")
        pr = p.get("project") or {}
        aspect = None
        for v in pr.get("versions") or []:
            if v.get("id") == pr.get("active_version") and v.get("aspect"):
                aspect = v["aspect"]
        aspect = aspect or pr.get("aspect_ratio") or pr.get("aspect") or merged.get("aspect")
        by_id = {}
        for row in merged["scenes"]:
            if row.get("id") is None or not row.get("cameras"):
                continue
            for c in row["cameras"].values():
                c["aspect"] = c.get("aspect_fixed") or aspect or "9:16"
            by_id[row["id"]] = row
        names = {}
        for row in by_id.values():
            names.update(row.get("cast") or {})
        people = [s for s in shots if s.get("emotion")]
        for s in people:
            sc = by_id.get(s.get("scene"))
            if sc is None:
                out.append(f"{s.get('id')} uses scene {s.get('scene')!r} but no blocking map has that id")
        import staging_sheet
        for where, rid, level, text in staging_sheet.problems({r["id"]: r for r in merged["scenes"] if r.get("id") is not None}, shots):
            if rid == "D4" and level == "must":           # a shot's camera setup is not on its scene's sheet
                out.append(f"{where}: {text}")
            elif level == "must":                          # everything else about the sheet or the moves is advice here
                adv.append(f"{where}: {text}")
        staged_rows = [r for r in merged["scenes"] if r.get("id") is not None and r.get("staging")]
        if staged_rows:                                    # AGE-445: costume, recurring props and the link between scenes, across each join
            import scene_runner
            for sid, rubric, level, text in scene_runner.join_problems(staged_rows):
                if level == "must":
                    adv.append(f"{sid}: {text}")
        for sid, msg in blocking.check(by_id, [s for s in shots if s.get("status") != "cut"], names):
            if "fine if intended" in str(msg) or s_flags_ok(shots, sid, msg):
                continue
            m = _OUT_OF_FRAME.match(str(msg))
            if m:   # Dec 11 (tester): a shot's OWN subject out of frame or behind the camera blocks again; anyone else is advice
                shot = next((s for s in shots if str(s.get("id")) == str(sid)), {})
                scene = by_id.get(shot.get("scene")) or {}
                cams = scene.get("cameras") or {}
                subject = (cams.get(shot.get("camera_setup")) or {}).get("subject")
                if subject and m.group(1) == names.get(subject, subject):
                    b = (shot.get("blocking") or {}).get(subject) or {}
                    mark = b.get("start", b.get("at"))
                    ok = [n for n, cam in cams.items() if isinstance(cam, dict) and mark and cam.get("subject") == subject
                          and staging_sheet.holds_at(scene, cam, mark)]
                    out.append(f"{sid}: {msg}; setup {shot.get('camera_setup')} no longer points at them where the shot puts them"
                               + (f" ({mark}). Setups of this scene that hold {m.group(1)} there: {', '.join(ok) if ok else 'none; use a wide setup that holds everyone'}" if mark else ""))
                else:
                    adv.append(f"{sid}: {msg}")
            elif _BLOCKING_MSG.search(str(msg)):           # a place that is not on the sheet, no setup, a screen-side flip
                out.append(f"{sid}: {msg}")
            else:
                adv.append(f"{sid}: {msg}")
    except Exception as exc:
        adv.append(f"blocking maps could not be checked: {exc}")
    return out


def _fill_prop_states(directory, artifact):
    """Dec 11 (Grace): code writes each shot's prop states from the last state change; the Cinematographer does not repeat them."""
    try:
        import prop_checks
        scenes_path = os.path.join(directory, "scenes.yaml")
        current = _load(scenes_path) if os.path.isfile(scenes_path) else {}
        current = _merge_floor_plans(_merge_blocking_maps(current, artifact.get("blocking_maps") or []), artifact.get("floor_plans") or [])
        current = prop_checks.merge_proposals(current, artifact.get("recurring_props") or [])
        prop_checks.fill_states(current, artifact.get("shots") or [])
    except Exception:
        pass                                   # the states are a convenience; a plan that cannot be merged is reported by the plan check


def project_names(directory, artifact=None, floor_plans=None):
    """The scene, room, prop and shot names this project's plan must use (from scenes.yaml, the floor plans, shots.yaml)."""
    sp = os.path.join(directory, "shots.yaml")
    return plan_names.names(_scene_rows(directory), floor_plans or (artifact or {}).get("floor_plans"), artifact,
                            _load(sp) if os.path.isfile(sp) else {})


def _plan_limit_line(directory):
    """The longest generation group the selected video model takes, as one prompt line."""
    try:
        import videogen
        pf = os.path.join(directory, "project.yaml")
        model = ((_load(pf) if os.path.isfile(pf) else {}).get("project") or {}).get("video_model")
        model = model[0] if isinstance(model, list) and model else model
        if not model:
            return ""
        hi = videogen.duration_range(model)[1]
        name = videogen.dreamina_selected() if str(model) == "seedance_dreamina" else str(model)
        return f"Each generation group spans at most {hi} s from its first shot's start to its last shot's end (the selected model, {name}, takes {hi} s)."
    except Exception:
        return ""


def _repair(project, task, seat, card, directory, pipe, artifact, problems, n, floor_plans, schema, tag):
    """One repair round as a patch (Grace, Dec 10): only the failing rows go out, only changed rows come back, and they are
    merged by id. No reading list: the seat reopening its whole pack is what ran the first repair round past 30 minutes.
    -> (artifact, error or None)"""
    want = plan_names.targets(problems, artifact)
    prompt = plan_names.patch_prompt(problems, artifact, n, floor_plans, want,
                                     lambda x: yaml.safe_dump(x, allow_unicode=True, sort_keys=False), _plan_limit_line(directory))
    system = os.path.join(directory, task["artifact_dir"], f"system-{tag}.md")
    _write_system(system, card, "This is a Studio repair round. Return only the patch the response schema asks for. Do not open or edit files.")
    result = room.call_seat(seat, "task", prompt, system, directory, room=str(project), turn=f"{task['id']}-{tag}",
                            response_schema=plan_names.patch_schema(schema), effort=room.settings().get("repair_effort") or None)
    tasks.write_yaml(os.path.join(directory, task["artifact_dir"], f"execution-{tag}.yaml"),
                     {"task": task["id"], "round": tag, "status": result.get("status"), "problems_sent": len(problems),
                      "rows_sent": want, "reading_list": "none: a repair carries everything it needs in the prompt"})
    if result.get("status") != "ok":
        return artifact, result.get("error") or result.get("status")
    merged = plan_names.apply_patch(artifact, result.get("artifact") or {}, scenes=n["scenes"])
    if (result.get("artifact") or {}).get("notes"):
        merged.setdefault("repair_log", []).append({"round": tag, "notes": result["artifact"]["notes"]})
    if floor_plans:
        merged["floor_plans"] = floor_plans
    return merged, None


def _plan_schema(directory, artifact=None, floor_plans=None):
    """The plan's response schema with this project's own names and, for staged scenes, the setups and places of the sheets."""
    import staging_step
    names = project_names(directory, artifact, floor_plans)
    staged = staging_step.staged_scenes(directory)
    schema = plan_names.schema(PREPRODUCTION["plan_shots"]["schema"], names, known_shots=len(names["shots"]) >= 2, known_props=any(names["props"].values()))
    if staged:
        schema["properties"]["shots"]["items"]["properties"]["camera_setup"] = {"enum": staging_step.camera_choices(staged) + [None]}
        _m = {"enum": staging_step.mark_choices(staged) + [None]}
        schema["properties"]["shots"]["items"]["properties"]["blocking"] = {"type": ["object", "null"], "additionalProperties": {
            "type": "object", "properties": {"start": _m, "end": _m, "at": _m}}}
    return schema, names, staged


def replan_scene(project, scene_id, words="", pipe=tasks.PIPE):
    """Dec 11 (Grace): fix one scene without redoing the plan. Only the shots of this scene go back to the Cinematographer, as a patch
    (the repair round's own way: merged by id, nothing else in the plan changes). A waiting plan is changed in place; an approved plan is
    copied into a new waiting plan, so Grace approves the result. Studio's blockers and advice are worked out again for the whole plan."""
    import staging_step
    directory = tasks.project_dir(project, pipe)
    sid = str(scene_id)
    staged = staging_step.staged_scenes(directory)
    if sid not in staged:
        raise tasks.CapabilityTaskError("that scene has no approved staging sheet")
    mine = [t for t in tasks.list_tasks(project, pipe)]
    if any(t.get("capability") in ("plan_shots", "staging") and t.get("status") in ("prepared", "running") for t in mine):
        raise tasks.CapabilityTaskError("the shot plan or staging is still running; wait for it")
    if any(t.get("capability") == "staging" and t.get("status") == "needs_approval" for t in mine):
        raise tasks.CapabilityTaskError("a staging change is waiting for your approval; approve it first")
    plans = [t for t in mine if t.get("capability") == "plan_shots"]
    waiting = next((t for t in plans if t.get("status") == "needs_approval"), None)
    if waiting:
        task = waiting
        artifact = _artifact(directory, task)
        tasks.transition(project, task["id"], "running", detail=f"re-planning scene {sid}", pipe=pipe)      # nobody approves it while it changes
    else:
        shots = (_load(os.path.join(directory, "shots.yaml")).get("shots") if os.path.isfile(os.path.join(directory, "shots.yaml")) else None) or []
        groups = (_load(os.path.join(directory, "groups.yaml")).get("groups") if os.path.isfile(os.path.join(directory, "groups.yaml")) else None) or []
        if not shots:
            raise tasks.CapabilityTaskError("there is no shot plan to change")
        artifact = {"shots": shots, "groups": groups}
        task = tasks.prepare(project, "plan_shots", scope={"project": str(project)}, inputs={"project": str(project), "replan_scene": sid},
                             runner="studio_seat_task", pipe=pipe)
        tasks.transition(project, task["id"], "running", pipe=pipe)
    keep = copy.deepcopy(artifact)
    no = list(staged).index(sid) + 1          # file names and turns use the scene's number: an id can hold "/" and spaces (luozhen-yangye-3, Dec 11)

    def back(error):
        if waiting:
            tasks.save_artifact(project, task["id"], keep, pipe=pipe)
            tasks.transition(project, task["id"], "needs_approval", detail=f"scene {sid} was not re-planned: {error}", pipe=pipe)
        else:
            tasks.transition(project, task["id"], "failed", detail=str(error), pipe=pipe)
        raise tasks.CapabilityTaskError(f"scene {sid} was not re-planned: {error}")

    try:
        mine_shots = [s for s in artifact.get("shots") or [] if str(s.get("scene")) == sid]
        if not mine_shots:
            back("the plan has no shot in this scene")
        floor_plans = artifact.get("floor_plans")
        schema, names, _ = _plan_schema(directory, artifact, floor_plans)
        seat = _seat(PREPRODUCTION["plan_shots"]["seat"])
        card = os.path.join(pipe, "team", seat["card"])
        note = " ".join(str(words or "").split())
        problems = [f"Scene {sid} was staged again after this plan was made, so its shots must be aimed again. The new sheet:\n"
                    + staging_step.handoff_note({sid: staged[sid]}).strip()]
        if note:
            problems.append(f"Grace's note for this scene: {note}")
        problems += [f"{s.get('id')}: choose camera_setup and the places in blocking from the new sheet of scene {sid}. Keep time, beat, framing, composition and "
                     f"subject_action unless the new sheet contradicts them. Return the shot complete." for s in mine_shots]
        tasks.set_progress(project, task["id"], f"Cinematographer · scene {sid} only · {len(mine_shots)} shots", pipe=pipe)
        before = {_s(s.get("id")): s for s in artifact.get("shots") or []}
        artifact, error = _repair(project, task, seat, card, directory, pipe, artifact, problems, names, floor_plans, schema, f"replan-{no}-{int(time.time())}")
        if error:
            back(error)
        artifact["shots"] = [before[_s(s.get("id"))] if _s(s.get("id")) in before and str(before[_s(s.get("id"))].get("scene")) != sid else s
                             for s in artifact.get("shots") or []]            # whatever the seat did to other scenes' shots is undone
        notes = []
        for attempt in range(1):
            found = plan_problems(directory, artifact)
            if not found:
                break
            tasks.set_progress(project, task["id"], f"Cinematographer · repair round · {len(found)} problem{'' if len(found) == 1 else 's'}", pipe=pipe)
            artifact, error = _repair(project, task, seat, card, directory, pipe, artifact, found, project_names(directory, artifact, floor_plans),
                                      floor_plans, schema, f"fix-replan-{no}")
            if error:
                notes.append(f"Repair round did not finish ({error}); these problems are from the plan before it.")
        _fill_prop_states(directory, artifact)
        old = artifact.pop("supervisor_review", None)
        for key in ("open_risks", "open_risk_groups", "studio_check", "studio_check_groups"):
            artifact.pop(key, None)
        advice = []
        found = plan_problems(directory, artifact, advice)
        if old:       # the Script supervisor's findings about other scenes still stand; this scene's are gone with its old shots
            gone = {_s(s.get("id")) for s in mine_shots}
            kept = [f for f in old.get("findings") or [] if _s(f.get("shot")) not in gone]
            artifact["supervisor_review"] = dict(old, findings=kept)
            advice += [f"Script supervisor, {f.get('shot')}: {f.get('problem')} Fix: {f.get('fix')}" for f in kept]
        advice += missing_reference_problems(directory, _load(os.path.join(directory, "project.yaml")) if os.path.isfile(os.path.join(directory, "project.yaml")) else {})
        if advice:
            grouped = plan_names.group_advice(advice)
            artifact["open_risk_groups"] = grouped
            artifact["open_risks"] = [x for g in grouped for x in g["items"]]
        if found:
            artifact["studio_check"] = found
            artifact["studio_check_groups"] = plan_names.group_problems(found)
        if notes:
            artifact["repair_notes"] = list(artifact.get("repair_notes") or []) + notes
        artifact["replanned_scenes"] = sorted(set(list(artifact.get("replanned_scenes") or []) + [sid]))
        tasks.save_artifact(project, task["id"], artifact, pipe=pipe)
    except tasks.CapabilityTaskError:
        raise
    except Exception as exc:
        back(f"{type(exc).__name__}: {exc}")
    return tasks.transition(project, task["id"], "needs_approval", detail=f"scene {sid} re-planned ({len(mine_shots)} shots); the rest of the plan is as it was.", pipe=pipe)


def s_flags_ok(shots, sid, msg):
    shot = next((s for s in shots if str(s.get("id")) == str(sid)), {})
    fo = shot.get("flags_ok")
    return fo is True or (isinstance(fo, list) and any(str(w) in str(msg) for w in fo))


def _archive(directory, relative, task_id, pipe):
    """Keep a copy of a canonical file before an approved redo replaces it (agents archive, they do not delete)."""
    import datetime
    src = os.path.join(directory, relative)
    if not os.path.isfile(src):
        return
    stamp = datetime.date.today().isoformat()
    dst = os.path.join(pipe, "_to_delete", f"{stamp}-replaced-by-{task_id}", os.path.basename(directory), relative)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(src, encoding="utf-8") as fh:
        write_text(dst, fh.read())


def _load(path):
    return tasks._load(path)      # Dec 16: the cached reader (a fresh copy each call); this one re-parsed 80 files a page load


def _group(directory, group_id):
    data = _load(os.path.join(directory, "groups.yaml"))
    rows = data.get("groups") if isinstance(data, dict) else data
    for row in rows or []:
        if str(row.get("id")) == str(group_id):
            return row
    raise tasks.CapabilityTaskError(f"group not found: {group_id}")


def _seat(seat_id):
    seat = room.seat_map().get(seat_id)
    if not seat:
        raise tasks.CapabilityTaskError(f"seat not found: {seat_id}")
    return seat


def _write_system(path, card, instruction):
    with open(card, encoding="utf-8") as source:
        write_text(path, source.read() + "\n\n" + instruction.strip() + "\n")


def _source_lines(task, pipe):
    """Give the seat paths it can actually open from its project working directory."""
    root = os.path.dirname(pipe)
    kp = task["knowledge_pack"]
    paths = kp.get("read_sources") or [row["path"] for row in kp["sources"]]
    lines = [f"- {os.path.join(root, p)}" for p in paths]
    if (kp.get("library_selection") or {}).get("move_catalog"):
        lines.append("The move index points to individual cards. For any extra move you choose, open "
                     "only move-cards/<id>.yaml beside the index. Studio records each added read.")
    return "\n".join(lines)


CARRY_FILE, CARRY_ALL = 40000, 200000


def _carry(task, pipe, source_lines):
    """The pack's text files, printed into the prompt so the seat does not open them one at a time. Dec 16 (usage log,
    luozhen-yangye-3, Dec 12): each beat direction, beat prompt and take review opened 15 to 30 files a call, and six beat
    prompts were once thrown away for one file left unopened. A file over 40 KB, anything past 200 KB in all, and every
    image or clip stays on the reading list. Returns the prompt block, the files carried, and the list still to open."""
    root = os.path.dirname(pipe)
    kp = task["knowledge_pack"]
    block, carried, left = "", [], CARRY_ALL
    for rel in kp.get("read_sources") or [row["path"] for row in kp["sources"]]:
        full = os.path.join(root, rel)
        if not rel.endswith((".md", ".yaml", ".yml", ".csv", ".txt", ".json")) or not os.path.isfile(full):
            continue
        size = os.path.getsize(full)
        if size > CARRY_FILE or size > left:
            continue
        try:
            with open(full, encoding="utf-8") as fh:
                text = fh.read()
        except UnicodeDecodeError:
            continue
        block += f"\n\n=== {rel} ===\n{text}"
        carried.append(full)
        left -= size
    if not carried:
        return "", [], source_lines
    rest = "\n".join(line for line in source_lines.splitlines() if not any(line.endswith(x) for x in carried))
    still = [line for line in rest.splitlines() if line.startswith("- ")]
    rest = rest if still else "(nothing left to open: every file of the pack is printed below)\n" + rest
    return ("\n\nKnowledge pack files, already open in this prompt (do not Read these files again):" + block), carried, rest.strip()


def _verify_execution(project, task, result, card, pipe, *, required_sources=None, required_reads=None, receipt_file="execution.yaml", only_sources=None, soft=False, injected=(), reads_optional=False):
    """Fail closed unless the seat's trace proves it retrieved its assigned knowledge."""
    try:
        tasks.execution_receipt(
            project,
            task["id"],
            (result.get("meta") or {}).get("tool_evidence") or [],
            injected_sources=[card, *injected],
            required_sources=required_sources,
            required_reads=required_reads,
            only_sources=only_sources,
            receipt_file=receipt_file,
            reads_optional=reads_optional,
            pipe=pipe,
        )
    except tasks.CapabilityTaskError as exc:
        if soft:               # the caller may try once more before the task is given up
            return exc
        return tasks.transition(project, task["id"], "failed", detail=str(exc), pipe=pipe)
    return None


def _run_seat_artifact(project, capability, seat_id, group, model, schema, instruction, pipe):
    directory = tasks.project_dir(project, pipe)
    task = tasks.prepare(project, capability, scope={"group": group["id"]}, inputs={"group": group}, model=model, runner="studio_seat_task", pipe=pipe)
    tasks.transition(project, task["id"], "running", pipe=pipe)
    seat = _seat(seat_id)
    carry_block, carried, source_lines = _carry(task, pipe, _source_lines(task, pipe))
    all_carried = bool(carried) and not any(line.startswith("- ") for line in source_lines.splitlines())
    card = os.path.join(pipe, "team", seat["card"])
    system = os.path.join(directory, task["artifact_dir"], "system.md")
    _write_system(system, card, "This is a Studio production task, not a Room reply. Produce the complete artifact requested by the response schema. Do not use the Room brevity rules. Do not edit project files.")
    prompt = f"""{instruction}

Studio selected and fingerprinted this knowledge pack. Reopen every source during this task:
{source_lines}

Group plan:
{yaml.safe_dump(tasks.task_pack.slim_group(group), allow_unicode=True, sort_keys=False)}
{carry_block}
"""
    result = room.call_seat(seat, "task", prompt, system, directory, room=str(project), turn=task["id"], response_schema=schema)
    if result.get("status") != "ok":
        return tasks.transition(project, task["id"], "failed", detail=result.get("error") or result.get("status"), pipe=pipe)
    exc = _verify_execution(project, task, result, card, pipe, soft=True, injected=carried, reads_optional=all_carried)
    if isinstance(exc, Exception):
        # Dec 12 (tester, luozhen-yangye-3): all six beat prompts were thrown away because the seat did not reopen one or two
        # project files (prompts.yaml, source/source-provenance.yaml). Like the Cinematographer's first plan (Dec 10), one more
        # try names what was skipped before the work is given up.
        if "skipped required knowledge" not in str(exc) and "no successful Read" not in str(exc):
            return tasks.transition(project, task["id"], "failed", detail=str(exc), pipe=pipe)
        tasks.set_progress(project, task["id"], "reading the files it skipped", pipe=pipe)
        result = room.call_seat(seat, "task", prompt + f"\n\nYour last answer was refused: {exc}. Open every file in the list above with Read "
                                "(those first), then answer.", system, directory, room=str(project), turn=task["id"] + "-reread", response_schema=schema)
        if result.get("status") != "ok":
            return tasks.transition(project, task["id"], "failed", detail=result.get("error") or result.get("status"), pipe=pipe)
        failed = _verify_execution(project, task, result, card, pipe, receipt_file="execution-reread.yaml", injected=carried, reads_optional=all_carried)
    else:
        failed = exc
    if failed:
        return failed
    tasks.save_artifact(project, task["id"], result["artifact"], pipe=pipe)
    return tasks.transition(project, task["id"], "needs_approval", detail=f"{capability} staged for approval.", pipe=pipe)



FLOOR_SCHEMA = {
    "type": "object", "properties": {
        "floor_plans": {"type": "array", "items": {"type": "object", "properties": {
            "id": {},
            "rooms": {"type": "array", "items": {"type": "object", "properties": {
                "id": {"type": "string"}, "name": {"type": "string"}, "look": {"type": "string"}}, "required": ["id", "name", "look"]}},
            "doors": {"type": "array", "items": {"type": "object", "properties": {
                "a": {"type": "string"}, "b": {"type": "string"}, "via": {"type": "string"}}, "required": ["a", "b"]}}},
            "required": ["id", "rooms", "doors"]}},
    }, "required": ["floor_plans"],
}
FLOOR_INSTRUCTION = """Design the set geography for this film: one floor plan per scene (set) in scenes.yaml, the way a production designer
hands a director the set before anyone plans shots.

For each scene give: id (the scene's id exactly as scenes.yaml has it), rooms [{id, name, look}], and doors [{a, b, via}].
Studio will choose and approve a master image separately for each room.
- Use the fewest rooms the story needs. One room is the right answer whenever the people do not have to travel. Add a second
  room only when the script has someone moving between spaces or being seen from another space.
- look: one or two concrete sentences (architecture, materials, ceiling, windows, light, signature features, what is on the
  walls) that will be pasted word for word into every still of that room. Do not mention people or the camera. Two rooms of
  one scene must look like parts of the same building.
- doors: only openings people and the camera can actually pass (archway, door, corridor). a and b are room ids from the
  same scene. A scene with one room has no doors.
- Keep what scenes.yaml already says about the set (geometry, anti_tiling, props, set dressing); do not invent new story."""

REVIEW_SCHEMA = {
    "type": "object", "properties": {
        "verdict": {"type": "string", "enum": ["pass", "revise"]},
        "findings": {"type": "array", "items": {"type": "object", "properties": {
            "shot": {"type": "string"}, "problem": {"type": "string"}, "fix": {"type": "string"}, "blocker": {"type": "boolean"}},
            "required": ["shot", "problem", "fix", "blocker"]}},
    }, "required": ["verdict", "findings"],
}
REVIEW_INSTRUCTION = """You are the script supervisor reviewing the Cinematographer's shot list before anything is generated. Studio has already
checked the paperwork (every shot has a room, a camera move and a connection; rooms joined by a door). You check what code
cannot: does each cut read to a viewer who sees only the finished film?

For every cut, ask: can the viewer tell where we are and how we got here? Do the people stay the same, with the same props,
costume state, screen direction and eyelines? Does the connection chosen suit the story (a follow where we should feel her
walk, a reveal where we should discover him), or is a hard cut being used to skip something the viewer needs? Does a clip
that is meant to move the camera say how, in its motion_prompt?

List findings only for real problems: shot id, problem, a concrete fix, and blocker true when a viewer would be confused. Do
not repeat the paperwork checks. Do not suggest new story. verdict is pass only when there are no blockers."""


def _sub_call(project, task, seat_id, tag, prompt, schema, directory, pipe):
    """A second or third seat inside one staged task (the Production designer before the Cinematographer, the Script
    supervisor after). Studio's own lints, not the seat's word, decide whether its work is complete."""
    seat = _seat(seat_id)
    card = os.path.join(pipe, "team", seat["card"])
    system = os.path.join(directory, task["artifact_dir"], f"system-{tag}.md")
    _write_system(system, card, "This is a Studio production task. Return the complete structured artifact requested by the response schema. Do not edit project files; Grace approves the staged result first.")
    root = os.path.dirname(pipe)
    only = [card]
    if seat_id == "production_designer":
        only.append(os.path.join(directory, "scenes.yaml"))
        only.extend(os.path.join(root, row["path"]) for row in task["knowledge_pack"]["sources"]
                    if row["source"] == "kb/guzhuang/architecture.md")
    sources = "\n".join(f"- {path}" for path in only)
    result = room.call_seat(seat, "task", prompt + "\n\nOpen the assigned sources before responding:\n" + sources,
                            system, directory, room=str(project), turn=f"{task['id']}-{tag}", response_schema=schema)
    if result.get("status") == "ok":
        try:
            tasks.execution_receipt(project, task["id"], (result.get("meta") or {}).get("tool_evidence") or [],
                                    injected_sources=[card], only_sources=only, required_sources=only,
                                    receipt_file=f"execution-{tag}.yaml", pipe=pipe)
        except tasks.CapabilityTaskError as exc:
            return {"status": "error", "error": str(exc)}
    return result


def _scene_rows(directory):
    path = os.path.join(directory, "scenes.yaml")
    doc = _load(path) if os.path.isfile(path) else {}
    # Dec 8: the bibles step writes scenes keyed "scene": 1; the shot plan looked for "id" and stopped with "no scenes".
    # Give every row an id (same as its scene number) and save it, so both spellings work from here on.
    fixed = False
    for r in (doc.get("scenes") or []):
        if isinstance(r, dict) and r.get("id") is None and r.get("scene") is not None:
            r["id"] = r["scene"]
            fixed = True
    if fixed:
        _write_yaml(directory, "scenes.yaml", doc)
    return [r for r in (doc.get("scenes") or []) if isinstance(r, dict) and r.get("id") is not None]


def _design_sets(project, task, directory, pipe):
    """-> (floor_plans, error). Reuses floor plans already in scenes.yaml when every scene has a sound one; otherwise the
    Production designer draws them, with two repair rounds against geography.floor_problems."""
    import geography
    rows = _scene_rows(directory)
    if not rows:
        return None, "scenes.yaml has no scenes: build the visual bibles first"
    have = [{"id": r["id"], **r["floor_plan"]} for r in rows if r.get("floor_plan")]
    if len(have) == len(rows) and not any(geography.floor_problems(r) for r in rows):
        return have, None
    spec_path = os.path.join(directory, "source", "script-spec.yaml")
    script = open(spec_path, encoding="utf-8").read()[:6000] if os.path.isfile(spec_path) else ""
    brief = yaml.safe_dump([{k: r.get(k) for k in ("id", "name", "geometry", "anti_tiling", "props_set_dressing") if r.get(k)} for r in rows], allow_unicode=True, sort_keys=False)[:9000]
    prompt = f"""{FLOOR_INSTRUCTION}

Scenes in scenes.yaml:
{brief}

Script (for where people move):
{script}
"""
    note = ""
    plans = None
    for attempt in range(3):
        tasks.set_progress(project, task["id"], f"Production designer · floor plans, try {attempt + 1} of 3", pipe=pipe)
        result = _sub_call(project, task, "production_designer", f"floor{attempt}", prompt + note, FLOOR_SCHEMA, directory, pipe)
        if result.get("status") != "ok":
            return None, f"the Production designer could not draw the floor plans: {result.get('error') or result.get('status')}"
        plans = (result.get("artifact") or {}).get("floor_plans") or []
        merged = _merge_floor_plans({"scenes": rows}, plans)
        by_id = {r["id"]: r for r in merged["scenes"]}
        problems = [f"scene {r['id']}: {m}" for r in rows for m in geography.floor_problems(by_id[r["id"]])]
        if not problems:
            return plans, None
        note = "\n\nStudio checked your floor plans and found these problems. Return all the floor plans again, corrected:\n- " + "\n- ".join(problems[:20])
    return plans, "the Production designer's floor plans still had problems after three tries: " + "; ".join(problems[:4])


def _supervisor_review(project, task, directory, pipe, artifact):
    """The Script supervisor reads the finished shot list against the floor plans. -> {verdict, findings} or None."""
    rows = [{k: s.get(k) for k in ("id", "scene", "room", "framing", "camera_move", "connection", "subject_action", "motion_prompt", "transition_out", "make", "refs", "offscreen_props", "prop_states") if s.get(k) is not None}
            for s in artifact.get("shots") or []]
    prompt = f"""{REVIEW_INSTRUCTION}

Floor plans:
{yaml.safe_dump(artifact.get('floor_plans') or [], allow_unicode=True, sort_keys=False)}

Recurring prop proposals:
{yaml.safe_dump(artifact.get('recurring_props') or [], allow_unicode=True, sort_keys=False)}

Shot list in order:
{yaml.safe_dump(rows, allow_unicode=True, sort_keys=False)}
Flag any action that contradicts the declared prop state, including when the contradiction uses different words.
"""
    tasks.set_progress(project, task["id"], "Script supervisor · reading the cuts", pipe=pipe)
    result = _sub_call(project, task, "script_supervisor", "review", prompt, REVIEW_SCHEMA, directory, pipe)
    if result.get("status") != "ok":
        return {"_error": result.get("error") or result.get("status") or "Script supervisor review failed"}
    return result.get("artifact")


def _norm(text):
    return " ".join(str(text or "").lower().replace("-", " ").split())


def story_options_problem(artifact, candidates, retrieval, *, mode, setting):
    """Why a staged source brief breaks Grace's Dec 10 rules, or None. Deterministic, run before she sees it."""
    if mode == "keep":
        if artifact.get("directions") or artifact.get("suggestions"):
            return "Keep my story was chosen: return one faithful brief, no directions."
        return None if str(artifact.get("source_brief") or "").strip() else "The faithful brief is empty."
    yours = artifact.get("yours") or {}
    if not str(yours.get("source_brief") or "").strip():
        return "Card 1 must be Grace's own story as written."
    suggestions = artifact.get("suggestions") or []
    if not 1 <= len(suggestions) <= 2:
        return "Suggest mode needs one or two Studio suggestions besides Grace's version."
    if artifact.get("source_setting") and artifact.get("source_setting") != setting:
        return f"The Showrunner read the source as {artifact.get('source_setting')}, but the project is {setting}. Run it again."
    allowed = {row["path"]: row["library"] for row in candidates or []}
    for row in suggestions:
        name = row.get("title") or row.get("id")
        if row.get("setting") != setting:
            return f"Suggestion '{name}' changes the setting to {row.get('setting')}; it must stay {setting}."
        if _norm(row.get("genre")) != _norm(artifact.get("source_genre")):
            return f"Suggestion '{name}' changes the genre ({row.get('genre')} instead of {artifact.get('source_genre')}); that is not a valid difference."
        if row.get("differs_by") not in DIFFERS_BY or not str(row.get("difference") or "").strip():
            return f"Suggestion '{name}' must say in one line how it differs: point of view, structure, or what is shown or withheld."
        used = row.get("used") or []
        if retrieval.get("status") == "matched":
            if len(used) < 2:
                return f"Suggestion '{name}' must use at least two of the library cards Studio offered."
            if any(item.get("path") not in allowed or item.get("library") != allowed.get(item.get("path")) for item in used):
                return f"Suggestion '{name}' cited a card outside the ones that fit this project."
        elif used:
            return f"Suggestion '{name}' cited library cards although too few fit; it should invent instead."
    if retrieval.get("status") != "matched" and not str(artifact.get("library_gap") or "").strip():
        return "Too few library cards fit: say so in library_gap."
    return None


def story_directions(artifact, setting):
    """The cards Grace picks from: hers first, then Studio's suggestions, each labelled."""
    yours = artifact.get("yours") or {}
    cards = [{"id": "yours", "origin": "grace", "label": "Your story", "title": yours.get("title"), "hook": yours.get("hook"),
              "premise": yours.get("premise"), "source_brief": yours.get("source_brief"), "setting": setting, "used": [], "invented": []}]
    for i, row in enumerate(artifact.get("suggestions") or [], 1):      # Studio numbers them: never "yours", never twice
        cards.append({**row, "id": f"studio-{i}", "origin": "studio", "label": "Studio's suggestion", "setting": setting})
    return cards


def run_preproduction(project, capability, pipe=tasks.PIPE, revision=None):
    spec = PREPRODUCTION.get(capability)
    if not spec:
        raise tasks.CapabilityTaskError(f"no preproduction runner for {capability}")
    if capability == "staging":      # AGE-445: one scene per call, its own checks and review
        import staging_step
        return staging_step.run_staging(project, pipe, revision)
    if capability == "plan_shots":   # AGE-445: a project that needs staging sheets does not get a shot plan without them (it would invent its own cameras and moves)
        import staging_step
        why = staging_step.plan_blocked(project, pipe)
        if why:
            raise tasks.CapabilityTaskError(why)
    directory = tasks.project_dir(project, pipe)
    task_inputs = {"project": str(project)}
    library_candidates = []
    mode, setting = None, None
    if capability == "develop_source":
        config = _load(os.path.join(directory, "project.yaml"))
        mode = story_mode(config)
        if not mode:
            raise tasks.CapabilityTaskError("Choose Keep my story as written, or Suggest other directions too.")
        query_parts = []
        for relative in ("project.yaml", "source/idea.md", "source/story.md", "source/script.md", "source/script-text.txt"):
            path = os.path.join(directory, relative)
            if os.path.isfile(path):
                query_parts.append(open(path, encoding="utf-8").read()[:20000])
        # Dec 10: the setting comes first, from the source, before any retrieval
        setting = tasks.project_setting(config)
        if (config.get("project") or config).get("setting_by") == "showrunner":
            setting = None                       # read again: the source may have changed since the last read
        stated = {"setting": setting, "from": "project"} if setting else None
        if not setting:
            answer = state_setting(project, directory, "\n".join(query_parts[1:]) or "\n".join(query_parts), pipe)
            setting = answer.get("setting")
            if setting not in ("period", "modern"):
                raise tasks.CapabilityTaskError("The Showrunner could not read period or modern from the source. Try again.")
            save_project_setting(project, setting, pipe, by="showrunner")
            stated = {"setting": setting, "from": "showrunner", "why": answer.get("why")}
        task_inputs["story_mode"] = mode
        task_inputs["setting"] = stated
        if mode == "suggest":
            root = os.path.dirname(pipe)
            try:
                if library_labels.unlabelled(root):      # a card nobody labelled yet gets its label before retrieval
                    task_inputs["labelling"] = {k: v for k, v in library_labels.label(root).items() if k != "shelf"}
            except Exception as exc:                     # an unlabelled card is not offered; the review shows how many
                task_inputs["labelling"] = {"error": str(exc)[:300]}
            excluded, recent = knowledge_feedback.recent_picked_sources(project, pipe)
            # Dec 10: story directions draw on story concepts only; look and technique shelves shape later steps
            library_candidates = knowledge_retrieval.retrieve(root, "\n".join(query_parts), setting=setting, exclude=excluded,
                                                              libraries=STORY_LIBRARIES)
            task_inputs["library_candidates"] = library_candidates
            task_inputs["knowledge_retrieval"] = knowledge_retrieval.state(library_candidates, setting)
            task_inputs["no_repeats"] = {"excluded": excluded, "from_projects": recent}
            task_inputs["shelf"] = library_labels.shelf(root)
    if revision:
        task_inputs["revision"] = {"answers": revision.get("answers") or []}
    task = tasks.prepare(project, capability, scope={"project": str(project)}, inputs=task_inputs, runner="studio_seat_task", pipe=pipe)
    tasks.transition(project, task["id"], "running", pipe=pipe)
    seat = _seat(spec["seat"])
    source_lines = _source_lines(task, pipe)
    card = os.path.join(pipe, "team", seat["card"])
    system = os.path.join(directory, task["artifact_dir"], "system.md")
    _write_system(system, card, "This is a Studio production task. Return the complete structured artifact requested by the response schema. Do not edit project files; Grace approves the staged result first.")
    revision_note = ""
    if revision:
        revision_note = f"""

Grace reviewed the previous draft and answered its questions. Revise the complete artifact around these decisions. Do not ask these questions again, and do not merely append the answers: make the brief internally consistent with them.

Decisions:
{yaml.safe_dump(revision.get('answers') or [], allow_unicode=True, sort_keys=False)}

Previous staged artifact:
{yaml.safe_dump(revision.get('artifact') or {}, allow_unicode=True, sort_keys=False)}
"""
    library_note = ""
    retrieval = task_inputs.get("knowledge_retrieval") or {}
    if capability == "develop_source" and mode == "suggest" and retrieval.get("status") == "matched":
        library_note = ("For each Studio suggestion, use at least two of these library cards. They all fit a " + str(setting) + " story. "
                        "Cite only paths from this list, explain why each shaped the suggestion, put everything else in invented, "
                        "and leave library_gap empty:\n" + yaml.safe_dump(library_candidates, allow_unicode=True, sort_keys=False))
    elif capability == "develop_source" and mode == "suggest":
        library_note = ("Too few library cards fit a " + str(setting) + " story (" + str(retrieval.get("candidate_count", 0)) + " found). "
                        "Do not cite or force unrelated cards. Return an empty used list for every suggestion, invent instead, "
                        "and say so in library_gap in one sentence.")
    floor_plans, floor_note = None, ""
    if capability == "plan_shots":
        import geography
        pf = os.path.join(directory, "project.yaml")
        if geography.required(_load(pf) if os.path.isfile(pf) else {}):
            floor_plans, floor_err = _design_sets(project, task, directory, pipe)
            if floor_err:
                return tasks.transition(project, task["id"], "failed", detail=floor_err, pipe=pipe)
            floor_note = "\n\nFloor plans from the Production designer (use exactly these rooms and doors; set room on every camera shot from them):\n" + yaml.safe_dump(floor_plans, allow_unicode=True, sort_keys=False)
    names, staged = None, None
    if capability == "plan_shots":
        # Dec 10: scene, room, prop and shot names are fixed choices built from this project's own files
        names = project_names(directory, floor_plans=floor_plans)
        import staging_step
        staged = staging_step.staged_scenes(directory)
        if staged:
            floor_note += staging_step.handoff_note(staged)
        floor_note += ("\n\nNames you must use. scene is always a scene id below, never a room; room is one of that scene's rooms; "
                       "there is one blocking map per scene, covering all its rooms:\n" + plan_names.describe(names)
                       + ("\n" + _plan_limit_line(directory) if _plan_limit_line(directory) else ""))
        sp = os.path.join(directory, "shots.yaml")
        have = (_load(sp).get("shots") if os.path.isfile(sp) else None) or []
        if len(have) >= 2:
            floor_note += ("\n\nA plan already exists in shots.yaml and has stills and clips made from it. Keep every shot id and what it already says "
                           "(time, beat, framing, composition, subject_action, emotion, blocking, camera_setup, keeper files) unless a connection "
                           "needs it changed. Add room, camera_move and connection to every shot. Where two shots sit in different rooms or looks "
                           "with nothing joining them, fix it by the smallest change: put both in one room, or add the camera move that joins "
                           "them to the shot's motion_prompt, or add one bridging shot with a new id (for example S03b). Say in notes what you changed and why.")
    instruction, schema = spec["instruction"], spec["schema"]
    if capability == "plan_shots":
        schema = plan_names.schema(schema, names, known_shots=len(names["shots"]) >= 2,
                                   known_props=any(names["props"].values()))
        if staged:       # AGE-445: a shot's camera_setup is a fixed choice from its scene's sheet
            schema["properties"]["shots"]["items"]["properties"]["camera_setup"] = {"enum": staging_step.camera_choices(staged) + [None]}
            _m = {"enum": staging_step.mark_choices(staged) + [None]}      # a place in a shot is a mark of the sheet, never invented
            schema["properties"]["shots"]["items"]["properties"]["blocking"] = {"type": ["object", "null"], "additionalProperties": {
                "type": "object", "properties": {"start": _m, "end": _m, "at": _m}}}
        tasks.set_progress(project, task["id"], "Cinematographer · first plan", pipe=pipe)
    if capability == "develop_source":
        instruction, schema = ((DEVELOP_KEEP_INSTRUCTION, DEVELOP_KEEP_SCHEMA) if mode == "keep" else
                               (DEVELOP_SUGGEST_INSTRUCTION.format(setting=setting), DEVELOP_SUGGEST_SCHEMA))
    craft_block, inlined = "", []
    if capability == "plan_shots":
        # Dec 11 (tester): the Cinematographer skipped its craft files and the whole first draft was written twice (about 8 min, $0.90).
        # The craft files go into the prompt itself, so there is nothing to skip; only a file too big to carry (over 40 KB) is still opened.
        kp0 = task["knowledge_pack"]
        derived = {row["path"] for row in kp0.get("scoped_files") or [] if str(row["source"]).startswith("kb/")}
        root0 = os.path.dirname(pipe)
        for rel in kp0.get("read_sources", [row["path"] for row in kp0["sources"]]):
            full = os.path.join(root0, rel)
            if (rel.startswith("kb/") or rel in derived) and os.path.isfile(full) and os.path.getsize(full) <= 40000:
                with open(full, encoding="utf-8") as fh:
                    craft_block += f"\n\n=== {rel} ===\n{fh.read()}"
                inlined.append(full)
        # Dec 16 (usage log): after the craft files went into the prompt the first draft still spent 20 to 36 turns opening
        # the project's own files and the seat cards one at a time (7 to 11 minutes a draft, the largest Claude cost since
        # Dec 9). They ride in the prompt too, up to 40 KB each and 200 KB in all; anything bigger is still opened.
        carried, project_block, room_left = [], "", 200000 - len(craft_block.encode("utf-8"))
        for rel in kp0.get("read_sources", [row["path"] for row in kp0["sources"]]):
            full = os.path.join(root0, rel)
            if full in inlined or not os.path.isfile(full) or not rel.endswith((".md", ".yaml", ".yml", ".csv", ".txt", ".json")):
                continue
            size = os.path.getsize(full)
            if size <= 40000 and size <= room_left:
                with open(full, encoding="utf-8") as fh:
                    project_block += f"\n\n=== {rel} ===\n{fh.read()}"
                carried.append(full)
                room_left -= size
        if inlined or carried:
            gone = inlined + carried
            keep = {line for line in source_lines.splitlines() if not any(line.endswith(x) for x in gone)}
            source_lines = "\n".join(line for line in source_lines.splitlines() if line in keep)
        if inlined:
            craft_block = ("\n\nCraft knowledge, already open in this prompt (do not Read these files again):" + craft_block)
        if carried:
            craft_block += ("\n\nThe project's own files and the seat cards, already open in this prompt (do not Read these files again):" + project_block)
    prompt = f"""{instruction}

Studio selected and fingerprinted the complete knowledge pack below. Reopen every source now; earlier session reading does not count:
{source_lines}{craft_block}

Your result will become the canonical input to the next production stage after approval. Be concrete, internally consistent, and production-ready.
For open_questions, include only decisions that truly require Grace. Resolve ordinary craft and implementation choices yourself. Ask at most three concise questions.
{library_note}
{revision_note}{floor_note}
"""
    # AGE-445, last in Grace's order: with the cameras decided on the staging sheets, the Cinematographer's first call no longer
    # has to think them out, so its thinking is capped (team/settings.yaml plan_first_effort). An unstaged project keeps the CLI default.
    first_effort = (room.settings().get("plan_first_effort") or None) if capability == "plan_shots" and staged else None
    result = room.call_seat(seat, "task", prompt, system, directory, room=str(project), turn=task["id"], response_schema=schema,
                            **({"effort": first_effort} if first_effort else {}))
    if result.get("status") != "ok":
        return tasks.transition(project, task["id"], "failed", detail=result.get("error") or result.get("status"), pipe=pipe)
    cited_sources = []
    if capability == "develop_source":
        cited_sources = [row.get("path") for direction in (result.get("artifact") or {}).get("suggestions") or []
                         for row in direction.get("used") or [] if row.get("path")]
    if capability == "plan_shots":
        # Dec 10 (tester): a whole 12-minute, $0.86 first draft was thrown away because the Cinematographer did not reopen the project's own
        # files (source brief, source record), which its prompt already carries. Only the craft files are proof of reading; one more try
        # names what was skipped before the draft is given up.
        kp = task["knowledge_pack"]
        derived_craft = {row["path"] for row in kp.get("scoped_files") or []
                         if str(row["source"]).startswith("kb/")}
        craft = [os.path.join(os.path.dirname(pipe), path)
                 for path in kp.get("read_sources", [row["path"] for row in kp["sources"]])
                 if path.startswith("kb/") or path in derived_craft]
        exc = _verify_execution(project, task, result, card, pipe, only_sources=craft, required_sources=craft, soft=True, injected=inlined,
                                reads_optional=bool(inlined) and not (set(craft) - set(inlined)))
        if isinstance(exc, Exception):
            if "skipped required knowledge" not in str(exc) and "no successful Read" not in str(exc):
                return tasks.transition(project, task["id"], "failed", detail=str(exc), pipe=pipe)
            tasks.set_progress(project, task["id"], "Cinematographer · reading the craft files it skipped", pipe=pipe)
            result = room.call_seat(seat, "task", prompt + f"\n\nYour last answer was refused: {exc}. Open those files with Read first, then answer.", system, directory,
                                    room=str(project), turn=task["id"] + "-reread", response_schema=schema, **({"effort": first_effort} if first_effort else {}))
            if result.get("status") != "ok":
                return tasks.transition(project, task["id"], "failed", detail=result.get("error") or result.get("status"), pipe=pipe)
            failed = _verify_execution(project, task, result, card, pipe, only_sources=craft, required_sources=craft, receipt_file="execution-reread.yaml", injected=inlined,
                                       reads_optional=bool(inlined) and not (set(craft) - set(inlined)))
        else:
            failed = exc
    else:
        failed = _verify_execution(project, task, result, card, pipe, required_sources=cited_sources)
    if failed:
        return failed
    if capability == "plan_shots" and floor_plans:
        result["artifact"]["floor_plans"] = floor_plans
    if capability == "plan_shots":
        # Check the plan the way the plan gate will, and send it back to the seat before Grace sees it (rule 3: the
        # builder never grades; Studio's own gate does). Dec 10, 11:42 pm (Grace): repair runs only for blockers (missing fields, a setup
        # or place not on the sheet, a screen-side flip), one round, as a patch merged into the existing shots. Everything else is advice.
        artifact = result.get("artifact") or {}
        repair_notes = []
        for attempt in range(1):
            problems = plan_problems(directory, artifact)
            if not problems:
                break
            tasks.set_progress(project, task["id"], f"Cinematographer · repair round · {len(problems)} problem{'' if len(problems) == 1 else 's'}", pipe=pipe)
            artifact, error = _repair(project, task, seat, card, directory, pipe, artifact, problems,
                                      project_names(directory, artifact, floor_plans), floor_plans, schema, f"fix{attempt + 1}")
            if error:
                repair_notes.append(f"Repair round {attempt + 1} did not finish ({error}); these problems are from the plan before it.")
                break
        _fill_prop_states(directory, artifact)
        result["artifact"] = artifact
        advice_lines = []
        problems = plan_problems(directory, artifact, advice_lines)
        # Dec 7, 23:52: after Studio's own checks pass, the Script supervisor reads the cuts as a viewer would. Dec 10, 11:42 pm: what it
        # finds is advice shown in Review; it never blocks and never sends the plan back for repair.
        if floor_plans and not problems:
            review = _supervisor_review(project, task, directory, pipe, result["artifact"])
            if (review or {}).get("_error"):
                return tasks.transition(project, task["id"], "failed", detail=review["_error"], pipe=pipe)
            if review:
                result["artifact"]["supervisor_review"] = review
                advice_lines = advice_lines + [f"Script supervisor, {f.get('shot')}: {f.get('problem')} Fix: {f.get('fix')}" for f in review.get("findings") or []]
        if repair_notes:
            result["artifact"]["repair_notes"] = repair_notes
        # Dec 10: a missing reference picture is not something the plan's authors can repair; it waits for Grace
        # Dec 10 (tester): it blocks making the stills, not approving the plan, so it is an open risk and not a problem
        advice_lines = advice_lines + missing_reference_problems(directory, _load(os.path.join(directory, "project.yaml")) if os.path.isfile(os.path.join(directory, "project.yaml")) else {})
        if advice_lines:
            grouped = plan_names.group_advice(advice_lines)
            result["artifact"]["open_risk_groups"] = grouped
            result["artifact"]["open_risks"] = list(result["artifact"].get("open_risks") or []) + [x for g in grouped for x in g["items"]]
        if problems:
            result["artifact"]["studio_check"] = problems
            result["artifact"]["studio_check_groups"] = plan_names.group_problems(problems)
    if capability == "develop_source":
        artifact = result.get("artifact") or {}
        problem = story_options_problem(artifact, library_candidates, retrieval, mode=mode, setting=setting)
        if problem:
            return tasks.transition(project, task["id"], "failed", detail=problem, pipe=pipe)
        artifact["story_mode"], artifact["setting_read"] = mode, task_inputs.get("setting")
        if mode == "suggest":
            artifact["directions"] = story_directions(artifact, setting)
            artifact["library"] = {"shelf": task_inputs.get("shelf"), "fitting": len(library_candidates), "setting": setting,
                                   "left_out_recent": len((task_inputs.get("no_repeats") or {}).get("excluded") or []),
                                   "recent_projects": (task_inputs.get("no_repeats") or {}).get("from_projects") or [],
                                   "gap": artifact.get("library_gap") or None}
        result["artifact"] = artifact
    tasks.save_artifact(project, task["id"], result["artifact"], pipe=pipe)
    return tasks.transition(project, task["id"], "needs_approval", detail=f"{capability.replace('_', ' ')} staged for review; no canonical production files changed.", pipe=pipe)


def revise_preproduction(project, task_id, answers, pipe=tasks.PIPE):
    """Reject one staged draft and run the same capability again with Grace's decisions."""
    task = tasks.load_task(project, task_id, pipe)
    capability = task.get("capability")
    if capability not in PREPRODUCTION or task.get("status") != "needs_approval":
        raise tasks.CapabilityTaskError("only a staged preproduction artifact can be revised")
    directory = tasks.project_dir(project, pipe)
    artifact = _artifact(directory, task)
    questions = [str(x).strip() for x in artifact.get("open_questions") or [] if str(x).strip()]
    by_question = {str(x.get("q") or "").strip(): str(x.get("a") or "").strip() for x in answers or [] if isinstance(x, dict)}
    missing = [q for q in questions if not by_question.get(q)]
    if missing:
        raise tasks.CapabilityTaskError(f"answer every open question before revision ({len(missing)} left)")
    decisions = [{"q": q, "a": by_question[q]} for q in questions]
    tasks.transition(project, task_id, "rejected", detail="Grace answered the open questions; Studio is preparing a revised artifact.", pipe=pipe)
    return run_preproduction(project, capability, pipe=pipe, revision={"answers": decisions, "artifact": artifact})


def preproduction_state(project, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe)
    legacy_production = _has_rows(os.path.join(directory, "shots.yaml"), "shots")
    checks = {
        "develop_source": os.path.isfile(os.path.join(directory, "source", "source-brief.md")) or (legacy_production and _dir_has_files(os.path.join(directory, "source"))),
        "design_structure": os.path.isfile(os.path.join(directory, "source", "script-spec.yaml")) or (legacy_production and _dir_has_files(os.path.join(directory, "structure"))),
        "build_bibles": os.path.isfile(os.path.join(directory, "bibles", "project-look.yaml")) or (legacy_production and _dir_has_files(os.path.join(directory, "bibles"))),
        "staging": __import__("staging_step").is_done(directory),
        "plan_shots": _has_rows(os.path.join(directory, "shots.yaml"), "shots") and _has_rows(os.path.join(directory, "groups.yaml"), "groups"),
    }
    order = list(PREPRODUCTION)
    next_capability = next((name for name in order if not checks[name]), None)
    latest = {}
    live = ("prepared", "running", "needs_approval")
    for task in tasks.list_tasks(project, pipe):
        cap = task.get("capability")
        if cap not in PREPRODUCTION:
            continue
        # Dec 10: a step set aside ("rejected") when Grace runs it again can tie with the new run on the clock; the card
        # showed "rejected" and an Assign button while the new run worked. A run in flight always beats a set-aside one.
        if cap not in latest or (latest[cap].get("status") == "rejected" and task.get("status") in live):
            latest[cap] = task
    setting = tasks.project_setting(_load(os.path.join(directory, "project.yaml")))
    return {"stages": [{"capability": name, "done": checks[name], "task": latest.get(name)} for name in order],
            "next": next_capability, "complete": next_capability is None, "setting": setting,
            "story_mode": story_mode(_load(os.path.join(directory, "project.yaml")) if os.path.isfile(os.path.join(directory, "project.yaml")) else {})}


def _has_rows(path, key):
    if not os.path.isfile(path):
        return False
    data = _load(path)
    rows = data.get(key) if isinstance(data, dict) else data
    return bool(rows)


def _dir_has_files(path):
    return os.path.isdir(path) and any(files for _base, _dirs, files in os.walk(path))


def _never_words(directory, group):
    """The brief line naming the look words the bible rules out for the people in this beat (Dec 7: G08 and G10 wrote
    "绝不是低位丸子头", and a video model reads the words, not the negation)."""
    try:
        import images, yaml
        shots = {s.get("id"): s for s in (yaml.safe_load(open(os.path.join(directory, "shots.yaml"), encoding="utf-8")) or {}).get("shots") or []}
        lines = []
        for sid in group.get("shots") or []:
            s = shots.get(sid) or {}
            for w in images.frame_people(directory, s):
                words = images.scene_never(directory, w, s.get("scene"))
                line = f"{w}: " + ", ".join(words)
                if words and line not in lines:
                    lines.append(line)
        return ("Never write these words in the prompt, not even to rule them out (the video model reads the words, not the "
                "negation); describe only the look that is right: " + "; ".join(lines) + ".") if lines else ""
    except Exception:
        return ""


def _sent_images(directory, group):
    """The images a beat take carries after its first frame, in order (videogen.shot_masters)."""
    try:
        import videogen
        return [n for _, _, n in videogen.shot_masters(directory, group.get("id"))[0]]
    except Exception:
        return []


def _send_mode(group, directory=None):
    """How the take is sent, in the engineer's brief (Dec 7, G08: the engineer wrote for three reference images while
    Studio sends the beat from its start still as frame one)."""
    if group.get("input_mode") == "reference_images":
        return "How it is sent: reference images only, no first frame; name each attached image 图片1, 图片2 ... by what it shows."
    if group.get("start") == "chain":
        return "How it is sent: the take starts from the last frame of the previous beat's kept take; describe the motion from that frame."
    refs = _sent_images(directory, group) if directory else []
    try:
        import lgc
        anchor = lgc.anchor_id(group)
    except Exception:
        anchor = None
    images = f"图片1 = the approved start still of {anchor or 'the first shot'} (frame one)" + "".join(
        f"; 图片{i} = {name}'s approved reference image (face and proportions)" for i, name in enumerate(refs, 2))
    return (f"How it is sent. Images, in this order and no others: {images}. Describe the motion from that first frame; do not "
            "ask for an opening that differs from it, and do not describe images that are not in this list. If the first frame "
            "must change, say so in open_risks.")


def run_group_prompt(project, group_id, model, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe)
    group = _group(directory, group_id)
    context = prompt_context.group_context(directory, group)
    creative_missing = [row for row in context["missing"] if row["owner"] == "creative_director"]
    if creative_missing:
        return _run_seat_artifact(
            project, "direct_group_prompt", "creative_director", group, model, DIRECTION_SCHEMA,
            "Define this group's story purpose, intended viewer feeling and non-negotiable creative decisions. Do not write the provider prompt. The Seedance engineer will author it after Grace approves this direction.", pipe)
    task = tasks.prepare(project, "write_group_prompt", scope={"group": group_id}, inputs={"group": group, "role_decisions": context}, model=model, runner="studio_seat_task", pipe=pipe)
    tasks.transition(project, task["id"], "running", pipe=pipe)
    seat = _seat("seedance_engineer")
    carry_block, carried, source_lines = _carry(task, pipe, _source_lines(task, pipe))
    all_carried = bool(carried) and not any(line.startswith("- ") for line in source_lines.splitlines())
    card = os.path.join(pipe, "team", seat["card"])
    system = os.path.join(directory, task["artifact_dir"], "system.md")
    _write_system(system, card, "This is a Studio production task, not a Room reply. Produce the complete artifact requested by the response schema. Do not use the Room brevity rules. Do not edit project files.")
    prompt = f"""Write one coherent final video prompt for group {group_id} using model {model}.

Studio has selected and fingerprinted this knowledge pack. Reopen every listed source during this task; earlier session reading does not count:
{source_lines}
{carry_block}

Group plan:
{yaml.safe_dump(tasks.task_pack.slim_group(group), allow_unicode=True, sort_keys=False)}

Approved upstream role decisions and unresolved gaps:
{yaml.safe_dump(context, allow_unicode=True, sort_keys=False)}

Keep one authorial voice. Incorporate approved upstream decisions; do not concatenate role fragments. Return the prompt, the decisions used, and only risks that require review.

{_send_mode(group, directory)}
{_never_words(directory, group)}

The prompt field is exactly the text the video model reads, nothing else: what is seen and heard, in time order. Name attached images only as 图片1, 图片2 ... in upload order. Never put model names, credits, routing, file names or paths, Studio, Grace, team roles, review notes or revision history in it; those belong in decisions_used or open_risks.
"""
    limit = PROMPT_LIMITS.get(str(model))
    if limit:
        prompt += f"\nThe provider takes at most {limit} characters of prompt; stay under {limit - 200}.\n"
    result = room.call_seat(seat, "task", prompt, system, directory, room=str(project), turn=task["id"], response_schema=PROMPT_SCHEMA)
    if result.get("status") != "ok":
        tasks.transition(project, task["id"], "failed", detail=result.get("error") or result.get("status"), pipe=pipe)
        return tasks.load_task(project, task["id"], pipe)
    failed = _verify_execution(project, task, result, card, pipe, injected=carried, reads_optional=all_carried)
    if failed:
        return failed
    problems = prompt_problems((result.get("artifact") or {}).get("prompt"), limit and limit - 100) \
        + group_look_problems(directory, group, (result.get("artifact") or {}).get("prompt"))
    if problems:
        # Dec 7, 罗真与杨也: G10's 4,977-character prompt failed at Dreamina (limit 4,000), and every prompt carried routing
        # and file notes the video model read as part of the shot. One rewrite against the same check.
        again = room.call_seat(seat, "task", prompt + "\nStudio's prompt check found:\n- " + "\n- ".join(problems)
                               + (f"\nRewrite the prompt under {limit - 300} characters" if limit else "\nRewrite the prompt")
                               + ", keeping every decision that changes what is on screen and moving everything else to decisions_used or open_risks:\n"
                               + result["artifact"]["prompt"], system, directory, room=str(project), turn=task["id"] + "-fix", response_schema=PROMPT_SCHEMA)
        if again.get("status") == "ok":
            failed = _verify_execution(project, task, again, card, pipe, receipt_file="execution-fix.yaml", injected=carried, reads_optional=all_carried)
            if failed:
                return failed
            result = again
    for key in ("decisions_used", "open_risks"):
        result["artifact"][key] = _as_lines(result["artifact"].get(key))
    for line in reversed(prompt_problems(result["artifact"].get("prompt"), limit) + group_look_problems(directory, group, result["artifact"].get("prompt"))):
        result["artifact"].setdefault("open_risks", []).insert(0, "Studio prompt check: " + line)
    tasks.save_artifact(project, task["id"], result["artifact"], pipe=pipe)
    return tasks.transition(project, task["id"], "needs_approval", detail="Prompt staged; Studio has not changed groups.yaml or spent credits.", pipe=pipe)


def _shots_with_approvals(directory, project):
    """shots.yaml rows with the active version's overrides and the approvals from review.yaml laid over them, the way
    lgc.load reads them. Dec 12, luozhen-yangye-3: the take review read the bare shots.yaml, where no shot has a
    keeper_still (approvals live in review.yaml), so every room master looked unapproved and G1's review failed
    ("S02: approve a master for 展厅 in Scenes") although S01's start frame was approved."""
    shots = [dict(r) for r in tasks.task_pack._shots(directory)]
    pr = (project or {}).get("project") or {}
    versions = pr.get("versions") or []
    av = pr.get("active_version") or (versions[0].get("id") if versions and isinstance(versions[0], dict) else None)
    review_file = os.path.join(directory, "review.yaml")
    rv = (tasks._load(review_file) if os.path.isfile(review_file) else None) or {}
    approvals = rv.get(av or "_") or {}
    for row in shots:
        override = (row.get("versions") or {}).get(av) if av else None
        if isinstance(override, dict):
            row.update(override)
        extra = approvals.get(row.get("id"))
        if isinstance(extra, dict):
            row.update(extra)
    return shots


def video_review_references(directory, group, clip):
    """Use recorded still references where present, plus the group's approved room and prop masters."""
    import blocking
    import geography
    import images
    import videogen

    project = tasks._load(os.path.join(directory, "project.yaml"))
    shots = _shots_with_approvals(directory, project)
    selected = tasks.task_pack.group_shots(directory, group)
    scenes = blocking.load_scenes(directory)
    refs = {}
    clip_record = os.path.splitext(clip)[0] + ".json"
    raw = tasks._load(clip_record) if os.path.isfile(clip_record) else {}
    masters = videogen.project_masters(directory)
    props = {str(m["id"]) for m in masters if m.get("kind") in ("prop", "weapon")}
    prop_files = {os.path.basename(str(m.get("file") or "")): m for m in masters if str(m["id"]) in props}
    for sent in raw.get("sent") or []:
        if not isinstance(sent, dict):
            continue
        file = str(sent.get("file") or "")
        role = str(sent.get("label") or "")
        if "room master" not in role.lower() and os.path.basename(file) not in prop_files and not any(
                word in role.lower() for word in ("prop", "weapon")):
            continue
        master = prop_files.get(os.path.basename(file), {})
        path = images.resolve(directory, os.path.join(directory, "masters"), sent.get("path") or master.get("file") or file)
        if not os.path.isfile(path):
            raise tasks.CapabilityTaskError(f"Recorded review reference is missing: {file}")
        refs[path] = role or "Recorded prop reference"
    for key in ("start", "end"):
        name = raw.get(key)
        if not isinstance(name, str) or not name:
            continue
        still_path = images.resolve(directory, os.path.join(os.path.dirname(os.path.dirname(clip)), "stills"), name)
        sidecar = os.path.splitext(still_path)[0] + ".json"
        if not os.path.isfile(sidecar):
            continue
        for ref in tasks._load(sidecar).get("references") or []:
            path, role = ref.get("path"), str(ref.get("role") or "")
            if path and any(word in role.lower() for word in ("room master", "prop", "weapon")):
                if not os.path.isfile(path):
                    raise tasks.CapabilityTaskError(f"Recorded still reference is missing: {path}")
                refs[path] = role
    for shot in selected:
        if not shot.get("room"):
            continue
        scene = scenes.get(shot.get("scene"))
        name = (geography.plan(scene)[0].get(str(shot["room"])) or {}).get("name") or shot["room"]
        if any(role.startswith(f"approved room master for {name}:") for role in refs.values()):
            continue
        room = images.room_reference(directory, project, os.path.dirname(os.path.dirname(clip)), shot, shots, "start")
        if room:
            refs.setdefault(*room)
    for key, row in [(group["id"], group)] + [(shot["id"], shot) for shot in selected]:
        resolved, missing = videogen.shot_masters(directory, key, row)
        missing_props = [name for name, _ in missing if name in props]
        if missing_props:
            raise tasks.CapabilityTaskError("Missing approved prop reference: " + ", ".join(missing_props))
        for path, role, name in resolved:
            if name in props or "prop" in role.lower() or "weapon" in role.lower():
                refs.setdefault(path, role)
    return refs


def take_cause_problem(artifact):
    """A revise or reject must say why (AGE-461 item 5); keep needs no cause. Returns the problem text or ''."""
    rec = str(artifact.get("recommendation") or "")
    cause = str(artifact.get("cause") or "")
    if rec in ("revise", "reject") and cause not in TAKE_CAUSES:
        return f"the reviewer recommended {rec} without a cause (one of {', '.join(TAKE_CAUSES)})"
    return ""


def _take_json(clip):
    path = os.path.splitext(clip)[0] + ".json"
    return tasks._load(path) if os.path.isfile(path) else {}


def _rejected_names(directory):
    path = os.path.join(directory, "takes.csv")
    if not os.path.isfile(path):
        return set()
    import csv
    try:
        with open(path, encoding="utf-8") as fh:
            return {os.path.basename(r.get("file") or "") for r in csv.DictReader(fh) if (r.get("keeper") or "").strip().lower() == "no"}
    except (OSError, csv.Error):
        return set()


def take_evidence_pack(directory, group, clip, task_dir):
    """AGE-461 items 1 to 4: the three-frame sheet, dense strips with crops, the scene light row, the sound evidence.
    Returns {"images": [(path, what)], "lines": [str], "audio": {...}}. Never judges. A part that cannot be made is named in
    `lines` so the reviewer knows it is missing, and the take review still goes ahead (the 2 fps sheets stay mandatory)."""
    import images
    import blocking
    import frame_review
    import take_evidence as te
    out = {"images": [], "lines": [], "audio": {}}
    selected = tasks.task_pack.group_shots(directory, group)
    raw = _take_json(clip)
    stills_dir = os.path.join(os.path.dirname(os.path.dirname(clip)), "stills")

    def still(name):
        if not isinstance(name, str) or not name:
            return None
        try:
            path = images.resolve(directory, stills_dir, name)
        except (OSError, ValueError):
            return None
        return path if os.path.isfile(path) else None

    start = still(raw.get("start")) or (still(selected[0].get("keeper_still")) if selected else None)
    end, end_label = still(raw.get("end")), "planned end still"
    if not end and selected:
        every = tasks.task_pack._shots(directory)
        ids = [str(s.get("id")) for s in every]
        last = str(selected[-1].get("id"))
        if last in ids and ids.index(last) + 1 < len(every):
            nxt = every[ids.index(last) + 1]
            end, end_label = still(nxt.get("keeper_still")), f"next shot {nxt.get('id')} start still"
    try:
        sheet = te.three_frame_sheet(clip, os.path.join(task_dir, "three-frames.jpg"), start, end, end_label)
        out["images"].append((sheet["file"], "three-frame sheet: first frame beside the approved start still, a middle frame, the last frame beside the planned end"))
        if sheet["missing_references"]:
            out["lines"].append("Three-frame sheet: no picture on file for " + ", ".join(sheet["missing_references"]) + " (shown as a grey tile; say so, do not guess).")
    except (te.EvidenceError, OSError, ValueError) as exc:
        out["lines"].append(f"Three-frame sheet could not be made ({exc}); compare first and last frames yourself on the 2 fps sheets.")
    fps, total, duration = te.clip_info(clip)
    # where to look closer: the group plan's cuts inside this take, and the hard jumps of the full-rate scan
    plan_times = []
    try:
        first = float((selected[0].get("time") or [0])[0])
        plan_times = [float(s["time"][0]) - first for s in selected[1:] if isinstance(s.get("time"), (list, tuple)) and s["time"]]
    except (TypeError, ValueError, IndexError):
        plan_times = []
    jumps = []
    try:
        found = frame_review.scan(frame_review.frame_stats(clip))
        jumps = [j[1] for j in found["jumps"]]
    except Exception as exc:                                    # the scan is advice for where to look, never a reason to fail the review
        out["lines"].append(f"Full-rate scan unavailable ({str(exc)[:80]}); dense strips use the plan's cuts only.")
    try:                                   # the moment the picture moves most is a moment that carries the shot (a hit, a turn)
        motion = te.motion_by_frame(clip)
        if motion:
            jumps = list(jumps) + [max(motion, key=lambda row: row[1])[0]]
    except (OSError, ValueError, te.EvidenceError):
        motion = None
    for i, t in enumerate(te.moments(duration, plan_times, jumps)):
        try:
            strip = te.dense_strip(clip, t, os.path.join(task_dir, f"dense-{i + 1:02d}.jpg"))
            what = f"dense strip around {t:.2f}s ({strip['from']:.2f}s to {strip['to']:.2f}s, 8 frames a second), with a face crop and a crop of where the picture moves most"
            if strip["face"] is None and te.face_tool_status():
                what += " (no face crop: " + te.face_tool_status() + ")"
            out["images"].append((strip["file"], what))
        except (te.EvidenceError, OSError, ValueError) as exc:
            out["lines"].append(f"Dense strip around {t:.2f}s could not be made ({str(exc)[:80]}).")
    # the scene light row: every kept or candidate take of this scene, one frame from each
    try:
        scene_id = selected[0].get("scene") if selected else None
        if scene_id:
            rejected = _rejected_names(directory)
            clips_dir = os.path.dirname(clip)
            same = [str(s.get("id")) for s in tasks.task_pack._shots(directory) if s.get("scene") == scene_id]
            row_clips = []
            for name in sorted(os.listdir(clips_dir)):
                if name.lower().endswith((".mp4", ".mov")) and name not in rejected and re.split(r"[_.\-]", name)[0] in same:
                    row_clips.append((name, os.path.join(clips_dir, name)))
            if clip not in [p for _n, p in row_clips]:
                row_clips.append((os.path.basename(clip), clip))
            scenes = blocking.load_scenes(directory)
            row = te.light_row(row_clips[:6], os.path.join(task_dir, "scene-light.jpg"), te.sun_text(scenes.get(scene_id)))
            if row:
                out["images"].append((row["file"], f"scene light row: one frame from each of {row['takes']} takes of this scene, with the scene's sun"))
            else:
                out["lines"].append("Scene light row: this is the only take of its scene so far; nothing to compare.")
    except (te.EvidenceError, OSError, ValueError, KeyError, AttributeError) as exc:
        out["lines"].append(f"Scene light row could not be made ({str(exc)[:80]}).")
    try:                                   # AGE-408: big flat regions that never move (calibrated on 九重天 take 1, Dec 16)
        import deadarea
        out["lines"].append("Dead areas (advice; a planned hold or a soft background can be fine):")
        out["lines"].extend("  " + line for line in deadarea.span_lines(deadarea.dead_spans(clip)))
    except (OSError, ValueError) as exc:
        out["lines"].append(f"Dead-area scan could not run ({str(exc)[:80]}).")
    try:
        audio = te.audio_evidence(clip, fps=fps, motion=motion)
        out["audio"] = audio
        out["lines"].append("Sound evidence (timestamps are on the same clock as the sheets):")
        out["lines"].extend("  " + line for line in te.audio_lines(audio))
        if audio.get("sound"):
            out["lines"].append("  No speech transcript tool is installed: judge lines and ambience from these onsets and your own reading of the picture; do not invent what was said.")
    except (te.EvidenceError, OSError, ValueError) as exc:
        out["lines"].append(f"Sound evidence could not be made ({str(exc)[:80]}); say so in sound_review.")
    return out


def run_video_review(project, group_id, take, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe)
    group = _group(directory, group_id)
    clip = take if os.path.isabs(str(take)) else os.path.join(directory, "media", "clips", os.path.basename(str(take)))
    if not os.path.isfile(clip) or not clip.lower().endswith((".mp4", ".mov")):
        raise tasks.CapabilityTaskError(f"take not found: {take}")
    import lgc
    # Dec 9 (gap 4): the review is tied to this exact file; Keep checks the fingerprint (ui._take_reviews)
    task = tasks.prepare(project, "review_video", scope={"group": group_id, "take": os.path.basename(clip), "take_sha1": lgc._sha1(clip)},
                         inputs={"group": group, "take": os.path.basename(clip)}, runner="studio_seat_task", pipe=pipe)
    tasks.transition(project, task["id"], "running", pipe=pipe)
    try:
        refs = video_review_references(directory, group, clip)
    except (ValueError, OSError, yaml.YAMLError) as exc:
        return tasks.transition(project, task["id"], "failed", detail=f"Review reference unavailable: {exc}", pipe=pipe)
    task_dir = os.path.join(directory, task["artifact_dir"])
    import cold_read
    fps = 4 if any(word in yaml.safe_dump(group, allow_unicode=True).lower() for word in ("fight", "combat", "打", "战")) else 2
    try:
        sheets, duration = cold_read.frame_sheets(clip, task_dir, fps=fps, per_sheet=12, width=300)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        return tasks.transition(project, task["id"], "failed", detail=f"Could not build review frame evidence: {exc}", pipe=pipe)
    if not complete_frame_sheets(sheets, duration, fps):
        return tasks.transition(project, task["id"], "failed", detail="Could not build review frame evidence.", pipe=pipe)
    pack = take_evidence_pack(directory, group, clip, task_dir)
    extra_images = "\n".join(f"- {path}: {what}" for path, what in pack["images"])
    extra_lines = "\n".join(pack["lines"])
    seat = _seat("script_supervisor")
    carry_block, carried, source_lines = _carry(task, pipe, _source_lines(task, pipe))
    card = os.path.join(pipe, "team", seat["card"])
    system = os.path.join(task_dir, "system.md")
    _write_system(system, card, "This is a Studio production review. You did not make this take. Inspect every supplied frame sheet and return a structured review with timestamped observable evidence. Do not edit project files and do not make the final keep/reject decision for Grace.")
    sheet_lines = "\n".join(f"- {row['file']} ({row['start']:.2f}s–{row['end']:.2f}s)" for row in sheets)
    reference_lines = "\n".join(f"- {path} ({role})" for path, role in refs.items()) or "None recorded for this group."
    prompt = f"""Review take {os.path.basename(clip)} for group {group_id} against the approved group plan and production knowledge.

Reopen every selected source now:
{source_lines}

Open this one first (three frames, quality-gates.md 1.1; if the first, middle or last frame fails, the take is revise and the rest can be skimmed):
{extra_images.splitlines()[0] if extra_images.startswith("- ") and "three-frame" in extra_images.splitlines()[0] else "(not available, see the notes below)"}

Frame sheets to inspect, all of them, in order ({fps} frames per second):
{sheet_lines}

Close-look pictures to open too (dense strips at 8 frames a second and the scene light row):
{chr(10).join(l for l in extra_images.splitlines() if "three-frame" not in l) or "None."}

Evidence notes:
{extra_lines or "None."}

Room and prop references to open:
{reference_lines}

Approved group plan:
{yaml.safe_dump(tasks.task_pack.slim_group(group), allow_unicode=True, sort_keys=False)}

Name observable continuity, action/camera, identity, costume, weapon or prop failures. Cite exact timestamps from the sheets in evidence. List any other file sources you cite in sources_cited. Recommend keep, revise or reject, then give one concrete revision brief. Grace makes the final decision.
{carry_block}
"""
    response = room.call_seat(seat, "task", prompt, system, directory, room=str(project), turn=task["id"], response_schema=VIDEO_REVIEW_SCHEMA)
    if response.get("status") != "ok":
        return tasks.transition(project, task["id"], "failed", detail=response.get("error") or response.get("status"), pipe=pipe)
    cited = response["artifact"].get("sources_cited") or []
    if not isinstance(cited, list) or any(not isinstance(path, str) or not path.strip() for path in cited):
        return tasks.transition(project, task["id"], "failed", detail="The video reviewer returned invalid source paths.", pipe=pipe)
    required_images = [path for path, _what in pack["images"]] + [row["file"] for row in sheets] + list(refs)
    failed = _verify_execution(project, task, response, card, pipe, required_sources=cited, required_reads=required_images, injected=carried)
    if failed:
        return failed
    for key in ("continuity_issues", "action_and_camera_issues", "identity_and_prop_issues"):   # any item shape (Dec 7)
        response["artifact"][key] = _as_lines(response["artifact"].get(key))
    problem = take_cause_problem(response["artifact"])
    if problem:
        return tasks.transition(project, task["id"], "failed", detail=problem, pipe=pipe)
    if not str(response["artifact"].get("sound_review") or "").strip():
        return tasks.transition(project, task["id"], "failed", detail="the reviewer left sound_review empty (say what the sound evidence shows, or 'no sound in this take')", pipe=pipe)
    response["artifact"]["sound_evidence"] = pack["audio"]
    try:
        dense = any("dense strip" in what for _path, what in pack["images"])
        response["artifact"]["checker"] = take_checker_record(response["artifact"], duration, max(fps, 8) if dense else fps, take_maker(directory, clip))
    except tasks.CapabilityTaskError as exc:
        return tasks.transition(project, task["id"], "failed", detail=str(exc), pipe=pipe)
    tasks.save_artifact(project, task["id"], response["artifact"], pipe=pipe)
    return tasks.transition(project, task["id"], "needs_approval", detail=f"Specialist review of {os.path.basename(clip)} is ready for Grace.", pipe=pipe)


def run_finish_task(project, capability, pipe=tasks.PIPE):
    spec = FINISH_SCHEMAS.get(capability)
    if not spec:
        raise tasks.CapabilityTaskError(f"no finish runner for {capability}")
    directory = tasks.project_dir(project, pipe)
    finish_input = {}
    if not os.path.isabs(str(project)):
        import lgc
        d, p, shots, edit, takes, media = lgc.load(str(project))
        progress = lgc.progress(p, shots, d)
        if capability == "finish_and_release":
            if progress["gates"]["edit"]["state"] != "done":
                raise tasks.CapabilityTaskError("the exact cut must pass export, Editor and Grace approval before release packaging")
            final = (((lgc._review(d).get(p.get("_version") or "_") or {}).get("_cut") or {}).get("final"))
            finish_input["approved_cut"] = final
        elif progress["gates"]["release"]["state"] != "done":
            raise tasks.CapabilityTaskError("record release evidence before proposing reusable learning")
    if capability == "promote_learning":
        project_sources = set(knowledge_feedback.project_health(project, pipe).get("sources") or [])
        finish_input["knowledge_evidence"] = {
            "project": knowledge_feedback.project_health(project, pipe),
            "events": knowledge_feedback.events(project, pipe),
            "portfolio": [row for row in knowledge_feedback.aggregate(pipe) if row.get("source") in project_sources],
        }
    task = tasks.prepare(project, capability, scope={"project": str(project)}, inputs=finish_input, runner="studio_seat_task", pipe=pipe)
    tasks.transition(project, task["id"], "running", pipe=pipe)
    seat = _seat(spec["seat"]); task_dir = os.path.join(directory, task["artifact_dir"])
    card = os.path.join(pipe, "team", seat["card"])
    system = os.path.join(task_dir, "system.md")
    _write_system(system, card, "This is a Studio task. Return the complete structured artifact and do not edit project files.")
    carry_block, carried, sources = _carry(task, pipe, _source_lines(task, pipe))
    all_carried = bool(carried) and not any(line.startswith("- ") for line in sources.splitlines())
    prompt = f"{spec['instruction']}\n\nReopen every selected source now:\n{sources}\n{carry_block}\n\nApproved workflow input:\n{yaml.safe_dump(finish_input, allow_unicode=True, sort_keys=False)}\nYour result is staged for Grace's approval."
    response = room.call_seat(seat, "task", prompt, system, directory, room=str(project), turn=task["id"], response_schema=spec["schema"])
    if response.get("status") != "ok": return tasks.transition(project, task["id"], "failed", detail=response.get("error") or response.get("status"), pipe=pipe)
    failed = _verify_execution(project, task, response, card, pipe, injected=carried, reads_optional=all_carried)
    if failed:
        return failed
    tasks.save_artifact(project, task["id"], response["artifact"], pipe=pipe)
    return tasks.transition(project, task["id"], "needs_approval", detail=f"{capability.replace('_', ' ')} staged for approval.", pipe=pipe)


def approve_group_direction(project, task_id, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe)
    task = tasks.load_task(project, task_id, pipe)
    if task.get("capability") != "direct_group_prompt" or task.get("status") != "needs_approval":
        raise tasks.CapabilityTaskError("only staged group direction can be approved")
    artifact = _load(os.path.join(directory, (task.get("artifact") or {}).get("path") or ""))
    if not artifact.get("story_purpose") or not artifact.get("viewer_feeling"):
        raise tasks.CapabilityTaskError("creative direction is incomplete")
    groups_path = os.path.join(directory, "groups.yaml")
    with take_lock(groups_path):
        data = _load(groups_path)
        rows = data.get("groups") if isinstance(data, dict) else data
        group_id = (task.get("scope") or {}).get("group")
        group = next((row for row in rows or [] if str(row.get("id")) == str(group_id)), None)
        if not group:
            raise tasks.CapabilityTaskError(f"group not found: {group_id}")
        group["story_purpose"] = artifact["story_purpose"]
        group["viewer_feeling"] = artifact["viewer_feeling"]
        group["non_negotiables"] = artifact.get("non_negotiables") or []
        group["direction_provenance"] = {"task": task_id, "knowledge_pack": task["knowledge_pack"]}
        atomic_write(groups_path, yaml.safe_dump(data, allow_unicode=True, sort_keys=False), recover=True)
    return tasks.transition(project, task_id, "completed", detail=f"Creative direction applied to group {group_id}; prompt authoring is now ready.", pipe=pipe)


def approve(project, task_id, pipe=tasks.PIPE, *, confirm_props=False):
    task = tasks.load_task(project, task_id, pipe)
    if task.get("capability") == "direct_group_prompt":
        return approve_group_direction(project, task_id, pipe)
    if task.get("capability") == "write_group_prompt":
        return approve_group_prompt(project, task_id, pipe)
    if task.get("capability") in PREPRODUCTION:
        return approve_preproduction(project, task_id, pipe, confirm_props=confirm_props)
    if task.get("capability") == "review_video":
        return approve_video_review(project, task_id, pipe)
    if task.get("capability") == "study_craft_reference":
        return reference_study.approve(project, task_id, pipe)
    if task.get("capability") in FINISH_SCHEMAS:
        return approve_finish_task(project, task_id, pipe)
    raise tasks.CapabilityTaskError("this capability has no apply handler")


def approve_video_review(project, task_id, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe)
    task = tasks.load_task(project, task_id, pipe)
    if task.get("capability") != "review_video" or task.get("status") != "needs_approval":
        raise tasks.CapabilityTaskError("only a staged video review can be approved")
    artifact = _artifact(directory, task)
    if artifact.get("recommendation") not in ("keep", "revise", "reject") or not artifact.get("summary"):
        raise tasks.CapabilityTaskError("video review is incomplete")
    group_id = str((task.get("scope") or {}).get("group") or "unknown")
    take = os.path.basename(str((task.get("scope") or {}).get("take") or "take"))
    path = os.path.join(directory, "reviews", "video", f"{group_id}-{os.path.splitext(take)[0]}-{task_id}.yaml")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with take_lock(path):
        atomic_write(path, yaml.safe_dump({"group": group_id, "take": take, "review": artifact,
                                           "provenance": {"task": task_id, "knowledge_pack": task.get("knowledge_pack")}},
                                          allow_unicode=True, sort_keys=False), recover=True)
    return tasks.transition(project, task_id, "completed", detail=f"Specialist review saved for {take}; Grace still decides keep or reject.", pipe=pipe)


def approve_finish_task(project, task_id, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe); task = tasks.load_task(project, task_id, pipe)
    capability = task.get("capability")
    if capability not in FINISH_SCHEMAS or task.get("status") != "needs_approval": raise tasks.CapabilityTaskError("only staged finish work can be approved")
    artifact = _artifact(directory, task)
    relative = "release/release-package.yaml" if capability == "finish_and_release" else f"learning/proposals/{task_id}.yaml"
    path = os.path.join(directory, relative); os.makedirs(os.path.dirname(path), exist_ok=True)
    with take_lock(path): atomic_write(path, yaml.safe_dump({capability: artifact, "provenance": {"task": task_id, "knowledge_pack": task.get("knowledge_pack")}}, allow_unicode=True, sort_keys=False), recover=True)
    detail = "Release package saved; posting still requires Grace." if capability == "finish_and_release" else "Learning proposal saved; canonical KB and rules remain unchanged until separately promoted."
    return tasks.transition(project, task_id, "completed", detail=detail, pipe=pipe)


def learning_promotion(project, task_id, apply=False, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe); task = tasks.load_task(project, task_id, pipe)
    if task.get("capability") != "promote_learning" or task.get("status") != "completed":
        raise tasks.CapabilityTaskError("approve the learning proposal before promoting it")
    artifact = _artifact(directory, task); changes = list(artifact.get("proposed_lessons") or []) + list(artifact.get("kb_updates") or [])
    root = os.path.dirname(pipe); prepared, errors, texts = [], [], {}
    for i, change in enumerate(changes, 1):
        target = str(change.get("target") or ""); find = str(change.get("find") or ""); replace = str(change.get("replace") or "")
        allowed = target == "pipeline/rules/lessons.yaml" or target.startswith("kb/")
        path = os.path.realpath(os.path.join(root, target))
        if not allowed or not path.startswith(os.path.realpath(root) + os.sep) or not os.path.isfile(path):
            errors.append(f"change {i}: target is not an existing allowed KB/rules file: {target}"); continue
        text = texts.get(path)
        if text is None: text = open(path, encoding="utf-8").read()
        if not find or text.count(find) != 1: errors.append(f"change {i}: find text must occur exactly once in {target}"); continue
        if not replace or not str(change.get("evidence") or "").strip(): errors.append(f"change {i}: replacement and evidence are required"); continue
        texts[path] = text.replace(find, replace, 1)
        prepared.append({"target": target, "find": find, "replace": replace, "evidence": change["evidence"]})
    transitions = []
    lifecycle_path = os.path.join(root, "pipeline", "rules", "knowledge-lifecycle.yaml")
    lifecycle = _load(lifecycle_path) if os.path.isfile(lifecycle_path) else {}
    records = lifecycle.get("records") or []
    by_id = {str(row.get("id")): row for row in records if isinstance(row, dict)}
    allowed_statuses = {"candidate", "library", "core", "retired"}
    for i, change in enumerate(artifact.get("lifecycle_transitions") or [], 1):
        record_id = str(change.get("id") or ""); before = str(change.get("from") or ""); after = str(change.get("to") or "")
        evidence = str(change.get("evidence") or "").strip(); approved = change.get("approved_use_delta", 0); rejected = change.get("rejected_use_delta", 0)
        row = by_id.get(record_id)
        if not row: errors.append(f"lifecycle {i}: unknown record id: {record_id}"); continue
        if row.get("status") != before: errors.append(f"lifecycle {i}: {record_id} is {row.get('status')}, not {before}"); continue
        if after not in allowed_statuses or after == before: errors.append(f"lifecycle {i}: transition must change to a valid status"); continue
        if not evidence: errors.append(f"lifecycle {i}: attributable evidence is required"); continue
        if not isinstance(approved, int) or isinstance(approved, bool) or approved < 0 or not isinstance(rejected, int) or isinstance(rejected, bool) or rejected < 0 or approved + rejected < 1:
            errors.append(f"lifecycle {i}: at least one non-negative approved/rejected use increment is required"); continue
        enforcement = row.get("enforced_by") or {}
        if after == "core" and enforcement.get("kind") == "check" and not str(row.get("human_facing_reason") or "").strip():
            errors.append(f"lifecycle {i}: checked rule {record_id} cannot enter core without a human-facing reason"); continue
        ev = row.setdefault("evidence", {})
        old_evidence = {"projects": list(ev.get("projects") or []), "approved_uses": int(ev.get("approved_uses") or 0), "rejected_uses": int(ev.get("rejected_uses") or 0)}
        project_name = str(change.get("project") or "").strip()
        projects = list(old_evidence["projects"])
        if project_name and project_name not in projects: projects.append(project_name)
        ev.update(projects=projects, approved_uses=old_evidence["approved_uses"] + approved, rejected_uses=old_evidence["rejected_uses"] + rejected)
        row["status"] = after
        transitions.append({"id": record_id, "from": before, "to": after, "evidence": evidence, "project": project_name or None,
                            "approved_use_delta": approved, "rejected_use_delta": rejected,
                            "before_evidence": old_evidence, "after_evidence": dict(ev)})
    if transitions:
        texts[lifecycle_path] = yaml.safe_dump(lifecycle, allow_unicode=True, sort_keys=False)
    receipt = os.path.join(directory, "learning", "promotions", f"{task_id}.yaml")
    if apply:
        if errors or not (prepared or transitions): raise tasks.CapabilityTaskError("learning change validation failed: " + "; ".join(errors or ["no changes"] ))
        if os.path.exists(receipt): raise tasks.CapabilityTaskError("this proposal was already promoted")
        for path, text in texts.items():
            with take_lock(path): atomic_write(path, text, recover=True)
        os.makedirs(os.path.dirname(receipt), exist_ok=True)
        atomic_write(receipt, yaml.safe_dump({"task": task_id, "changes": prepared, "lifecycle_transitions": transitions}, allow_unicode=True, sort_keys=False), recover=True)
    return {"ok": not errors and bool(prepared or transitions), "task": task_id, "changes": prepared,
            "lifecycle_transitions": transitions, "errors": errors, "applied": bool(apply)}


def _artifact(directory, task):
    path = os.path.join(directory, (task.get("artifact") or {}).get("path") or "")
    if not os.path.isfile(path):
        raise tasks.CapabilityTaskError("staged artifact is missing")
    return _load(path)


def _require(value, label):
    if not value:
        raise tasks.CapabilityTaskError(f"staged artifact has no {label}")
    return value


def _write_yaml(directory, relative, data):
    path = os.path.join(directory, relative)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with take_lock(path):
        atomic_write(path, yaml.safe_dump(data, allow_unicode=True, sort_keys=False), recover=True)


def approve_preproduction(project, task_id, pipe=tasks.PIPE, *, confirm_props=False):
    directory = tasks.project_dir(project, pipe)
    task = tasks.load_task(project, task_id, pipe)
    capability = task.get("capability")
    if capability not in PREPRODUCTION or task.get("status") != "needs_approval":
        raise tasks.CapabilityTaskError("only staged preproduction work can be approved")
    artifact = _artifact(directory, task)
    provenance = {"task": task_id, "knowledge_pack": task.get("knowledge_pack")}
    if capability == "develop_source":
        if artifact.get("directions"):
            raise tasks.CapabilityTaskError("pick or remix a story direction before saving the source brief")
        title = _require(str(artifact.get("title") or "").strip(), "title")
        brief = _require(str(artifact.get("source_brief") or "").strip(), "source brief")
        text = f"# {title}\n\n## Premise\n\n{artifact.get('premise', '').strip()}\n\n## Source brief\n\n{brief}\n\n## Creative constraints\n\n" + "\n".join(f"- {x}" for x in artifact.get("creative_constraints") or []) + "\n\n## Open questions\n\n" + "\n".join(f"- {x}" for x in artifact.get("open_questions") or []) + f"\n\n<!-- Studio task: {task_id} -->\n"
        path = os.path.join(directory, "source", "source-brief.md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with take_lock(path):
            atomic_write(path, text, recover=True)
    elif capability == "design_structure":
        beats = _require(artifact.get("beats"), "beats")
        ids = [str(row.get("id") or "") for row in beats]
        if any(not value for value in ids) or len(ids) != len(set(ids)):
            raise tasks.CapabilityTaskError("script beats need unique non-empty ids")
        _write_yaml(directory, "source/script-spec.yaml", {**artifact, "provenance": provenance})
        story = f"# Story structure\n\n**Logline:** {artifact.get('logline', '')}\n\n" + "\n\n".join(
            f"## {row.get('id')} · {row.get('time', '')}\n\n{row.get('story_purpose') or row.get('purpose') or ''}\n\n{row.get('visible_action') or row.get('action') or ''}" for row in beats)
        path = os.path.join(directory, "structure", "story.md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with take_lock(path):
            atomic_write(path, story + f"\n\n<!-- Studio task: {task_id} -->\n", recover=True)
    elif capability == "build_bibles":
        characters = _require(artifact.get("characters"), "characters")
        import lgc
        aliases = {a for c in characters.values() if isinstance(c, dict) for a in c.get("aliases") or []} if isinstance(characters, dict) else set()
        left_out = [f"{name} ({n} beats)" for name, n in lgc.recurring_cast(directory).items()
                    if isinstance(characters, dict) and name not in characters and name not in aliases]
        if left_out:     # Dec 10: animals included; the reference picture is made from this entry
            raise tasks.CapabilityTaskError("The bibles leave out recurring characters: " + ", ".join(left_out) + ". Send them back to the Production designer.")
        scenes = _require(artifact.get("scenes"), "scenes")
        _write_yaml(directory, "bibles/project-look.yaml", {"project_look": artifact.get("project_look") or {}, "provenance": provenance})
        _write_yaml(directory, "bibles/characters.yaml", {"use_in_video_prompt": False, "characters": characters, "provenance": provenance})
        _write_yaml(directory, "scenes.yaml", {"scenes": scenes, "provenance": provenance})
    elif capability == "staging":
        import staging_step
        staging_step.apply(project, task, artifact, directory, pipe)
    elif capability == "plan_shots":
        shots = _require(artifact.get("shots"), "shots")
        groups = _require(artifact.get("groups"), "groups")
        shot_ids = [str(row.get("id") or "") for row in shots]
        group_ids = [str(row.get("id") or "") for row in groups]
        if any(not value for value in shot_ids) or len(shot_ids) != len(set(shot_ids)):
            raise tasks.CapabilityTaskError("shots need unique non-empty ids")
        if any(not value for value in group_ids) or len(group_ids) != len(set(group_ids)):
            raise tasks.CapabilityTaskError("groups need unique non-empty ids")
        known = set(shot_ids)
        unknown = sorted({str(sid) for group in groups for sid in group.get("shots") or []} - known)
        if unknown:
            raise tasks.CapabilityTaskError("groups reference unknown shots: " + ", ".join(unknown))
        pcfg = _load(os.path.join(directory, "project.yaml")) if os.path.isfile(os.path.join(directory, "project.yaml")) else {}
        incomplete = [row["id"] for row in shots if shot_missing(pcfg, row)]
        if incomplete:
            raise tasks.CapabilityTaskError("shots missing required production fields: " + ", ".join(incomplete))
        naming = plan_names.name_problems(artifact, project_names(directory, artifact))     # Dec 10
        if naming:
            raise tasks.CapabilityTaskError("Fix the scene and room names before approval: " + "; ".join(naming[:3]))
        # Dec 10, 11:42 pm: approval stops only for missing fields, a setup or place not on the sheet, or a screen-side flip.
        # A missing reference picture, prop checks and floor plan or connection findings are advice in Review, never a block here.
        import prop_checks
        import prop_refs
        proposals = artifact.get("recurring_props") or []
        # Dec 11 (Grace, AGE-442): approving the plan confirms its props; there is no separate tick box.
        scenes_path = os.path.join(directory, "scenes.yaml")
        current = _load(scenes_path) if os.path.isfile(scenes_path) else {}
        current = _merge_floor_plans(_merge_blocking_maps(current, artifact.get("blocking_maps") or []),
                                     artifact.get("floor_plans") or [])
        try:
            current = prop_checks.merge_proposals(current, proposals)
        except ValueError as exc:
            raise tasks.CapabilityTaskError(str(exc)) from exc
        prop_checks.fill_states(current, shots)
        by_scene = {str(row.get("id", row.get("scene"))): row for row in current.get("scenes") or []}
        for shot in shots:
            links = prop_refs.links_for(by_scene.get(str(shot.get("scene"))), shot)
            if links:
                shot["prop_links"] = links
            else:
                shot.pop("prop_links", None)
        # Dec 11 (tester): the blockers are re-checked at approval, so a shot edited by hand after the run cannot slip through. Cheap code
        # checks only, and only for a project that was staged (older projects plan as before).
        import staging_step
        if any(t.get("capability") == "staging" and t.get("status") == "needs_approval" for t in tasks.list_tasks(project, pipe)):
            raise tasks.CapabilityTaskError("A staging change is waiting for your approval. Approve it first; the shots of that scene are re-planned after.")
        if staging_step.staged_scenes(directory):
            blockers = plan_problems(directory, artifact)
            if blockers:
                raise tasks.CapabilityTaskError("Fix these before approval: " + "; ".join(blockers[:4]))
        for relative in ("shots.yaml", "groups.yaml", "scenes.yaml"):
            _archive(directory, relative, task_id, pipe)
        if artifact.get("blocking_maps") or artifact.get("floor_plans") or proposals:
            _write_yaml(directory, "scenes.yaml", current)
        _write_yaml(directory, "shots.yaml", {"shots": shots, "provenance": provenance})
        _write_yaml(directory, "groups.yaml", {"groups": groups, "provenance": provenance})
    if capability != "develop_source":
        knowledge_feedback.record(project, "survived", task=task_id, capability=capability, pipe=pipe)
    return tasks.transition(project, task_id, "completed", detail=f"Approved {capability.replace('_', ' ')} and wrote its canonical project artifacts.", pipe=pipe)


def save_project_setting(project, setting, pipe=tasks.PIPE, by="grace"):
    if setting not in ("period", "modern"):
        raise tasks.CapabilityTaskError("Choose Period or Modern.")
    path = os.path.join(tasks.project_dir(project, pipe), "project.yaml")
    with take_lock(path):
        with open(path, encoding="utf-8") as fh:
            config = yaml.safe_load(fh) or {}
        config.setdefault("project", {})["setting"] = setting
        config["project"]["setting_by"] = by       # Dec 10: a setting Grace chose is kept; the Showrunner's is re-read each run
        atomic_write(path, yaml.safe_dump(config, allow_unicode=True, sort_keys=False), recover=True)


def approve_source_direction(project, task_id, direction_id, remix_note="", pipe=tasks.PIPE, *, setting=None):
    directory = tasks.project_dir(project, pipe)
    task = tasks.load_task(project, task_id, pipe)
    if task.get("capability") != "develop_source" or task.get("status") != "needs_approval":
        raise tasks.CapabilityTaskError("only staged story directions can be selected")
    artifact = _artifact(directory, task)
    direction = next((row for row in artifact.get("directions") or [] if str(row.get("id")) == str(direction_id)), None)
    if not direction:
        raise tasks.CapabilityTaskError("choose one of the staged story directions")
    if setting is not None and setting not in ("period", "modern"):
        raise tasks.CapabilityTaskError("Choose Period or Modern before saving the direction.")
    if direction.get("setting") and setting is None:
        raise tasks.CapabilityTaskError("Confirm the setting before saving the direction.")
    note = " ".join(str(remix_note or "").split())[:2000]
    title = str(direction.get("title") or artifact.get("title") or "Source brief").strip()
    brief = str(direction.get("source_brief") or "").strip()
    if note:
        brief += "\n\n## Grace's remix\n\n" + note
    text = f"# {title}\n\n## Premise\n\n{str(direction.get('premise') or '').strip()}\n\n## Source brief\n\n{brief}\n\n## Creative constraints\n\n" + "\n".join(f"- {x}" for x in artifact.get("creative_constraints") or []) + "\n\n## Open questions\n\n" + "\n".join(f"- {x}" for x in artifact.get("open_questions") or []) + f"\n\n<!-- Studio task: {task_id} -->\n"
    source_path = os.path.join(directory, "source", "source-brief.md")
    os.makedirs(os.path.dirname(source_path), exist_ok=True)
    with take_lock(source_path):
        write_text(source_path, text, recover=True)
    if setting:
        save_project_setting(project, setting, pipe, by="grace")
    provenance = {"task": task_id, "selected_direction": direction.get("id"), "used": direction.get("used") or [],
                  "invented": direction.get("invented") or [], "remix_note": note or None, "setting": setting,
                  "supplied": (task.get("inputs") or {}).get("library_candidates") or [],
                  "knowledge_pack": task.get("knowledge_pack")}
    _write_yaml(directory, "source/source-provenance.yaml", provenance)
    try:                                   # AGE-418: the direction picked, and the ones passed over, as a debrief signal
        import debrief
        debrief.log_signal(directory, "direction", picked=str(direction.get("title") or direction.get("id")),
                           passed=[str(d.get("title") or d.get("id")) for d in artifact.get("directions") or [] if d is not direction],
                           remix=bool(note))
    except OSError:
        pass
    knowledge_feedback.record(project, "selected", task=task_id, capability="develop_source",
                              sources=[row.get("path") for row in direction.get("used") or [] if row.get("path")], pipe=pipe)
    return tasks.transition(project, task_id, "completed", detail=f"Direction {direction.get('id')} selected and saved with provenance.", pipe=pipe)


def approve_group_prompt(project, task_id, pipe=tasks.PIPE):
    directory = tasks.project_dir(project, pipe)
    task = tasks.load_task(project, task_id, pipe)
    if task.get("capability") != "write_group_prompt" or task.get("status") != "needs_approval":
        raise tasks.CapabilityTaskError("only a staged group-prompt task can be approved")
    artifact_ref = task.get("artifact") or {}
    artifact_path = os.path.join(directory, artifact_ref.get("path") or "")
    artifact = _load(artifact_path)
    prompt = str(artifact.get("prompt") or "").strip()
    if not prompt:
        raise tasks.CapabilityTaskError("staged artifact has no prompt")
    found = prompt_problems(prompt, PROMPT_LIMITS.get(str(task.get("model") or ""))) \
        + group_look_problems(directory, (task.get("inputs") or {}).get("group") or {}, prompt)
    if found:
        raise tasks.CapabilityTaskError("Studio's prompt check refused it: " + " ".join(found) + " Send it back with this note.")
    groups_path = os.path.join(directory, "groups.yaml")
    with take_lock(groups_path):
        data = _load(groups_path)
        rows = data.get("groups") if isinstance(data, dict) else data
        group_id = (task.get("scope") or {}).get("group")
        group = next((row for row in rows or [] if str(row.get("id")) == str(group_id)), None)
        if not group:
            raise tasks.CapabilityTaskError(f"group not found: {group_id}")
        group["prompt"] = prompt
        group.pop("prompt_source", None)
        group["prompt_provenance"] = {
            "author": "studio:seedance_engineer",
            "authored_at": task.get("updated_at"),
            "knowledge_pack": task["knowledge_pack"],
            "resolved_prompt_sha256": knowledge_gate.prompt_sha256(prompt),
            "task": task_id,
        }
        group.pop("revision_required", None)
        problems = knowledge_gate.validate_prompt(directory, str(group_id), prompt, group["prompt_provenance"])
        if problems:
            raise tasks.CapabilityTaskError("prompt failed validation: " + "; ".join(problems))
        atomic_write(groups_path, yaml.safe_dump(data, allow_unicode=True, sort_keys=False), recover=True)
    return tasks.transition(project, task_id, "completed", detail=f"Approved prompt applied to group {group_id}.", pipe=pipe)


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    gp = sub.add_parser("group-prompt")
    gp.add_argument("project")
    gp.add_argument("group")
    gp.add_argument("--model", required=True)
    approve = sub.add_parser("approve-group-prompt")
    approve.add_argument("project")
    approve.add_argument("task")
    args = ap.parse_args(argv)
    try:
        result = (run_group_prompt(args.project, args.group, args.model) if args.command == "group-prompt"
                  else approve(args.project, args.task))
    except Exception as exc:
        print(f"BLOCKED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("status") in ("needs_approval", "completed") else 1


if __name__ == "__main__":
    sys.exit(main())
