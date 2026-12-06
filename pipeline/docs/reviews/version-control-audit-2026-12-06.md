# Version-control baseline audit

Date: 2026-12-06  
Scope: AGE-388, Slice 1  
Repository root: `/Users/graceliu/lolitagc/`

## Purpose

Put Studio code, rules, seat cards, project plans and canonical KB text under one reversible history without committing credentials, production media, generated model transcripts or recoverable backup copies.

## What the repository includes

- `pipeline/bin`, tests, rules, team cards, templates and documentation;
- canonical KB Markdown, YAML, indexes and lightweight text evidence;
- project configuration and human-authored planning artifacts such as source, structure, bibles, edit plans and release text;
- small frozen test fixtures, including their deliberate media stand-ins;
- the top-level creative planning documents.

## What remains local

- `.env` files, Anthropic keys, certificates and machine-local credentials;
- production clips, renders, stills, audio, reference media and bundled application assets;
- generated task transcripts, Room runs, demand-research collections, job queues and locks;
- bundled Python/ffmpeg runtimes and downloaded dependencies;
- `_to_delete`, scratch work, upload staging and installed application bundles;
- `.bak`, `.new` and `.orig` alternate source files.

The files are ignored, not deleted. Existing production media and archives remain exactly where they are.

## Pre-index acceptance checks

The baseline may be committed only if all are true:

1. No tracked candidate is named `.env`, `.anthropic.key`, `.pem`, `.p12` or `.pfx`.
2. No tracked candidate exceeds 10 MB unless it is an intentional frozen test fixture reviewed by path.
3. No production media extension is present outside the frozen test fixture exception.
4. Representative code, KB text, project plans and test fixtures are included.
5. Representative credentials, media, runtime state, archives and bundled tools are ignored.

## Baseline result

Accepted on 2026-12-06 before staging:

- 2,201 candidate files, 31.51 MiB total;
- zero candidate files over 10 MiB;
- zero credential-like filenames;
- zero production-media candidates;
- 737 media files included only under `pipeline/tests/fixtures/` as frozen test stand-ins;
- four high-confidence content-pattern matches reviewed with their values redacted: two URL slug false positives and two categories of deliberately fake test credentials (three test files total);
- representative code, KB concepts, project YAML and frozen fixtures included;
- `.env`, `.anthropic.key`, production clips, generated task transcripts, `_to_delete` and alternate source copies confirmed ignored.

After staging, the same size, secret-name, large-file and unexpected-media checks must remain clean before the baseline commit.

## Recovery model

Git becomes the recovery mechanism for code, KB text and plans. Studio's project receipts, task provenance and approval records remain the production audit trail. `_to_delete` is retained locally during migration, but new code changes should stop creating backup copies once the baseline is accepted.

Basic commands for Grace:

```text
git status --short                 # what changed
git diff                           # inspect unstaged changes
git diff --staged                  # inspect the next commit
git restore -- path/to/file        # discard an uncommitted file change
git log --oneline --decorate -10   # recent checkpoints
```

Do not use `git reset --hard` for routine recovery; it is broader than the usual task and can discard unrelated work.
