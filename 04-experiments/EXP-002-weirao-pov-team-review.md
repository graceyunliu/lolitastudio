# EXP-002: 替嫁第一日 (魏娆的一天) POV 视频 · 四人团队评审

| Field | |
|---|---|
| Experiment ID | EXP-002 |
| Parent world | SEED-002 (嫁金钗 / Where the Mask Ends fandom) |
| Parent hypothesis | HYP-002 C (distribution) + AI video venture (梦女 POV 是否可低成本量产) |
| Question | 一条 40 到 60 秒、文生图加图生视频做出来的第一人称 POV 二创，能不能在 11/10 窗口关闭前，蹭上《嫁金钗》完结热度，并被海外剧粉当成"一个女人在一个宅子里"来看？ |
| AI tools used | Claude 扮演 编剧 / 后期制作 / 剪辑 / 营销 四个 agent，两轮辩论；生成走 fal.ai MiniMax H3 Max（image-to-video）+ Seedream 4.0（首帧图）；剪辑走 ffmpeg + Python 脚本 |
| Inputs | 制作计划文档（12 镜 prompt、一致性 kit）、Fan Research（EXP-001 Phase 2，31 条观察）、分镜页（Claude artifact） |
| Started | 2026-11-05 |
| Status | 评审完成，决议见下。待 Grace 给预算 go 后进入 文生图 节点 |
| Output | 本文件（决议 + 两轮辩论原文） |
| Human evaluation | Grace 填 |
| Next action | 周四 11/6 中午前出 12 张首帧图；Grace 18:00 前逐张批准；周五 11/7 20:00 ET 发 TikTok + 小红书 |

---

## 一、决议（四人达成的版本）

### 1. 声音（Grace 的 Q1）
- 环境声直接用模型原生音频（丝绸、瓷、雨、烛、纸），这是 H3 这代模型的强项，每镜保留，80 Hz 高通，相邻镜 0.3 s acrossfade。某镜冒出模型自带音乐或杂人声，整镜静音，靠 room tone 胶水垫。
- **她全片不出声，不配旁白，不配内心独白。** 字幕就是她的内心。四人一致。
- 全片只有两句人声，都是别人的：S1 丫鬟画外"少夫人，该起了"（改自"小姐"，开头有人叫错她的名字，结尾有人叫对了）；S12 他的「你不是她」。
- S12 那句必须听见，不接受只靠字幕。门槛：768p 跑 3 seed，一条干净（听清、无多余字、口型大致对上）即过；0 条过不跑第 4 条。备选顺序：模型原声 → 男声 TTS（fal 上 MiniMax speech）走 target_audio_url 配闭嘴版 → Grace 自录。闭嘴版 S12 逆光半影，看不出口型（obs 2：这个圈子对配音不陌生）。
- 每条 prompt 末尾加硬规则（H3 没有 negative prompt，只能正着写）："The viewer never speaks, hums or sighs; she has no visible face or mouth. No narration, no singing, no background music, no on-screen text. The only voice is the one the shot names, if any." 同时删掉 S5 的 held breath、S6 的 low exhale、S9 的 breath caught，这三处都在请模型找一张嘴。

### 2. 拼接（Q2）
- Hybrid，剪映不做主力。Claude 写 ffmpeg + Python 脚本：输入 keeper 和 captions.yaml，输出 TikTok、小红书两个母版。脚本做：ffprobe 源参数（第一条 S2 下来先测 width、height、r_frame_rate、nb_frames，时间线跟它走）；按 trim 表切；LAB 空间把每镜色彩均值/标准差对齐到 S1（S11、S12 排除，单做：暗部冷、高光暖）；lanczos 放大到 1080×1920 加轻 grain；libass 烧 ASS 字幕（不出 SRT 进剪映，那就是要省的 45 分钟）；loudnorm I=-14 LUFS、TP -1 dBTP；H.264 CRF 18、yuv420p、AAC 192 kbps 48 kHz、+faststart。帧率按源出片，不硬转 30。
- 剪映只在看完 v1 后某一镜要手动救色时才开，预计 0 到 2 镜。第二到第四集只跑脚本。

### 3. 音乐（Q3）
- 要，但薄。完播率是字幕决定的，不是音乐。
- TikTok 母版不烧音乐：环境声 + 两句台词 + 一条从 S2 最静 2 秒循环出来的 room tone 胶水（-30 dB）。上传时若 app 允许 added sound 音量调到 0，挂《嫁金钗》OST 的 licensed sound（粉丝认得，obs 28 有 OST 帖，sound page 是免费分发）；若最低大于 0，主发不挂任何 sound，sound page 让 15 s teaser 去买。自己上传 OST 算侵权，不做。
- 小红书母版烧一条 royalty-free 古琴或箫独奏，无打击乐，≤ 70 BPM，-20 dB；S2 第一帧进，S11 手合拢时开始淡，S12 第一帧前归零。
- **「你不是她」底下是静音。** 全片唯一的结算，任何铺底都在分它的注意力。teaser 同样。
- 选曲给美国观众的规则：器乐、无歌词、单件乐器、慢；听感是"cinematic + 一件中国乐器"，不是"古风 epic"。

