---
library_setting: any
---

# Open-source video tools and agent skills (scouted, not installed)

Repos people pair with Claude Code or Codex for generating and editing video. ffmpeg-skill and HyperFrames are wired into Studio (2026-11-27); the rest are not installed. Star counts checked with `gh search` on 2026-11-26.

From: 20261127_dreamybot_top10skill, 20261127_boyun_jianjiskill, 20261127_lizhi_openfilm, 20261127_tiger_12skill (images in `sources/`).
Rule from dreamybot: "别全装，按你的下一步选" (don't install everything; pick for the step you're on).

## Worth trying, ranked for Studio

| Repo | What it does | Fit with Studio | Verdict |
|---|---|---|---|
| kajisho5/ffmpeg-skill (★11.6k) | 42 FFmpeg tools as a skill plus MCP server: cut, captions, reframe, loudness, platform exports, spec checks. Local, no keys | Studio already cuts with ffmpeg. Gives the edit seat ready commands for the export QC checklist in `editing.md` (loudness, aspect, black frames) | **In use (2026-11-27).** Vendored in `pipeline/tools/ffmpeg-skill`; its specs and safe zones power `lgc.py check`. Full skill runs through `pipeline/tools/ff` (own Python 3.12 and ffprobe 9.1, 2026-11-27) |
| ArcReel/ArcReel (★6.8k) | Novel or script to characters, scenes, props, storyboard, video and 剪映 drafts; keeps characters consistent across shots; tracks cost | Same shape as Studio's pipeline. Worth reading how it handles asset sheets, consistency and cost logging | **Study, don't adopt.** Read in full 2026-11-27, see below |
| heygen-com/hyperframes (★91k, Apache-2.0) | Write HTML, render MP4. Built for Claude Code and Codex | Title cards, 小红书 carousels turned into video, end cards with Chinese text added after generation (our rule: no Chinese in generated images) | **In use (2026-11-27)** as `lgc.py card` (template in `pipeline/templates/titlecard`, CLI pinned 0.9.102, telemetry off). Needs Node 22+ on the Mac |
| remotion-dev/skills | Official Remotion skills for Claude | Same job as hyperframes, React based. Pick one of the two, not both | Backup to hyperframes |
| openfilm/openfilm (★9.5k) | Codex-driven editor: brief, script and shot table, sample cut, full cut, timecode revisions, editable project | Its workflow is the useful part; copied into `editing.md` (sample first, revise by timecode) | **Adopt the workflow**, tool optional |
| feitangyuan/onetake (★4.5k) | Continuous one-take motion films with a continuity checker | Relevant to Eigen flythroughs (`flythrough.md`) | Read for the continuity check idea |
| FireRedTeam/FireRed-OpenStoryline (★3.8k) | Natural-language editing agent with reusable Style Skills | Style Skills idea matches our KB-per-seat setup | Read only |
| Alisa0808/vox-director (★3.2k) | Atlas Cloud plus ffmpeg paper-collage explainer videos | Grace already uses Atlas; a cheap test of a new format | Optional test |

## Skip for now

| Repo | Why |
|---|---|
| OpenMontage (★84k) | AGPL-3.0, 12 pipelines and 700+ skills; heavy and overlaps Studio |
| hypit, video-shotcraft, lemo-opuscar | Viral remakes and product ads, not our genre |
| video-use, sound-effects | Depend on ElevenLabs (paid); our shorts are mostly wordless |
| jianying-editor | Windows and 剪映 5.9 or older only |
| color-assist | Needs DaVinci Resolve plus resolve-mcp; revisit if Grace grades in Resolve |
| analyzing-video, video-to-shorts, srt-enhancer, audio-cleanup, video-add-b-roll | Small; ffmpeg-skill covers most of it |

## ArcReel vs Studio (read 2026-11-27: README, PRODUCT.md, GLOSSARY.md, workflows guide, agent profile, review subagents, edit-video skill)

**Same shape:** source → characters, scenes, props as reference sheets → script and shots → storyboard frames → video clips → cut. An agent runs each step; every step can be reviewed or redone; a cost estimate before spending, actual cost after; versions kept per asset and clip.

**Different job:**
- ArcReel is built for volume: 小说推文 (narrated, with TTS), AI漫剧 dialogue drama and product ads, many episodes, delivered as a 剪映 draft for a human to finish. Studio makes short, mostly wordless, music-led films where the taste is the product.
- No taste layer: no aesthetics KB, no lessons that fire on triggers, no blocking maps, scene sheets or join checks, no beat or music sync, no gates with Grace's sign-off, no team of seats.
- Providers: built-in Ark (Seedance), DashScope (Wan), Kling, Vidu, MiniMax, Gemini/Veo, Grok, OpenAI, plus custom endpoints and ComfyUI. No Atlas, fal, Eigen or Dreamina built in.
- Self-hosted Docker web app, single admin, AGPL-3.0.

