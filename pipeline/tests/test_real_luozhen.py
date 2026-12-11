#!/usr/bin/env python3
"""Regressions from a REAL run (luozhen-yangye-3, Dec 11, 12:09 am): the real scenes, sheets and shot plan the Cinematographer wrote,
saved under tests/fixtures/luozhen-yangye-3. Every failure on Dec 10 was something made-up test data did not predict, so these run on
what the seats actually wrote."""
import copy
import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "bin"))
import capability_runner as runner
import plan_names

FIX = os.path.join(HERE, "fixtures", "luozhen-yangye-3")
FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


root = tempfile.mkdtemp(prefix="studio-real-")
try:
    for name in ("project.yaml", "scenes.yaml"):
        shutil.copy(os.path.join(FIX, name), os.path.join(root, name))
    plan = yaml.safe_load(open(os.path.join(FIX, "plan-dec11-0009.yaml"), encoding="utf-8"))
    advice = []
    blockers = runner.plan_problems(root, copy.deepcopy(plan), advice)

    # S09, S10, S15, S18, S20: an over the shoulder aimed at where 杨也 STARTS is behind him once he walks to the door. Those block.
    check("his own shots that lose him block", sorted(b.split(":")[0] for b in blockers), ["S09", "S10", "S15", "S18", "S20"])
    check("each says which setups would hold him", all("Setups of this scene that hold 杨也 there" in b for b in blockers), True)
    # nothing else blocks on this plan: no missing fields, no setup off the sheet, no flip
    check("no missing field blocks", [b for b in blockers if " lacks " in b], [])

    # advice: props are one line per prop, never one per shot, and the groups put the likeliest to hurt a still first
    props = [a for a in advice if a.startswith("Recurring prop")]
    check("prop advice is one line per prop", len(props) == len({p.split(":")[0] for p in props}), True)
    check("fewer than 12 prop lines (it was 46 notes)", len(props) < 12, True)
    groups = plan_names.group_advice(advice)
    check("every advice line is in one group", sum(g["count"] for g in groups), len(advice))
    check("the likeliest to hurt a still come first", [g["kind"] for g in groups][:2] in (["far", "jump"], ["far", "line"], ["jump", "line"], ["far", "join"], ["jump", "join"], ["line", "join"]) or groups[0]["kind"] in ("subject", "far"), True)
    check("advice never blocks", all(not b.startswith("Recurring prop") for b in blockers), True)

    # Dec 11: Review said "Validated and ready" and approval refused, because two black title cards (S06, S29) have no scene, set or framing.
    # One list of required fields serves the plan check and approval, and a card the edit makes needs only its time and beat.
    pcfg = yaml.safe_load(open(os.path.join(root, "project.yaml"), encoding="utf-8"))
    cards = [s for s in plan["shots"] if s.get("make") == "edit"]
    check("the real plan has black cards with no scene", sorted(s["id"] for s in cards if not s.get("scene")), ["S06", "S29"])
    check("a title card is complete with its time and beat", [runner.shot_missing(pcfg, s) for s in cards], [[] for _ in cards])
    check("a camera shot without its scene is not", runner.shot_missing(pcfg, dict(cards[0], make=None)) != [], True)
    check("no shot of the real plan lacks a field", [s["id"] for s in plan["shots"] if runner.shot_missing(pcfg, s)], [])

    # the hand-off tells the Cinematographer where each walking subject is held
    import staging_step
    staged = staging_step.staged_scenes(root)
    note = staging_step.handoff_note(staged)
    check("the hand-off lists where each setup holds its subject", "holds_subject_only_when_at" in note, True)
finally:
    shutil.rmtree(root, ignore_errors=True)

if FAILS:
    print("\n".join("FAIL " + f for f in FAILS))
    sys.exit(1)
print("real luozhen-yangye-3 run: all checks pass")
