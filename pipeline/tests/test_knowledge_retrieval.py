#!/usr/bin/env python3
import os
import pathlib
import sys

BIN = pathlib.Path(__file__).resolve().parents[1] / "bin"
ROOT = BIN.parents[1]
sys.path.insert(0, str(BIN))

import knowledge_retrieval


def main():
    rows = knowledge_retrieval.retrieve(str(ROOT), "古装 虐恋 promise wedding sword fight red snow", limit=9)
    assert len(rows) == 9
    assert len({row["library"] for row in rows}) >= 3
    assert len({row["path"] for row in rows}) == len(rows)
    assert all(row["path"].startswith("kb/") and row["sha256"] for row in rows)
    repeat = knowledge_retrieval.retrieve(str(ROOT), "古装 虐恋 promise wedding sword fight red snow", limit=9)
    assert [row["path"] for row in repeat] == [row["path"] for row in rows]
    print("PASS: deterministic multi-library creative retrieval")


if __name__ == "__main__":
    main()
