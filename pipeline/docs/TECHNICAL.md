# lolitagc pipeline: technical reference

**This file is the source of truth for what the pipeline does today.** The Shot Companion spec (`Digital Arts/Shot Companion Technical Architecture and Pipeline Spec.md`) records the original intent. `SPEC-STATUS.md` compares the two. `DECISIONS.md` logs why things changed. `../CHANGELOG.md` logs every code change.

Last updated 2026-11-26 (truth fixes: stages from the files, NEXT list, free projects, ingest by name; sections 2 to 5 and 12).

## 1. Architecture

```
~/lolitagc/pipeline/
  bin/        lgc.py (CLI + gates + status), videogen.py (video gateway), images.py (stills + ChatGPT bridge),
              blocking.py (staging + continuity checks), tierb_weather.py (code-only weather shots),
              ui.py + ui.html (local app), room.py (Studio Room: seats as headless Claude Code calls, section 13)
  rules/      lessons.yaml (rules with triggers), models.yaml (providers, verified rates, defaults)
  templates/  project.yaml, shots.yaml, edit.yaml, takes.csv  (copied by `lgc.py init`)
  projects/<id>/   one folder per video (state files; media lives under media_root)
  team/       Studio Room: roster.yaml, cards/, house-rules.md, presets.yaml, settings.yaml, claude-settings.json,
              usage.jsonl, setup.json, pause.json, .run/ (section 13)
  tests/      test_room.py + fixtures/fake_claude (stand-in claude for Room tests), test_truth.py (derived stages, NEXT list, free cap,
              ingest by name, models line, rejected stills; on temp copies of four real projects)
  docs/       TECHNICAL.md (this), SPEC-STATUS.md, DECISIONS.md, SPEC-*.md, ROOM-first-run.md
  .env        API keys (git-ignored, chmod 600; never pasted in chat)
  CHANGELOG.md
```

Everything is plain files. The CLI reads them, computes the state, and writes results back. No database, no server state. The local app (`lgc.py ui`, §12) reads and writes the same files, so the CLI, the UI and any chat always see one truth.