### 4. Vibe（Q4）
- 一天是容器，怀疑是脊柱，不冲突。画面过日子，字幕办案。60 s 版 S1 到 S6 是她的怕，S7 到 S12 是他的疑。
- 对美国观众，"day in my life as…" 读作 cozy vlog 体裁，没有悬念；赢的是 "POV:" 前缀加问题。TikTok 标题 "POV: Day 1 as the fake Wei Rao"。小红书保留 沉浸式｜，那是同一体裁的中文名，"魏娆的一天" 的 vibe 在小红书原生成立。

### 5. 研究怎么用（Q5）
- 第一集骑：obs 19（完结 grief 窗口，POV 让人重活第一天）、obs 12 和 24（置顶评论做"Douban agrees with you"桥）、obs 13（S2 的糙手就是阶级标记，字幕不点名，评论里教词）、obs 15（S10「我饿了」是"魏娆第一次吃肉"梗）、obs 6（金钗和片名）、obs 4（冲喜补进 S5 英文）、obs 11（小而怕的她，粉丝爱的是前 16 集）。
- 第二集：**第 25 集没播、拿去卖 18 块彩蛋包的真婚礼**（obs 1、10）。最想念的一场戏，英文零覆盖，只有本周值钱，最晚周一 11/10 晚发。"第二日 / 第七日" 系列名作废。
- 第三集：真假千金（obs 13、26），常青，"The day they told me I was never a night-soil girl"。
- 不进视频：大结局摄政（obs 7）、洗内裤 meme（obs 15）、历史线（obs 16），这些属于 MDL 长文 ART-001。

### 6. 六节点管线（Q6）
| 节点 | 做法 | 门槛 |
|---|---|---|
| 写剧本 | 已完成，字幕按本文件第二节定稿 | 她不出声；英文现在时 |
| 出分镜 | 分镜页（artifact）待按本决议出 v2 | 每镜一个镜头动作 |
| 文生图 | Seedream 4.0（约 $0.03/张，原生 9:16，多图参考）。三张母版：M1 手（S2，糙手在红被上）、M2 房、M3 他（3/4 侧脸在暗处，prompt 不写剧名和演员名，故意加一个闫桉没有的特征）。其余首帧图从母版 edit：S4/S6/S9/S10/S11 从 M1，S1/S3/S5 从 M2，S12 从 M2+M3。每张 3 候选。光源在图片阶段统一放画面左侧中部（S6、S7、S9、S10），image-to-video 不会挪它 | **12 张首帧图 Grace 逐张批准后，才花第一块钱的视频费** |
| 图转视频 | H3 Max image-to-video，768p，每镜 1 seed，prompt_expansion_mode = disabled。原则：接触和动作在图里已经发生，视频只做最后一寸。手部镜头加 "static camera, locked off, slight breathing sway only"。keeper 取前 4 秒（首帧动画头干净尾漂，剪尾不剪头） | 跑序 S2（P1 手）→ S6（P2 两只手）→ S7（P3 脸）→ S12 台词 3 seed → 其余 |
| 剪辑配音 | 脚本出两个母版，见第 2 条 | 自检十条，见第四节 |
| 自检发布 | 周五 11/7 20:00 ET TikTok 39 s + 小红书 52 s；周六 YouTube Shorts（只为 MDL 嵌入）；周日 MDL 帖子带视频 | 指标见第五节 |

预算（768p 5.17 s ≈ $0.29/条，11/15 前促销价）：图 40 张 $1.50；S1 到 S11 各 1 seed $3.19；S12 说话版 3 seed $0.87 + 闭嘴版 $0.29；S1 画外音测试 480p 两条 $0.36；第二轮按一半重跑 $1.60。**合计约 $7.80，$15 上限内留 $7.20。**

---

## 二、分镜定稿（v2，按决议）

### 顺序和时长
- **TikTok（≈ 39 s）**：S1 4.0 → S2 4.0 → S4 4.0 → S5 3.5 → S6 4.0 → S7 4.0 → S10 4.0 → S9 4.0 → S11 前 1.0 s（无字幕，判决前的那口气）→ S12 5.0 → 问题卡 1.5
- **小红书（≈ 52 s）**：片头卡 1.5 → S1 S2 S3 S4 各 4.0 → S5 3.5 → S6 S7 S8 S10 S9 各 4.0 → S11 4.0 → S12 5.0 → 片尾卡 2.0
- S9 放 S10 之后：光从烛火到黄昏到灯到夜向前走；链条变成 S7 起疑、S10 试探、S9 她明知露馅也走不了、S12 判决。
- S11 和 S12 是两条各 5.17 s 的 image-to-video（后期撤回 10 s 合并：编剧要的是"合拢那一秒切到门口"，是一刀不是一转）。

