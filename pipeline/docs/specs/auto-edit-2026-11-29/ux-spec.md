# Auto-edit in Studio: requirements (v4, ready for build)

Owners: 🖌️ Product designer (this file), 🛠️ Lead engineer (`tech-spec.md`). Version 4.1, 2026-11-30 (New York): adds what Grace's 7 music video references taught (`kb/craft/mv-edit-study-2026-11-30.md`): rules 10 to 13 and R18. Replaces v1 to v3 (Nov 29 and 30; v3 kept in `lolitagc/_to_delete/kb-camera-dedupe-2026-11-29/ux-spec.v3.md`). Built from the jiuweihu4 dry run (`dryrun-jiuweihu4.md`), Grace's comparison with TikTok's autocut, and her notes on Nov 29 and 30. Build in the pipeline chat; read `README.md` first.

## Goal

Studio makes the edit. Grace sets the direction and gives the song, approves a plan, watches, and reacts in plain words. Studio revises and learns, so each film's first cut is closer to her taste. The goal is a good finished film, not keeping every generated second.

## Principles

1. **Studio drafts, Grace reacts.** The Cut tab opens on a plan or a cut, never an empty list.
2. **Two checkpoints.** Approve the plan; watch the final. Everything between runs on its own, reviewed by the team.
3. **The song drives the structure.** Beats set the cut points; the loudness curve says where the biggest moment goes.
4. **Repair before style.** Hide what generation got wrong inside a scene before adding any style move.
5. **Effects live in the transitions.** Inside shots, one marked moment per film (the signature) and only what the section's feeling needs.
6. **Every decision has a reason in plain words**, naming the move in Chinese and English ("甩镜 whip"), never ids, paths or JSON.
7. **Any reaction teaches.** A tap, a note, a manual change. Small enough for one person: about 10 seconds of verdicts per film, no dashboards, no models to train.
8. **Inside Studio.** Only unconnected apps stay outside (ChatGPT stills, the Dreamina website, posting), and their files come back through the inbox.

## The edit process (what Studio runs, in order)

| Step | Who | What happens |
|---|---|---|
| 0. Inputs | Grace, once per film | Kept clips (Shots tab, or files dropped in `media/inbox`); the song section (an audio file or a TikTok export with the sound); the **project direction** (one line: "the Douyin feel", "quiet and slow"); format and style (set at the start of the project; Studio asks if the style is empty). |
| 1. Measure | Studio | Clips: dead stretches, peak moments, camera moves, colour, last-to-first frame matches. Song: tempo, beats, half-beats, loudness curve. |
| 2. Repair pass | Editor seat | Finds generation flaws inside each scene (frame-level sheets at every same-scene join and at the end of every long clip, plus the measures) and plans the repair in order: trim, then hide, then bridge. Flaws it can't fix become a regeneration card on the shot. |
| 3. Plan | Editor seat | The plan card: story in one line; sections with their feeling, placed on the song (biggest moment on the loudest stretch); shot lengths in beats; moves from the technique deck by feeling, style score and project direction; one signature move; one exploration move ("trying something new"); the repairs; the gaps. |
| 4. Approve | Grace | Approve, Change (a text box), or Not yet. |
| 5. Auto-cut | Studio and seats | Up to three rounds: build, render a preview, score it, Editor, Cinematographer and Creative director review frame strips, revise. Stops when the scorecard passes and no seat raises a new problem. |
| 6. Review | Grace | Player with the song, a section strip over the loudness curve, a marker per decision (repairs included). Tap a marker for its reason and 👍 👌 👎. Version cards, any two side by side. |
| 7. Notes | Grace, then Studio | "At 0:12 too long": Studio says what it will change, revises one round, and asks once whether the note is for this film, this style or always. |
| 8. Lock | Grace, then Studio | Export check; the verdict card (moves used, prefilled from her taps and notes); confirming updates the edit log, the move scores and the style lean. |

## Rules the planner follows (from the dry run and TikTok's autocut)