Requirements: **Python 3.9 compatible code** (Grace's Mac: Command Line Tools Python 3.9), python3 with pyyaml, curl, ffmpeg/ffprobe (bundled in `pipeline/tools/` for Macs without Homebrew: real ffmpeg 7.1 arm64 + a small ffprobe stand-in; `lgc.py` puts that folder first on PATH). Pillow for maps and contact sheets.

## 2. The workflow (9 gates)

Each gate is `open | done | waived` in `project.yaml > gates` as clicked; nothing writes it automatically. **Progress is derived from the files** (`lgc.progress()`, truth fixes 2026-11-26): each stage is `done`, `active` (partly there) or `unknown` (no evidence, neutral dot, never guessed), and a gate clicked `done` or `waived` still counts. The current phase is the latest stage with any evidence (the next one when that stage is done). Cached per evidence fingerprint (mtimes of project.yaml, shots.yaml, review.yaml, scenes.yaml, groups.yaml, takes.csv, jobs.jsonl, source/, structure/, release/, masters/, the stills, clips and renders folders and the stills-check files), so polls stay cheap. `phase_of(p)`, `lgc.py status`, Studio's header dots, opening tab, Projects cards and home sort all use it.

Evidence per stage: intent = target length, budget key and (music video) rights route; source = song section set, `source/song-brief.md` or a beat grid (music video; a song title alone is "active"), or any file in source/ (other formats); structure = `structure/story-check.md` (done) or a story file whose name has story, beat, plan, treatment or outline in source/ or structure/ (active); continuity = masters approved (all = done); plan = every shot has the REQ fields (text-to-video: time and what happens), shots with people have scene, camera_setup and blocking, and no unfixed blocking flag (warnings "fine if intended" and flags a shot accepts with `flags_ok: true | [words]` do not count); produce = approved start still and kept clip per live shot (a kept beat take covers its shots; done when every shot has a kept clip); edit = a render in renders/ or the cut locked as final; release = a video or a file named "posted" in release/, or `release: {posted, url}`; learn = `retro.md`, `structure/retro.md`, a post log in release/, or `results` / `post_log` in project.yaml.

**NEXT** (`lgc.next_steps()`) is a short list, at most 4 lines: the open questions as one line ("1 question: ..."), then the next work steps by owner (You, ChatGPT, Claude, Seedance engineer, Studio): masters to approve, shot-list or blocking fixes, stills to fix (FIX / REDO verdicts read from `structure/stills-check*.md` tables until a newer still exists), stills to make (start stills for shots without any; end stills only where `end_frame` names a file like `S04_end.png`; for beats, only the anchor's still), stills to approve, video prompts to write (the Seedance engineer, for ready shots with an empty `motion_prompt`, and beats with no `prompt` whose shots lack one; no clip or beat take step is offered for those until the prompt exists), clips or beat takes to make, review or wait for, then edit, release, learn. Steps of the current stage come first. A question holds back only the steps its `blocks:` names; held steps say so and go last. A reached cap (only a real one) adds STOP. `next_action()` (one line, the list joined with "; ") stays for older callers.

| Gate | Done when | Main inputs | Commands | Outputs |
|---|---|---|---|---|
| intent | audience, duration, budget, rights route set | Grace's ask | `init` | project.yaml |
| source | music video: exact recording + section confirmed (L029), line map. Other formats: script or outline, references, research | song, lyrics / script | `beats` (music video only) | `song.lines`, `source/beats.yaml` / `source/*` |
| structure | treatment chosen, beat map, hook, ending | story notes | (chat) | `structure/*.md`, shots.yaml draft |
| (story check) | Claude has reviewed story + shots: stranger can follow, hook in 2 s, turn and ending land, every shot earns its place, register, lyric fit (music video), subtitle English. Each flag routes to the stage that fixes it | story.md, shots.yaml, song.lines, bibles | `storycheck <id>` prints the request (rubric for the video type from `rules/story-check.yaml` + story + shots) for a Claude chat; Studio's Story check tab copies it and shows the report; `status` asks for it until the file exists | `structure/story-check.md` |
| continuity | character/set/prop masters approved | existing refs (L031) | `prompts`, `ingest`, `gen` | `masters/`, `bibles/`, takes rows |
| plan | shot ledger locked, blocking clean, budget estimated | shots.yaml, scenes.yaml | `blocking --maps`, `status` | blocking report, maps, prompt layout lines |
| produce | every shot has keeper still + clip | approved masters | `frames`, `video`, `collect`, `qc` | `media/<v>/stills`, `media/<v>/clips`, takes rows |
| edit | picture lock from edit file, QC passed | keepers | `contact`, `joins`, `render` | `media/<v>/renders/*.mp4` |
| release | exported, posted, caption, disclosure | render | (manual) | release notes in project.yaml |
| learn | retro written, lessons promoted | takes, retro | (chat) | `retro.md`, `rules/lessons.yaml` |

## 3. Data model (per project)

### project.yaml
- `project.id, title, format` (music_video | narrative_short | pov_short | explainer), `modules` (activate lessons), `platform`
- `aspect_ratio`, `resolution`: primary format
- `versions: [{id, aspect_ratio, resolution, note}]` and `active_version`: see §6
- `target_seconds`, `budget_cap_usd`: the cap covers production spend only (tests excluded, §5). 0 or null = a free project (no paid spend planned): shown as "$0 · free", never STOP
- `video_model` (one id or a list; `init` fills it from `current_video`): the project's video model. `lgc.resolve_model(p, s)` gives a shot's model: the shot's `model` when chosen after creation (source "shot"), else `video_model` ("project"), else `current_video[0]` in rules/models.yaml ("studio"). Where `video_model` is set, a shot model equal to a template default (`lgc.TEMPLATE_SHOT_MODELS`: wan3, kling4, from the old shots template comment) counts as unset unless the shot has `model_by:`; projects with no `video_model` keep their shot models. Used by `lgc.py video`, lessons with a model trigger, craft hints, Studio's cards (chip with its source), drawer and Make clip window, and beats with no `model`. Also the model(s) whose rates the header's "left buys" uses
- `still_model` (optional): the still model for API frames (`openai_flare`, `openai_sunburst`, `atlas_flare`; rules/models.yaml `images:`). Absent: `openai_flare` when `OPENAI_API_KEY` is set in .env, else `atlas_flare`. `init` writes `openai_flare` only when the key is set at creation (§12.w)
- `style`: a KB style id (`kb/craft/styles/<id>`); `style_stages: {stills, video}`; `style_pipeline`: a sentence for humans and chats
- `universe`: shared world (masters and style reused across videos)
- `media_root` (relative or absolute; may be a list for migrated projects), `clips_dir`
- `song` (**music_video module only**; `init` leaves it out for other formats, and status, brief and `beats` ignore it): `title, artist, recording, rights_route, section, section_seconds, guide_audio, lines: [{t, text}], beat_grid: {bpm, downbeat, file} | null`
- `masters`: approved reference images with paths
- `gates`: see §2 (as clicked; progress is derived from the files)
- `open_questions`: strings, or `{q: "...", blocks: [S03, clips]}`; `blocks` (optional) lists shot ids or step kinds (stills, clips, masters, blocking, edit, release) that wait for the answer. Without it a question blocks nothing but is shown
- `answered_questions`: `{q, a, date}` (Studio writes these when Grace answers) or plain strings; shown read only in Studio's questions modal and given to seats as decisions
- `release: {posted, url}` (optional): counts as release evidence besides a video in release/
- `shelf` (optional): `production` (default when absent) | `inventory` | `parked`, the Projects menu shelf. Done is derived from the files and wins; never write `done` here. Studio's card menu edits this one line (§12.z)
- `sequences`: present, not yet used by any command

### shots.yaml
`shots: [ { id, seq, beat, seconds, tier (A code-only | B code+still | C generated), framing, composition, action, motion_prompt, model (empty = the project's video_model; set only to differ, with model_by: who chose it), start_frame, end_frame, keeper_still, keeper_clip, status (planned|stills_ready|stills_approved|motion_ready|keeper|cut), risk_tags, blocking: {scene, camera, at...}, flags_ok (true or a list of words: blocking flags accepted on purpose), versions: {<version>: {overrides}} } ]`

### scenes.yaml (blocking)
`aspect`, `scenes: { <id>: { marks: {name: [x,y]}, line: [[x,y],[x,y]], cameras: {name: {at, facing ([x,y] or mark name), lens_mm, height, tilt, aspect}}, beats: [{shot, chars: {who: {at, facing, to}}, cut_on_action, time_jump, cross_line}] } }`

### groups.yaml (beats)
`groups: [{id, title, shots: [..], anchor, start: chain?, end_frame?, prompt?, look?, model?}]`. A beat is generated as one take (`lgc.py group`, Studio Beats tab). Start frame = the anchor shot's approved start frame, or with `start: chain` the last frame of the previous beat's kept take. Everyone in any shot's blocking must be in the anchor shot's blocking (presence check). Takes are `clips/<G>_v<n>.mp4` with `<G>_v<n>_last.png`; kept take per version in review.yaml under the beat id. Each shot maps to a segment of the take by its `time` relative to the beat start.

### takes.csv (asset + cost registry)
`date,shot,type,tool,model,prompt_ref,cost_usd,credits,keeper,failure_reasons,file,version`
- `type`: still | video | test | render. `test` rows never count against the cap.
- Logging conventions:
  - ChatGPT images filed by `ingest`: `tool chatgpt-desktop, cost 0`
  - Images Grace approves from outside the pipeline: `type still, tool external, model grace-approved, cost 0, keeper yes`
  - API stills/clips: written automatically with the provider's rate

### jobs.jsonl
One JSON per submitted video job: `shot, model, provider, model_id, pid, state (submitted|downloaded|failed), type, version, start, end, prompt, duration, res, seed, est_cost, sig, submitted, finished, file, request`. The `sig` (version, shot, model, provider, frames, duration, res, prompt hash) stops identical jobs from being paid for twice (`--again` overrides).

### review.yaml (approvals from the app)
Written by `lgc.py ui`. `{<version or _>: {<shot>: {keeper_still, end_frame_file, keeper_clip, status, review_note, reviewed}}}`. `lgc.load()` merges it over shots.yaml for the active version, so every command sees approvals made in the app. shots.yaml stays the plan (hand-written, comments kept); review.yaml holds decisions. Approving also sets `keeper: yes` on the take row; rejecting sets `keeper: no` with the reason.

### Sidecars
Every generated still and clip has a `.json` next to it with the full request, provider id and cost.

### prompts.yaml
`still_suffix` (stills and frames), `video_suffix` (appended to motion prompts), `suffix` (fallback), plus named prompt keys for references (`prompts`, `ingest`, `gen`).

### edit.yaml / edit.<version>.yaml
`edit: { size, fps, audio, clips: [{shot, file, in, out, speed, reverse, crop, hold, fade}] , known_ops }`. `render` builds the cut with ffmpeg and strips generated audio unless told otherwise.

### Media layout
```
<media_root>/
  stills/            shared reference images (masters, turnarounds)
  inbox/             drop zone for ChatGPT downloads (ingest moves them out)
  <version>/stills   frames for that version
  <version>/clips    clips (<shot>_v<n>.mp4 + .json)
  <version>/renders  cuts
  <version>/qc       contact sheets, joins, blocking maps, compare sheets
```
Projects without versions use the same folders without the `<version>/` level.

## 4. Commands

| Command | What it does |
|---|---|
| `init <id>` | new project from templates |
| `status <id>` | phase, version, spend (by version), song state, active lessons, blocking flags, NEXT action, what the remaining budget buys |
| `brief <id>` | a paste-ready state summary for any chat |
| `version <id> [name]` | show or switch the active version; creates its media folders |
| `beats <id> --bpm B --downbeat T` / `--tap` | music video only: beat grid to `source/beats.yaml` and `song.beat_grid` |
| `prompts <id> <key\|shot>` | ChatGPT paste prompt (style still suffix, layout line) + the files to attach |
| `ingest <id> [key]` | files ChatGPT downloads from `inbox/` as `<key>_gpt<n>`, logs $0 rows, builds a compare sheet per key. No key: each file by its own name (`S03_start.png` -> `S03_start`, `s04_end_a.png` -> `S04_end`, `S07.png` -> `S07`, a prompts.yaml or masters key by prefix); names it can't read stay in the inbox. Files changed in the last 5 s are left (half-saved). Shots that were planned become `stills_ready` in review.yaml (never a downgrade) |
| `gen <id> <key>` | Cloudflare FLUX.2 (free, ~15/day) |
| `frames <id> <shot> [--end] [--n N] [--fix FILE "instr"] [--dry-run]` | start/end frames via GPT Image 2.5 edit on Atlas, sized to the version's aspect, with masters attached |
| `blocking <id> [--maps]` | continuity checks + top-down maps + camera-view guides; writes prompt Layout lines |
| `video <id> <shot> \| --batch` | submit image-to-video (flags: `--model wan3\|kling4 --provider atlas\|fal --start --end --prompt --duration --res --allow-1080 --max-cost --no-audio --test --again --force --wait --dry-run`) |
| `collect <id> [--wait S]` | poll jobs, download finished clips, log takes |
| `qc <id>` | 0.1 s / 0.5 s frame strips per clip |
| `contact <id>` | contact sheet of keepers |
| `joins <id>` | last/first frame pairs across cuts |
| `render <id>` | cut from the edit file |
| `ui <id> [--port 8777] [--no-open]` | local app (§12) |

## 5. Budget and costs

- `budget_cap_usd` is one cap for the whole project (all versions). Status shows spend per version; a per-version cap is not built.
- Every paid call estimates first and is refused if it would exceed `--max-cost` or the remaining cap.
- `type: test` jobs and rows are tracked but excluded from the cap. Style tests happen only for a new theme or universe (L024).

- A cap of 0 or null is a free project: no STOP, header "$0 · free". Paid steps still refuse anything above it.
- "Left buys" (status and header): `lgc.buys()` uses the models in use (`project.video_model`, else `current_video` in models.yaml, now `[seedance_dreamina]`) and shows only those with a `usd_per_sec` 720p rate. Seedance on Dreamina is paid in credits and has no such rate, so the line is hidden rather than wrong.

Verified rates (`rules/models.yaml`):

| What | Provider | Rate | Status |
|---|---|---|---|
| Wan 3.0 i2v 720p | Atlas | $0.08/s | verified on a bill ($0.24 for 3 s; the listed $0.04 is 480p) |
| Kling 4.0 i2v | Atlas | $0.11/s | listed, not yet billed |
| Wan 3.0 i2v | fal | $0.10/s | listed |
| Kling 4.0 i2v | fal | $0.157/s | listed |
| Seedance 2.0 i2v | Atlas | $0.09/s | listed, not yet billed; 4-15 s; multi-shot from the prompt |
| Seedance 2.5 i2v | Atlas | $0.134/s | listed, not yet billed; 4-30 s |
| GPT Image 2.5 edit, high, 1152x2048 / 2048x1152 | Atlas | $0.044/image | verified (low/medium failed in tests) |
| GPT Image 2.5 Flare / Sunburst, high, 1152x2048 / 2048x1152 | OpenAI (Grace's key) | per token: $5 text in, $8 image in, $30 image out per 1M; estimate about $0.20 to $0.27 a still with 3 to 7 references | listed 2026-11-27, not yet billed; the logged cost comes from each answer's usage |
| FLUX.2 dev | Cloudflare Workers AI | free, ~15 images/day | verified (L019) |
| ChatGPT desktop images | Grace's subscription | $0 | best quality; used for references |

Defaults: 720p forced (`--allow-1080` to override), audio on for Wan (same price; muted in the edit), start frame must match the version's aspect (Atlas Wan keeps the start image's aspect). Atlas keeps request content for 14 days; clips are downloaded immediately by `collect`.

## 6. Versions

One project can hold several cuts of the same story (九万字: `landscape` 16:9 first, then `vertical` 9:16).
- `active_version` decides the aspect for frames, prompts, blocking and video.
- Per-shot overrides: `shots[].versions.<id>` (framing, composition, blocking camera, etc.) are merged over the shot.
- Per-version frames, clips, renders, qc under `media/<version>/`; shared references stay in `media/stills` and `masters/`.
- Per-version edit file `edit.<version>.yaml`, falling back to `edit.yaml`.
- Takes and jobs carry the version.

## 7. Style by stage

`project.style_stages` says which look each stage targets. For 九万字: stills and masters photoreal, video Style B (电影化国风幻想写实). `frames` and `prompts` use `still_suffix`; `video` appends `video_suffix`. Checks must not flag photoreal stills as off-style. One style per universe (L027).

## 8. Rules, lessons and code ownership

- `rules/lessons.yaml`: `{id, rule, why, trigger, source, confirmed}`. Triggers: `always`, `format`, `module`, `phase`, `tier`, `risk_tag`, `field_empty`. `status` shows only the lessons whose trigger matches the project's current state.
- Code ownership: pipeline code (`bin/`, `rules/`, `templates/`, `docs/`) is changed in the **pipeline chat**. A production chat may hot-fix a blocker, must add a `CHANGELOG.md` entry, and flags it to the pipeline chat. Project files (`projects/<id>/`) belong to that project's production chat.
- Secrets live only in `.env` (`CF_ACCOUNT_ID, CF_API_TOKEN, ATLASCLOUD_API_KEY, FAL_KEY, OPENAI_API_KEY`). Never echoed, never in chat, never committed.

## 9. Providers (API notes)

- **Atlas**: upload `POST /api/v1/model/uploadMedia` (multipart `file`) -> `url`; video `POST /api/v1/model/generateVideo`; image `POST /api/v1/model/generateImage`; poll `GET /api/v1/model/prediction/{id}` (`data.status` processing|completed|failed, `data.outputs[0]`). Wan fields `image, last_image, audio, resolution, duration`; Kling `image, last_image, middle_images`.
- **fal**: `POST queue.fal.run/{model}` with `Authorization: Key`; poll `status_url`, fetch `response_url`. Wan fields `start_image_url, end_image_url, aspect_ratio` (data URIs accepted).
- **Cloudflare**: Workers AI REST, FLUX.2 dev.
- **OpenAI Images API** (stills, Grace's key): `POST /v1/images/generations` (JSON) with no reference image, `POST /v1/images/edits` (multipart `image[]`, up to 16) with references; `model, prompt, size, quality, n, output_format png`; answer `data[].b64_json` and `usage` (`input_tokens_details.text_tokens / image_tokens`, `output_tokens`). Sizes: any WxH divisible by 16, ratio 1:3 to 3:1 (§12.w).
- **ChatGPT**: no API; bridged by `prompts` (copy prompt + attachments) and `ingest` (inbox -> named files + log).

## 10. Blocking engine

Marks and cameras on a top-down floor plan (metres). For each shot it projects characters to screen thirds from camera position, facing, lens and aspect (36 mm sensor width for 16:9), then:
- writes a prompt Layout line ("A left third facing right, B right third, exiting frame right by the end")
- draws a top-down map and a camera-view guide (attached to frame prompts)
- checks: behind camera / out of frame, first appearance farther than 6 m, mark jumps over 1 m without `cut_on_action` or `time_jump`, screen-side flips, 180° line crossings without `cross_line`, written composition vs computed sides, two characters sharing one third (warning).

## 11. Tier A/B code-only shots

`tierb_weather.py` turns a still into a clip with push-in, three luminance-masked rain layers, steam, lightning flashes and an ember pulse. Zero provider cost; logged as `tool code`.

## 12. Local app (`lgc.py ui`)

**Launching:** `~/lolitagc/Studio.app` (keep it in the Dock) starts the server in the background if it isn't running, restarts it if the pipeline code changed since it started (`/api/fp` reports `stale`), and opens the page; the server log is `pipeline/.studio.log`. `pipeline/Open Studio.command` does the same in a Terminal window. Or run `python3 bin/lgc.py ui <id>` starts a server on 127.0.0.1:8777 and opens the browser. Local only; nothing in the app spends money.

| Area | Shows | Writes |
|---|---|---|
| Header | title, **video type picker** (sets `project.format`, keeps the music_video module in step, picks the story-check rubric), version switcher, the 9 stage dots from the files (green done, amber in progress, neutral unknown, current one ringed; hover says why and whether it came from the files or a click; the stage dialog shows both), spend vs cap ("$0 · free" for free projects), what the rest buys (only models in use with a known rate), tests outside the cap, the NEXT list (questions line opens the questions; then steps by owner), rules in play (and the song line count for music videos). A thin banner "Studio code changed. Restart: click Studio in the Dock." shows while `/api/fp` reports `stale` (no reload loop) | `version` switch runs `lgc.py version` |
| Shots | a card per shot: frame thumbnail, time, beat, lyric, tier, model, status, blocking flag count; filters by status and by flags | |
| Room | the team's group chat for this project (section 13) | `room/room.jsonl` through `bin/room.py` |
| Shot detail | brief fields, blocking Layout line, flags, top-down map and camera view, all frames and clips for the shot, take log, note; rejected stills (keeper=no in takes.csv) fold into "N rejected · show" | approve start / end frame, keep clip, reject with reason, "Keep instead" (un-reject, action `unreject`), undo, status, note -> review.yaml + takes.csv; "Redraw maps" runs `blocking --maps` |
| ChatGPT | pick a shot or reference key, the paste prompt (same builder as `lgc.py prompts`), attachments to drag into ChatGPT or show in Finder, Open ChatGPT | drop zone saves into `media/inbox`; "File them" runs `ingest` by file name, and files whose names say nothing go under the picked key |
| Story check | the report (rendered), the checklist for this video type, "Copy request for Claude" | |
| References | the masters list with approval state; "Make in ChatGPT" for the missing ones | |

The page polls a fingerprint of the project files every 3 s and refreshes when anything changes, so work done in the CLI or another chat shows up by itself.

**Projects modal.** Cards show the derived stage and its progress line ("produce · stills 7/10 approved · clips 0/10 kept"), "free" and the open question count; the list is grouped and sorted by shelf (§12.z), furthest along first inside each; a project whose release has evidence is on the Done shelf. **Questions modal.** Open questions with an answer box (and "Holds back: ..." for a question with `blocks:`), then "Answered (N)", read only; only open ones are counted.

**Paid steps (pass 2).** Shot detail has *Make start frames…*, *Make end frame…* and *Make clip…*; the Shots tab has *Make clips for several shots* (tick shots with an approved start frame, one total). Every paid action is:
1. `/api/estimate` runs the CLI command with `--dry-run` and shows each item, the total, and budget left before and after (pending clips and running frame jobs already subtracted). Nothing is spent.
2. If it fits, the server issues a one-time token (5 minutes, bound to that exact request and project). Both routes require an explicit project in the URL.
3. *Spend $X* sends the token to `/api/spend`, which runs the real CLI command (`lgc.py frames …` / `lgc.py video …`) in the background, so the CLI's own budget refusals, naming and takes.csv logging apply.
Frames set the shot to "frames to review"; downloaded clips set it to "clips to review". An identical clip job is refused unless you choose "It's a new take".

**Video prompt.** Assembled at send time from three parts: what happens (`motion_prompt`, else `subject_action`), the look (`prompts.yaml video_suffix`), and for shots with blocking a hold line. Studio shows all three in each shot and in the clip dialog; the first part is saved as the shot's `motion_prompt`; the look can be the project look (`prompts.yaml video_suffix`, editable for all shots), the shot's own `video_look`, or none. The exact prompt sent is kept in `jobs.jsonl` and the clip's `.json` sidecar.

**Jobs tab.** Running frame tasks and every video job (generating / downloaded / failed, cost, time, error). While any clip is generating, the server runs `lgc.py collect` every 20 s, so finished clips download and appear on their shot by themselves; the header shows "⟳ N generating".

**Mac note.** Studio.app forces Apple Silicon mode (`arch -arm64`): launched from Finder, a script app can run under Rosetta and then the arm64 Pillow build fails to load.

Not built yet: cut panel and auto first cut, gate report.

### 12.y Layout rules and the ChatGPT job (slice 1, Nov 27, 2026)
From the usability sweep (`docs/usability/sweep-2026-11-26.md`, 7 causes) and the design review's mock (`docs/mock/studio-home-mock.html`). Tests: `tests/test_slice1.py`.
- **App shell.** `body` is a full-height flex column: the header (`#hdr`), then `main`, which fills the rest of the window and scrolls by itself. The page measures the header (`ResizeObserver`) into the CSS variable `--hh`; `--avail` is the window height under it. Nothing is sized by "100vh minus N px". Cut, Room and Scenes (`body[data-tab=...]`) fill main and scroll inside their own parts.
- **Header: one status row plus the tab row, about 101 px in every state.** Status row: title (ellipsis, full title on hover) with the video type, target, aspect and version under it; NEXT's first line (ellipsis) with "+N more", which opens the whole list in a popover; the questions chip; the stage dots, compact (names and evidence in the tooltips, the current stage named once); spend as one line and a bar (left buys, tests and per version in the tooltip). The tab row ends with the jobs chip, "N rules in play" and Look. `#tabs button[data-tab]` are the tabs; the chips in the same row are not.
- **Popovers** (`#pop`, `popover(anchor, html)`, `closePop()`): anchored under their chip, own scroll, closed by Esc, an outside click or a tab change; they never move the page. Rules in play shows the rules for the open tab first ("Rules for Shots (n of N)") and the rest behind "Show all". Each rule has `tabs` (from `ui.lesson_tabs`: its phase trigger, shot-level triggers and strong words in the rule) and `whose` (`ui.lesson_whose`: your rule, confirmed, or Claude's guess, not confirmed).
- **Content width.** `--padx` = max(24px, (100vw - 1680px) / 2) on header rows, tabs and main: at most 1680 px of content; the Shots grid adds columns. Windows (`.mbox`) are min(720px, 92vw), wide ones min(960px, 92vw), at most 90vh. The Room's right column is clamp(280px, 22vw, 420px).
- **Shot drawer overlays the page.** `position:fixed`, from the header's bottom (`top: var(--hh)`) to the window's bottom, min(720px, 50vw) from 1100 px up, full width below; no margin on header or main, so nothing behind it moves. First screen (`#dnow`): the frame in use (start, end, kept clip; with no approved start, up to 3 candidates with "Use as start"), the stills-check verdict (`#dverdict`), Make clip (or the beat link) and Make in ChatGPT, the missing-prompt note, and one summary line (`#dsum`). Then closed sections (`details.dsec`, in this order): Shot spec (feeds the prompts), Blocking (Open scene sheet first, Technical view folded), Video prompt (one line, Edit opens the editor), Other versions (API frame buttons, scene reference, candidates, rejected folded), Clips (latest 2 and the kept one; older and rejected folded), Your note, History (take log, Remove shot). Which sections are open survives Studio's refreshes and resets for a new shot.
- **Media caps by role,** against `--avail`: drawer frames 42%, candidates and review media 50%, beat anchors and takes 60%, maps 90%; `object-fit: contain`. The Cut player is absolutely positioned inside `.cutstage` (the column's height less the "Play all" row), so the whole video, Play all and Save as one mp4 (pinned in the right column's footer) are always on screen.
- **Cards:** the beat line is `.cbeat`, two lines then ellipsis, full text on hover (it used to share the Beats tab's `.beat` box style). Lyric and feeling line also two lines.
- **Wording for Grace.** `ui.plain_msg()` rewrites pipeline messages (estimate errors, job reasons): "Use --again for another take" becomes "Press “It's a new take: allow it” for another take"; `(or --force)`, other flags and `lgc.py ...` commands are taken out. The page's `plainMsg()` does the same for NEXT lines and the cost window.
- **State additions per shot:** `check` (newest stills-check verdict from `structure/stills-check*.md`: `verdict`, `still`, `file`, `date`, `stale` when a start still came in after the check), `end_planned` (`lgc._end_still_named`), `clips_latest` (clips newest first).
- **Make ChatGPT job** (Shots tab filter row, `#gptjob`; ChatGPT tab panel, `#bjob`). The window (`jobDialog()`, plan from `jobPlan(S)`) offers three groups: start stills for every shot without an approved start (ticked), end stills for shots with an approved start and no end frame (group off; ticked inside where the plan names an end still), and the shots marked FIX or REDO in the latest stills check (group off). POST `/api/stillsjob {keys}` (behind the Origin check like every POST) runs `stillsjob.build_job` and returns `{ok, path (Mac), local, paste, included, skipped:[{key, why}], notes}`; keys must look like `S03_start`, at most 80. It writes only the job file (`structure/stills-job-<date>-<keys>.md`); if the project has no `media/inbox` folder it makes that empty folder (and removes it again when nothing was written). The result shows the paste line with Copy (copied already), Open ChatGPT, the job path with Show in Finder, and every skipped still with its reason (a master not approved, the inbox already holding that file, no approved start for an end still).

### 12.z Project shelves (Nov 27, 2026)
Tests: `tests/test_shelves.py`.
- **Field.** `project.shelf` in project.yaml: production | inventory | parked; absent or unknown reads production (`ui.shelf_of`). Done is derived (`lgc.progress` phase done, or the release gate done or waived) and wins over the field.
- **`ui.upcoming()`** adds `shelf` (production | inventory | parked | done) and `shelf_file` (the field, production when absent) per project; an unreadable project is shown In production with its error. Sort: `ui.home_key` = shelf rank (production 0, inventory 1, parked 2, done 3), then phase (furthest first), gates done, title.
- **Projects menu** (`renderUpcoming()`): "In production N" open, then `.shelf` sections with a `.shelfh` button "Inventory (N)", "Parked (N)", "Done (N)", closed unless `localStorage["shelf-open:<shelf>"]` is "1" (reads and writes in try/catch; `shelfOpen`, `shelfSave`). `shelfOf(p)` falls back to the old `state` for an older server. Video ideas follow, unchanged.
- **Card menu.** `.upmenu` (⋯) on each card toggles `.shmenu` with three buttons; clicks stop at the menu so the card does not open; a click anywhere else in the list closes it. A button POSTs `/api/shelf {id, shelf}`, toasts, and re-renders the list.
- **`/api/shelf`** (POST, Origin check) runs `ui.set_shelf`: id must be an existing project folder name (letters, digits, `_`, `-`), shelf one of the three; under `LOCK` it reads project.yaml, `ui.shelf_text` makes the change, and the file is written only if it differs. `shelf_text` replaces the value on the `shelf:` line at the project block's own indent (keeping its comment), or inserts `shelf: <x>   # production | inventory | parked ...` after a one-line `id`/`title` (else straight under `project:`); flow-style `project: {...}` gets `, shelf: x`; line endings follow the file. It parses before and after and raises if the shelf does not read back or anything else in the file would change (top-level or nested `shelf` keys are left alone).
- **Opening project.** `ui.serve(pid)` sets `H.pid = ui.open_pick(pid)`: `pid` when it is In production and not done, else the first In production project by `home_key` (reads only project.yaml for the shelf, loads In production ones in full; about 0.6 s with 27 projects). Falls back to `pid` when nothing is In production or on any error.

### 12.w OpenAI stills (Nov 27, 2026)
Tests: `tests/test_openai.py`.
- **Still models.** `images.still_models()`: `rules/models.yaml` `images:` entries with `provider: atlas | openai` over `images.STILL_FALLBACK`. `openai_flare` (`gpt-image-2.5-flare`), `openai_sunburst` (`gpt-image-2.5-sunburst`), `atlas_flare` (`openai/gpt-image-2.5-flare/edit` on Atlas). Fields: `model, label, quality, sizes {aspect: WxH}, usd_per_1m {text_in, image_in, image_out}, est_tokens {out_per_mp {quality: n}, image_in_each, text_chars_per_token, margin}` (OpenAI) or `usd_per_image` (Atlas); optional `extra` (any other API field).
- **Resolution.** `images.resolve_still_model(p, env, picked)` -> (id, picked | project | studio): `--model`, else `project.still_model`, else `openai_flare` when `images.openai_key(env)` is non-empty, else `atlas_flare`. Unknown ids exit with the known list.
- **Frames.** `images.cmd_frames(..., model=None)`: key check first for OpenAI (`OPENAI_KEY_MSG`), `frame_plan()` builds refs, prompt and base name for every provider (OpenAI masters by `openai_masters()` = `videogen.shot_masters`, raising `MissingMasters`, which writes `skips.jsonl` unless dry and exits "WARNING SKIPPED ..."), at most 16 images, `estimate_still()` per image times n, budget refusal, then `make_stills()` (OpenAI: one `openai_image()` call for n; Atlas: one `atlas_image()` per image), `save_still()`, `log_still()` (sidecar, takes.csv, and for OpenAI a `jobs.jsonl` line `{pid, shot, type: still, provider: openai, model, still_model, quality, size, state: done, est_cost, cost_usd, cost_src, usage, usage_images_in_call, file, submitted, finished, version}`). The dry run prints `[dry run] <base> at <size>: <n> image(s), est $<x> · model <id> (...)`, which `ui.estimate` parses.
- **HTTP.** `images._openai_http(key, url, form, files, json_body)`: curl with `-K -` (the Authorization header as a config line on stdin), `--form-string` for fields, `-F 'image[]=@"<path>";type=<mime>'` for files, JSON from a temp file; returns (status, JSON). Proxy from the environment. `OPENAI_BASE_URL` (.env) overrides `https://api.openai.com/v1`. `_scrub()` removes the key from any message.
- **Cost.** `estimate_still(spec, size, n_refs, prompt)`; `usage_cost(spec, usage)` from `input_tokens_details.text_tokens / image_tokens` and `output_tokens` (no split: all input at the image rate; cached discounts not applied). Each image of an n-image call gets the call's cost / n.
- **Studio.** `ui.still_info(p)` adds `still_model, still_model_src, still_model_error, still_models [{id, label, provider, quality, size, each, each_text}], openai_key_set` to the state. `ui.still_check(pid, body)` has `model_check`'s shape (plus `still: True`), so `estimate` (frames) returns `model_check` and `needs_model_ok`, and `spend_now` refuses a different still model without `model_ok`. `_frame_args` passes `--model`. The token keeps the estimate (4th element) for the running-task budget. Page: `clipBodyDefault` fills `body.model = S.still_model` for frames; `clipModelPlan` and the footer tick work unchanged; the frames window shows the model box, How many, and the Still model menu under More options (`MSRC3` says where the model came from); `stillEach(S)` and `stillLabel(S)` label the drawer buttons. `scene_master` uses the resolved still model too.
- **Template.** `still_model: __STILL_MODEL__`; `lgc.cmd_init` writes `openai_flare` if the key is set, else removes the line.

### 12.x Craft layer (Nov 14, 2026)
Design rule (Grace): Studio builds habits without bloat. Only one thing is typed (the feeling line); everything else is automatic and never blocking. Learning and coaching happen in chat; references live in the project doc claude/craft-notes.md.
- `shots[].intent` (Grace's words only) → `lgc.mood_line()` → "Mood: …" in `video_prompt()` and per shot in `group_info()`. `shots[].mood_line: false` turns it off.
- `ui.camera_note(intent, prompt)`: keyword table `ui.FEELINGS` (feeling words, clashing camera words, what usually reads better). Free, no LLM.
- `ui.craft_hints(d, shots)`: per-shot hints from timings, framing and prompt text (`_MOVES`, `_MOTION`, `_VAGUE`, `_CROWD`, `_CONTACT`, `_BODY`). Returned as `shots[].hints` and in the estimate's `feelings[].hints`.
- `ui.model_stats(fclass)`: keep rate and cost per keeper per model from every project's takes.csv (keeper yes/no only).
- `images.ref_legend()` / `master_label()`: "Attached images, in order: …" appended to frame prompts.
- World colours removed 2026-11-26: Studio no longer adds `pipeline/universes/<project.universe>.yaml` `magic:` to any video or beat prompt (`lgc.universe_magic` is gone; `project.magic_line` is no longer read). The universe file is reference only; each character's effect colours live in its bible and go into a shot's `motion_prompt` only when the shot shows them.
- Dreamina cost: `videogen.dreamina_rate(env)` reads `video.seedance_dreamina` in rules/models.yaml (`credits_per_sec` by Dreamina model name, `dreamina_model` priced when `DREAMINA_MODEL` is unset, `usd_per_credit`; `DREAMINA_USD_PER_CREDIT` in .env overrides). The dry run's plan line, `/api/estimate` items (`credits`, `cost_text`) and `total_text`, and the Make clip window show "about N credits (about $X)", or "cost in Dreamina credits, rate not set"; never $0.
- `rules/story-check.yaml` `common:` adds the emotion curve, vertical checks, per-shot purpose and human anchor.
- API: POST /api/intent {shot, text? | mood_on? | skip?} → {ok, note, intent}; /api/estimate also returns feelings and model_stats.

### 12.v Auto-fix in the stills check (Nov 28, 2026)

`bin/autofix.py`, run by `stillscheck.run_autofix()` (Studio's Run stills check; on the command line `python3 bin/stillscheck.py <id> --run --autofix`). Reads the check file's fenced `autofix` block (`<shot> start|end | FIX|REDO | auto|needs Grace | still; refs | fix line or reason`, see `team/stills-check-method.md`). FIX: `lgc.py frames <id> <shot> [--end] --model atlas_flare --fix <still> "<line>" [--fix-ref <ref>]...` (the still first, then the references). REDO: `lgc.py frames <id> <shot> [--end] --model atlas_flare --n 1`. Re-check: `stillscheck.run(pid, items=[{shot, stills, end}])` on only the new stills (plus a waiting end still). Settings: `team/settings.yaml autofix {enabled, max_usd, rounds, still_model}`; a project may set `autofix_still_model`. Guard before every request: run total + rate <= max_usd and rate <= cap - spend - pending (`lgc.cap_of`; a free project never spends). State: `structure/autofix.json` (`run`: state running, paused, done or failed, spent, max, checks; `shots`: running, fixed, stuck, grace or paused with round and reason); `ui.state` passes `shots[].autofix` (a stuck, grace or paused entry is dropped once a still of that shot is newer). Routes: `/api/stillscheck` (check then auto-fix, one task), `/api/autofix_continue` (a paused run, a new allowance), `/api/stillscheck_plan` adds `autofix`. Logging: takes.csv (`tool atlas`, `$0.044`, keeper candidate) and jobs.jsonl (`type still`, `provider atlas`, `autofix: {round, verdict, which}`).

## 13. Studio Room (Nov 26, 2026; spec `docs/SPEC-studio-room-v1-2026-11-26.md`, Phases 0 and 1 built; sequential turns and wider read access the same evening)

A Room tab in every project: a group chat where the team's seats answer Grace. Each seat reply is one headless Claude Code call (`claude -p`) started by Studio on Grace's Mac, on her Claude plan (the same allowance as her Claude chats; no bill). Seats read and advise; nothing a seat says spends, posts, sends, deletes or moves anything (approval cards are Phase 2).

**Files.**
- `team/roster.yaml`: the 28 seats (id, name, avatar, lead, is_lead, role, card, language zh/en/match, default room/on_call, model, forced_by topic words, owns, handbook note, optional kb_dirs). `team/cards/<id>.md`: one short card per seat. `team/house-rules.md`: the rules every seat gets (the system prompt). `team/presets.yaml`: listening sets (default = the five leads; roundtable, music_video, etsy, wordless_film). `team/settings.yaml`: `daily_calls_cap` (null = off), models (Sonnet), `max_parallel` 4 (not used by Room turns since seats speak one at a time; kept for tasks), `wave1_cap` 6, `wave2_cap` 2, `seat_timeout_s` 120, `read_dirs` (folders seats may read, relative to lolitagc), `max_turns` 8, `claude_path`, the `cli:` switches for every flag still to verify, `limit_patterns`. `team/claude-settings.json`: the `--settings` file (read deny rules for `.env`, `.env.*`, `.tiktok_token.json`, `.dreamina.json`, `*token*.json`, `*secret*`, `*credential*`, `*.pem`, `*.key`, `_to_delete` anywhere, `~/.ssh`, `~/.claude`, `~/.codex`, plus absolute rules for this Mac's `lolitagc/_to_delete` and `pipeline/.env` that `room.ensure_team_files()` adds if missing; hooks off).
- Written by Studio: `team/usage.jsonl` (one line per Claude call: room, turn, kind, seat, model, ok, ms, usage tokens, `total_cost_usd` kept only to compare calls, never shown as money), `team/setup.json` (last setup check; no secrets), `team/pause.json` (usage-limit pause), `team/.run/` (system prompt per turn; the setup check's scratch folder with a decoy `.env`).
- Per project, `projects/<id>/room/`: `room.jsonl` (append only, one JSON line per message: id `m_<date>_<time>_<hex>`, ts New York, room, turn, wave, speaker grace/seat id/studio, kind message/pass/system/pin, text, attachments, meta with model, ms, usage, ctx, loop_in, questions), `room.yaml` (optional: `listening`, `preset`, `called_in`; Studio writes only `called_in`, when Grace says "bring in <seat>" or "call <seat>" in the Room, and `room.py remove` takes a seat out), `decisions.jsonl` (pinned decisions), `attachments/`, `ctx/<turn>.md` (the pack each wave used). `fingerprint()` skips `room/`.

**A turn.** Grace's message is appended; Studio builds the context pack once (lgc.py status with NEXT, what the seat can read, the no-browser line, open questions and decisions including pins, project.yaml keys, story files, beats, shots, blocking flags, recent takes and jobs, a file index, the roster, the room so far, attachments with absolute paths). `turn_order()` then sets who speaks and in what order, with no model call: the owner goes first (the strongest `forced_by` match, else a listening seat Grace named, else the listening lead whose `owns` words fit best, else a rotation of the listening leads by turn number); called this turn (at most `wave1_cap` 6) are the owner, the listening leads, topic-forced seats, other listening seats (the rest named as skipped); after the owner come the other forced seats, then the rest in rotation order. **Seats speak one at a time** (`run_one`): each prompt adds "Replies above yours this turn" (every bubble, PASS and Studio note so far, with loop-ins and questions) and the turn rule (read the replies above, PASS if your point is made, never restate a point or question, add only a fact, a disagreement or a next step). Each bubble posts when its call ends. Then at most 2 looped-in seats (the rest in "Also asked for"), also one at a time, then the chair (Chief of staff), which may only add a fact correction, the work it is doing or the decision Grace must make; `chair_filter()` drops a chair question already asked by a seat this turn, and a chair with nothing left is a pass. A message sent during a turn waits for the next turn. Stop cancels the seat thinking (SIGINT, SIGTERM after 5 s) and every seat still waiting; finished bubbles stay, a reply that comes back after Stop is not posted. A timed-out seat gets a grey line and the next seat speaks. A turn cut off by a restart is closed with an "interrupted" line when the server starts. The pack is saved once per turn (`room/ctx/<turn>.md`); each bubble's meta keeps `seen` (ids of the lines above it) and `note`, so the context view rebuilds what that seat had; `turn_end` keeps the plan. `GET /api/room` adds `pending` (seats still to speak) for the "Next:" chip.

**A seat call.** Working folder = the project folder; prompt on stdin; `claude -p --output-format json --json-schema <schema> --model sonnet --system-prompt-file team/.run/<room>_<turn>.system.md --tools Read,Grep,Glob --disallowedTools Bash Edit Write NotebookEdit WebFetch WebSearch mcp__* --permission-mode dontAsk --permission-prompts none --strict-mcp-config --mcp-config {"mcpServers":{}} --settings team/claude-settings.json --max-turns 8 --no-session-persistence --add-dir <read_dirs>` (default: `pipeline/projects`, `pipeline/rules`, `pipeline/docs`, `pipeline/team`, `lolitagc/library`, `lolitagc/kb`, as absolute paths; `read_dirs()` refuses anything outside lolitagc, lolitagc itself, the pipeline folder itself, `_to_delete` and hidden folders; roster `kb_dirs` are only added when not already covered). Never `--bare` (it would need an API key). Environment: Studio's own minus `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL`, `CLAUDE_CODE_USE_*`, `CLAUDECODE`, every name in `pipeline/.env` and the CF_, ATLAS, FAL_, EIGEN_, DREAMINA_, TIKTOK_ families; PATH gets `~/.local/bin` and Homebrew. The reply is `structured_output` ({reply, loop_in, checks, proposals}, the chair adds questions_for_grace), or the plain result text (`PASS`, `LOOP IN: Seat (reason)`).

**Claude found and ready.** `find_claude()`: `LGC_CLAUDE` (tests), `settings.yaml claude_path`, PATH, `~/.local/bin/claude`, `/opt/homebrew/bin/claude`, `/usr/local/bin/claude`, `~/.claude/local/claude`. Setup check (`room.py check`, `POST /api/team/setup`, and before the first turn): found, version at least 2.1.259, `claude auth status`, not billing an API key (auth status fields, `~/.claude/settings.json` apiKeyHelper or env block, the smoke call's `apiKeySource`), a one-word smoke call. `room.py check` adds one seat-shaped call with every Room flag beside a decoy `.env`; it also asks for the first line of `docs/DECISIONS.md` (should work) and a decoy in `lolitagc/_to_delete/.room-check/` (must be denied). A good check is reused for 30 minutes; after a seat error the next turn runs the smoke call again.

**Usage.** "Today: N turns, M seat calls" in the Room's right column; counted from midnight New York. With `daily_calls_cap` set, new turns are refused at the cap with a chair line (off by default, Q3). A usage-limit error (matched by `limit_patterns`) pauses every open room until Try again (`POST /api/room/resume`, `room.py resume`).

**Routes** (all in room.py, routed first in ui.py, so they never change `H.pid`): `GET /api/room?room=&after=` (new lines, running, in-flight seats, queued, usage, setup, pause, listening; roster on the first call), `GET /api/room/ctx?room=&id=`, `GET /api/team?room=`, `GET /api/team/setup` (cached), `POST /api/room/send {room, text, attachments}`, `POST /api/room/attach?room=&name=` (raw bytes, `application/octet-stream`, 25 MB), `POST /api/room/stop {room}`, `POST /api/room/pin {room, id}`, `POST /api/room/resume`, `POST /api/team/setup` (runs the check; one small call). Room POSTs need `Content-Type: application/json` (uploads: not text/plain, form or multipart). **Every POST in Studio**, old routes included, is refused unless its Origin is `http://127.0.0.1:<port>` or `http://localhost:<port>` or absent.

**CLI.** `python3 bin/room.py check | ask <project> "<text>" | pack <project> ["<text>"] | show <project> [N] | resume`. `pack` prints the first speaker's whole prompt and the speaking order without calling Claude or writing anything.

**Tests.** `python3 tests/test_room.py` copies the pipeline code into a temp folder, makes two test projects and runs everything against `tests/fixtures/fake_claude` (no real call). The real seat behaviour (permissions, structured output, usage limit text) is checked on the Mac with `room.py check` (`docs/ROOM-first-run.md`).

Not built yet: proposal cards and Studio-run checks (Phase 2), Team panel, call in by hand and tasks (Phase 3), General room, copies, summaries and import (Phase 4).

## 14. Audience Check

**Phase 1.** Projects > Video ideas has a full page per idea. The page resolves TikTok share links and uses public oEmbed metadata where available. The free lookup saves the canonical link and research question. It does not need a project or a paid pull. The public preview does not require a comment total.

**Approval and recovery.** The estimate uses the smaller remaining balance from Studio's monthly budget and Apify's account limits. The browser approves a short-lived, single-use quote. Studio sends both the approved dollar cap and the item cap to Apify. One worker at a time stores each job under `audience/jobs/` and the charge ledger under `audience/pulls.jsonl`. After a restart a known run ID is polled again. An uncertain start with no run ID is held for review to avoid a duplicate charge. A pull retry may only use the unspent part of the original approval. A reading retry uses the saved sample.

**Evidence.** Studio checks comment order before retaining the most-liked comment per known author and removing handles. Only anonymous evidence is saved under `audience/readings/`. The Research strategist suggests requests and a test, and Studio derives counts, likes, and quotes from the sample. An unverified order lowers confidence. Results remain attached to the idea.

**Setup and tests.** Use the masked Apify field in Studio. Account verification reads limits without starting a run. `python3 tests/test_audience.py` covers link validation, approvals, recovery, charges, anonymization, and evidence with simulated providers. The first live smoke test used the 武当 share link with a 10-comment limit and a $0.05 cap. Apify returned ten usable comments and reported $0.00. Samples under twenty comments receive no confirmed sort order.

**Phase 2.** Approve or edit one proposed test on the idea page. Studio keeps earlier test versions and readings when you change the angle or set an idea aside. Before quoting a paid pull it checks saved readings for the same video. The same idea reopens its reading. Another idea may use it as background or order a fresh pull after a separate choice and spend approval.

Starting a project snapshots the approved test in `project.yaml`, adds one settled Room pin, and shows it on the Projects card. In Story, record the publication date or use an explicit `release.posted_on` date from project metadata. On the read day, enter the metric count and views. Studio records pass, fail, or no read if views are below the approved minimum. Reopening the project does not create duplicate pins or replace the project's test with later idea edits.

## 15. Edit learning and production references

**Edit learning.** Locking an export still requires the exact file to pass its checks. The lock dialog can record technique ratings for a selected style. A rating on a timed effect marker stays on that render and follows an export made from that snapshot. Confirming writes project feedback before publishing the style evidence. The append-only evidence file is `kb/craft/technique-feedback.jsonl`; the technique tool merges it with the base YAML, preserves the seed guidance, and renders the evidence and film verdicts to `techniques.md`. The project can also nudge a style from Cut > Plan settings > What Studio has learned. The planner reads the weighted style labels.

**Fight module.** New project can enable staged-fight planning. NEXT checks the craft reference study list and the project's beat map. Fight projects receive additional story-review questions. An explicitly marked main impact can guide the story peak unless the shot list already designates one. When a single beat-map row matches the kept shot and available timing, it can guide an in-place speed change or hold within the style and section effect limits. Other beat-map entries remain visible as review cues. The Editor receives the map cues for the exact render. `lgc.py beatmap <id>` drafts a table; `--write` only creates a missing map. `tools/techniques.py phase 击中` and `tools/techniques.py anchor hero` filter the deck.

**Character bibles.** Each project can keep `bibles/characters.yaml`. Studio matches entries using structured shot characters or blocking and can resolve aliases. An approved reference master is required to approve a bible. Story shows draft and approved lines and has a separate prompt-insertion control. A shot can use `character_states` to replace a character's default pose or costume-state detail while keeping the base identity. Drafts and existing prompts remain unaffected until insertion is enabled.

## 16. Studio reliability and maintenance

Studio stages source document replacements and stores the prior files in `source/.document-backups/` before publishing the replacement. Core project, review, shot, group and take edits use atomic replacement, with a hidden previous copy for recovery. CLI and Studio take-ledger writers share a per-ledger lock. Recovery files do not appear in the asset browser.

Video submissions reserve their signature in the job log before calling the provider. A missing receipt leaves an unconfirmed entry. Studio holds any identical retry until it can be checked. The Jobs tab allows marking it failed after checking the provider. For Dreamina the configured credit-to-dollar rate now applies to estimates, caps, and the credit charge ledger.

The Scenes tab keeps the declared line of action in its auto crop. A manually configured crop remains fixed, with a note when the line is beyond the sketch. Run `lgc.py ingest <id> <fallback-key> --by-name` to keep recognized filenames and use the fallback only on unrecognized files.
