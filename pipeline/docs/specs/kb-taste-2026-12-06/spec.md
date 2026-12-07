# Studio should use Grace's taste on its own: kb and early-stage spec

From: Grace, written with Claude (creative chat). For: Lead engineer, lolitagc Studio (pipeline chat). Date: 2026-12-06.
Read with: `docs/reviews/agent-trust-handoff-2026-12-06.md` (same day). Section 6 below says where the two overlap.

Code root: `/Users/graceliu/lolitagc/pipeline/`. kb root: `/Users/graceliu/lolitagc/kb/`.

## 1. Your job

Write a plan. Do not change code, tests, rules, cards or kb yet.

1. Check the findings in section 3 against the live code. Say which are right, wrong or already fixed.
2. Answer the open questions in section 8.
3. Give Grace ranked slices, each with what it changes, what problem it removes, rough effort, and the check that proves it worked.
4. Fold the order into the agent-trust plan (section 6) rather than running a separate track.

Your output: `docs/specs/kb-taste-2026-12-06/plan.md`. Track slices on the Linear board (project "Studio (lolitagc)").

## 2. What Grace wants (her words, Dec 6)

- "Proactive recommendations from Studio will definitely be more helpful in the future instead of asking me to define everything. That is where Studio needs to go."
- She still gives the story, motives, feelings and anything she wants in a particular video. "The parts that I don't define, Studio should be able to recommend, just like when it writes prompts or does edits: taking some liberties in creation based on the things we've fed it in the knowledge base."
- Her taste is fluid and mixed: 上古神话, 中国神话传说, 道教修炼, 现代仙侠玄幻 and 古装 (例如《逐玉》's opera-derived costume) blended in one universe. She does not want it defined as a fixed rulebook or split into separate "worlds".
- The kb will keep growing. Studio has to keep using the right pieces as it grows, and re-evaluate what agents pull without Grace auditing it by hand.

- North star (Grace, Dec 6): Studio eventually researches demand, proposes ideas, and after a light yes from Grace produces around the clock; Grace mostly reviews the final output and gives retake notes. Today she still feeds a lot by hand; each slice should remove some of that.
- Concept cards may already exist when you pick this up: Claude files them from Grace's reference videos in the creative chat (Linear AGE-390). Check the kb first.
- Tracking: this plan is AGE-389; the agent-trust plan AGE-388; untracked code asks AGE-391.

## 3. Findings (Claude, read-only check, Dec 6; verify each)

Where Studio already recommends well:
- Prompt and edit seats point at many kb files (Seedance engineer card, editor card).
- The moves deck `kb/craft/techniques.yaml` (about 95 cards with `feeling:` tags) plus `tools/techniques.py plan|edit` is real proactive recommendation: a feeling goes in, moves come out. This is the pattern to copy.

Where taste gets lost (the early stages: story and world):
1. **The Showrunner is fenced.** `team/cards/showrunner.md`: "Grace's story notes: read these, only these" and points to `kb/story/` only (2 files). The 99 guzhuang cards, 29 shenmei cards, `guzhuang/lore/qiongqi.md` and the realism lessons are out of reach for the seat that invents the story.
2. **The story library is the thinnest.** guzhuang about 108 files, shenmei 38, craft 25, story 2. Story concepts (飞升, 历劫, 各为其主, 假婚真爱) have no home.
3. **Early steps ask instead of propose.** `capability_runner.PREPRODUCTION["develop_source"]` schema: title, premise, source_brief, creative_constraints, open_questions. One brief, no field for alternative directions, no field for which kb items were used.
4. **Knowledge packs are fixed lists.** `rules/knowledge-packs.yaml`: `source_development` reads the showrunner card and `kb/story/structure.md`, the same for every idea. Nothing searches the kb for what fits this story. Packs support `conditional` by module (`capability_tasks.resolve_pack`), not by idea or tag.
5. **Cards share no tags.** guzhuang and shenmei cards have no common tag line, so even an unfenced seat has nothing to search by.
6. **"World" lives in five places already:** `project.yaml` `universe:` (four projects use shanhaijing, one honor_of_kings; New Project form datalist), `pipeline/universes/shanhaijing.yaml` (reference only since Nov 26), per-project `bibles/world.md` (jiuwanzi), `kb/guzhuang/lore/` (qiongqi), `01-world-seeds/` (ideas). Grace decided (Dec 6) not to build a separate world library; see section 4.

## 4. Design (agreed with Grace in principle; details are yours to propose)

### 4.1 Core and library
- **Core:** a short set of distilled rules per seat that shapes every task. This is what knowledge packs load. It stays small, with a size budget per seat.
- **Library:** everything else (cards, references, sources). Grows without limit. Seats search it by tags when a task needs something; they do not read it front to back.
- Growth then only enlarges the library. New material earns its way into the core.

### 4.2 Concept cards (the missing story layer)
- One flat set of concept cards, one card per concept (飞升, 轻功, 历劫, 各为其主, 假婚真爱, 穷奇 ...). Not split by source tradition and not grouped into "worlds".
- Origin is a tag (上古神话, 道教修炼, 现代仙侠, 古装/历史), not a folder.
- Each card answers: what it means; what it can do in a story (the uses, including inversions); how to shoot it (link to craft rules and tested prompts, for example 轻功 points to `craft/fight-prompts.md` section 17, not a copy).
- Cards are added only when a sample brings in a concept we do not have. No sample log: the reviewed videos already live in the kb.
- Folder name: decide after the first cards exist (candidate: `kb/story/concepts/`). Move `guzhuang/lore/qiongqi.md` there with a pointer left behind (only two docs cite the old path; no code does).
- Look and costume stay where they are: guzhuang cards already carry `period | stylized | fantasy`. Example from 逐玉: 雉鸡翎 from 戏曲, 易小雅's 解构设计.

### 4.3 Light common tags across libraries
- Add the same few tag fields to concept, guzhuang and shenmei cards (for example feeling, use, origin), modelled on `techniques.yaml`. Claude can add tags to existing cards as kb work; the engineer side owns the format and the checker (the way `tools/techniques.py` checks the deck).

### 4.4 Early stages propose, Grace reacts
- Remove the Showrunner's "only these" fence; keep a short core, plus search over the tagged library.
- `develop_source` returns two or three directions. Each direction cites the kb items it uses and marks what it invented. Grace picks or remixes; the chosen one becomes the brief. open_questions stays for what truly needs her.
- Same pattern for the Creative director and Production designer at `build_bibles`: propose references from the library for this project, cite them.
- `universe:` stays a series label for continuity only (九尾狐 II matches I). It never limits what a project draws from. Whether `pipeline/universes/shanhaijing.yaml` folds into a concept or bible is yours to propose.

### 4.5 Measure use, then review on a schedule
- Packs already fingerprint which files each task read. Add: each seat output cites which kb items it actually used (prompts partly do this via `direction_provenance`).
- Tie Grace's verdicts (approve, reject, notes) back to the cited items: used in approved work, used in rejected work, never used.
- A weekly scheduled health report: used and unused files, contradictions and duplicates, core size per seat, proposed promotions and demotions. Grace approves each change like any other approval.
- Promotion exists (`learning_promotion`). Add demotion: core rules that are stale, contradicted or unused move back to the library or merge.

## 5. Out of scope
- Rewriting existing kb content or moving libraries (only the one qiongqi file moves).
- A separate world library, sample log or fixed "my style" rule page (Grace rejected these on Dec 6).
- Prompt and edit stages, which already work this way; only add citations there.

## 6. Crossovers and dependencies

With the agent-trust handoff (`docs/reviews/agent-trust-handoff-2026-12-06.md`):
1. **Git first, and include kb.** Its step 1 puts `pipeline/` under git. The kb sits outside `pipeline/` and its history is also `_to_delete` folders. Retagging cards and moving qiongqi is much safer with diffs. Decide whether `lolitagc/` (with media, `.env`, `_to_delete` ignored) or `pipeline/` plus a separate `kb/` repo. Blocks 4.2 and 4.3.
2. **One learning loop, not two.** Its step 4 labels every lesson `enforced_by: check | judgment`; this spec's 4.1 and 4.5 add core versus library, citations, promotion and demotion. Same lifecycle for lessons and kb rules. Design them together. "A correction made twice becomes a check" is the trigger for promotion here too.
3. **Checks for kb shape.** Its step 3 adds deterministic checks. Add kb ones in the same place: every card has the tag fields; every path in `knowledge-packs.yaml` and seat cards exists; core size under budget.
4. **ui.py split.** 4.4 needs a "pick a direction" view. If it touches `ui.py`, schedule it after the import boundaries (its step 5) or keep it in its own module from the start. The schema and retrieval changes live in `capability_runner.py` and `capability_tasks.py`, not `ui.py`.
5. **Creative seats.** The agent-trust handoff puts creative seats out of scope. This spec is the creative-seat half; the two together cover the system.

With the Linear board (project "Studio (lolitagc)"):
6. **AGE-370 Bible wiring (Backlog)** and **AGE-371 Fight wiring (In Progress)** are about knowledge reaching seats. Check whether knowledge packs (Dec 4) already did them; close or rescope before starting 4.4.
7. **Board drift.** No Studio issue was updated after Dec 3, but HISTORY lists knowledge packs, the preproduction chain, learning promotion, release package and take review (Dec 4 to 6). Bring the board up to date first so these slices sit next to what shipped.
8. **Scattered code asks** filed in `CHANGELOG.md` from the creative chat (Dec 4 to 5), not on the board:
   - `lgc.py storycheck` has no rubric for format `fight` (touches the story stage, 4.4).
   - A prompt gate for chat tests: `knowledge_gate.py` covers Studio projects only. This is a correction Grace made more than twice (L082: Nov 30, Dec 4, and again since), so per the agent-trust rule it should become a check.
   - Montage size should default to the source resolution (720 sources were upscaled to 1080).
   - Montage loudnorm is single-pass and lands near -20 LUFS; C02 needed a second pass to reach -14.
   - Montage `skip_hit_effects` silently ignores unknown names; hit sounds and freeze ducking (Dec 4 entries).
   Put each on the board; they are small and independent of this spec except the first.

Suggested order: board sync; git (with kb); lesson labelling together with 4.1 and 4.5 design; kb tags and checks (4.3, item 3); Showrunner unfenced and develop_source directions (4.4); citations and the weekly report (4.5).

## 7. How to prove it worked
- A new project started from a one-line seed gets two or three directions, each citing at least three kb items from more than one library, and Grace can tell which parts were invented.
- The weekly report lists files not used in the last 7 days, and at least one promotion or demotion proposal with evidence.
- Core size per seat is reported and under budget.

## 8. Open questions for you
1. Which knowledge, if any, already reaches the Showrunner outside its card and pack (Room seats, `team/settings.yaml` read_dirs include all of kb)?
2. Retrieval: tag filter plus a short index file, or something heavier? Grace prefers the simplest thing that works, like `tools/techniques.py`.
3. Where should citations live in task artifacts so the weekly report can read them without parsing prose?
4. Does anything else in code depend on `kb/story/` holding exactly `structure.md` and `README.md`?

## 9. Logging note
Added from the creative chat while the pipeline chat may be active. HISTORY row and CHANGELOG entry added by Claude for this file only.
