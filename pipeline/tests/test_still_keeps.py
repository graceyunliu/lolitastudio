#!/usr/bin/env python3
"""AGE-459: keep a still. The prompt travels with the still, the reason is picks, and a pattern picked twice is only proposed."""
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import still_keeps as K

PROMPT = ("One image, 9:16. An unretouched film photograph, shot on a 50mm lens at night, matte, visible film grain. "
          "FACES MUST LOOK LIKE REAL PEOPLE: visible skin pores, faint freckles; no airbrushing. His face side-lit by orange firelight.")
EDIT = "Same exact scene and layout as the last wide plate, same camera position. Change only two things: the ice becomes flat, dull and matte."


class KeptStillsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = os.path.join(self.tmp.name, "film")
        os.makedirs(os.path.join(self.d, "media", "stills"))
        os.makedirs(os.path.join(self.d, "source"))
        self.kb = os.path.join(self.tmp.name, "templates.md")
        with open(self.kb, "w", encoding="utf-8") as fh:
            fh.write("# Templates\n\n## Stills Grace kept (prompt log)\n\n- an older line\n\n## Posters\n\n- poster line\n")
        self._old, K.TEMPLATES = K.TEMPLATES, self.kb

    def tearDown(self):
        K.TEMPLATES = self._old
        self.tmp.cleanup()

    def still(self, name, prompt=None, refs=()):
        path = os.path.join(self.d, "media", "stills", name)
        open(path, "wb").write(b"png")
        if prompt is not None:
            json.dump({"prompt": prompt, "references": [{"path": r, "role": "x"} for r in refs], "request_source": "ChatGPT stills job"},
                      open(os.path.splitext(path)[0] + ".json", "w", encoding="utf-8"))
        return path

    def test_options_come_from_the_prompts_own_parts(self):
        ids = [o["id"] for o in K.options(PROMPT)]
        self.assertEqual(ids, ["photo_frame", "real_skin", "light_per_face", "matte_materials"])
        self.assertIn("50mm", K.options(PROMPT)[0]["from"])
        self.assertEqual(len(K.options("")), len(K.PATTERNS))          # nothing to read: every pattern is offered
        self.assertEqual(len(K.options("a plain line with none of it")), 3)

    def test_a_studio_still_is_kept_with_its_prompt_and_no_paste(self):
        path = self.still("S01_start_gpt1.png", PROMPT)
        seen = K.look(self.d, path)
        self.assertTrue(seen["ok"] and seen["has_prompt"] and not seen["kept"])
        out = K.keep(self.d, path, ["photo_frame", "real_skin", "not_a_pattern"], note="the  faces")
        self.assertTrue(out["ok"] and out["prompt_saved"])
        md = open(os.path.join(self.d, "source", "kept-stills.md"), encoding="utf-8").read()
        self.assertIn("> " + PROMPT, md)
        self.assertIn("Written as a photograph", md)
        self.assertIn("Her note: the faces", md)
        self.assertNotIn("not_a_pattern", md)
        self.assertEqual(K.kept_files(self.d), ["media/stills/S01_start_gpt1.png"])
        self.assertTrue(K.look(self.d, path)["kept"])
        signals = open(os.path.join(self.d, "learning", "signals.jsonl"), encoding="utf-8").read()
        self.assertIn("kept_still", signals)

    def test_keeping_again_replaces_the_entry_and_leaves_hand_written_ones(self):
        with open(os.path.join(self.d, "source", "kept-stills.md"), "w", encoding="utf-8") as fh:
            fh.write("# Kept stills\n\n## 2026-12-10 · by hand\n- File: `x.png`\n")
        path = self.still("S01_start_gpt1.png", PROMPT)
        other = self.still("S02_start_gpt1.png", "second prompt, matte")
        K.keep(self.d, path, ["photo_frame"])
        K.keep(self.d, other, [])
        K.keep(self.d, path, ["real_skin"])
        md = open(os.path.join(self.d, "source", "kept-stills.md"), encoding="utf-8").read()
        self.assertEqual(md.count("studio:kept media/stills/S01_start_gpt1.png"), 1)
        self.assertIn("by hand", md)
        self.assertIn("second prompt", md)
        self.assertIn("Real skin", md)
        self.assertNotIn("What Grace picked: Written as a photograph", md)
        self.assertTrue(K.unkeep(self.d, path)["ok"])
        md = open(os.path.join(self.d, "source", "kept-stills.md"), encoding="utf-8").read()
        self.assertNotIn("S01_start_gpt1", md)
        self.assertIn("by hand", md)
        self.assertIn("second prompt", md)

    def test_a_hand_saved_still_asks_for_one_paste(self):
        path = self.still("loose.png")
        self.assertFalse(K.look(self.d, path)["has_prompt"])
        self.assertFalse(K.keep(self.d, path, [])["prompt_saved"])
        self.assertTrue(K.keep(self.d, path, ["matte_materials"], pasted_prompt=EDIT)["prompt_saved"])
        self.assertTrue(K.look(self.d, path)["has_prompt"])            # asked once: the paste is remembered
        doc = K._doc(self.d)
        self.assertEqual(doc["kept"][0]["prompt_source"], "pasted by Grace")

    def test_an_edit_links_its_parent_still(self):
        parent = self.still("wide_gpt1.png", PROMPT)
        child = self.still("wide_gpt2.png", EDIT, refs=[parent])
        K.keep(self.d, child, ["locked_edit"])
        self.assertEqual(K._doc(self.d)["kept"][0]["parent"], "media/stills/wide_gpt1.png")
        self.assertIn("An edit of: `media/stills/wide_gpt1.png`", open(os.path.join(self.d, "source", "kept-stills.md"), encoding="utf-8").read())

    def test_a_pattern_picked_twice_is_proposed_and_filed_only_on_approval(self):
        a, b = self.still("a_gpt1.png", PROMPT), self.still("b_gpt1.png", EDIT)
        self.assertEqual(K.keep(self.d, a, ["matte_materials"])["new_proposals"], [])
        fresh = K.keep(self.d, b, ["matte_materials"])["new_proposals"]
        self.assertEqual(len(fresh), 1)
        self.assertIn("picked on 2 stills", fresh[0]["text"])
        self.assertEqual(K.keep(self.d, b, ["matte_materials"])["new_proposals"], [])     # never proposed twice
        before = open(self.kb, encoding="utf-8").read()
        self.assertTrue(K.decide(self.d, fresh[0]["id"], True, who="grace")["ok"])
        after = open(self.kb, encoding="utf-8").read()
        self.assertIn("**Matte, worn materials:**", after)
        self.assertLess(after.index("Matte, worn materials"), after.index("## Posters"))  # inside its own section
        self.assertIn("- poster line", after)
        self.assertEqual(len(after.splitlines()), len(before.splitlines()) + 1)
        self.assertFalse(K.decide(self.d, fresh[0]["id"], True)["ok"])

    def test_a_rejected_proposal_changes_nothing_in_the_kb(self):
        a, b = self.still("a_gpt1.png", PROMPT), self.still("b_gpt1.png", PROMPT)
        fresh = K.keep(self.d, a, ["photo_frame"]) and K.keep(self.d, b, ["photo_frame"])["new_proposals"]
        before = open(self.kb, encoding="utf-8").read()
        K.decide(self.d, fresh[0]["id"], False)
        self.assertEqual(open(self.kb, encoding="utf-8").read(), before)

    def test_files_outside_the_project_are_refused(self):
        outside = os.path.join(self.tmp.name, "other.png")
        open(outside, "wb").write(b"x")
        self.assertFalse(K.keep(self.d, outside, [])["ok"])
        self.assertFalse(K.look(self.d, os.path.join(self.d, "source", "kept-stills.md"))["ok"])

    def test_the_next_card_starts_from_the_closest_kept_prompt(self):
        K.keep(self.d, self.still("a_gpt1.png", PROMPT), [])
        K.keep(self.d, self.still("b_gpt1.png", EDIT), [])
        near = K.closest(self.d, "wide plate of the frozen lake, same camera position, matte ice")
        self.assertEqual(near[0]["file"], "media/stills/b_gpt1.png")
        self.assertEqual(K.closest(self.d, "zzzz qqqq"), [])
        import stillsjob
        self.assertEqual(stillsjob._kept_near(self.d, "same camera position, matte ice")["file"], "media/stills/b_gpt1.png")
        self.assertIsNone(stillsjob._kept_near(os.path.join(self.tmp.name, "no-such-film"), "anything"))
        source = open(stillsjob.__file__, encoding="utf-8").read()
        self.assertIn("A still Grace kept in this project", source)      # the job file shows what the card started from


if __name__ == "__main__":
    unittest.main()
