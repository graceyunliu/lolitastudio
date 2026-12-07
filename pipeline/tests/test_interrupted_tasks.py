"""Tasks cut off by a Studio restart are marked failed at start, not left "working" (Dec 6, visual bibles on 罗真与杨也)."""
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import yaml
import capability_tasks as tasks


def make(pipe, pid, tid, status):
    d = os.path.join(pipe, "projects", pid)
    os.makedirs(os.path.join(d, "tasks", tid), exist_ok=True)
    open(os.path.join(d, "project.yaml"), "w").write("project: {id: %s}\n" % pid)
    yaml.safe_dump({"id": tid, "capability": "build_bibles", "status": status}, open(os.path.join(d, "tasks", tid, "task.yaml"), "w"))
    with open(os.path.join(d, "tasks.jsonl"), "a") as f:
        f.write(json.dumps({"task": tid, "capability": "build_bibles", "status": status}) + "\n")


class Interrupted(unittest.TestCase):
    def test_running_and_prepared_close_others_stay(self):
        with tempfile.TemporaryDirectory() as pipe:
            make(pipe, "a", "t1", "running")
            make(pipe, "a", "t2", "needs_approval")
            make(pipe, "b", "t3", "prepared")
            os.makedirs(os.path.join(pipe, "projects", "no-yaml"))
            closed = tasks.close_interrupted(pipe)
            self.assertEqual(sorted(closed), [("a", "t1"), ("b", "t3")])
            self.assertEqual(tasks.load_task("a", "t1", pipe)["status"], "failed")
            self.assertIn("interrupted", tasks.load_task("a", "t1", pipe)["detail"])
            self.assertEqual(tasks.load_task("a", "t2", pipe)["status"], "needs_approval")
            self.assertEqual(tasks.close_interrupted(pipe), [])   # idempotent


if __name__ == "__main__":
    unittest.main()
