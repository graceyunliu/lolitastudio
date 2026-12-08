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
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import capability_tasks as C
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