### 开场
- 主发不冷开。第一帧是 S1 红纱（不是黑场）。上三分之一烧一行 38 px，0.0 到 2.5 s："When did Lu Zhuo know? My version: day one."（营销在第二轮希望片上只放标题、问题句进 description；编剧、剪辑和营销第一轮都要这行在画面上。制片裁定：问题句上画面，标题进封面和 description。）
- 1.0 s 底部进「我醒在别人的喜床上。」持到 4.0 s 切点。
- 冷开场（S12 那句 1.4 s）只给 15 s teaser（S1、S2、S6、S12）。
- 封面：S2 的手，用 Seedream 原图（2K）。小红书可传自定义封面；TikTok 只能选视频帧，而 image-to-video 第 0 帧就是这张图，所以 S2 不掐头几帧。封面文字：替嫁第一日 / Day 1 as the fake Wei Rao。封面和第一帧不写 AI。

### 字幕（中文在上 思源宋体 SemiBold 60 px，英文在下 Source Serif 4 Regular 38 px，白字 2 px 55% 黑描边 + 投影；中文 ≤ 16 字一行，英文 ≤ 44 字符，禁止三行；TikTok 字幕块底边 y = 1450、右侧 140 px 不碰，小红书 y = 1600）

| 镜 | 中文 | English | 备注 |
|---|---|---|---|
| S1 醒 | 我醒在别人的喜床上。 | I wake up in someone else's wedding bed. | 画外：少夫人，该起了 |
| S2 手 | 这双手，不像小姐的手。先藏起来。 | These hands will give me away. Hide them. | P1；封面帧 |
| S3 金钗 | 金钗是她的，脸也要当成她的。 | Her gold hairpin. From today, her face too. | 改为低头看梳妆台，金钗在手里，镜子只占上角且背光（图片模型画不出"镜中不见脸"）；小红书版 only |
| S4 敬茶 | 敬茶。手不能抖。 | Tea for his mother. One tremble, she'll know. | 戴戒指的手已搭在茶托上 |
| S5 门 | 他们说，姑爷病着，见不得光。 | My husband is ill, they say. They bought a bride to cure him. | 冲喜（obs 4）；3.5 s |
| S6 药 | 药凉了。他的手，比药更凉。 | The medicine's gone cold. His hand is colder. | P2；他的手已按在腕上，只做一颤 |
| S7 他 | 他看了很久，像在认人。 | He looks too long. Like he's checking. | P3；he is already looking into the camera, soft focus, face in half shadow with only the eyes catching the candlelight; he blinks and breathes, no turn, no rack focus |
| S8 廊 | 这宅子里，人人都叫我少夫人。 | Everyone here calls me by her name. | 小红书版 only |
| S10 鱼 | 他夹了一块鱼。她不吃鱼。我饿了。 | She never eats fish. I was hungry. | 中文 0.0 到 4.0 s；英文只留这一句，筷子离开碗沿那帧进（≤ 2.0 s），"He puts fish in my bowl." 砍掉，筷子就是这句；鱼已在碗里，筷子在撤；黄昏光从他身后窗进，左侧一盏灯 |
| S9 信 | 娘的药钱收到了。再忍几天。 | From home: Mother's medicine is paid. / Hold on a few more days. | 英文两条定时 0.0 到 1.8 s、1.8 到 4.0 s，手指收紧在 1.8 s 前开始；纯灯光，灯在左 |
| S11 金钗 | 金钗取下来了。今晚，我只做阿丑。 | Hairpin off. Tonight, just Ah Chou. | 月亮换金钗：双手握取下的金钗在窗棂前，灯笼暖反光落在金子上（月光下金子发绿），手慢慢合拢；S3 和 S11 用同一张 prop 图；小红书版完整 4 s，TikTok 只取前 1 s 无字幕 |
| S12 你不是她 | 「你不是她。」 | "You're not her." | 首帧就是他在门口逆光、嘴闭；台词在 silencedetect 起点出字幕，持到尾；之下静音，台词后 hold ≥ 1.2 s |
| 问题卡 | 他第几集认出来的？ | Which episode did he know? | 1.5 s，静音；底部 24 px 小字「替嫁第一日 · 二创自《嫁金钗》· AI fan film, no footage」；loop 接回第一帧 "My version: day one."，问答成环 |

接缝处理：S2→S4 最硬（暖红跳灰青），脚本把 S4 色温 +8 向暖靠，S4 字幕第 0 帧出来接住；S6→S7 烛光对烛光 match cut（光源已统一在左）；S10→S11/S12 硬切，饭厅底噪 L-cut 0.3 s，灯的微响 J-cut 0.3 s，不黑场。

---

## 三、发布定稿

