#!/usr/bin/env python3
"""Dec 16: task files are parsed once per version; every caller gets its own copy; a rewritten file is read again."""
import os, sys, tempfile, time, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import capability_tasks as C
import lgc


class TaskCache(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(prefix="taskcache-"), "task.yaml")
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write("id: t1\nscope: {group: G1}\nrows: [1, 2]\n")

    def test_hit_is_equal_and_not_shared(self):
        first = C._load(self.path)
        first["scope"]["group"] = "changed by a caller"
        first["rows"].append(3)
        second = C._load(self.path)
        self.assertEqual(second, {"id": "t1", "scope": {"group": "G1"}, "rows": [1, 2]})
        second["rows"].clear()
        self.assertEqual(C._load(self.path)["rows"], [1, 2])

    def test_rewritten_file_is_read_again(self):
        C._load(self.path)
        time.sleep(0.01)
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write("id: t1\nscope: {group: G2}\nstatus: completed\n")
        self.assertEqual(C._load(self.path)["scope"]["group"], "G2")

    def test_task_steps_reads_each_task_once(self):
        d = tempfile.mkdtemp(prefix="tasksteps-")
        os.makedirs(os.path.join(d, "tasks", "t1"))
        with open(os.path.join(d, "tasks", "t1", "task.yaml"), "w", encoding="utf-8") as fh:
            fh.write("id: t1\nscope: {group: G1}\n")
        cap = next(iter(lgc.PLURAL))
        with open(os.path.join(d, "tasks.jsonl"), "w", encoding="utf-8") as fh:
            for status in ("prepared", "running", "needs_approval"):
                fh.write('{"capability": "%s", "task": "t1", "status": "%s"}\n' % (cap, status))
        calls, real = [], lgc.yload
        lgc.yload = lambda path: calls.append(path) or real(path)
        try:
            steps = lgc.task_steps(d)
        finally:
            lgc.yload = real
        self.assertEqual(len(calls), 1)
        self.assertTrue(steps)


    def test_character_bible_is_parsed_once_and_copies_are_fresh(self):
        import character_bibles
        d = tempfile.mkdtemp(prefix="bibles-")
        os.makedirs(os.path.join(d, "bibles"))
        path = os.path.join(d, "bibles", "characters.yaml")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("characters:\n  a: {line: one}\n")
        parses, real = [], character_bibles.yaml.safe_load
        character_bibles.yaml.safe_load = lambda text: parses.append(1) or real(text)
        try:
            first = character_bibles.load(d)
            first["characters"]["a"]["line"] = "changed by a caller"
            self.assertEqual(character_bibles.load(d)["characters"]["a"]["line"], "one")
            self.assertEqual(len(parses), 1)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("characters:\n  a: {line: a longer second line}\n")
            self.assertEqual(character_bibles.load(d)["characters"]["a"]["line"], "a longer second line")
            self.assertEqual(len(parses), 2)
        finally:
            character_bibles.yaml.safe_load = real
        self.assertEqual(character_bibles.load(tempfile.mkdtemp(prefix="nobible-")), {})

if __name__ == "__main__":
    unittest.main()
