#!/usr/bin/env python3
import importlib.util
import datetime as dt
import json
import pathlib
import shutil
import sys
import tempfile

import yaml


ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("knowledge_health", ROOT / "pipeline/tools/knowledge_health.py")
health = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = health
SPEC.loader.exec_module(health)
SERVICE_SPEC = importlib.util.spec_from_file_location("knowledge_health_service_fixture", ROOT / "pipeline/bin/knowledge_health_service.py")
service = importlib.util.module_from_spec(SERVICE_SPEC)
sys.modules[SERVICE_SPEC.name] = service
SERVICE_SPEC.loader.exec_module(service)


def write(root, relative, content):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content if isinstance(content, str) else yaml.safe_dump(content, sort_keys=False), encoding="utf-8")


def main():
    root = pathlib.Path(tempfile.mkdtemp(prefix="knowledge-health-"))
    try:
        write(root, "kb/story/used.md", "used")
        write(root, "kb/craft/unused.md", "same")
        write(root, "kb/shenmei/duplicate.md", "same")
        write(root, "pipeline/team/cards/showrunner.md", "core")
        write(root, "pipeline/rules/knowledge-packs.yaml", {"packs": {"source": {"required": ["pipeline/team/cards/showrunner.md"]}}})
        write(root, "pipeline/rules/repository-policy.yaml", {"knowledge": {"default_core_budget_bytes": 100}})
        write(root, "pipeline/rules/knowledge-lifecycle.yaml", {"records": [
            {"id": "used", "target": "kb/story/used.md", "status": "library", "evidence": {}},
            {"id": "stale", "target": "kb/craft/unused.md", "status": "core", "evidence": {}},
        ]})
        for project in ("one", "two"):
            write(root, f"pipeline/projects/{project}/learning/knowledge-feedback.jsonl", "\n".join([
                json.dumps({"at": "2026-12-05T00:00:00+00:00", "event": "selected", "sources": ["kb/story/used.md"]}),
                json.dumps({"at": "2026-12-06T00:00:00+00:00", "event": "survived", "sources": ["kb/story/used.md"]}),
                json.dumps({"event": "released", "sources": ["kb/craft/unused.md"]}),
            ]) + "\n")
        now = dt.datetime(2026, 12, 7, tzinfo=dt.timezone.utc)
        report = health.build(root, now=now)
        assert report["period_days"] == 7
        assert report["cadence"] == "Weekly"
        assert report["summary"] == {"library_files": 3, "used_files": 1, "unused_files": 2}
        assert "kb/craft/unused.md" in report["unused"]
        assert report["duplicates"] == [["kb/craft/unused.md", "kb/shenmei/duplicate.md"]]
        assert report["core_packs"][0]["bytes"] == 4 and not report["core_packs"][0]["over_budget"]
        proposals = {row["id"]: row["to"] for row in report["proposals"]}
        assert proposals == {"used": "core", "stale": "library"}
        write(root, "pipeline/projects/old/learning/knowledge-feedback.jsonl", json.dumps({"at": "2026-11-01T00:00:00+00:00", "event": "released", "sources": ["kb/craft/unused.md"]}) + "\n")
        assert "kb/craft/unused.md" in health.build(root, now=now)["unused"]
        service.ROOT, service.PIPE, service.CACHE, service._TOOL = root, root / "pipeline", root / "pipeline/reports/knowledge-health.json", health
        cached = service.report(force=True, now=now)
        assert service.CACHE.is_file() and service.compact(now=now)["summary"] == cached["summary"]
        assert service.compact(now=now)["next_at"].startswith("2026-12-14")
        assert service.compact(now=now)["cadence"] == "Weekly"
        assert service.report(now=now + dt.timedelta(days=6))["generated_at"] == cached["generated_at"]
        assert service.report(now=now + dt.timedelta(days=8))["generated_at"].startswith("2026-12-15")
        ui = (ROOT / "pipeline/bin/ui.html").read_text(encoding="utf-8")
        assert '${esc(cadence)} knowledge review' in ui and "Weekly knowledge review" not in ui
        text = health.markdown(report)
        assert "Read-only evidence" in text and "used: library → core" in text
        print("PASS: weekly knowledge health is read-only, attributable and reviewable")
    finally:
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