**平台与顺序**：周五 11/7 美东 20:00 TikTok 39 s 先发，同一小时发小红书 52 s（北京周六早 8 点）。周六 YouTube Shorts（公开上传，复制同一 description，只为 MDL 嵌入）。周日 11/9 MDL 讨论板发帖带视频：标题 "[Fan-made, 40 s] Day 1 as the stand-in bride, first-person. AI-rendered, no footage. Which episode do you think he knew?"，正文先两段"豆瓣怎么说"，自曝 AI 放第一段，视频放最后；finale-decoded 长文（ART-001）另开一帖先发，视频帖回复里链回去。Grace 的小时给 MDL 回帖，那是 EXP-001 真正在测的东西。Reels 本轮不发。

**TikTok description**
```
Everyone's asking when Lu Zhuo found out. In my version: day one.
Fan film of Where the Mask Ends (嫁金钗). First-person, original characters. AI-rendered, no footage, no actor likeness.
The setup is canon (she took the deal for her mother's medicine). Him knowing on day one is my what-if, not the show's.
Which episode do you think he figured it out?
Day 2 is the ep 25 wedding they never showed.
#WhereTheMaskEnds #嫁金钗 #LuZhuo #cdrama #cdramatok #POV #hanfu #fanfilm
```
去掉 #Netflix 和 #AChou；不用演员名做标签；不堆 #fyp。

**置顶评论**
```
Douban's top comment (2,486 likes) says she out-plans Zhuge Liang. Day one, she can't hold a teacup steady. So, which episode did he actually know?
```
（obs 12 做桥；"Day 2 if this hits 10k" 删掉，engagement bait 这群人看得出来。待办：Grace 找一条豆瓣"陆濯哪集认出"的帖，回复视频才有真答案。）

**小红书**
- 标题：沉浸式｜替嫁第一日：陆濯第一天就认出阿丑了？
- 正文：你是阿丑，顶着魏娆的名字醒在陆家。藏手、敬茶、喂药、吃鱼，到夜里他只说了三个字。AI生成，原创人物，不用原片。你觉得陆濯第几集认出来的？ #嫁金钗 #阿丑 #陆濯 #沉浸式 #古风

**答 "is this AI?" 模板**：Yes. Script and captions are mine, visuals are AI, no footage, nobody's face. Fanfic with pictures.

**风险**：这个粉圈里 "AI" 是骂人的词（豆瓣热评用"估计是AI"损女主）。封面和第一帧不写 AI；description 第二行、片尾小字、置顶评论永远写，三平台一致；用 fan film / 同人 做壳。TikTok 打开 AI 生成内容标签（触达损失无数据，是猜；不打被下架损失更大）。不用任何原片画面，连封面都不用。S7 的正脸是唯一 likeness 风险：M3 按 3/4 侧脸在暗处出，Grace 加一个看完剧的朋友各看 S7 五秒说"这是谁"，任何一人说出闫桉就重做 M3。

**时间线（美东）**：12 张首帧图周四 11/6 中午前出齐；Grace 18:00 前批完；keeper 周五 10:00 前；母版周五 17:00；20:00 发。首帧图批不完就整体顺延到周六 20:00，不到周日。第二集（真婚礼）最晚周一 11/10 晚发。

**指标（第一集 72 小时）**：TikTok 10k 播放、完播 ≥ 35%、评论 ≥ 50 且 ≥ 10 条报集数；小红书 赞+藏 ≥ 1,000；MDL 48 小时 ≥ 10 回复、零 spam 标记。决策：任一平台达标就做第二集；都不达标但报集数评论占比 ≥ 20%，跳过第二集直接做常青第三集；"is this AI" 负面占比 ≥ 30% 就停视频，转 MDL 文字。

---

## 四、自检十条（剪辑）
1. 0.5× 逐帧看完，任何一帧出现女性的脸即换镜。
2. 手的镜头在 trim 窗内五指齐全。
3. TikTok UI 遮罩 PNG 叠上成片，字幕零像素进遮罩。
4. 中文 ≤ 16 字、英文 ≤ 44 字符、无三行。
5. 无模型自带音乐和杂人声，两句台词手机外放听得清。
6. loudnorm 报告 -14 ±1 LUFS、≤ -1 dBTP，剪点戴耳机无 click。
7. S12 第一帧前音乐为 0，台词后 hold ≥ 1.2 s。
8. 1080×1920、源帧率、CRF 18、+faststart，TikTok 38 到 40 s。
9. TikTok 打 AI 标签、小红书加声明，片尾小字在，S7 的脸不像闫桉。
10. 封面用 S2 手那帧单出 PNG，第一帧是画面不是黑，最后在手机上看一遍。

---

## 五、Grace 待办
- [ ] 给预算 go（上限 $15，预计 $7.80）；fal.ai 在 Chrome 登录。
- [ ] 周四 18:00 前逐张批 12 张首帧图。
- [ ] 找一个看完剧的朋友做 S7 的"这是谁"测试。
- [ ] 查 TikTok 曲库有没有《嫁金钗》OST 的 licensed sound，以及 added sound 能否调到 0。
- [ ] 找一条豆瓣"陆濯哪集认出阿丑"的帖，备回复视频用。
- [ ] （可选，承 EXP-001）r/CDrama 30 分钟。

