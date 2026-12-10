#!/usr/bin/env python3
"""Sending a story in (Grace, Dec 10 2026): she picks Keep or Suggest; the setting comes first; Studio's
suggestions keep her setting and genre. The seats are stand-ins; everything Studio decides is real."""
import os
import shutil
import sys
import tempfile
from unittest.mock import patch

import yaml

BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin")
sys.path.insert(0, BIN)

import capability_runner as runner  # noqa: E402
import capability_tasks as tasks  # noqa: E402
import studio_routes  # noqa: E402
import studio_preproduction_routes  # noqa: F401,E402


def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(value if isinstance(value, str) else yaml.safe_dump(value, allow_unicode=True, sort_keys=False))


def project(root, **extra):
    write(os.path.join(root, "project.yaml"), {"project": {"title": "Fixture", "format": "narrative_short", "modules": [], **extra}})
    write(os.path.join(root, "source", "idea.md"), "罗真 and 杨也 meet again in her Shanghai apartment after the breakup. Phone, keys, a box of his things.")
    for name in ("structure", "bibles"):
        os.makedirs(os.path.join(root, name), exist_ok=True)


def config(root):
    return yaml.safe_load(open(os.path.join(root, "project.yaml"), encoding="utf-8"))["project"]


class Seat:
    """Stands in for the Showrunner: answers the setting question and returns the artifact it is given."""
    def __init__(self, artifact):
        self.artifact, self.calls = artifact, []

    def __call__(self, seat, kind, prompt, system, cwd, room=None, turn=None, response_schema=None, **_):
        self.calls.append({"turn": turn, "schema": response_schema, "prompt": prompt})
        if turn == "state-setting":
            return {"status": "ok", "artifact": {"setting": "modern", "why": "a present-day apartment and phones"}}
        art = self.artifact(prompt) if callable(self.artifact) else self.artifact
        return {"status": "ok", "artifact": art}


def run(root, seat):
    with patch.object(runner.room, "call_seat", seat), patch.object(runner, "_verify_execution", return_value=None):
        return runner.run_preproduction(root, "develop_source")


KEEP = {"title": "罗真与杨也", "premise": "They return his things", "source_brief": "Her story, as written.",
        "creative_constraints": ["Keep the ending"], "open_questions": ["Is the cat his or hers?"]}


def suggest(genre="realist romance", setting="modern"):
    def make(prompt):
        offered = yaml.safe_load(prompt.split("library_gap empty:\n", 1)[1].split("\n\n", 1)[0]) if "library_gap empty:" in prompt else []
        used = [{"path": row["path"], "library": row["library"], "why": "fits"} for row in offered[:2]]
        return {"title": "罗真与杨也", "source_setting": "modern", "source_genre": "realist romance",
                "yours": {"title": "Hers", "hook": "h", "premise": "p", "source_brief": "Her story, as written."},
                "suggestions": [{"id": "s1", "title": "His side", "hook": "h", "premise": "p", "source_brief": "b", "setting": setting,
                                 "genre": genre, "differs_by": "point_of_view", "difference": "Told from his side.", "used": used,
                                 "invented": ["new"]}],
                "library_gap": "" if used else "Too few modern cards fit; this suggestion is invented.",
                "creative_constraints": [], "open_questions": []}
    return make


def main():
    root = tempfile.mkdtemp(prefix="studio-story-modes-")
    try:
        project(root)
        try:
            run(root, Seat(KEEP))
            raise AssertionError("ran without a chosen mode")
        except tasks.CapabilityTaskError as exc:
            assert "Keep my story" in str(exc)
        code, out = studio_routes.dispatch_post("/api/capability/run", {"project": root, "body": {"capability": "develop_source"},
                                                                         "enqueue": lambda *a: {"id": "x"}})
        assert code == 400 and "Keep my story" in out["msg"], (code, out)

        # Keep: setting read first by the Showrunner, one faithful brief, no library, no directions
        runner.save_story_mode(root, "keep")
        seat = Seat(KEEP)
        result = run(root, seat)
        assert result["status"] == "needs_approval", result
        assert seat.calls[0]["turn"] == "state-setting" and config(root)["setting"] == "modern"
        assert seat.calls[1]["schema"] is runner.DEVELOP_KEEP_SCHEMA and "keep my story as written" in seat.calls[1]["prompt"]
        task = tasks.load_task(root, result["id"])
        assert "library_candidates" not in task["inputs"] and task["inputs"]["setting"]["from"] == "showrunner"
        art = yaml.safe_load(open(os.path.join(root, task["artifact"]["path"]), encoding="utf-8"))
        assert "directions" not in art and art["story_mode"] == "keep" and art["open_questions"] == ["Is the cat his or hers?"]
        runner.approve(root, result["id"])                                  # a Keep brief is approved as it is
        assert "Her story, as written." in open(os.path.join(root, "source", "source-brief.md"), encoding="utf-8").read()
        assert config(root)["setting_by"] == "showrunner"
        seat = Seat(KEEP)
        run(root, seat)
        assert seat.calls[0]["turn"] == "state-setting"                      # the Showrunner's read is redone each run

        # Suggest: only modern or any cards are offered; her version is card 1
        runner.save_story_mode(root, "suggest")
        runner.save_project_setting(root, "modern", by="grace")              # Grace's own choice is kept, never re-read
        seat = Seat(suggest())
        result = run(root, seat)
        assert result["status"] == "needs_approval", result
        assert all(c["turn"] != "state-setting" for c in seat.calls)
        task = tasks.load_task(root, result["id"])
        offered = task["inputs"]["library_candidates"]
        assert all(row["setting"] in ("modern", "any") and row["library"] == "story" for row in offered), offered
        assert task["inputs"]["shelf"]["unlabelled"] == 0
        art = yaml.safe_load(open(os.path.join(root, task["artifact"]["path"]), encoding="utf-8"))
        assert [d["origin"] for d in art["directions"]] == ["grace", "studio"] and art["library"]["setting"] == "modern"
        assert [d["id"] for d in art["directions"]] == ["yours", "studio-1"]
        code, out = studio_routes.dispatch_post("/api/preproduction/direction", {"project": root, "body": {
            "task": result["id"], "direction": "yours", "setting": "modern"}})
        assert code == 200 and out["ok"], out
        assert "Her story, as written." in open(os.path.join(root, "source", "source-brief.md"), encoding="utf-8").read()

        # A suggestion that changes the genre or the setting never reaches Grace
        def period_source(prompt):
            return {**suggest()(prompt), "source_setting": "period"}
        for bad in (suggest(genre="past-life fantasy"), suggest(setting="period"), period_source):
            result = run(root, Seat(bad))
            assert result["status"] == "failed" and any(w in result["detail"] for w in ("genre", "setting", "read the source")), result["detail"]
        print("PASS: story modes, setting first, fitting library only")
    finally:
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
