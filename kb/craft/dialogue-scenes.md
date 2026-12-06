# Dialogue scenes in AI 短剧

How a short drama with spoken lines is covered, timed and prompted. Each rule says where it was seen. Seen once = a hypothesis; test it in a Studio project before treating it as proven.

Main reference: 长安有妖 (@小夏和大明湖, Dec 1, 2026; `sources/narrative-refs/20261201_xiaoxia_changanyouyao_*`). 318.5 s, 69 shots, about 96 subtitle lines, 4 sets.

## The numbers (长安有妖)

| Measure | Value |
|---|---|
| Shots | 69 in 318.5 s; mean 4.6 s, median 4.4 s, shortest 0.7 s, longest 13.0 s |
| Shots that carry a line | 43, median 5.3 s |
| Shots with no line | 26, median 2.7 s (inserts, stakeout, world shots) |
| Under 2 s / over 8 s | 11 / 8 (the 8 long ones are group tables, the room wide, two confessions and the alley establishing shot) |
| Where the lines land (90 sampled line moments) | 20 on a front close-up of a face, 44 on wides, group shots and over-the-shoulder shots, 6 on hand or prop details, 20 on other shots (moving, half-face, door) |
| Light words in the 69 descriptions | 暖 19, 烛 12, 冷 3; every description names a light source or a depth layer (前景, 虚化, 焦外) |

## Rules

1. **Most lines do not sit on a talking face.** Only about one line in five lands on a front close-up. The rest play over the listener's reaction, an over-the-shoulder from behind the speaker, the group around the table, or a hand on the table (shot 064: four lines of the culprit's confession over 青衣袖口的手). For AI this is the main defence against bad lip sync: only the lines that need a face get a lip-synced close-up; the others are dubbed over shots where no mouth has to match. Plan it per line in the script: `face` (lip sync), `over` (off-screen or back to camera) or `vo`. *Seen: 长安有妖. Matches the Studio warnings "lip sync in a wide shot" and "speaker not in frame", which should accept a line marked `over`.*
2. **Shot length follows the line.** A shot that carries a line runs about as long as the line plus a beat (median 5.3 s); shots without lines are short (median 2.7 s). Long holds (8 to 13 s) go to scenes where several people talk around one table and to the two confessions. *Seen: 长安有妖.*
3. **One coverage set per dialogue room, reused.** The interrogation (shots 016 to 044) is built from the same six setups: room wide (016, 035), answerer front close (026, 031, 033), over the questioner's shoulder (023, 025), the officers as a group (027, 034), reaction close-ups (019, 032), and evidence inserts (017, 024, 028). Re-establish with a wide when the scene turns (035 after the confession, 044 when everyone stands). For Studio: one `scenes.yaml` entry with these camera spots, each shot picks one. *Seen: 长安有妖.*
4. **The lie lives in the prop.** The fake medicine is shown as a tied paper parcel in focus with the suspect's face a warm blur behind (028 纸包与焦外人脸), and as a hand reaching for it by the candle (009). A clue gets its own insert with focus on the object. *Seen: 长安有妖. Card: `rack_focus`.*
5. **Let exposition be orders over pictures, then trust silence.** The cold open lays out the case in five lines spoken as instructions ("一个为药跟他吵过 / 一个跟他有货物往来 / 一个刚从他铺子里抓了药出来 / 阿墨你去盯着刘老板 / 他有什么异常直接拿下") over two establishing shots. Then 43 s and 12 shots pass with no line at all (the night stakeout, a cat paw on tiles, one green eye in the dark) before the first spoken line of the capture. *Seen: 长安有妖.*
6. **Each set has one light idea, and every shot says it.** Interrogation: candle, warm red on one side of the face, corners pressed dark. Strategy table: a cold blue lattice window behind, one candle on the paper in the middle. Market: daylight through the street, steam, stalls. Night stakeout: blue sky, red lantern bokeh, one warm door light. Every shot description names the light and what sits in front or behind. *Seen: 长安有妖. Fits `composition.md` light rules.*
7. **The shot line format: a title plus one sentence.** Title = who and what, 4 to 9 characters (门边的面部近景, 纸包与焦外人脸). Sentence = framing, what is in front and behind, and the light (把焦点落到系绳纸包上，后方人脸只留一团暖色). It is short enough to sit in a shot table and specific enough to brief a still. The creator calls the column 画面提示词. *Seen: 长安有妖.*
8. **Comedy comes from the suspect lowering himself.** The first suspect bargains ("好汉饶命 / 要多少钱我都给"), blusters ("我上边也是有人的"), then lies small ("我上茅房不行吗", "我是去私会小情人的"), each answered by a reaction close-up of an officer (032 黑猫的正面反应). *Seen: 长安有妖.*
9. **End on the world, not the case.** After "终于结案了 / 是啊 能休息几天了", four short shots of ordinary 妖 life (a rabbit father and child at a pancake stall, a deer porter, a fish stall) and the two officers walking toward the camera into the crowd. The series promise is the world. *Seen: 长安有妖.*

