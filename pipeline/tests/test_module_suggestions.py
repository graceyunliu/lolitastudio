#!/usr/bin/env python3
"""AGE-394: the Showrunner can suggest add-ons in develop_source, and the Story tab offers each as one tap."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import capability_runner as R
import ui


class ModuleSuggestions(unittest.TestCase):
    def test_names_match_the_add_ons_studio_knows(self):
        self.assertEqual(set(R.MODULE_NAMES), set(ui.MODULES))

    def test_both_schemas_carry_it_and_neither_requires_it(self):
        for schema in (R.DEVELOP_KEEP_SCHEMA, R.DEVELOP_SUGGEST_SCHEMA):
            self.assertIn("suggested_modules", schema["properties"])
            self.assertNotIn("suggested_modules", schema["required"])
            enum = schema["properties"]["suggested_modules"]["items"]["properties"]["module"]["enum"]
            self.assertEqual(set(enum), set(ui.MODULES))

    def test_both_instructions_ask_for_it(self):
        self.assertIn("suggested_modules", R.DEVELOP_KEEP_INSTRUCTION)
        self.assertIn("suggested_modules", R.DEVELOP_SUGGEST_INSTRUCTION.format(setting="modern"))

    def test_screen_offers_one_tap(self):
        html = open(os.path.join(os.path.dirname(R.__file__), "ui.html"), encoding="utf-8").read()
        self.assertIn("moduleSuggestions(a)", html)
        self.assertIn('data-apply-module', html)


if __name__ == "__main__":
    unittest.main()