---

## 六、辩论原文

### 第一轮

#### 编剧
**Q4｜一天是容器，怀疑是脊柱，不冲突。** 画面过日子，字幕办案。60 s 版：S1 到 S6 是她的怕（会不会被认出来），S7 到 S12 是他的疑（起疑、试探、判决），钟点就是节拍。40 s 版：冷开场把判决放在第一秒，之后每个日常动作都成了证据，所以砍 S3、S8、S11 三个环境镜不伤结构，我同意，条件是 S1 改词。开场我选 ②，不选 ①：① 是旁白口吻，第一帧就破沉浸。"Everyone's asking when Lu Zhuo found out" 放文案和置顶评论，不上画面。

**Q1｜她全片不开口。** 字幕就是她的内心，再配一条普通话 VO 等于念字幕；而且一个有旁白的女主听着像在运筹帷幄，正是两边观众都嫌的那个魏娆（obs 12）。全片只留两句别人的声音：S1 丫鬟，S12 他。S12 必须是听见的，不只是读到的；口型糊就用影子版 fallback，台词画外。不要任何带歌词的音乐。

**Q5｜哪些进，哪些不进。** 进这条：陆濯哪天发现（premise；MDL 有人按陆濯视角写了分集梗概，obs 28）；冲喜（obs 4，补进 S5 英文）；金钗和片名（obs 6，S3 加新 S11）；小而怕的她（obs 11、12：手抖，吃鱼是因为饿）。进第二条：被剪掉的真婚礼（obs 1、10）。第二条别拍"第二日"，拍"她没拍到的婚礼"，ep 25 的委屈只有这周有人在乎，窗口 11/10 关。不进视频：真假千金（obs 13）永远不进 POV，我们的阿丑就是穷的；婆婆 vs 女主控（obs 24）只进文案，S4 那只戴戒指的手已经是"婆婆"，够了；大结局摄政（obs 7）不碰，我们是第一天。

**字幕｜** 总规则：英文全部改现在时，只有 S10 最后一句留过去时。三处重写：S5 英文 "Light hurts him" 把"见不得光"译错了，也没讲冲喜，改为 "My husband is ill, they say. They bought a bride to cure him."；S9 英文 "Mom" 太现代，而且丢了"再忍几天"，改为两条定时字幕 "From home: Mother's medicine is paid." / "Hold on a few more days."；S10 "我吃"是判决口吻，判决是 S12 的活，改为 他夹了一块鱼。她不吃鱼。我饿了。/ "He puts fish in my bowl." / "She never eats fish. I was hungry."，国内观众会认出"魏娆第一次吃肉"那个梗（obs 15）。

**三个改动：** S1 丫鬟的"小姐，该起了"改成"少夫人，该起了"，全片第一个声音就是错的名字，40 s 版砍掉 S8 之后，"人人都叫我她的名字"这个意思还在。S7 删掉 "face shown clearly"，只让眼睛接到烛光，脸留在暗里；观众嫌男主木（obs 23），少露脸他们自己会脑补；也彻底绕开演员肖像问题。S11 月亮换金钗：她在夜窗前把取下的金钗握在手里，月光落在金子上，手慢慢合拢，字幕「金钗取下来了。今晚，我只做阿丑。」/ "Hairpin off. Tonight, just Ah Chou."，付清 S3 的伏笔和片名，也付清英文片名 Where the Mask Ends。

**坚持：** 她不出声。两句人声都是别人的：开头有人叫错她的名字，结尾有人叫对了。中间只有她的手。

**挑战：** 后期制作：参考图里"他"那张脸从哪来？如果是原剧截图就违反"不模仿演员"。S12 那句普通话口型跑几条才敢说能用？剪辑：40 s 版从 S10 饭桌直接跳 S12 门口，中间没有夜，拿什么过渡？S10 两条英文各几秒？营销：第二条押"第二日"还是"她没拍到的婚礼"？hook ① 那行字放片头还是放文案？

#### 后期制作
**节点 3 到 4：每镜一张首帧图走 image-to-video；只有 S11+S12 合成一条 reference-to-video。** 三张参考图走 reference-to-video 的旧方案我反对：不锁构图，$0.48 一条，12 镜 × 3 seed = $17，超上限。POV 手部镜头的一致性要在图片层解决，不交给视频模型抽奖。出图用 Seedream 4.0（约 $0.03/张，原生 9:16）：古风、漆木、窗棂、红纱是它的主场。一致性不靠同 seed，靠三张母版加 edit：M1 手、M2 房、M3 他。每张 3 候选，Grace 在图片阶段选定。备胎 Nano Banana edit。跑序：M1 → S2 动画（P1 手）→ S6（P2 两只手）→ S7（P3 脸）→ S12 台词测试 → 其余。