10. **A short exchange is one generation; a face line is its own.** Generate the shots of one room as one timed-beat generation (2.0 up to 15 s; 2.5 up to 30 s) (over-the-shoulder, reactions, inserts, with `over` lines dubbed in), and generate a `face` line's close-up alone. One generation keeps the room, the light and the voices consistent across the cuts. Lines can also ride inside a fight generation, written with their delivery and marked off-screen (师姐画外拖长轻笑"来了啊，师妹", 《枫桥决》, `fight-prompts.md` 13). *Seen: inferred from 长安有妖 (sub-second shots mid-conversation, runs of shots adding to about 14 s); the same rule held for action in our own tests. See `seedance-prompting.md`, "Group shots into one generation".*

## Second reference: Stay invisible (campus, English, TikTok)

From: `sources/narrative-refs/20261206_maggie-stay-invisible-ep*` (Maggie, "Post 2 | Trying to make an American-style campus TV show", playlist Offside; 90 s; 372K likes, 90.5K saves, 17K shares). A 17-year-old who just moved from China wants to stay invisible and on her fourth day kicks a soccer ball into the captain's face. English dialogue, English and Chinese subtitles burned in. What Grace likes (Dec 6): the dialogue cutting, and a Chinese girl in an American school for an English-speaking audience.

| Measure | Value |
|---|---|
| Shots | 52 in 90 s; median 1.2 s, mean 1.7 s |
| Shots that carry a line | 31, median 1.8 s |
| Shots with no line | 21, median 0.9 s |
| Lines | 32 (subtitles read every 0.5 s; `_lines.txt`) |
| Stretches | talk 0 to 21 s (6 shots of 2 to 6 s carry 11 lines); the ball 21 to 44 s (about 25 shots, most under 1 s, 4 short lines); aftermath 44 to 50 s (no music); voiceover punchline 50 to 68 s; exchange 68 to 81 s (4 shots of 3 to 4 s); hallway 81 to 90 s |

Rules (each seen once):

11. **Talk slow, action fast, in one episode.** Talk stretches hold 2 to 6 s per shot; the action between them drops under a second. Same shape as rule 2 at about a third of 长安有妖's lengths: the TikTok tempo.
12. **Show the thing being named.** On "stay away from the soccer team" the cut goes to the field for that one line, then back to the two-shot. An insert answers the line.
13. **The narrator lands the joke over someone else's held reaction.** "That afternoon, I did two things. / First, I assaulted the soccer captain. / Second, I made an enemy for life." plays over the captain holding a bruised eye (2 to 4 s holds), not over her face. The counted list (two things, first, second) times the punchline.
14. **Silence after the hit.** The music drops out for about 5 s right after the ball strikes (44 to 49 s: ambience only), then comes back under the voiceover. The quiet is the beat that sells the accident.
15. **Lines sit on two-shots and backs; few front close-ups.** Confirms rule 1 for live-action-styled AI with English dialogue.
16. **End on other people talking about her.** Four unseen students' lines ("That's her", "I heard she broke his nose", "My friend said she used to do martial arts in China") over her walking down the hallway. The world reacts; it hooks the next episode.

## Voiceover trailer: 《玄霜令》

From: `sources/narrative-refs/20261206_hansong-xuanshuangling-trailer*` (Han松, 小红书, "个人原创ai短片《玄霜令》先行预告片"; 85 s; 121 likes, 67 saves at study time). A forced palace wedding that is a trap, told by the bride in voiceover. What Grace likes (Dec 6): the mood and palette, the poetic voiceover, the palace-intrigue story and the symbolic objects.

17. **One voiceover line per shot or per pair, then silence.** 20 lines in 85 s; each line 1 to 3 s of speech followed by 1 to 3 s with none; shots held 2 to 5 s (about 37 shots, mean 2.3 s).
18. **The line rhymes with the image instead of describing it.** "可红烛照不暖夜色" over an extreme close-up of her eye; "命运早已替我写好了另一种名字" over a bronze ritual bowl; "有些门，走进去是囚笼" over candles, then a hall with blood on the floor. Objects carry the story: the edict, the cup on its side in blood, the hanging bells, the red curtain.
19. **Black frames are breaths between movements** (6.5, 22, 39 and 83.5 s), each with a dip in loudness.
20. **Last line, then the title.** "若雪终将落满这座皇城 / 我愿做第一个不再沉默的人" over the snowy plaza and crowd; black; the title 玄霜令 fades in.
21. **Sound: a low drone under a female voice.** Deep sub bass (25 to 45% of the energy below 120 Hz), very few onsets, no beat to cut on. Subtitles Chinese over English, small, lower third.

