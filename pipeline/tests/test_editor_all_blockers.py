"""The Editor review lists every blocker in one pass and the cut gate reads the whole list (Dec 7, 罗真与杨也:
the review returned one blocker per pass, so each fix revealed the next and Lock as final never opened)."""
import os
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import edit_review
import room


def main():
    with tempfile.TemporaryDirectory() as tmp:
        render = os.path.join(tmp, "cut.mp4")
        with open(render, "wb") as f:
            f.write(b"x")
        ok_rows = {"pacing": "pass", "story_order": "pass", "music_fit": "not_applicable", "continuity": "pass"}
        base = {"file": render, "identity": edit_review.render_identity(render), "approved": True,
                "check": {"rows": [{"name": "a"}], "fails": 0},
                "review": {"status": "done", "checks": ok_rows},
                "checker": {"status": "done", "verdict": "pass", "independent": True,
                            "maker": "studio_edit_engine", "reviewer": "independent_checker"}}
        assert edit_review.cut_gates(base)["passed"]
        multi = {**base, "review": {"status": "done", "checks": ok_rows, "findings": [
            {"strip": 1, "blocker": False}, {"strip": 2, "blocker": True}], "proposal": {"strip": 1, "blocker": False}}}
        assert edit_review.cut_gates(multi)["editor"] == "Fail"
        soft = {**base, "review": {"status": "done", "checks": ok_rows, "findings": [
            {"strip": 1, "blocker": False}, {"strip": 2, "blocker": False}]}}
        assert edit_review.cut_gates(soft)["passed"]

        strips = [{"strip": n, "label": f"cut {n}", "time": float(n), "start": 0.0, "file": os.path.join(tmp, f"s{n}.jpg")}
                  for n in (1, 2, 3)]
        reply = {"status": "ok", "reply": "Three problems.", "proposals": [
            {"kind": "edit_gate", "args": {"pacing": "pass", "story_order": "pass", "music_fit": "pass", "continuity": "fail"}},
            {"kind": "edit_review", "args": {"strip": 1, "change": "Join is abrupt.", "action": "review_only", "blocker": True}},
            {"kind": "edit_review", "args": {"strip": 2, "change": "Remove the flash.", "action": "remove_effect", "blocker": True}},
            {"kind": "edit_review", "args": {"strip": 3, "change": "Tail is silent.", "blocker": False}},
            {"kind": "edit_review", "args": {"strip": 99, "change": "Not a real strip."}}]}
        with patch.object(room, "read_dirs", return_value=[tmp]), patch.object(room, "paused", return_value=None), \
             patch.object(room, "seat_map", return_value={"editor": {"id": "editor"}}), \
             patch.object(room, "setup_status", return_value={"ok": True}), \
             patch.object(room, "usage_today", return_value={"cap": None, "used": 0}), \
             patch.object(room, "card_text", return_value="x"), patch.object(room, "system_prompt", return_value="x"), \
             patch.object(room, "call_seat", return_value=reply) as seat:
            review = edit_review.editor_review("fixture", tmp, strips, [], timeline={"segments": []}, edit=None)
        prompt = seat.call_args.args[2]
        assert "EVERY blocker" in prompt and "one proposal per blocker" in prompt
        assert [f["strip"] for f in review["findings"]] == [1, 2, 3], review
        assert review["proposal"]["strip"] == 2, "a removable effect is the buildable proposal"
        assert review["findings"][2]["blocker"] is False
    print("editor all-blockers: ok")


if __name__ == "__main__":
    main()
