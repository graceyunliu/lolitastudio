#!/usr/bin/env python3
"""Story retrieval and the story-direction rules (Grace, Dec 10 2026, after luozhen-yangye-3).

- Every library card carries a setting label (period, modern, any); retrieval only offers cards that fit.
- No "one card from every library" seeding.
- Keep mode: one faithful brief, no directions. Suggest mode: her version is card 1; each Studio suggestion keeps
  her setting and genre, differs in point of view, structure or what's shown or withheld, and cites fitting cards
  (or invents and says so when too few fit).
- No repeats: items of the direction picked in the last three projects are left out (same universe exempt).
"""
import json
import os
import pathlib
import sys
import tempfile

BIN = pathlib.Path(__file__).resolve().parents[1] / "bin"
ROOT = BIN.parents[1]
sys.path.insert(0, str(BIN))

import yaml  # noqa: E402

import capability_runner  # noqa: E402
import knowledge_feedback  # noqa: E402
import knowledge_retrieval  # noqa: E402
import library_labels  # noqa: E402


def card(root, rel, setting=None, body="", meta=None):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    head = dict(meta or {}, **({"library_setting": setting} if setting else {}))
    text = ("---\n" + yaml.safe_dump(head, allow_unicode=True) + "---\n\n" if head else "") + body
    open(path, "w", encoding="utf-8").write(text)
    return path


def check_real_library():
    rows = knowledge_retrieval.index(str(ROOT))
    unlabelled = [row["path"] for row in rows if row["setting"] not in ("period", "modern", "any")]
    assert rows and len(unlabelled) <= 10, unlabelled[:5]       # new cards wait for the librarian; never a whole shelf
    modern = knowledge_retrieval.retrieve(str(ROOT), "古装 虐恋 promise wedding sword fight red snow apartment phone", setting="modern")
    assert modern and all(row["setting"] in ("modern", "any") for row in modern), modern
    period = knowledge_retrieval.retrieve(str(ROOT), "古装 虐恋 promise wedding sword fight red snow", limit=9, setting="period")
    assert len(period) == 9 and len({row["path"] for row in period}) == 9
    assert all(row["path"].startswith("kb/") and row["sha256"] and row["score"] > 0 for row in period)
    assert knowledge_retrieval.retrieve(str(ROOT), "古装 虐恋 promise wedding sword fight red snow", limit=9, setting="period") == period
    assert knowledge_retrieval.retrieve(str(ROOT), "qzxvplm nnnrrrqqq", limit=9) == []


def check_labels_and_shelf():
    with tempfile.TemporaryDirectory() as root:
        a = card(root, "kb/story/concepts/a.md", body="# A\n\noffice phone breakup", meta={"id": "a"})
        b = card(root, "kb/craft/editing.md", body="# Editing\n\ncuts")
        y = os.path.join(root, "kb/craft/techniques.yaml")
        open(y, "w", encoding="utf-8").write("# deck\ncards: []\n")
        assert {row["path"] for row in library_labels.unlabelled(root)} == {"kb/story/concepts/a.md", "kb/craft/editing.md", "kb/craft/techniques.yaml"}
        asked = []

        def ask(rows, _root):
            asked.append(len(rows))
            return [{"path": row["path"], "setting": {"a.md": "modern"}.get(os.path.basename(row["path"]), "any"), "why": "t"} for row in rows]
        out = library_labels.label(root, ask=ask)
        assert out["labelled"] == 3 and not out["failed"] and asked == [3]
        assert out["shelf"] == {"period": 0, "modern": 1, "any": 2, "unlabelled": 0}
        assert library_labels.card_setting(a) == "modern" and "id: a" in open(a, encoding="utf-8").read()
        assert open(b, encoding="utf-8").read().startswith("---\nlibrary_setting: any\n---")
        assert yaml.safe_load(open(y, encoding="utf-8"))["cards"] == [] and library_labels.card_setting(y) == "any"
        assert library_labels.label(root, ask=ask)["labelled"] == 0          # labelled once, stored on the card
        own = card(root, "kb/shenmei/cards/own.md", body="# Own\n", meta={"setting": "palace interior"})
        library_labels.set_card_setting(own, "period")
        meta = knowledge_retrieval._frontmatter(open(own, encoding="utf-8").read())
        assert meta["setting"] == "palace interior" and meta["library_setting"] == "period"   # a card's own field is kept
        assert knowledge_retrieval.label({"setting": "palace interior"}) is None and knowledge_retrieval.label({"setting": "modern"}) == "modern"
        listy = os.path.join(root, "kb/craft/list.yaml")
        open(listy, "w", encoding="utf-8").write("- a\n- b\n")
        try:
            library_labels.set_card_setting(listy, "any")
            raise AssertionError("a YAML list was rewritten")
        except ValueError:
            assert open(listy, encoding="utf-8").read() == "- a\n- b\n"
        os.remove(listy)
        os.remove(own)
        card(root, "kb/guzhuang/cards/p.md", "period", "# P\n\nphone office")
        assert [row["path"] for row in knowledge_retrieval.retrieve(root, "phone office", setting="modern")] == ["kb/story/concepts/a.md"]
        assert {row["path"] for row in knowledge_retrieval.retrieve(root, "phone office", setting="period")} == {"kb/guzhuang/cards/p.md"}
        assert knowledge_retrieval.retrieve(root, "phone office", setting="modern", exclude=["kb/story/concepts/a.md"]) == []