## Intimate moments without dialogue (seen; options, not rules)

From two Douyin 漫剧 clips (Dec 6; `sources/narrative-refs/20261206_qingwuque-*`, `_xiaojiuer-*`). Grace likes the romantic intimacy and the inserts between faces (青梧阙), and the natural chemistry in one unbroken take (小酒儿).

- **Inserts between faces.** 青梧阙 ep 7 (9.6 s, 8 shots): kiss close-ups of 1 to 2 s with a water drop and a white lotus (0.3 to 1 s) cut between them; it opens and closes on the drop. Deck: `cutaway`.
- **One take for chemistry.** 小酒儿 (15 s): a couple on a sofa, no cut; she laughs, hides her face in her sweater, glances back; he watches her. The small, unposed actions carry it. One 0.2 s black blink with the music cut hides a join (deck: `black_blink`).
- Which to use is a choice per scene: the inserts make the moment poetic, the one take makes it feel real.

## 现实题材: 《被裁掉的女孩2》 (seen; options, not rules)

From three Douyin clips (Dec 6; `sources/narrative-refs/20261206_taobudiaoheng-*`, `_feifeifei-*`), photoreal AI in a live-action look, set in New York and Los Angeles. Grace's picks per clip are below; what she did not pick is not filed as a lesson.

- **Object cutaways carry the feeling** (NYC reunion fan edit; Grace likes it). 92 s, 29 shots, median 2.5 s, only 13 short lines. Between the lines the cutaways do the talking: the jacket pin on her dress, her hand at her side, a walk sign turning red, then green, then a traffic light going green as he decides to follow her, and their hands finding each other at the end. Ordinary objects in the place, not symbols brought in. Deck: `cutaway`.
- **Night city look and faces** (same clip; Grace likes it). Warm shop windows against a cold blue street, natural skin, faces never glossy. Palette: `../shenmei/palettes.md` "纽约夜窗".
- **Fast daily-life cutting** (ep 25; Grace likes it). 63 s, 45 shots, median 1.0 s, 22 shots under 1 s: shoes in the grass, lipstick, a phone screen, bare feet on a wooden floor, a makeup kit. The inserts keep it moving without action. Cuts on the beat at chance level, so the pace comes from the inserts, not the music.
- **Cross-cut two places** (ep 25; Grace likes it). The garden shoot (she is the model) and her bedroom (getting ready, a selfie) alternate, tied together by one object, the lipstick, which goes missing and ends the episode on "是不是家里进贼了呀". The title card lands at 51 s over the bedroom lipstick shot. Deck: `cross_cut`.
- **Golden backlight** (ep 25; Grace likes it). Sun behind the subject, flare through flowers, warm wood interiors. Palette: `../shenmei/palettes.md` "逆光金".
- **Chinese lead in a US setting** (USC meet-cute; Grace likes it). A real-looking campus, mixed American extras and friends; she fits in without the story explaining it. Same pick as Stay invisible above; seen twice now.
- **English banter with two subtitle lines** (USC meet-cute; Grace likes it). English dialogue, Chinese line above English line. The flirt lines dodge the question: "Am I special or just lucky?" "Do I have to pick?" 21 shots, median 2.3 s; the friends introduce them, then leave ("I'll leave you guys to it") and the coverage drops to singles over the shoulder. Seen twice now (Stay invisible, this clip).

## Release note

- The subtitles write 药 as "YAO" wherever it means a drug ("我就是个卖YAO的"); 药 stays in Chinese only in neutral uses. Likely a platform word filter workaround on 小红书; check before posting any script about medicine or poison.
- The post format (film on top, the shot table scrolling underneath in sync) is a process post: 25 saves on 16 likes. Reference posts get saved more than liked (see `../guzhuang/formulas.md` F6, F16). A candidate format for Grace's 小红书 process series.

- Stay invisible: English dialogue with burned-in English and Chinese subtitles, a Chinese lead in an American school; the strongest numbers of the Dec 6 batch (372K likes, 90.5K saves). Grace's interest is her English-speaking audience. Copywriter and Growth: compare with our caption formats before the next English release.

## Where this is used

Showrunner (rules 5, 8, 9, 13, 16 and the shapes in `../story/structure.md`), Cinematographer (3, 4, 6, 7, 12, 18), Script supervisor (1, 2, 10, 15), Seedance engineer (1, 10), Editor (2, 5, 11, 13, 14, 17, 19 to 21), Copywriter (release note); Cinematographer and Editor (现实题材 picks). Lesson L075 in `pipeline/rules/lessons.yaml`.
