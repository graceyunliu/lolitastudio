#!/usr/bin/env python3
import os
import tempfile
import unittest

import yaml

import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "bin"))
import capability_tasks as C


class CapabilityTasksTest(unittest.TestCase):
    def fixture(self):
        temp = tempfile.TemporaryDirectory()
        root = temp.name
        pipe = os.path.join(root, "pipeline")
        os.makedirs(os.path.join(pipe, "rules"))
        os.makedirs(os.path.join(pipe, "projects", "p1", "bibles"))
        os.makedirs(os.path.join(root, "kb", "craft"))
        def write(path, value, structured=False):
            with open(path, "w", encoding="utf-8") as fh:
                yaml.safe_dump(value, fh) if structured else fh.write(value)
        write(os.path.join(pipe, "rules", "capabilities.yaml"), {"capabilities": {"write": {"owner": "writer", "knowledge_pack_by_model": {"seedance": "base", "seedance_fight": "fight"}}}}, True)
        write(os.path.join(pipe, "rules", "knowledge-packs.yaml"), {"packs": {"base": {"required": ["kb/craft/base.md"], "project_inputs": ["project.yaml", "bibles/"]}, "fight": {"extends": "base", "required": ["kb/craft/fight.md"]}}}, True)
        write(os.path.join(pipe, "projects", "p1", "project.yaml"), {"project": {"id": "p1", "modules": ["fight"]}}, True)
        write(os.path.join(pipe, "projects", "p1", "bibles", "hero.md"), "hero")
        write(os.path.join(root, "kb", "craft", "base.md"), "base")
        write(os.path.join(root, "kb", "craft", "fight.md"), "fight")
        return temp, pipe

    def test_prepare_captures_pack_and_persists_event(self):
        temp, pipe = self.fixture()
        self.addCleanup(temp.cleanup)
        task = C.prepare("p1", "write", model="seedance25", pipe=pipe)
        self.assertEqual(task["knowledge_pack"]["name"], "fight")
        self.assertEqual(task["knowledge_pack"]["missing"], [])
        self.assertTrue(task["knowledge_pack"]["digest"])
        self.assertEqual(C.events("p1", pipe=pipe)[-1]["status"], "prepared")

    def test_missing_input_blocks_prepare(self):
        temp, pipe = self.fixture()
        self.addCleanup(temp.cleanup)
        os.remove(os.path.join(os.path.dirname(pipe), "kb", "craft", "fight.md"))
        with self.assertRaisesRegex(C.CapabilityTaskError, "missing knowledge-pack inputs"):
            C.prepare("p1", "write", model="seedance25", pipe=pipe)

    def test_task_lifecycle_and_artifact_are_durable(self):
        temp, pipe = self.fixture()
        self.addCleanup(temp.cleanup)
        task = C.prepare("p1", "write", model="seedance25", pipe=pipe)
        C.transition("p1", task["id"], "running", pipe=pipe)
        artifact = C.save_artifact("p1", task["id"], {"prompt": "one coherent prompt"}, pipe=pipe)
        self.assertTrue(artifact["sha256"])
        C.transition("p1", task["id"], "needs_approval", pipe=pipe)
        done = C.transition("p1", task["id"], "completed", pipe=pipe)
        self.assertEqual(done["status"], "completed")
        with self.assertRaisesRegex(C.CapabilityTaskError, "invalid task transition"):
            C.transition("p1", task["id"], "running", pipe=pipe)


if __name__ == "__main__":
    unittest.main()