1. No song, no final cut: without one, Studio plans on a placeholder grid and says so on the plan card.
2. Shot starts land on a beat or half-beat (within one frame); for vocal songs they may land on the singing (vocal onsets) instead. Shot lengths are whole beats: default about 6; from 1 when the music pulses, up to 16 for a slow song when something moves inside the shot.
3. The film's biggest image sits on the song's loudest stretch; quiet sections get the quiet images.
4. No hook unless the project direction asks for one; open on the strongest story image.
5. Transitions take 1 to 2 beats and connect images: shape dissolve, light leak, match cut, occlusion first; white flashes only to enter a section. A transition starts on a beat and the new shot lands on a beat.
6. Inside shots: the signature move once, and at most one more effect per section, chosen by the section's feeling.
7. Repairs come first and never get undone by a style move. Losing seconds is fine.
8. Clips play at normal speed unless a ramp serves the feeling; no speed-up just to fit.
9. The project direction can bring in moves the style is unsure about, for this film only; it never changes the style's scores.
10. The cutting rate follows the loudness: faster cuts when the music is loud, longer shots when it softens. The first big effect lands on the music's entrance or drop.
11. One look per film (the style's grade); a change of tint only to mark a new section.
12. When the song has lyrics and Grace gives the lines, they go on screen line by line, inside the safe area, in Chinese and English; a new line can bring a new shot.L. One shot, one state: a segment either moves the whole time or holds the whole time; trim off the start-up and the slow-down (楊凡SuperAI, kb/craft/editing.md section 1). Say each thing once and end once: no second ending.

## Requirements

Each line has its test. "Must" ships in the first build of its phase.

| # | Requirement | Test | Priority | Phase |
|---|---|---|---|---|
| R1 | One edit file per project version: a list of segments (clip, pieces with speed, timed effects, transition in, repair, note). The Cut tab shows segments. Existing per-clip Cut settings convert to one segment each. | jiuweihu4's current Cut settings and montage-v11 both load and render without change in picture. | Must | 1 |
| R2 | One render engine for compile, render and auto-edit, with every segment key in tech-spec section 3 plus what compile does today (xfade transitions, smooth slow motion, crop position, letterbox, keep sound). | v12 rebuilt in Studio matches montage-v12.mp4 frame for frame at the joins (±1 frame). | Must | 1 |
| R3 | Song input: drop an audio file or a TikTok export; Studio measures tempo, beats, half-beats, vocal onsets and loudness; the Cut tab draws the loudness curve with beat ticks. | The jiuweihu4 song reference gives 136 bpm and the same beats as `tiktok-autocut-analysis.json` (±20 ms). | Must | 2 |
| R4 | Clip measures run when a clip is kept or ingested and are cached. | Measures for 8 clips finish in under 30 s on Grace's Mac; reused, not rerun, on the next plan. | Must | 2 |
| R5 | Project direction field (one line) and format and style, asked once. | The plan card quotes the direction; moves it lets in are labelled "your direction". | Must | 2 |
| R6 | Repair pass with frame-level join sheets; repairs written on segments; unfixable flaws become regeneration cards. | On jiuweihu4 it finds and trims her drop from the sky (S02) and the cliff figures sliding out of frame (S05_v1). | Must | 2 |
| R7 | Plan card per the rules above; Approve, Change, Not yet. | On jiuweihu4 with the song, the plan puts the ride on 15 to 21 s and opens with no hook. | Must | 2 |
| R8 | Auto-cut as a background job: up to three rounds, survives a Studio restart, progress line, notice when ready, nothing paid spent. | Kill Studio mid-round; it resumes from the last finished step. | Must | 3 |
| R9 | Scorecard: beat lock (share of cuts on a beat or half-beat), shot lengths in range, effect budget per section, no effect on a face, no flash on frame 1, no visible flaw at same-scene joins, every repair named, length on target, export check passes. | Each item is a pass or fail line on the version card. | Must | 3 |
| R10 | Seats review frame strips each round (Read can open images); their verdicts go on the version card. | The job writes strips into media/qc and each seat's reply names what it saw. | Must | 3 |
| R11 | Review screen: player with song, section strip over loudness, decision markers with reasons and 👍 👌 👎, version cards, side-by-side compare, undo to any version. | Tapping a marker on v12's light leak shows "光效擦除 light leak: exploration, never tried". | Must | 3 |
| R12 | Notes at a time, answered with the planned change, revised in one round; scope question once (film, style, always); style and always notes become rules. | "At 0:20 too slow" produces a version where that segment is shorter and says so. | Must | 3 |
| R13 | Manual adjust stays under each segment; a change after the draft is logged as feedback on that move. | Changing a speed writes one feedback line naming the move and the before and after. | Should | 3 |
| R14 | Lock: export check, verdict card, edit log row, score update, style lean update. | After lock, techniques.md shows the new evidence lines for each move used. | Must | 4 |
| R15 | "What Studio has learned" page per style: labels with reasons; a nudge counts as one verdict. | Nudging 闪白 in 仙侠 adds one evidence line with Grace's words. | Should | 4 |
| R16 | Inbox: dropped files matched to a shot by name or by asking once, filed as takes. | A Dreamina download named `jiuweihu4_S02.mp4` becomes S02's take without renaming. | Should | 2 |
| R17 | Plain words everywhere. | No id, path or JSON on any card unless details are opened. | Must | all |
| R18 | Lyrics track: Grace pastes the lyric lines; Studio times them to the singing (vocal onsets, then she can nudge a line), renders them as a text layer (HyperFrames, Chinese and English, safe area), and the planner may cut on line changes. | With the 为你而来 lines, each line appears within 0.1 s of its first sung syllable. | Should | 3 |

## Scores (agreed with the Data analyst)

Each move has a score per style from evidence lines that are never deleted: research or kb (weight 3, sets the start), Grace's verdict on a film (weight 2; liked or kept +1, okay 0, disliked or cut −1), team review (weight 1), retention (weight 1, only when three or more videos show the same pattern). Score is the weighted average. Labels: +0.4 or above prefer; +0.1 to +0.4 lean yes; −0.1 to +0.1 unsure; −0.4 to −0.1 lean no; below −0.4 avoid. Grace sees labels only. Example: cut on action in 武侠 starts at +0.8; one dislike gives +0.08 (unsure); a second gives −0.23 (lean no).

## Defaults for the two open questions (Grace can change them)

1. The plan waits for Grace's approval every time. A per-style "approve automatically" switch can come later, once she trusts it.
2. Keep a preview of every version; keep full renders for the last three and the final.

## Non-goals

Training models; statistics on single moves; A/B tests beyond two versions of an opening; analytics dashboards (retention patterns reviewed after about 50 posted films); sound design and mixing (the song is added in TikTok at posting); a free-form timeline editor (fine control is the adjust box; anything beyond goes to CapCut and the plan note says what).

## How we know it works

Grace's time per edit: plan approval about a minute, one watch, three notes or fewer. Notes per film fall over the first ten films. She keeps the first auto version more often over time. Rebuilding jiuweihu4 in Studio from its clips and the song gives a cut she rates at least as good as v12.
