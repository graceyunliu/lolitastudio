# 情感词库: feelings, the images that carry them, and the words for them

**Why this file exists (Grace, Dec 7):** "a lot of times I feel like I know what it looks like visually, but I have a hard time verbalizing it." Chinese is now her second language. This file names emotions precisely so she can say what a scene should feel (her 文笔, scripts, captions), and so every seat can calibrate a scene to the exact feeling it must carry instead of a general "sad" or "intense".

**Who uses it, when (the mapping; keep it in step with `pipeline/rules/knowledge-packs.yaml`):**

| Gate | Seat | What they do with it | Loaded by |
|---|---|---|---|
| source (story directions) | Showrunner | free-form material when Grace has only an idea and Studio proposes two or three directions: no trigger needed, the feelings, images and story shapes here feed the options. Note: the directions may only cite library search results, and this file is not searched yet (code ask below), so it shapes ideas without being cited | pack `source_development` |
| structure | Showrunner | names the anchor feeling the story check asks for, and the feeling of each beat in `structure/beat-map.md`, with the exact word | packs `story_review`, `script_development` |
| structure (script) | Showrunner | lines and silences that carry the named feeling (hate said for love, 遗恨 with nobody to blame) | pack `script_development` |
| plan | Creative director | the feeling line in the look and prompt direction | pack `prompt_direction` |
| plan, produce | every seat writing a shot | the shot's `emotion` field in `shots.yaml` uses a word from this file, so the edit and the 震撼 recipe read the same word | (code ask, below) |
| edit | Editor | the beat map's feeling word for each section: read its entry before setting pace, cuts, holds and line speed, then pick tools from `kb/craft/editing.md` section 1 (this file says what the feeling is; editing.md says how to cut it) | packs `edit_planning`, `edit_review` |
| release | Copywriter | the precise word or classical line in a title or caption instead of a stock phrase | pack `release` |

**Filing (Grace, Dec 7):** this is ONE growing vocabulary. A new feeling from a reference becomes a new `##` entry here, never its own file or concept card. A story mechanism (a plot device or world rule) goes to `concepts/` only when no card covers it. Every entry keeps the same fields so a search can return one entry.

**Code ask (Studio, not built):** the vocabulary is loaded whole in seven packs (story directions, story review, script, prompt direction, edit planning and review, release) while it is small. Before it passes about 40 entries, `bin/knowledge_retrieval.py` should index it entry by entry and the shot `emotion` field should draw from it, so a task loads only the entries its shots name. Spec: `pipeline/docs/specs/emotion-vocabulary-2026-12-07/README.md`.

**Three parts, one file:** (1) **Feelings**: each entry has the word · its plain English meaning · how it differs from near words · a classical line · story shapes that carry it (optional) · what a scene needs to show it · From. (2) **Images that carry feeling (意象)**: one entry per image (snow, the moon, rain…), listing the feelings it has carried, each with its source. (3) **How feeling gets into words**: writing moves for scripts, captions and prompt direction (叠词, scenery as feeling, restraint). A new term from a reference becomes an entry in the right part, never a new file. **Every entry starts with a Trigger line**: what words in a beat, a shot's `emotion` or `set`, a line or a caption call it up, and which seat uses it at which task. If no trigger can be written, it is not filed here; it stays in the source notes.

**Filing bar:** confirm or correct an existing entry on its From line. Classical lines are quoted (public domain); a creator's own analysis is summarized in our words.

**A first question for any scene:** at whom or what is the feeling aimed? A person → 怨, 仇. Time, fate or what cannot be redone → 遗恨, 憾. The self that loved anyway → 痴. Both love and hate at the same person → 爱恨交织.

---

## 恨, meaning one: 怨恨 / 仇恨 (a grudge aimed at someone)
- **Trigger:** Called up when a beat, a shot's `emotion` or a line is hatred or a grudge at a named person (恨, 怨, 仇, revenge). Showrunner at story review and script; Copywriter for the caption.
- **Means:** resentment or hatred with a target. 《说文解字》: 恨，怨也.
- **Line:** 岳飞《满江红》: 靖康耻，犹未雪；臣子恨，何时灭. The target is the enemy who shamed the nation.
- **Scene needs:** a target in frame or named: a face, a name, a weapon pointed one way.
- *From: 沉梦听雨 恨海情天 (Dec 7).*

