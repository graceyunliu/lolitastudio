#!/usr/bin/env python3
"""Usage budget plan, slice 2 (2026-12-07): each group task reads its own small files, and nothing it needs is hidden.
Free: a synthetic project in a temp folder, no Claude call. Covers the sizes, the look table across groups (the low bun
case: G05 and G10 high bun, G08 low bun), the neighbour groups, the gate still failing on a change anywhere, and a
skipped read still failing closed.

    python3 tests/test_task_pack.py        (from the pipeline folder)
"""
import os, sys, tempfile, unittest, warnings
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
                "summary": "The action reads.", "recommendation": "keep", "revision_brief": "",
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

    def test_other_capabilities_are_untouched(self):
        t = C.prepare("p1", "write_group_prompt", scope={"project": "p1"}, inputs={}, model="seedance25", pipe=self.pipe)
        self.assertNotIn("read_sources", t["knowledge_pack"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