**Worth borrowing (none built yet):**
1. **Footage review after collect.** A read-only reviewer looks at each clip's contact sheet with machine marks (BLACK, FREEZE, CUT) and reports per clip: usable, partly usable or not; the usable in/out range in seconds; versions ranked; regenerate or not and how to change the prompt; one line of cut reason. Studio checks stills (L067) but not clips this way.
2. **Image review categories:** broken anatomy or text, off the spec, off the prompt, character inconsistent with the reference sheet; and "fix with an edit (one-line instruction)" vs "regenerate (change the description first)". Close to our stills check; their wording is tighter.
3. **One approval per round:** each edit round ends with a change summary, links that jump to the exact second, and one checklist of paid regenerations with the total cost.
4. **Grid storyboard (多宫格):** several panels of one sequence drawn in a single image so faces and light stay consistent.
5. **Batch gate before a video batch:** pass, needs confirmation, or blocked (missing inputs), before any money goes out.

## ffmpeg-skill: what we can do now (tested 2026-11-27 on jiuweihu3, outputs in `pipeline/projects/jiuweihu3/media/tests/ffmpeg-skill-20261127/`)

Run on the Mac as `pipeline/tools/ff <tool>.py ...`. Kling clips are 724x1284 at 24 fps; renders are 1080x1920.

| Need | Command | Result |
|---|---|---|
| Compare takes side by side before picking a keeper | `ff grid.py S06_v1.mp4 S06_v2.mp4 S06_v3.mp4 --cols 3 --rows 1 --cell-width 480 --cell-height 854 --gap 8 --pad` | 4 s, labelled, plays in sync. Better than flipping between files |
| Slow motion on an emotional beat | `ff speedramp.py S06_v3.mp4 --segment 0-1:1.0 --segment 1-2:0.3 --segment 2-4.042:1.0` | Normal, then 30% speed through the block, then normal. Segments must cover the whole clip |
| Stretch a short generation into a long hold | `ff fit.py S06_v3.mp4 --duration 10 --method speed --smooth interpolate --fps 30` | Invents in-between frames; smooth on mist and slow moves, can smear on fast limbs and tails. About 2.5 min for 10 s |
| Seamless loop (Etsy loops, cover video, live wallpaper) | `ff loop.py S10.mp4 --duration 15 --crossfade 0.8` | The seam crossfades; good on slow aerials and mist |
| Horizontal version for YouTube | `ff fit.py render.mp4 --aspect 16:9 --width 1920 --fit blur` | The 9:16 film centred on a blurred copy of itself |
| 3:4 for 小红书 or the Instagram feed | `ff fit.py render.mp4 --aspect 3:4 --width 1080 --fit crop` | Crops top and bottom; check that faces stay in frame |
| English subtitles for TikTok viewers | `ff caption.py render.mp4 --srt en.srt:en --font "Noto Serif CJK SC" --size 15 --outline 1 --max-lines 2 --platform tiktok` | `--platform tiktok` lifts the text above TikTok's caption area. Size is in subtitle units: 44 filled the screen one word per line, 15 reads well. It splits long lines into two cues |
| GIF preview | `ff export.py clip.mp4 --preset gif` | 7 s became 12 MB; use 2 to 3 s for sharing |
| Did an export lose quality | `ff check.py new.mp4 --compare master.mp4` | Needs the same frame size to compare |

## AI music (from 白天Agent "中国AI音乐黑马登顶全球榜首，Suno被超了！", 2026-11-14, 281 likes, 471 saves, 63 comments; sources `sources/20261130_acemusic_01.jpg` to `_05.jpg`)
- **ACE Music v1** (acemusic.ai, ACE Studio team, closed online service) topped Artificial Analysis's vocal music leaderboard over Suno v6 in a blind listening test. Not the same thing as the open-source ACE-Step.
- **From the comments (users, not tests):** ACE follows a written structure (verse, chorus, interlude) more reliably than Suno; several found Suno still better overall and for Chinese lyrics (网易天音 behind both); one called ACE's arrangements dated; others suspected marketing. Downloads and commercial use need a paid plan on both (ACE about $10 a month; Suno's free tier allows few downloads).
- **For Grace:** her films use existing songs added at posting, so this matters only for original music (Etsy loops, a series theme, a 古诗词 song). If tried, write the structure explicitly and compare the same lyric on both.

## Research to watch (not usable yet)
- **MoviEdit** (Adobe and KAIST, 2026-11-06 post by 大模型知识分享; sources `sources/20261130_moviedit_01.jpg` to `_13.jpg`): edits a whole multi-shot video from one instruction ("replace the man in the trench coat with a woman in a turquoise dress") and keeps the change consistent across shots, up to about 15 s. A research model, not a product. If something like it ships, it could fix a costume or character drift across all shots of a film in one pass instead of regenerating each shot.