音频：环境声直接用模型的，丝绸、瓷、雨、烛这类 foley 是这代模型的强项；不配旁白。测试：S12 在 480p 跑 3 seed，至少 2 条听清、无多余字、嘴型大致对上才算过；S1 画外音跑 2 条。过不了就静音让字幕扛，不要半截人声，这群观众对配音敏感（obs 2）。prompt_expansion_mode 全程 disabled：kit 就是 prompt，expansion 每条重写一遍等于自己制造漂移。分辨率：keeper 一律 768p，480p 只做音频测试，1080p 不碰。10 秒合并只做 S11+S12。S5+S6 不合并，门到床边是两个机位，10 秒必炸。

预算：纯 reference-to-video $17，纯 image-to-video 3 seed $12.4，我的方案合计约 $8.2。首帧动画的坑：手离开静帧就长手指；该定的镜头自己推；静帧"活"错；S12 嘴在半影里 lip-sync 会糊。对策一句话：**接触和动作在图里已经发生，视频只做最后一寸。** S2 指尖已在袖口；S4 戴戒指的手已搭在茶托上；S6 他的手已按在腕上；S7 他已看着镜头，只做眨眼呼吸（脸"木"不算 bug，obs 23 粉丝本来就这么看男主）；S10 鱼已在碗里，筷子在撤。首帧动画头干净尾漂，keeper 取前 4 秒。

**三个改动：** S12 去掉"从窗转身"，并进 S11。S10 不做"夹起放下"。S3 铜镜里"模糊的红、不见脸"对图片模型是反指令，改成低头看梳妆台，金钗在手里，镜子只占上角且背光。最难三镜：S12、S4、S10。

**坚持：** 一致性在图片阶段赢。12 张首帧图 Grace 逐张批准后，才花第一块钱的视频费。

**挑战：** 编剧：S12 塞了四件事，砍哪件？要一条写死的规则：阿丑全片不开口。剪辑：keeper 按前 4 秒可用交付，43 s 和 57.5 s 还成立吗？营销：hook ② 押在一句我还没证明模型说得出的普通话上，失败了主发切哪个 hook？封面要 Seedream 原图还是视频截帧？

#### 剪辑
**Q2：** 第一集走 hybrid：ffmpeg + Python 脚本，输入 12 个 keeper 和一份 captions.yaml，输出 TikTok、小红书两个母版。剪映只在某一镜要手动救色时才开。第二到第四集只跑脚本。帧率按源出片，硬转 30 会让 S7 的 rack focus 和 S11 的慢推每 5 帧顿一下。

**Q3：** 要，但薄。TikTok 母版不烧音乐：环境声 + 两句台词 + room tone 胶水（-30 dB）；上传时在 app 内挂 OST sound，音量调到 0 或最多 20%。小红书母版烧 royalty-free 古琴或箫独奏，≤ 70 BPM，-20 dB。整体 loudnorm -14 LUFS。

**Q1 混音：** 每镜原生音保留，80 Hz 高通，0.3 秒 acrossfade。S1 丫鬟那句干净就留，脏就删。S12 那句脏了不能删：用闭嘴版配 TTS，逆光半影看不出口型（obs 2）。内心独白 TTS 不做：40 秒里 9 条双语字幕已是两遍叙述，再来一个听不懂的声音是第三遍。

**节奏：** 入点跳过前 10 帧，出点落在最静的 6 帧。S5 3.5，S2/S4/S9 4.0，S12 整 5.0。冷开 1 秒不够，要 1.4 秒。hook ① 1.2 秒黑底 14 个英文词没人读得完，第一帧还是黑。

**字幕：** 思源宋体 SemiBold 60 px，英文 Source Serif 4 Regular 38 px（思源宋体的拉丁同族；霞鹜文楷太可爱，不配替嫁的紧张），白字 2 px 55% 黑描边加投影。中文 ≤ 16 字一行，英文 ≤ 44 字符，禁止三行。TikTok 字幕块底边 y = 1450，右侧 140 px 不碰；小红书 y = 1600。

**接缝：** S2→S4 最硬，S6→S7 烛台左右翻，S9 灯光→S10 黄昏是时间倒退。观众这周正为第 25 集被剪而敏感（obs 1），硬接缝会被读成"又少了一场"。

**三个改动：** TikTok 顺序 S7 → S10 → S9 → S12；主发用 hook ② 1.4 秒；S9 中文缩到「娘的药钱收到了。再忍几天。」。

**坚持：** 「你不是她」底下是静音。

**挑战：** 编剧：冷开场在第 0 秒就把「你不是她」说出去了，S12 再说一遍时观众听到什么新东西？后期：S12 请出两版，S6 和 S7 的烛台固定在画面左侧，告诉我 H3 Max 真实输出的 fps 和像素尺寸。营销：如果 TikTok 不允许 added sound 调到 0，你选 sound page 还是结尾静音？AI 标签触达掉多少，有数据还是猜？

