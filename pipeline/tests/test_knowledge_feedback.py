#!/usr/bin/env python3
import os
import shutil
import sys
import tempfile

BIN = os.path.join(os.path.dirname(os.path.dirname(__file__)), "bin")
sys.path.insert(0, BIN)

import knowledge_feedback


def main():
    root = tempfile.mkdtemp(prefix="studio-knowledge-feedback-")
    try:
        pipe = os.path.join(root, "pipeline")
        project = os.path.join(pipe, "projects", "film")
        os.makedirs(project)
        sources = ["kb/story/concepts/oath.md", "kb/craft/composition.md"]
        knowledge_feedback.record(project, "selected", task="t1", capability="develop_source", sources=sources, pipe=pipe)
        knowledge_feedback.record(project, "survived", task="t2", capability="design_structure", pipe=pipe)
        # Survival reads canonical provenance, so a missing provenance is not fabricated as evidence.
        assert knowledge_feedback.project_health(project, pipe)["event_count"] == 1
        os.makedirs(os.path.join(project, "source"))
        with open(os.path.join(project, "source", "source-provenance.yaml"), "w", encoding="utf-8") as handle:
            handle.write("used:\n- path: kb/story/concepts/oath.md\n- path: kb/craft/composition.md\n")
        knowledge_feedback.record(project, "survived", task="t2", capability="design_structure", pipe=pipe)
        knowledge_feedback.record(project, "survived", task="t2", capability="design_structure", pipe=pipe)
        health = knowledge_feedback.project_health(project, pipe)
        assert health["source_count"] == 2 and health["survived"] == ["design_structure"] and health["event_count"] == 2
        aggregate = {row["source"]: row for row in knowledge_feedback.aggregate(pipe)}
        assert aggregate["kb/story/concepts/oath.md"]["selected"] == 1
        assert aggregate["kb/story/concepts/oath.md"]["survived"] == 1
        assert aggregate["kb/story/concepts/oath.md"]["projects"] == ["film"]
        print("PASS: attributable Studio knowledge feedback")
    finally:
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
