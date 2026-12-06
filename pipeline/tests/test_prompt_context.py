#!/usr/bin/env python3
import os
import sys
import tempfile
import unittest

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "bin"))
import prompt_context as P


class PromptContextTest(unittest.TestCase):
    def test_role_decisions_are_resolved_without_prompt_fragments(self):
        with tempfile.TemporaryDirectory() as d:
            def write(name, value):
                path = os.path.join(d, name)
                with open(path, "w", encoding="utf-8") as fh:
                    yaml.safe_dump(value, fh, allow_unicode=True)
            write("project.yaml", {"project": {"video_model": "seedance25", "intent": "betrayal reveal", "viewer_feeling": "shock"}})
            write("shots.yaml", {"shots": [{"id": "S1", "beat": "friend turns", "camera": "push", "blocking": {"hero": "left"}, "lyric": "Why?"}]})
            write("prompts.yaml", {"video_suffix": "moonlit canyon"})
            got = P.group_context(d, {"id": "G1", "shots": ["S1"], "model": "seedance25"})
            self.assertEqual(got["missing"], [])
            self.assertEqual(got["decisions"]["creative_director"]["story_purpose"], "betrayal reveal")
            self.assertTrue(got["decisions"]["copywriter"]["required"])


if __name__ == "__main__":
    unittest.main()
