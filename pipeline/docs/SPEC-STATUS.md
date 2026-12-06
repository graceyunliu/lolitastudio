# Spec status: built vs. the Shot Companion technical spec

Reviewed 2026-11-13 against *Shot Companion Technical Architecture and Standardized Production Pipeline* (Nov 11, 2026, in `Digital Arts/`).

**Verdict: on track with the spec's direction, ahead on production tooling, behind on its "app" layer, and with five deliberate deviations.** The spec's Phase 1 (standardize) is essentially done, Phase 2 (self-driving) is about half done, Phase 3 (learn across projects) has not started. Nothing built contradicts the spec's core decisions; the deviations are about *where* things live and *how much* ceremony to keep.

## 1. Spec decisions (section 1) and where we stand

| Spec decision | Status | How |
|---|---|---|
| Small core workflow + optional modules + risk-triggered checks | **Done** | 9 gates in project.yaml; `modules`; rules with triggers in `rules/lessons.yaml` (format, module, phase, tier, risk_tag, empty field) |
| Durable, machine-readable state | **Done** | YAML/CSV/JSONL files per project (see TECHNICAL.md §3) |
| Shot ledger + asset registry are the source of truth; documents are views | **Mostly** | shots.yaml drives prompts, frames, video, blocking; takes.csv + jobs.jsonl + sidecar .json files are the registry. Bibles and briefs are still hand-written Markdown |
| Sequence-sized loops | **Partial** | `sequences` exists in project.yaml but nothing acts on it yet; production runs shot by shot |
| Deterministic `next_action` | **Done** | `lgc.py status` derives it from files; stops at open questions and the budget cap |
| Automate mechanics, keep taste with Grace | **Done in spirit** | approvals stay manual; generation, naming, logging, checks are automatic |

## 2. Phase-by-phase (spec section 11)

| Spec item | Status |
|---|---|
| **Phase 1.1** schemas for Project, Sequence, Shot, Asset, EditOperation, Gate, Lesson | Templates exist for Project, Shot, Edit, Take; **no formal schema validation** (fields are checked by `status`/`blocking`, not by a validator). Sequence and Gate are plain fields, not objects |
| 1.2 project initializer | **Done** (`lgc.py init`) |
| 1.3 convert 虞兮叹 | **Done, partly lossy**: the edit operations of v1-v17 were never recorded |
| 1.4 ingest, contact sheets, 0.1/0.5 s QC, export validation | Contact sheets, QC strips, joins **done**; **export validation not built** |
| 1.5 edit manifest + shared renderer | **Done** (`edit.yaml` + `lgc.py render`: trim, speed + interpolation, reverse, crop, hold, fades). Captions, safe zones, audio policy **not built** |
| 1.6 UI imports/exports canonical JSON | **Changed**: replaced by a local app reading the files directly (deviation D1) |
| **Phase 2.1** workflow state + next_action | **Done** |
| 2.2 modules + risk tags | **Done** |
| 2.3 rule activation, gate reports, routing to earliest stage | Rule activation **done**; gate reports with waivers and routing **not built** |
| 2.4 asset/take logging + real cost tracking | **Done**, with verified provider prices and a hard cap; tests tracked outside the cap |
| 2.5 command/action API for UI and LLM | **Done as a CLI** (`lgc.py`); the local UI will call the same functions |
| **Phase 3** cross-project indexes, model stats, suggestions, lesson promotion | **Not started** (needs 2-3 more finished projects of data) |

## 3. Acceptance criteria (spec section 13)

| Criterion | Status |
|---|---|
| New project without a custom checklist | ✅ |
| One shot ledger drives prompts, naming, QC and editing | ✅ (editing reads keepers; auto first cut not built yet) |
| System always knows phase, sequence and next action | ✅ phase and next action; ◐ sequence |
| Relevant rules activate from format and risk tags | ✅ |
| Lessons appear only when applicable | ✅ |
| Reproduce the latest edit from a manifest | ✅ for new projects; ❌ for 虞兮叹 |
| Every keeper has prompt, references, provider, cost, usable timecodes | ✅ prompt/refs/provider/cost via sidecars and takes.csv; ◐ `usable` timecodes are manual |
| Project exports as a portable bundle | ◐ the folder is the bundle; no packaging command |
| An LLM can continue by reading state | ✅ `lgc.py brief` + HANDOFF.md |

## 4. Deviations (deliberate)

| # | Spec said | We did | Why | Keep? |
|---|---|---|---|---|
| D1 | UI = the Shot Companion claude.ai artifact backed by services | A **local app** (`lgc.py ui`) on Grace's Mac reading the project files | an artifact can't read local files, run ffmpeg or call providers; a second copy of state would drift | Yes. Shot Companion's stage design is reused as the UI design |
| D2 | `project-root/sequences/seq-01/{stills,motion,qc}`, `assets/`, `edit/edit-manifest.yaml` | Flat `projects/<id>/` + `media_root/{stills,inbox}` + `media_root/<version>/{stills,clips,renders,qc}` | fewer folders, works for 40-60 s videos | Yes, until a project exceeds ~30 shots |
| D3 | Lessons with scope, status (candidate/active/retired), evidence count, promotion policy | `rules/lessons.yaml` with trigger, source, confirmed | simple enough to keep honest at 1-2 projects | **Upgrade** at project 3 (add scope, status, evidence) |
| D4 | Gates with deterministic checks, waivers, routing records | gate = `open/done/waived` string; checks live in `status`, `blocking` | audit plumbing not needed solo | Partly: add a short gate report when the UI ships |
| D5 | Provider adapters for image, video, voice | Adapters for **video** (Atlas, fal) and **image** (Atlas GPT Image 2.5, Cloudflare); voice none | no voice work yet | Yes |

## 5. Built that the spec did not foresee

- **Blocking and continuity engine** (`scenes.yaml`, `blocking`): marks, cameras, 180° line, screen-side projection, prompt layout lines, top-down maps, camera-view guides, composition-vs-camera check.
- **Style system across a universe** (`kb/craft/styles/`, `project.style`, `project.universe`, `style_stages`).
- **Tier A/B code-only shots** (`tierb_weather.py`).
- **ChatGPT bridge** (`prompts`, `ingest`) for free reference images.
- **Multi-version projects** (9:16 and 16:9 versions in one project).
- **Song line map and beat grid** (`song.lines`, `beats`).
- **Tests outside the budget** (`type: test`).

## 6. Gaps to close next (priority order)

1. ~~Local UI pass 1~~ done 2026-11-13 (`lgc.py ui`). Pass 2 (paid buttons with cost confirm, jobs panel) done the same night; next: cut panel.
2. Auto first cut: edit file from shot timings + keepers + beat grid; beat detection from the guide audio.
3. Export validation (1080x1920 / 1920x1080, fps, duration, no embedded music) + upscale step.
4. Gate report (what passed, what was waived and why).
5. ~~Code ownership rule between chats~~ done 2026-11-13 (TECHNICAL.md §8, CHANGELOG.md).
6. Lesson schema upgrade (D3) after the next finished project.

## 7. Does the spec need updating?

Yes, lightly. The spec's architecture still holds; what changed is the UI location (D1), storage layout (D2) and provider list. Rather than rewriting the spec, it now carries a status note pointing here, and **`pipeline/docs/TECHNICAL.md` is the source of truth for what the system does today**. The spec remains the record of intent.
