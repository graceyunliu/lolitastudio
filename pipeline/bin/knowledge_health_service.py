"""Weekly, cached access to the read-only knowledge-health report."""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PIPE = ROOT / "pipeline"
CACHE = PIPE / "reports" / "knowledge-health.json"
_TOOL = None


def _tool():
    """Load tools/knowledge_health.py on first use, not at import, so importing Studio never needs it."""
    global _TOOL
    if _TOOL is None:
        spec = importlib.util.spec_from_file_location("studio_knowledge_health_tool", PIPE / "tools" / "knowledge_health.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _TOOL = module
    return _TOOL


def _read_cache():
    try:
        with CACHE.open(encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def report(force=False, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    cached = _read_cache()
    generated = None
    if cached:
        try:
            generated = dt.datetime.fromisoformat(cached["generated_at"])
        except (KeyError, TypeError, ValueError):
            pass
    review_days = int((cached or {}).get("period_days") or 7)
    if force or not generated or now - generated >= dt.timedelta(days=review_days):
        if _TOOL is None and not (PIPE / "tools" / "knowledge_health.py").exists():
            # A folder without the tool (a test fixture, a slim copy) gets an empty report, never a crash.
            return {"generated_at": now.isoformat(timespec="seconds"), "summary": "Knowledge health tool not installed here.",
                    "proposals": [], "duplicates": [], "core_packs": []}
        cached = _tool().build(ROOT, now=now)
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        temp = CACHE.with_suffix(".json.part")
        with temp.open("w", encoding="utf-8") as handle:
            json.dump(cached, handle, ensure_ascii=False, indent=2)
        os.replace(temp, CACHE)
    return cached


def compact(now=None):
    data = report(now=now)
    generated = dt.datetime.fromisoformat(data["generated_at"])
    review_days = int(data.get("period_days") or 7)
    return {
        "generated_at": data["generated_at"],
        "next_at": (generated + dt.timedelta(days=review_days)).isoformat(timespec="seconds"),
        "cadence": data.get("cadence") or ("Weekly" if review_days == 7 else f"Every {review_days} days"),
        "summary": data["summary"],
        "proposal_count": len(data.get("proposals") or []),
        "duplicate_count": len(data.get("duplicates") or []),
        "over_budget_count": sum(1 for row in data.get("core_packs") or [] if row.get("over_budget")),
    }
