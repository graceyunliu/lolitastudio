# Studio capability audit

Generated from live code by `python3 pipeline/tools/capability_audit.py`.

## Coverage summary

- Catalog rows: **27**
- NEXT kinds found in `lgc.py`: **20**
- Studio POST routes found in `ui.py`: **67**
- CLI commands found in `lgc.py`: **19**
- Bespoke `call_seat(..., task, ...)` call sites: **8**

The low task-call count is the central execution gap: most Studio actions call deterministic scripts, while general seat work is still expressed as a NEXT label or Room conversation rather than a durable task.

## NEXT-to-capability coverage

| NEXT kind | Catalog match |
|---|---|
| `intent` | `set_project_intent` |
| `source` | `develop_source` |
| `storycheck` | `review_story` |
| `structure` | `design_structure` |
| `masters` | `build_bibles` |
| `shotlist` | `plan_shots` |
| `blocking` | `validate_blocking` |
| `stills_fix` | `generate_stills` |
| `stills_make` | `generate_stills` |
| `stills_check` | `still_review` |
| `stills_review` | `still_review` |
| `clips_review` | `review_video` |
| `video_prompts` | `write_group_prompt` |
| `clips_make` | `generate_video` |
| `edit` | `write_edit_plan`, `render_edit`, `edit_review` |
| `release` | `finish_and_release` |
| `learn` | `promote_learning` |
| `fight_refs` | `study_craft_reference` |
| `fight_map` | `plan_fight` |
| `bibles` | `build_bibles` |

## Seats and declared knowledge access

| Seat | Owns | Narrow KB dirs | Card |
|---|---|---|---|
| `chief_of_staff` | room, decision log, roster, execution | none declared | `cards/chief_of_staff.md` |
| `operations_manager` | account list, inbox triage, morning brief, collecting numbers | none declared | `cards/operations_manager.md` |
| `asset_librarian` | studio projects, keeper labels, prompts and seeds, recipe lessons, asset library | none declared | `cards/asset_librarian.md` |
| `creative_director` | slate, taste bar, rules of Grace's taste | shenmei | `cards/creative_director.md` |
| `showrunner` | series, recurring cast, bibles, beats | story | `cards/showrunner.md` |
| `production_designer` | look per medium, period and material accuracy, costume, sets, masters | guzhuang, shenmei | `cards/production_designer.md` |
| `cinematographer` | shot design, camera language | craft | `cards/cinematographer.md` |
| `copywriter` | hooks, captions, titles, subtitles, glossary | guzhuang | `cards/copywriter.md` |
| `producer` | schedule, definition of done, unfinished queue, standup | none declared | `cards/producer.md` |
| `editor` | cut, sound, pacing, caption placement, export specs | craft | `cards/editor.md` |
| `script_supervisor` | blocking gate, axis, eyelines, joins, still checks | guzhuang | `cards/script_supervisor.md` |
| `growth` | where and when we post, posting plan, what numbers mean | none declared | `cards/growth.md` |
| `research_strategist` | demand signals, comment mining | none declared | `cards/research_strategist.md` |
| `china_scout` | Chinese platform formats, Chinese AI tool scene, weekly note | none declared | `cards/china_scout.md` |
| `us_voice` | US audience read | none declared | `cards/us_voice.md` |
| `brand` | account identity, names, bios, series labels, AI disclosure wording | none declared | `cards/brand.md` |
| `data_analyst` | weekly scoreboard, medians | none declared | `cards/data_analyst.md` |
| `monetization` | revenue lines, pricing, offers | none declared | `cards/monetization.md` |
| `shop_manager` | storefronts, listings, tags, shop stats | none declared | `cards/shop_manager.md` |
| `client_work` | Upwork offer, proposals, portfolio, scoping | none declared | `cards/client_work.md` |
| `finance` | costs, subscriptions, payouts, cost per piece, suppliers | none declared | `cards/finance.md` |
| `rnd_lead` | tech radar, experiment budget, model playbook | none declared | `cards/rnd_lead.md` |
| `seedance_engineer` | prompt formats, model limits, portability, reproducible seeds | none declared | `cards/seedance_engineer.md` |
| `scientist` | experiment design, evidence, reading research | none declared | `cards/scientist.md` |
| `product_designer` | Studio UX | none declared | `cards/product_designer.md` |
| `lead_engineer` | Studio code, specs | none declared | `cards/lead_engineer.md` |
| `counsel` | rights and likeness, platform AI rules, model terms, standing lines | none declared | `cards/counsel.md` |
| `professor` | outside view | none declared | `cards/professor.md` |

Runtime `read_dirs` currently grants all seats the whole KB, so `kb_dirs` does not enforce task relevance. Correct routing must come from knowledge packs, not ambient filesystem access.

## Studio POST actions

- `/api/demand-research`
- `/api/inbox`
- `/api/song`
- `/api/ref`
- `/api/refedit`
- `/api/storyidea`
- `/api/scene`
- `/api/scene/master`
- `/api/scene/approve`
- `/api/shotlist`
- `/api/beatsrequest`
- `/api/shotsrequest`
- `/api/script`
- `/api/review`
- `/api/video_seed`
- `/api/shot_remove`
- `/api/prompt`
- `/api/ingest`
- `/api/format`
- `/api/storycheck`
- `/api/beat`
- `/api/beat_review`
- `/api/tiktok/keys`
- `/api/tiktok/send`
- `/api/intent`
- `/api/devstep`
- `/api/devrequest`
- `/api/question`
- `/api/pitchrequest`
- `/api/skin`
- `/api/ideas`
- `/api/newproject`
- `/api/gate`
- `/api/bible/review`
- `/api/edit/nudge`
- `/api/edit/open-render`
- `/api/lockcut`
- `/api/cutmode`
- `/api/cutlook`
- `/api/cutfx`
- `/api/edit/direction`
- `/api/edit/plan`
- `/api/edit/approve`
- `/api/edit/review`
- `/api/edit/note`
- `/api/edit/inbox`
- `/api/compile`
- `/api/hold`
- `/api/look`
- `/api/motion`
- `/api/estimate`
- `/api/spend`
- `/api/job_check`
- `/api/job_fail`
- `/api/collect`
- `/api/run`
- `/api/reveal`
- `/api/shelf`
- `/api/stillsjob`
- `/api/stillscheck_plan`
- `/api/stillscheck`
- `/api/capability/run`
- `/api/capability/apply`
- `/api/release/record`
- `/api/learning/promote`
- `/api/autofix_continue`
- `/api/chatgpt`

## CLI actions

- `init`
- `contact`
- `qc`
- `render`
- `joins`
- `blocking`
- `scenesheet`
- `video`
- `collect`
- `version`
- `beats`
- `prompts`
- `ingest`
- `frames`
- `group`
- `storycheck`
- `beatmap`
- `ui`
- `gen`

## Audit interpretation

- A route or CLI command is an executor or UI action, not automatically a capability.
- A NEXT label is a scheduling hint, not a durable assignment.
- A Room seat response is discussion, not a completed production artifact.
- A capability is complete only when assignment, knowledge, authority, artifact, validation, logging and NEXT advancement are all connected.
