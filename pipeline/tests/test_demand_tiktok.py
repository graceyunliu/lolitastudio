"""Verify the capped collection worker with an Apify stand-in."""
import datetime as dt
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import audience_jobs
import demand_studies
import demand_tiktok


def post(number, date="2026-11-24T00:00:00Z"):
    return {"webVideoUrl": f"https://www.tiktok.com/@creator/video/{number}",
            "authorMeta": {"id": str(number)}, "createTimeISO": date, "text": "A drama clip."}


class FakeApify:
    def __init__(self):
        self.starts = []
        self.outcomes = {"run1": "SUCCEEDED", "run2": "SUCCEEDED", "run3": "FAILED"}

    def start(self, actor, body, cap, amount):
        self.starts.append((actor, body, cap, amount))
        return f"run{len(self.starts)}"

    def poll(self, run_id):
        return {"status": self.outcomes[run_id], "usageTotalUsd": ".12", "defaultDatasetId": run_id}

    def items(self, dataset, cap):
        if dataset == "run1":
            return [post(101), post(102), post(103), post(101), post(104, "2026-01-01T00:00:00Z")]
        if dataset == "run3":
            return []
        return [{"uid": "reader", "text": "More scenes like this @viewer", "diggCount": 5},
                {"uid": "second", "text": "Reply", "isReply": True}]


class CollectionTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.study = demand_studies.create_study(self.root, "C-drama rivals")
        self.plan = {"days": 30, "searches": {"tiktok": ["C-drama rivalry"]},
                     "questions": ["More rivals?"], "comment_posts_per_platform": 2, "comments_per_post": 10}
        demand_studies.save_plan(self.root, self.study["id"], 0, self.plan)
        self.limits = {"monthlyUsageCycle": {"endAt": "2026-12-29T00:00:00Z"},
                       "limits": {"maxMonthlyUsageUsd": 5}, "current": {"monthlyUsageUsd": 0}}
        self.provider = FakeApify()

    def quote(self, discovery=".50"):
        return demand_tiktok.quote(self.root, self.study["id"], self.limits, discovery_usd=discovery,
                                   per_post_usd=".25", now=dt.datetime(2026, 12, 2, tzinfo=dt.timezone.utc))

    def assess(self, brief, posts):
        self.assertEqual(brief, "C-drama rivals")
        self.assertEqual([p["id"] for p in posts], ["tiktok-101", "tiktok-102", "tiktok-103"])
        return [{"post_id": row["id"], "status": "off_topic" if row["id"] == "tiktok-102" else "relevant"}
                for row in posts]

    def advance(self, job):
        return demand_tiktok.advance(self.root, job["id"], self.provider, self.assess)

    def test_quote_restart_resume_partial_and_shared_budget(self):
        job = self.quote()
        self.assertEqual(job["approved_usd"], "1.00")
        self.assertEqual(self.advance(job)["state"], "quoted")
        self.assertEqual(self.provider.starts, [])
        demand_tiktok.approve(self.root, job["id"], self.limits)
        with self.assertRaisesRegex(ValueError, "fresh quote"):
            demand_tiktok.approve(self.root, job["id"], self.limits)
        self.assertEqual(audience_jobs.credit(self.root, self.limits)["credit_usd"], "4.00")
        discovery = self.advance(job)
        self.assertEqual(discovery["runs"][0]["run_id"], "run1")
        self.assertEqual(self.provider.starts[0][1]["searchSection"], "/video")
        self.advance(job)
        self.assertEqual(len(self.provider.starts), 1)
        self.advance(job)
        self.advance(job)
        self.advance(job)
        self.advance(job)
        self.advance(job)
        final = self.advance(job)
        self.assertEqual(final["state"], "partial")
        self.assertEqual(final["coverage"]["tiktok"]["missing"], ["tiktok-103"])
        self.assertEqual([call[3] for call in self.provider.starts], ["0.50", "0.25", "0.25"])
        self.assertEqual([call[1]["postURLs"][0].rsplit("/", 1)[1] for call in self.provider.starts[1:]], ["101", "103"])
        sample = demand_studies.read_sample(self.root, self.study["id"], final["sample_id"])
        self.assertEqual(sample["comments"][0]["text"], "More scenes like this [someone]")
        self.assertEqual(len(sample["comments"]), 1)
        self.assertEqual(demand_tiktok.budget_used(self.root, job["reset_at"]), Decimal(".36"))

    def test_lost_start_response_does_not_start_again(self):
        job = self.quote()
        demand_tiktok.approve(self.root, job["id"], self.limits)
        with patch.object(self.provider, "start", side_effect=SystemExit):
            with self.assertRaises(SystemExit):
                self.advance(job)
        self.assertEqual(self.advance(job)["state"], "unconfirmed")
        self.assertEqual(self.provider.starts, [])
        self.assertEqual(demand_tiktok.budget_used(self.root, job["reset_at"]), Decimal("1.00"))
        other = self.quote()
        with self.assertRaisesRegex(ValueError, "reconciliation"):
            demand_tiktok.approve(self.root, other["id"], self.limits)
        with patch.object(self.provider, "matches_start", create=True, return_value=False):
            with self.assertRaisesRegex(ValueError, "does not match"):
                demand_tiktok.reconcile_run(self.root, job["id"], "run1", self.provider)
        with patch.object(self.provider, "matches_start", create=True, return_value=True):
            attached = demand_tiktok.reconcile_run(self.root, job["id"], "run1", self.provider)
        self.assertEqual(attached["runs"][0]["run_id"], "run1")
        self.advance(job)
        self.assertEqual(self.provider.starts, [])

    def test_empty_instagram_discovery_preserves_tiktok_comments(self):
        plan = {**self.plan, "searches": {**self.plan["searches"], "instagram": ["#cdrama"]},
                "comment_posts_per_platform": 1}
        demand_studies.save_plan(self.root, self.study["id"], 1, plan)
        job = self.quote()
        demand_tiktok.approve(self.root, job["id"], self.limits)
        self.provider.outcomes["run3"] = "SUCCEEDED"
        with patch.object(self.provider, "items", side_effect=[
            [{"url": "https://www.instagram.com/reel/old/", "timestamp": "2026-01-01T00:00:00Z"}],
            [post(101)],
            [{"uid": "reader", "text": "More of this", "diggCount": 5}],
        ]):
            result = demand_tiktok.work(
                self.root, job["id"], self.provider,
                lambda brief, posts: [{"post_id": row["id"], "status": "relevant"} for row in posts])
        self.assertEqual([call[0] for call in self.provider.starts],
                         [demand_tiktok.IG_DISCOVERY, demand_tiktok.DISCOVERY, audience_jobs.ACTOR])
        self.assertEqual(result["state"], "partial")
        self.assertEqual(result["coverage"]["instagram"]["missing"], ["no usable posts in the selected date range"])
        self.assertEqual(result["coverage"]["tiktok"]["comments"], 1)

    def test_empty_comment_result_falls_back_within_approved_budget(self):
        plan = {**self.plan, "comment_posts_per_platform": 1}
        demand_studies.save_plan(self.root, self.study["id"], 1, plan)
        job = self.quote()
        demand_tiktok.approve(self.root, job["id"], self.limits)
        self.provider.outcomes["run3"] = "SUCCEEDED"
        discovered = [{**post(101), "commentCount": 20}, {**post(102), "commentCount": 10}]
        with patch.object(self.provider, "items", side_effect=[
            discovered, [], [{"uid": "reader", "text": "Make another one", "diggCount": 3}],
        ]):
            result = demand_tiktok.work(
                self.root, job["id"], self.provider,
                lambda brief, posts: [{"post_id": row["id"], "status": "relevant"} for row in posts])
        self.assertEqual([call[1]["postURLs"][0].rsplit("/", 1)[1]
                          for call in self.provider.starts[1:]], ["101", "102"])
        self.assertEqual(result["state"], "ready")
        self.assertEqual(result["coverage"]["tiktok"]["comments"], 1)

    def test_unaffordable_and_stale_quotes_cannot_start(self):
        with self.assertRaisesRegex(ValueError, "exceed"):
            self.quote("5.00")
        job = self.quote()
        demand_studies.save_plan(self.root, self.study["id"], 1, {**self.plan, "days": 90})
        with self.assertRaisesRegex(ValueError, "fresh quote"):
            demand_tiktok.approve(self.root, job["id"], self.limits)
        self.assertEqual(self.provider.starts, [])

    def test_expired_budget_cycle_cannot_start_an_approved_quote(self):
        self.limits["monthlyUsageCycle"]["endAt"] = "2020-01-01T00:00:00Z"
        job = self.quote()
        demand_tiktok.approve(self.root, job["id"], self.limits)
        self.assertEqual(self.advance(job)["state"], "stale")
        self.assertEqual(self.provider.starts, [])

    def test_legacy_approval_shares_the_active_collection_reservation(self):
        job = self.quote()
        demand_tiktok.approve(self.root, job["id"], self.limits)
        idea = {"id": "V01"}
        with patch.object(audience_jobs.audience, "apify_limits", return_value=self.limits):
            estimate = audience_jobs.estimate(self.root, idea, {
                "post_url": "https://www.tiktok.com/@creator/video/999",
                "post_why": "What are viewers asking for?"}, "fixture")
            with self.assertRaisesRegex(ValueError, "Demand Research collection"):
                audience_jobs.approve(self.root, idea, estimate, "fixture")
        self.assertEqual(audience_jobs.all_jobs(self.root), [])

    def test_worker_keeps_discovery_if_relevance_could_not_be_confirmed(self):
        job = self.quote()
        demand_tiktok.approve(self.root, job["id"], self.limits)
        with patch.object(demand_tiktok.demand_anthropic, "request",
                          side_effect=demand_tiktok.demand_anthropic.RequestError("timeout", unconfirmed=True)) as request:
            result = demand_tiktok.work(
                self.root, job["id"], self.provider,
                lambda brief, posts: demand_tiktok.assess_relevance(self.root, "fixture", brief, posts))
        self.assertEqual(len(self.provider.starts), 1)
        request.assert_called_once()
        supplied = request.call_args.kwargs["input_data"]
        self.assertEqual([p["post_id"] for p in supplied["posts"]], ["tiktok-101", "tiktok-102", "tiktok-103"])
        self.assertTrue(all(set(p) == {"post_id", "caption"} for p in supplied["posts"]))
        self.assertEqual(result["state"], "partial")
        self.assertEqual(result["coverage"]["tiktok"]["missing"], ["relevance assessment"])

    def test_timed_out_discovery_keeps_dataset_rows_and_continues(self):
        job = self.quote()
        demand_tiktok.approve(self.root, job["id"], self.limits)
        self.provider.outcomes["run1"] = "TIMED-OUT"
        final = demand_tiktok.work(self.root, job["id"], self.provider, self.assess)
        self.assertEqual(final["state"], "partial")
        self.assertEqual(len(final["posts"]), 3)
        self.assertEqual(len(final["comments"]), 1)
        self.assertIn("discovery", final["coverage"]["tiktok"]["missing"])

    def test_empty_partial_discovery_can_be_reopened_without_another_start(self):
        job = self.quote()
        demand_tiktok.approve(self.root, job["id"], self.limits)
        self.provider.outcomes["run1"] = "TIMED-OUT"
        with patch.object(self.provider, "items", return_value=[]):
            partial = demand_tiktok.work(self.root, job["id"], self.provider, self.assess)
        self.assertEqual(partial["state"], "partial")
        self.assertEqual(len(self.provider.starts), 1)
        self.assertEqual(partial["posts"], [])
        recovered = demand_tiktok.recover_discovery(self.root, job["id"], self.limits)
        self.assertEqual(recovered["runs"][0]["run_id"], "run1")
        final = demand_tiktok.work(self.root, job["id"], self.provider, self.assess)
        self.assertEqual(len(final["posts"]), 3)
        self.assertEqual(sum(call[0] == demand_tiktok.DISCOVERY for call in self.provider.starts), 1)

    def test_transport_sends_the_actor_cost_cap_and_filters_result_count(self):
        transport = demand_tiktok.Apify("fixture-key")
        with patch.object(audience_jobs, "request_json", side_effect=[{"data": {"id": "run1"}}, []]) as request:
            self.assertEqual(transport.start(demand_tiktok.DISCOVERY, {"searchQueries": ["cdrama"]}, 5, "0.50"), "run1")
            self.assertEqual(transport.items("dataset1", 5), [])
        start, dataset = [urlsplit(call.args[0]) for call in request.call_args_list]
        self.assertEqual(start.hostname, "api.apify.com")
        self.assertEqual(parse_qs(start.query)["maxTotalChargeUsd"], ["0.50"])
        self.assertNotIn("maxItems", parse_qs(start.query))
        self.assertEqual(parse_qs(dataset.query), {"limit": ["5"]})
        self.assertNotIn("fixture-key", start.geturl())


if __name__ == "__main__":
    unittest.main()
