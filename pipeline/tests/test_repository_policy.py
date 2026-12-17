#!/usr/bin/env python3
import importlib.util
import os
import pathlib
import shutil
import sys
import tempfile

import yaml


ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("repository_policy", ROOT / "pipeline/tools/repository_policy.py")
policy = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = policy
SPEC.loader.exec_module(policy)


def write(root, relative, value):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(value, str):
        path.write_text(value, encoding="utf-8")
    else:
        path.write_text(yaml.safe_dump(value, sort_keys=False), encoding="utf-8")
    return path


def fixture():
    root = pathlib.Path(tempfile.mkdtemp(prefix="repository-policy-"))
    write(root, "pipeline/rules/repository-policy.yaml", {
        "knowledge": {"default_core_budget_bytes": 100},
        "lifecycle": {"registry": "pipeline/rules/knowledge-lifecycle.yaml", "pilot_count": 1,
                      "statuses": ["candidate", "library", "core", "retired"],
                      "enforcement_kinds": ["check", "judgment"], "check_refs": {"fixture.check": "pipeline/bin/example.py"}},
        "concept_cards": {"directory": "kb/story/concepts", "required_fields": ["id", "kind", "origin"], "kind": "story_concept",
                          "required_sections": ["Means", "Story uses", "How to shoot", "Seen in"]},
        "report_only": {"secret_access": {"roots": ["pipeline/bin"]}, "durable_writes": {"roots": ["pipeline/bin"]}},
        "boundaries": {"config_module": "pipeline/bin/studio_config.py", "write_inventory": "pipeline/rules/write-boundaries.yaml"},
    })
    write(root, "pipeline/rules/knowledge-packs.yaml", {"packs": {"base": {"required": ["kb/core.md"]}}})
    write(root, "pipeline/rules/capabilities.yaml", {"capabilities": {"make": {"knowledge_pack": "base"}}})
    write(root, "pipeline/rules/lessons.yaml", {"lessons": [{"id": "L001", "rule": "Fixture"}]})
    write(root, "pipeline/rules/knowledge-lifecycle.yaml", {"records": [{"id": "lesson:L001", "target": "pipeline/rules/lessons.yaml", "item": "L001",
        "status": "library", "enforced_by": {"kind": "check", "ref": "fixture.check"}, "owners": ["tester"],
        "evidence": {"projects": [], "approved_uses": 0, "rejected_uses": 0}, "reviewed_at": "2026-12-06"}]})
    write(root, "pipeline/rules/write-boundaries.yaml", {"legacy_direct_writes": {}})
    write(root, "pipeline/bin/studio_config.py", "import os\ndef get(k): return os.environ.get(k)\n")
    write(root, "kb/core.md", "core")
    write(root, "kb/story/concepts/oath.md", "---\nid: oath\nkind: story_concept\norigin: [myth]\n---\n# Oath\n\n**Means:** A vow.\n\n**Story uses**\n- Binding.\n\n**How to shoot**\n- Hold.\n\n**Seen in**\n- Fixture.\n")
    return root


def codes(root):
    return [row.code for row in policy.scan(root)]


def check_seat_reads():
    with tempfile.TemporaryDirectory() as directory:
        root = pathlib.Path(directory)
        write(root, "pipeline/rules/knowledge-packs.yaml", {"packs": {
            "shot_planning": {"required": ["kb/craft/composition.md"]},
            "edit_planning": {"by_need": ["kb/craft/techniques.yaml"]},
        }})
        card = write(root, "pipeline/team/cards/cinematographer.md",
                     "<!-- pack-read shot_planning kb/craft/composition.md -->\n"
                     "<!-- pack-read shot_planning kb/craft/techniques.yaml -->\n")
        misses = policy.missing_seat_reads(root)
        assert [(item["line"], item["pack"]) for item in misses] == [(2, "shot_planning")], misses
        card.write_text("<!-- pack-read edit_planning kb/craft/techniques.yaml -->\n")
        assert not policy.missing_seat_reads(root)


