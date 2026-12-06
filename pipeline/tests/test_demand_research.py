"""Use synthetic samples to check Demand Research without either provider."""
import io
import json
import os
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import demand_research as demand
import demand_anthropic
import demand_studies


def post(id, creator, platform="tiktok", comments=None):
    row = {"id": id, "creator": creator, "platform": platform, "url": f"https://example.invalid/{id}"}
    if comments is not None:
        row["metrics"] = {"comments": comments}
    return row


def comment(id, post_id, text, likes=0, region=None):
    return {"id": id, "post_id": post_id, "text": text, "likes": likes, "region": region}


def cite(row, role="request"):
    return {"post_id": row["post_id"], "comment_id": row["id"], "quote": row["text"], "comment_role": role}


class DemandResearchTests(unittest.TestCase):
    def setUp(self):
        self.ask = comment("a", "1", "Please make more stories about female rivals.", 4, "US")
        self.ask_again = comment("b", "1", "I'd watch another short with these two rivals.", 3)
        self.answer = comment("c", "2", "The series is already on a streaming service.", 20)
        self.other_post = comment("d", "2", "More rivals becoming friends, please.", 6)
        self.sample = {"id": "one-study-sample", "posts": [post("1", "first"), post("2", "second")],
                       "comments": [self.ask, self.ask_again, self.answer, self.other_post],
                       "questions": ["Do fans want more stories about rivals?", "Are they interested in visiting the location?"],
                       "coverage": {"tiktok": {"posts": 2}, "instagram": {"status": "unavailable"}}}

    def test_only_relevant_posts_get_in_and_creators_are_diversified(self):
        posts = [post("1", "first"), post("2", "first"), post("3", "second"), post("4", "third"),
                 post("5", "fourth"), post("6", "fifth", "instagram"), post("7", "sixth")]
        assessments = [{"post_id": str(i), "status": "relevant"} for i in (1, 2, 3, 5, 6)]
        assessments.extend([{"post_id": "4", "status": "maybe", "reason": "Ambiguous caption."},
                            {"post_id": "5", "status": "off_topic", "reason": "Conflicting result."}])
        choice = demand.comment_selection(posts, assessments, {"tiktok": 2, "instagram": 0})
        self.assertEqual(choice["selected"], ["1", "3"])
        self.assertEqual({x["post_id"]: x["status"] for x in choice["excluded"]},
                         {"2": "relevant", "4": "maybe", "5": "unreviewed", "6": "relevant", "7": "unreviewed"})

    def test_comment_selection_skips_zero_and_ranks_by_available_comments(self):
        posts = [post("quiet", "first", comments=0), post("strong", "second", comments=227),
                 post("backup", "third", comments=11)]
        assessments = [{"post_id": row["id"], "status": "relevant"} for row in posts]
        choice = demand.comment_selection(posts, assessments, {"tiktok": 1, "instagram": 0})
        self.assertEqual(choice["selected"], ["strong"])
        self.assertEqual(choice["alternates"], ["backup"])
        reasons = {row["post_id"]: row["reason"] for row in choice["excluded"]}
        self.assertEqual(reasons["quiet"], "Post reports no public comments.")
        self.assertEqual(reasons["backup"], "Outside the comment sample limit.")

    def test_one_post_cannot_pass_as_recurring_and_an_answer_does_not_count(self):
        findings = [{"kind": "request", "claim": "Requests for rival stories", "evidence": [
            cite(self.ask), cite(self.ask_again), cite(self.answer, "answer"), cite(self.ask)]}]
        reply = {"findings": findings, "test": "Try a rivalry hook"}
        weak = demand.build_report(self.sample, reply)
        self.assertEqual(weak["findings"][0]["strength"], "limited")
        self.assertEqual(weak["findings"][0]["comments_by_post"], {"1": 2})
        self.assertEqual(weak["test"], "")
        findings[0]["evidence"].append(cite(self.other_post))
        recurring = demand.build_report(self.sample, reply)
        self.assertEqual(recurring["findings"][0]["strength"], "recurring")
        self.assertEqual(recurring["findings"][0]["comments_by_post"], {"1": 2, "2": 1})
        self.assertEqual(recurring["test"], "Try a rivalry hook")

    def test_rejects_wrong_post_unsaved_comment_and_made_up_quote(self):
        invalid = [{**cite(self.ask), "post_id": "2"}, {**cite(self.ask), "comment_id": "absent"},
                   {**cite(self.ask), "quote": "I bought a ticket to visit."}]
        for ref in invalid:
            with self.subTest(reference=ref):
                report = demand.build_report(self.sample, {
                    "findings": [{"kind": "reaction", "claim": "Interested in travel", "evidence": [ref]}],
                    "question_parts": [{"question": self.sample["questions"][1], "status": "answered",
                                        "answer": "Yes", "evidence": [ref]}]})
                self.assertEqual(report["findings"], [])
                self.assertTrue(all(x["status"] == "not_touched" for x in report["question_parts"]))

    def test_summary_survives_no_findings_and_exposes_partial_coverage(self):
        self.sample["comments"].append(comment("e", "2", "Trà đạo đúng nghĩa", 22))
        report = demand.build_report(self.sample, {"subject": "Rivalry clips", "tone": "Playful",
                                                 "glosses": {"e": "A literal tea ceremony"}})
        summary = report["summary"]
        self.assertEqual(report["sample_id"], self.sample["id"])
        self.assertEqual(summary["coverage"]["instagram"]["status"], "unavailable")
        self.assertEqual(summary["languages"], {"English": 4, "Vietnamese": 1})
        self.assertEqual(summary["reported_regions"], {"US": 1})
        self.assertEqual(summary["unknown_region_count"], 4)
        self.assertEqual(summary["most_liked"]["tiktok"][0]["gloss"], "A literal tea ceremony")
        self.assertEqual(report["question_parts"][0]["status"], "not_touched")


class StudyTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        study = demand_studies.create_study(self.root, "Explore a C-drama short about rivals.")
        self.id = study["id"]
        self.plan = {"days": 30, "searches": {"tiktok": ["cdrama", "女主宿敌"]}, "questions": ["More rival stories?"]}
        self.sample = {
            "posts": [{**post("1", "first"), "url": "https://www.tiktok.com/@creator/video/123?tracking=value"}],
            "comments": [{**comment("c", "1", "More rivals, please @viewer", 5), "uid": "private-author-id"}],
            "coverage": {"tiktok": {"posts": 1}},
        }

    def collect_fixture(self):
        plan = demand_studies.save_plan(self.root, self.id, 0, self.plan)
        return demand_studies.save_sample(self.root, self.id, plan["plan_revision"], self.sample)

    def test_reopen_and_follow_up_without_changing_the_sample(self):
        sample_id = self.collect_fixture()
        sample = demand_studies.read_sample(self.root, self.id, sample_id)
        self.assertEqual(sample["comments"][0]["text"], "More rivals, please [someone]")
        self.assertNotIn("uid", sample["comments"][0])
        self.assertNotIn("?", sample["posts"][0]["url"])
        first = demand_studies.save_reading(self.root, self.id, sample_id, "first", {"subject": "Rival stories"})
        second = demand_studies.save_reading(self.root, self.id, sample_id, "second", {}, question="What looks promising?")
        self.assertEqual(first["question_parts"][0]["question"], "More rival stories?")
        self.assertEqual(second["question_parts"][0]["question"], "What looks promising?")
        self.assertEqual(demand_studies.read_sample(self.root, self.id, sample_id), sample)
        reopened = demand_studies.link_idea(self.root, self.id, "V02", {"V02"})
        self.assertEqual(reopened["idea_id"], "V02")
        self.assertEqual(len(demand_studies.read_study(self.root, self.id)["reports"]), 2)
        self.assertFalse((self.root / "projects").exists())

    def test_stale_plan_does_not_replace_the_new_plan_or_old_evidence(self):
        sample_id = self.collect_fixture()
        new = demand_studies.save_plan(self.root, self.id, 1, {**self.plan, "days": 90})
        self.assertIsNone(new["current_sample"])
        self.assertEqual(new["plan_revision"], 2)
        with self.assertRaisesRegex(ValueError, "scope changed"):
            demand_studies.save_plan(self.root, self.id, 1, self.plan)
        with self.assertRaisesRegex(ValueError, "earlier research scope"):
            demand_studies.save_sample(self.root, self.id, 1, self.sample)
        self.assertEqual(demand_studies.read_sample(self.root, self.id, sample_id)["plan_revision"], 1)

    def test_concurrent_replay_writes_one_snapshot_and_one_report(self):
        sample_id = self.collect_fixture()

        def replay(_):
            again = demand_studies.save_sample(self.root, self.id, 1, self.sample)
            self.assertEqual(again, sample_id)
            return demand_studies.save_reading(self.root, self.id, again, "same-request", {"subject": "Rival stories"})

        with ThreadPoolExecutor(max_workers=2) as pool:
            left, right = pool.map(replay, [1, 2])
        self.assertEqual(left, right)
        saved = demand_studies.read_study(self.root, self.id)
        self.assertEqual(saved["samples"], [sample_id])
        self.assertEqual(saved["reports"], [left])
        with self.assertRaisesRegex(ValueError, "another reading"):
            demand_studies.save_reading(self.root, self.id, sample_id, "same-request", {}, question="Different")

    def test_scope_and_post_links_are_checked_before_storing_a_sample(self):
        demand_studies.save_plan(self.root, self.id, 0, {**self.plan, "comments_per_post": 1})
        wrong_url = {**self.sample["posts"][0], "url": "https://tiktok.com.example.invalid/post"}
        with self.assertRaisesRegex(ValueError, "unsupported post"):
            demand_studies.save_sample(self.root, self.id, 1, {**self.sample, "posts": [wrong_url]})
        extra = comment("extra", "1", "Second comment past the cap")
        with self.assertRaisesRegex(ValueError, "exceeds the approved scope"):
            demand_studies.save_sample(self.root, self.id, 1, {**self.sample, "comments": [*self.sample["comments"], extra]})
        self.assertEqual(demand_studies.read_study(self.root, self.id)["samples"], [])

    def test_fixture_run_reads_the_same_evidence_after_a_follow_up(self):
        sample_id = self.collect_fixture()
        calls = []

        def fake_research(data):
            calls.append(data)
            return {"model": "fixture", "request_id": f"msg-{len(calls)}", "stop_reason": "end_turn",
                    "usage": {"input_tokens": 123, "output_tokens": 37},
                    "reply": {"subject": "C-drama rivalry comments"}}

        first = demand_studies.run_reading(self.root, self.id, sample_id, "report", fake_research)
        follow_up = demand_studies.run_reading(self.root, self.id, sample_id, "followup", fake_research,
                                              question="Which trope gets requests?")
        duplicate = demand_studies.run_reading(self.root, self.id, sample_id, "followup", fake_research,
                                              question="Which trope gets requests?")
        self.assertEqual(first["state"], "ready")
        self.assertEqual(follow_up, duplicate)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0]["questions"], ["More rival stories?"])
        self.assertEqual(calls[1]["questions"], ["Which trope gets requests?"])
        self.assertEqual(calls[0]["comments"], calls[1]["comments"])
        saved = demand_studies.read_study(self.root, self.id)
        self.assertEqual([report["sample_id"] for report in saved["reports"]], [sample_id, sample_id])
        self.assertEqual(saved["reports"][0]["receipt"]["usage"]["input_tokens"], 123)

    def test_unconfirmed_analysis_is_saved_and_cannot_be_replayed(self):
        sample_id = self.collect_fixture()

        def unknown(_):
            raise demand_anthropic.RequestError("The call timed out", unconfirmed=True)

        def do_not_call(_):
            self.fail("An unconfirmed request was resent")

        failed = demand_studies.run_reading(self.root, self.id, sample_id, "request", unknown)
        self.assertEqual(failed["state"], "unconfirmed")
        self.assertEqual(demand_studies.run_reading(self.root, self.id, sample_id, "request", do_not_call), failed)
        self.assertIsNotNone(demand_studies.read_sample(self.root, self.id, sample_id))