#### 营销
**平台与顺序：** 周五 11/7 美东晚 8 点 TikTok 先发，同一小时小红书；周六 YouTube Shorts（MDL 只能嵌 YouTube）；周日 MDL，是"发帖子，带视频"，裸贴链接就是 spam。双语评论 lane 几乎是空的（obs 29），Grace 中英各一句回每条评论，这才是产品。

**Hook：** ① 洞察对、执行错：1.2 秒黑屏塞 11 个英文词，第一帧是黑的。改成烧在 S1 红纱第一帧上的一行。② 冷开场只给 15 s teaser：43 秒里「你不是她」是唯一 payoff，剧透了评论诱饵就死；这个粉圈正在骂短剧化（obs 26，2,499 赞），经典短剧开法是往枪口上撞。③ 的手帧做封面。

**"Day in my life" vs 短剧：** 对美国观众是 cozy vlog 体裁，没有悬念。赢的是 "POV:" 加问题。

**Description、置顶、小红书文案**：见第三节定稿。

**研究分三集用：** 第一集骑 obs 19、13、12、24；第二集必须是 obs 1 加 10；第三集真假千金常青。"第二日 / 第七日" 作废。

**声音：** 普通话要，这群人默认看字幕，obs 2 甚至在问"为什么闫桉被配音"，他们在乎原声；英文 VO 等于 dub。TikTok 版要有音乐，用 OST licensed sound；小红书版环境音优先。

**风险：** 粉圈里 "AI" 是骂人的词。封面和第一帧不写 AI，description 和置顶永远写。最大的 likeness 风险是 S7 的正脸，演员粉（obs 30）会盯。

**指标：** 见第三节。

**三个改动：** S1 删黑屏；S7 软焦或侧影；TikTok 片尾换成一秒问题卡。

**坚持：** 第二集是第 25 集没播的真婚礼。

**挑战：** 编剧：娘的药钱是 canon 还是 AU，给一行能放进 description 的话。后期：你用什么测试 S7 的脸"不像闫桉"？失败了你接受 S7 永远软焦吗？剪辑：S10 两条英文加一条中文，4.5 秒里英文读者读 10 个词要 2.5 秒，砍哪条？

### 第二轮

#### 编剧
**A. Hook：让步给营销。** 剪辑的问题我答不出：第 0 秒说过的三个字，S12 再说没有新东西。② 只进 15 s teaser。主发烧在 S1 红纱第一帧 "When did Lu Zhuo know? My version: day one."，它剧透的是事实不是台词，而评论诱饵正是事实。片尾问题卡同意。

**B. S11：兼容，而且正好。** 首帧就是我的 S11：她的手在夜窗格前，金钗已取下握在手里，月光落在金上，手慢慢合拢；S12 他在门口逆光。小红书用整段；TikTok 取尾。答后期"S12 四件事砍哪件"：砍口型。逆光里他嘴不动，台词后期叠，原生过测试就用原生，不过就 Grace 自己录；转身已并进 S11。「你不是她」底下静音，同意。

**C. 顺序：同意，S9 放 S10 之后更狠。** S7 起疑、S10 试探、S9 她明知露馅也走不了、S12 判决。S9 从"为什么答应"变成"为什么不跑"。

**D. S7 一句话：** He is already looking into the camera, soft focus, face in half shadow with only the eyes catching the candlelight; he blinks and breathes, no turn, no rack focus.

