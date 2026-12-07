"""The UX budget ratchet rule (AGE-398), without a browser: a tab may not get worse, and the bar only moves one way."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_ux_budget import compare  # noqa: E402


def r(words, primary, fails=()):
    return {"words_above_fold": words, "primary": primary, "fails": list(fails), "pass": not fails}


class Ratchet(unittest.TestCase):
    def test_small_wobble_is_tolerated(self):
        self.assertEqual(compare({"beats": r(290, 4, ["290 words"])}, {"beats": r(285, 4, ["285 words"])})[0], [])

    def test_more_words_fails(self):
        self.assertTrue(compare({"beats": r(320, 4, ["x"])}, {"beats": r(285, 4, ["x"])})[0])

    def test_more_primary_buttons_fails(self):
        self.assertTrue(compare({"cut": r(100, 3, ["x"])}, {"cut": r(100, 2, ["x"])})[0])

    def test_new_internal_words_fail(self):
        self.assertTrue(compare({"story": r(100, 1, ["internal words on screen: gate"])}, {"story": r(100, 1)})[0])

    def test_a_passing_tab_must_keep_passing(self):
        self.assertTrue(compare({"jobs": r(160, 0, ["160 words"])}, {"jobs": r(140, 0)})[0])

    def test_improvement_lowers_the_bar(self):
        fails, improved = compare({"beats": r(140, 1)}, {"beats": r(285, 4, ["x"])})
        self.assertEqual(fails, [])
        self.assertIn("beats", improved)


if __name__ == "__main__":
    unittest.main()
