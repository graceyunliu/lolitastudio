#!/usr/bin/env python3
"""Central repository and knowledge-shape policy for Studio."""
from __future__ import annotations

import argparse
import ast
import pathlib
import re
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


def missing_seat_reads(root: pathlib.Path) -> list[dict]:
    """Check explicit per-step read contracts declared on the cards and gate table."""
    config = _yaml(root / "pipeline/rules/knowledge-packs.yaml").get("packs") or {}

    def supplied(pack, condition, seen=()):
        if pack in seen or pack not in config:
            return set()
        row = config[pack]
        paths = {value for key in ("required", "by_need", "project_inputs") for value in row.get(key) or []}
        paths.update((row.get("conditional") or {}).get(condition, []))
        for rule in row.get("when") or []:
            trigger = rule.get("trigger") or {}
            if len(trigger) == 1 and condition == "=".join(str(v) for v in next(iter(trigger.items()))):
                paths.update(rule.get("files") or [])
        if row.get("extends"):
            paths.update(supplied(row["extends"], condition, (*seen, pack)))
        return paths

    cards = sorted((root / "pipeline/team/cards").glob("*.md"))
    gate = root / "pipeline/team/production-gate-reads.md"
    pattern = re.compile(r"<!-- pack-read ([\w,]+) (\S+)(?: when=(\S+))? -->")
    out = []
    for file in [*cards, gate]:
        if not file.is_file():
            continue
        for no, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            if "<!-- pack-read" not in line:
                continue
            match = pattern.search(line)
            if not match:
                out.append({"file": str(file.relative_to(root)), "line": no, "pack": "invalid read declaration", "source": line.strip()})
                continue
            packs, source, condition = match.groups()
            for pack in packs.split(","):
                paths = supplied(pack, condition)
                if source not in paths and not any(path.endswith("/") and source.startswith(path) for path in paths):
                    out.append({"file": str(file.relative_to(root)), "line": no, "pack": pack, "source": source})
    return out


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
        for value in paths + list((row or {}).get("by_need") or []):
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
    for miss in missing_seat_reads(root):
        findings.append(Finding("knowledge.seat_read", f"{miss['file']}:{miss['line']}",
                                f"{miss['pack']} does not supply {miss['source']}",
                                "supply the source by need or declare the correct condition"))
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
    required_sections = list(cfg.get("required_sections") or [])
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
        text = path.read_text(encoding="utf-8")
        missing_sections = [name for name in required_sections if not re.search(
            rf"(?im)^(?:#{{1,6}}\s+|\*\*){re.escape(str(name))}(?:\s*\*\*\s*:|\*\*|\s*:|\s*$)", text)]
        if missing_sections:
            findings.append(Finding("concept.required_sections", rel, "missing sections: " + ", ".join(missing_sections),
                                    "add the agreed human-readable sections; do not invent evidence to fill them"))
    return findings


