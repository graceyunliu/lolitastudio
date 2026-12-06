"""Resolve cross-role decisions for one group without assembling prompt fragments."""
import os

import yaml


def _load(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return yaml.safe_load(fh) or (default if default is not None else {})
    except OSError:
        return default if default is not None else {}


def group_context(directory, group):
    project_data = _load(os.path.join(directory, "project.yaml"))
    project = project_data.get("project") or project_data
    shot_data = _load(os.path.join(directory, "shots.yaml"), [])
    shots = shot_data.get("shots") if isinstance(shot_data, dict) else shot_data
    selected = [row for row in shots or [] if row.get("id") in (group.get("shots") or [])]
    prompts = _load(os.path.join(directory, "prompts.yaml"))
    intent = group.get("intent") or group.get("story_purpose") or project.get("intent") or project_data.get("intent")
    feeling = group.get("viewer_feeling") or project.get("viewer_feeling")
    nonnegotiables = group.get("non_negotiables") or []
    dialogue = [{"shot": s.get("id"), "line": s.get("lyric")} for s in selected if s.get("lyric")]
    decisions = {
        "creative_director": {"story_purpose": intent, "viewer_feeling": feeling, "non_negotiables": nonnegotiables},
        "showrunner": {"ordered_beats": [{"shot": s.get("id"), "beat": s.get("beat"), "emotion": s.get("emotion")} for s in selected]},
        "cinematographer": {"coverage": [{"shot": s.get("id"), "framing": s.get("framing"), "composition": s.get("composition"), "camera": s.get("camera")} for s in selected]},
        "production_designer": {"sets": [{"shot": s.get("id"), "set": s.get("set")} for s in selected], "project_look": prompts.get("video_suffix") or prompts.get("style")},
        "script_supervisor": {"continuity": [{"shot": s.get("id"), "blocking": s.get("blocking"), "locks": s.get("locks")} for s in selected]},
        "copywriter": {"dialogue": dialogue, "required": bool(dialogue)},
        "seedance_engineer": {"model": group.get("model") or project.get("video_model"), "input_mode": group.get("input_mode"), "references": group.get("refs") or []},
    }
    missing = []
    if not intent:
        missing.append({"owner": "creative_director", "decision": "story_purpose"})
    if not feeling:
        missing.append({"owner": "creative_director", "decision": "viewer_feeling"})
    if any(not x.get("beat") for x in decisions["showrunner"]["ordered_beats"]):
        missing.append({"owner": "showrunner", "decision": "ordered_beats"})
    if any(not x.get("blocking") for x in decisions["script_supervisor"]["continuity"]):
        missing.append({"owner": "script_supervisor", "decision": "blocking"})
    return {"decisions": decisions, "missing": missing}
