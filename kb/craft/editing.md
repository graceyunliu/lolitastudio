---
library_setting: any
---

# Editing (after the clips are generated)

How to cut, pace, join, grade and check Grace's films. The Editor seat reads this at the edit gate. Rules marked **proven** come from Grace's own productions (and live in `pipeline/rules/lessons.yaml`); everything else is from saved posts and is **untested** until a test log line says otherwise.

**Techniques are vocabulary, not defaults (Grace, Dec 6 2026):** "There's no universal default; they should be well versed in the common transition types and propose the one that fits the story at hand." The same for music and silence moves: know what can work and propose it for the piece. Transitions, sound moves and inserts live as cards in `techniques.yaml`, each with where it was seen.

## The edit, in order (Nov 30, 2026)
*Formalised from the jiuweihu4 dry run, Grace's notes and TikTok's autocut. Studio runs it (spec: `pipeline/docs/specs/auto-edit-2026-11-29/ux-spec.md`).*

0. **Inputs:** the kept clips, the song section, a one-line project direction, the format and style.
1. **Measure** the clips and the song (beats, half-beats, loudness).
2. **Repair pass** (section 0b): trim, then hide, then bridge.
3. **Plan** (section 0): feeling per section, placed on the song, moves from `techniques.yaml`, one signature, one exploration.
4. **Grace approves the plan.**
5. **Auto-cut:** build, score, team review, revise, three rounds at most. The first build is reviewed at the full frame rate before Grace sees it (section 0c); revisions at 2 frames a second.
6. **Grace reviews:** markers, 👍 👌 👎, notes at a time.
7. **Revise on notes**, asking once if a note is for this film, this style or always.
8. **Lock:** export check, verdicts, edit log, scores.

Film: these planner rules do not apply. Cuts follow lines, looks and decisions, not the beat; plan by scene, with `dialogue-scenes.md` (Cutting and sound).

Music video: planner rules: no song, no final cut; shots start on a beat or half-beat (for vocal songs, on the singing) and last whole beats (about 6; from 1 when the music pulses, up to 16 for a slow song when something moves inside the shot); the cutting rate follows the loudness (faster when loud, longer when it softens) and the first big effect lands on the music's entrance; no look or grade by default (add one only when the footage needs it or Grace asks, section 4), and one look per film when there is one, a change of tint only to mark a section; lyrics on screen line by line when the song has them, and a new line can bring a new shot (mv-edit-study-2026-11-30.md); the biggest image on the loudest stretch; no hook unless the direction asks; transitions of 1 to 2 beats that connect images (shape dissolve, light leak, match, occlusion) before white flashes; inside shots, the signature once and at most one more effect per section; repairs first; normal speed unless a ramp serves the feeling; the direction can bring in moves the style is unsure about, for this film only; one shot, one state (it moves the whole time or holds the whole time); say each thing once and end once.

## 0. Edit plan (before the first cut)
*From: Grace, 2026-11-29. Every edit starts with a plan, so no two films get the same effects by habit.*

The Editor writes `structure/edit-plan.md` before any `edit.yaml` or `montage.yaml`. The Creative director and Cinematographer read it; Grace approves it (the last line). No cut until it is approved.

