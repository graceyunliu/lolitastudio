#!/usr/bin/env python3
"""Usage budget plan, slice 2 (2026-12-07): each group task reads its own small files, and nothing it needs is hidden.
Free: a synthetic project in a temp folder, no Claude call. Covers the sizes, the look table across groups (the low bun
case: G05 and G10 high bun, G08 low bun), the neighbour groups, the gate still failing on a change anywhere, and a
skipped read still failing closed.

    python3 tests/test_task_pack.py        (from the pipeline folder)
"""
import json, os, sys, tempfile, unittest, warnings
warnings.simplefilter("ignore", ResourceWarning)
import yaml
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import capability_tasks as C
import capability_runner as runner
import knowledge_gate as KG
import task_pack as TP

BULK = "packs and fingerprints " * 400


def put(path, value, structured=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(value, fh, allow_unicode=True, sort_keys=False) if structured else fh.write(value)


def fixture():
    temp = tempfile.TemporaryDirectory()
    root = temp.name
    pipe = os.path.join(root, "pipeline")
    d = os.path.join(pipe, "projects", "p1")
    put(os.path.join(pipe, "rules", "capabilities.yaml"), {"capabilities": {"write_group_prompt": {"owner": "w", "knowledge_pack_by_model": {"seedance25": "group_prompt"}}}}, True)
    put(os.path.join(pipe, "rules", "knowledge-packs.yaml"), {"packs": {"group_prompt": {
        "required": ["kb/craft/base.md"], "project_inputs": ["groups.yaml", "shots.yaml", "scenes.yaml", "takes.csv", "media/clips/"]}}}, True)
    put(os.path.join(root, "kb", "craft", "base.md"), "base")
    put(os.path.join(d, "project.yaml"), {"project": {"id": "p1", "modules": []}}, True)
    groups = [{"id": f"G{n:02d}", "title": f"beat {n}", "shots": [f"S{n:02d}"], "direction_provenance": {"x": BULK}, "prompt_provenance": {"y": BULK}} for n in range(1, 13)]
    put(os.path.join(d, "groups.yaml"), {"groups": groups}, True)
    hair = {5: "罗真的发髻在头顶，高位丸子头。", 8: "罗真的发髻在头顶，高位丸子头。", 10: "罗真的发髻在头顶，高位丸子头。"}
    shots = [{"id": f"S{n:02d}", "scene": 2 if n >= 5 else 1, "blocking": {"罗真": "站着"}, "start_frame": hair.get(n, "走进房间。"),
              "end_frame": f"end {n}", "subject_action": f"action {n}"} for n in range(1, 13)]
    put(os.path.join(d, "shots.yaml"), {"shots": shots}, True)
    put(os.path.join(d, "scenes.yaml"), {"scenes": [{"scene": 1, "place": "hall"}, {"scene": 2, "place": "kitchen"}]}, True)
    put(os.path.join(d, "takes.csv"), "shot,file\n" + "".join(f"G{n:02d},G{n:02d}_v1.mp4\n" for n in range(1, 13)))
    put(os.path.join(d, "bibles", "characters.yaml"), {"characters": {"罗真": {"age_28_scenes2_3": {"hair": "高位丸子头", "wardrobe": "白衬衫", "never": ["低位丸子头"]}}}}, True)
    for n in range(1, 13):
        put(os.path.join(d, "media", "clips", f"G{n:02d}_v1.mp4"), "x" * 5000)
    return temp, pipe, d


def prep(pipe, group="G08"):
    return C.prepare("p1", "write_group_prompt", scope={"group": group}, inputs={}, model="seedance25", pipe=pipe)


def size(root, paths):
    return sum(os.path.getsize(os.path.join(root, p)) for p in paths)


class ScopedPack(unittest.TestCase):
    def setUp(self):
        self.temp, self.pipe, self.d = fixture()
        self.root = os.path.dirname(self.pipe)
        self.addCleanup(self.temp.cleanup)

    def test_conditional_files_follow_confirmed_setting_and_task_model(self):
        cfg = Path(self.pipe) / "rules" / "knowledge-packs.yaml"
        doc = yaml.safe_load(cfg.read_text())
        has = doc["packs"]["group_prompt"]
        has["when"] = [
            {"trigger": {"setting": "period"}, "files": ["kb/craft/period.md"]},
            {"trigger": {"video_model": "seedance"}, "files": ["kb/craft/guide.md"]},
        ]
        put(str(cfg), doc, True)
        for name in ("period", "guide"):
            put(os.path.join(self.root, "kb", "craft", name + ".md"), name)
        for setting, model, expected in (
            ("modern", "seedance25", {"guide.md"}),
            ("period", "eigen_h3", {"period.md"}),
            (None, "wan3", set()),
        ):
            project = {"modules": ["historical"] if setting else [], "video_model": "kling4"}
            if setting:
                project["setting"] = setting
            put(os.path.join(self.d, "project.yaml"), {"project": project}, True)
            kp = C.resolve_pack("group_prompt", self.d, self.pipe, model=model)
            found = {Path(row["source"]).name for row in kp["sources"]} & {"guide.md", "period.md"}
            self.assertEqual(found, expected)

    def test_video_review_requires_own_sheets_and_references_but_not_sibling_take(self):
        rules = Path(__file__).resolve().parents[1] / "rules"
        for name in ("knowledge-packs.yaml", "capabilities.yaml"):
            put(os.path.join(self.pipe, "rules", name), (rules / name).read_text())
        for card in ("script_supervisor", "cinematographer"):
            put(os.path.join(self.pipe, "team", "cards", card + ".md"), card)
        put(os.path.join(os.path.dirname(self.pipe), "kb", "craft", "quality-gates.md"), "quality gates")   # the real video_review pack lists it
        d = Path(self.d)
        clip_dir = d / "media" / "clips"
        sibling = clip_dir / "G08_v2_last.png"
        put(str(sibling), "unrelated")
        put(str(d / "takes.csv"), "shot,file,tool\nG08,G08_v1.mp4,dreamina-web\n")
        room = d / "masters" / "room.png"
        prop = d / "masters" / "prop.png"
        for file in (room, prop):
            put(str(file), "reference")
        project = {"project": {}, "masters": [
            {"id": "prop", "kind": "prop", "file": "masters/prop.png", "approved": True},
        ]}
        put(str(d / "project.yaml"), project, True)
        current_shots = TP._shots(str(d))
        next(s for s in current_shots if s["id"] == "S08").update(room="gallery", refs=["prop"])
        put(str(d / "shots.yaml"), {"shots": current_shots}, True)
        put(str(d / "scenes.yaml"), {"scenes": [{"id": 2, "floor_plan": {"rooms": [
            {"id": "gallery", "master": {"file": "masters/room.png", "approved": True}},
        ]}}]}, True)
        current = set()

        def sheets(clip, task_dir, **kwargs):
            sheet = Path(task_dir) / "frames-01.jpg"
            sheet.touch()
            return [{"file": str(sheet), "start": 0, "end": 2}], 2

        def call(seat, kind, prompt, system, directory, **kwargs):
            paths = [line[2:].split(" (", 1)[0] for line in prompt.splitlines() if line.startswith("- /")]
            self.assertNotIn(str(sibling), paths)
            expected = [p for p in paths if p.endswith("frames-01.jpg") or p in (str(room), str(prop))]
            self.assertEqual(len(expected), 3)
            reads = [{"tool": "Read", "path": p, "ok": True} for p in paths if Path(p).name not in current]
            return {"status": "ok", "meta": {"tool_evidence": reads}, "artifact": {
                "summary": "The action reads.", "recommendation": "keep", "cause": "none", "sound_review": "no sound in this take", "revision_brief": "",
                "evidence": [{"time": 0.5, "observation": "The room layout is stable."}],
            }}

        with patch.object(runner, "_seat", return_value={"id":"script_supervisor", "card":"cards/script_supervisor.md"}), \
             patch("cold_read.frame_sheets", side_effect=sheets), patch.object(runner.room, "call_seat", side_effect=call):
            for missing in ("frames-01.jpg", "room.png", "prop.png", None):
                current.clear()
                if missing:
                    current.add(missing)
                task = runner.run_video_review("p1", "G08", "G08_v1.mp4", self.pipe)
                self.assertEqual(task["status"], "failed" if missing else "needs_approval", task.get("detail"))
                if missing:
                    self.assertIn(missing, task["detail"])

    def test_the_task_reads_far_less_and_keeps_what_it_needs(self):
        kp = prep(self.pipe)["knowledge_pack"]
        full = size(self.root, [r["path"] for r in kp["sources"]])
        small = size(self.root, kp["read_sources"])
        self.assertLess(small, full / 4, (small, full))
        text = "\n".join(open(os.path.join(self.root, p), encoding="utf-8", errors="replace").read() for p in kp["read_sources"])
        self.assertNotIn("packs and fingerprints", text)
        self.assertIn("G08_v1.mp4", "\n".join(kp["read_sources"]))
        self.assertNotIn("G09_v1.mp4", "\n".join(kp["read_sources"]))
        shots = yaml.safe_load(open(os.path.join(self.root, next(p for p in kp["read_sources"] if p.endswith("inputs/shots.yaml")))))
        self.assertEqual([s["id"] for s in shots["shots"]], ["S08"])
        self.assertEqual([s["source"] for s in kp["sources"]].count("groups.yaml"), 1)   # the gate still sees the whole real files

    def test_look_table_shows_every_group_so_continuity_is_checkable(self):
        kp = prep(self.pipe)["knowledge_pack"]
        looks = yaml.safe_load(open(os.path.join(self.root, next(p for p in kp["read_sources"] if p.endswith("looks.yaml")))))
        scene2 = looks["罗真"]["scenes"]["2"]
        self.assertIn("高位丸子头", scene2["bible_look"])
        self.assertEqual(scene2["ruled_out"], ["低位丸子头"])
        self.assertTrue({"S05", "S08", "S10"} <= set(scene2["shots"]))   # other groups' shots are in the table
        nb = yaml.safe_load(open(os.path.join(self.root, next(p for p in kp["read_sources"] if p.endswith("neighbors.yaml")))))
        self.assertEqual(nb["previous_group_ends_with"]["group"], "G07")
        self.assertEqual(nb["next_group_starts_with"]["group"], "G09")

    def test_gate_still_fails_on_a_change_anywhere(self):
        kp = prep(self.pipe)["knowledge_pack"]
        put(os.path.join(self.root, "kb", "craft", "base.md"), "base changed")
        cur = C.resolve_pack("group_prompt", self.d, pipe=self.pipe)
        self.assertTrue(KG._changed_sources(kp, cur, self.d))

    def test_another_groups_hair_change_makes_this_task_out_of_date(self):
        kp = prep(self.pipe)["knowledge_pack"]
        cur = C.resolve_pack("group_prompt", self.d, pipe=self.pipe)
        self.assertEqual(KG._changed_sources(kp, cur, self.d), [])
        data = yaml.safe_load(open(os.path.join(self.d, "shots.yaml"), encoding="utf-8"))
        next(s for s in data["shots"] if s["id"] == "S05")["start_frame"] = "罗真的发髻在后脑，低位丸子头。"
        put(os.path.join(self.d, "shots.yaml"), data, True)
        cur = C.resolve_pack("group_prompt", self.d, pipe=self.pipe)
        self.assertTrue(any("looks" in x for x in KG._changed_sources(kp, cur, self.d)))

    def test_an_unrelated_group_changing_does_not_block_this_one(self):
        kp = prep(self.pipe)["knowledge_pack"]
        data = yaml.safe_load(open(os.path.join(self.d, "shots.yaml"), encoding="utf-8"))
        next(s for s in data["shots"] if s["id"] == "S03")["end_frame"] = "something else entirely"
        put(os.path.join(self.d, "shots.yaml"), data, True)
        cur = C.resolve_pack("group_prompt", self.d, pipe=self.pipe)
        self.assertEqual(KG._changed_sources(kp, cur, self.d), [])

    def test_a_skipped_read_fails_closed(self):
        task = prep(self.pipe)
        reads = [{"tool": "Read", "path": os.path.join(self.root, p), "ok": True} for p in task["knowledge_pack"]["read_sources"]]
        with self.assertRaisesRegex(C.CapabilityTaskError, "skipped required knowledge"):
            C.execution_receipt("p1", task["id"], reads[:-1], pipe=self.pipe)   # the look table not opened
        self.assertTrue(C.execution_receipt("p1", task["id"], reads, pipe=self.pipe)["ok"])

    def test_libraries_select_only_this_groups_matches_and_record_extra_reads(self):
        from pack_libraries import DECK, FIGHT_LIBRARY, FIGHT_RULES, TRY, CONCEPTS

        cfg = Path(self.pipe) / "rules" / "knowledge-packs.yaml"
        doc = yaml.safe_load(cfg.read_text())
        doc["packs"]["group_prompt"]["by_need"] = [DECK, FIGHT_LIBRARY, TRY, CONCEPTS]
        put(str(cfg), doc, True)
        put(os.path.join(self.root, DECK), {"cards": [
            {"id": "dolly_in", "en": "Dolly in", "use": "Approach", "prompts": ["full card"]},
            {"id": "static", "en": "Static", "use": "Hold", "prompts": ["on demand"]},
        ]}, True)
        put(os.path.join(self.root, FIGHT_RULES), {2: ["crowd fight"], 9: ["time freeze"]}, True)
        put(os.path.join(self.root, FIGHT_LIBRARY), "## 2. Crowd\n\nCrowd example.\n\n## 9. Freeze\n\nFreeze example.")
        put(os.path.join(self.root, TRY), "| 7 | Dolly in | Reveal | free | close-up | source |\n## Done\n")
        put(os.path.join(self.root, CONCEPTS, "promise-broken.md"), "---\nid: promise-broken\n---\n# Promise")
        path = Path(self.d) / "shots.yaml"
        shots = yaml.safe_load(path.read_text())
        shots["shots"][7]["camera"] = "dolly in"
        shots["shots"][7]["subject_action"] = "crowd fight with a promise-broken story"
        shots["shots"][8]["subject_action"] = "time freeze"
        put(str(path), shots, True)

        task = prep(self.pipe)
        kp = task["knowledge_pack"]
        reads = kp["read_sources"]
        selection = kp["library_selection"]
        self.assertEqual([row["id"] for row in selection["moves"]], ["dolly_in"])
        self.assertEqual([row["section"] for row in selection["fight_sections"]], [2])
        self.assertEqual([row["row"] for row in selection["to_try_rows"]], [7])
        self.assertEqual(selection["concepts"][0]["path"], CONCEPTS + "promise-broken.md")
        self.assertFalse({DECK, FIGHT_LIBRARY, FIGHT_RULES, TRY} & set(reads))
        self.assertTrue(any(path.endswith("/moves-index.md") for path in reads))
        self.assertTrue(any(path.endswith("/move-cards/dolly_in.yaml") for path in reads))
        catalog = json.loads((Path(self.root) / selection["move_catalog"]["path"]).read_text())
        extra = catalog["static"]["path"]
        self.assertNotIn(extra, reads)
        evidence = [{"tool": "Read", "path": os.path.join(self.root, path), "ok": True}
                    for path in [*reads, extra]]
        receipt = C.execution_receipt("p1", task["id"], evidence, pipe=self.pipe)
        self.assertEqual(receipt["opened_move_cards"][0]["id"], "static")
        saved = C.load_task("p1", task["id"], pipe=self.pipe)
        self.assertEqual(saved["knowledge_pack"]["library_selection"]["opened_on_demand"][0]["id"], "static")
        other = prep(self.pipe, group="G01")["knowledge_pack"]["library_selection"]
        self.assertFalse(other["fight_sections"])
        self.assertFalse(other["moves"])

    def test_emotion_vocabulary_loads_only_named_entries(self):
        """AGE-448 done-when: beats naming 遗恨 and 爱恨交织 load those two entries, not the rest, and the record says so."""
        from pack_libraries import EMOTIONS

        cfg = Path(self.pipe) / "rules" / "knowledge-packs.yaml"
        doc = yaml.safe_load(cfg.read_text())
        doc["packs"]["group_prompt"]["by_need"] = [EMOTIONS]
        put(str(cfg), doc, True)
        put(os.path.join(self.root, EMOTIONS), "# 情感词库\n\nintro\n\n"
            "## 恨, meaning one: 怨恨 / 仇恨\n- **Trigger:** a grudge (恨, 怨, 仇).\n- body one\n\n"
            "## 恨, meaning two: 遗恨\n- **Trigger:** regret (遗憾, 遗恨).\n- body two\n\n"
            "## 爱恨交织 · 因爱生恨\n- **Trigger:** harms someone they love.\n- body three\n\n"
            "## 雪\n- **Trigger:** snow in the set.\n- body four\n\n"
            "## 叠词\n- **Trigger:** writing any Chinese title or caption.\n- body five\n")
        path = Path(self.d) / "shots.yaml"
        shots = yaml.safe_load(path.read_text())
        shots["shots"][7]["emotion"] = "遗恨"
        shots["shots"][7]["subject_action"] = "她伤了所爱之人，爱恨交织"
        put(str(path), shots, True)

        kp = prep(self.pipe)["knowledge_pack"]
        chosen = [row["entry"] for row in kp["library_selection"]["emotions"]]
        self.assertEqual(chosen, ["恨, meaning two: 遗恨", "爱恨交织 · 因爱生恨"])
        self.assertNotIn(EMOTIONS, kp["read_sources"])
        self.assertTrue(any(p.endswith("/emotions-index.md") for p in kp["read_sources"]))
        self.assertEqual(sum(p.split("/")[-2] == "emotions" for p in kp["read_sources"]), 2)
        snow = yaml.safe_load(path.read_text())
        snow["shots"][0]["set"] = "雪夜庭院"
        put(str(path), snow, True)
        self.assertEqual([r["entry"] for r in prep(self.pipe, group="G01")["knowledge_pack"]["library_selection"]["emotions"]], ["雪"])

    def test_other_capabilities_are_untouched(self):
        t = C.prepare("p1", "write_group_prompt", scope={"project": "p1"}, inputs={}, model="seedance25", pipe=self.pipe)
        self.assertNotIn("read_sources", t["knowledge_pack"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
