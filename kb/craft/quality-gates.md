---
library_setting: any
---

# Quality gates: takes and cuts (every video)

**Who uses it, when.** Every generated clip and every cut goes through these checks, in every project (Grace, Dec 11: "quality gate checks that every video should go through").
- **Take check** (section 1): the Script supervisor and the Cinematographer in the take review (`video_review` pack), and the Independent checker when it re-checks a take (`output_check`).
- **Cut check** (section 2): the Editor plans and reviews against it (`edit_planning`, `edit_review`), and the Independent checker scores it (`output_check`). `lgc.py check` stays the technical half: black and frozen spans, sound, caption placement, safe zone.
- **Screening review** (section 2b): the Independent checker watches the finished cut as a whole after the cut check passes against the film's own intent, not a fixed shape (motion pacing, emotion curve, effects and sound); the Editor answers each finding.
- **Story score** (section 2c): YouTube Shorts story pieces only. The Showrunner runs it on two or three story versions before credits; the Independent checker runs it again on the finished cut; views are added after posting. Advice, never a block.
- **Stills** keep their own method: `pipeline/team/stills-check-method.md`.
- **Chat-only runs** use the same checks (production skill, section 3b).

*From: 小红书 posts and AI search summaries Grace shared on Dec 11 (an AI-editing quality framework; take checks from creators who make AI 短剧 and 漫剧). Untested by us. Thresholds are starting values to calibrate against Grace's keeps.*

## 1. Take check (every generated clip, before it can be kept)

1. **Three frames first.** Compare three frames before watching the whole clip:
   - the first frame against the approved start still: composition, who is where, faces;
   - a middle frame for deformation;
   - the last frame against the planned end framing and the next shot's start (L063).

   If any of the three fails, the take is revise, and there is no need to review the rest.
2. **Watch the whole take, then look closer where it matters.** On the review sheets, slow down (every frame, or at least 8 a second) on the moments that carry the shot: a hand or weapon in contact, a face turning, any text or seal. Zoom in on hands, fingers, faces and text:
   - fingers can be counted and are the right number;
   - eyes and mouth stay one person through the whole take;
   - the weapon keeps its shape, and the scabbard is empty once the blade is drawn (L080).
3. **Same scene, side by side.** Put every kept take of one scene in a row. The light direction, the colour temperature and the shadows must match `scenes.yaml` and each other. A take whose light jumps against its neighbours is revise, even if it looks fine alone.
4. **Sound on its own** (when the take has sound):
   - first watch muted: does the picture's cause and effect read without sound?
   - then listen without the picture, layer by layer (Grace, Dec 12; the five-layer split sound designers use):
     1. **Ambience** (the mood bed): present, and in the scene's feeling;
     2. **Environment** (what this place really sounds like: wind in bamboo, rain, a far crowd): matches the set and doesn't change between takes of one scene;
     3. **Foley** (a sound for each action: robes, steps, a blade drawn, a hit): lands within 2 frames of its action, and nothing makes a sound that nothing on screen causes;
     4. **Voice** (lines or voiceover): the right person, words clear, the delivery the script asks for;
     5. **Music**: none baked into the take unless planned, since the song is added in the edit (`shenmei/songs.md`).

     Name the failing layer in the verdict card. A missing or wrong layer that a sound pass in the edit can add is keep with a note, not revise.
5. **Verdict card.** Write each item:
   - what is wrong, with the timestamp;
   - what it affects;
   - what to regenerate (which seconds or which beat);
   - what to keep;
   - **the cause**, picked from:
     - the input still had a flaw;
     - the action was written too abstractly, not as physical steps;
     - two rules in the prompt conflict;
     - a model limit (a move shorter than its tested length, too many people, a swap);
     - a reference image was copied whole (L078);
     - sound and picture aim at different things;
     - other (say what).

   Write the cause into `takes.csv` `failure_reasons` as `cause: note`. Before writing the next prompt for that group, the Seedance engineer reads the causes logged for this project, so a known trap is avoided rather than regenerated.

## 2. Cut check (every cut, before Grace watches)

Judge each dimension separately. Every finding names one concrete change (for example "join 3: her face jumps left; trim the last 6 frames of S04"); a score with no change is not a finding.

