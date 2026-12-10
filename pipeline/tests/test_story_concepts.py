#!/usr/bin/env python3
"""Stage E (Grace, Dec 10 2026): the Showrunner drafts story concept cards from her modern references, at most ten
in a batch; each joins kb/story/concepts only when Grace adds it in Studio. The Showrunner is faked; no model call.
Runs on a throwaway copy of the story shelf and a few reference notes."""
import importlib.util
import os
import pathlib
import shutil
import sys
import tempfile

import yaml

PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.dirname(PIPE)
sys.path.insert(0, os.path.join(PIPE, "bin"))

import approvals  # noqa: E402
import library_labels  # noqa: E402
import story_concepts as sc  # noqa: E402


def card(cid, ref, setting="modern", **kw):
    return dict({"id": cid, "title": "只谈搬家", "title_en": "A breakup told only through logistics", "setting": setting,
                 "origin": ["modern_romance", "breakup"], "means": "They never say it is over; they only sort out who keeps what.",
                 "story_uses": ["The last box is the confession."], "how_to_shoot": ["Hands and boxes, faces late."],
                 "seen_in": [{"ref": ref, "what": "the keys left on the table"}]}, **kw)


def main():
    checks = 0
    root = tempfile.mkdtemp(prefix="story-concepts-")
    shutil.copytree(os.path.join(SRC, sc.SHELF), os.path.join(root, sc.SHELF))
    os.makedirs(os.path.join(root, sc.REFS))
    for name in ("20261206_taobudiaoheng-nyc-reunion-fanedit_notes.txt", "20261206_baolie-guilai-realistic_notes.txt", "README.md"):
        shutil.copy(os.path.join(SRC, sc.REFS, name), os.path.join(root, sc.REFS, name))
    os.makedirs(os.path.join(root, "pipeline", "rules"))
    shutil.copy(os.path.join(PIPE, "rules", "repository-policy.yaml"), os.path.join(root, "pipeline", "rules"))
    refs = sc.references(root)
    assert [r["ref"] for r in refs] == ["20261206_baolie-guilai-realistic", "20261206_taobudiaoheng-nyc-reunion-fanedit"], refs
    existing = sc.shelf(root)
    assert "promise-broken" in existing and existing["promise-broken"]["means"], existing
    checks += 1

    # 1. a batch with a wrong card is never offered to Grace
    modern = "20261206_taobudiaoheng-nyc-reunion-fanedit"
    bad = [card("Bad Id", modern), card("promise-broken", modern), card("x-y", "made-up-ref"), card("p-q", modern, setting="period")]
    probs = sc.problems(bad, refs, set(existing))
    assert any("lowercase words" in p for p in probs) and any("already has this id" in p for p in probs), probs
    assert any("'made-up-ref', which is not one of the references" in p for p in probs) and any("modern or any" in p for p in probs), probs
    assert sc.problems([card(f"c-{i}", modern) for i in range(11)], refs, set())[0].startswith("11 cards drafted; the batch is capped at 10"), "cap"
    no_origin = card("no-origin", modern, origin=[])
    only_period = card("only-period", "20261206_baolie-guilai-realistic")
    assert any("no origin tag" in p for p in sc.card_problems(no_origin, refs, set())), "empty origin"
    assert any("only period references" in p for p in sc.card_problems(only_period, refs, set(), {"20261206_baolie-guilai-realistic"}))
    try:
        sc.draft(root, ask=lambda r, e, ro, earlier=None: {"cards": bad + [no_origin, only_period], "period_refs": ["20261206_baolie-guilai-realistic"]})
        raise AssertionError("a batch of bad cards was offered")
    except ValueError as exc:
        assert "None of the Showrunner's drafts could be offered" in str(exc), exc
    st = sc.load(root)
    assert not st.get("drafts") and len(st["last_batch"]["dropped"]) == 6 and not sc.drafting(st), st
    assert "README" not in str(refs[1]["text"][:5]) and refs[1]["text"].startswith("About: "), refs[1]["text"][:80]
    checks += 1

    # 2. a good batch waits for Grace; the Showrunner was shown the shelf and only the reference notes
    seen = {}

    def ask(r, e, ro, earlier=None):
        seen.update(refs=[x["ref"] for x in r], shelf=sorted(e))
        st_ = sc.load(root)
        assert sc.drafting(st_) and sc.summary(root)["drafting"], "the batch is not marked as being drafted"
        try:
            sc.draft(root, ask=lambda *a: {"cards": []})
            raise AssertionError("a second batch started while one is drafted")
        except ValueError as exc:
            assert "already drafting" in str(exc)
        return {"cards": [card("breakup-by-logistics", modern, title="只谈搬家 | 钥匙"), card("bad id", modern),
                          card("unseen-reunion", modern, setting="any", title="看不见的重逢",
                               title_en="A reunion one of them doesn't see")],
                "period_refs": ["20261206_baolie-guilai-realistic"], "notes": "one modern reference in this copy"}
    state = sc.draft(root, ask=ask)
    assert seen["refs"] == [r["ref"] for r in refs] and "promise-broken" in seen["shelf"], seen
    assert state["last_batch"]["dropped"][0]["id"] == "bad id" and not sc.drafting(state), state["last_batch"]
    assert [d["status"] for d in state["drafts"]] == ["waiting", "waiting"] and state["last_batch"]["period_refs_left_out"] == ["20261206_baolie-guilai-realistic"], state
    assert state["drafts"][0]["seen_in"][0]["files"] == [f"{sc.REFS}/20261206_taobudiaoheng-nyc-reunion-fanedit_notes.txt"], state["drafts"][0]
    assert not os.path.exists(os.path.join(root, sc.SHELF, "breakup-by-logistics.md")), "a draft reached the shelf without Grace"
    try:
        sc.draft(root, ask=ask)
        raise AssertionError("a second batch while cards wait")
    except ValueError as exc:
        assert "still waiting" in str(exc)
    checks += 1

    # 3. only Grace decides; an agent or a script is refused and the card keeps waiting
    for who in ({"by": "agent: codex", "via": "direct call"}, dict(approvals.SCRIPT)):
        ok, msg = sc.decide(root, "breakup-by-logistics", "approve", who)
        assert not ok and "Only Grace" in msg, msg
    assert sc.load(root)["drafts"][0]["status"] == "waiting"
    checks += 1

    # 4. Grace adds one: it is written in the shelf's format, labelled, listed, and passes the repository policy
    ok, msg = sc.decide(root, "breakup-by-logistics", "approve", dict(approvals.GRACE))
    assert ok and "joined the story shelf (modern)" in msg, msg
    path = os.path.join(root, sc.SHELF, "breakup-by-logistics.md")
    text = open(path, encoding="utf-8").read()
    assert library_labels.card_setting(path) == "modern", text[:200]
    for part in ("kind: story_concept", "**Means:**", "**Story uses**", "**How to shoot**", "**Seen in**", "the keys left on the table"):
        assert part in text, (part, text)
    readme = open(os.path.join(root, sc.SHELF, "README.md"), encoding="utf-8").read()
    row = next(ln for ln in readme.splitlines() if "breakup-by-logistics" in ln)
    assert "`breakup-by-logistics.md` 只谈搬家 / 钥匙" in row and row.count("|") == 4, row     # a | in a title can't break the table
    import knowledge_retrieval
    found = knowledge_retrieval.retrieve(root, "breakup logistics boxes keys", setting="modern", libraries=("story",))
    assert any(x["path"].endswith("breakup-by-logistics.md") for x in found), found         # a modern story is offered it
    spec = importlib.util.spec_from_file_location("rp", os.path.join(PIPE, "tools", "repository_policy.py"))
    rp = sys.modules["rp"] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rp)
    policy = yaml.safe_load(open(os.path.join(PIPE, "rules", "repository-policy.yaml"), encoding="utf-8"))
    findings = [f for f in rp.concept_cards(pathlib.Path(root), policy) if "breakup-by-logistics" in str(f)]
    assert not findings, findings
    rec = sc.load(root)["drafts"][0]
    assert rec["status"] == "approved" and rec["approved"]["by"] == "grace" and rec["file"].endswith("breakup-by-logistics.md"), rec
    ok, msg = sc.decide(root, "breakup-by-logistics", "approve", dict(approvals.GRACE))
    assert not ok and "not waiting" in msg, msg
    checks += 1

    # 5. leaving one out writes nothing to the shelf; then a new batch may be drafted
    ok, msg = sc.decide(root, "unseen-reunion", "reject", dict(approvals.GRACE), note="not a mechanism")
    assert ok and not os.path.exists(os.path.join(root, sc.SHELF, "unseen-reunion.md")), msg
    assert sc.load(root)["drafts"][1]["rejected"]["note"] == "not a mechanism"
    told = {}

    def later_ask(r, e, ro, earlier=None):
        told["earlier"] = earlier
        return {"cards": [card("object-outlives-love", modern), card("unseen-reunion", modern)], "period_refs": []}
    later = sc.draft(root, ask=later_ask)
    assert {x["id"]: x["grace"] for x in told["earlier"]} == {"breakup-by-logistics": "approved", "unseen-reunion": "rejected"}, told
    assert later["last_batch"]["dropped"][0]["id"] == "unseen-reunion", later["last_batch"]      # a card she left out can't come back
    assert [d["status"] for d in later["drafts"]] == ["approved", "rejected", "waiting"], later["drafts"]
    try:
        sc.draft(root, ask=lambda r, e, ro, earlier=None: {"cards": [card("breakup-by-logistics", modern)], "period_refs": []})
        raise AssertionError("drafted while one waits")
    except ValueError:
        pass
    assert sc.problems([card("breakup-by-logistics", modern)], refs, set(sc.shelf(root)))[0].endswith("already has this id."), "an added card counts as existing"
    checks += 1
    shutil.rmtree(root, ignore_errors=True)
    print(f"story concepts: {checks} checks passed")


if __name__ == "__main__":
    main()
