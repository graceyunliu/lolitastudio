"""Exercise the live workspace routes on a disposable Studio with no provider calls."""
import datetime as dt
import json
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import demand_workspace as workspace
import ui

LIMITS = {"monthlyUsageCycle": {"endAt": "2099-01-01T00:00:00Z"},
          "limits": {"maxMonthlyUsageUsd": 5}, "current": {"monthlyUsageUsd": 0}}


class FixtureApify:
    def __init__(self):
        self.runs = {}

    def start(self, actor, body, cap, amount):
        key = "provider-" + str(len(self.runs))
        self.runs[key] = (actor, body)
        return key

    def poll(self, run_id):
        return {"status": "SUCCEEDED", "usageTotalUsd": "0.04", "defaultDatasetId": run_id}

    def items(self, dataset, cap):
        actor, body = self.runs[dataset]
        current = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)).isoformat()
        if actor == workspace.collection.DISCOVERY:
            return [{"webVideoUrl": "https://www.tiktok.com/@someone/video/123",
                     "authorMeta": {"id": "public-tiktok-creator"}, "createTimeISO": current,
                     "text": "Rival heroines"}]
        if actor == workspace.collection.IG_DISCOVERY:
            assert body["resultsType"] == "posts"
            assert body["directUrls"] == ["https://www.instagram.com/explore/tags/cdrama/"]
            return [{"url": "https://www.instagram.com/p/abc123/", "ownerId": "public-ig-creator",
                     "timestamp": current, "caption": "Rival women in C-dramas"}]
        if actor == workspace.collection.IG_COMMENTS:
            assert not body["includeNestedComments"]
            return [{"ownerId": "removed", "text": "Give us more rival heroines", "likesCount": 6}]
        return [{"uid": "also removed", "text": "More rivalry please", "diggCount": 5}]