def knowledge_lifecycle(root: pathlib.Path, policy: dict) -> list[Finding]:
    cfg = policy.get("lifecycle") or {}
    relative = str(cfg.get("registry") or "pipeline/rules/knowledge-lifecycle.yaml")
    path = root / relative
    if not path.is_file():
        return [Finding("lifecycle.registry_exists", relative, "knowledge lifecycle registry is missing", "restore the canonical lifecycle registry")]
    data = _yaml(path)
    records = data.get("records") or []
    findings, seen = [], set()
    expected = int(cfg.get("pilot_count") or 0)
    statuses = set(cfg.get("statuses") or [])
    kinds = set(cfg.get("enforcement_kinds") or [])
    refs = cfg.get("check_refs") or {}
    if expected and len(records) != expected:
        findings.append(Finding("lifecycle.pilot_count", relative, f"pilot has {len(records)} records, expected {expected}", "review and restore the approved pilot inventory"))
    lesson_ids = {str(row.get("id")) for row in (_yaml(root / "pipeline/rules/lessons.yaml").get("lessons") or [])} if (root / "pipeline/rules/lessons.yaml").is_file() else set()
    for index, row in enumerate(records, 1):
        record_id = str(row.get("id") or "")
        label = f"{relative}#{record_id or index}"
        if not record_id or record_id in seen:
            findings.append(Finding("lifecycle.unique_id", label, "record id is missing or duplicated", "give every lifecycle record one stable id"))
        seen.add(record_id)
        target = str(row.get("target") or "")
        item = str(row.get("item") or "")
        if not target or not (root / target).is_file():
            findings.append(Finding("lifecycle.target_exists", label, f"target does not exist: {target!r}", "point at an existing canonical lesson or KB file"))
        if target == "pipeline/rules/lessons.yaml" and item not in lesson_ids:
            findings.append(Finding("lifecycle.lesson_exists", label, f"lesson does not exist: {item!r}", "name an id in lessons.yaml"))
        if row.get("status") not in statuses:
            findings.append(Finding("lifecycle.status", label, f"unknown status: {row.get('status')!r}", "use one of the configured lifecycle statuses"))
        enforcement = row.get("enforced_by") or {}
        kind = enforcement.get("kind")
        if kind not in kinds:
            findings.append(Finding("lifecycle.enforcement_kind", label, f"unknown enforcement kind: {kind!r}", "classify the item as check or judgment"))
        if kind == "check" and enforcement.get("ref") not in refs:
            findings.append(Finding("lifecycle.check_ref", label, f"unknown check reference: {enforcement.get('ref')!r}", "name a check declared in repository-policy.yaml"))
        if kind == "check" and row.get("status") == "core" and not str(row.get("human_facing_reason") or "").strip():
            findings.append(Finding("lifecycle.checked_core", label, "a mechanically enforced rule occupies core without a human-facing reason", "move it to library or explain why people still need it in every task"))
        evidence = row.get("evidence") or {}
        if not isinstance(evidence.get("projects", []), list) or any(not isinstance(evidence.get(key, 0), int) or evidence.get(key, 0) < 0 for key in ("approved_uses", "rejected_uses")):
            findings.append(Finding("lifecycle.evidence_shape", label, "evidence counts or projects have the wrong shape", "use a project list and non-negative integer use counts"))
        if not row.get("owners") or not row.get("reviewed_at"):
            findings.append(Finding("lifecycle.ownership", label, "owners or reviewed_at is missing", "name an accountable owner and review date"))
    return findings