def check_options_rules():
    cands = [{"path": f"kb/story/concepts/{n}.md", "library": "story"} for n in "abc"]
    matched = knowledge_retrieval.state(cands, "modern")
    thin = knowledge_retrieval.state(cands[:1], "modern")
    assert matched["status"] == "matched" and thin["status"] == "insufficient" and "modern" in thin["reason"]
    keep = {"title": "T", "premise": "p", "source_brief": "her story", "creative_constraints": [], "open_questions": ["Q?"]}
    assert capability_runner.story_options_problem(keep, [], {}, mode="keep", setting="modern") is None
    assert "no directions" in capability_runner.story_options_problem({**keep, "directions": [{}]}, [], {}, mode="keep", setting="modern")
    good = {"source_genre": "realist romance", "yours": {"title": "Hers", "source_brief": "as written"}, "library_gap": "",
            "suggestions": [{"id": "s1", "title": "S1", "setting": "modern", "genre": "Realist romance", "differs_by": "point_of_view",
                             "difference": "told by him", "used": cands[:2], "invented": []}]}
    rule = lambda art, ret=matched: capability_runner.story_options_problem(art, cands, ret, mode="suggest", setting="modern")
    assert rule(good) is None
    bad = json.loads(json.dumps(good))
    bad["suggestions"][0]["setting"] = "period"
    assert "changes the setting" in rule(bad)
    bad = json.loads(json.dumps(good))
    bad["suggestions"][0]["genre"] = "past-life fantasy"
    assert "changes the genre" in rule(bad)
    bad = json.loads(json.dumps(good))
    bad["suggestions"][0]["differs_by"] = "setting"
    assert "how it differs" in rule(bad)
    bad = json.loads(json.dumps(good))
    bad["suggestions"][0]["used"] = cands[:1]
    assert "at least two" in rule(bad)
    bad = json.loads(json.dumps(good))
    bad["suggestions"][0]["used"] = [cands[0], {"path": "kb/guzhuang/cards/x.md", "library": "guzhuang"}]
    assert "outside" in rule(bad)
    bad = json.loads(json.dumps(good))
    bad["yours"]["source_brief"] = ""
    assert "Card 1" in rule(bad)
    invented = json.loads(json.dumps(good))
    invented["suggestions"][0]["used"] = []
    assert "say so" in rule(invented, thin)
    invented["library_gap"] = "Only one modern card fits; these suggestions are invented."
    assert rule(invented, thin) is None
    cards = capability_runner.story_directions(good, "modern")
    assert [c["origin"] for c in cards] == ["grace", "studio"] and cards[0]["label"] == "Your story"
    assert cards[1]["label"] == "Studio's suggestion" and all(c["setting"] == "modern" for c in cards)


def check_no_repeats():
    with tempfile.TemporaryDirectory() as pipe:
        def project(pid, universe=None, picks=()):
            d = os.path.join(pipe, "projects", pid)
            os.makedirs(os.path.join(d, "learning"))
            yaml.safe_dump({"project": {"id": pid, "universe": universe}}, open(os.path.join(d, "project.yaml"), "w"))
            with open(os.path.join(d, "learning", "knowledge-feedback.jsonl"), "w") as fh:
                for at, sources in picks:
                    fh.write(json.dumps({"at": at, "event": "selected", "capability": "develop_source", "sources": sources}) + "\n")
                fh.write(json.dumps({"at": "2026-12-09T09:00:00", "event": "survived", "capability": "build_bibles", "sources": ["kb/x.md"]}) + "\n")
            return d
        me = project("me", universe="luo")
        project("p1", picks=[("2026-12-01T00:00:00", ["kb/a.md"])])
        project("p2", picks=[("2026-12-02T00:00:00", ["kb/b.md"])])
        project("p3", universe="luo", picks=[("2026-12-03T00:00:00", ["kb/c.md"])])
        project("p4", picks=[("2026-12-04T00:00:00", ["kb/d.md"])])
        project("p5")                                                   # no pick: takes no slot
        project("_scratch", picks=[("2026-12-05T00:00:00", ["kb/e.md"])])
        paths, used = knowledge_feedback.recent_picked_sources(me, pipe)
        # Grace, Dec 10: p3 is in the same series, so it is exempt and takes no slot; the last three outside it are p4, p2, p1
        assert paths == ["kb/a.md", "kb/b.md", "kb/d.md"] and used == ["p4", "p2", "p1"], (paths, used)
        project("p0", picks=[("2026-11-30T00:00:00", ["kb/z.md"])])
        paths, used = knowledge_feedback.recent_picked_sources(me, pipe)
        assert "kb/z.md" not in paths and used == ["p4", "p2", "p1"], (paths, used)      # a fourth outside the series is not counted


def main():
    check_real_library()
    check_labels_and_shelf()
    check_options_rules()
    check_no_repeats()
    print("PASS: setting-labelled library, story modes and no-repeat rules")


if __name__ == "__main__":
    main()
