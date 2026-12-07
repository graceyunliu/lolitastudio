#!/usr/bin/env python3
import os
import sys
import tempfile
import unittest

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "bin"))
import capability_tasks as tasks
import reference_study


class ReferenceStudyTest(unittest.TestCase):
    def fixture(self):
        temp = tempfile.TemporaryDirectory()
        root = temp.name
        pipe = os.path.join(root, "pipeline")
        project = os.path.join(pipe, "projects", "p1")
        os.makedirs(os.path.join(pipe, "rules"))
        os.makedirs(project)
        os.makedirs(os.path.join(root, "kb", "story", "concepts"))
        with open(os.path.join(root, "kb", "story", "concepts", "README.md"), "w", encoding="utf-8") as fh:
            fh.write("# Story concepts\n")
        with open(os.path.join(pipe, "rules", "capabilities.yaml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"capabilities": {"study_craft_reference": {
                "owner": "creative_director", "knowledge_pack": "craft_reference_study"
            }}}, fh)
        with open(os.path.join(pipe, "rules", "knowledge-packs.yaml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"packs": {"craft_reference_study": {
                "required": ["kb/story/concepts/"], "project_inputs": ["project.yaml"]
            }}}, fh)
        with open(os.path.join(project, "project.yaml"), "w", encoding="utf-8") as fh:
            yaml.safe_dump({"project": {"id": "p1"}}, fh)
        return temp, pipe

    def staged(self, pipe, artifact):
        task = tasks.prepare("p1", "study_craft_reference", pipe=pipe)
        tasks.transition("p1", task["id"], "running", pipe=pipe)
        tasks.save_artifact("p1", task["id"], artifact, pipe=pipe)
        return tasks.transition("p1", task["id"], "needs_approval", pipe=pipe)

    def test_new_concept_enters_kb_only_after_approval(self):
        temp, pipe = self.fixture()
        self.addCleanup(temp.cleanup)
        artifact = {
            "action": "new_concept", "concept_id": "borrowed-time-reunion",
            "concept_title": "Borrowed-time reunion", "origin": ["reference-study"],
            "means": "A reunion whose deadline makes every ordinary action carry loss.",
            "story_uses": ["Turn domestic routine into a countdown."],
            "how_to_shoot": ["Keep the deadline legible through recurring visual markers."],
            "seen_in": "Uploaded reference, sampled frame sheets.",
        }
        task = self.staged(pipe, artifact)
        card = os.path.join(temp.name, "kb", "story", "concepts", "borrowed-time-reunion.md")
        self.assertFalse(os.path.exists(card))

        result = reference_study.approve("p1", task["id"], pipe=pipe)

        self.assertEqual(result["status"], "completed")
        self.assertTrue(os.path.isfile(card))
        with open(card, encoding="utf-8") as fh:
            text = fh.read()
        for section in ("**Means:**", "**Story uses**", "**How to shoot**", "**Seen in**"):
            self.assertIn(section, text)
        receipt = os.path.join(pipe, "projects", "p1", "learning", "reference-studies", task["id"] + ".yaml")
        self.assertTrue(os.path.isfile(receipt))

    def test_duplicate_stays_in_project_learning(self):
        temp, pipe = self.fixture()
        self.addCleanup(temp.cleanup)
        task = self.staged(pipe, {
            "action": "existing_concept", "duplicate_of": "dramatic-irony",
            "summary": "This is already covered.",
        })

        result = reference_study.approve("p1", task["id"], pipe=pipe)

        self.assertEqual(result["status"], "completed")
        concept_dir = os.path.join(temp.name, "kb", "story", "concepts")
        self.assertEqual(os.listdir(concept_dir), ["README.md"])
        receipt = os.path.join(pipe, "projects", "p1", "learning", "reference-studies", task["id"] + ".yaml")
        self.assertTrue(os.path.isfile(receipt))

    def test_upload_rejects_non_video(self):
        temp, pipe = self.fixture()
        self.addCleanup(temp.cleanup)
        with self.assertRaisesRegex(tasks.CapabilityTaskError, "MP4, MOV or M4V"):
            reference_study.save_upload("p1", "notes.txt", b"not a video", pipe=pipe)

    def test_studio_and_registry_expose_reference_study(self):
        pipeline = os.path.dirname(os.path.dirname(__file__))
        with open(os.path.join(pipeline, "rules", "capabilities.yaml"), encoding="utf-8") as fh:
            capabilities = yaml.safe_load(fh)["capabilities"]
        self.assertEqual(capabilities["study_craft_reference"]["status"], "implemented")
        with open(os.path.join(pipeline, "bin", "ui.html"), encoding="utf-8") as fh:
            ui = fh.read()
        self.assertIn("Teach Studio from a reference video", ui)
        self.assertIn('/api/reference-study?name=', ui)
        self.assertIn('cap==="study_craft_reference"', ui)


if __name__ == "__main__":
    unittest.main()