def report_only_inventory(root: pathlib.Path, policy: dict) -> list[Finding]:
    findings = []
    roots = set()
    for section in (policy.get("report_only") or {}).values():
        roots.update(section.get("roots") or [])
    secret_hits, write_hits = [], []
    config_module = str((policy.get("boundaries") or {}).get("config_module") or "")
    for base in sorted(roots):
        for path in (root / base).rglob("*.py") if (root / base).is_dir() else []:
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except (SyntaxError, UnicodeDecodeError):
                continue
            for node in ast.walk(tree):
                relative = _relative(root, path)
                if relative != config_module and isinstance(node, ast.Subscript) and isinstance(node.value, ast.Attribute) and node.value.attr == "environ":
                    secret_hits.append(f"{_relative(root, path)}:{node.lineno}")
                if isinstance(node, ast.Call):
                    name = ""
                    if isinstance(node.func, ast.Name):
                        name = node.func.id
                    elif isinstance(node.func, ast.Attribute):
                        name = node.func.attr
                    if relative != config_module and (name in ("getenv", "load_dotenv") or (name == "get" and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Attribute) and node.func.value.attr == "environ")):
                        secret_hits.append(f"{_relative(root, path)}:{node.lineno}")
                    if name == "open":
                        mode = node.args[1].value if len(node.args) > 1 and isinstance(node.args[1], ast.Constant) else next((kw.value.value for kw in node.keywords if kw.arg == "mode" and isinstance(kw.value, ast.Constant)), "r")
                        if any(flag in str(mode) for flag in "wax+"):
                            write_hits.append(f"{_relative(root, path)}:{node.lineno}")
    if secret_hits:
        findings.append(Finding("boundary.secret_access", "pipeline/bin", f"{len(secret_hits)} configuration reads bypass studio_config; examples: {', '.join(secret_hits[:4])}", "use studio_config.get, present, snapshot, prefixed or with_values"))
    inventory_path = root / str((policy.get("boundaries") or {}).get("write_inventory") or "pipeline/rules/write-boundaries.yaml")
    inventory = (_yaml(inventory_path).get("legacy_direct_writes") or {}) if inventory_path.is_file() else {}
    counts = {}
    for hit in write_hits:
        name = hit.rsplit(":", 1)[0]
        counts[name] = counts.get(name, 0) + 1
    for name, count in sorted(counts.items()):
        allowed = int((inventory.get(name) or {}).get("max") or -1)
        if allowed < count:
            findings.append(Finding("boundary.unclassified_write", name, f"{count} direct writes exceed the classified ceiling {allowed}", "use a studio_files adapter or classify the existing specialist write before merging"))
    for name in inventory:
        if not (root / name).is_file():
            findings.append(Finding("boundary.stale_inventory", name, "write-boundary inventory points to a missing module", "remove the stale entry or restore the module"))
    return findings


# ---- Code rules (Dec 16, Grace: "add lint tests or deterministic rules for whatever is possible") --------------------
# Each rule below is a correction that was made by hand at least once. Every message names the fix, because the message
# is what the next agent reads.

def _python_files(root: pathlib.Path, roots) -> list[pathlib.Path]:
    out = []
    for base in roots or []:
        folder = root / base
        if folder.is_file():
            out.append(folder)
        elif folder.is_dir():
            out.extend(p for p in sorted(folder.rglob("*.py")) if "python3" not in p.as_posix() and "ffmpeg-skill" not in p.as_posix())
    return out


def code_lint(root: pathlib.Path, policy: dict) -> list[Finding]:
    """Syntax, imports nothing uses, and f-strings with nothing to fill in. No third-party linter needed."""
    findings = []
    for path in _python_files(root, (policy.get("code") or {}).get("lint_roots")):
        relative = _relative(root, path)
        text = path.read_text(encoding="utf-8")
        try:
            tree = ast.parse(text)
        except SyntaxError as exc:
            findings.append(Finding("code.syntax", f"{relative}:{exc.lineno}", f"the file does not parse ({exc.msg})",
                                    "fix the syntax error; Studio cannot import this module"))
            continue
        lines = text.splitlines()
        used = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
        exported = set()
        for node in ast.walk(tree):                     # names listed in __all__ count as used
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
                exported.update(c.value for c in ast.walk(node.value) if isinstance(c, ast.Constant) and isinstance(c.value, str))
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Import, ast.ImportFrom)) or "noqa" in lines[node.lineno - 1]:
                continue
            if isinstance(node, ast.ImportFrom) and node.module == "__future__":
                continue
            for alias in node.names:
                bound = (alias.asname or alias.name).split(".")[0]
                if alias.name != "*" and bound not in used and bound not in exported:
                    findings.append(Finding("code.unused_import", f"{relative}:{node.lineno}", f"'{bound}' is imported and never used",
                                            "delete the import; if it is there for its side effect, say so on the line with '# noqa: F401 (why)'"))
        specs = {id(node.format_spec) for node in ast.walk(tree) if isinstance(node, ast.FormattedValue) and node.format_spec is not None}
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr) and id(node) not in specs and not any(isinstance(v, ast.FormattedValue) for v in node.values):
                findings.append(Finding("code.fstring_without_fields", f"{relative}:{node.lineno}", "an f-string has nothing to fill in",
                                        "drop the f prefix, or put the missing {value} in (a forgotten value prints as plain text)"))
    return findings