class ResearchTransportTests(unittest.TestCase):
    def test_one_request_uses_isolated_key_and_keeps_usage(self):
        payload = {"model": "fixture-model", "input_data": {"question": "A test"},
                   "system": "Fixture instructions", "schema": {"type": "object"}, "max_tokens": 50}
        key = "sk-ant-local-fixture-1234"
        response = {"id": "msg_fixture", "model": "fixture-model", "stop_reason": "end_turn",
                    "usage": {"input_tokens": 35, "output_tokens": 9},
                    "content": [{"type": "text", "text": '{"subject":"Rivals"}'}]}
        with tempfile.TemporaryDirectory() as root, \
                patch.dict(os.environ, {"ANTHROPIC_API_KEY": "other-key"}), \
                patch.object(demand_anthropic, "build_opener") as opener:
            demand_anthropic.save_key(root, key)
            self.assertEqual(os.environ["ANTHROPIC_API_KEY"], "other-key")
            disk_key = Path(root) / "demand_research" / ".anthropic.key"
            self.assertEqual(disk_key.stat().st_mode & 0o777, 0o600)
            send = opener.return_value.open
            send.return_value = io.BytesIO(json.dumps(response).encode())
            result = demand_anthropic.request(root, **payload)
            sent = send.call_args.args[0]
            self.assertEqual(sent.get_header("X-api-key"), key)
            self.assertNotIn(key.encode(), sent.data)
            self.assertEqual(result["reply"], {"subject": "Rivals"})
            self.assertEqual(result["usage"]["output_tokens"], 9)
            self.assertNotIn(key, json.dumps(result))
            send.assert_called_once()
            send.side_effect = TimeoutError(key)
            with self.assertRaises(demand_anthropic.RequestError) as error:
                demand_anthropic.request(root, **payload)
            self.assertEqual(send.call_count, 2)
            self.assertTrue(error.exception.unconfirmed)
            self.assertNotIn(key, str(error.exception))


if __name__ == "__main__":
    unittest.main()