**E. Description 那一行：** The setup is canon (she took the deal for her mother's medicine). Him knowing on day one is my what-if, not the show's.

**F. 硬规则，确认。** 写进每条 prompt，同时删掉 S5 的 held breath、S6 的 low exhale、S9 的 breath caught。全片人声只有 S1 画外丫鬟和 S12 他。

**G. S10：两语同步拆两条。** 第一条 0.3 s 进：他夹了一块鱼。第二条在筷子离开碗沿那一帧切换，最晚 2.0 s：她不吃鱼。我饿了。/ She never eats fish. I was hungry.

#### 后期制作
**A · M3 他的脸。** 来源只有 Seedream 文生图，prompt 不写剧名、不写演员名，只写类型，并故意加一个 Grace 确认闫桉没有的特征。测试：Grace 加一个看完剧的朋友，各看 S7 keeper 五秒说"这是谁"，任何一人说出闫桉就重做 M3。但这题我让步：S7 永久半影，只有眼睛接烛光，M3 按 3/4 侧脸在暗处出。

**B · S11 金钗版。** 成立，且比转身版好。但我撤回 10 秒合并：编剧要的是"合拢那一秒切到门口"，是一刀不是一转。S11、S12 两条各 5.17 s image-to-video，$0.58。

**C · 两版 S12 加烛台固定。** 闭嘴版 $0.29，说话版 3 seed $0.87。烛台固定免费：图片阶段把 S6、S7、S9、S10 的光源统一放画面左侧中部。

**D · fps 和像素。** 没有实测数，不编。S2 第一条下来先跑 ffprobe，剪辑时间线帧率跟 S2 走。

**E · S12 台词门槛。** 3 seed 768p，一条干净就够。顺序：模型原声 → 男声 TTS（fal 上 MiniMax speech）走 target_audio_url → Grace 自录 → 字幕扛。女声配男台词比 TTS 更出戏；target_audio_url 是否驱动口型未知，不驱动就走闭嘴版加画外。

**F · 她不出声那一行。** 每镜 kit 末尾加："The viewer never speaks, hums or sighs; she has no visible face or mouth. No narration, no singing, no background music, no on-screen text. The only voice is the one the shot names, if any."

**G · S7 → S10 → S9 → S12。** 只影响图片阶段：S10 黄昏光从他身后的窗进来，加左侧一盏灯，他的筷子手变逆光，likeness 更安全；S9 改纯灯光、灯在左。

**预算更新**：合计约 $7.8。

#### 剪辑
**A 开场：让步。** 冷开场退到 15 s teaser。主发第一帧是 S1 红纱，营销那行烧在上三分之一，9 个词 1.5 s 读不完，给 2.5 s。

**B 编剧两问。** 过渡在素材里：切入 S12 前 1 秒的金钗和月光就是"中间的夜"，那 1 秒无字幕，全片唯一空白，就是判决前的那口气。S10 举碗那帧硬切，L-cut / J-cut 0.3 s，不黑场。S10 砍 "He puts fish in my bowl."，筷子就是这句；英文只留 "She never eats fish. I was hungry."，筷子出画那帧进。S9 两条定时 0.0 到 1.8 s、1.8 到 4.0 s。

**C 后期：43 和 57.5 都不成立，变短是好事。** 每镜 4.0，S5 3.5。粗剪你跑：视频硬切不 crossfade，音频 0.3 s acrossfade，字幕 ASS 烧入。不出 SRT 进剪映。

**D 10 s 条。** （后期已撤回合并，改为两条；本条按两条执行：音乐在 S11 手合拢时开始淡，S12 第一帧前归零。）

**E 规则。** 允许 0 音量：挂 OST。最低大于 0：主发不挂任何 sound，sound page 在 teaser 买。OST 若只有 user-uploaded sound，被 claim 是整条静音，风险记营销账上。

**F 问题卡：同意，1.5 s 不是 1 s。** loop 正好：「第几集？」接回第一帧 "My version: day one."。卡底留一行 24 px 小字，粉圈把 AI 当骂人的词，藏比写更挨骂。

**G 金钗。** 金子在月光下发绿，S11 首帧要有灯笼暖反光落在钗上，否则认不出是 S3 那支；S3 和 S11 用同一张 prop 图；调色排除 S11+S12，单做。

守住：台词之下静音；第一帧是画面；字幕一个脚本烧入。让步：冷开场。S12 必须听见，不接受只靠字幕。

#### 营销
**A. Hook，我守。** ② 把唯一的 payoff 在 0 秒花掉；评论诱饵"他第几集知道的"也被视频抢答；粉圈正在骂短剧化（obs 26）；后期还没证明模型说得出这句。② 留给 15 s teaser。若被否决，只接受：S12 原声通过测试，且冷开只给声音压在 S1 红纱上、不给门口画面。

**B.** 结尾静音赢，剪辑对。Added sound 压不到 0 就不挂 OST。AI 标签触达：猜，没有数据；不打标签被下架的损失更大，所以打。

**C.** 片上标题 overlay：替嫁第一日 / Day 1 as the fake Wei Rao。Description 第一行：Everyone's asking when Lu Zhuo found out. In my version: day one.（和 TikTok 搜索词同形）置顶评论见第三节。

**D.** 三改都收。少夫人 替 S8 干活；我饿了 是 obs 15 梗；金钗取下 让 S12 从揭露变成确认。

**E.** 封面用 Seedream 原图；TikTok 只能选视频帧，image-to-video 第 0 帧就是这张图，S2 别掐头。时间线见第三节。

**F.** Grace 的小时给 MDL；第二集是团队的生产小时，最晚周一 11/10 晚发。Shorts 只为 MDL 嵌入。

**G.** 一张卡，1.5 秒，静音，两层：大字 他第几集认出来的？/ Which episode did he know?；小字 替嫁第一日 · 二创自《嫁金钗》· AI fan film, no footage。

---

## 七、制片裁定的两处分歧
1. **S1 画面上烧问题句还是标题。** 编剧、剪辑和营销第一轮都要问题句上画面；营销第二轮改口只放标题。裁定：问题句上画面 2.5 s，标题进封面和 description。理由：TikTok 的 description 在 feed 里折叠成一行，画面上的字才是停下手指的东西。
2. **S11+S12 一条还是两条。** 后期第二轮撤回合并，剪辑按合并版写了 D 条。裁定：两条各 5.17 s；TikTok 版取 S11 前 1.0 s 无字幕做"判决前的那口气"，剪辑的过渡思路照用。
