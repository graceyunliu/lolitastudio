"""Offline Audience Check foundation tests, using synthetic comments and a disposable idea file."""
import csv
import json
import os
import sys
import tempfile
import unittest
from decimal import Decimal
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import audience
import audience_tests
import lgc
import room
from pathlib import Path
from datetime import date
import ui
import audience_jobs as workflow


class TestAudience(unittest.TestCase):
    def test_save_key_checks_limits_before_replacing_private_config(self):
        limits = {"limits": {"maxMonthlyUsageUsd": 5}, "current": {"monthlyUsageUsd": 0},
                  "monthlyUsageCycle": {"endAt": "2026-12-31T23:59:59Z"}}
        token = "apify_api_fixture_123456789"
        with tempfile.TemporaryDirectory() as root:
            env = os.path.join(root, ".env")
            with open(env, "w", encoding="utf-8") as file:
                file.write("OTHER=example\nAPIFY_TOKEN=old\n")
            with patch.object(audience, "apify_limits", side_effect=ValueError("Apify did not accept your key.")):
                self.assertFalse(audience.save_key(root, token)["ok"])
            with open(env, encoding="utf-8") as file:
                self.assertEqual(file.read(), "OTHER=example\nAPIFY_TOKEN=old\n")
            with patch.object(audience, "apify_limits", return_value=limits) as check:
                self.assertEqual(audience.save_key(root, token), {"ok": True, "msg": "Key saved and working."})
                check.assert_called_once_with(token)
            with open(env, encoding="utf-8") as file:
                self.assertEqual(file.read(), "OTHER=example\nAPIFY_TOKEN=" + token + "\n")
            self.assertEqual(os.stat(env).st_mode & 0o777, 0o600)

    def test_idea_saves_only_full_links(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(ui, "IDEAS_FILE", os.path.join(directory, "ideas.yaml")):
            self.assertTrue(ui.idea_edit({"op": "add", "title": "Fixture"})["ok"])
            body = {"op": "update", "id": "V01", "post_why": " Look or story? "}
            actual = ui.idea_edit({**body, "post_url": "https://vm.tiktok.com/test/"})
            self.assertEqual(actual["msg"], audience.SHORT_LINK)
            self.assertNotIn("post_url", ui.load_ideas()[0])
            for bad in ("https://www.tiktok.com.evil.invalid/@poster/video/123", "https://www.tiktok.com/@poster"):
                self.assertFalse(ui.idea_edit({**body, "post_url": bad})["ok"])
            self.assertTrue(ui.idea_edit({**body, "post_url": "https://tiktok.com/@poster/video/123?track=one"})["ok"])
            self.assertEqual(ui.load_ideas()[0]["post_url"], "https://www.tiktok.com/@poster/video/123")
            self.assertEqual(ui.load_ideas()[0]["post_why"], "Look or story?")

    def test_estimate_respects_both_limits(self):
        first = audience.estimate("5", "0", "5", "0", "Dec 14")
        self.assertEqual((first["cap"], first["approved_usd"]), (200, Decimal("1.00")))
        previous = {"charged_usd": "1.20", "returned": 200, "sorted": False}
        next_pull = audience.estimate("5", "1.20", "5", "3.59", "Dec 14", previous)
        self.assertEqual((next_pull["cap"], next_pull["approved_usd"], next_pull["limited_by"]), (235, Decimal("1.41"), "apify"))
        refused = audience.estimate("5", "0", "5", "4.001", "Dec 14")
        self.assertEqual((refused["cap"], refused["approved_usd"], refused["reset_at"]), (0, Decimal(0), "Dec 14"))

    def test_anonymization_and_raw_order(self):
        raw = [{"uid": f"private-id-{i}", "uniqueId": f"private-handle-{i}", "text": "More story, @person.name",
                "diggCount": 100 - i} for i in range(20)]
        self.assertIs(audience.prepare_comments(raw)["sorted"], True)
        self.assertIsNone(audience.prepare_comments(raw[:19])["sorted"])
        unranked = raw[1:] + [raw[0]]
        self.assertIs(audience.prepare_comments(unranked)["sorted"], False)
        pull = audience.prepare_comments(raw + [dict(raw[0], text="less liked", diggCount=1),
                                                dict(raw[0], isReply=True), {"text": "no verified author"}])
        self.assertEqual((len(pull["rows"]), pull["repeats_dropped"], pull["omitted"]), (20, 1, 1))
        self.assertEqual(pull["rows"][0], {"n": 1, "text": "More story, [someone]", "likes": 100})
        self.assertNotRegex(json.dumps(pull), r"@|private-id|private-handle")

    def test_evidence_keeps_only_supported_independent_themes(self):
        comments = {"sorted": None, "rows": [{"n": i, "text": str(i), "likes": 30 - i} for i in range(1, 30)]}
        def theme(name, ids, quotes=None):
            return {"name": name, "ask": "More of this", "comments": ids, "quotes": quotes or ids[:2], "likes": 999999}
        out = audience.evidence_themes([
            theme("outside", [1, 2, 99]), theme("too few", [1, 1, 2]), theme("weak", [21, 22, 23]),
            theme("unrelated quote", [1, 2, 3], [1, 20]), theme("overlap", [1, 6, 7]),
            theme("supported", [1, 2, 3, 4]), theme("also supported", [8, 9, 10]),
        ], comments)
        self.assertEqual([t["name"] for t in out], ["supported", "also supported"])
        self.assertEqual((out[0]["commenters"], out[0]["likes"], out[0]["quotes"], out[0]["unsure"]),
                         (4, 110, ["1", "2"], True))


class TestWorkflow(unittest.TestCase):
    token = "fake_token"
    idea = {"id": "V08"}
    url = "https://www.tiktok.com/@poster/video/123"
    limits = {"limits": {"maxMonthlyUsageUsd": 5}, "current": {"monthlyUsageUsd": 0},
              "monthlyUsageCycle": {"endAt": "2026-12-28T00:00:00Z"}}

    def test_saved_wudang_comments_have_a_summary_without_a_theme(self):
        fixture = Path(__file__).parent / "fixtures" / "audience-2026-12-01" / "wudang-comments.csv"
        with fixture.open(encoding="utf-8", newline="") as file:
            rows = [{**r, "n": int(r["n"]), "likes": int(r["likes"])} for r in csv.DictReader(file)]
        columns = {"sorted": True, "rows": rows}
        top = audience.top_comments(rows)
        self.assertEqual([row["likes"] for row in top[:2]], [1887, 521])
        reply = {"themes": [], "subject": "A Taoist-themed coffee shop", "tone": "Mostly jokes",
                 "glosses": {str(top[0]["n"]): "Tea ceremony in the literal sense"},
                 "near_misses": [{"ask": "Show the address", "comments": [7, 63, 66, 67, 67, 999]}],
                 "question_parts": [
                     {"part": "Familiar with Wudang?", "status": "not_touched"},
                     {"part": "Where is it?", "status": "partly", "comments": [7], "answer": "A viewer asks for the location."},
                     {"part": "Do people know Tai Chi?", "status": "answered", "comments": [999], "answer": "Unsupported."}]}
        result = workflow.build_reading({"post_url": self.url, "post_why": "What do English speakers know about Wudang?"},
                                        columns, reply, "fixture")
        summary = result["summary"]
        self.assertEqual(result["verdict"], "No recurring request")
        self.assertEqual(summary["languages"], {"Vietnamese": 119, "Chinese": 47, "English": 21,
                                                  "Thai": 4, "Indonesian or Malay": 7})
        self.assertEqual(sum(summary["languages"].values()), 198)
        self.assertEqual(summary["top_comments"][0]["gloss"], "Tea ceremony in the literal sense")
        self.assertEqual(summary["near_misses"][0]["commenters"], 4)
        self.assertEqual([part["status"] for part in summary["question_parts"]], ["not_touched", "partly"])
        self.assertEqual(summary["question_parts"][1]["evidence"][0]["n"], 7)
        self.assertIn("21 of 198", summary["language_note"])

    def test_old_reading_refresh_keeps_original_decision_and_makes_no_pull(self):
        old = {"verdict": "No recurring request", "themes": [], "test": None, "sorted": False}
        sample = audience.prepare_comments([{"uid": 1, "text": "Where is it?", "diggCount": 5}])
        with tempfile.TemporaryDirectory() as root, patch.object(workflow, "resume") as resume, \
             patch.object(workflow, "request_json") as request, \
             patch.object(workflow, "research", return_value=({"themes": [], "subject": "A café"}, "fixture")):
            job = {"id": "saved", "idea": self.idea["id"], "state": "ready", "post_url": self.url, "post_why": "Where?",
                   "reading": old, "at": "2026-12-01", "pulls": [], "approved_usd": "0.25"}
            workflow.save(root, job)
            workflow.save_comments(root, job, sample)
            self.assertTrue(workflow.summarise_saved(root, self.idea["id"], "saved")["ok"])
            resume.assert_called_once_with(root, None)
            workflow.work(root, None)
            completed = workflow.status(root, self.idea["id"])[0]
            self.assertEqual(completed["charged_usd"], "0")
            self.assertEqual(completed["reading"]["summary"]["subject"], "A café")
            self.assertEqual({key: completed["reading"][key] for key in old}, old)
            request.assert_not_called()

    def test_post_fit_is_a_warning_before_the_quote_is_approved(self):
        with tempfile.TemporaryDirectory() as root, patch.object(audience, "apify_limits", return_value=self.limits):
            estimate = workflow.estimate(root, {**self.idea, "title": "Wudang travel"}, {
                "post_url": self.url, "preview_title": "A Taoist coffee shop",
                "post_why": "How familiar are English-speaking viewers with Tai Chi?"}, self.token)
            self.assertTrue(estimate["estimate"]["cap"])
            self.assertIn("doesn’t mention Wudang", estimate["fit_warnings"][0])
            self.assertIn("One post gives a hint", estimate["fit_warnings"][1])
            self.assertFalse(workflow.all_jobs(root))

    def approve(self, root):
        estimate = workflow.estimate(root, self.idea, {"post_url": self.url, "post_why": "What about story?"}, self.token)
        body = {"quote": estimate["quote"]}
        self.assertTrue(workflow.approve(root, self.idea, body, self.token)["ok"])
        with self.assertRaisesRegex(ValueError, "fresh estimate"):
            workflow.approve(root, self.idea, body, self.token)
        return workflow.all_jobs(root)[0]

    def test_actor_request_limits_both_comments_and_dollars(self):
        with patch.object(workflow, "request_json", return_value={"data": {"id": "test"}}) as request:
            workflow.start_run(self.token, self.url, 10, Decimal("0.05"))
            url, = request.call_args.args
            self.assertIn("maxItems=10&maxTotalChargeUsd=0.05", url)
            self.assertEqual(request.call_args.kwargs["body"],
                             {"postURLs": [self.url], "commentsPerPost": 10, "maxRepliesPerComment": 0})

    def test_lookup_restricts_redirects_and_canonicalizes_the_post(self):
        from urllib.error import HTTPError
        from unittest.mock import Mock
        for target, expected in [(self.url + "?share=1", self.url), ("https://invalid.example/video/1", None)]:
            opener = Mock()
            opener.open.side_effect = HTTPError("https://vm.tiktok.com/example", 302, "", {"Location": target}, None)
            with patch.object(workflow, "build_opener", return_value=opener):
                if expected:
                    self.assertEqual(workflow.resolve_post("vm.tiktok.com/example"), expected)
                else:
                    with self.assertRaisesRegex(ValueError, "TikTok video link"):
                        workflow.resolve_post("https://vm.tiktok.com/example")
                opener.open.assert_called_once()

    def test_restart_reads_same_run_and_reread_does_not_fetch_again(self):
        raw = [{"uid": f"private-{i}", "uniqueId": f"handle-{i}", "text": "Please make a longer storyline @sample",
                "diggCount": 30-i} for i in range(20)]
        reply = {"themes": [{"name": "More story", "ask": "Show a longer story", "comments": [1, 2, 3, 4], "quotes": [1, 2]}],
                 "test": {"theme": "More story", "change": "Add story setup", "metric": "Replies asking for more",
                          "bar": 3, "bar_reason": "Enough to see a repeated reaction", "read_day": 7, "views_floor": 100}}
        run = {"id": "run-1", "defaultDatasetId": "dataset-1", "status": "SUCCEEDED", "usageTotalUsd": 0.06}
        with tempfile.TemporaryDirectory() as root, patch.object(audience, "apify_limits", return_value=self.limits), \
             patch.object(workflow, "resume"), patch.object(workflow, "start_run") as start, \
             patch.object(workflow, "wait_run", return_value=run), patch.object(workflow, "get_comments", return_value=raw) as fetch:
            job = self.approve(root)
            workflow.save(root, job, state="running", run_id=run["id"])
            with patch.object(workflow, "research", side_effect=ValueError("offline")) as model:
                workflow.work(root, self.token)
                self.assertEqual(model.call_count, 2)
            self.assertEqual(workflow.status(root, "V08")[0]["state"], "reading_failed")
            self.assertTrue(workflow.retry(root, "V08", self.token)["ok"])
            with patch.object(workflow, "research", return_value=(reply, "fixture-model")):
                workflow.work(root, self.token)
            row = workflow.status(root, "V08", opened=True)[0]
            self.assertEqual(row["state"], "ready")
            self.assertEqual(row["charged_usd"], "0.06")
            self.assertNotIn("model", row["reading"])
            self.assertEqual(row["reading"]["test"]["views_floor"], 100)
            self.assertEqual(row["reading"]["themes"][0]["commenters"], 4)
            self.assertFalse(workflow.summaries(root)["V08"]["unseen"])
            start.assert_not_called()
            fetch.assert_called_once_with(self.token, "dataset-1", 200)
            comments = (workflow.reading_dir(root, job) / "comments.csv").read_text()
            self.assertNotRegex(comments, r"private-|handle-|@sample")

    def test_retry_can_only_spend_remainder_of_confirmed_cap(self):
        runs = [{"id": "run-1", "status": "FAILED", "usageTotalUsd": 0.25},
                {"id": "run-2", "status": "ABORTED", "usageTotalUsd": 0.3}]
        with tempfile.TemporaryDirectory() as root, patch.object(audience, "apify_limits", return_value=self.limits), \
             patch.object(workflow, "resume"), patch.object(workflow, "start_run", side_effect=runs) as start, \
             patch.object(workflow, "wait_run", side_effect=runs), patch.object(workflow, "get_comments") as fetch:
            self.approve(root)
            workflow.work(root, self.token)
            self.assertEqual([call.args[-1] for call in start.call_args_list], ["1.00", "0.75"])
            fetch.assert_not_called()
            result = workflow.status(root, "V08")[0]
            self.assertEqual((result["state"], result["charged_usd"]), ("failed", "0.55"))

    def test_unconfirmed_start_is_never_replayed(self):
        with tempfile.TemporaryDirectory() as root, patch.object(audience, "apify_limits", return_value=self.limits), \
             patch.object(workflow, "resume"), patch.object(workflow, "start_run") as start:
            job = self.approve(root)
            workflow.save(root, job, state="starting")
            workflow.work(root, self.token)
            self.assertEqual(workflow.status(root, "V08")[0]["state"], "unconfirmed")
            start.assert_not_called()


class TestAudienceTestLifecycle(unittest.TestCase):
    test = {"theme": "More story", "change": "Add a clear setup", "metric": "Requests for another episode",
            "bar": 3, "bar_reason": "Repeated interest", "read_day": 7, "views_floor": 100}
    reading = "fixture-reading"
    post = "https://www.tiktok.com/@poster/video/123"

    def seed(self, root, idea="V08"):
        job = {"id": self.reading, "idea": idea, "at": "2026-11-30T10:00:00Z", "state": "ready",
               "post_url": self.post, "post_why": "Do viewers want more?", "pulls": [], "approved_usd": "1",
               "reading": {"test": self.test, "themes": [{"name": "More story", "ask": "Show what follows"}],
                           "verdict": "Some demand"}}
        workflow.save(root, job)

    def test_approval_start_room_pin_and_read_day(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            projects = root / "projects"
            projects.mkdir()
            with patch.object(ui, "IDEAS_FILE", str(root/"ideas.yaml")), patch.object(lgc, "ROOT", tmp), \
                 patch.object(lgc, "PROJ", str(projects)), patch.object(room, "PROJ", str(projects)), \
                 patch.object(lgc, "env", return_value={}):
                ui.save_ideas([{"id": "V08", "title": "Test Wudang", "status": "idea"}])
                self.seed(root)
                job = {"id": "V08", "reading": self.reading, "action": "approve"}
                with self.assertRaisesRegex(ValueError, "evidence-backed|unavailable"):
                    audience_tests.approve(root, {"id": "V09"}, self.reading, {}, None)
                live = ui.audience_decision(job)["idea"]["test"]
                with self.assertRaisesRegex(ValueError, "replaces"):
                    ui.audience_decision(job)
                with self.assertRaisesRegex(ValueError, "positive"):
                    ui.audience_decision({**job, "replaces": live["id"], "test": {"bar": -1}})
                live = ui.audience_decision({**job, "replaces": live["id"], "test": {"bar": 5}})["idea"]["test"]
                request = {"id": "wudang-fixture", "title": "Fixture", "idea_id": "V08", "audience_test_id": live["id"]}
                self.assertTrue(ui.new_project(request)["ok"])
                self.assertTrue(ui.new_project(request)["ok"])
                record = lgc.load(request["id"])[1]
                self.assertEqual(record["test"], live)
                self.assertEqual(record["idea_id"], "V08")
                decisions = (projects/request["id"]/"room"/"decisions.jsonl").read_text().splitlines()
                self.assertEqual(len(decisions), 1)
                self.assertIn("Add a clear setup", decisions[0])
                today = date(2026, 11, 30)
                testid = {"id": live["id"]}
                with patch.object(audience_tests, "today", return_value=today):
                    self.assertTrue(ui.project_audience_test(request["id"], {**testid,"action":"released","released":"2026-11-24"})["ok"])
                    self.assertFalse(ui.project_audience_test(request["id"], {**testid,"action":"result","count":5,"views":100})["ok"])
                with patch.object(audience_tests, "today", return_value=date(2026, 12, 1)):
                    for count, views, outcome in [(5,99,"no_read"),(4,100,"fail"),(5,100,"pass")]:
                        response=ui.project_audience_test(request["id"], {**testid,"action":"result","count":count,"views":views})
                        self.assertEqual(response["test"]["result"]["verdict"], outcome)
                    self.assertEqual(lgc.load(request["id"])[1]["test"]["result"]["verdict"], "pass")
                self.assertEqual(ui.load_ideas()[0]["test"], live)

    def test_earlier_reading_is_background_before_any_quote(self):
        with tempfile.TemporaryDirectory() as root, patch.object(audience, "apify_limits") as limits:
            self.seed(root)
            args={"post_url":self.post,"post_why":"An example"}
            earlier=workflow.estimate(root,{"id":"V09"},args,"fixture")["earlier"]
            self.assertFalse(earlier["same_idea"])
            self.assertNotIn("test",earlier)
            self.assertTrue(workflow.estimate(root,{"id":"V08"},{**args,"repeat":True},"fixture")["earlier"]["same_idea"])
            limits.assert_not_called()
            limits.return_value=TestWorkflow.limits
            self.assertIn("quote",workflow.estimate(root,{"id":"V09"},{**args,"repeat":True},"fixture"))

    def test_set_aside_and_new_angle_preserve_the_earlier_work(self):
        with tempfile.TemporaryDirectory() as root, patch.object(ui,"IDEAS_FILE",str(Path(root)/"ideas.yaml")), \
             patch.object(lgc,"ROOT",root):
            self.seed(root)
            base={"id":"V08","reading":self.reading}
            ui.save_ideas([{"id":"V08","title":"Before","status":"ready"}])
            live=ui.audience_decision({**base,"action":"approve"})["idea"]["test"]
            changed=ui.audience_decision({**base,"action":"angle","title":"After","angle":"Make the lead clear"})["idea"]
            self.assertNotIn("test",changed)
            self.assertEqual(changed["audience_angles"][0]["previous_test"],live)
            aside=ui.audience_decision({**base,"action":"aside","reason":"Check jury criteria"})["idea"]
            self.assertEqual(aside["status"],"set_aside")
            restored=ui.audience_decision({**base,"action":"restore"})["idea"]
            self.assertEqual(restored["status"],"ready")
            self.assertEqual(workflow.status(root,"V08")[0]["reading"]["test"],self.test)


if __name__ == "__main__":
    unittest.main()
