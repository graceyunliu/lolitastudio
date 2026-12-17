#!/usr/bin/env python3
"""AGE-451, AGE-453: fetch and match with a fake GitHub and a stand-in seat. Never the real GitHub or Claude."""
import datetime, io, json, os, sys, tempfile, unittest, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import moments as M
import moments_fetch as F

UTC = datetime.timezone.utc
TOKEN = "github_pat_" + "x" * 40


def report(date, *titles, support=3):
    return {"run": {"date": date, "top20_likes": 5}, "moments": [{"title": t, "want": f"want {t}", "support": support,
            "samples": [{"text": "c", "likes": 9, "date": date, "video": "v", "url": "u"}]} for t in titles]}


class FakeGitHub:
    def __init__(self, *reports, status=200):
        self.status, self.calls, self.files = status, [], {}
        self.arts = []
        for n, r in enumerate(reports, 1):
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w") as z:
                z.writestr("report.json", json.dumps(r))
                z.writestr("other.txt", "ignored")
            self.files[f"https://dl/{n}"] = buf.getvalue()
            self.arts.append({"id": n, "name": f"topic-mining-{n}", "archive_download_url": f"https://dl/{n}", "created_at": r["run"]["date"]})

    def __call__(self, url, token):
        self.calls.append(url)
        assert token == TOKEN
        if self.status != 200:
            return self.status, b""
        if "/artifacts" in url:
            return 200, json.dumps({"artifacts": self.arts}).encode()
        return 200, self.files[url]


def seat(answers=None, status="ok"):
    def call(prompt):
        call.prompts.append(prompt)
        if status != "ok":
            return {"status": status, "error": "You've hit your limit · resets 4am (America/New_York)"}
        return {"status": "ok", "artifact": {"matches": [{"index": i, "answer": a} for i, a in (answers or {}).items()]}}
    call.prompts = []
    return call


