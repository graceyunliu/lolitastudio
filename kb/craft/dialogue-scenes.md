---
library_setting: any
---

# Dialogue scenes

How a scene where people speak is written, covered, generated, cut and released. One file for every seat, used only when the project has `dialogue` in its modules (like the fight files for `fight`). Each seat reads its own section below.

**Form:** this is the first file to open for a film (form scope, `../README.md`). Rules here are for scenes where people talk; a music video without voices skips it.

**What goes in this file:** a rule that only matters when people talk (or a voice speaks). A rule that is true for any film goes in the general file that seat already reads: framing and staging in `composition.md`, cutting and rhythm in `editing.md`, prompts in `seedance-prompting.md`, story shapes in `../story/structure.md`, moves in `techniques.yaml`, colour in `../shenmei/palettes.md`, story ideas in `../story/concepts/`.

Rule numbers are stable IDs (seat cards and lesson L075 cite them); new rules get the next number, wherever they sit. Each rule says where it was seen; seen once is a hypothesis until a Studio project proves it. The references and their numbers are at the end.

## Script (Showrunner, Script supervisor)

1. **Mark every line `face`, `over` or `vo`.** Most lines do not sit on a talking face: in 长安有妖 only about one line in five lands on a front close-up; the rest play over the listener's reaction, an over-the-shoulder from behind the speaker, the group, or a hand (shot 064: four lines of a confession over a hand at the sleeve). Only `face` lines get a lip-synced close-up; `over` and `vo` lines are dubbed over shots where no mouth has to match. This is the main defence against bad lip sync. *Seen: 长安有妖; Stay invisible (rule 15). Lesson L075. Studio's warnings "lip sync in a wide shot" and "speaker not in frame" should accept a line marked `over`.*
5. **Exposition as orders over pictures, then trust silence.** The cold open lays out the case in five lines spoken as instructions ("阿墨你去盯着刘老板 / 他有什么异常直接拿下") over two establishing shots, then 43 s and 12 shots pass with no line. *Seen: 长安有妖.*
8. **Comedy from a character lowering himself.** The suspect bargains, blusters, then lies small ("我上茅房不行吗"), each answered by an officer's reaction close-up. *Seen: 长安有妖.*
9. **End on the world, not the case.** After "终于结案了", four short shots of ordinary life and the two officers walking into the crowd. *Seen: 长安有妖.*
13. **The narrator lands the joke over someone else's held reaction.** "That afternoon, I did two things. First, I assaulted the soccer captain. Second, I made an enemy for life." plays over the captain's bruised eye (2 to 4 s holds), not over her face. The counted list times the punchline. *Seen: Stay invisible.*
16. **End on other people talking about her.** Unseen students' lines ("I heard she broke his nose") over her walking down the hall; the world reacts and hooks the next episode. *Seen: Stay invisible.*
18. **A voiceover line rhymes with the image instead of describing it.** "可红烛照不暖夜色" over an extreme close-up of her eye; "有些门，走进去是囚笼" over candles, then blood on the hall floor. Objects carry the story. *Seen: 《玄霜令》.*
22. **Voiceover only where the picture can't do the job.** Two jobs Grace keeps: the premise in the first seconds, and the rules of the world with their stakes (shapes in `../story/structure.md`, "Voiceover openings"). Not kept: introducing the cast one line per person (it plays like a slideshow; use name cards, `editing.md`), or asides that narrate what we can see. Voiceover is popular in AI 短剧 partly because it needs no lip sync and covers stiff shots; that is a cost reason, not a quality one. Grace (Dec 7) is not sure voiceover is better in general. *Seen: 悍妻进门, 我妈的闺蜜 Ep 3, 《黄大仙》.*
23. **Plan speech rate per character.** Measured 3.5 to 7.2 Chinese characters per second; most dialogue sits at 4.7 to 5.7. Slow (about 3.5) reads measured or comic (《黄大仙》); fast and flat (about 7) reads as holding feelings back (《徐徐赴新光》); a child speaks slowest in her scene (《年下舅舅》). Write who rushes and who holds back into the script, and the Seedance engineer writes it into the delivery (rule 26). *Seen: six 短剧, Dec 7. Again: the 神雕侠侣 handover runs about 5.0 characters per second (5.1 at its fastest); Grace picked "fast dialogue" (Dec 8; audio not heard, so whether lines overlap is unknown).*
24. **Lines butt together; the long pause goes right after the line that changes the scene.** The median gap between lines is 0 to 0.4 s. Pauses over 1 s are rare and placed: a joke beat after each suitor's line, and about 10 s with no words right after "日子定在明天" (《徐徐赴新光》) and "舅舅马上就到" (《年下舅舅》), filled with objects (`editing.md`, "Wordless object stretch"). *Seen: six 短剧, Dec 7. Grace keeps the wordless object stretch.*
31. **Words by job (modern drama; Grace picked it as a rule, Dec 8).** Voiceover carries the time jumps and the stakes: a first-person voice over the past while the present keeps the spoken lines (越禾医院: the 拉萨 snow, the 仓央嘉措 poem, the airport kiss all under voiceover; the conversation at the lamp-lit wall spoken); one voiceover line frames the world before anyone speaks and a second turns it (《漂亮的恶意》: 是一场早就写好输赢的游戏 / 直到这天，出现了一个不知道自己该输的人). Backstory goes on a screen the character reads, not in a voice (《冬屿来信》: the mother's texts in the car). People are introduced by name cards (rule 22). Spoken lines stay in the present, about 4 to 4.5 characters a second in a calm piece. *Seen: `sources/narrative-refs/20261208_yuexiashuwu-*`, `_haidixie-*`, `_songlu-*`.*
37. **Tender small talk carries the feeling.** Everyday lines about work, the phone's sound, the laptop on the sofa (怕吵你啊 / 小点就行，我想听的 / 顺手就过来了) say what nobody says outright; short lines at about 4.7 characters a second with 0.3 to 1 s gaps. The same technique turned around is 罗真与杨也's 事务 dialogue hiding the break-up. Grace picked it (Dec 8). *Seen: `sources/narrative-refs/20261208_xiaoyuchuan-*`.*
38. **Let the world say the line.** A station announcement closes the scene and does the romantic beat (下一站缘分路站, 本次列车开往幸福路方向); a first-person voiceover sets up the habit (只要在他身旁站上三站，就能继承他的座位). Grace picked both (Dec 8). *Seen: `sources/narrative-refs/20261208_yikeshutang-*`.*
40. **Teasing lines hide the real one.** Two people joke about something small (where are we driving? are you afraid I'll kidnap you?) while the real question, how far they will go together, stays unsaid until "then we just keep driving". Write the surface topic and the hidden question for each exchange; the hidden one may be answered but never named. Grace picked it (Dec 23). Seen once. *Seen: `sources/narrative-refs/20261223_zilangjun-*` 9 to 33 s.*

## Coverage and camera (Cinematographer, Script supervisor)

3. **One coverage set per dialogue room, reused.** The interrogation (shots 016 to 044) uses six setups: room wide, answerer front close, over the questioner's shoulder, the officers as a group, reaction close-ups, evidence inserts. Re-establish with a wide when the scene turns. In Studio: one `scenes.yaml` entry with these camera spots; each shot picks one. *Seen: 长安有妖. Again in the 神雕侠侣 handover (Dec 8, `sources/20261209_review-packet-*` A5): close-up, reverse close-up, two-shot, wide, eyelines matched; Grace picked the pattern.*
4. **The lie lives in the prop.** The fake medicine in focus with the suspect's face a warm blur behind. A clue gets its own insert with focus on the object. *Seen: 长安有妖. Card: `rack_focus`.*
6. **Each set has one light idea, and every shot says it** (candle on one side of the face; cold window, one candle on the table; daylight and steam; blue night, red lantern bokeh). *Seen: 长安有妖. Light rules in `composition.md`.*
7. **The shot line format: a title plus one sentence.** Title: who and what, 4 to 9 characters (纸包与焦外人脸). Sentence: framing, what is in front and behind, the light. The creator calls the column 画面提示词. *Seen: 长安有妖.*
12. **Show the thing being named.** On "stay away from the soccer team" the cut goes to the field for that one line, then back. An insert answers the line. *Seen: Stay invisible.*
15. **Lines sit on two-shots and backs; few front close-ups** (confirms rule 1 for live-action-styled AI with English dialogue). *Seen: Stay invisible.*
25. **Banter coverage: friends introduce, then leave, then singles.** The group three-shot carries the introductions; on "I'll leave you guys to it" the coverage drops to singles over the shoulder for the flirting. *Seen: 《被裁掉的女孩2》 USC meet-cute.*

Framing that carries the plot (door gaps, the empty seat between two people) is not dialogue-only: `composition.md`, "Framing that carries the plot".
32. **Calm is slow movement, not locked holds (modern drama; Grace picked it as a rule, Dec 8).** In five modern AI dramas (Dec 8) only about 15% of about 150 shots were locked; the rest drift or push slowly, even in the calmest one. Median shot 2.8 s (《冬屿来信》) and 2.5 s (越禾医院) in calm pieces, 1.1 to 1.2 s in upbeat ones. The calm comes from slow camera movement, quiet sound and held faces, not from 6 to 9 s static frames. Keep a shot locked only where a rule needs it (a lip-synced `face` line, rule 10) or for one held image the scene ends on. *Measured by phase correlation at 6 fps; `sources/narrative-refs/20261208_*_notes.txt`.*
33. **One place, one light for a whole conversation** (confirms rule 6). The present-day talk in 越禾医院 happens at one lamp-lit wall: she on the left facing right, he on the right facing left, the street lamp behind him in every reverse. Grace picked it (Dec 8). *Seen: `sources/narrative-refs/20261208_yuexiashuwu-*` 36 to 60 s.*
34. **Past and present each get their own look.** Past: snow, daylight, open sky (拉萨, 贡嘎机场). Present: warm lamplight at night. The viewer knows which time it is before the voiceover says it. Grace picked it (Dec 8). *Seen: 越禾医院.*
35. **Establish a location from outside in, once (an option seats can propose).** Road, car, door, hall, the room with its window and fireplace; every later arrival repeats that path, so the map is learned once (《冬屿来信》 0 to 51 s). Grace picked it (Dec 8); the mood reference for 罗真与杨也. For intercutting two people until they meet (《漂亮的恶意》), deck `cross_cut`.
36. **Grief in a long front close-up when nobody speaks** (the counterpart of rule 15). The wife's and the mother's faces held 2 to 4 s with no line (Republic-era divorce drama, 20 to 22, 30 to 38 s). Grace picked the face close-ups (Dec 8). *Seen: `sources/narrative-refs/20261208_mienman-*`.*
39. **One depth shot holds the whole map, and one master wide comes back at every turn** (Grace picked both for 罗真与杨也 and the kb, Dec 8). The first shot puts both people and the apartment in one frame in depth: her at the shoe bench in front, the hallway, him at the table by the window behind. The living room has one master wide (sofa left, desk and lamp right, window behind) returned to three times, and the next morning is the same master in daylight: time changes, the map does not. She stays frame left, he frame right, in every two-shot and reverse. In Studio this master is the scene's set master (AGE-440). *Seen: `sources/narrative-refs/20261208_xiaoyuchuan-*` 0 to 3, 13 to 16, 24 to 26, 32 to 41 s.*
41. **Watch the listener when the line lands on them** (sharpens rule 1). Choose the face the line changes, not the mouth that says it: "do you admit to murder?" starts on the prosecutor and ends on the accused; his question about today's date plays over her face. Cut to the listener before the line ends. Grace picked it (Dec 23). *Seen: `sources/narrative-refs/20261223_luzhile-*` 46 to 57 s.*
42. **Many angles, never lost.** One car, 16 shots: outside wide, two-shot from behind, two-shot from the front, matched singles over each other's shoulder, both profiles from the back seat. From the front she stays left and he stays right all through, and the front two-shot comes back to reset the map. About 14 of the 16 shots barely move: the faces do the moving. Its flaw: the sun is setting behind her at 37 to 40 s and it is full day again at 40.5 s (rule 33). Grace picked the angles and the warm natural light (Dec 23). *Seen: `sources/narrative-refs/20261223_zilangjun-*`.*
43. **Close over-the-shoulder pairs for old feelings.** Six shots, two matching setups, a plain wall; the other person's shoulder or hair stays in the frame, so each is always present in the other's shot. Works in 9:16. Grace picked it (Dec 23). *Seen: `sources/narrative-refs/20261223_beicheng-old-lovers*`.*

## Generation and prompts (Seedance engineer)

10. **A short exchange is one generation; a `face` line is its own.** Generate one room's shots as one timed-beat generation (2.0 up to 15 s; 2.5 up to 30 s), with `over` lines dubbed in, and each `face` close-up alone. One generation keeps the room, light and voices consistent. Lines can ride inside a fight generation, written with their delivery and marked off-screen (`fight-prompts.md` 13). *Inferred from 长安有妖; held for action in our tests. See `seedance-prompting.md`, "Group shots into one generation".*
26. **Write the delivery, not only the words.** Each spoken line in a prompt carries its speed and manner from the script (rule 23): 语速快而平 for held-back feeling, 慢 for measured or comic, plus where the pause falls. *From the Dec 7 measurements; untested as a prompt instruction.*

A face that moves through several emotions in one close-up is not dialogue-only: `seedance-prompting.md`, "Faces".

## Cutting and sound (Editor)

2. **Shot length follows the line.** A shot that carries a line runs about the line plus a beat (median 5.3 s in 长安有妖); shots without lines are short (2.7 s). Long holds go to tables where several people talk and to confessions. *Seen: 长安有妖.*
11. **Talk slow, action fast, in one episode.** Talk holds 2 to 6 s a shot; the action between drops under a second (the TikTok tempo, about a third of 长安有妖's lengths). *Seen: Stay invisible.*
14. **Silence after the hit.** The music drops out for about 5 s right after the ball strikes (ambience only), then returns under the voiceover. *Seen: Stay invisible.*
17. **Voiceover pieces: one line per shot or pair, then silence.** Each line 1 to 3 s of speech, then 1 to 3 s with none; shots held 2 to 5 s. *Seen: 《玄霜令》.*
19. **Black frames as breaths between movements**, each with a dip in loudness. *Seen: 《玄霜令》.*
20. **Last line, then the title.** The vow over the snowy plaza; black; the title fades in. *Seen: 《玄霜令》.*
21. **A voice over a low drone.** Deep bass (25 to 45% of the energy below 120 Hz), few onsets, no beat to cut on. *Seen: 《玄霜令》.*
27. **Very fast dialogue cutting.** Median shot 0.4 s (《徐徐赴新光》) and 0.65 s (《年下舅舅》) even in calm talk: reaction close-ups and hand or object inserts between lines. Cuts follow the lines, not the music (on the beat at about chance in all six Dec 7 clips). The opposite pole is rule 2's line-plus-a-beat; choose per scene. *Seen: six 短剧, Dec 7. Grace keeps it.*
28. **A music bed under the dialogue, 3 to 8 dB under the voice**, in four of six Dec 7 clips; one ran on room tone only. Drop to near silence one beat before a reveal (我妈的闺蜜: silence at 58 s, the male lead at 59 s). *Seen: six 短剧, Dec 7.*
44. **The wait before an answer is part of the answer** (adds to rule 24, which puts the pause after the line). "Who are you looking for?", then about 2.5 s on the younger man's face before "the manager": the silence makes the threat. In the car most lines have 1 to 2 s of looking between them. Generate the listening, not only the line: ask for 2 s of the face before and after. Film: the default for a charged question. Music video: only where the song leaves room. Grace picked both (Dec 23). *Seen: `sources/narrative-refs/20261223_yitianbugan-*` 15 to 19 s, `sources/narrative-refs/20261223_zilangjun-*`.*

The wordless object stretch after a line, name cards, cross-cutting and object cutaways are not dialogue-only: `editing.md`, section 1.

## Release (Copywriter)

29. **Bilingual subtitles for an English-speaking audience.** English dialogue with Chinese above English (Stay invisible, the USC meet-cute), or Chinese dialogue with English below (悍妻进门). The Stay invisible post had the strongest numbers of the Dec 6 batch (372K likes, 90.5K saves). Grace picked a Chinese lead in a US setting with two subtitle lines twice. Compare with our caption formats before the next English release.
30. **Word filters.** The subtitles write 药 as "YAO" where it means a drug ("我就是个卖YAO的"); likely a 小红书 filter workaround. Check before posting any script about medicine or poison.

## References and numbers

**长安有妖** (@小夏和大明湖, 小红书, Dec 1; `sources/narrative-refs/20261201_xiaoxia_changanyouyao_*`): 318.5 s, 69 shots, mean 4.6 s, median 4.4 s; 43 shots carry a line (median 5.3 s), 26 don't (2.7 s); of 90 sampled line moments, 20 on a front face close-up, 44 on wides, groups and over-the-shoulders, 6 on hands or props, 20 other; light words 暖 19, 烛 12, 冷 3. The post format (film on top, the shot table scrolling underneath) got 25 saves on 16 likes: a candidate format for the 小红书 process series.

**Stay invisible** (Maggie, TikTok; `20261206_maggie-stay-invisible-ep*`): 90 s, 52 shots, median 1.2 s; 31 shots with a line (1.8 s), 21 without (0.9 s); 32 lines. Talk 0 to 21 s · the ball 21 to 44 s · silence 44 to 50 s · voiceover punchline 50 to 68 s · exchange 68 to 81 s · hallway 81 to 90 s. Grace likes the dialogue cutting and a Chinese girl in an American school.

**《玄霜令》 teaser** (Han松, 小红书; `20261206_hansong-xuanshuangling-trailer*`): 85 s, 20 voiceover lines, about 37 shots, mean 2.3 s; black frames at 6.5, 22, 39, 83.5 s. Grace likes the mood, palette, poetic voiceover and symbolic objects.

**《被裁掉的女孩2》 USC meet-cute** (@桃不掉衡; `20261206_taobudiaoheng-usc-meetcute*`): 57 s, 21 shots, median 2.3 s.

**Six 短剧, Dec 7** (TikTok; `20261207_axin-*`, `_tinycinema-*`, `_sisicat-*`, `_aixiaoshuo-*`, `_tb1king-*`; each `_notes.txt` has cuts, loudness, speech rate and lines):

| Clip | Shots / median | Speech | Characters/s | Voiceover |
|---|---|---|---|---|
| 《年下舅舅》 call | 40 / 0.65 s | 19 of 33 s | 5.7 | no |
| 《年下舅舅》 noodles | 45 / 1.2 s | 60 of 64 s | 4.7 | no |
| 悍妻进门 | 38 / 1.3 s | 55 of 55 s | 5.0 | first 24 s, end |
| 《黄大仙》 | 11 / 4.8 s | 57 of 57 s | 3.5 | 17 to 34 s |
| 我妈的闺蜜 Ep 3 | 35 / 0.67 s | 58 of 69 s | 5.4 | open and close |
| 《徐徐赴新光-2》 | 41 / 0.4 s | 21 of 43 s | 7.2 | no |

## Where this is used

Loaded at the script step today (Showrunner). Seat cards point to their sections: Showrunner and Script supervisor (Script), Cinematographer and Script supervisor (Coverage and camera), Seedance engineer (Generation and prompts), Editor (Cutting and sound), Copywriter (Release). Lesson L075 (rule 1). Wiring it into shot planning, prompting, edit planning and release for `dialogue` projects is Linear AGE-396; setting the module is AGE-392 and AGE-393.