class DemandWorkspaceTests(unittest.TestCase):
    def test_save_report_as_idea_reuses_an_idea_after_interrupted_link(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(ui, "IDEAS_FILE", str(Path(folder) / "ideas.yaml")):
            study_id = workspace.studies.create_study(folder, "Luna and Li Bai")["id"]
            body = {"study_id": study_id, "title": "Luna and Li Bai", "note": "Try their rivalry."}
            with self.assertRaisesRegex(ValueError, "Save a research report"):
                workspace.save_idea(folder, body, ui.idea_edit)
            self.assertEqual(ui.load_ideas(), [])
            with workspace.studies._locked_study(folder, study_id) as (path, study):
                study["reports"] = [{"request_id": "saved-report"}]
                workspace.studies._save(path / "study.json", study)
            with patch.object(workspace.studies, "_save", side_effect=OSError("Interrupted")), self.assertRaises(OSError):
                workspace.save_idea(folder, body, ui.idea_edit)
            new_idea, = ui.load_ideas()
            self.assertEqual(new_idea["status"], "idea")
            self.assertNotIn("project", new_idea)
            self.assertIsNone(workspace.studies.read_study(folder, study_id)["idea_id"])
            for _ in range(2):
                self.assertEqual(workspace.save_idea(folder, body, ui.idea_edit)["idea_id"], new_idea["id"])
            self.assertEqual(ui.load_ideas(), [new_idea])
            self.assertEqual(workspace.idea_reports(folder), {new_idea["id"]: study_id})

    def test_quick_search_keeps_character_names_and_drops_prompt_filler(self):
        plan = workspace._plan("A video about two Honor of Kings characters, Luna and Li Bai",
                               platforms=("tiktok", "instagram"))
        checks = plan["searches"]
        self.assertEqual(checks["tiktok"], ["Honor of Kings Luna Li Bai"])
        self.assertEqual(checks["instagram"], ["#luna", "#libai"])
        self.assertEqual(plan["posts_per_platform"], 15)
        self.assertEqual(plan["comment_posts_per_platform"], 2)
        self.assertEqual(workspace._plan("关于长风谣的短片")["searches"]["tiktok"], ["长风谣"])
        self.assertEqual(workspace._plan("Look at @example.account and #cdrama",
                                         platforms=("instagram",))["searches"]["instagram"],
                         ["@example.account", "#cdrama"])
        with tempfile.TemporaryDirectory() as folder, patch.object(workspace.demand_anthropic, "request") as paid:
            ready = workspace.action(folder, {"op": "create", "brief": "A film about Luna and Li Bai",
                                               "platform": "tiktok", "quick": True}, [], None)
            saved = workspace.studies.read_study(folder, ready["study_id"])
            self.assertEqual(saved["plan"]["searches"]["tiktok"], ["Luna and Li Bai"])
            self.assertEqual(saved["planning"]["state"], "fallback")
            paid.assert_not_called()

    def test_oversized_model_plan_keeps_selected_platform(self):
        with tempfile.TemporaryDirectory() as folder:
            study_id = workspace.studies.create_study(folder, "Honor of Kings, Luna and Li Bai")["id"]
            reply = {"questions": [f"Question {n}" for n in range(12)],
                     "tiktok": ["Luna and Li Bai"] * 9, "instagram": ["#honorofkings", "bad tag!"]}
            with patch.object(workspace.demand_anthropic, "request",
                              return_value={"reply": reply, "stop_reason": "end_turn"}):
                workspace._planning(folder, study_id, ("instagram",))
            saved = workspace.studies.read_study(folder, study_id)
            self.assertEqual(saved["planning"]["state"], "ready")
            self.assertEqual(saved["plan"]["searches"], {"instagram": ["#honorofkings"]})
            self.assertEqual(len(saved["plan"]["questions"]), 5)
            workspace.action(folder, {"op": "platform", "study_id": study_id, "platform": "both",
                                      "revision": saved["plan_revision"]}, [], None)
            self.assertEqual(set(workspace.studies.read_study(folder, study_id)["plan"]["searches"]),
                             {"instagram", "tiktok"})

    def test_incomplete_provider_response_uses_quick_plan_without_another_call(self):
        with tempfile.TemporaryDirectory() as folder:
            study_id = workspace.studies.create_study(folder, "A short about Luna and Li Bai")["id"]
            with patch.object(workspace.demand_anthropic, "request",
                              return_value={"reply": None, "stop_reason": "max_tokens"}) as request:
                workspace._planning(folder, study_id, ("tiktok",))
                request.assert_called_once()
            saved = workspace.studies.read_study(folder, study_id)
            self.assertEqual(saved["planning"]["provider_stop"], "max_tokens")
            self.assertEqual(saved["planning"]["state"], "fallback")
            self.assertEqual(set(saved["plan"]["searches"]), {"tiktok"})

    def test_full_flow_with_both_platforms_and_follow_up(self):
        def fake_request(_root, *, system, input_data, **_kwargs):
            if "Plan a small" in system:
                out = {"questions": ["Do fans request more rivalry stories?"], "tiktok": ["female rivals cdrama"],
                       "instagram": ["#cdrama"]}
            elif "Judge whether" in system:
                out = {"assessments": [{"post_id": row["post_id"], "status": "relevant", "reason": "Fits rivalry."}
                                       for row in input_data["posts"]]}
            else:
                self.assertEqual(len(input_data["comments"]), 2)
                out = {"subject": "Rival stories", "tone": "Curious", "findings": [], "glosses": {}, "test": "",
                       "question_parts": [{"question": q, "status": "not_touched"} for q in input_data["questions"]]}
            return {"model": "fixture-model", "request_id": "fixture", "reply": out,
                    "stop_reason": "end_turn", "usage": {"input_tokens": 20, "output_tokens": 10}}

        provider = FixtureApify()
        with tempfile.TemporaryDirectory() as folder, patch.object(ui.lgc, "ROOT", folder), \
                patch.object(ui.lgc, "env", return_value={"APIFY_TOKEN": "fixture"}), \
                patch.object(ui, "load_ideas", return_value=[{"id": "V02", "title": "Tang rivals"}]), \
                patch.object(workspace.audience, "apify_limits", return_value=LIMITS), \
                patch.object(workspace.collection, "Apify", return_value=provider), \
                patch.object(workspace.demand_anthropic, "request", side_effect=fake_request) as anthropic, \
                patch.object(workspace, "_background", side_effect=lambda key, fn: fn()):
            server = ThreadingHTTPServer(("127.0.0.1", 0), ui.H)
            base = f"http://127.0.0.1:{server.server_port}"
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                def api(args=None, study=None, origin=None):
                    path = "/api/demand-research" + ("?study=" + study if study else "")
                    request = Request(base + path, data=json.dumps(args).encode() if args else None,
                                      headers={"Content-Type": "application/json", **({"Origin": origin} if origin else {})})
                    with urlopen(request, timeout=5) as response:
                        return json.load(response)

                with urlopen(base + "/demand-research?project=missing") as page:
                    self.assertIn(b"<title>Demand Research", page.read())
                with self.assertRaises(HTTPError) as rejected:
                    api({"op": "create", "brief": "Bad origin"}, origin="https://example.org")
                self.assertEqual(rejected.exception.code, 403)
                self.assertTrue(api({"op": "key", "key": "sk-ant-fixture123456789"})["ok"])
                study = api({"op": "create", "brief": "Tang rivals", "idea_id": "V02"})["study_id"]
                api({"op": "plan", "study_id": study, "confirm": True})
                offer = api({"op": "quote", "study_id": study})["quote"]
                self.assertEqual(offer["platform_caps"], {"instagram": "1.50", "tiktok": "1.50"})
                self.assertEqual(offer["anthropic_output_tokens"], 4600)
                self.assertEqual(len(provider.runs), 0)
                payload = {"op": "approve", "study_id": study, "confirm": True,
                           "quote_id": offer["id"], "approved_usd": offer["approved_usd"]}
                api(payload)
                self.assertEqual(len(provider.runs), 4)
                recorded = api(study=study)
                self.assertEqual(recorded["study"]["idea_id"], "V02")
                self.assertEqual(recorded["collection"]["charged_usd"], "0.16")
                self.assertEqual(recorded["collection"]["state"], "ready")
                self.assertEqual(len(recorded["study"]["reports"]), 1)
                coverage = recorded["study"]["reports"][0]["summary"]["coverage"]
                self.assertEqual(coverage["tiktok"]["comments"], 1)
                self.assertEqual(coverage["instagram"]["known_creators"], 1)
                sample_id = recorded["study"]["current_sample"]
                self.assertEqual(len(recorded["sample"]["comments"]), 2)
                self.assertNotIn("also removed", json.dumps(recorded))
                followup = {"op": "analyze", "study_id": study, "sample_id": sample_id,
                            "question": "What else?", "request_id": "repeat-safe", "confirm": True}
                api(followup)
                api(followup)
                self.assertEqual(len(provider.runs), 4)
                self.assertEqual(anthropic.call_count, 4)
                self.assertEqual(len(api(study=study)["study"]["reports"]), 2)
                stale = api({"op": "quote", "study_id": study})["quote"]
                refine = {"op": "refine_search", "study_id": study, "focus": "rival heroines",
                          "revision": recorded["study"]["plan_revision"]}
                self.assertTrue(api(refine)["changed"])
                revised = api(study=study)
                self.assertEqual(revised["study"]["plan"]["searches"],
                                 {"instagram": ["#rivalheroines"], "tiktok": ["rival heroines"]})
                self.assertEqual(revised["study"]["plan"]["questions"], recorded["study"]["plan"]["questions"])
                self.assertEqual(revised["study"]["samples"], [sample_id])
                self.assertEqual(len(revised["study"]["reports"]), 2)
                self.assertIsNone(revised["study"]["current_sample"])
                with self.assertRaises(HTTPError):
                    api({**payload, "quote_id": stale["id"]})
                with self.assertRaises(HTTPError):
                    api(payload)
                api({**followup, "question": "Anything else in the earlier sample?", "request_id": "earlier"})
                self.assertEqual(len(provider.runs), 4)
                self.assertEqual(anthropic.call_count, 5)
            finally:
                server.shutdown()
                worker.join()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