1. **Story.** Read the treatment and the beat map. One line: what the film is about and what the viewer should feel at the end. Where the peak is (the song's peak).
2. **Material.** Watch every keeper frame by frame (a contact sheet every 0.5 s). Per clip: the usable range, the best moment (with its time), the dead parts, joins already inside the clip (occlusion, match), and flags (missing shots, story gaps).
3. **Feeling per section.** Name the feeling of each section and pick its recipe from section 1. Take the word from the beat map, where the Showrunner named it from the 情感词库 (`kb/story/emotions.md`), and read that entry before choosing tempo: the six recipes are starting points, and the entry says what this exact feeling is (Grace, Dec 7: pace, cut and line speed are decided late, in the edit, so the feeling must reach the edit). Two questions turn the entry into rhythm: is the feeling aimed at someone or at nothing (a target lets hits land and cuts push toward it; no target wants holds and space), and does it break out or hold back (release or restraint, and where the one release goes). Write the word and your answer to both in the plan's feeling line, so Grace can argue with it.
4. **Edit style and signature.** Pick the style (straight and painterly with section 2's rules, or a montage) and say why. Pick **one signature move** for this film; check the edit log below and do not reuse the last film's signature. List the techniques per section with the reason for each, and the techniques ruled out.
5. **Gaps.** What the material cannot do. Send it back to the beat plan or ask for clips; do not paper over it with effects.
6. **Length and sound.** Target length, the song section, the tempo.

Last line of the plan: `Approved by Grace: <date>` (or `not yet`).

## 0b. Repair pass (before the style moves)
*From: Grace, 2026-11-30: "our goal isn't to retain every second of video generated, it's to create a good finished product."*

The edit's other job is to hide what generation got wrong inside a scene, so the viewer never notices it. (A cut between two different scenes is meant to be seen; that is not a flaw.) Before choosing style moves, the Editor runs a repair pass:

1. **Find.** Look at every join between two shots of the same scene at frame level (a few frames before and after the cut), and at the end of every long clip, where drift collects. `tools/analyze.py` points at dead stretches and sudden jumps; the eye finds drift, identity changes and geometry changes. The flaw list is in `techniques.yaml` (`flaws`): drift, background drift, join mismatch, hidden jump, scene geometry, identity change, contact break, physics oddity, dead stretch, story gap.
2. **Trim first.** Drop the frames where the flaw shows, even if the shot gets short (`trim_to_clean`). If a clip comes back too fast, trim it in the edit; don't slow it afterwards. For calm scenes, asking for slow, deliberate motion can help.
3. **Then hide.** Crop it out of frame, cut on the action, cover it with an occlusion, a whip, a flash or a light wipe, or freeze before it breaks (`python3 pipeline/tools/techniques.py repair <flaw>` lists the moves).
4. **Then bridge.** A cutaway from the same place, or a match cut, when the two sides of a join won't meet.
5. **Say what can't be fixed.** A story gap or a flaw that fills the shot goes back to production as a regeneration, with the shot and the flaw named; the edit does not paper over it with effects.

Write each repair on the segment (`repair:` in montage.yaml: the flaw and what was done), so the team review can check it and the lesson can be learned.

## 0c. Review the first pass at full frame rate (Grace, Dec 10 2026, proven once)
*From: Grace, aurora-lake, Dec 10: "in the first editing pass, the whole video should be checked frame by frame, that's 24 fps. In revisions that can loosen to 2 frames a second." Studio's cut C was re-cut after a full-rate review and she said it was "definitely better".*

Two full-rate reviews: (1) every source clip, frame by frame, when it first enters editing (a new or replacement clip in a revision gets its own), and (2) the first finished cut, frame by frame, before it is marked ready, even when every clip was already reviewed. The first cut of any film is reviewed at the clip's own frame rate before Grace sees it. Later revisions may be checked at 2 frames a second. At 2 frames a second a one-frame flash, a short still and the exact frame a cut lands on are all invisible; they are what Grace sends back as "too long", "looks like a still photo" and "it jumps".

**Studio does this itself (Dec 10 2026).** The evidence is made automatically when a source clip first enters editing and when the first finished cut is built (`bin/frame_review.py`; `lgc.py check <id> [render]` is the command line entry to the same checks, `--frames fast` for a revision). You get complete, ordered contact sheets of every decoded frame, each tile labelled with its frame number and timestamp, findings outlined on the sheets (magenta jump, orange still run, red flash) without cutting the first-pass sheets down to those windows, and the same sheets shown in Cut review. Studio records which file was reviewed, which sheets you opened and the outcome. A review with a missing sheet or a failed scan is incomplete, so open every sheet before you answer.

1. **Open every sheet of the file you are reviewing.** Which pass it is comes from the file itself and the cut's review record (a new or replaced clip is always a first pass; an earlier `-check.txt` never makes a new clip or an unrelated cut a revision). A first pass is every frame; a revision of material already reviewed is 2 frames a second.
2. **Read each finding against the rendered timeline**: real shot boundaries, transitions, planned holds. Studio marks a finding "planned" when a cut, an effect or a hold of the plan lands there, and "inspect" when nothing planned explains it. A frame difference or a brightness spike only says where to look: hard jumps (JUMP 10) should be cuts you planned, still runs of 6 frames or more (STILL 0.9) read as a photo inside a shot, a brightness move over 20 (BRIGHT) is a flash or a hard cut between bright and dark. A near-still run through the final frame counts. You decide which are defects.
3. **Fix on the segment**: trim the still, put the cut on the first frame of the action, remove or soften the flash. The build re-scans. Send the cut when the flagged list is empty or each item is planned.
4. **Revisions**: the 2 frames a second sheets of the changed joins plus the re-run scan are enough.
5. **Frame rate**: a new edit whose source clips are all 24 fps is built at 24, chosen and saved before planning so the planner, frame-timed effects, preview and export share it. An existing edit keeps its rate; mixed or unknown source rates use 30 unless the project sets `edit_fps`. Grade changes are not part of this rule (L090 above stands).

Found on aurora-lake Studio's own cuts (render `edit-a7788d66...` C v1 and `edit-5a19f544...` C v2, both 675 frames, both carry the 11.13 s flash; C v2 has the 7 still runs, C v1 has 1): a one-frame pure white flash at the grab (YDIF 162, a glitch at speed), 7 still runs of 6 to 13 frames (she stands 0.7 s before the ice cracks, a 2.6 s sigh), the fall cut 0.6 s after it began. After the fixes: flash gone, one still run, the fall starts on the first frame of the crack.

## 1. Decide the feeling, then the rhythm
*From: 森漫AIGC "剪辑节奏×情绪" mind map (2026-08-31). Source: `sources/20261126_senman_jiezou_01.jpg`.*

- **Rhythm = how time is spent + how much information + where the emotion is going.** Viewers feel the change between tight and loose, not speed itself. Good rhythm breathes, has a focus, and has a peak.
- **What sets the rhythm:** shot length (shorter = faster) · cut frequency · camera speed inside the shot · how much is in the frame · where the music beats fall · sound effects and silence (silence is rhythm too).
- **Tempo and feeling:** fast = tension, excitement · medium = natural, clear storytelling · slow = immersion, restraint, loneliness, sorrow. Holding back then releasing lands best.

| Feeling | Recipe |
|---|---|
| tension | short shots + fast cuts + strong beats |
| tenderness | slow cuts + soft movement + white space |
| sorrow | pauses + empty shots (空镜) + quiet music |
| thrill (热血) | cut on the beat + match the action + build |
| suspense | delay the information + eyeline lead + sudden cut |
| romance | breathing rhythm + detail close-ups + gentle transitions |

- **Structures:** steady → speeding up → climax · fast → slow (loss, aftertaste) · slow → fast (anticipation) · alternating (contrast) · repetition (a motif to remember).
- **Working order:** set the emotion first, then the rhythm · lay the music first, then find cut points · give important information time on screen · set up before a peak, let it land after · never fast the whole way; leave breathing room · rhythm serves content, not show-off.
- **Mistakes:** fast cuts ≠ good rhythm · cutting on the beat ≠ emotion delivered · a full frame ≠ information · constant high intensity = fatigue.
- **One line:** shot length sets the body feel, sound level sets the mood, rhythm change sets the emotional curve.

**Timing of the first 15 s:** the 2 / 5 / 15 principle and cold open, then flashback live in `kb/story/structure.md` ("The premise in seconds"); the edit makes them happen when the beat map did not (Grace, Dec 18).

**Rules an editor gives an AI cutter** (楊凡SuperAI "AGI 来了，剪辑师还能活多久？", 2026-11-28, 298 likes, 234 saves; sources `sources/20261130_yangfan_jianjishi_01.jpg` to `_09.jpg`; untested):
- **One shot, one state:** if it moves, it moves the whole time; if it holds, it holds. Trim off the start-up and the slow-down.
- **Music first, key shots on its turning points** (matches the planner rules above).
- **Sound leads picture by 0.3 to 0.5 s** (J-cut). Applies when the film carries its own sound; most of Grace's songs are added at posting.
- **Say each thing once; end once.** No second ending.
- When the same image was shot several times, prefer the last two takes (live footage; for AI clips the equivalent is the newest keeper).
- His numbers: the AI picks 70 to 80% of usable shots; his final was 26% shorter than the AI's rough cut (196 s to 145 s). What he cut was rhythm and imprecise shots. The rules were collected one film at a time from his own corrections, which is what Studio's notes and verdicts do.

For Grace's quiet 古风 films: mostly slow and medium, one release per film, empty shots and silence for sorrow, and the peak earned by a held shot before it.

### Pacing fast action (any film)
*Grace, Dec 7: "these are universal".* From a 李白 portrait edit, `sources/fight-refs/20261207_suifeng-libai-jianxian-portrait*` (R29); the first also holds in R28.
- **Burst, then rest.** A burst of fast action runs at most about 4 s, in shots of 0.2 to 0.4 s, and is followed by a hold of at least 1.5 s (a face, a wide with the figure small, a still pose). In R29: three bursts (13 shots in 4.1 s, 12 in 4.1 s, 6 in 2.3 s), each followed by a rest; the motion per second swings from about 26 down to under 3. Fast the whole way reads as noise; the rest is what makes the burst feel fast. Seen again Dec 8: the white-haired heroine (241.5K likes, 45K saves) joins 0.7 to 1.5 s shots with motion-blur whips and white flashes inside each burst and rests on a calm close-up; Grace picked "pace and flashes" as what pulled her in (`sources/narrative-refs/20261208_cory-baifa-danvzhu-power*`). Deck: `whip`, `white_flash`.
- **One move across many places.** A single action can continue across cuts while the place changes on every shot: the body, the direction of travel and the weapon's line carry over, the world behind does not (R29, 13.4 to 17.5 s: white clouds, a red ruin, an orange sunset, snow peaks, a bamboo forest, one combo). It reads as one unbroken move through the whole world, and it is where the sense of scale comes from. Cost note: for AI generation this is one generation per place. Deck: `cut_on_action`.
- **Speeding up 轻功 and travel, and when blur helps.** 轻功 should read as a flash, not a jog: 2 to 2.5x on travel and leaps, while faces, hits and the ending stay at real speed so the fast parts feel fast by contrast. Motion blur reads as speed only on a shot long enough for the eye to follow the movement (about 1 s or more after the speed-up); on a half-second shot it reads as a broken frame. When you add blur, average the source frames each output frame skips (a shutter blur), not stacked ghost copies, and leave it off faces. When a clip already cuts too hard between places, cut those pieces out rather than trying to rescue them in the edit. Proven on 初见 (Grace, Dec 8: v2's smear was "too much"; v3 with these rules kept), `testing /chujian/edit/edit-plan-combo-v1.md`.

### Inserts and objects that carry the feeling (options, any film)
*From the 短剧, 现实题材 and opera references Grace kept (Dec 6 and 7); each seen once or twice, options not defaults.*
- **Wordless object stretch.** About 10 s with no words right after the line that changes everything, carried by objects: suitcase handle, funeral chrysanthemums, she smells them, gets in the car, music low (《徐徐赴新光-2》 4 to 14 s); bare feet, a small hand in his, the mother's photo, music up (《年下舅舅》 21.8 to 31.9 s). Deck: `cutaway`.
- **Object cutaways carry the feeling** between few lines: a walk sign red then green, a traffic light turning as he decides, the jacket pin, hands finding each other (《被裁掉的女孩2》 NYC fan edit, 13 lines in 92 s).
- **Fast daily-life inserts** keep a quiet scene moving: shoes in the grass, lipstick, a phone screen, bare feet on a wooden floor (《被裁掉的女孩2》 ep 25: median shot 1.0 s; the pace comes from the inserts, not the music).
- **Cross-cut two places tied by one object** (garden shoot and bedroom, linked by a lipstick that goes missing and becomes the hook). Deck: `cross_cut`.
- **Name cards on first appearance** introduce people without voiceover (《年下舅舅》, 我妈的闺蜜). Deck: `title_card`.
- **Object chain to the climax** and **white flashes into each stage of the fire** (戏中人 fan cut). Deck: `object_chain`, `white_flash`.
- **Character details between the big shots.** In a character entrance, cut to small things that belong to her: the nape and an earring as she turns away, a knife spinning in a gloved hand against the sky, tattoos on the forearm (Boss Drama 7.4, 12.7 to 18 s; Grace picked these, Dec 8). Deck: `cutaway`.
For scenes with talking, the dialogue cutting and sound rules are in `dialogue-scenes.md`, "Cutting and sound". *Sources: `sources/narrative-refs/20261206_*`, `20261207_*`.*

### YouTube Shorts: the key line and the last image (Grace's picks, Dec 20; YouTube only, a hypothesis)

- **Dip the music for the one key line only.** In "NOT TONIGHT" the song sits about 15 dB under the dialogue all through, and its bass drops out under the single line that explains the story ("Every Friday."). This is not ducking under every line (Grace turned that down on Dec 18 for the One Last Time MV); it is one dip, on one line.
- **End on an object that closes the twist.** The last shot is a hand clipping the velvet rope shut: no face, no words, the reversal sealed. Then cut back toward the first frame so the Short loops.
- Cuts follow the story, not the song: only 5 of 14 cuts land on a beat; 16 shots in 15.9 s, median 1.0 s.
- **Open on a question the viewer wants answered** (YouTube only; Grace, Dec 23, correcting "Something happens to a person in the first second"). The first seconds should make someone ask what is wrong here, who that is, or why. How is the story's choice: a frightened face (our Part 5, 69.4% stayed), a sudden act (Frost Bride 1, 1.24M: she is thrown to the floor at 0 s), or a slow wide that already holds trouble (@wendy-antoinette, 94.7K: a prison cart in the snow, first face about 11 s; 41.9K: a chained man by the road). None of her seven Shorts over 10K opens on a close face. Beauty with no question is the weak case: our Part 6 opens on a profile, water and far boats (44.8% stayed, 162 views, an early read). Before a cut goes out, look at 0 to 3 s and write down the question a stranger would have. *Seen: `sources/narrative-refs/20261223_wendy-antoinette_notes.txt`, `20261223_tinypicturehouse_notes.txt`.*
- **End on a face with a question open** (Grace's pick, Dec 23; YouTube only). Frost Bride 1 ends on her face right after the thing that should be impossible. An option beside the closing object above: the object when the story closes, the face when the next part carries it on.
Source: `../craft/sources/20261220_alexnazarov-not-tonight.md`.

### 仙侠 / 武侠 music videos and story fights: budget and slow motion
(Dec 7; `sources/fight-refs/20261207_suifeng-wukong-buddha-cinematic*` (R28), `sources/20261207_zetian-jiumen-mv30*`; measured by evaluator agents, each seen once). **Applies to: 仙侠 / 武侠 music videos and story fights only** (Grace, Dec 7: not for other video types such as dialogue 短剧 or 现实题材).
- **Budget before effects.** A story fight runs about a third fast action, a quarter slow or held, the rest story beats (R28: 35 / 26 / 38%); each fast stretch follows "burst, then rest" above, and the longest quiet follows the biggest collision. (Adds numbers to "never fast the whole way".)
- **The lowest point gets the slowest shot of the second act, right before the peak; the payoff gets about a quarter of the runtime.** (Confirms "the peak earned by a held shot before it".)
- **Slow motion goes on the consequence, never on the contact** (rule and numbers: `fight-rhythm.md` phrase rule 4). Enter with a hard cut on the impact's flash or from a fast wide, leave with a hard cut into speed; ramp inside a shot only when the camera itself travels (R28: 62.5, 107.4 s; ramps at 110.4, 116.6 s).
- **White flash as a door (an option, seen in both).** Where these films use one, it opens a new section and stillness follows it, never more action: about one per 26 s in R28, two inside the payoff of the 30 s edit. Whether a film uses it at all is per video (Grace, Dec 8).
- **Pick the song after the rough cut, from a shortlist** (Grace, Dec 11; music videos and wordless pieces, not dialogue projects). The source step shortlists 2 or 3 songs from `kb/shenmei/songs.md` (a lyric MV locks one there). After the rough cut, line up each candidate's loudest stretch with the cut's payoff and its quiet breaks with the cut's held shots (numbers in `kb/shenmei/songs-data.json`; never re-measure a bank song), show Grace the two best with a one-line reason, then fit both ways in small amounts: picture side trim, hold or freeze up to about 0.5 s or a ramp; music side cut or repeat a bar, shift the section start, fade out on the last quiet shot. Cut tab matcher: AGE-462.
- **Fit the song by sections; cutting on a steady pulse is an option.** Section changes sit on sung line starts (within 0.35 s in the 武则天 edit) or on the song's dips (R28: six dips, each 0.3 to 2.9 s before a section change). In those two, cuts on the beat ran at or below chance and only the three or four biggest cuts sat on one. Where the music has a steady pulse, the cuts may lock to it: the cultivator showcase puts 14 of 17 cuts after 25 s within 0.08 s of a half-second grid (about a third by chance). Grace picked it (Dec 9) and on Dec 10 allowed it for 仙侠 power showcases and story MVs, so seats may propose it there. The pulse was measured from the sound file and not yet confirmed by ear (`sources/20261209_review-packet-wuxia-and-guofeng-mood.md` B4). Choose the song before the cut.
- **Repeat a shot design with a bigger result each time.** (Confirms "repetition" above and `fight-rhythm.md` phrase rule 2.)

## 1b. Faces the model played flat (proven once, Dec 4)
*From: baojun desert duel v1 to v3. Grace, 05:36: "her expressions look kind of dull... feels slow every time it's zoomed on her". Lesson L084.*

- Video models play faces calm in fights; the edit cannot add acting, it can only choose frames.
- Watch each close-up at 8 frames a second and mark the frames where the face changes. Keep those; drop the rest even if the shot gets very short.
- No slow push (`breathing_push`) on a flat face: it stretches the dead frames and reads as slow. Instead freeze on the changed frame (`time_freeze`, clip sound out) and release with a punch or a hard cut into the next action.
- End once, on the strongest image. A quiet face after the payoff is a second ending.
- If the face is still flat, it goes back to production: regenerate the close-up solo with the expression written as physical action (seedance-prompting.md, "Faces").

## 1c. Keep the picture sharp (Grace, Dec 22; seen once)

- **Export at the takes' own size.** Our takes are 720x1280; exporting at 1080x1920 stretches every frame 1.5 times and adds no detail, only softness. Upscale only when a platform needs it, and then once, at the very end.
- **Fix a weak hit with timing first** (where the cut lands, a held beat before it, the sound) before reaching for digital zoom, punch-in or shake. Each of those re-scales the frame and softens every frame it touches.
- **Longer shots read sharper.** The eye needs a moment to take in detail, and compression handles continuous shots better than rapid cuts.
- **Burned-in text is rendered alone and laid on once.** Never send the cut through a browser or template renderer as a background video: it re-captures every frame (often as JPEG), resizes to 1080 and back, and re-encodes. Render the text as its own layer with transparency (HyperFrames `--format mov`), then overlay it on the cut in one final encode. Keep every step before that final encode lossless.
*Seen in:* Dec 22, the text versions made that night (hunt v3, 知我 v4, Shelter v9, Infinity remixes) kept only about 30% of the source detail on native shots; rendered alone and overlaid once, the same cut keeps about 90% (top-down ring: source 40, old 12.5, new 36.5). Grace: "did the videos lose quality again during the cuts?"

*Seen in:* hunt MV v1 (hunt-G-v7, 1080 export with impact zoom and shake passes) against v2 (hunt-G-v2-escalation, native 720, no zoom or shake, longer holds): v2 measured about 50% sharper (Laplacian variance median 21 vs 14 at the same size). Grace: "Even the video quality seemed better somehow."

## 1d. Sound effects bank (for the Editor, at the edit plan and the sound pass)

**Production chat:** See `kb/audio.md` for edit and sound lookup. For example, `python3 ~/lolitagc/quick/audio.py sfx 雪 脚步` finds snow footsteps. Append `--json` for provenance and verdicts.

A bank of 72 sounds lives in `~/lolitagc/sfx/` (not in the kb, and never in `music source/`, which Studio scans as songs). The list is `sfx/sources.csv`: each file, what it is, its length, whether it loops, where it came from, its number in the preview videos and Grace's verdict. The folder's own `README.md` holds the rules; read it before using a sound.
- **What is there:** `fight` (20), `movement` (30), `place` (11), `emotion` (5), `magic` (4), `human` (2, breaths that calm down). 28 were cut from our own clips, 10 made in code, 17 picked from two free Kenney packs (CC0, commercial use allowed), 17 from Meta's Oculus pack.
- **Labels (Dec 24):** each sound has `use_for`, `avoid_for` and `lands_at`. Start it at the picture moment minus `lands_at`.
- **Credit:** a posted video that uses a sound marked `credit: yes` needs the line from `sfx/_meta/ATTRIBUTION.md` in its description. Write it in the edit plan so release doesn't miss it.
- **Order of resort.** First the take's own sound, brought up under the song (`quality-gates.md` 2b, principle 4). Reach for the bank when the take has no usable sound at that moment, or when its sound carries hidden music.
- **Levels:** one-shots peak at -3 dB; place loops sit near -27 dB or lower; lower both under dialogue and music. Files ending in `_loop` repeat without a click.
- **Metal always comes from real clip sound, never from code** (Grace, Dec 4 2026, clash test).
- **Hidden music:** many clips prompted "no music" still have some. Check a spectrogram before cutting a new sound from a clip.
- **The Editor may use any bank sound freely (Grace, Dec 22).** No verdict is needed first: "editor can use them freely, if they come out bad, we will note in the edits". When a sound reads badly in a cut, write it in that edit's notes and in the `grace_verdict` column of `sfx/sources.csv`, and stop using a sound marked bad. Previews: `sfx/sfx_preview.mp4`, `sfx/sfx_preview_kenney.mp4` and `sfx/sfx_preview_meta.mp4`.
- **In the edit plan,** name each bank sound with its file and the second it lands on, so the cut check can match the hit to its sound (within 2 frames).
- **To add or retune a sound:** edit `sfx/build_sfx.py` and run it; it rebuilds every wav and `sources.csv` and keeps the verdicts.

## 2. Joins between clips (proven)
Straight cut by default. Blend (dissolve, or fade through white when both sides are bright or misty) only where place, time or shot size jumps and no person is the same size in both frames. Never blend a continuation, two shots of one person at similar size, or a look answered by a look. Fade to black only at the end. No wipes, slides, zooms, shakes or flashes on a calm painterly film. An effect between clips can't land on an event inside a clip. Full rule and the jiuweihu2 numbers: lessons.yaml (joins rule, 2026-11-23). Check joins with `lgc.py joins` before cutting.

## 3. Transitions built into the shots (plan at the beat stage, not in the edit)
*From: 技镜AI教学 "AI漫剧转场提示词大全", 8 pages, ~100 transitions (2026-08-16, 263 saves). Sources: `sources/20261126_jijing_zhuanchang_01.jpg` to `_08.jpg`.*

An AI clip can't be dissolved into something it doesn't contain. The strong transitions are designed into the end of one clip and the start of the next: the edit only joins them. Useful families for Grace:

- **Occlusion (遮挡):** a sleeve, hand, door, curtain, falling snow, mist, petals or paper fills the frame at the end of clip A; clip B starts behind the same thing. E.g. 衣袖拂过转场, 门框隔景, 雨幕遮挡, 花瓣飘落, 迷雾吞没, 窗帘拂过.
- **Match (匹配):** same shape, color or position across the cut. 遮挡物匹配 (a red lantern fills the frame, then a red city gate in the same place), 图形匹配, 动作匹配 (a swing of the sword continues in the next place), 视线引导 (she looks up; the next shot is what she sees).
- **Camera-move carries over:** push in to the eye then out of a new eye, rise and descend into a new place, pass through a doorway (穿廊长镜).
- **Light and atmosphere:** flash of lightning, sunrise flare, candle blown out, fire filling the frame.
- **Time (时空流变):** same framing, the seasons or the city change (四季变迁, 昼夜流转, 岁月蒙太奇: the same person young to old); 记忆闪回 (edges warm and blur).
- **Sound first (声音先行):** the bell or whisper of the next scene starts under the end of the current one (an edit-only transition: J-cut).
- **Openers:** 背影揭面 (back to camera, slow turn), 瞳眸苏醒 (closed eyes snap open), 重门启幕 (doors pushed open, light floods), 雨幕登场, 高台俯临.

- **Done in the edit, not the shot** (cards in `techniques.yaml`; first listed in the 24 漫剧 moves post): 回忆叠化 (crossfade), 碎片闪回 (a run of 0.3 s pieces with grain), 暗角收缩 (vignette closing at the end), 诺兰式 time play (speed ramp and reverse). All runnable with `pipeline/tools/ff`.

Formula from the post: **[A's ending element] + [shared shape, color or movement] + [B's opening]**. Write both halves into the two shots' prompts.

## 4. Grade (look of the edit)
*From: 小土豆 "镜头语言图鉴" color grading sheet (2026-07-22, 1,455 likes, 1,530 saves). Sources: `sources/20261126_xiaotudou_jingtou_01.jpg` to `_04.jpg`.*

| Grade | Main and support | Use |
|---|---|---|
| 暖色调 | gold #D99B52, #E8C98A, green #6B7B45 | love, memory, healing |
| 冷色调 | blue #425A72, grey #78889A, #30343A | parting, war, oppression |
| 低饱和电影灰 | grey #8C8F94, muted green #A1A69A, #4A4D44 | realism, drama |
| 高饱和 | green #4CAF50, sky blue #2E86C1, yellow #FFD244 | youth, fantasy |
| 暗黑电影色 | dark blue #1B2A36, deep grey #2C2F36, black #0E0F12 | crime, horror, suspense |
| 青橙色 | teal #1E6F7A, orange #F49A44, #F7C38A | blockbuster, action |

"Color isn't decoration, it's emotion." Genre LUT starting points (可乐 "做漫剧要练到什么地步", 2026-11-19, `sources/20261130_kele_manju_01.jpg`): 古风 warm yellow, 玄幻 cool blue, 都市 film. For Grace's films, grade to the project's chosen palette (`../shenmei/palettes.md`), and match all clips to one look before adding effects.

**No default look (Grace, Dec 10 2026):** Studio's planner used to add `teal_gold` to every 仙侠 cut by itself. On aurora-lake's night footage the cut read darker and greyer than the raw takes (brightness itself matched: 82 against 77 to 83; the look pulls blue out and saturation down), and an extra vignette in a hand-built cut halved the picture (66 against 84). No look, no vignette and no hard film grade unless the footage needs one or Grace asks; when one is used, compare brightness and colour with the source on a few frames first.

**Night scenes (Dec 4 to 5):** `film_hard` plus a vignette crushed a moonlit desert to near black (baojun G02). `teal_gold` is no fix either: on Seedance's moonlit blue it pulls blue out of the highlights and saturation down, so the night turns grey-green and reads darker though the brightness barely moves (baojun G04 v2, Grace 02:18: "为甚看起来还是很暗"). When the clip already carries the project's palette, use no look: contrast 1.0, saturation 1.0, grain 2 at most, no vignette, and compare RGB means against the source on a few frames before sending (G04 v3 matched within a few points). Output size follows the source: Seedance 720p clips render at 720x1280; no upscale to 1080 (Grace 02:18: "原视频720就够清晰了"). A grade is chosen per film from its light, never carried over from the last film (L083).

## 5. Automate the boring parts, never the judgment
*From: Gali先生 "Codex 剪视频，不是让 AI 瞎剪" (2026-07-11). Sources: `sources/20261126_gali_codexjianji_01.jpg` to `_07.jpg`.*

Give scripts the repeatable work; keep taste human. The pipeline, each step with an input and output:

1. Ingest (rename by project, date, source) → 2. Transcode and pull frames (same aspect, resolution, frame rate) → 3. Rough assembly from a cut list → 4. Subtitles and title cards → 5. Cover export per platform → 6. QC.

**QC checklist for every export (add to Studio; also for cuts built outside Studio, Grace Dec 11):** black frames · silent stretches or clipping · loudness -14 LUFS and true peak at most -1 dB (two-pass loudnorm on the master, not a limiter alone) · the song present in every second · logic and pacing per `quality-gates.md` section 2 · missing subtitles · duration out of range · mixed aspect or resolution (jiuweihu2 had 9:16 and 1064×1478 frames mixed) · leftover model watermark or garbled text · music still on clips that should be muted (Eigen).

**How to brief a script:** footage path, platform and aspect, length range, keep or delete rules, naming, QC items. Not "make it viral". Always watch the final once before posting (rights, faces, facts).

**Now built (2026-11-27):**
- `lgc.py check <project>` runs this checklist on the newest render: platform spec (TikTok by default, `--platform reels|shorts`), black and frozen spans named by op and shot, sound and loudness, caption positions against the app's UI, and `media/qc/<render>-safe-tiktok.jpg` with the UI shaded red. Planned fades and holds from edit.yaml are reported as INFO, not errors. Specs come from ffmpeg-skill (`../../pipeline/tools/ffmpeg-skill`, MIT).
- `lgc.py card <project> --title 为你而来 --sub "九尾狐 · 山海经" --seal 狐` renders a title or end card with HyperFrames over the last 4 s of the render (`--bg`, `--from`, `--dur` to change). Chinese text goes on in the edit like this, never in generated images.

## 6. Finishing pass (after the cut is locked)
Ask what would make the film feel like a finished show: title or end card, a series mark per world, one English line for TikTok, the cover frame and its text, a held last beat or sound tag. The Creative director and the Editor each suggest at most three; Grace picks. Cards are made with `lgc.py card`. Start from what the 国风 accounts in `../shenmei/` do at the open and close.

## 7. Feel recipe: 震撼 (impact), proven Dec 1, 2026
*From: the finishing pass on the step 1 fight remake (Grace's 九尾狐 girl against the 长风谣 swordsman, a timed-beat reconstruction of @luckynearon's 打戏). Grace, 00:26: "it looks much better". Script: `fx/finish_pass.py`. Clip: `pipeline/projects/learning material/20261201_step1-fight-finishing-pass-v1.mp4`.*

**Why the edit has to do it.** A video model hedges toward the middle when it is unsure, and fast motion, one-frame events, blown highlights and fine texture are where it is least sure. It also compresses about 4 frames into one internal step, so a one-frame flash cannot exist in a raw generation. 震撼 lives in those extremes, so a raw clip always comes in under a finished reference. The edit puts the extremes back.

**The recipe (apply together, in this order).** Each move is a card in `techniques.yaml` with 震撼 in its `feeling`.

| Order | Card | What | Setting that worked |
|---|---|---|---|
| 1 | `speed_ramp` | remove dead time; hits stay real speed | dull stretches 1.4 to 1.7x (holds, wide establishing shots, slow stand-ups) |
| 2 | `hit_stop` | hold the contact frame | 2 to 3 frames on the biggest hits only |
| 3 | `impact_frame` | blow the contact frame out toward white | strength 1 to 3; the 2 or 3 biggest hits go fully white |
| 4 | `punch_zoom` | camera jumps in on the hit | up to 10%, eases back over 8 frames |
| 5 | `handheld` (edit shake) | camera reacts to the blast | 6 to 20 px random, dying over 8 frames |
| 6 | `film_grain` | hard grade, grain, vignette | S-curve, saturation 0.88, grain 9 |
| 7 | `sub_boom` | low hit under each contact | 55 Hz falling, 0.45 s; silent during the hold |

To use it on a clip: watch the clip once, list the contact times with a strength (1 small, 2 clear, 3 the big ones) and the dull stretches, put them in `HITS` and `SEGMENTS` at the top of `fx/finish_pass.py`, run it. Mark hits by eye or from the brightness and motion spikes (a frame-difference peak is usually a contact or a cut).

**Measured (reference / raw generation / after the recipe):** flash frames 16 / 5 / 12; seconds of near-stillness 5.0 / 5.8 / 2.8; motion at the peaks (p90 frame difference) 38 / 24 / 31; contrast 53.7 / 43.6 / 46.6; fine detail 15.2 / 11.4 / 11.4.

**What the edit cannot fix (the remaining gap), so it goes into the prompt and the stills:**
- Detail and realism: the edit does not add texture. Photoreal first-frame stills per shot, full Seedance 2.5 (not Flash or Draft), live-action words in the prompt, no "CG" or "国漫".
- Framing: generations come out centred, level and whole, pulled toward the turnaround sheets. Ask for Dutch angles, wide lens close, bodies cut by the frame edge; use in-scene stills as references instead of turnaround sheets where possible.
- Density: the reference fills the foreground with leaves, sparks and debris; ours stays clean. Write the foreground into every action beat.
- Bodies: the reference's fighters are off balance and stretched; ours pose. Name off-balance, physical actions; nobody looks at the camera except a held 亮相.
- Hard light: rim and back light with crushed blacks must be in the generation; the grade only adds part of it.
- Still possible in the edit, not tried yet: speed ramps that ease into a hit and snap out (curves, not flat speeds), motion smear on fast moves (frame blending), whooshes before hits and a metal clash on contact, a red or inverted variant of the impact frame, chromatic split on the biggest hit.

**How it is triggered (no new UI).** The feeling is the trigger and the cards are the vocabulary. When a scene's `emotion` in shots.yaml, Grace's note, or the brief says 震撼 (also 燃, 爆, impact, epic), the Editor applies this recipe to the fight stretches. The planner already picks deck moves by feeling; it does not yet know 震撼 or bundles (see the open code ask in CHANGELOG, Dec 1).

## Edit log (one row per posted or finished film; the Editor checks it before step 4 of the plan)

| Date | Project | Feeling | Style | Signature move | Other techniques |
|---|---|---|---|---|---|
| 2026-12-19 | Nordic hunt MV, cuts G v4 and A v4 (one shoot, two songs) | 逼上梁山: losing, the choice held, fire released in phrases, one release on the palm | montage, beat-led sections, cuts inside follow movement; takes' own sound under the song per segment | planned hit_stop on the palm; Grace picked no freeze (straight cut on contact) | cut on action, punch zoom and slight shake on hits, choice beat held uncut, palm on the song peak (G) and the drop after near silence (A), trim_to_clean on bracer-glow frames |
| 2026-12-04 | baojun desert duel v3 (not locked; Grace's verdict pending) | thrill, suspense and a jolt, his combo, awe then threat | montage, 震撼 recipe on the fight stretches, teal_gold night grade | time_freeze: silent freeze on the changed face frame, punch on release | cut on action, punch zoom, shake, sub boom per clash, one hit-stop and impact frame (chest block), 1.25x on dead frames, ending reordered to end once (ruled out: breathing_push on her) |
| 2026-11-30 | jiuweihu3 v4 (lab remake; Grace: better than the posted cut) | quiet build, the strike on the loud entrance, a tender ending | beat-locked to the song, one look (rose-gold highlights, cool shadows), repairs first | none | slow pushes, cut on action, slow-motion before the hit, zoom-blur burst and punch on the arrow's flash, a chain cut kept invisible, ending on her face (round 2 dropped the aerial: never let a transition swallow the payoff) |
| 2026-11-30 | jiuweihu4 v13 (lab remake, Grace liked it) | calm, then thrill on the loud stretch, then arrival | beat-locked to the song, one look (cool shadows, gold highlights), effects on the joins | no signature yet (Grace: still learning) | ink bleed, wind wipe, match cut, freeze and release, zoom-blur burst, jump cuts on the beat in the ride, light leak, step print |
| 2026-11-29 | jiuweihu4 | wonder, then thrill, then arrival | montage (Douyin feel, Grace's call; overrides section 2 for this film) | step-print burst on her lotus landing | 6-hit flash hook, speed ramps, whip pans, punch and shake on the wings, colour split, match cut into the ring |

## Test log

- 2026-11-27, ffmpeg-skill tests on jiuweihu3 (grid, speed ramp, smooth slow-mo, loop, 16:9 blur, 3:4 crop, English captions, GIF): commands and results in `tools.md`; outputs in `pipeline/projects/jiuweihu3/media/tests/ffmpeg-skill-20261127/`.

- 2026-11-27 03:29, after the switch to ffmpeg 9.1: doctor 88 capabilities; vidstab missing, so `tools/ff stabilize.py` does not work with this build (the old 7.1 in `pipeline/_to_delete/` had it). Studio `lgc.py check jiuweihu3`: 0 failed, same as before.

- 2026-11-27, full ffmpeg-skill via `tools/ff` on Grace's Mac: doctor 90 capabilities, 0 required missing (optional whisper/parakeet missing; no fontconfig, so text tools need a font file). check.py on jiuweihu3-v3: 11 checks, 0 failed, 2 warnings (no subtitles, no audio; both planned). Doctor warns bundled ffmpeg 7.1 predates the CVE-2026-8461 fix (MagicYUV decoder).

- 2026-11-27, jiuweihu3-v3, `lgc.py check`: 0 failed. No audio track (planned: 为你而来 added at posting), 0.13 s black at the end (the planned fade). Safe-zone sheet: at 13.2 s the archer's hand and bow sit in TikTok's right-side button column.
- 2026-11-27, HyperFrames end card test over the jiuweihu3 aerial: Ma Shan Zheng vertical title, subtitle, red seal; inside the TikTok safe area; 4 s rendered in about 40 s.
- 2026-12-04, baojun desert duel (G02): montage `skip_hit_effects` names are `hit_stop`, `punch_zoom`, `handheld`, `impact_frame`, `sub_boom`. A wrong name ("flash") is ignored without an error, so v2's white frames stayed on. When the clip already bursts on a clash, skip `impact_frame` and keep punch, shake and boom. A `freeze` silences only the clip's sound; the song keeps playing.
- 2026-12-04, baojun duel G03: a montage `freeze` whose `at` falls on or after the segment's last frame freezes nothing (the trim after `at` is empty), so the cut came out 0.5 s short and the song drifted. Keep `at` at least 2 frames (0.07 s) before the piece ends, and check the render's video length against the log's total. A 22-segment montage takes about 2 to 3 minutes; through the remote bridge (3 minute call limit) render it in the cloud copy and bring the file back.
- 2026-12-04, baojun duel G03, clash sound test (`pipeline/projects/baojun/media/tests/clash-test-round1.mp4`): 1 the Seedance clip's own clash lifted on the hit, 2 a clash made in code (sine partials and noise), 3 no clash. **Grace picked 1** ("the ring like sound... sounds bad, like not very natural" for 2). Rule for now: blade contacts use the clip's own clash, found near the contact and raised (`projects/baojun/edit/impact_sfx.py`, `native_clash`); never a synthesised metal ring. Recorded libraries (Mixkit) not tested yet. Seen once.
- 2026-12-04, baojun sky-palace combo test (`baojun-combo-A-v1`, `-B-v1`, same treatment: landing on the full bass, slow-in then snap, 4 held frames, punch, shake): Grace preferred A because the heavy music accent fell on a heavy action (a flip into the landing), while in B a hit of the music fell on a light upward jump. Rule in `fight-rhythm.md` phrase rule 10: put heavy, downward actions on heavy accents. Seen once.
- 2026-12-05, baojun G04 cut: Grace: "why does it look darker when you cut it?". Measured on the lotus-array frame: centre 157 raw vs 163 cut, top and bottom edges 98 raw vs 50 cut. The montage engine adds `vignette=PI/5` to every segment (bin/edit_engine.py, montage base) whatever the edit file says, so the night-grade rule "no vignette" above is not being followed; on a 9:16 frame it halves the top and bottom. The teal_gold look itself brightens a little. Fixed the same night at Grace's word (02:09, "这个暗角不要自动给所有视频加"): the montage engine adds a vignette only when the edit file sets `grade: {vignette: 1}` (or an angle). Cuts before Dec 5 (G02, G03, the combo tests) still carry it.
- 2026-12-05, baojun bamboo combo (2.5) v1 to v2: the slow-in before the landing looked stuck (Grace 00:05: "at 5 seconds the affect makes it look like the video is stuck"). The landing shot opens with her almost still above the rock, so 0.25x stretched 0.1 s of near-still frames to 0.4 s, and the freeze fell on her feet touching the rock, before the splash (6.10 against the impact at 6.13 to 6.17). Rule: slow down only frames that visibly travel toward the contact (the fall, the swing); find the impact frame at 60 fps and put the freeze on it, never before. If the shot starts at the landing, play it at real speed and let the freeze do the work. Seen once. Before a cut goes to Grace, check the render for stalls: frame difference per frame, and look at every run of near-still frames longer than about 0.3 s that the plan did not ask for (here 5.20 to 5.36 frozen before the impact, plus the slow drift before it). A 4 fps contact sheet hides a stall.
- 2026-12-10, aurora-lake (You're My Shelter) cuts A, B and C: full-rate review of Studio's cut C found a one-frame white flash, 7 still runs and a late fall cut; trimmed in the edit file (S02, S03, S08, S07 flash removed), re-scan showed the flash gone and one still run left, and Grace judged C v3 definitely better. Also: the default teal_gold look was removed from the xianxia leans. Scan tool: `kb/craft/fx/frame_scan.py`.
(date · project · what was tried · result)

## Sample first, then the full cut (from 20261127_lizhi_openfilm, OpenFilm workflow, untested)

1. Brief: topic, audience, platform, length, ratio, references, what must be kept.
2. Script and shot table: opening, body, ending.
3. Cut a 10 to 15 s sample first (opening hook plus one transition). Grace approves the look, rhythm and text style on the sample.
4. Only then the full cut.
5. Revise by timecode, one line per fix: `00:08–00:12: caption covers her hand, move it up`.
6. Export MP4 1080p 30fps, keep the project editable, run the export QC checklist above.
Tools that could run this are listed in `tools.md`.

- 2026-11-30, 长风谣 v10: Seedance clips are 24 fps. In a 30 fps edit, use speeds 1.0, 1.25 or 2.5 only; 1.3x to 1.7x drop and double frames unevenly and Grace saw it as choppy. For slow motion, use minterpolate (mci), not frame repeats. Grace accepted 1.5x on a move test in a browser preview (baojun 12c, Dec 4); to export 1.5x, render at 36 fps or interpolate.