| Dimension | How to check | Starting bar |
|---|---|---|
| Opening | Does frame 1 move? When does the hook (a face, a conflict, a question) land? | Movement within 0.5 s, the hook by 1.5 s, no fade in from black |
| Story | Map every beat of the beat map to shots in the cut; does the payoff land on the song's peak? | Every beat present |
| Rhythm | Shot lengths against the edit plan: a burst of at most about 4 s, then a rest of at least 1.5 s; no two long holds of the same size in a row (`editing.md`) | As the edit plan says |
| Logic | One tile per shot (first, middle, last frame) in order. Every effect comes after its cause and on screen; nothing undoes itself (a dissolve that comes back whole, someone lying flat then upright with no get-up); every power or attack set up gets its payoff; a cut inside a take counts as a join | No effect before its cause, no setup without payoff |
| Sound | Integrated loudness and true peak from `lgc.py check`; then the song itself, second by second: the mix matched against the song file at the cut's start time, and the mix level relative to the song (so a quiet passage in the song is not a fault) | -14 LUFS +/- 2, peak at most -1 dB, song found in every second, no second below half its usual level |
| Joins | Last and first frames side by side at every cut: no jump in face, position or light that isn't planned (L065) | No unplanned jump |
| Sound and picture | Hits within 2 frames of their sound accents; lips on face lines; music bed under dialogue | Within 2 frames |
| Text | Read the burned subtitles back (OCR) against the script; each line on screen long enough to read; inside the safe zone | No wrong characters |
| Picture detail | `pipeline/tools/detail_check.sh` after every step that re-encodes or redraws the picture (text overlay, grade, export), and once for the delivery file against its takes (`--takes`). Look at one full-size frame of a native shot beside the same frame of the take. | Each step keeps 95% of its input; the delivery keeps 80% of its takes |

- **Every cut, by any route (Grace, Dec 11).** The cut check and `lgc.py check` run on the delivery file even when a chat builds the cut outside Studio with its own script. Frame sheets show pictures only; they never stand in for the sound and logic rows. Missed on the Nordic MVs: nine cuts went out at -9 LUFS peaking above 0 dB, and two had logic breaks, before anyone measured the sound.
- **Beat lock is measured against the song, not the plan (Dec 22).** When a cut is meant to sit on the beat, compare each cut's frame in the delivery file with the beat times measured from the song file at the cut's start time. Comparing the cut with the edit plan only proves the builder followed the plan. Missed on Infinity B v2 and v3: the builder rounded every one-beat shot to 12 frames, the cuts slid to half a beat late, and the builder's own check passed because it compared against the plan; the independent checker caught it against the music. Bar: every beat-locked cut within one frame of its beat.
- **A character's state holds across a cut (Grace, Dec 22).** The Logic and Joins rows cover the body's state as well as its position: breath, strength, posture, wounds, wet or dry. Missed on Infinity B: she pants on the ground in his arms, and in the next cut she stands calmly. Grace: "lacks slightly on continuity... she is panting on the ground in his arms and next cut she is standing calmly". Fix by reordering, by cutting to the collapse, or with a new take; never by leaving the jump.
- **Picture detail before anyone watches (Grace, Dec 22).** Run the detail check at each step, not only at the end, so the step that blurs is found and fixed before it is redone across many videos. Missed on Dec 21 to 22: every text version that night went through a text tool that re-captured and re-encoded the cut, keeping about 30% of the detail; Grace saw it after a dozen videos. The same check on the fixed route: text step kept 98%. How the route avoids it: `editing.md` 1c.
- **Weight by type.** A music video is judged mostly on rhythm and its sections. A story fight is judged on story and action continuity; don't mark it down for cutting off the beat, because fight cuts follow movement (`editing.md`). A dialogue drama is judged on lines, sync and subtitles.
- **Anchor cut.** When an AI checker scores cuts, include one cut of known quality in the round (for example the jiuweihu4 v13 lab remake, which Grace liked). If the anchor's verdicts drift from last time, the round's standard has moved: redo the round.
- **Same material, two versions.** When an editing rule changes, re-cut the same takes and compare each dimension before and after. That says more than one cut's verdicts on their own.

## 2b. Screening review (after the cut check passes, before Grace watches)

