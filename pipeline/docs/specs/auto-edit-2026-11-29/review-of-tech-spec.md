# Review of tech-spec.md against ux-spec.md v4

Reviewers: 🖌️ Product designer (PD) and 🗺️ UX researcher (UXR), 2026-11-30 (New York), before the Phase 1 and 2 build. Concrete issues only; each says what the tech spec is missing and what we ask for. The Lead engineer's answers are in tech-spec.md, section 10.

## Product designer

1. **Where the project direction lives (R5).** Section 6 has `POST /api/edit/direction` but section 2 has no field for it. Ask: one place, read by the plan card and later rounds, and quoted word for word on the card.
2. **Style names don't meet.** project.yaml says `style: stylized-cinematic-mythic-realism` (a folder in kb/craft/styles); the deck's scores are per `xianxia`, `wuxia`, `modern`. Nothing maps one to the other, so the planner can't read the scores. Ask: a stated mapping, and if Studio can't tell, it asks once (R5 "asked once").
3. **The plan has to be data, not only a page (R7).** `plan.md` alone can't draw sections on the loudness curve, and Phase 3 has to build from it. Ask: a structured plan beside the readable one, the same content.
4. **"Change" and "Not yet" in Phase 2.** The auto-cut is Phase 3, so the spec should say what each button does now. Ask: Approve records it (and the plan line "Approved by Grace:"); Change keeps her words and redrafts with them quoted; Not yet leaves the plan as a draft and the Cut tab says so.
5. **Inbox (R16) has no section.** It is in Phase 2 but has no matching rule, no endpoint and no word on videos (today's inbox takes images only). Ask: the name rule, the "ask once" step, and that a video becomes a take the Shots tab shows.
6. **Plain words (R17) on what the endpoints return.** `GET /api/edit/state` will carry card ids and file names. Ask: the card shows the deck's Chinese and English names and the shot's beat words; ids only under details.

## UX researcher

7. **Song measure blocks on an install.** Section 4 puts librosa into `tools/python312`, which needs Grace's yes, and R3's test needs it. Grace's Mac has neither numpy nor librosa there today. Ask: a song measure that runs on Studio's own Python and ffmpeg, so the song works on day one; librosa stays optional.
8. **Repair pass acceptance can't rest on a seat call alone (R6).** The test is "finds and trims her drop from the sky and the cliff figures sliding out". A seat may or may not see it on a given run, and tests can't call seats. Ask: say which part is code (join sheets, measures, flaws already recorded on a clip) and which part is the Editor's eye, and keep found flaws on the clip so every later plan starts from them.
9. **Where regeneration cards go (R6).** "Unfixable flaws become a regeneration card on the shot" has no file or screen in the tech spec. Ask: name the file and where Grace sees it in Phase 2 (at least on the plan card's gaps).
10. **R2's test compares against files made in another ffmpeg.** montage-v11.mp4 and v12 were rendered in the VM (ffmpeg 4.4); Studio renders with ffmpeg 9.1 on the Mac. A Mac render cannot match those files frame for frame even if the engine is perfect. Ask: the test compares the engine against the old renderer on the same machine (decoded frames at the joins and sample points), and against the stored files only as a closeness measure.
11. **Renders in the project folder.** montage.py keeps its temporary segment files in `projects/<id>/media/renders/_montage_tmp` and never clears them (they pile up; deleting is off). Ask: the engine takes a work folder; checks and tests render outside the projects.
12. **Plan card length.** The ux spec wants approval in about a minute. Ask: the card leads with the story line, the song bar with sections, and one line per section (feeling, shots, moves with reasons); repairs and gaps below; details folded.
