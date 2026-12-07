"""Project add-ons (AGE-392, AGE-393): dialogue is detected from speaker lines; add-ons can be changed after creation;
an add-on Grace switches off is never added back automatically."""
import os, re, shutil, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import ui

CASES = [("杨也：你好\n罗真：嗯\n", True), ("字幕：五年后\n场景：展厅\n时间：夜", False), ("罗真（低声）：走\nLUO ZHEN: go", True),
         ("字幕：五年后\n杨也：好久不见\n罗真：嗯", True), ("一个人走在雨里。", False), ("杨也：你好", False)]
YAML = "project:\n  id: p\n  title: \"t\"\n  format: narrative_short            # comment kept\n  modules: [character_continuity]\n  platform: tiktok\n"


class Modules(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, "p"))
        open(os.path.join(self.tmp, "p", "project.yaml"), "w").write(YAML)
        self.old, ui.lgc.PROJ = ui.lgc.PROJ, self.tmp

    def tearDown(self):
        ui.lgc.PROJ = self.old
        shutil.rmtree(self.tmp, ignore_errors=True)

    def y(self):
        return open(os.path.join(self.tmp, "p", "project.yaml")).read()

    def test_speaker_lines(self):
        for text, want in CASES:
            self.assertEqual(ui.has_speaker_lines(text), want, text)

    def test_page_rule_matches_server_rule(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        html = open(os.path.join(os.path.dirname(ui.__file__), "ui.html"), encoding="utf-8").read()
        fn = re.search(r"^function speakerLines\(t\)\{.*?\n.*?\}\n", html, re.S | re.M).group(0)
        import json
        js = fn + f"const C={json.dumps(CASES, ensure_ascii=False)};console.log(JSON.stringify(C.map(([t,w])=>(speakerLines(t)>=2)===w)))"
        out = subprocess.run([node, "-e", js], capture_output=True, text=True).stdout.strip()
        self.assertEqual(json.loads(out), [True] * len(CASES))

    def test_set_modules_keeps_comments_and_refuses_unknown(self):
        self.assertFalse(ui.set_modules("p", ["vibes"])["ok"])
        r = ui.set_modules("p", ["dialogue", "character_continuity"])
        self.assertTrue(r["ok"])
        self.assertIn("modules: [dialogue, character_continuity]", self.y())
        self.assertIn("# comment kept", self.y())
        self.assertIn("Added Dialogue", r["msg"])

    def test_switched_off_is_never_added_back(self):
        ui.set_modules("p", ["dialogue", "character_continuity"])
        ui.set_modules("p", ["character_continuity"])      # Grace switches dialogue off
        self.assertIn("modules_off: [dialogue]", self.y())
        self.assertFalse(ui.ensure_dialogue("p", "杨也：你好\n罗真：嗯"))
        self.assertNotIn("dialogue,", self.y().split("modules_off")[0])

    def test_speaker_lines_add_dialogue_once(self):
        self.assertTrue(ui.ensure_dialogue("p", "杨也：你好\n罗真：嗯"))
        self.assertIn("modules: [dialogue, character_continuity]", self.y())
        self.assertFalse(ui.ensure_dialogue("p", "杨也：你好\n罗真：嗯"))


if __name__ == "__main__":
    unittest.main()
