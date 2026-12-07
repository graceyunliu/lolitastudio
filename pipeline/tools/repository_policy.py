#!/usr/bin/env python3
"""Central repository and knowledge-shape policy for Studio."""
from __future__ import annotations

import argparse
import ast
import os
import pathlib
import sys
from dataclasses import dataclass

import yaml


ROOT = pathlib.Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Finding:
    code: str
    path: str
    message: str
    fix: str
    blocking: bool = True

    def line(self) -> str:
        level = "FAIL" if self.blocking else "REPORT"
        return f"{level} {self.code} {self.path}: {self.message} Fix: {self.fix}"


def _yaml(path: pathlib.Path):
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def _relative(root: pathlib.Path, path: pathlib.Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def alternate_sources(root: pathlib.Path) -> list[Finding]:
    findings = []
    for base in (root / "pipeline/bin", root / "pipeline/tests"):
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            name = path.name
            if path.is_file() and (".bak" in name or name.endswith((".new", ".orig"))):
                findings.append(Finding(
                    "repository.no_alternate_sources", _relative(root, path),
                    "alternate source files are searchable as if they were live code",
                    "recover the old version from git, or move this file under _to_delete/ outside live code",
                ))
    return findings


def knowledge_links(root: pathlib.Path, policy: dict) -> list[Finding]:
    findings = []
    packs_path = root / "pipeline/rules/knowledge-packs.yaml"
    caps_path = root / "pipeline/rules/capabilities.yaml"
    if not packs_path.is_file() or not caps_path.is_file():
        return [Finding("knowledge.registry_exists", "pipeline/rules", "capability or knowledge-pack registry is missing", "restore both canonical YAML registries")]
    packs = (_yaml(packs_path).get("packs") or {})
    caps = (_yaml(caps_path).get("capabilities") or {})
    budget = int(((policy.get("knowledge") or {}).get("default_core_budget_bytes")) or 0)

    def required(name: str, trail=()):
        if name not in packs:
            return []
        if name in trail:
            findings.append(Finding("knowledge.pack_cycle", f"pipeline/rules/knowledge-packs.yaml#{name}", "pack inheritance contains a cycle", "remove the extends cycle"))
            return []
        row = packs[name] or {}
        parent = required(row["extends"], trail + (name,)) if row.get("extends") else []
        return list(dict.fromkeys(parent + list(row.get("required") or [])))

    for name, row in packs.items():
        parent = (row or {}).get("extends")
        if parent and parent not in packs:
            findings.append(Finding("knowledge.pack_parent", f"pipeline/rules/knowledge-packs.yaml#{name}", f"extends unknown pack {parent}", "name an existing pack or remove extends"))
        paths = required(name)
        for value in paths:
            if not (root / value).exists():
                findings.append(Finding("knowledge.required_path", f"pipeline/rules/knowledge-packs.yaml#{name}", f"required path does not exist: {value}", "restore the path or remove it from the pack"))
        size = sum((root / value).stat().st_size for value in paths if (root / value).is_file())
        limit = int((row or {}).get("core_budget_bytes") or budget)
        if limit and size > limit:
            findings.append(Finding("knowledge.core_budget", f"pipeline/rules/knowledge-packs.yaml#{name}", f"core files total {size} bytes, above the {limit}-byte budget", "move relevant-only material to a library pack or raise a reviewed pack-specific budget"))
    for name, row in caps.items():
        pack = (row or {}).get("knowledge_pack")
        pack_map = (row or {}).get("knowledge_pack_by_model") or {}
        if pack_map:
            for model, mapped_pack in pack_map.items():
                if mapped_pack not in packs:
                    findings.append(Finding("knowledge.capability_pack", f"pipeline/rules/capabilities.yaml#{name}", f"model {model} names unknown pack {mapped_pack!r}", "name a pack defined in knowledge-packs.yaml"))
        elif not pack or pack not in packs:
            findings.append(Finding("knowledge.capability_pack", f"pipeline/rules/capabilities.yaml#{name}", f"knowledge_pack is missing or unknown: {pack!r}", "name a pack defined in knowledge-packs.yaml"))
    return findings


def _frontmatter(path: pathlib.Path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    return yaml.safe_load(text[4:end]) if end >= 0 else None


def concept_cards(root: pathlib.Path, policy: dict) -> list[Finding]:
    cfg = policy.get("concept_cards") or {}
    directory = root / str(cfg.get("directory") or "kb/story/concepts")
    required = list(cfg.get("required_fields") or [])
    expected_kind = cfg.get("kind")
    findings, seen = [], {}
    for path in sorted(directory.glob("*.md")) if directory.is_dir() else []:
        if path.name == "README.md":
            continue
        meta = _frontmatter(path)
        rel = _relative(root, path)
        if not isinstance(meta, dict):
            findings.append(Finding("concept.frontmatter", rel, "card has no YAML metadata block", "add YAML frontmatter with id, kind and origin"))
            continue
        missing = [key for key in required if not meta.get(key)]
        if missing:
            findings.append(Finding("concept.required_fields", rel, "missing metadata: " + ", ".join(missing), "add the required values to the card frontmatter"))
        card_id = str(meta.get("id") or "")
        if card_id and path.stem != card_id:
            findings.append(Finding("concept.filename_id", rel, f"id {card_id!r} does not match filename", "rename the file or use its filename stem as the id"))
        if card_id in seen:
            findings.append(Finding("concept.unique_id", rel, f"duplicate id {card_id!r}; first used by {seen[card_id]}", "give each concept card one stable unique id"))
        elif card_id:
            seen[card_id] = rel
        if expected_kind and meta.get("kind") != expected_kind:
            findings.append(Finding("concept.kind", rel, f"kind must be {expected_kind!r}", f"set kind: {expected_kind}"))
        if meta.get("origin") and not isinstance(meta.get("origin"), list):
            findings.append(Finding("concept.origin_shape", rel, "origin must be a YAML list", "write origin as a list of reusable tags"))
    return findings


def report_only_inventory(root: pathlib.Path, policy: dict) -> list[Finding]:
    findings = []
    roots = set()
    for section in (policy.get("report_only") or {}).values():
        roots.update(section.get("roots") or [])
    secret_hits, write_hits = [], []
    for base in sorted(roots):
        for path in (root / base).rglob("*.py") if (root / base).is_dir() else []:
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except (SyntaxError, UnicodeDecodeError):
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Attribute) and node.value.attr == "environ":
                    secret_hits.append(f"{_relative(root, path)}:{node.lineno}")
                if isinstance(node, ast.Call):
                    name = ""
                    if isinstance(node.func, ast.Name):
                        name = node.func.id
                    elif isinstance(node.func, ast.Attribute):
                        name = node.func.attr
                    if name in ("getenv", "load_dotenv") or (name == "get" and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Attribute) and node.func.value.attr == "environ"):
                        secret_hits.append(f"{_relative(root, path)}:{node.lineno}")
                    if name == "open":
                        mode = node.args[1].value if len(node.args) > 1 and isinstance(node.args[1], ast.Constant) else next((kw.value.value for kw in node.keywords if kw.arg == "mode" and isinstance(kw.value, ast.Constant)), "r")
                        if any(flag in str(mode) for flag in "wax+"):
                            write_hits.append(f"{_relative(root, path)}:{node.lineno}")
    if secret_hits:
        findings.append(Finding("report.secret_access", "pipeline/bin", f"{len(secret_hits)} direct environment/config reads; examples: {', '.join(secret_hits[:4])}", "route these through the future configuration boundary; report-only in Slice 3", False))
    if write_hits:
        findings.append(Finding("report.durable_writes", "pipeline/bin", f"{len(write_hits)} direct write-mode open calls; examples: {', '.join(write_hits[:4])}", "classify and migrate these to named write adapters; report-only in Slice 3", False))
    return findings


def scan(root: pathlib.Path = ROOT) -> list[Finding]:
    policy_path = root / "pipeline/rules/repository-policy.yaml"
    if not policy_path.is_file():
        return [Finding("repository.policy_exists", "pipeline/rules/repository-policy.yaml", "central policy file is missing", "restore the canonical policy file")]
    policy = _yaml(policy_path)
    return alternate_sources(root) + knowledge_links(root, policy) + concept_cards(root, policy) + report_only_inventory(root, policy)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=pathlib.Path, default=ROOT)
    args = parser.parse_args(argv)
    findings = scan(args.root.resolve())
    for finding in findings:
        print(finding.line())
    failed = sum(1 for finding in findings if finding.blocking)
    reports = len(findings) - failed
    print(f"Repository policy: {failed} blocking, {reports} report-only")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
