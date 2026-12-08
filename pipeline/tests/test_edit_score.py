"""Scorecard and automatic opening-flash revision on a disposable project."""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from unittest.mock import DEFAULT, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import autoedit
import edit_engine
import edit_review
import edit_score
import edit_notes
import lgc
import ui
import edittools
import room
import roomapply
import videogen
import knowledge_gate


def main():
    grid_edit = {"song": {"beats": [0, 0.5, 1, 1.5, 2, 2.5], "duration": 2.25}, "segments": [{}, {}]}
    timeline = {"fps": 30, "segments": [{"land": 0, "end": 1.25}, {"land": 1.25, "end": 2.25}]}
    export = {"rows": [["PASS"]]}
    rows = {r["name"]: r["state"] for r in edit_score.score(grid_edit, timeline, {}, 2.25, export)}
    assert rows["Beat lock"] == rows["Shot lengths"] == rows["Rendered duration"] == "pass"
    timeline["segments"][1]["land"] = 1.37
    rows = {r["name"]: r["state"] for r in edit_score.score(grid_edit, timeline, {}, 2.5, export)}
    assert rows["Beat lock"] == rows["Shot lengths"] == rows["Rendered duration"] == "fail"

    with tempfile.TemporaryDirectory() as projects, patch.object(lgc, "PROJ", projects), patch.object(room, "PROJ", projects), \
         patch.object(room, "TEAM", "/unconfigured-fixture-team"):
        d = os.path.join(projects, "fixture")
        clips = os.path.join(d, "media", "clips")
        os.makedirs(clips)
        with open(os.path.join(d, "project.yaml"), "w", encoding="utf-8") as f:
            f.write("project: {id: fixture, media_root: media, target_seconds: 2}\n")
        os.makedirs(os.path.join(d, "edit"), exist_ok=True)
        required = knowledge_gate.edit_required_sources(d)
        with open(os.path.join(d, "edit", "plan.md"), "w", encoding="utf-8") as f:
            f.write("# Fixture edit plan\n\n## Sources read\n" + "\n".join(f"- {source}" for source in required) + "\n\nApproved by Grace: test fixture\n")
        ff, _ = autoedit._tools()
        subprocess.run([ff, "-v", "error", "-f", "lavfi", "-i", "testsrc=s=64x64:r=30:d=2",
                        "-pix_fmt", "yuv420p", os.path.join(clips, "a.mp4")], check=True)
        for name in ("b.mp4", "peak.mp4"):
            shutil.copyfile(os.path.join(clips, "a.mp4"), os.path.join(clips, name))
        timed = {"base": "montage", "fps": 30, "song": {"beats": [i / 2 for i in range(12)]},
                 "segments": [{"clip": "a.mp4", "shot": "S01", "pieces": [[0, 2, 1]]},
                              {"clip": "b.mp4", "shot": "S02", "pieces": [[0, 1.5, 1]]},
                              {"clip": "peak.mp4", "shot": "S03", "pieces": [[0, 2, 1]]}]}
        movement = {"duration": 2, "median_change": 6, "rows": [{"t": i / 10, "change": 6} for i in range(20)]}
        measured = {"a.mp4": {**movement, "dead": [[0, .5]]}, "b.mp4": movement}
        note = {"id": 1, "time": .2, "shot": "S01", "segment": 0, "text": "too slow"}
        replies, adjusted = edit_notes.answer([note], timed, d, clips, measures=measured,
                                             peak={"shot": "S03", "loudest": [3.5, 5.5]})
        assert replies[0]["kind"] == "apply"
        assert adjusted["segments"][0]["pieces"] == [[.5, 2, 1]]
        assert adjusted["segments"][1]["pieces"] == [[0, 2, 1]]
        replies, unadjusted = edit_notes.answer([note], timed, d, clips, measures=measured, blocked=[1],
                                               peak={"shot": "S03", "loudest": [3.5, 5.5]})
        assert unadjusted == timed and replies[0]["kind"] == "decision"
        hit_cut = {**timed, "segments": [{**timed["segments"][0], "pieces": [[0, 1.9, 1]],
                                        "hits": [{"at": .7, "strength": 3}, {"at": 1.3, "strength": 1}]}]}
        notes = [{"id": 1, "time": .7, "shot": "S01", "segment": 0, "text": "no hit at 0.7"},
                 {"id": 2, "time": 1.3, "shot": "S01", "segment": 0, "text": "make 1.3 the big one"}]
        before_hits = edit_engine.timeline(hit_cut, clips, d)
        replies, changed_hits = edit_notes.answer(notes, hit_cut, d, clips, measures=measured)
        assert [reply["kind"] for reply in replies] == ["apply", "apply"]
        assert edit_engine.timeline(changed_hits, clips, d)["length"] == before_hits["length"]
        assert changed_hits["segments"][0]["hits"] == [{"at": 1.3, "strength": 3}]
        speed_cut = {**timed, "segments": [{**timed["segments"][0], "pieces": [[0, .3, 1], [.3, .9, 1.5], [.9, 1.9, 1]],
                                         "hits": [{"at": .95, "strength": 2}], "moves": ["speed_ramp"]}]}
        speed_note = {"id": 3, "time": .5, "shot": "S01", "segment": 0, "text": "don't speed up the stand"}
        replies, restored = edit_notes.answer([speed_note], speed_cut, d, clips,
                                              measures={"a.mp4": {"dead": [[.3, .9]]}})
        assert replies[0]["kind"] == "apply"
        restored_segment = restored["segments"][0]
        assert [piece[2] for piece in restored_segment["pieces"]] == [1, 1, 1]
        assert abs(restored_segment["pieces"][-1][1] - 1.7) < .001
        restored_track = edit_engine.timeline(restored, clips, d)
        assert restored_track["length"] == edit_engine.timeline(speed_cut, clips, d)["length"]
        assert restored_track["segments"][0]["effects"] == [{"key": "impact_frame", "t": 1.133}]
        edit_engine.render({**restored, "size": [64, 64]}, clips, os.path.join(d, "restored.mp4"),
                           os.path.join(d, "restore-work"), project_dir=d, write_map=False)
        assert abs(edittools.probe(os.path.join(d, "restored.mp4"))["duration"] - restored_track["length"]) < .04
        replies, unchanged = edit_notes.answer([speed_note], speed_cut, d, clips, measures=measured)
        assert replies[0]["kind"] == "decision" and unchanged == speed_cut
        timeline = edit_engine.timeline(timed, clips, d)
        assert edit_notes.pin(timeline, timed, 1.5, 3.75)["end"] == 3.75
        assert edit_notes.pin(timeline, timed, 3.75, 1.5) is None
        range_note = {"id": 2, "text": "Too slow", "trim": True, **edit_notes.pin(timeline, timed, 1.5, 3.75)}
        replies, trimmed = edit_notes.answer([range_note], timed, d, clips)
        assert replies[0]["kind"] == "apply" and replies[0]["end"] == 3.75
        assert [part["shot"] for part in trimmed["segments"]] == ["S01", "S03"]
        assert trimmed["segments"][0]["pieces"] == [[0.0, 1.5, 1]]
        assert trimmed["segments"][1]["pieces"] == [[0.25, 2.0, 1]]
        assert edit_engine.timeline(trimmed, clips, d)["length"] == 3.25
        edit_engine.render({**trimmed, "size": [64, 64]}, clips, os.path.join(d, "trim.mp4"),
                           os.path.join(d, "trim-work"), project_dir=d, write_map=False)
        assert abs(edittools.probe(os.path.join(d, "trim.mp4"))["duration"] - 3.25) < 0.08
        cut = edit_notes.trim_range({**timed, "base": "cut"}, d, clips, 0.5, 1.0)
        assert [part["pieces"] for part in cut["segments"][:2]] == [[[0.0, 0.5, 1.0]], [[1.0, 2.0, 1.0]]]
        blended = {**timed, "segments": [timed["segments"][0], {**timed["segments"][1], "xfade_in": 0.5}, timed["segments"][2]]}
        reply, unchanged = edit_notes.answer([range_note], blended, d, clips)
        assert unchanged == blended and "overlaps a transition" in reply[0]["detail"]
        _, p, _, _, edir = autoedit._ctx("fixture")
        segment = {"clip": "a.mp4", "pieces": [[0, 2, 1]], "flash_in": 0.1}
        plan = {"project": "fixture", "made": "fixture", "length": 2, "gaps": ["S02 has no clip"],
                "draft_edit": {"base": "montage", "fps": 30, "segments": [segment], "fade_out_s": 0.1}}
        with patch.object(autoedit, "frame_size", return_value=[64, 64]):
            job = autoedit._queue_preview(d, p, edir, plan)
        autoedit.resume_previews()
        for _ in range(200):
            state = autoedit.preview_state("fixture")
            if state["state"] != "edit_running":
                break
            time.sleep(0.05)
        assert state["state"] == "edit_done", state
        first, second = state["rounds"]
        for round_, expected in ((first, "fail"), (second, "pass")):
            rows = {r["name"]: r["state"] for r in round_["score"]}
            assert rows["Opening flash"] == expected
            assert rows["Footage gaps"] == "fail"
            assert rows["Same-scene joins"] == "review"
            assert rows["Beat lock"] == "not applicable"
            assert os.path.isfile(round_["file"])
        assert second["file"] == state["file"] and second["reason"]
        assert videogen.read_jobs(d)[0]["edit"]["segments"][0] == segment
        assert edit_score.opening_revision({"segments": [{"clip": "a.mp4"}]}) is None
        assert job["pid"] == videogen.read_jobs(d)[0]["pid"]
        assert first["strips"] and not second["strips"]
        strip = first["strips"][0]
        with open(strip["file"], "rb") as jpg:
            assert jpg.read(2) == b"\xff\xd8"
        reply = {"status": "ok", "reply": "Strip 1 starts on a flash.",
                 "proposals": [{"kind": "edit_review", "args": {"strip": 999, "change": "Invalid strip"}},
                               {"kind": "edit_review", "args": {"strip": strip["strip"], "change": "Remove the flash."}}]}
        systems = []

        def fake_editor(_seat, _kind, _prompt, sysfile, _cwd, **_kwargs):
            with open(sysfile, encoding="utf-8") as file:
                systems.append(file.read())
            return DEFAULT

        os.makedirs(os.path.join(d, "structure"))
        with open(os.path.join(d, "structure", "beat-map.md"), "w", encoding="utf-8") as file:
            file.write("| Shot | In | Dur | Phase | Speed (edit) |\n"
                       "| S01 | 0.5 | 0.75 | 击中 | slow-mo |\n")
        assert "interactive Studio Room" in room.system_prompt("fixture")
        with patch.object(room, "read_dirs", return_value=[]), patch.object(room, "paused", return_value=None), \
             patch.object(room, "seat_map", return_value={"editor": {"id": "editor"}}), \
             patch.object(room, "setup_status", return_value={"ok": True}), \
             patch.object(room, "usage_today", return_value={"cap": None, "used": 0}), \
             patch.object(room, "card_text", return_value="fixture"), \
             patch.object(autoedit.fight_wiring, "enabled", return_value=True), \
             patch.object(edit_review, "independent_cut_check", return_value={"status": "done", "verdict": "pass",
                          "independent": True, "maker": "studio_edit_engine", "reviewer": "independent_checker"}), \
             patch.object(room, "call_seat", return_value=reply, side_effect=fake_editor) as seat:
            assert not autoedit.start_editor_review("fixture", {"job": "stale", "round": 0})["ok"]
            assert autoedit.start_editor_review("fixture", {"job": job["pid"], "round": 0})["ok"]
            for _ in range(100):
                state = autoedit.preview_state("fixture")
                if not state["reviewing"]:
                    break
                time.sleep(0.05)
            result = state["rounds"][0]["review"]
            assert result["proposal"] == {"strip": strip["strip"], "time": strip["time"], "change": "Remove the flash.",
                                          "action": "review_only"}
            assert strip["file"] in seat.call_args.args[2]
            assert "0.50 to 1.25 s: S01 击中 slow-mo" in seat.call_args.args[2]
            assert "fight-rhythm.md" in seat.call_args.args[2]
            assert "Studio edit gate review" in systems[0]
            assert "interactive Studio Room" not in systems[0]
            assert not autoedit.start_editor_review("fixture", {"job": job["pid"], "round": 0})["ok"]
            assert seat.call_count == 1

            segment = {"clip": "a.mp4", "pieces": [[0, 2, 1]], "punch": {"at": 0.5, "amount": 0.1}}
            plan["draft_edit"] = {**plan["draft_edit"], "segments": [segment]}
            plan.update(made="second fixture", status="approved")
            plan_path = os.path.join(edir, "plan.json")
            autoedit._write_json(plan_path, plan)
            with patch.object(autoedit, "frame_size", return_value=[64, 64]):
                job = autoedit._queue_preview(d, p, edir, plan)
            autoedit.resume_previews()
            for _ in range(200):
                state = autoedit.preview_state("fixture")
                if state["state"] != "edit_running":
                    break
                time.sleep(0.05)
            assert state["state"] == "edit_done", state
            source = state["rounds"][0]
            seat.return_value = {"status": "ok", "reply": "The punch distracts from the shot.",
                                 "proposals": [{"kind": "edit_review", "args": {"strip": source["strips"][0]["strip"],
                                                "action": "remove_effect", "change": "Remove the punch."}}]}
            with patch.object(autoedit.edit_plan, "render_md", return_value="fixture"):
                assert autoedit.start_editor_review("fixture", {"job": job["pid"], "round": 0})["ok"]
                for _ in range(200):
                    state = autoedit.preview_state("fixture")
                    if not state["reviewing"] and state["state"] != "edit_running":
                        break
                    time.sleep(0.05)
                assert len(state["rounds"]) == 1 and state["rounds"][0]["review"]["can_build"]
                request = {"job": job["pid"], "round": 0}
                assert not autoedit.review_action("fixture", {**request, "action": "approve"})["ok"]
                assert autoedit.review_action("fixture", {**request, "action": "pin", "time": 0.5})["ok"]
                assert autoedit.review_action("fixture", {**request, "action": "save", "id": 1, "text": "Remove the punch."})["ok"]
                assert autoedit.review_action("fixture", {**request, "action": "answer"})["ok"]
                for _ in range(100):
                    state = autoedit.preview_state("fixture")
                    if not state["reviewing"]:
                        break
                    time.sleep(0.05)
                assert state["pins"][0]["answer"]["kind"] == "apply"
                assert "Remove the punch." in seat.call_args.args[2]
                assert autoedit.review_action("fixture", {**request, "action": "make"})["ok"]
                for _ in range(200):
                    state = autoedit.preview_state("fixture")
                    if state["state"] != "edit_running":
                        break
                    time.sleep(0.05)
            assert state["state"] == "edit_done" and len(state["rounds"]) == 2, state
            assert state["kept_round"] == 0
            assert state["pins"][0]["result_round"] == 1
            request["round"] = 1
            assert autoedit.review_action("fixture", {**request, "action": "verdict", "id": 1, "verdict": "Fixed"})["ok"]
            assert autoedit.review_action("fixture", {**request, "action": "watched"})["ok"]
            assert autoedit.review_action("fixture", {**request, "action": "approve"})["ok"]
            state = autoedit.preview_state("fixture")
            assert state["rounds"][1]["approved"] and state["pins"][0]["verdict"] == "Fixed"
            assert not lgc.cut_release_ready(d, p, state["file"])
            assert "post the final cut" not in " ".join(step["text"] for step in lgc.next_steps(p, [], []))
            assert os.path.isfile(source["file"]) and state["file"] != source["file"]
            assert not state["timeline"]["segments"][0]["effects"]
            saved = autoedit._json(plan_path)
            assert "punch" not in saved["preview_edit"]["segments"][0] and saved["notes"]
            assert "punch" in saved["draft_edit"]["segments"][0]
            assert seat.call_count == 3
            team = os.path.join(projects, "mock-team")
            os.makedirs(team)
            autoedit._write_json(os.path.join(team, "setup.json"), {"ok": True})
            with open(os.path.join(d, "edit", "plan.md"), "a", encoding="utf-8") as f:
                f.write("\n## Sources read\n" + "\n".join(f"- {source}" for source in required) + "\n\nApproved by Grace: test fixture\n")
            seat.return_value = {"status": "ok", "reply": "The timing and continuity checks pass.",
                                 "proposals": [{"kind": "edit_gate", "args": {"pacing": "pass",
                                                "story_order": "pass", "continuity": "pass"}}]}
            with patch.object(room, "TEAM", team), patch.object(ui, "state", return_value={}), \
                 patch.object(edittools, "auto_check", return_value={"rows": [["PASS"]], "fails": 0, "warns": 0}):
                result = ui.render_compile("fixture", {"job": job["pid"], "round": 1, "edited": True})
                assert result["ok"], result
                for _ in range(200):
                    exports = [row for row in autoedit.review_states(d, p) if row["export"]]
                    if exports and (exports[0]["rounds"][0]["review"] or {}).get("status") == "done":
                        break
                    time.sleep(0.05)
                assert exports and exports[0]["rounds"][0]["gates"]["editor"] == "Pass"
                export = exports[0]
                assert not export["rounds"][0]["timeline"]["segments"][0]["effects"]
                assert not ui.lock_cut("fixture", {"file": export["file"]})["ok"]
                request = {"job": export["job"], "round": 0}
                assert autoedit.review_action("fixture", {**request, "action": "watched"})["ok"]
                assert autoedit.review_action("fixture", {**request, "action": "approve"})["ok"]
                assert lgc.cut_release_ready(d, p, export["file"])
                assert ui.lock_cut("fixture", {"file": export["file"]})["ok"]
                assert any("post the approved cut" in step["text"] for step in lgc.next_steps(p, [], []))
                assert seat.call_count == 4
                with open(export["file"], "ab") as replaced:
                    replaced.write(b"changed")
                assert not lgc.cut_release_ready(d, p, export["file"])
                assert not any("post the approved cut" in step["text"] for step in lgc.next_steps(p, [], []))

            legacy = os.path.join(d, "media", "renders", "fixture-main-compile-edit-v99.mp4")
            shutil.copyfile(os.path.join(clips, "a.mp4"), legacy)
            with patch.object(ui, "state", return_value={"renders": [legacy]}):
                assert ui.open_render_review("fixture", {"file": legacy})["ok"]
                assert ui.open_render_review("fixture", {"file": legacy})["ok"]
            legacy_jobs = [row for row in autoedit.review_states(d, p) if row["file"] == legacy]
            assert len(legacy_jobs) == 1
            request = {"job": legacy_jobs[0]["job"], "round": 0}
            assert autoedit.review_action("fixture", {**request, "action": "pin", "time": 0.5})["ok"]
            assert not autoedit.cut_snapshot(d, p, request["job"], request["round"])
        context = room.workspace_context("fixture", {"tab": "cut", "job": job["pid"], "round": 1, "playhead": 1})
        proposal = {"kind": "trim_cut", "args": {"start": 0.5, "end": 1, "job": "ignored"}}
        cards, _, _ = roomapply.cards_for("fixture", "editor", [proposal], set(), cut=context["cut"])
        assert cards[0]["target"]["job"] == job["pid"]
        record = room.append("fixture", "editor", "proposal", cards[0]["label"], meta=cards[0])
        with patch.object(autoedit.edit_plan, "render_md", side_effect=OSError("can’t update the written plan")):
            first_action = roomapply.apply("fixture", [record["id"]])
            assert first_action["ok"], first_action
            assert not roomapply.apply("fixture", [record["id"]])["ok"]
            for _ in range(200):
                card_state = roomapply.states("fixture")[record["id"]]
                if card_state["state"] != "started":
                    break
                time.sleep(0.05)
        assert card_state["state"] == "ready" and card_state["round"] == 2, card_state
        assert len(autoedit.preview_state("fixture")["rounds"]) == 3
        assert "The revision is ready" in autoedit.preview_state("fixture")["error"]
        assert not roomapply.cards_for("fixture", "producer", [proposal], set(), cut=context["cut"])[0]
        assert not roomapply.cards_for("fixture", "editor", [proposal], set())[0]
        original = room.workspace_context("fixture", {"tab": "cut", "job": job["pid"], "round": 0, "playhead": 0.5})
        effect = {"kind": "remove_cut_effect", "args": {"time": 0.5, "effect": "punch"}}
        effect_cards, _, _ = roomapply.cards_for("fixture", "editor", [effect], set(), cut=original["cut"])
        assert effect_cards[0]["target"]["time"] == 0.5
        assert not roomapply.cards_for("fixture", "editor", [effect], set(), cut=context["cut"])[0]
        updated = autoedit.preview_state("fixture")["rounds"][1]["file"]
        with open(updated, "ab") as file:
            file.write(b"changed")
        stale = room.append("fixture", "editor", "proposal", cards[0]["label"], meta=cards[0])
        assert not roomapply.apply("fixture", [stale["id"]], force=True)["ok"]
        # An approval makes the same versioned edit available to the plain Build button.
        import edit_model
        old = {"source": {"kind": "montage"}, "segments": [{"clip": "b.mp4"}]}
        edit_path = edit_model.edit_file(d)
        assert not os.path.exists(edit_path)
        assert ui.current_edit("fixture")[1] == "edit"
        assert not os.path.exists(edit_path)
        edit_model.write(edit_path, old)
        autoedit._write_json(os.path.join(edir, "song.json"), {"path": "theme.wav"})
        autoedit.set_direction("fixture", {"keep_clip_sound": True})
        with patch.object(autoedit.edit_plan, "render_md", return_value="Approved"):
            result = autoedit.approve("fixture", {"action": "approve"})
        assert result["ok"], result
        saved = edit_model.load(d)
        assert saved["source"]["kind"] == "plan" and saved["size"] == autoedit.frame_size(p)
        assert saved["keep_sound"] and saved["audio"] == "theme.wav"
        assert ui.current_edit("fixture") == (saved, "edit")
        assert edit_model.read(os.path.join(edir, ".edit.yaml.previous")) == old
    print("PASS preview scoring, frame strips, Editor feedback, explicit revision and version gates")


if __name__ == "__main__":
    main()