def check_code_rules():
    """Dec 16: each code rule fires on the mistake it was written for and stays quiet on the right form."""
    with tempfile.TemporaryDirectory() as directory:
        root = pathlib.Path(directory)
        rules = {"code": {"lint_roots": ["pipeline/bin"],
                          "token_headers": {"roots": ["pipeline/bin"], "allowed": {"pipeline/bin/apify.py": "same host"}},
                          "screen_routes": {"screens": ["pipeline/bin/ui.html"], "server_roots": ["pipeline/bin"]},
                          "env_file": {"roots": ["pipeline/bin"], "allowed": ["pipeline/bin/keys.py"]}}}
        write(root, "pipeline/bin/good.py", "import os  # noqa: F401 (side effect)\nimport re\nfrom urllib.request import Request\n"
              "def f(t):\n    r = Request('https://x')\n    r.add_unredirected_header('Authorization', t)\n    return re.sub('a', 'b', f'{t:>{4}}')\n"
              "ROUTES = ['/api/save', '/api/audience/']\n")
        write(root, "pipeline/bin/bad.py", "import json\nfrom urllib.request import Request\n"
              "def f(t):\n    h = {}\n    h['Authorization'] = t\n    open('.env')\n    return Request('https://x', headers={'authorization': t}), f'nothing here'\n")
        write(root, "pipeline/bin/broken.py", "def f(:\n")
        write(root, "pipeline/bin/apify.py", "H = {'Authorization': 'x'}\n")
        write(root, "pipeline/bin/keys.py", "P = '.env'\n")
        write(root, "pipeline/bin/ui.html", "api('/api/save'); api(\"/api/audience/open\"); api(`/api/gone`)\n")
        codes = lambda rows: sorted((f.code, f.path.rsplit("/", 1)[-1].split(":")[0]) for f in rows)
        assert codes(policy.code_lint(root, rules)) == [("code.fstring_without_fields", "bad.py"), ("code.syntax", "broken.py"),
                                                         ("code.unused_import", "bad.py")], codes(policy.code_lint(root, rules))
        assert codes(policy.token_redirects(root, rules)) == [("code.token_follows_redirect", "bad.py")] * 2, codes(policy.token_redirects(root, rules))
        routes = policy.screen_routes(root, rules)
        assert len(routes) == 1 and "/api/gone" in routes[0].message, [f.line() for f in routes]
        assert codes(policy.env_file_access(root, rules)) == [("boundary.env_file", "bad.py")], codes(policy.env_file_access(root, rules))
        assert all(f.fix for f in policy.code_lint(root, rules) + routes), "every finding names its fix"


def main():
    check_seat_reads()
    check_code_rules()
    root = fixture()
    try:
        assert not [row for row in policy.scan(root) if row.blocking]

        write(root, "pipeline/bin/old.py.bak", "old")
        assert "repository.no_alternate_sources" in codes(root)
        os.unlink(root / "pipeline/bin/old.py.bak")

        os.unlink(root / "kb/core.md")
        assert "knowledge.required_path" in codes(root)
        write(root, "kb/core.md", "x" * 101)
        assert "knowledge.core_budget" in codes(root)
        write(root, "kb/core.md", "core")

        write(root, "pipeline/rules/capabilities.yaml", {"capabilities": {"make": {"knowledge_pack": "missing"}}})
        assert "knowledge.capability_pack" in codes(root)
        write(root, "pipeline/rules/capabilities.yaml", {"capabilities": {"make": {"knowledge_pack": "base"}}})

        write(root, "kb/story/concepts/second.md", "---\nid: oath\nkind: story_concept\norigin: [myth]\n---\n# Duplicate\n")
        found = codes(root)
        assert "concept.unique_id" in found and "concept.filename_id" in found
        os.unlink(root / "kb/story/concepts/second.md")

        write(root, "kb/story/concepts/oath.md", "---\nid: oath\nkind: story_concept\norigin: [myth]\n---\n# Oath\n")
        assert "concept.required_sections" in codes(root)
        write(root, "kb/story/concepts/oath.md", "---\nid: oath\nkind: story_concept\norigin: [myth]\n---\n# Oath\n\n**Means:** A vow.\n\n**Story uses**\n- Binding.\n\n**How to shoot**\n- Hold.\n\n**Seen in**\n- Fixture.\n")

        lifecycle = yaml.safe_load((root / "pipeline/rules/knowledge-lifecycle.yaml").read_text())
        lifecycle["records"][0]["status"] = "core"
        write(root, "pipeline/rules/knowledge-lifecycle.yaml", lifecycle)
        assert "lifecycle.checked_core" in codes(root)
        lifecycle["records"][0]["human_facing_reason"] = "A person still chooses the final framing."
        write(root, "pipeline/rules/knowledge-lifecycle.yaml", lifecycle)
        assert "lifecycle.checked_core" not in codes(root)

        write(root, "pipeline/bin/example.py", "import os\nvalue = os.getenv('TOKEN')\nopen('x', 'w').write('x')\n")
        found = codes(root)
        assert "boundary.secret_access" in found and "boundary.unclassified_write" in found
        write(root, "pipeline/rules/write-boundaries.yaml", {"legacy_direct_writes": {"pipeline/bin/example.py": {"max": 1, "category": "fixture"}}})
        write(root, "pipeline/bin/example.py", "from studio_config import get\nvalue = get('TOKEN')\nopen('x', 'w').write('x')\n")
        assert not [row for row in policy.scan(root) if row.blocking]

        live = policy.scan(ROOT)
        # The seven pre-git backup files are archived as part of this slice before
        # this assertion is expected to pass.
        assert not [row.line() for row in live if row.blocking], "\n".join(row.line() for row in live if row.blocking)
        print("PASS: repository policy and KB shape")
    finally:
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