def token_redirects(root: pathlib.Path, policy: dict) -> list[Finding]:
    """A token set through headers= follows a redirect to another host (Dec 16: the GitHub token reached the artifact
    storage host). urllib requests must set it as an unredirected header unless the module is listed with a reason."""
    rule = (policy.get("code") or {}).get("token_headers") or {}
    allowed = set((rule.get("allowed") or {}).keys())
    findings = []
    for path in _python_files(root, rule.get("roots")):
        relative = _relative(root, path)
        if relative in allowed:
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            hit = False
            if isinstance(node, ast.Dict):              # {"Authorization": ...} in a headers dict
                hit = any(isinstance(k, ast.Constant) and str(k.value).lower() == "authorization" for k in node.keys)
            elif isinstance(node, ast.Assign):          # headers["Authorization"] = ...
                hit = any(isinstance(t, ast.Subscript) and isinstance(getattr(t, "slice", None), ast.Constant)
                          and str(t.slice.value).lower() == "authorization" for t in node.targets)
            if hit:
                findings.append(Finding("code.token_follows_redirect", f"{relative}:{node.lineno}",
                                        "an Authorization header set this way is copied onto redirects to other hosts",
                                        "use request.add_unredirected_header('Authorization', ...); if the service redirects within its own host and "
                                        "needs the token there, list the module under code.token_headers.allowed in repository-policy.yaml with the reason"))
    return findings


def screen_routes(root: pathlib.Path, policy: dict) -> list[Finding]:
    """Every /api/... address a screen calls must exist in the server code, exactly or under a prefix the server matches."""
    rule = (policy.get("code") or {}).get("screen_routes") or {}
    known = set()
    for path in _python_files(root, rule.get("server_roots")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        known.update(node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.startswith("/api/"))
    prefixes = tuple(sorted(k for k in known if k.endswith("/")))
    findings = []
    for screen in rule.get("screens") or []:
        path = root / screen
        if not path.is_file():
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for route in re.findall(r"""["'`](/api/[A-Za-z0-9_/-]+)""", line):
                if route not in known and not route.startswith(prefixes) and route.rstrip("/") not in known:
                    findings.append(Finding("code.screen_calls_missing_route", f"{screen}:{number}", f"the screen calls {route}, which the server does not answer",
                                            "add the route to the server, or fix the address on the screen (a button wired to it does nothing)"))
    return findings


def env_file_access(root: pathlib.Path, policy: dict) -> list[Finding]:
    """Only the listed modules may name the secrets file. A new module that reads or writes .env by itself fails."""
    rule = (policy.get("code") or {}).get("env_file") or {}
    allowed = set(rule.get("allowed") or [])
    findings = []
    for path in _python_files(root, rule.get("roots")):
        relative = _relative(root, path)
        if relative in allowed:
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and node.value == ".env":
                findings.append(Finding("boundary.env_file", f"{relative}:{node.lineno}", "this module names the secrets file .env itself",
                                        "read settings through lgc.env() or studio_config; save a key through an existing saver (audience.save_key is the "
                                        "pattern: check first, write atomically). Add the module to code.env_file.allowed only with Grace's yes"))
                break
    return findings


def scan(root: pathlib.Path = ROOT) -> list[Finding]:
    policy_path = root / "pipeline/rules/repository-policy.yaml"
    if not policy_path.is_file():
        return [Finding("repository.policy_exists", "pipeline/rules/repository-policy.yaml", "central policy file is missing", "restore the canonical policy file")]
    policy = _yaml(policy_path)
    return alternate_sources(root) + knowledge_links(root, policy) + concept_cards(root, policy) + knowledge_lifecycle(root, policy) + report_only_inventory(root, policy)\
        + code_lint(root, policy) + token_redirects(root, policy) + screen_routes(root, policy) + env_file_access(root, policy)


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
