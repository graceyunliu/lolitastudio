# Fight wiring: code changes for the pipeline chat (Nov 30, 2026)

From the 长风谣 production chat. Grace (04:07): fight references must be "triggered and used during the production process", not only logged in the kb. The kb, rules and cards part is done (see CHANGELOG 2026-11-30 04:20). These code changes are left to the pipeline chat, per the CHANGELOG rule. Nothing in `bin/` was touched.

## Implementation

Studio now offers the fight module in New project, checks unstudied references and missing beat maps in NEXT, adds fight questions to the story check, and passes map cues to the edit planner and Editor review. Compatible speed cues and one freeze can share a continuous shot when contiguous map rows match its planned start and end within half a frame. A repeated shot can have separate cues for the cold open and for its later appearance. The combination keeps the shot length and uses one effect slot. When clip sound is enabled, source sound pauses only for the held frames and the song continues. Timing mismatches and shots with transitions remain review cues. The deck shows phase and anchor tags and exposes both filters. The beat-map command only writes a draft when explicitly asked and never overwrites a reviewed map.

Studio’s cut gate identifies itself as a gate review and gives the Editor the fight guide and the timed rows from the project map. Interactive Rooms follow the production Room reference rule. The plan calls out shots where a multi-part speed or freeze cue needs timing review.

## Done without code

- `kb/craft/fight-rhythm.md`: phases, seed timing, phrase rules, deck cards per phase, study log table.
- `kb/craft/sources/fight-refs/`: drop folder with a README (clip plus a `.txt` line on what Grace likes).
- `rules/lessons.yaml` L070 to L072, trigger `{module: fight}`: they already show under "rules in play" in `lgc.py status`.
- `projects/changfengyao/project.yaml`: `fight` added to modules.
- Editor and Cinematographer cards read `fight-rhythm.md` on fight projects.

## Asked of the pipeline chat

1. **New-project form:** a "fight" checkbox next to "historical" in `ui.py` (around line 719), so new wuxia projects get the module. Optional: auto-add `fight` when any shot's beat holds `[CLASH-FX]`.
2. **NEXT steps (`next_steps` in lgc.py), only when `fight` is in modules:**
   - At any phase: if `kb/craft/sources/fight-refs/` holds a video whose file name is not in fight-rhythm.md's "Reference clips studied" table: `Claude: study N new fight refs (kb/craft/fight-rhythm.md)`.
   - Structure or plan gate: if `structure/beat-map.md` is missing or has no 锣鼓 phase (no 击中 in it): `Claude: write the fight beat map (structure/beat-map.md, kb/craft/fight-rhythm.md)`.
   - Edit gate: the existing edit-plan line adds "and, for a fight, structure/beat-map.md with kb/craft/fight-rhythm.md"; if edit-plan.md exists but never names beat-map.md, add an Editor step to fix that.
3. **Story check:** `rules/story-check.yaml` gets a `modules: {fight: [questions]}` block and `cmd_storycheck` prints it. Suggested questions: does each phrase end on an impact then a pose; does each phrase peak bigger than the last; does the main impact sit on the song's peak; is any still beat over 3 s on the loudest music.
4. **Edit planner:** `edit_plan.py` / `autoedit.py` read `structure/beat-map.md` when present: impact rows are cut points, speed column feeds ramps and the freeze, 亮相 rows are holds.
5. **Deck tool:** `tools/techniques.py phase <phase>` lists the cards fight-rhythm.md names for a phase (or a `phases:` field on cards, if you prefer it in the deck).
6. **Later, after the study:** `lgc.py beatmap <id>` builds beat-map.md from shots.yaml plus the song map and flags rule breaks. Not before: the rules are seed until Grace's reference fights confirm them.

## Added 2026-11-30 08:30 (batch 3)

7. **Deck tags:** `techniques.yaml` now has `anchor:` (16 cards) and `phases:` (37 cards). `tools/techniques.py` should show both on `techniques.md` and offer `techniques.py phase <phase>` and `techniques.py anchor <anchor>`; `check()` should accept only the values listed in the YAML header.
8. **Seat cards point at kb files in gate jobs, but the Nov 28 rule says only the Creative director, Cinematographer and Production designer read the kb in production rooms.** Room code may need to tell a seat whether it is in a room or a gate job, so the cards' gate-job reads still happen.
