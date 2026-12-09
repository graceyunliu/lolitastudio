"""Takes made on the Dreamina website come into Studio (AGE-403): matched by prompt opening and length, never twice."""
import os, sys, tempfile, unittest
from unittest.mock import patch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import take_import as ti
import ui

PROMPTS = {"p1": {"hashes": {}, "prompts": [
    {"group": "G01", "prompt_ref": "structure/a.txt", "text": "使用图片1作为女侠的全身、服装和脸部参考：30s duel", "seconds": 30},
    {"group": "G02", "prompt_ref": "structure/b.txt", "text": "使用图片1作为女侠的全身、服装和脸部参考：20s sky", "seconds": 20},
    {"group": "G03", "prompt_ref": "structure/c.txt", "text": "Different opening entirely", "seconds": None}]}}


class TakeImport(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def dl(self, prefix, body=b"x"):
        f = os.path.join(self.tmp, f"dreamina-2026-12-05-1234-{prefix}....mp4")
        open(f, "wb").write(body)
        return ti.parse_download(f)

    def test_parse_and_norm(self):
        d = self.dl("使用图片1作为女侠的全身、服装和脸部参考_30s")
        self.assertEqual((d["date"], d["id"]), ("2026-12-05", "1234"))
        self.assertTrue(ti.norm("参考：30s duel").startswith(ti.norm("参考_30s")))

    def test_length_breaks_a_tie(self):
        d = self.dl("使用图片1作为女侠的全身、服装和脸部参考")
        self.assertEqual(ti.match(d, PROMPTS, None)[0], "ambiguous")
        st, info = ti.match(d, PROMPTS, 20.1)
        self.assertEqual((st, info["group"]), ("matched", "G02"))

    def test_same_bytes_already_in_project(self):
        d = self.dl("Different opening", b"same")
        projects = {"p1": dict(PROMPTS["p1"], hashes={ti.sha1(d["file"]): "/x/G03_take1.mp4"})}
        self.assertEqual(ti.match(d, projects, None), ("already", {"project": "p1", "as": "G03_take1.mp4"}))

    def test_unmatched(self):
        self.assertEqual(ti.match(self.dl("nothing like it"), PROMPTS, None)[0], "unmatched")

    def test_import_writes_take_sidecar_and_log(self):
        pipe = os.path.join(self.tmp, "pipe")
        os.makedirs(os.path.join(pipe, "projects", "p1", "media", "clips"))
        open(os.path.join(pipe, "projects", "p1", "media", "clips", "G02_take1.mp4"), "w").close()
        open(os.path.join(pipe, "projects", "p1", "takes.csv"), "w").write("date,shot,type,tool,model,prompt_ref,cost_usd,credits,keeper,failure_reasons,file,version\n")
        old = ti.PIPE
        ti.PIPE = pipe
        try:
            dest = ti.import_take(self.dl("使用图片1"), "p1", "G02", "structure/b.txt", 20.1)
        finally:
            ti.PIPE = old
        self.assertTrue(dest.endswith("G02_take2.mp4"))
        self.assertTrue(os.path.isfile(dest[:-4] + ".json"))
        rows = open(os.path.join(pipe, "projects", "p1", "takes.csv")).read().splitlines()
        self.assertEqual(len(rows), 2)
        self.assertIn("G02_take2.mp4", rows[1])
        self.assertIn("dreamina-web", rows[1])
        self.assertNotIn(",yes,", rows[1])   # never marked a keeper

    def test_downloads_is_the_default_inbox(self):
        downloads = os.path.join(self.tmp, "Downloads")
        os.makedirs(downloads)
        with patch.object(ti.os.path, "expanduser", return_value=self.tmp):
            self.assertEqual(ti.default_dirs()[0], downloads)

    def test_browser_import_crosses_into_take_review(self):
        takes = os.path.join(self.tmp, "takes.csv")
        open(takes, "w").write("date,shot,type,tool,model,prompt_ref,cost_usd,credits,keeper,failure_reasons,file,version\n"
                               "2026-12-08,G02,video,dreamina-web,x,p.txt,,,,,G02_take1.mp4,\n")
        with patch("videogen.read_jobs", return_value=[]):
            self.assertEqual(ui.take_review_candidates(self.tmp), [("G02_take1.mp4", "G02")])


if __name__ == "__main__":
    unittest.main()