The cut check judges each shot and each join against the editor's own plan, so it misses what only shows when the whole film plays: motion that drags or rushes, a feeling that stays flat or peaks in the wrong place, an effect and its sound that don't belong together (Grace, Dec 14).

**Principles, not rules (Grace, Dec 14).** "There is no one good way that it should always look like", and "it would be impossible to create a rule for everything", but without guidance cuts come out "just above the acceptable level but not the best it can be". So the review works from a short list of principles. Each one is a question asked against this film's own intent, never a fixed shape or a number to hit. Confirmed findings become *Seen in* examples under a principle, so the list stays short while the examples grow. Add a new principle only when no principle covers a finding Grace confirmed, and only with her yes. Measurable universal checks (loudness, black frames, subtitles, safe zone) stay in section 2 and `lgc.py check`.

**Film: the stranger test (Grace, Dec 23; required for a film cut).** Give a fresh reviewer who knows nothing only the pictures and the spoken lines: no song, no story text, no notes. They finish the sentence "___ wanted ___, but ___, so ___, and now ___", then list where one moment did not cause the next and which reactions or choices they expected and did not see. A blank they can't fill is a FIX. File: `stranger-test-<cut>-<date>.md` beside the screening. First run: Nordic ep 1 cut v4 (`testing /nordic-film/ep01-stranger-test-v4-2026-12-23.md`).

**Who.**
- **Independent checker** leads, because it did not make the cut. It writes the intent, does the real-speed watch and the measurements, and builds the strip.
- **Cinematographer** reviews motion, speed and how bodies move (principles 2, 3 and 5).
- **Creative director** reviews feeling against the intent and, for music videos, the take's own sound under the song (principles 1 and 4).
- Each reviewer gives at most three notes, and only through the principles.
- The **Editor** answers each note with a fix or a reason.
- In a chat, one Claude plays these seats in turn and says which seat each note comes from.

**Step 0: write down the intent before watching.** Use the project's own files, never a general rule:
- what kind of piece it is;
- what the viewer should feel at each beat, and how strongly;
- where the payoff is, and how it should land;
- the references, and Grace's lines for this format in `kb/shenmei/taste-profile.md`.

If the intent is unclear, that is a finding for the beat map, not the edit.

**The beat card: think like an editor (Grace, Dec 14).** A human editor runs several things in their head at once for each beat: what the character is doing right now, why, what they want, and the situation they're in. Grace's words: "他现在的任务、他的目的、还有他的 motivation……他处在的环境，这些都需要……很多不同维度的思考，同时在我们脑子里运行".

So the intent is written per beat, as one row each:

| Beat | Time | Task (what they're doing now) | Motive (why, what they want) | Situation (environment, stakes) | Feeling | Speed lane |
|---|---|---|---|---|---|---|

**The lever (Grace, Dec 19).** Under the table, name for each beat the one or two craft choices its feeling depends on (a long lens on her tearful close-up, a low angle on his entrance, a cold key light). Only those go into the prompt; everything else takes the model's default. The take check asks whether the take got the lever right. See `seedance-prompting.md`, "One lever per beat".

- The motive column comes from the character lines (outer goal, inner need, deep fear, what they won't give up) in `kb/story/structure.md` "Character drives the story". A choice beat (the lead chooses between two things they care about) gets its own row and its time on screen.
- The feeling column names the feeling and its tell: what the body does that lets a viewer see it ("secret: she slides the frosted hand into her sleeve"), from `kb/story/structure.md` "The recognisable moment".
- The speed lane follows from the other columns, never from habit. For example:
  - a spell that wipes out a threat: the task is destroy, the stakes are high, so the lane is fast and heavy;
  - recovering after it: the task is to get the strength back, so the lane is slow and held;
  - walking toward the next threat: the task is to face it, so the lane is normal and steady.
- Grace: "每一个节点它的这个速度、节奏都是不一样的".
- The review then checks each row: do the bodies, the speed and the sound on screen carry this task, motive and situation?

**Step 1: watch first, measure second.**
- Watch the whole film twice at real speed with sound, without stopping. Frame sheets never replace this.
- Note with times where your attention drifted and where something felt off, too slow, too fast or too casual. A moment where attention drifted is a finding even when no principle names it yet.
- Then watch it once muted, and listen once without the picture.

**Step 2: the principles.** Grace confirmed 1, 2, 3 and 5 on Dec 14 and set the wording of 4. She dropped a contrast principle ("a big moment needs something smaller before it") as too rigid.

1. **Intent decides.** Judge every moment by what the viewer should feel there. A finding is a gap between intent and delivery, never a departure from a template.
2. **Every move picks a lane.** Each move or impact is fast and heavy, true slow motion, soft and gentle, or normal. The in-between reads as weak: "when there's impact, the motion is too slow to be a slow-mo but not fast enough to feel heavy". AI takes drift into that middle by default.
   *Seen in:* Aurora part 3, 30 s cuts (Dec 14, confirmed by Grace): the avalanche closing in (3 to 6.9 s) is the calmest, quietest stretch of the film; the payoff ring spreads for 3 s at about walking speed (21.6 to 24.6 s); the slam seen from high above barely moves, so the white frame carries the whole hit (21.2 to 21.5 s).
   *Seen in:* aurora cont v3, 6.7 to 9.7 s. The fire crawls up the ice for 2.3 s at one middling speed, and the eruption moves less than the small ice spike before it. Grace wanted fast and heavy.
   *Seen in (Grace's pick, Dec 19, hunt MV G and A):* a 0.25 s hit-stop on the palm pressing into the snow, before the cracks or fire appear, read weaker than no freeze at all; she picked the straight cut over a 0.12 s freeze with louder take sound. A hit-stop needs something visibly changed at the frozen frame.
   *Seen in (fixes Grace picked by watching variants, Dec 14, Aurora part 3 V3):* the avalanche got a slow push-in plus the take's own rumble brought up under the song, and no shake, because she expected a shake to read fake. The ring got a fast, heavy 0.5 s burst, then 0.6x slow motion held. The slam from above got a crash zoom into the contact and no white flash, because the full white frame often comes out badly.
3. **Bodies match the stakes.** How people walk, turn, look and kneel fits what is happening around them.
   *Seen in:* aurora cont v3, 0 to 3.9 s: "The pacing of their walk is too casual for this scene where they're facing the world breaking apart around them". This is usually fixed in the prompt (the beat plan), not in the edit.
4. **Music videos: tune the take's own sound under the song.** A music video's sound is the song plus each take's own sound. The lever is how loud the take's own sound is allowed to come up under the music at each moment (a hit, a crack, a breath), and where it falls away so the song carries alone. Added sound effects have sounded bad every time so far, so don't add library effects by default; tune the take's own sound first (Grace, Dec 14). Other formats: no sound principle yet. When the take has no usable sound at that moment, the sound effects bank is the second resort (`editing.md` 1d).
   *Seen in:* aurora cont v3, 2.0 to 2.6 s. The ice spike bursts out of the ground with only the music under it. The first fix to try is bringing the take's own sound up at the spike.
   *Seen in (Grace's picks, Dec 14, Aurora part 3 V3):* at the big hits the take's own boom was slid onto the flash frame and the song no longer dips there; she chose this over moving the flash onto the song's drum. Under her breath on his hand the song eases down 5 dB and the take's breath comes up; she chose 5 dB over 10 dB.
5. **Change speed inside the move, not the clip.** Speed up the approach, land on the contact, then hold, slow or cut. Never fast-forward people walking or whole shots: "when we tried to speed things up before, they're overdone, become comical and too obvious; when they're not it's too flat, need to find a balance". The balance is small and local: a few frames before the contact, not the whole take.
   *Why this falls to the edit (Grace, Dec 14):* one 15 s generation tends to come out at one speed across all its shots, even when the prompt describes the rhythm: "就算你在里面写到描述……出来的效果很可能还是平的，每个动作的速度都是一样的". So the edit plan assigns a speed lane to every beat before cutting (from the beat cards), and the cut makes the changes. Whether shorter generations, or speed words written per beat, give more varied speed straight from the model is untested.
   *Seen in (Grace's pick, Dec 19, hunt MV):* the soldier yanked across the snow into a birch: 1.3x (about 1.1 s) over real speed (1.9 s).
   *Seen in (Grace's picks, Dec 19, hunt MV):* floaty throws and slams (a push into a birch, a palm slam into the snow): cutting out the float between the two contacts beat a speed ramp with motion smear; for a fist clenching on its own, the ramp (1.8x with smear) beat the jump cut. Throw = cut out the travel; self-motion = ramp it.

6. **Everything earns its place by what it gives the viewer (a principle, not a rule; Grace, Dec 19).** A beat, a shot or a line of on-screen text stays only if the viewer knows or feels something after it that they didn't before. A shot that feels flat usually carries too little; a text line that repeats the picture adds nothing. Cut it, merge it, or make it carry something. From: @花海 《浅谈ai剧的学习心得》 (Douyin, 4,010 saves; source note `kb/craft/sources/20261219_huahai-ai-drama-talk.md`); This Guy Edits (every cut says 'look here, this matters'). The story check already asks the shot version of this; the screening review asks it of the finished cut.
   *Seen in:* olt-relationship-mv v9 to v10 (Dec 18): the poetic lines described what was on screen and did not hook; the line that hooked ('She thinks his hands are just warm. They're burning him alive.') told the viewer what the picture cannot.

**Step 3: show, don't ask (Grace, Dec 14).** "Show me different versions and then we pick out what's good, instead of me trying to verbalize what's wrong... when it comes out bad, I don't know if it's my description or the quality of the edit."
- For each *likely a miss* note, cut two or three short variants of just that moment (3 to 6 s, with sound, no credits): the cut as it is, plus one or two fixes that pull in different directions (for example faster and heavier, or true slow motion).
- Put the variants side by side and ask Grace to pick by watching, with multiple-choice questions.
- Her pick is the finding. Her words are not needed. Never ask her to name what is wrong before she has seen the options.
- A note she can't judge from the full cut goes in as a variant, not a question.

**Step 4: findings and verdict.**
- Every note has:
  - a time;
  - the principle it falls under (or "no principle yet");
  - the gap between intent and delivery;
  - one or two concrete options.
- Mark each note either *likely a miss* or *maybe a choice*. Grace answers the *maybe a choice* notes.
- Verdict:
  - **PASS:** Grace watches.
  - **FIX:** back to the edit.
  - **RESHOOT:** the takes can't deliver the intent; back to the beat plan with what must change.
- Show Grace a one-page strip: the motion curve, the intended and delivered feeling, the effect and sound markers, and the top notes.

**Learning.**
- Each finding Grace confirms becomes a *Seen in* line under its principle.
- Her answer on a *maybe a choice* note becomes a line on that format in `kb/shenmei/taste-profile.md`, with her yes.
- Findings she does not confirm are dropped. (Dec 14: the review also flagged the aurora smoke hold and the place of the music's quiet stretch, and the mv3 run, peak and face holds. Grace did not confirm any of them.)

**How to measure in a chat.**
- Motion curve: mean frame difference per frame (ffmpeg and numpy).
- Effects: jumps in brightness or saturation.
- Sound accents: librosa onset strength.
- Joins: from the edit file.

Say which notes were measured and which were judged by eye.

## 2c. Story score (YouTube Shorts, story pieces; Grace, Dec 23)

Advice, never a block: a low answer goes back with its reason, and Grace can overrule it. Skip it for mood pieces, montages and trailers, where it does not work. *Evidence: two blind tests, 93 pairs of Shorts from the same channel with at least 3x the views between them. The 12 questions picked the bigger one 69% of the time; on our own channel 61% of 9 pairs. Files: `testing /score-test-2026-12-23/`, `testing /score-test-2-2026-12-23/`.*

**The two-question check (first, every time).** These held up best in both tests (70% and 64%). Answer in words, with the second it happens, before giving any number:
1. **What carries the story without words?** Name the object, gesture or look, and what a stranger learns from it.
2. **What really changes?** Finish "at the start ___, by the end ___", and say where the viewer feels it.

A blank, or an answer that needs outside knowledge, is a low answer. Say which one and suggest one fix. These are principles, not a recipe: any object, any kind of change.

**The full score: the same 12 questions, 0 to 4 each, averaged.** Keep the wording fixed so scores stay comparable: `testing /score-test-2026-12-23/scorecard.md`, the PULL part. Leave out the "out of 10" gut score; it did little better than a coin toss (56%).

**When:**
- **Before credits (story step):** write two or three versions of the story, run the two-question check on each, then score them. Take the strongest to Grace with the runner-up. If the best one is still low on a question, rewrite that part first.
- **After the edit (with the screening review):** run both again on the finished cut, and score two or three of our earlier videos again in the same round to compare with. Never compare a score with one from another round: the same cut (Part 7 v7) got 3.53 in one round and 3.00 in the next. Log each round in `testing /story-scores.csv`. A drop is a warning for Grace to look at.
- **After posting:** add the real views and stay rate to the same row. After about 10 posts, check whether the score, and each of the two questions, predicts our own results. Keep, change or drop it on that evidence.

**How to score fairly:** fresh reviewers who did not make it and are not told which version we prefer; three of them, averaged. Compare versions instead of reading one number alone, because hits and misses score close together. Trust a gap when all three reviewers lean the same way.

## 3. Before release

- **Music:** the platform's official sound, or a licensed track whose licence covers this channel (in-app use only is not the same as posting elsewhere).
- **AI disclosure:** the platform's AI label is on.
- **Tool terms:** the generation tool's terms allow commercial use and posting.

### Packaging (YouTube Shorts; Dec 22; YouTube only)

Packaging is everything the viewer sees around the video: title, description, pinned comment, hashtags, related video. The Copywriter drafts it as choices and Grace picks. Lines marked hypothesis are untested on our channel.
- **Title (Grace's picks, Dec 19 and Dec 22).** A hook sentence plus the part number, with the couple and a cost in it, claiming only what is on screen. Picked for Part 6: "She Drowned an Army. Then She Collapsed in His Arms. | Part 6". Turned down as "random": "She Turned the Sea on Them", an event with no people in it. Hook bank: `testing /nordic-film/hook-bank-v1-2026-12-19.md`.
- **Pinned comment (hypothesis).** One question the ending leaves open, answerable in one word, then the link to Part 1. Grace wrote Part 6's herself: "Will she wake up?". Reply to some comments with a question back. Never ask viewers for something the story already holds (the couple's names are a story beat).
- **Description (hypothesis; from the Epic AI Films descriptions).** The hook in the top two lines, one line saying what it is, the link to Part 1, then the reusable channel block (channel name, one line on what the channel makes, subscribe for the next part, the comment question), then hashtags. No long synopsis or chapters on a Short.
- **Hashtags (hypothesis).** Match what is on screen. A genre tag the picture does not look like (xianxia on a Nordic look) brings viewers who expected something else.
- **Related video.** The previous part, until the next part is live.
- **No end card (hypothesis).** Nothing is added after the story ends to ask for comments; the question lives in the ending itself (`../story/structure.md`, YouTube Shorts open question), the pinned comment and the description.
- **Baked-in song (checked Dec 22).** A Short under one minute with a song from outside the Shorts audio library can draw a Content ID claim and stay up (Part 3 has one, with about a 3% territorial block). Over one minute, a claimed Short is blocked worldwide. Decide before export: the song baked in, or a no-music export with the licensed sound added in the app at the song's start time.

## 4. After release (learn gate)

Record where viewers drop off (the TikTok retention curve), not just the totals:
- a drop around 3 to 5 s points to the opening;
- a drop in the middle points to rhythm.

Compare where they drop with the cut-check findings, so we learn which dimensions really cost viewers.

**YouTube Shorts (Dec 22; YouTube only):**
- **Don't judge a Short on its first 500 views.** Part 5's stay rate read 53% early and settled near 69%. Seen once.
- **The retention curve can take up to two days to appear** (Studio's own note). Until then, use the stay rate and average view duration.
- **Baseline, Part 5 at about 10,600 views:** 96% of views from the Shorts feed, about 69% stayed, 40 likes, 4.7 subscribers and 0.47 comments per 1,000 views. Compare each new part with this, per 1,000 views.
- **Posting time is unproven.** With five Shorts the hour cannot be separated from the video. Record each post's time and the viewers' locations before drawing anything from it.
- **A new upload is not known to take reach from older Shorts; age may.** Analysts report fewer impressions for Shorts older than about 30 days; YouTube has not confirmed it.
