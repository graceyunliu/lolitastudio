#!/usr/bin/env python3
import os
import pathlib
import sys

BIN = pathlib.Path(__file__).resolve().parents[1] / "bin"
ROOT = BIN.parents[1]
sys.path.insert(0, str(BIN))

import knowledge_retrieval
import capability_runner


def main():
    rows = knowledge_retrieval.retrieve(str(ROOT), "古装 虐恋 promise wedding sword fight red snow", limit=9)
    assert len(rows) == 9
    assert len({row["library"] for row in rows}) >= 3
    assert len({row["path"] for row in rows}) == len(rows)
    assert all(row["path"].startswith("kb/") and row["sha256"] for row in rows)
    assert all(row["matched"] and row["score"] > 0 and row["confidence"] in ("possible", "strong") for row in rows)
    assert knowledge_retrieval.state(rows)["status"] == "matched"
    repeat = knowledge_retrieval.retrieve(str(ROOT), "古装 虐恋 promise wedding sword fight red snow", limit=9)
    assert [row["path"] for row in repeat] == [row["path"] for row in rows]
    none = knowledge_retrieval.retrieve(str(ROOT), "qzxvplm nnnrrrqqq", limit=9)
    assert none == []
    assert knowledge_retrieval.state(none) == {"status": "insufficient", "candidate_count": 0, "libraries": [],
                                               "reason": "fewer than three relevant items across two libraries"}
    invented = [{"id": "A", "used": [], "invented": ["new premise"]}, {"id": "B", "used": [], "invented": ["other premise"]}]
    assert capability_runner.story_direction_problem(invented, none, knowledge_retrieval.state(none)) is None
    invented[0]["used"] = [{"path": "kb/story/unrelated.md", "library": "story"}]
    assert "no sufficiently relevant" in capability_runner.story_direction_problem(invented, none, knowledge_retrieval.state(none))
    print("PASS: deterministic multi-library creative retrieval")


if __name__ == "__main__":
    main()