## 恨, meaning two: 遗恨 (regret that has nowhere to go)
- **Trigger:** Called up when a beat is regret, loss or longing with nobody to blame (遗憾, 遗恨, 怅, a return, a parting, a death). Showrunner at story review and script; Creative director for the look line.
- **Means:** regret at time, fate or one's own choices; nobody to blame. The more common sense of 恨 in classical poetry. In English it collapses into "regret" or "longing".
- **Differs from 怨恨:** no enemy. The loss came from time passing, a parting, or a choice that cannot be undone.
- **Lines:**
  - 秦观《江城子》: 韶华不为少年留，恨悠悠，几时休. Aimed at time.
  - 白居易《长恨歌》: 天长地久有时尽，此恨绵绵无绝期. Aimed at fate, parting by death.
  - 欧阳修《玉楼春》: 人间自是有情痴，此恨不关风与月. Aimed at the feeling itself, not the scenery.
- **Scene needs:** nothing to strike at. A return to an old place, an empty seat, an object that outlived the moment, a person who cannot go back.
- *From: 沉梦听雨 恨海情天 (Dec 7).*

## 恨海情天 · 孽海情天 · 情天情海
- **Trigger:** Called up when a story is a 虐恋, a tragic romance, or love and hate between the same two people. Showrunner at story review.
- **Means:** love so deep it becomes a sea of regret, entanglement and debt, shaped by era and fate. No single English word.
- **Differs:** 孽 adds karmic debt (it was owed); 恨 adds regret (it went wrong); 情天情海 is the scale (sky and sea).
- **Source:** 《红楼梦》 ch. 5, the 太虚幻境 plaque 孽海情天 and its couplet 厚地高天，堪叹古今情不尽；痴男怨女，可怜风月债难偿; 秦可卿's verse 情天情海幻情身. Scholar 刘永济 called the whole novel a history of 情天恨海.
- **Story shapes that carry it** (options; from the reference's history examples):
  - Unreturned devotion (吕雉 and 刘邦): years of hardship borne for him; he turns his favour elsewhere and endangers their children; what is left is power and grudge. The hate measures how much love was not returned.
  - Punish and keep in one act (北魏孝文帝 and 冯幽后): raised above everyone, she betrays him; he kills her lover but never deposes her; his last order sends her to death and to his own grave. 生前纠缠，死后同穴.
  - Open on a contradiction (the reference's hook): someone says they hate a person and in the same breath gives their life for them; the reason comes only at the end.
- *From: 沉梦听雨 恨海情天 (Dec 7).*

## 爱恨交织 · 因爱生恨 · 因情生恨
- **Trigger:** Called up when a character harms or punishes someone they love. Showrunner at story review and script.
- **Means:** 爱恨交织 is the state (love and hate woven into one); 因爱生恨 and 因情生恨 are the cause (hate grown out of love).
- **Differs from 虐恋情深:** that is the modern 短剧 label for the plot; these name the feeling.
- **Scene needs:** the same gesture can read as both. A hand that strikes and then holds; a punishment and a keeping in one order.
- *From: 沉梦听雨 恨海情天 (Dec 7).*

## Hate said for love (以恨言爱)
- **Trigger:** Called up when a line of dialogue declares hate, a threat or a curse between lovers. Showrunner at script.
- **Means:** in Chinese restraint the strongest love is often said as hate or as a threat, and it reads truer than "I love you". Hate is love whose timing failed: two strong feelings that arrived out of step.
- **Line:** 珊瑚枕上千行泪，不是思君是恨君 (tears of hate, not of longing).
- **Scene needs:** a declaration of hate the audience reads as love; the act that follows contradicts the words.
- *From: 沉梦听雨 恨海情天 (Dec 7).*

## 情债 · 风月债
- **Trigger:** Called up when one character keeps giving and the other cannot repay (unrequited, a debt of rescue). Showrunner at story review.
- **Means:** a debt of love: a feeling owed that cannot be repaid. 风月债难偿 in the 红楼梦 couplet.
- **Scene needs:** one side keeps giving and the other cannot give back in kind.
- *From: 沉梦听雨 恨海情天 (Dec 7).*

## 痴
- **Trigger:** Called up when a character chooses a love or a cause knowing the cost. Showrunner at story review.
- **Means:** a love chosen with open eyes that makes a person foolish; it is not blamed on anyone. 人间自是有情痴.
- **Scene needs:** the character knows the cost and does it anyway.
- *From: 沉梦听雨 恨海情天 (Dec 7).*

## 生同衾，死同穴
- **Trigger:** Called up when lovers are separated by death, or a vow covers life and death. Showrunner at script; Copywriter for the caption.
- **Means:** together under one quilt in life, in one grave in death: Chinese restraint in daily speech, extremes in what love promises.
- **Kin:** 梁祝化蝶; the 聊斋 ghost who will not let go after death.
- *From: 沉梦听雨 恨海情天 (Dec 7).*

## 孤独, three kinds
- **Trigger:** Called up when a beat or a shot's `emotion` is loneliness, isolation or exile (孤独, 寂寞, 孤, alone). Showrunner at story review; Creative director for the look line.
- **千万孤独 (alone in a vast emptiness):** one person against a world with nobody in it. 柳宗元《江雪》: 千山鸟飞绝，万径人踪灭。孤舟蓑笠翁，独钓寒江雪.
- **人群中的孤独 (lonely among companions):** people around, and the loneliness is sharper for it; it cannot be diluted by company. 柳宗元《小石潭记》: he goes with friends and two young relatives, yet ends 坐潭上，四面竹树环合，寂寥无人，凄神寒骨，悄怆幽邃。以其境过清，不可久居，乃记之而去.
- **惴栗 (dread under the loneliness):** 惴 as in 惴惴不安, 栗 as in 不寒而栗. 《始得西山宴游记》: 自余为僇人，居是州，恒惴栗. Not fear of hardship, but guilt that others paid for his cause (his reform failed; friends were killed, his mother and daughter died in exile).
- **Differs:** 寂寞 is the state of having no one; 孤独 is being alone in feeling; 凄 adds cold and sorrow; 幽 adds depth and hiddenness.
- **Scene needs:** for the crowded kind, show the companions and keep the lead apart from them (a step back, a look elsewhere); for the vast kind, scale and emptiness; let the scenery carry it and never say the word.
- *From: 沉梦听雨 小石潭记 (Sep 2, 2026) and 雪 (Nov 23, 2026), Dec 7.*

## 意难平 (it never sits right)
- **Trigger:** Called up when a story ends a bond wrongly or too soon (friends, rivals, sworn siblings, a death before reconciliation). Showrunner at story review.
- **Means:** a story or bond that ended wrongly or too soon, and the reader cannot let it go. Not hate and not plain sorrow: a sense of unfairness that stays open.
- **Bonds it names:**
  - 知己 / 总角之好 (friends since childhood): 孙策 and 周瑜, sworn brothers who 升堂拜母 (each greets the other's mother as his own); 孙策 dies at 26 and 周瑜 holds 江东 for him for ten years. In 《三国志》 each one's biography opens with the other.
  - 惺惺相惜 (kindred minds who recognise each other): 上官婉儿 and 太平公主, long told as rivals; an excavated epitaph shows the princess honoured her after her death.
  - 道不同，不相为谋, yet respect to the end: 王安石 and 司马光, friends split by the reform (《答司马谏议书》), enemies for half a life; when 王安石 dies, 司马光, himself dying, asks that he be honoured. 半生为敌，临终一叹.
- **Scene needs:** the bond shown early in a small act (a shared house, a mother greeted), so its loss is felt; the last gesture made toward someone who is no longer there.
- *From: 沉梦听雨 三段意难平的友情 (Sep 17, 2026), Dec 7.*

# Images that carry feeling (意象)

## 雪
- **Trigger:** Called up when the story or a scene's `set` has snow. Showrunner at story review, Creative director for the look line: name which meaning this snow carries before it is written into a prompt.
What snow has carried in Chinese literature (her thesis: in troubled times flowers look like snow, in good times snow looks like flowers):
- **A dream that cannot return:** 张岱《湖心亭看雪》, written after the 明 fell; the snow of 崇祯五年 kept as a memory of a lost country. Her reading: the 小冰河期 cold of those years pushed the steppe south, so the snow is also history's foreshadowing.
- **Talent, then integrity:** 谢道韫, 未若柳絮因风起 (her girlhood line that made her the byword for 咏絮之才); in old age, in the 孙恩之乱, she fights in the snow holding a three-year-old grandson.
- **Heaven answering injustice:** 关汉卿《窦娥冤》, 六月飞雪, one of 窦娥's three vows proven after her execution (see `concepts/oath.md`).
- **Fate that buries everything:** 《红楼梦》, 好一似食尽鸟投林，落了片白茫茫大地真干净; snow as ornament in the garden, as the hollowness behind refinement, and as the fate behind 宝玉 walking away.
- **Solitude:** 柳宗元《江雪》 (see 孤独 above).
- **A turn of fate:** 林冲 at 沧州 in 《水浒传》; the snow collapses the fodder-shed roof, which saves him from the fire set to kill him, and ends the man who endured everything (逼上梁山).
- **Grandeur:** 毛泽东《沁园春·雪》, which she contrasts with earlier 沁园春 poets (纳兰性德, 陆游, 苏轼) held in personal sorrow.
- **Scene needs:** decide which of these the snow means before it falls; the same snowfall reads as memory, justice, fate or freedom depending on what it does to the person.
- *From: 沉梦听雨 文学史上的七场雪 (Nov 23, 2026), Dec 7.*

# How feeling gets into words

## 叠词 (reduplicated words): one character informs, two make a picture
- **Trigger:** writing any Chinese title, caption, voiceover or line that describes a texture, a sound or a mood (rain, wind, light, water, sorrow). Copywriter at release; Showrunner at script. Not for video prompts: the model gets nothing from it.
- **The move:** replace an adjective phrase with one doubled word that carries the sound or texture. Many doubled words copy a sound from nature, and the repetition itself builds the mood.
- **Bank, by what you want to describe** (classical source in brackets):
  - rain: 潇潇 (柳永 对潇潇暮雨洒江天), 淅淅沥沥 (sounds wet), 一声声 (温庭筠, rain heard all night)
  - wind, leaves: 萧萧 (杜甫 无边落木萧萧下), 瑟瑟 and 飒飒 (air through the teeth), 烈烈 (wind on banners)
  - water, sound of strings: 泠泠 (刘长卿 泠泠七弦上), 滚滚 (杜甫 不尽长江滚滚来)
  - light: 溶溶 (晏殊 梨花院落溶溶月, moonlight like silk), 脉脉 (温庭筠 斜晖脉脉水悠悠, light that lingers like longing)
  - blossom, colour: 灼灼 (《诗经》 灼灼其华), 夭夭
  - smoke, mist: 依依 (陶渊明 依依墟里烟)
  - mountains: 重重, 曲曲 (苏轼 重重似画，曲曲如屏)
  - sound of birds, ghosts: 关关, 啾啾 (杜甫 天阴雨湿声啾啾)
  - sorrow: 寻寻觅觅，冷冷清清，凄凄惨惨戚戚 (李清照); 悠悠
- *From: 沉梦听雨 诗词里的叠词 (Oct 23, 2026), Dec 7.*

## Scenery as feeling (一切景语皆情语)
- **Trigger:** writing a voiceover, a caption or a scene description for a beat whose feeling should not be said aloud (loneliness, grief, regret). Showrunner at script, Copywriter at release. For video prompts it is untested: Seedance prompts still name the face's expression.
- **The move:** describe only the place, and let its details be the feeling. 叶嘉莹 said 柳宗元 had 一颗山水寂寞心: everything he describes is his mood made outward.
- **Restraint deepens it:** the calmer and more exact the description, the deeper the hidden pain. 《小石潭记》 never says lonely and every line is lonely (字字不提孤独，却字字孤独).
- **Small behaviours betray the mind:** he counts his steps (从小丘西行百二十步); her reading: orderly counting is what an anxious mind does, like counting sheep.
- **Keep a distance:** he never goes into the pool; he watches it, wanting its clearness and afraid of it. A lead who stays at the edge of something beautiful says more than one who enters.
- **Scene needs:** in a script or a caption, write the place, the light and one small action instead of the emotion word; keep the emotion word in the shot's `emotion` field, where it calls up this file.
- *From: 沉梦听雨 小石潭记 (Sep 2, 2026), Dec 7.*
