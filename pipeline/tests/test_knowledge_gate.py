#!/usr/bin/env python3
"""Fast unit tests for the shared knowledge/provenance gate."""
import os
import sys
import tempfile

import yaml

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(SRC, "bin"))
import knowledge_gate as G  # noqa: E402
import lgc  # noqa: E402


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


def project(fight=True):
    d = tempfile.mkdtemp(prefix="knowledge-gate-")
    write(os.path.join(d, "project.yaml"), yaml.safe_dump({"project": {"modules": ["fight"] if fight else []}}))
    return d


def test_edit_gate():
    d = project()
    edit = {"provenance": {"edit_plan": "structure/edit-plan.md"}}
    assert "does not exist" in G.validate_edit(d, edit)[0]
    write(os.path.join(d, "structure", "edit-plan.md"), "# Plan\n\nApproved by Grace: not yet\n")
    p = G.validate_edit(d, edit)
    assert any("Sources read" in x for x in p) and any("Approved" in x for x in p)
    write(os.path.join(d, "structure", "edit-plan.md"), """# Plan

## Sources read
- `pipeline/team/cards/editor.md`
- `kb/craft/editing.md`
- `kb/craft/techniques.yaml`
- `kb/craft/fight-rhythm.md`
- `structure/beat-map.md`

Approved by Grace: 2026-12-04, yes
""")
    assert G.validate_edit(d, edit) == []
    assert G.require_edit(d, edit)


def test_mentions_outside_sources_do_not_count():
    d = project(False)
    write(os.path.join(d, "structure", "edit-plan.md"), """# Plan
I remember editing.md and techniques.yaml and the editor card.
Approved by Grace: yes
""")
    p = G.validate_edit(d, {"provenance": {"edit_plan": "structure/edit-plan.md"}})
    assert any("Sources read" in x for x in p)


def test_prompt_gate():
    d = project(True)
    # Required project-local inputs. Shared KB paths exist in the real tree used by the module.
    for path in ("shots.yaml", "scenes.yaml", "project.yaml", "prompts.yaml", "takes.csv"):
        if path != "project.yaml":
            write(os.path.join(d, path), "{}\n")
    os.makedirs(os.path.join(d, "bibles"), exist_ok=True)
    write(os.path.join(d, "structure", "beat-map.md"), "# Beat map\n")
    prompt = "one coherent resolved prompt"
    sources = G.prompt_required_sources(d)
    provenance = {"author": "seedance_engineer", "authored_at": "2026-12-04T07:00:00-05:00", "sources_read": sources,
                  "before_sending": True, "resolved_prompt_sha256": G.prompt_sha256(prompt)}
    # The temporary project sees the repository's shared sources through ROOT but its own local sources through d.
    missing_shared = [x for x in G.prompt_check(d) if not x["exists"] and (x["source"].startswith("kb/") or x["source"].startswith("pipeline/"))]
    assert not missing_shared, missing_shared
    assert G.validate_prompt(d, "G01", prompt, provenance) == []
    changed = G.validate_prompt(d, "G01", prompt + " changed", provenance)
    assert any("changed after" in x for x in changed)


def test_chat_prompt_gate():
    d = project(False)
    sources = "\n".join(f"- `{source}`" for source in G.prompt_required_sources(d))
    checklist = "\n".join(f"- [x] check {number + 1}" for number in range(G.before_sending_count()))
    artifact = f"""# Prompt
one coherent provider prompt

## Sources read
{sources}

## Before sending
{checklist}
"""
    assert G.validate_chat_prompt(d, artifact) == []
    assert G.require_chat_prompt(d, artifact)
    broken = artifact.replace("## Before sending", "## Notes")
    assert any("Before sending" in problem for problem in G.validate_chat_prompt(d, broken))
    unchecked = artifact.replace("- [x] check 1", "- [ ] check 1")
    assert any("current KB list" in problem for problem in G.validate_chat_prompt(d, unchecked))


def test_markdown_prompt_bridge():
    d = tempfile.mkdtemp(prefix="prompt-source-")
    write(os.path.join(d, "structure", "prompts.md"), """# Prompts

## Shared opening
```text
identity and look
```

## G1 · first group
```
timed coherent action
```
""")
    got = lgc.markdown_prompt(d, {"file": "structure/prompts.md", "heading": "G1", "prepend_heading": "Shared opening"})
    assert got == "identity and look\ntimed coherent action"


def test_group_source_and_gate_metadata_survive_resolution():
    d = tempfile.mkdtemp(prefix="group-contract-")
    write(os.path.join(d, "structure", "prompts.md"), "## Shared\n```\nidentity\n```\n## G1\n```\naction\n```\n")
    write(os.path.join(d, "prompts.yaml"), "video_suffix: ''\n")
    p = {"project": {"video_model": "seedance_dreamina"}, "_version": None}
    shots = [{"id": "S01", "time": [0, 4], "subject_action": "move", "sfx": "wind"}]
    g = {"id": "G1", "shots": ["S01"], "input_mode": "reference_images", "references_approved": False,
         "prompt_source": {"file": "structure/prompts.md", "prepend_heading": "Shared", "heading": "G1"}}
    got = lgc.group_info(d, p, shots, g, [g])
    assert got["prompt_custom"] == "identity\naction"
    assert got["input_mode"] == "reference_images" and got["references_approved"] is False


def test_beat_sends_the_last_shots_approved_end_still():
    d = tempfile.mkdtemp(prefix="beat-end-")
    write(os.path.join(d, "prompts.yaml"), "video_suffix: ''\n")
    p = {"project": {"video_model": "seedance_dreamina"}, "_version": None}
    shots = [{"id": "S09", "time": [0, 4], "subject_action": "look", "keeper_still": "S09_start.png", "end_frame_file": "S09_end.png"}]
    g = {"id": "G7", "shots": ["S09"]}
    assert lgc.group_info(d, p, shots, g, [g])["end"] == "S09_end.png"   # approved with Use as end, beat names no end shot
    shots[0]["end_frame_file"] = None
    assert not lgc.group_info(d, p, shots, g, [g])["end"]


if __name__ == "__main__":
    test_edit_gate()
    test_mentions_outside_sources_do_not_count()
    test_prompt_gate()
    test_chat_prompt_gate()
    test_markdown_prompt_bridge()
    test_group_source_and_gate_metadata_survive_resolution()
    test_beat_sends_the_last_shots_approved_end_still()
    print("PASS knowledge gate")
