#!/usr/bin/env python3
"""Generate the capability table in docs/SYSTEM-MAP.md from rules/capabilities.yaml."""
import os

import yaml


PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(PIPE, "rules", "capabilities.yaml")
OUT = os.path.join(PIPE, "docs", "SYSTEM-MAP.md")


def cell(value):
    if isinstance(value, list):
        value = ", ".join(str(x) for x in value)
    elif isinstance(value, dict):
        value = "; ".join(f"{key}: {item}" for key, item in value.items())
    return str(value or "—").replace("|", "\\|")


def render(data):
    rows = []
    for name, cap in (data.get("capabilities") or {}).items():
        runner = cap.get("runner") or cap.get("runners") or cap.get("executor") or cap.get("executors")
        pack = cap.get("knowledge_pack") or cap.get("knowledge_pack_by_model") or cap.get("knowledge_gate")
        rows.append("| " + " | ".join(cell(x) for x in (
            name, cap.get("status"), cap.get("phase"), cap.get("unit"), cap.get("owner"),
            pack, cap.get("approval"), runner, cap.get("bypass"))) + " |")
    return """# Studio system map

Generated capability table: `python3 pipeline/tools/system_map.py`  
Machine-readable source: `pipeline/rules/capabilities.yaml`

## What each layer is

```text
Claude / ChatGPT / Room task -------> external website or editor
        |                                      |
        | typed artifact                       | manual import (often missing today)
        v                                      v
Studio app (the primary harness) <--- project files / takes.csv
        |
        | resolves project state + knowledge + approvals + cost
        v
Shared boundary modules
  knowledge_gate.py  provenance and required-source checks
  lgc.py             project/group/shot resolution and CLI workflows
  videogen.py        provider payload, reservation, submission and evidence
  edit_engine.py     deterministic rendering
        |
        v
Provider or local executor -> job/take/render evidence -> review -> learning proposal
```

Studio is the primary harness because it coordinates project state, approvals, costs and executors. It is not yet the only harness: Claude chats, Dreamina in Chrome, ChatGPT generation and external editors can bypass Studio. A skill is an authored procedure; an agent is a possible worker; the KB supplies knowledge.

The registry is the canonical inventory of workflow contracts. `SYSTEM-MAP.md` is its generated human view; they are related, not the same artifact.

## Capability registry

| Capability | Status | Phase | Unit | Owner | Knowledge pack | Approval | Runner | Known bypass |
|---|---|---|---|---|---|---|---|---|
""" + "\n".join(rows) + """

## Crossings and their actual coverage

### Group or shot prompt

```text
authored prompt or Markdown prompt_source
  -> [Studio/CLI path only] resolves identity/look/continuity/sound
  -> self-attested sources_read + before-sending + resolved hash
  -> reference approval
  -> cost estimate token
  -> same checks again at submission
  -> provider
```

Dreamina-in-Chrome currently bypasses this entire crossing and is logged later by hand. The attestation proves that required names were supplied; it does not prove that the files were freshly read or injected. The target is a model-specific pack captured at save or browser-take import.

### Edit render

```text
edit specification
  -> provenance.edit_plan
  -> explicit Sources read section
  -> Editor card's required sources
  -> Approved by Grace line
  -> Studio Compile / lgc render / montage / auto-edit preview
  -> shared edit engine
```

## Highest-risk gaps

- Browser generation can spend and produce a take with no cost token, knowledge gate or job record.
- Prompt provenance is self-attested and Seedance-specific; packs must branch by model and be captured rather than remembered.
- Claude-side skills can write canonical KB, lessons and cards without a promotion approval.
- Formal demand, slate, script and storyboard skills are external and registered, but their import adapters are not built.
- External edit finishing and release have no canonical release record.

## Target Studio-native lifecycle

```text
Demand -> Idea -> Script -> Storyboard -> Group plan
  -> Prompt -> Stills -> Video -> Edit -> Review -> Release -> Learn

At every stage:
assign task -> inject tools + knowledge -> produce artifact
  -> validate/approve -> log result -> advance NEXT
```

Claude, ChatGPT, Dreamina, Seedance and local scripts are executors behind Studio. External import is a compatibility fallback, not the intended production workflow.
"""


def main():
    data = yaml.safe_load(open(CATALOG, encoding="utf-8")) or {}
    text = render(data)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(OUT)


if __name__ == "__main__":
    main()
