#!/usr/bin/env python3
"""Generate a code-backed audit of Studio actions against the capability catalog."""
import os
import re

import yaml


PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PIPE, "docs", "CAPABILITY-AUDIT.md")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def uniq(values):
    return list(dict.fromkeys(values))


def render():
    caps = (yaml.safe_load(read(os.path.join(PIPE, "rules", "capabilities.yaml"))) or {}).get("capabilities") or {}
    roster = (yaml.safe_load(read(os.path.join(PIPE, "team", "roster.yaml"))) or {}).get("seats") or []
    lgc = read(os.path.join(PIPE, "bin", "lgc.py"))
    ui = read(os.path.join(PIPE, "bin", "ui.py"))
    room = read(os.path.join(PIPE, "bin", "room.py"))
    next_kinds = uniq(re.findall(r'add\([^\n]*?"([a-z][a-z0-9_]*)"', lgc[lgc.find("def next_steps"):lgc.find("def active_lessons")]))
    post_routes = uniq(re.findall(r'u\.path == "(/api/[^"]+)"', ui[ui.find("def do_POST"):]))
    cli = uniq(re.findall(r'sp\.add_parser\("([^"]+)"\)', lgc))
    task_calls = len(re.findall(r'call_seat\(', "\n".join(read(os.path.join(PIPE, "bin", p)) for p in os.listdir(os.path.join(PIPE, "bin")) if p.endswith(".py")))) - 1
    aliases = {
        "intent": "set_project_intent", "source": "develop_source", "storycheck": "review_story",
        "structure": "design_structure", "masters": "build_bibles", "bibles": "build_bibles",
        "shotlist": "plan_shots", "blocking": "validate_blocking", "stills_fix": "generate_stills",
        "stills_make": "generate_stills", "stills_check": "still_review", "stills_review": "still_review",
        "clips_review": "review_video", "video_prompts": "write_group_prompt", "clips_make": "generate_video",
        "edit": "write_edit_plan, render_edit, edit_review", "release": "finish_and_release",
        "learn": "promote_learning", "fight_refs": "study_craft_reference", "fight_map": "plan_fight",
    }
    rows = []
    for sid in next_kinds:
        matched = [x.strip() for x in aliases.get(sid, "").split(",") if x.strip() in caps]
        rows.append(f"| `{sid}` | {', '.join('`'+x+'`' for x in matched) or 'unmapped'} |")
    seat_rows = []
    for seat in roster:
        seat_rows.append(f"| `{seat.get('id')}` | {', '.join(seat.get('owns') or [])} | {', '.join(seat.get('kb_dirs') or []) or 'none declared'} | `{seat.get('card')}` |")
    return f"""# Studio capability audit

Generated from live code by `python3 pipeline/tools/capability_audit.py`.

## Coverage summary

- Catalog rows: **{len(caps)}**
- NEXT kinds found in `lgc.py`: **{len(next_kinds)}**
- Studio POST routes found in `ui.py`: **{len(post_routes)}**
- CLI commands found in `lgc.py`: **{len(cli)}**
- Bespoke `call_seat(..., task, ...)` call sites: **{task_calls}**

The low task-call count is the central execution gap: most Studio actions call deterministic scripts, while general seat work is still expressed as a NEXT label or Room conversation rather than a durable task.

## NEXT-to-capability coverage

| NEXT kind | Catalog match |
|---|---|
{chr(10).join(rows)}

## Seats and declared knowledge access

| Seat | Owns | Narrow KB dirs | Card |
|---|---|---|---|
{chr(10).join(seat_rows)}

Runtime `read_dirs` currently grants all seats the whole KB, so `kb_dirs` does not enforce task relevance. Correct routing must come from knowledge packs, not ambient filesystem access.

## Studio POST actions

{chr(10).join('- `'+x+'`' for x in post_routes)}

## CLI actions

{chr(10).join('- `'+x+'`' for x in cli)}

## Audit interpretation

- A route or CLI command is an executor or UI action, not automatically a capability.
- A NEXT label is a scheduling hint, not a durable assignment.
- A Room seat response is discussion, not a completed production artifact.
- A capability is complete only when assignment, knowledge, authority, artifact, validation, logging and NEXT advancement are all connected.
"""


def main():
    text = render()
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(OUT)


if __name__ == "__main__":
    main()
