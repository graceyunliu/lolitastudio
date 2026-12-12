#!/usr/bin/env python3
"""AGE-462: the music bank measures each song once, matches the bank to a cut without AI, and builds a song section from stored numbers."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import music_bank as mb
import song as songm


def tone(path, seconds, loud=(12, 18)):
    expr = "sin(2*PI*220*t)*(0.08+0.8*between(t,%s,%s))+0.1*sin(2*PI*660*t)*lt(mod(t,0.5),0.05)" % loud
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=22050:d={seconds}", path], check=True)


def entry(name, loud, kind="song", beats=None):
    return {"file": name, "sha1": name[:8], "duration": float(len(loud)), "loud_per_s": loud, "kind": kind, "tempo": 100.0,
            "beats": beats or [i * 0.5 for i in range(len(loud) * 2)], "sections": [], "loudest_6s": [0, 6], "quiet_breaks": [],
            "best_windows": {}, "biggest_rise": {"at": 0, "db": 0}}


def curve(length=20, payoff=(10, 13), held=((0, 3),)):
    return {"length": float(length), "energy": [1.0] * 3 + [5.0] * 7 + [9.0] * 3 + [3.0] * 7, "payoff": list(payoff), "held": [list(h) for h in held]}


class Bank(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.bank = os.path.join(self.d, "music source")
        os.makedirs(self.bank)
        self.data = os.path.join(self.d, "songs-data.json")
        self.notes = os.path.join(self.d, "songs.md")
        open(self.data, "w").write("{}\n")
        open(self.notes, "w").write("---\nlibrary_setting: any\n---\n\n# Song bank\n")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_scan_measures_each_file_once_and_only_audio(self):
        tone(os.path.join(self.bank, "one.wav"), 25)
        open(os.path.join(self.bank, "clip.mp4"), "wb").write(b"not a song")
        calls = []
        real = songm.measure
        songm.measure = lambda *a, **k: (calls.append(a[0]), real(*a, **k))[1]
        try:
            r1 = mb.scan(self.bank, self.data, self.notes)
            shutil.copy(os.path.join(self.bank, "one.wav"), os.path.join(self.bank, "renamed copy.wav"))
            r2 = mb.scan(self.bank, self.data, self.notes)
        finally:
            songm.measure = real
        self.assertEqual(r1["added"], ["one.wav"])
        self.assertEqual(r1["errors"], [])
        self.assertEqual(r2["added"], [], "the same sound under another name is not measured again")
        self.assertEqual(len(calls), 1, "measured once")
        e = mb.load(self.data)["one.wav"]
        self.assertEqual(e["kind"], "song")
        for k in ("sha1", "duration", "tempo", "beats", "loud_per_s", "sections", "loudest_6s", "quiet_breaks", "best_windows"):
            self.assertIn(k, e)
        self.assertTrue(10 <= e["loudest_6s"][0] <= 14, e["loudest_6s"])
        self.assertIn("## one", open(self.notes, encoding="utf-8").read())
        self.assertNotIn("clip.mp4", json.dumps(mb.load(self.data)))

    def test_a_long_file_is_a_mix_with_track_starts_only(self):
        tone(os.path.join(self.bank, "mix.wav"), 30)
        orig = mb.MIX_OVER
        mb.MIX_OVER = 10.0
        try:
            r = mb.scan(self.bank, self.data, self.notes)
        finally:
            mb.MIX_OVER = orig
        e = mb.load(self.data)["mix.wav"]
        self.assertEqual(e["kind"], "mix")
        self.assertIn("track_starts", e)
        self.assertNotIn("beats", e)
        self.assertEqual(r["errors"], [])

    def test_matcher_puts_the_loud_stretch_on_the_payoff_and_the_quiet_break_on_the_held_shot(self):
        quiet_then_loud = [-30] * 3 + [-24] * 7 + [-8] * 3 + [-24] * 7 + [-30] * 20          # loud at 10 to 13, quiet at 0 to 3
        flat = [-12] * 60
        loud_at_start = [-8] * 30 + [-26] * 30
        data = {"a.mp3": entry("a.mp3", quiet_then_loud), "flat.mp3": entry("flat.mp3", flat), "start.mp3": entry("start.mp3", loud_at_start),
                "mix.mp3": entry("mix.mp3", quiet_then_loud, kind="mix")}
        top = mb.matches(curve(), data, top=2)
        self.assertEqual(len(top), 2)
        self.assertEqual(top[0]["file"], "a.mp3")
        self.assertEqual(top[0]["start"], 0)
        self.assertNotIn("mix.mp3", [t["file"] for t in top], "a mix is not matched until a track is chosen")
        self.assertIn("payoff", top[0]["reason"])
        self.assertIn("held shot", top[0]["reason"])
        self.assertEqual(len({t["file"] for t in top}), 2, "two different songs")

    def test_shortlist_goes_first_when_scores_are_close(self):
        a = [-24] * 3 + [-24] * 7 + [-9] * 3 + [-24] * 47
        b = [-24] * 3 + [-24] * 7 + [-9.5] * 3 + [-24] * 47
        data = {"a.mp3": entry("a.mp3", a), "b.mp3": entry("b.mp3", b)}
        self.assertEqual(mb.matches(curve(held=()), data, shortlist=["b"], top=2)[0]["file"], "b.mp3")
        self.assertTrue(mb.matches(curve(held=()), data, shortlist=["b"], top=2)[0]["reason"].startswith("On your shortlist"))

    def test_choosing_a_section_measures_nothing(self):
        e = entry("a.mp3", list(range(-60, 0)))
        real = songm.decode
        songm.decode = lambda *a, **k: (_ for _ in ()).throw(AssertionError("the song was decoded again"))
        try:
            sj = mb.song_json(e, 10, 20.0, "source/a.mp3")
        finally:
            songm.decode = real
        self.assertEqual(sj["offset"], 10.0)
        self.assertEqual(sj["duration"], 20.0)
        self.assertEqual(sj["beats"][0], 0.0)
        self.assertTrue(all(0 <= b <= 20 for b in sj["beats"]))
        self.assertEqual(len(sj["loudness_db"]), 200)
        self.assertTrue(sj["from_bank"])

    def test_shortlist_reads_the_song_brief(self):
        os.makedirs(os.path.join(self.d, "p", "source"))
        open(os.path.join(self.d, "p", "source", "song-brief.md"), "w").write("# Song\n\nshortlist: Day Bien, 知我\n")
        self.assertEqual(mb.shortlist(os.path.join(self.d, "p")), ["Day Bien", "知我"])
        self.assertEqual(mb.shortlist(os.path.join(self.d, "none")), [])

    def test_fit_proposals_move_the_payoff_and_the_hits(self):
        plan = {"peak": {"shot": "S2", "start": 10.0, "end": 12.0}, "sections": [{"shots": [
            {"shot": "S1", "label": "S1", "clip": "c1", "start": 0.0, "end": 10.0, "pieces": [[0, 10.0, 1.0]]},
            {"shot": "S2", "label": "S2", "clip": "c2", "start": 10.0, "end": 12.0, "pieces": [[0, 2.0, 1.0]]}]}]}
        mat = {"clips": {"c1": {"hits": [{"t": 4.2, "score": 3}]}, "c2": {"hits": []}}}
        song = {"beats": [i * 0.5 for i in range(30)], "loudest": [10.3, 16.3]}
        p = mb.fit_proposals(plan, song, mat)
        ids = [x["id"] for x in p]
        self.assertIn("peak-video", ids)
        self.assertEqual([x for x in p if x["id"] == "peak-video"][0]["shot"], "S1")
        self.assertTrue(any(x["id"].startswith("hit-S1") for x in p))
        self.assertTrue(all(abs(x["seconds"]) <= 0.5 or x["side"] == "music" for x in p))


class CutTab(unittest.TestCase):
    """The auto-edit card's bank row: two matches for a music video, none for a dialogue project, no second measuring."""

    def setUp(self):
        import autoedit
        self.autoedit = autoedit
        self.d = tempfile.mkdtemp()
        self.edir = os.path.join(self.d, "edit")
        os.makedirs(self.edir)
        os.makedirs(os.path.join(self.d, "music source"))
        self.bank = os.path.join(self.d, "music source")
        quiet_then_loud = [-30] * 3 + [-24] * 7 + [-8] * 3 + [-24] * 7 + [-30] * 20
        data = {"a.mp3": entry("a.mp3", quiet_then_loud), "b.mp3": entry("b.mp3", [-12] * 60), "c.mp3": entry("c.mp3", [-8] * 30 + [-26] * 30)}
        for n in data:
            with open(os.path.join(self.bank, n), "wb") as fh:
                fh.write(n.encode())
            data[n]["sha1"] = mb.sha16(os.path.join(self.bank, n))
        self.data_path = os.path.join(self.d, "songs-data.json")
        mb.save(data, self.data_path)
        self.saved = (mb.DATA, mb.BANK_DIR, autoedit._ctx)
        mb.DATA, mb.BANK_DIR = self.data_path, self.bank
        self.modules = []
        autoedit._ctx = lambda pid: (self.d, {"project": {"modules": self.modules}}, [], self.d, self.edir)
        shot = lambda i, a, b, **k: dict({"shot": f"S{i}", "label": f"S{i}", "clip": f"c{i}", "start": a, "end": b, "pieces": [[0.0, b - a, 1.0]], "bucket": "steady"}, **k)
        plan = {"status": "draft", "peak": {"shot": "S3", "start": 10.0, "end": 13.0}, "length": 20.0,
                "sections": [{"shots": [shot(1, 0, 3, bucket="quiet"), shot(2, 3, 10), shot(3, 10, 13, peak=True), shot(4, 13, 20)]}],
                "draft_edit": {"segments": [{"shot": f"S{i}", "clip": f"c{i}", "pieces": [[0.0, [3, 7, 3, 7][i - 1], 1.0]]} for i in range(1, 5)]}}
        self.plan = plan
        json.dump(plan, open(os.path.join(self.edir, "plan.json"), "w"))
        rows = lambda n, v: {"rows": [{"t": round(k * 0.1, 1), "change": v} for k in range(n * 10 + 1)], "hits": [], "peaks": []}
        json.dump({"clips": {"c1": rows(3, 0.5), "c2": rows(7, 4.0), "c3": rows(3, 9.0), "c4": rows(7, 3.0)}}, open(os.path.join(self.edir, "material.json"), "w"))

    def tearDown(self):
        mb.DATA, mb.BANK_DIR, self.autoedit._ctx = self.saved
        shutil.rmtree(self.d, ignore_errors=True)

    def test_a_music_video_shows_two_matches_with_reasons(self):
        v = self.autoedit.bank_view("p")
        self.assertEqual(len(v["matches"]), 2)
        self.assertEqual(v["matches"][0]["file"], "a.mp3")
        self.assertTrue(all(m["reason"] and m["loudness"] for m in v["matches"]))
        self.assertEqual(v["new_files"], [])
        self.assertEqual(v["songs"], 3)

    def test_a_dialogue_project_has_no_bank_row(self):
        self.modules = ["dialogue"]
        self.assertIsNone(self.autoedit.bank_view("p"))
        self.assertFalse(self.autoedit.pick_bank_song("p", "a.mp3", 0)["ok"])

    def test_picking_a_match_sets_the_song_without_measuring_again(self):
        real = (songm.decode, songm.measure)
        songm.decode = songm.measure = lambda *a, **k: (_ for _ in ()).throw(AssertionError("measured again"))
        try:
            r = self.autoedit.pick_bank_song("p", "a.mp3", 0)
        finally:
            songm.decode, songm.measure = real
        self.assertTrue(r["ok"], r)
        sj = json.load(open(os.path.join(self.edir, "song.json")))
        self.assertTrue(sj["from_bank"])
        self.assertEqual(sj["duration"], 20.0)
        self.assertTrue(os.path.isfile(os.path.join(self.d, sj["path"])), "the song is kept in the project's source folder")
        self.assertTrue(self.autoedit.card_view.__name__)
        self.assertTrue(self.autoedit.bank_view("p")["fit"] is not None)

    def test_fit_proposals_apply_as_a_group_and_are_not_offered_twice(self):
        self.autoedit.pick_bank_song("p", "a.mp3", 0)
        # the song's loudest stretch lands about 0.3 s after the cut's payoff: ask for a small video fit
        sj = json.load(open(os.path.join(self.edir, "song.json")))
        sj["loudest"] = [10.3, 16.3]
        json.dump(sj, open(os.path.join(self.edir, "song.json"), "w"))
        props = self.autoedit.fit_view("p")
        self.assertTrue(any(x["id"] == "peak-video" for x in props), props)
        r = self.autoedit.apply_fit("p", None)
        self.assertTrue(r["ok"], r)
        plan = json.load(open(os.path.join(self.edir, "plan.json")))
        self.assertEqual([s for s in plan["draft_edit"]["segments"] if s["shot"] == "S2"][0].get("hold_end"), 0.3)
        self.assertIn("Fit to the song", plan["changes"][-1]["text"])
        self.assertFalse(any(x["id"] == "peak-video" for x in self.autoedit.fit_view("p")))


if __name__ == "__main__":
    result = unittest.main(exit=False, verbosity=0).result
    if result.wasSuccessful():
        print("music bank: all checks pass")
    sys.exit(0 if result.wasSuccessful() else 1)