class Fetch(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="mfetch-")
        self.now = datetime.datetime(2026, 12, 14, 15, tzinfo=UTC)

    def test_new_report_read_once(self):
        gh = FakeGitHub(report("2026-12-14", "a"))
        F.fetch(TOKEN, self.home, http=gh, call=seat(), now=self.now)
        F.fetch(TOKEN, self.home, http=gh, call=seat(), now=self.now)
        self.assertEqual(sum(u.startswith("https://dl/") for u in gh.calls), 1)
        self.assertEqual(len(M.load(self.home)["moments"]), 1)
        self.assertEqual(os.listdir(self.home).count("1.zip"), 0)

    def test_token_words_and_never_shown(self):
        root = tempfile.mkdtemp()
        bad = F.save_token(root, TOKEN, http=FakeGitHub(status=401))
        self.assertEqual(bad["msg"], "GitHub refused the token (it may be wrong or expired).")
        self.assertFalse(os.path.exists(os.path.join(root, ".env")))
        good = F.save_token(root, TOKEN, http=FakeGitHub())
        self.assertEqual(good["msg"], "Token saved and working.")
        self.assertNotIn(TOKEN, json.dumps(good) + json.dumps(bad))
        self.assertIn(TOKEN, open(os.path.join(root, ".env")).read())
        self.assertEqual(F.save_token(root, "nope")["msg"], "Paste a GitHub token.")

    def test_no_run_by_tuesday_noon(self):
        F.fetch(TOKEN, self.home, http=FakeGitHub(), call=seat(), now=self.now)
        self.assertEqual(F.page_state(self.home, datetime.datetime(2026, 12, 15, 16, tzinfo=UTC))["state"], "ok")
        self.assertEqual(F.page_state(self.home, datetime.datetime(2026, 12, 15, 18, tzinfo=UTC))["msg"],
                         "This week's run didn't arrive. Studio will keep checking.")
        F.fetch(TOKEN, self.home, http=FakeGitHub(report("2026-12-14", "a")), call=seat(), now=self.now)
        self.assertEqual(F.page_state(self.home, datetime.datetime(2026, 12, 15, 18, tzinfo=UTC))["state"], "ok")

    def test_want_matching_an_idea_makes_no_row(self):
        notes = {}
        F.fetch(TOKEN, self.home, ideas=[{"id": "V07", "title": "师父", "note": "n"}], http=FakeGitHub(report("2026-12-14", "师父")),
                call=seat({0: "idea:V07"}), note_idea=lambda i, t: notes.update({i: t}), now=self.now)
        self.assertEqual(M.rows("new", self.home), [])
        self.assertEqual(notes, {"V07": "+3 this week"})

    def test_unknown_id_is_new(self):
        F.fetch(TOKEN, self.home, http=FakeGitHub(report("2026-12-14", "a")), call=seat({0: "same_as:M999"}), now=self.now)
        self.assertEqual([r["title"] for r in M.rows("new", self.home)], ["a"])

    def test_plan_limit_waits_and_retries_after_reset(self):
        gh = FakeGitHub(report("2026-12-14", "a"))
        st = F.fetch(TOKEN, self.home, http=gh, call=seat(status="limit"), now=self.now)
        self.assertEqual(st["waiting"], ["2026-12-14"])
        self.assertEqual(M.load(self.home)["moments"], [])
        later = self.now + datetime.timedelta(minutes=10)
        F.fetch(TOKEN, self.home, http=gh, call=seat(), now=later)
        self.assertEqual(M.load(self.home)["moments"], [], "too early: the limit has not reset")
        st = F.fetch(TOKEN, self.home, http=gh, call=seat(), now=self.now + datetime.timedelta(days=1))
        self.assertNotIn("waiting", st)
        self.assertEqual(len(M.load(self.home)["moments"]), 1)
        self.assertEqual(os.listdir(os.path.join(self.home, "pending")), [], "a merged report's comment text is not kept")

    def test_errors_become_page_state(self):
        st = F.fetch(TOKEN, self.home, http=FakeGitHub(status=403), call=seat(), now=self.now)
        self.assertEqual(F.page_state(self.home, self.now)["state"], "error")
        self.assertNotIn(TOKEN, json.dumps(st))
        self.assertEqual(F.fetch("", self.home, now=self.now)["state"], "no_token")

    def test_saving_a_token_makes_the_next_check_due(self):
        F.fetch("", self.home, now=self.now)
        self.assertFalse(F.due(self.home, self.now + datetime.timedelta(hours=1), opening=True))
        F.forget_last_check(self.home)
        self.assertTrue(F.due(self.home, self.now + datetime.timedelta(hours=1)))
        self.assertNotEqual(F.page_state(self.home, self.now)["state"], "no_token")

    def test_due(self):
        self.assertTrue(F.due(self.home, self.now))
        F.fetch(TOKEN, self.home, http=FakeGitHub(), call=seat(), now=self.now)
        self.assertFalse(F.due(self.home, self.now + datetime.timedelta(hours=7)))
        self.assertTrue(F.due(self.home, self.now + datetime.timedelta(hours=7), opening=True))


class RealRedirect(unittest.TestCase):
    """Dec 16: the real network call, against a local server that redirects like GitHub's artifact download."""
    def test_token_is_not_sent_to_the_storage_host(self):
        import http.server, threading
        seen = {}
        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                seen[self.path] = self.headers.get("Authorization")
                if self.path == "/zip":
                    self.send_response(302)
                    self.send_header("Location", f"http://127.0.0.1:{self.server.server_port}/storage?sig=x")
                    self.end_headers()
                else:
                    self.send_response(200 if self.headers.get("Authorization") is None else 400)
                    self.end_headers()
                    self.wfile.write(b"zip-bytes")
            def log_message(self, *a):
                pass
        srv = http.server.HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            status, body = F._http(f"http://127.0.0.1:{srv.server_port}/zip", TOKEN)
        finally:
            srv.shutdown()
        self.assertEqual(seen["/zip"], "Bearer " + TOKEN)
        self.assertIsNone(seen["/storage?sig=x"])
        self.assertEqual((status, body), (200, b"zip-bytes"))


if __name__ == "__main__":
    unittest.main()
