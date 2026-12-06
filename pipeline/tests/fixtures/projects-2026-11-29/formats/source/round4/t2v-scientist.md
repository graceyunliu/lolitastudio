# Round 4, text-to-video scientist: why it read as slop, and how to get off the average

For Grace, Nov 23 2026. An AI advisor in the research-scientist seat. Sources were opened today; anything unchecked is marked.

## 1. Diagnosis

**Slop is the most likely output, twice over.** A fast distilled video model gives the most typical picture for every phrase (E1: four seeds, one picture). The language model writing the script does the same with jokes: the first line it offers is the likeliest one. Research traces this to "typicality bias" in how these models are trained, and shows AI help makes stories better one by one but more alike as a group ([Verbalized Sampling](https://arxiv.org/abs/2510.01171), [Doshi and Hauser](https://pubmed.ncbi.nlm.nih.gov/38996021/)). Average idea × average picture = the clip everyone has already scrolled past.

**The cat pilots, bluntly:**
- Every choice was the first choice: cute white animal, palace, soft watercolour, "You may rise." A ten-word prompt would give 80% of each episode.
- The line repeats the picture. A cat sits like a ruler and then says a ruler's line. Nothing is learned and nothing is recognised by a US viewer.
- No camera. Even light, centred framing, cuts at exactly 5 and 10 seconds. Real media has a lens, an era and a microphone.
- **My part:** in Round 3 I told you to work on what a machine can score. The pilots passed every instrument (speech right, cuts on time) and failed the only test that counts. Instruments measure correct, not special.

## 2. Principles

1. **The one-line test.** If a stranger's short prompt would produce most of the clip, kill it. Specifics must come from somewhere the model has no default: a real object, a real source text, a real fandom in-joke.
2. **Familiar grammar, unfamiliar content.** People like the most novel thing they can still place ([Hekkert 2003](https://www.jimdavies.org/summaries/HekkertSneldersVanwieringen2003.html), the "most advanced yet acceptable" finding). The format should be recognised in one second; the content should be new in it.
3. **Name the capture device and its flaws.** A 1993 VHS infomercial, a doorbell camera, a chest-mounted action camera. A device is a set of constraints, and constraints are what a series looks like in a thumbnail.
4. **One true thing per clip.** A word, an object, a source. It makes the clip checkable, sendable and hard to copy.
5. **Throw away the likely lines, then ask strangers.** Have the agent write 20 lines with its own estimate of how likely each is, and keep only unlikely ones (the cited method raised variety 1.6 to 2.1 times). Then you cut. **Your cuts are the authorship.**

## 3. Four pitches

### A. Idioms Your Textbook Skipped (danmei and women's fandom)
**Premise:** a real classical idiom of love or longing, acted in 15 seconds in full costume-drama seriousness, with one dry narrator. Episode 1: 断袖, "cut sleeve".
**Stop and return:** English danmei readers already use the word "cut-sleeve" from the translations; few have seen where it comes from. Recognition, then a fact to send to a friend. Next: 分桃, 知己, 画眉, 结发.
**Yours:** classical Chinese, 同人 instinct for restraint, the costume knowledge base.
**Look:** 35mm prestige period drama, long lens, shallow focus, gauze-filtered daylight, black, deep red and gold; near silence.
**Risk:** fan communities distrust AI work: in a 157-person study, 66% said knowing a story was AI-made lowers their interest and 86% want disclosure ([study](https://arxiv.org/abs/2506.18706)). Label it, frame it as history, never as fan art of an existing work.
**Post:** lower third "断袖 duàn xiù · cut sleeve · Book of Han"; "AI-made" tag.
```
integrated_multimodal_description: [Shot 1] Live-action period drama on 35mm film: long-lens close-ups, shallow depth of field, soft daylight through gauze curtains, fine grain, a palette of black, deep red and gold. Slow push in. A Western Han emperor in his thirties in a black robe with wide red-edged sleeves sits at a low lacquer table covered with bamboo-slip scrolls. Beside him a court official in his thirties in dark blue robes has fallen asleep at the table, his head resting on the emperor's wide sleeve. The emperor glances at the door, then down at him. A dry, warm woman (S1) says in an off-screen voiceover: <d>[English] Han dynasty. The emperor has a meeting. His favourite is asleep on his sleeve.</d> [Shot 2] At 00:06.000, the camera cuts to an extreme close-up of the emperor's hand drawing a small bronze knife and slowly cutting through the black silk of his own sleeve. She (S1) says in an off-screen voiceover: <d>[English] So he cuts the sleeve.</d> [Shot 3] At 00:09.500, the camera cuts to a static wide shot: the emperor tiptoes out with one sleeve missing; the official sleeps on, the cut sleeve under his cheek. She (S1) says in an off-screen voiceover: <d>[English] Chinese still calls it cut sleeve. Historians say they were close friends.</d> Both men's lips remain closed. No subtitles, no on-screen text.

overall_soundscape: A quiet hall, silk rustling, a blade parting cloth, soft footsteps on wood, slow breathing.

non_diegetic_music: A single guqin, sparse slow plucked notes, very quiet.
```

### B. 15 Seconds in… (time-travel version)
**My honest read of both versions.** *Real places today:* no. It is the model's single most typical output (tourism stock), it drifts modern, and it shows a real place falsely. *Time travel:* better, but the bare idea is also taken: "POV: you wake up in 1351" passed 18 million views in early 2025 and was mocked for being wrong ([The Tab](https://thetab.com/2025/02/18/from-the-titanic-to-the-plague-heres-an-explainer-of-the-pov-wake-up-ai-tiktok-trend)). **Accuracy is the open lane.** Fixed rule: three beats (see, eat, hear), one sourced fact each, a guide who admits the camera shouldn't exist. Houses and food fit the same rule: a 徽派 courtyard whose roofs send all rain inward, a Song night-market snack.
**Look:** chest-height action camera, very wide lens, walking wobble, natural dusk.
**Risk:** photoreal crowds; modern objects creeping in. Two facts below (800 drumbeats, a million people) are from memory: check before posting.
**Post:** title "15 SECONDS IN CHANG'AN · AD 750", "AI reconstruction" tag, source line at the end.
```
integrated_multimodal_description: [Shot 1] Live-action first-person footage as if filmed on a small action camera held at chest height: very wide lens, slight walking wobble, natural dusk light, dust in the air, no modern objects anywhere. POV shot walking forward through the crowded West Market of Tang dynasty Chang'an: a bearded Sogdian merchant leads one camel past cloth awnings, and women in high-waisted Tang skirts turn to look at the camera. A dry, unhurried woman (S1) says in an off-screen voiceover: <d>[English] Chang'an, year 750. A million people. You are the only one with a camera.</d> [Shot 2] At 00:05.500, the camera cuts to a static close-up of a baker's hands slapping a round sesame flatbread onto the inner wall of a glowing clay oven. She (S1) says in an off-screen voiceover: <d>[English] Dinner is sesame flatbread. A poet reviewed it. Five stars.</d> [Shot 3] At 00:10.500, the camera cuts to a low-angle shot looking up at a drum tower as a drummer strikes a huge drum; the crowd below starts to hurry. She (S1) says in an off-screen voiceover: <d>[English] That drum is curfew. Eight hundred beats. Run.</d> No subtitles, no on-screen text.

overall_soundscape: Market chatter, camel bells, dough slapping on hot clay, fire crackle, then deep slow drumbeats and running feet.

non_diegetic_music: N/A
```

### C. Dynasty Shopping Network
**Premise:** a 1993 late-night infomercial selling real historical objects with their real names. Episode 1: the 竹夫人, "bamboo wife", a woven bamboo bolster hugged for coolness, documented from the Tang ([People's Daily Online](https://en.people.cn/n3/2025/0725/c90000-20345234.html)).
**Stop and return:** every American knows this grammar in one second; the object is real, which is the joke. Next: the back scratcher named "ask no one" (不求人), the bronze ice chest.
**Risk:** the VHS look may come out too clean; the object must be drawn right.
**Post:** yellow price burst, "CALL NOW", lower third with the name and dynasty.
```
integrated_multimodal_description: [Shot 1] Live-action footage with the look of a 1993 American late-night TV infomercial recorded on VHS: soft standard-definition video, slight colour bleed, harsh flat studio lighting, a teal and magenta gradient backdrop. Static medium shot. A cheerful Chinese woman in her forties in a Song dynasty cross-collar robe, hair in a high bun, (S1) fans herself, then points at the camera and says fast in a bright American saleswoman voice: <d>[English] Hot summer nights? No air conditioning for another eight hundred years?</d> [Shot 2] At 00:04.500, the camera cuts to a close-up, slowly pushing in, of a hollow open-weave bamboo cylinder as long as a body pillow on a satin-draped turntable that rotates slowly. She (S1) says off-screen: <d>[English] Meet the Bamboo Wife. She's hollow, she's cool, and she never asks where you've been.</d> [Shot 3] At 00:10.500, the camera cuts to a medium shot of the same woman hugging the bamboo cylinder and grinning at the camera. She (S1) says: <d>[English] Three copper coins. Human wife not included.</d> No subtitles, no on-screen text.

overall_soundscape: A small studio audience gasps at the product reveal and applauds at the end; faint videotape hiss.

non_diegetic_music: Cheap upbeat synthesizer jingle with a drum machine, steady medium tempo, quiet under the voice.
```

### D. Porch Cam
**Premise:** doorbell-camera footage of an American porch; someone from Chinese history arrives. He speaks Mandarin; the homeowner answers in bored English.
**Stop and return:** doorbell framing reads as "this really happened" (the AI trampoline bunnies reached 183 million views, [404 Media](https://www.404media.co/ai-bunnies-on-trampoline-causing-crisis-of-confidence-on-tiktok/)). Ours is plainly a joke, and bilingual by design. Who rings next?
**Risk:** two speakers in two languages in one shot is untested; lines may swap.
**Post:** timestamp, "FRONT DOOR" label, English subtitles ("Lychees! Lingnan to Chang'an. Three horses died!" / "…Three horses.").
```
integrated_multimodal_description: [Shot 1] Night footage from a doorbell security camera on an American suburban porch: fixed wide fisheye lens looking slightly down, washed-out colour, compression blocks, a porch light, a doormat and one cardboard parcel. The camera never moves. A Tang dynasty relay courier in his thirties in a dusty round-collar robe and black cloth headwrap (S1) staggers up the steps, out of breath, hugging a bamboo basket of lychees packed in green leaves; behind him on the lawn a sweating horse steams. He leans into the lens and shouts hoarsely: <d>[Chinese] 荔枝！岭南到长安，跑死三匹马！</d> A bored American woman (S2), heard off-screen through the tinny doorbell speaker, says: <d>[English] Just leave it on the porch.</d> The courier stares into the lens, lowers the basket onto the doormat, and (S1) says quietly: <d>[Chinese] ……三匹马。</d> He keeps staring until the end of the video. No subtitles, no on-screen text.

overall_soundscape: A doorbell chime at the start, crickets, the horse snorting and stamping, heavy breathing, speaker crackle.

non_diegetic_music: N/A
```

## 4. Testing "special" on strangers, this week

Our taste picked the cat. Before any series gets six episodes:
1. **Guess test (free, 10 minutes).** A fresh agent sees frame one and the first line and guesses the ending. If it guesses right, it's the average.
2. **Trial Reels.** Instagram shows a trial reel to non-followers only, with views, likes, comments and shares after about 24 hours ([Meta](https://about.fb.com/news/2024/12/trial-reels-try-content-non-followers/)). Post 3 episodes of each of the 4 formats.
3. **One measure:** shares per 1,000 views, compared by each format's median, never its best clip. Read comments for one thing: do they quote the line or the fact?

## 5. Pick, do-not, disagreements, and the line

**Pick: A, Idioms Your Textbook Skipped.** Hardest to copy, and its audience already owns half the reference. Run C beside it as the broad comedy control.

**Do not make "15 seconds in a real city today".** It is the model's default and it misleads.

**Where I disagree with the opening position:**
- "American TV grammar" has a trap. The vlog and confessional are already the AI default (Bigfoot, stormtrooper and Bible vlogs since mid-2025, [Know Your Meme](https://knowyourmeme.com/memes/ai-vlogs)). Choose grammars that wave hasn't used up.
- "A specific voice" cannot come from agents alone; they average too.
- I'd skip the 山海经 nature documentary: strange hybrid animals are the most recognisable slop there is.

**The line for 擦边.** TikTok makes "suggestive" content ineligible for the For You feed and removes explicit content ([TikTok](https://newsroom.tiktok.com/strengthening-enforcement-of-sexually-suggestive-content?lang=en)); it requires labels on realistic AI scenes and bans likenesses of minors and of private adults without consent ([TikTok](https://www.tiktok.com/transparency/en/supporting-responsible-transparent-ai-generated-content/)). So: adults stated in the prompt, fully clothed, no beds, no real actors, no named novel characters. And a caution from my lens: a handsome photoreal man gazing into the lens is the most average AI output of all. Thirst that is yours comes from trope precision and withheld touch, which is the danmei register anyway, and it also stays recommendable.
