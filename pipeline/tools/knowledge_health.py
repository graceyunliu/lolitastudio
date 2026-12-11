#!/usr/bin/env python3
"""Read-only health report for Studio's creative knowledge."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys

import yaml


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline/bin"))
import knowledge_feedback  # noqa: E402
sys.path.insert(0, str(ROOT / "pipeline/tools"))
from repository_policy import missing_seat_reads  # noqa: E402


LIBRARY_ROOTS = ("kb/story", "kb/guzhuang", "kb/shenmei", "kb/craft")
REVIEW_DAYS = 7


def cadence_label(days: int) -> str:
    return "Weekly" if days == 7 else f"Every {days} days"


def _yaml(path: Path):
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def library_files(root: Path) -> list[str]:
    rows = []
    for relative in LIBRARY_ROOTS:
        base = root / relative
        if base.is_dir():
            rows.extend(path.relative_to(root).as_posix() for path in base.rglob("*.md") if not path.name.startswith("."))
    return sorted(set(rows))


def duplicate_groups(root: Path, paths: list[str]) -> list[list[str]]:
    groups = {}
    for relative in paths:
        text = (root / relative).read_text(encoding="utf-8").strip()
        if text:
            groups.setdefault(hashlib.sha256(text.encode()).hexdigest(), []).append(relative)
    return sorted((sorted(group) for group in groups.values() if len(group) > 1), key=lambda row: row[0])


EVIDENCE_PARTS = {"sources", "cards", "accounts", "prompts", "_to_delete"}   # kept as evidence on purpose, never loaded
GENERATED = {"kb/craft/techniques.md"}                                       # written from techniques.yaml, which a pack loads


def pack_paths(root: Path) -> set[str]:
    """Every path any pack names: required, conditional by module, and `when` triggers (a folder covers what is under it)."""
    out = set()
    for row in (_yaml(root / "pipeline/rules/knowledge-packs.yaml").get("packs") or {}).values():
        row = row or {}
        out.update(str(x) for key in ("required", "by_need") for x in row.get(key) or [])
        for files in (row.get("conditional") or {}).values():
            out.update(str(x) for x in files or [])
        for item in row.get("when") or []:
            out.update(str(x) for x in (item or {}).get("files") or [])
    return out


def unloaded(root: Path, paths: list[str]) -> list[str]:
    """AGE-415: library files no pack loads. A new file filed where nobody reads it shows up here."""
    named = pack_paths(root)
    rows = []
    for path in paths:
        parts = Path(path).parts
        if EVIDENCE_PARTS & set(parts) or parts[-1] == "README.md" or path in GENERATED:
            continue
        if path in named or any(n.endswith("/") and path.startswith(n) for n in named):
            continue
        rows.append(path)
    return rows


def core_packs(root: Path) -> list[dict]:
    config = _yaml(root / "pipeline/rules/knowledge-packs.yaml").get("packs") or {}
    default = int(((_yaml(root / "pipeline/rules/repository-policy.yaml").get("knowledge") or {}).get("default_core_budget_bytes")) or 0)

    def required(name, trail=()):
        if name in trail or name not in config:
            return []
        row = config[name] or {}
        inherited = required(row.get("extends"), trail + (name,)) if row.get("extends") else []
        return list(dict.fromkeys(inherited + list(row.get("required") or [])))

    rows = []
    for name, config_row in sorted(config.items()):
        paths = required(name)
        size = sum((root / path).stat().st_size for path in paths if (root / path).is_file())
        budget = int((config_row or {}).get("core_budget_bytes") or default)
        rows.append({"pack": name, "files": len(paths), "bytes": size, "budget_bytes": budget, "over_budget": bool(budget and size > budget)})
    return rows


def lifecycle_proposals(root: Path, evidence: dict[str, dict]) -> list[dict]:
    records = _yaml(root / "pipeline/rules/knowledge-lifecycle.yaml").get("records") or []
    proposals = []
    for row in records:
        source = str(row.get("target") or "")
        observed = evidence.get(source, {})
        approved = int(observed.get("released", 0) or observed.get("survived", 0))
        projects = observed.get("projects") or []
        if row.get("status") in ("candidate", "library") and approved >= 2 and len(projects) >= 2:
            proposals.append({"id": row.get("id"), "from": row.get("status"), "to": "core", "reason": f"survived approved production in {len(projects)} projects"})
        elif row.get("status") == "core" and not approved and not (row.get("evidence") or {}).get("approved_uses"):
            proposals.append({"id": row.get("id"), "from": "core", "to": "library", "reason": "no attributable approved use recorded; review before changing"})
    return proposals


def recent_evidence(root: Path, now: dt.datetime, days=REVIEW_DAYS) -> list[dict]:
    """Aggregate only attributable, dated events inside the review window."""
    cutoff = now - dt.timedelta(days=days)
    by_source = {}
    projects = root / "pipeline" / "projects"
    if projects.is_dir():
        for project in sorted(path for path in projects.iterdir() if path.is_dir()):
            for row in knowledge_feedback.events(str(project), str(root / "pipeline")):
                stamp = row.get("at")
                if not stamp:
                    continue
                try:
                    observed_at = dt.datetime.fromisoformat(stamp)
                    if observed_at.tzinfo is None:
                        observed_at = observed_at.replace(tzinfo=dt.timezone.utc)
                    if observed_at < cutoff or observed_at > now:
                        continue
                except (TypeError, ValueError):
                    continue
                for source in row.get("sources") or []:
                    item = by_source.setdefault(source, {"source": source, "projects": set(), "selected": 0, "survived": 0, "released": 0})
                    item["projects"].add(project.name)
                    if row.get("event") in ("selected", "survived", "released"):
                        item[row["event"]] += 1
    return [{**row, "projects": sorted(row["projects"])} for row in by_source.values()]


def build(root: Path = ROOT, now: dt.datetime | None = None) -> dict:
    now = now or dt.datetime.now(dt.timezone.utc)
    pipe = root / "pipeline"
    paths = library_files(root)
    usage_rows = recent_evidence(root, now, days=REVIEW_DAYS)
    evidence = {row["source"]: row for row in usage_rows}
    used = sorted(path for path in paths if path in evidence)
    return {
        "generated_at": now.isoformat(timespec="seconds"),
        "period_days": REVIEW_DAYS,
        "cadence": cadence_label(REVIEW_DAYS),
        "summary": {"library_files": len(paths), "used_files": len(used), "unused_files": len(paths) - len(used)},
        "used": [evidence[path] for path in used],
        "unused": [path for path in paths if path not in evidence],
        "duplicates": duplicate_groups(root, paths),
        "unloaded": unloaded(root, paths),
        "missing_seat_reads": missing_seat_reads(root),
        "core_packs": core_packs(root),
        "proposals": lifecycle_proposals(root, evidence),
        "note": "Read-only evidence. Every lifecycle change requires separate approval.",
    }


def markdown(report: dict) -> str:
    summary = report["summary"]
    lines = ["# Knowledge health", "", report["note"], "",
             f"- Library: {summary['library_files']} files", f"- Used: {summary['used_files']}", f"- Unused: {summary['unused_files']}", "",
             "## Core packs", "", "| Pack | Files | Size | Budget |", "| --- | ---: | ---: | ---: |"]
    for row in report["core_packs"]:
        lines.append(f"| {row['pack']} | {row['files']} | {row['bytes']} | {row['budget_bytes']} |")
    lines += ["", "## Proposed reviews", ""]
    lines += [f"- {row['id']}: {row['from']} → {row['to']} — {row['reason']}" for row in report["proposals"]] or ["- None."]
    lines += ["", "## Duplicate files", ""]
    lines += ["- " + ", ".join(group) for group in report["duplicates"]] or ["- None."]
    lines += ["", "## Files no pack loads", ""]
    lines += [f"- {path}" for path in report.get("unloaded", [])] or ["- None."]
    lines += ["", "## Required seat reads missing from their task packs", ""]
    lines += [f"- {row['file']}:{row['line']} · {row['pack']} · {row['source']}"
              for row in report.get("missing_seat_reads", [])] or ["- None."]
    lines += ["", "## Unused library files", ""]
    lines += [f"- {path}" for path in report["unused"]] or ["- None."]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    report = build(args.root.resolve())
    print(json.dumps(report, indent=2, ensure_ascii=False) if args.json else markdown(report), end="")
    return int(bool(report["missing_seat_reads"]))


if __name__ == "__main__":
    raise SystemExit(main())
