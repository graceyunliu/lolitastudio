# Round 4: the Seedance engineer. Which film grammars the machine can hold

For Grace, Nov 23 2026. AI advisor in the engineer seat. "Tested" means the census table. Your reactions (the fandom seed, 耽美, "15 seconds in…") are folded in.

## 1. Diagnosis

**Slop is the model's defaults showing wherever the prompt was silent.** A fast model fills every unspecified choice with its commonest answer: centred medium close-up, soft even light, slow drift, a pleasant voice, tidy subtitles. One study found 59% of a new TikTok account's first 500 videos were AI slop, and names misshapen lettering and ultra-realistic AI presenters among its marks ([Kapwing, June 2026](https://www.kapwing.com/resources/the-tiktok-ai-slop-report/)). Viewers judge the picture in second one, before any joke.

**The cat pilots left seven choices to the model:** a cute animal in soft watercolour; cuts at exactly 5 and 10 s; ten silent seconds before the line; one line with no reaction; a camera that never performs; the model's own subtitles; sound as wallpaper. That was my advice: I tested the machine and gave the format no rules.

## 2. Principles

1. **Choose every default on purpose:** medium, lens, light, rhythm, voice.
2. **Prefer a dated or rough medium** (16mm, phone footage, 1970s film). It hides the 768p softness and reads as a decision.
3. **Let the format absorb the faults.** Faces don't persist across clips, so the recurring character is a narrator. All type is ours, in post.
4. **Time on the cuts.** Cut times are the one exact clock (15 of 15). Put the turn on a cut, keep shots uneven, make second one already the format. One speaker per shot. Delivery goes in the voice description, outside the tags ([guide](https://comfyui-wiki.com/en/tutorial/advanced/video/minimax/minimax-h3-prompt-writing)). About 2.5 English words a second (my estimate).
5. **One written sound punchline per clip.** Music only as pastiche or as a cue that stops.

## 3. Four formats

### A. Field Unit (山海经 wildlife documentary)
**Premise:** a hushed 1970s nature film documents beasts from the *Classic of Mountains and Seas*, treating its text as a field guide.
- **Stop and return:** an unseen creature filmed as if real; one numbered entry an episode.
- **Yours:** the real text. 帝江 is recorded as "浑敦无面目，是识歌舞": no face, yet it knows song and dance. Your 山海经 films gain a front door.
- **Grammar:** 16mm, long lens through grass, late focus, an elderly narrator.
- **Risk:** the model adds a face. It can't count legs, so grass hides them; its mistakes read as creature design.
- **Post:** lower-third "帝江 DIJIANG · Classic of Mountains and Seas".

```
integrated_multimodal_description: [Shot 1] 1970s 16mm wildlife documentary footage, long telephoto lens, heavy film grain, muted ochre and green. A static shot across a windy mountain slope at dusk, blurred grass blades in the near foreground. Far off, a round sack-shaped animal the size of a sheep shuffles along the ridge: smooth yellow hide glowing ember red along its back, no head and no face at all, several short thick legs, small wings folded flat. The focus arrives a moment late. An elderly British naturalist with a hushed, warm, slow voice (S1) says in an off-screen voiceover: <d>[English] This animal has no face. No eyes. No mouth.</d> [Shot 2] At 00:05.500, the camera cuts to a closer telephoto shot of the same faceless animal. It stops, then begins to sway and lift its legs in a slow rhythm. The naturalist (S1) says in an off-screen voiceover: <d>[English] A two-thousand-year-old field guide records one behaviour. It sings and dances.</d> [Shot 3] At 00:11.500, the camera cuts to a very wide static shot: the tiny animal dances alone on the ridge against the last light. The naturalist (S1) says in an off-screen voiceover: <d>[English] Nobody has explained the singing.</d>

overall_soundscape: Steady mountain wind in dry grass, distant insects, and from the second shot a faint low humming melody drifting across the valley.

non_diegetic_music: N/A
```

### B. 15 Seconds in… (time-travel tourism)
**My honest read of your idea, three versions:**
- **Real cities now: no.** Eigen invents the streets. That is the dishonest kind of realistic AI, and anyone with a phone beats us.
- **House types and food: yes, as episodes of the next version.** Macro food with sound is tested; a 土楼 or 徽派 house is a type, not an address.
- **Places a camera can't go: yes.** Shoot it as phone footage, so the travel-reel grammar is the joke, and let locals stare at the lens.

- **Stop and return:** phone video from Tang Chang'an; next week a Song teahouse, a 红楼梦 banquet. One time-travel history channel has over 610,000 Instagram followers, and its maker admits anachronisms ([The Guardian via inkl](https://www.inkl.com/news/we-can-stitch-together-our-past-the-ai-generated-time-travellers-vlogging-from-history)).
- **Yours:** accuracy: your costume tables by dynasty, and details like the market closing on a gong before sunset.
- **Risk:** modern objects drift in (a truck did in the census); crowds repeat.
- **Post:** card "15 SECONDS IN… CHANG'AN, WEST MARKET, c. 750"; at shot 4: "Closing time. 300 strokes. Everyone out." Caption: "AI reconstruction."

```
integrated_multimodal_description: [Shot 1] Handheld smartphone travel footage, wide lens, natural afternoon light, slightly overexposed sky, small shakes. Walking POV through a crowded Tang dynasty market street in Chang'an: packed earth, timber stalls with plain cloth awnings, loaded Bactrian camels led by a bearded Sogdian merchant in a belted caftan and pointed felt hat. Two women in high-waisted Tang skirts turn and stare straight at the camera, puzzled. Every object is handmade from wood, cloth, clay or bronze. [Shot 2] At 00:04.000, the camera cuts to a handheld close-up of a baker slapping a round sesame flatbread onto the inner wall of a clay oven; glowing coals, smoke, sesame seeds falling. [Shot 3] At 00:07.500, the camera cuts to a handheld medium shot of a dancer spinning fast on a small round carpet, sleeves flying, while a seated man plays a pear-shaped lute and onlookers clap in time. [Shot 4] At 00:11.000, the camera cuts to a handheld wide shot down the street as the light turns gold. A deep bronze gong begins to strike, slow and steady; vendors at once start folding awnings and the crowd walks toward the gate.

overall_soundscape: Dense market chatter, camel bells, flatbread slapping on hot clay and crackling coals, fast lute and hand claps, then a deep gong striking again and again over the thinning crowd.

non_diegetic_music: N/A
```

### C. Very Good Friends (耽美 for the fans who read the subtext)
**Premise:** fifteen seconds of pure danmei longing between two original adult men, then a dry historian insists they were friends.
- **Stop and return:** English-speaking danmei fans know this joke already; the trope of the week (tilted umbrella, caught wrist, shared cloak) is the engine.
- **Yours:** your 同人 years. Later episodes can stage 断袖 (the cut sleeve) and 分桃 (the shared peach), both from the history books.
- **Grammar:** here drama gloss is correct, because it is the quotation: soft diffusion, backlit rain, one slow-motion look. The historian recurs; the couple is new each episode, which solves face persistence.
- **Risk:** three voices in one clip.
- **The line (my 擦边 answer, for the thirst POV seed too):** longing, no contact beyond a hand. Men written as in their thirties, clothed, original, with no likeness to actors or any novel's characters. TikTok requires a label on realistic AI video and bans AI likenesses of minors and of private adults ([TikTok](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content)). Machine-side caution: you can't guarantee how old a generated face looks, so lingering close-ups on a photoreal face are the risky version; voice, hands, armour and restraint are the safe one. I expect Chinese platforms to throttle 耽美 (not checked today).
- **Post:** subtitles "Your shoulder is wet." / "Hadn't noticed."

```
integrated_multimodal_description: [Shot 1] Period romance drama cinematography, soft diffusion, shallow focus, backlit rain, cool teal night with warm lantern light. A medium two-shot on a stone bridge at night in heavy rain: a tall general in his thirties in worn leather armour holds an oil-paper umbrella over a court astronomer in his thirties in dark teal robes who is studying a star chart. The umbrella is tilted entirely over the astronomer; rain soaks the general's shoulder. [Shot 2] At 00:04.000, the camera cuts to a close-up of the astronomer. He looks up from the chart, sees the wet shoulder, then meets the general's eyes and holds the look. He (S1), in a low, quiet, even voice, says: <d>[Chinese] 你肩膀湿了。</d> [Shot 3] At 00:07.500, the camera cuts to a close-up of the general in slight slow motion, rain running off his armour. He almost smiles. He (S2), in a warm, rough, easy voice, says: <d>[Chinese] 没注意。</d> [Shot 4] At 00:11.000, the camera cuts to a wide shot from behind as the two walk away under the one umbrella, the astronomer now half a step closer. A dry, authoritative English historian in his sixties (S3) says in an off-screen voiceover: <d>[English] Historians agree they were very good friends.</d>

overall_soundscape: Heavy rain on stone and oiled paper, a distant night watchman's wooden clapper, footsteps on the wet bridge.

non_diegetic_music: A single slow bamboo flute phrase enters at the held look and stops dead just before the historian speaks.
```

### D. The Dub (1970s kung fu, three translations)
**Premise:** an old kung fu film where the American dub, the English subtitle and the Chinese subtitle never agree.
- **Stop and return:** crash zooms and a dub voice register instantly; the game repeats.
- **Yours:** the three-way joke needs a bilingual author: 师父 becomes "teacher-father", 高 becomes "high".
- **Grammar:** generate 16:9, letterbox inside 9:16. Flat studio light, wigs, snap zooms (native vocabulary), brass stabs.
- **Risk:** shots under 4 s are untested.
- **Post:** yellow dual subtitles: 你杀了我师父！ "You have killed my teacher-father!" / 哪一个？ "Which piece?" / 高的那个。 "The high one." / 都很高。 "All were very high." Slip the audio 4 frames late for true dub drift.

```
integrated_multimodal_description: [Shot 1] 1970s Hong Kong studio kung fu film, anamorphic widescreen, saturated colour, flat bright studio lighting, painted backdrop, obvious wigs and glued-on beards, film grain and scratches. A medium shot of a young swordsman in white slamming his palm on a teahouse table and pointing off-screen. The camera zooms in with large amplitude at fast speed to his furious face. He (S1), in the booming, over-enunciated voice of a 1970s American dub actor, recorded dry and too loud, says: <d>[English] You killed my master!</d> [Shot 2] At 00:04.000, the camera cuts to a medium shot of an old villain with long white eyebrows and a white beard, seated calmly with a teacup. The camera zooms in with large amplitude at fast speed to his face. He (S2), in a nasal, sneering dubbed voice, says: <d>[English] Which one?</d> [Shot 3] At 00:07.500, the camera cuts to a close-up of the young swordsman in white. His finger lowers. He (S1) says, less sure: <d>[English] The tall one.</d> [Shot 4] At 00:11.000, the camera cuts to a close-up of the old villain stroking his beard. He (S2) says: <d>[English] They were all tall.</d> Then he throws his head back and laughs loudly.

overall_soundscape: A hard table slam, a sharp whoosh on each zoom, a teacup rattling, exaggerated cloth snaps when anyone moves.

non_diegetic_music: A 1970s kung fu film score: a brass stab on each zoom, tense bongos and wah guitar under the dialogue.
```

## 4. Pick, "do not", disagreements

**Pick: Field Unit,** with Very Good Friends second. Field Unit is safest on the machine (tested narration, no lips, no face to hold) and feeds your own films. Very Good Friends has the clearest audience, and you know it better than we do.

**Do not:** a beautiful photoreal person talking to camera in clean light with the model's subtitles. That is the named slop category, whatever the script.

**Where I differ from the opening position:**
- It treats slop as a writing problem. It is equally picture and rhythm, judged in second one.
- Step-printing and bad dubbing are ffmpeg jobs, not prompt words.
- Reality parody draws crowds and fire: *Fruit Love Island* reached 300 million views within weeks, then lost 12 of 22 episodes to mass reports and stopped ([DesignRush](https://news.designrush.com/tiktok-series-fruit-love-island-ai-format-risk)).
- Run two formats, not six.
