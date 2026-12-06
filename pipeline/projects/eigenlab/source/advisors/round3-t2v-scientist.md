# Round 3: text-to-video research scientist (the method)

For Grace, Nov 23 2026. I am an AI advisor in the research-scientist seat. Every paper and example below was opened and checked today. "Hypothesis" and "unverified" mean exactly that.

## 1. First principles: what is rare here

**We have been using a research instrument as a paintbrush.** Four properties matter more than any prompt trick.

1. **Free and about 6× faster than real time** (20 jobs × 15 s of video per roughly 51 s, if parallel jobs don't slow each other; unverified). That is about 1,400 clips an hour. A creator on a paid image-to-video tool makes 3 to 5 takes. Research groups get their best gains exactly this way: Google's VISTA agent generates, judges, criticises and rewrites prompts in rounds on Veo 3, with sound included in the judging, and people preferred its output in 66% of comparisons ([VISTA](https://arxiv.org/abs/2510.15831)). We can run that loop every night for nothing.
2. **Deterministic, and in the three-field format the seeds converge** (E1). So a prompt behaves almost like a function: same words, same picture. That makes Eigen a **renderer with a text API**. Change one word and you get a clean experiment, or a matching variant.
3. **One generation is one shared context.** Picture, ambience, voice and every cut inside a 15 s clip are made together, so they agree with each other. Image research finds the same thing: put a whole story into one prompt and the character stays the same without any training ([One-Prompt-One-Story](https://arxiv.org/abs/2501.13554), [In-Context LoRA](https://arxiv.org/abs/2410.23775)). The natural unit of work is therefore **a 15 s scene with cuts and sound**, not a silent single shot.
4. **Some targets can be scored by a machine.** A spoken line can be transcribed and compared with the script. Text on a sign can be read by OCR. Cut times, loop seams and "is this the same cat" can all be measured. Search only works where a score exists. We spent two rounds on ending composition, the one target with no reliable score.

**What we have suppressed:** sound, voices, cuts, people, photoreal looks, humour, on-screen text, 16:9, and every genre except 古风 watercolour. The cost of muting is concrete. The 2025 "impossible ASMR" wave (glass fruit, one clip at 67 million views) happened because Veo 3 made sound with the picture; an a16z partner called native sound "such a huge unlock" ([Fast Company](https://www.fastcompany.com/91353440/ai-generated-asmr-is-taking-over-tiktok)). We own that same property and switch it off.

## 2. The map

My framework: **unit of output × where control comes from**. The unit decides what can be posted or sold. The control source decides what we must build. Audience and buyer are tagged per direction in section 4.

● explored, ◐ touched, ○ untouched.

| Unit of output | Wording | Structure in prompt | Seed and template | Search and scoring | Post | Audience | Code, other models |
|---|---|---|---|---|---|---|---|
| Still frames | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Single silent shot | ● | ◐ | ◐ | ◐ | ◐ | ○ | ○ |
| 15 s scene with cuts and sound | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Assembled film or series | ◐ | ○ | ○ | ○ | ◐ | ○ | ○ |
| Matched set (many variants of one thing) | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Branching or interactive piece | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Endless stream | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| 3D scene | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Knowledge (maps, recipes, data) | ◐ | ○ | ○ | ○ | ○ | ○ | ○ |

About 150 clips, nearly all in one row and one column. Everything else is unknown, not "bad".

## 3. System designs: three machines

**Machine A: the census (once, one afternoon).** Stop learning by anecdote. Benchmarks define what to measure: VBench-2.0 has 18 dimensions under human fidelity, controllability, creativity, physics and commonsense, and scores them with VLM questions plus specialist detectors that agree well with people ([VBench-2.0](https://arxiv.org/abs/2503.21755)); T2V-CompBench covers counting, placement and binding; JavisBench covers sound-picture sync ([JavisDiT](https://arxiv.org/abs/2503.23377)).
- **Dimensions:** genre (20: drama, comedy, ad, food, ASMR, news desk, vlog, music video, horror, kids, explainer…), look (12), subject (faces, hands, crowds, animals, products, UI), sound (ambience, foley, music by genre, speech in English and Mandarin, voice-over, singing), structure (1, 3, 5 shots; split screen), on-screen text (English, Chinese), shape and length.
- **Sampling:** a full grid is millions of cells. A script draws a balanced sample where every level appears at least 6 times, at 5 s, 2 seeds: about 400 clips, under half an hour of generating.
- **Scoring by instruments:** Whisper for speech accuracy ([Whisper](https://arxiv.org/abs/2212.04356)), OCR for text, scene detection for cut timing, YAMNet for music, image-embedding match across shots for identity, optical flow for motion, and Claude on contact sheets for yes or no content questions. **Claude cannot hear**, so audio needs instruments plus Grace's ear on a 40-clip blind sample.
- **Output:** a heat map of strong, usable and broken. This is Automated Capability Discovery, where one model proposes and scores tasks for another and matches human surveys closely ([ACD](https://arxiv.org/abs/2502.07577)).

**Machine B: the overnight explorer.** Keep a grid (genre × look × sound type). Each cell holds its best clip and prompt. Agents rewrite prompts from strong cells to fill weak neighbours, the judge keeps the winner, repeat. This is quality-diversity search ([MAP-Elites](https://arxiv.org/abs/1504.04909), [QDAIF](https://arxiv.org/abs/2310.13032)) with VISTA-style pairwise judging. Rule: each morning Grace picks between 20 pairs; if the judge agrees with her less than 70% of the time, fix the judge before generating more.

**Machine C: assembly by search.** Published long-form systems plan with an LLM first ([VideoDirectorGPT](https://arxiv.org/abs/2309.15091), [MovieAgent](https://arxiv.org/abs/2503.07314)); VideoDirectorGPT then holds characters with a layout-controlled generator, a kind of control we don't have. Our substitutes: (1) pack what must match into one generation; (2) **typicality** (hypothesis): since seeds converge, the same character sentence repeated word for word may give nearly the same character in separate clips; (3) generate 5 to 10 candidates per scene and let a script choose the chain whose neighbours match best.

**New kinds of output:** matched sets, branching films with every branch rendered, streams, 3D scenes, and the knowledge itself.

## 4. Ten directions, ranked

**1. The Atlas: the lab as a product.** Run Machine A, publish the map ("400 things a free video model can and can't do"), then let Machine B grow it. *Exploits:* speed, cost, seeds. *Who:* creators who save how-tos (流量); Upwork clients buying automated QC (money). *Risk:* judge quality. *Probe:* a 100-clip mini census on genre × sound × structure. **Pass:** at least 5 cells outside 古风 watercolour that Grace rates at or above our current best.

**2. Talking 15 s scenes.** Scripted scenes with a spoken line and two or three cuts, made in one generation: one 成语 a day said in Mandarin then English, or micro-drama beats. *Exploits:* joint audio, shared context, machine-checkable speech, Grace's two languages. *Who:* language learners and C-drama fans on TikTok, Shorts and 小红书. *Risk:* the fast H3 card warns "some audio may remain below the base" model ([FastH3](https://huggingface.co/FastVideo/FastVideo-FastH3-4-step-v1.2)); Mandarin speech is untested. *Probe:* 5 lines × 2 languages × 2 seeds = 20 clips, using the guide's syntax:
```
[Shot 1] 2D-animated, watercolor; warm lamplight. Medium shot of an old tea master with a grey beard (S1) pouring tea. He says in a calm, low voice: <d>[Chinese] 欲速则不达。</d> [Shot 2] At 00:07.000, the camera cuts to a close-up of the cup overflowing. He (S1) says: <d>[English] More haste, less speed.</d>
```
**Pass:** Whisper finds at most one wrong word or character in 12 of 20, and Grace calls the voice natural in 8.

**3. Matched sets from templates.** A prompt with slots (animal, season, hour, name) renders a whole catalogue: 12 zodiac animals × 4 seasons in ten minutes, or a made-to-order loop with a child's name on the lantern. *Exploits:* determinism, cost. *Who:* Etsy buyers (bundles, personalised listings); the Lunar New Year collection becomes its first instance. *Risk:* a slot change may shift the whole layout. *Probe:* one fixed scene × 12 animals × 2 seeds, plus 8 runs with a name in quotes. **Pass:** 10 of 12 read as one set; OCR reads the name exactly in 4 of 8.

**4. A series held together by typicality.** Recurring characters across separate clips with no references, by repeating exact sentences and picking the best-matching candidates. *Exploits:* seed convergence, search. *Who:* series followers; it is the gate to micro-drama. *Risk:* the hypothesis may be false. *Probe:* one character sentence in 8 different scenes × 2 seeds, mixed with 4 decoys. **Pass:** Grace, blind, sorts 6 of 8 as the same character.

**5. Sound-first formats.** The sound is the content: impossible ASMR, 古风 foley (grinding ink, tearing silk, a guqin string). *Exploits:* joint audio, volume. *Who:* TikTok and 抖音 feeds. *Risk:* a crowded, fast-moving trend. *Probe:* 20 clips of 5 s. **Pass:** Grace would post 6 with the native sound untouched.

**6. Hook lab.** Twenty different first three seconds for one idea; the platform's retention data picks. Use it on her own posts and sell it as a service. *Exploits:* speed, parallel jobs. *Who:* Upwork clients and brands. *Risk:* licence for client work. *Probe:* one concept × 20 hooks from 4 angles. **Pass:** 8 postable and clearly different from each other.

**7. Branching film.** Render every branch, since branches cost nothing; a three-choice story is 15 clips. Bilibili's 互动视频 editor takes plot trees of up to 200 parts, horizontal only ([Bilibili help](https://www.bilibili.com/opus/1146916045161758768)); elsewhere, polls choose tomorrow's branch. *Exploits:* cost, multi-shot. *Risk:* joins between clips. *Probe:* one 15-clip tree, 16:9, joined through dark frames. **Pass:** all 8 endings playable with at most 2 jarring joins.

**8. Audience-bred series.** Post four siblings; the most-saved one "breeds" the next four. Electric Sheep has run on this since 1999, with viewers' votes as the fitness function ([Electric Sheep](https://en.wikipedia.org/wiki/Electric_Sheep)). *Exploits:* seeds, one-word mutations. *Who:* followers who return to see what won. *Probe:* 3 generations × 8, Grace as selector. **Pass:** a blind viewer prefers generation 3 over generation 1 in 6 of 8 pairs.

**9. Video to 3D.** Reconstruct a scene from an arc shot, then fly any camera path through it: route control without image input. VGGT recovers cameras and depth from frames in about a second ([VGGT](https://arxiv.org/abs/2503.11651)); MEt3R scores 3D consistency without camera poses ([MEt3R](https://arxiv.org/abs/2501.06336)). *Risk:* flat watercolour may not be 3D-consistent; running this on a Mac is unverified. *Probe:* 4 arc clips in 2 looks. **Pass:** a smooth recovered camera arc in at least one look.

**10. Endless channel.** A stream whose prompt drifts (dawn to night, season to season); 4 of the 20 slots keep it ahead of real time. "Nothing, Forever" drew tens of thousands of concurrent viewers, then was suspended after a character's hateful jokes went out unmoderated ([The Batch](https://www.deeplearning.ai/the-batch/ai-generated-sitcom-nothing-forever-booted-from-twitch)). *Risk:* repetitive-content rules, moderation, silent model changes. *Probe:* 40 clips joined into 10 minutes. **Pass:** automatic checks reject under 20%.

## 5. Portfolio

**Days 1 to 30.** Day 1: the mini census and probes 2, 3, 4 and 5, about 200 free clips. Keep the Lunar New Year loops, but build them as direction 3 (a template with slots), so the cash project also tests a new machine. From week 2, Machine B runs nightly on the two best cells, and one daily format ships from direction 2 or 5.

**Days 31 to 90.** If probe 4 passes, start a series and use direction 7 or 8 as its hook. Run probes 9 and 10 once each and spend no more unless they pass. Publish the Atlas.

**Stop:** tuning flythrough endings; muting audio by default; seed-only best-of-N; one-off hand-run tests with no logged score; treating one look as the whole model.

**My one bet: scripted 15 s scenes with sound, built from templates and picked by instruments** (directions 2, 3 and 4 are one machine). It uses the two rarest properties we mute, has a score a machine can check, and leans on Grace's bilingual edge. If Mandarin speech fails the probe, fall back to 5 plus 3.

**Where the others will disagree.** The engineer will say speech is the first thing a 4-step model loses and will prefer compositing and post. The professor will say Etsy has a date and a working shop, that volume formats hit repetitive-content and AI-label rules, and that a census is a researcher's indulgence. My answer: the census costs one afternoon, and every direction on all three memos is a guess until it exists.

**Still unread:** Eigen's terms. The fast H3 checkpoint inherits the H3 Community License, and the board already noted its bar on training other models with outputs, so "datasets" here means our own maps and preference logs, not training data for sale.

## Sources (all opened Nov 23)
- VISTA (Google, CVPR 2026): https://arxiv.org/abs/2510.15831
- Automated Capability Discovery (Lu, Hu, Clune): https://arxiv.org/abs/2502.07577
- VBench-2.0: https://arxiv.org/abs/2503.21755 ; T2V-CompBench: https://arxiv.org/abs/2407.14505
- JavisDiT and JavisBench: https://arxiv.org/abs/2503.23377
- Whisper: https://arxiv.org/abs/2212.04356
- MAP-Elites: https://arxiv.org/abs/1504.04909 ; QDAIF: https://arxiv.org/abs/2310.13032
- One-Prompt-One-Story (ICLR 2025): https://arxiv.org/abs/2501.13554 ; In-Context LoRA: https://arxiv.org/abs/2410.23775
- VideoDirectorGPT: https://arxiv.org/abs/2309.15091 ; MovieAgent: https://arxiv.org/abs/2503.07314
- VGGT: https://arxiv.org/abs/2503.11651 ; MEt3R: https://arxiv.org/abs/2501.06336
- H3 prompt format (dialogue tags, speaker IDs, timed shots, quoted on-screen text): https://comfyui-wiki.com/en/tutorial/advanced/video/minimax/minimax-h3-prompt-writing
- FastH3 4-step card (text-to-audio-video only; audio and motion caveats; licence): https://huggingface.co/FastVideo/FastVideo-FastH3-4-step-v1.2
- AI ASMR and Veo 3 (Fast Company, June 23 2025): https://www.fastcompany.com/91353440/ai-generated-asmr-is-taking-over-tiktok
- Nothing, Forever (The Batch): https://www.deeplearning.ai/the-batch/ai-generated-sitcom-nothing-forever-booted-from-twitch
- Electric Sheep: https://en.wikipedia.org/wiki/Electric_Sheep
- Bilibili 互动视频 help post (Dec 16 2025): https://www.bilibili.com/opus/1146916045161758768

Not re-verified today: the `[Chinese]` dialogue tag (I read it in the official guide in Round 1; today's copy showed only `[English]` examples), and Eigen's speed for 5 s clips.
