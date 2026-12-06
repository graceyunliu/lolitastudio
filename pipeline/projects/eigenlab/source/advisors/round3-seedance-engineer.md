# Round 3: the Seedance engineer. The machine, not the flythrough

For Grace, Nov 23 2026. AI advisor in the engineer seat. "Found" means a linked source says it. "Untested" means nobody has tried it on Eigen. I ran nothing myself.

## 0. Where we are, in one line

We have used one output channel of a six-channel machine. Eigen makes **picture, motion, sound, speech, on-screen text and cuts** in one pass. We prompt for picture and motion, mute the sound, forbid speech, avoid text and people, and ask for one shot. Round 3 is about switching the other channels on.

## 1. Capability census: test once, broadly, before choosing

Before betting, run **one census of 120 clips** (six batches of 20, about ten minutes of wall time, free). One seed per cell; any cell that looks alive gets three more seeds.

| Block | Cells | What it asks | Scored by |
|---|---|---|---|
| A. Styles | 20 | One neutral scene (a woman pours tea by a window, a cat on the sill) in 20 looks: photoreal film, 3D animation, anime cel, papercraft stop-motion, paper collage, claymation, pixel art, ink wash, 工笔, woodblock, shadow puppet, felt, picture book, oil, pencil, low-poly, VHS, documentary, macro, black-and-white | Claude on contact sheets |
| B. People | 16 | Face close-up with a change of emotion, hands (writing, pouring), walking, two people, a crowd, dance, eating, child, elder, 汉服 | Sheets |
| C. Speech | 20 | Mandarin to camera, English to camera, off-screen narration, two speakers, whisper, old and child voices, a sung line, a four-line poem, a talking animal, Japanese, a full 15 s monologue | Whisper transcript vs script |
| D. Sound | 12 | Sync (three knocks, footsteps, pouring, chopping, a bell), close-mic ASMR, ambience, three music genres, true silence | Ear plus an audio tagger |
| E. Text | 12 | An English sign; 1, 2, 4 and 7 Chinese characters; a title card; a subtitle; numbers; a brush writing a character | OCR exact match |
| F. Structure | 16 | 2, 3, 5 and 8 shots; one character across shots; dissolve; fade to black; time-lapse; slow motion; split screen; start or end on white | Cut detector plus sheets |
| G. Plates | 12 | Subject on flat green; elements on pure black (snow, petals, smoke, sparks); empty static backgrounds; top-down flat-lay; slow Truck Right across a long scene | Key test in ffmpeg |
| H. Things | 12 | A generic product turntable, liquids, food steam, cloth, glass, fire, vehicles | Sheets |

Output: a one-page **capability card** (green, amber, red per cell). Until that card exists, everything below is ranked on documentation and analogy.

**What the documentation promises (found).**
- **Speech.** Stable dialogue in 11 languages including Chinese ([model card](https://huggingface.co/minimaxai/minimax-h3)). Spoken lines go in `<d>[Chinese] …</d>` with a speaker ID `(S1)`. On first appearance you describe the voice: "character type, age, gender, on/off-screen, pitch, timbre, rate, accent". Narration is "says in an off-screen voiceover" plus a lips-closed sentence ([prompt-writing guide](https://comfyui-wiki.com/en/tutorial/advanced/video/minimax/minimax-h3-prompt-writing)).
- **Text.** MiniMax claims "accurate text and brand rendering" ([launch blog](https://minimax.io/blog/minimax-h3)). Visible text goes in English double quotes, verbatim, in its own language.
- **Multi-shot.** "Native multi-shot modeling" (blog). The guide sets no maximum shot count and says speaker IDs persist across shots.
- **Styles the maker backs.** MiniMax's eight official skills are papercraft stop-motion explainers "with character and scene continuity", paper-collage explainers, hand-drawn hybrids, 3D animated shorts, music videos with subtitles, and product ads with beat-synced typography ([skills summary](https://comfyui-wiki.com/en/news/2026-08-10-minimax-h3-official-skills)). Not one is 古风 watercolour.

**The caveat (found).** The open 4-step H3 warns that "difficult motion, fine detail, and some audio may remain below the base" ([FastH3 card](https://huggingface.co/FastVideo/FastVideo-FastH3-4-step-v1.2)). Small text and clean speech are exactly what a speed-up loses first. That is why the census comes before any bet.

## 2. First principles: which properties are rare

1. **Sound and speech generated with the picture, free.** This is the rarest thing we have, and we mute it. The two largest genres that text-to-video created came from native audio, not from image control. AI ASMR arrived with Veo 3's sound: one glass-fruit clip reached 67.4 million views, and an a16z partner called it "a one step creation process" ([Fast Company, June 2025](https://www.fastcompany.com/91353440/ai-generated-asmr-is-taking-over-tiktok)). AI vlogs followed: a Bigfoot vlog drew 676,400 likes in a month and a stormtrooper vlog 1.2 million in 13 days ([Know Your Meme](https://knowyourmeme.com/memes/ai-vlogs)).
2. **Faster than real time.** Twenty lanes of 15 s clips in about 51 s is roughly 300 s of video per 51 s: six times real time (my arithmetic from the README). That allows what paid tools price out: live output, one clip per customer order, brute-force search.
3. **Same seed, same clip, and seeds converge in the native format.** We read that as a defect. It is also an editor: change one word and the rest stays put.
4. **Cuts inside one generation.** The only text-only route to one character in several framings.
5. **Text in the picture.** If it survives the speed-up, it unlocks titles and personalisation.
6. **362 free images per clip.**

## 3. The possibility space

My framework: **which channel carries the value × where control comes from.** Buyers sit in the shortlist. ● explored, ◐ touched, ○ untouched.

| Channel ↓ / Control → | Prompt | Selection | Post | Structure | Audience | Other models |
|---|---|---|---|---|---|---|
| Picture and motion | ● | ◐ | ◐ | ○ | ○ | ◐ |
| Sound (ambience, foley, music) | ○ | ○ | ○ | ○ | ○ | ○ |
| Speech | ○ | ○ | ○ | ○ | ○ | ○ |
| On-screen text | ○ | ○ | ◐ (our overlays) | ○ | ○ | ○ |
| Cuts and series | ◐ | ○ | ● (20-shot films, cut by hand) | ○ | ○ | ○ |
| Frames as stills | ○ | ○ | ○ | ○ | ○ | ◐ |
| Speed and volume itself | ○ | ◐ | ○ | ○ | ○ | ○ |

Two filled cells out of 42.

## 4. System designs: Eigen as a part

Without image input, control has to come from the system around the model.

- **Layer machine.** Generate a static background plate, then elements separately on pure black (snow, petals, lantern glow, smoke) or on flat green (an animal), and combine them in ffmpeg with screen blend or chroma key. *Where* things sit is then decided in compositing, which is the control text can't give. Normal video models have no transparent output; research models such as [TransPixeler](https://arxiv.org/pdf/2501.03006) and [Wan-Alpha](https://arxiv.org/pdf/2509.24979) exist for that reason (I read titles only). Black and green are the workaround.
- **Harvest machine.** Mine the 362 frames: sharpest stills, upscaled; six-frame carousels (your own `text-overlay.md` spec); a slow Truck across a painted scene stitched into one 长卷 image, then scrolled at any speed you choose.
- **Search machine.** Wording × seeds, scored automatically. The scientist owns this.
- **Series machine.** A fixed "world block" (style, character and voice description, sound field) and a locked seed, with only the action changing. Cuts hold the character inside a clip; the repeated voice description holds it across clips.
- **Order machine.** A template with slots (name, greeting, language). Generate 8, auto-check, deliver the best. One customer, one clip, one minute.
- **Live machine.** A queue and a buffer: audience prompt in, clip on air about a minute later. A developer has already wired H3 Max to a Twitch chat, described as generating "faster than the playback time" ([Digg roundup of the posts](https://digg.com/tech/piwdg4l4); no technical details given). An open-source equivalent on another model exists, with no moderation built in ([Infinite TV review](https://wavespeed.ai/blog/ai-workflows/infinite-tv-real-time-ai-video/)).
- **Relay machine.** Eigen scouts looks and writes sound for free; paid models make only the hero shots.

## 5. Shortlist: ten directions, ranked

Probes use eigen_h3, 768p, three fields, `use_pe` off.

**1. Voice on: spoken 15 s formats.** A character says one line to camera: a palace cat with opinions, a 古人 vlog, a recited couplet, a bilingual one-liner.
- *Exploits:* speech, speed. *Who:* 流量 on TikTok and 抖音. One creator's time-travel history vlogs have 610,000 Instagram followers, made on Seedance 2.0 ([The Guardian via inkl](https://www.inkl.com/news/we-can-stitch-together-our-past-the-ai-generated-time-travellers-vlogging-from-history)).
- *Risk:* speech quality after speed-up, Mandarin tones, lip sync; the "AI slop" label.
- *Probe:* 5 scripts × 4 seeds, 10 s, such as:
```
integrated_multimodal_description: [Shot 1] 2D-animated, hand-painted watercolor. A static medium close-up of a small white cat sitting on a red palace wall at dusk, facing the camera. The cat, with a dry, unhurried middle-aged woman's voice at low pitch (S1), says: <d>[Chinese] 今天又没人给我请安。</d> After the line it blinks slowly and looks away; its tail flicks once.
overall_soundscape: Light evening wind, distant crows.
non_diegetic_music: N/A
```
- *Pass:* Whisper returns the scripted line in 12 of 20, and you would post 5 unedited.

**2. Sound-first clips.** Close-up, close-mic, one material: grinding an inkstone, whisking 点茶, slicing a 琉璃 mooncake.
- *Exploits:* joint sound. *Who:* 流量; the ASMR numbers above. *Risk:* the 2025 trend is crowded; thin audio.
- *Probe:* 10 ideas × 2 seeds, 7 s, music N/A. *Pass:* sound lands on the action in 10 of 20; 3 postable.

**3. Three-shot micro-stories.** Setup, turn, payoff inside one 15 s generation, with lines.
- *Exploits:* cuts, speech. *Who:* series 流量. *Risk:* character drift across cuts.
- *Probe:* the three-shot cat from Round 2, plus a five-shot version and one with a person (12 runs). *Pass:* cuts within 0.5 s and the same character in 3 of 4 seeds.

**4. Layer machine.** As above. The elements on black may also sell as overlay packs (demand unchecked).
- *Risk:* the background won't stay flat black or green.
- *Probe:* 4 plates, 4 elements on black, 4 animals on green. *Pass:* a clean key in 2 of 4 per kind, and one composite you can't tell from a single generation.

**5. Order machine: personalised greeting clips.** A name in calligraphy plus a spoken greeting, for Lunar New Year and birthdays.
- *Exploits:* text, speech, speed. *Who:* money (Etsy personalised listings, 小红书 定制).
- *Risk:* Chinese text from a 4-step model. Fallback: overlay text from your HTML template and let the voice carry the name.
- *Probe:* 6 strings ("福", "新年快乐", "Happy New Year, Emma", "祝王奶奶新年快乐"…) × 4 seeds, 5 s. *Pass:* OCR exact on half the clips of 4 characters or fewer.

**6. Harvest machine: stills, carousels, 长卷.**
- *Exploits:* frames, volume. *Who:* Etsy prints, 小红书 carousels, keyframes for Kling. *Risk:* 768 px softness; motion blur.
- *Probe:* 8 clips of slow Truck Right, 16:9, 15 s, nothing alive in frame; stitch with OpenCV. *Pass:* 3 of 8 stitch without ghosting to 5,000 px or wider.

**7. Styles the maker backs.** Papercraft, collage, 3D, clay, for explainers, children's content and Upwork work.
- *Risk:* none of your taste advantage carries over. *Probe:* census block A. *Pass:* 3 styles hold for 5 s with better motion than our watercolour.

**8. Matched variant sets.** One scene, one seed, one word changed: four seasons, dawn to night, six colourways.
- *Exploits:* determinism. *Who:* Etsy bundles; season crossfades.
- *Probe:* 1 prompt × 8 one-word edits, same seed. *Pass:* 6 of 8 keep the layout.

**9. Live machine.** A festival-night stream where viewers' wishes become clips.
- *Who:* 流量 plus gifts. *Risk:* moderation, platform AI-label rules, Eigen's limits and terms.
- *Probe (private):* a script feeds 30 mock comments, generates 4 each, airs the best to a local stream for 15 minutes. *Pass:* under 90 s from comment to air, no gaps.

**10. Free sound department.** Ambience and foley beds from Eigen for your paid, silent or re-scored clips.
- *Probe:* 10 sound-only prompts over a plain picture; extract WAV. *Pass:* 5 clean beds, no music bleed.

## 6. Portfolio

**Days 1 to 2.** The census. Read Eigen's terms. I searched and found no public Eigen documentation.

**30 days.** Keep the Lunar New Year loops, at about a third of the effort, and improve them with 4 and 8. Run probes 1 and 2 in week one and post ten clips of whichever passes. Run probe 5 by Dec 1; if it passes, add personalised 拜年 clips to the collection.

**90 days.** A spoken series (1 + 3). The order machine as a standing service. One live pilot at the Lantern Festival.

**Stop.** Flythrough tuning beyond the one ending fix. Muting by default. Watercolour only. Judging ourselves against image-to-video creators.

**My one bet: turn the sound on (1 and 2).** The proven text-to-video genres needed a voice and a microphone, not a route drawn on a still. It is the one place where having no image input costs us nothing.

**Where the others will disagree.**
- The professor will call vlogs and ASMR crowded and slop-prone, prefer Etsy, and call the live machine a toy that platforms will throttle.
- The scientist will want the search loop built before any direction is picked.
- Both will doubt Chinese text at 4 steps. So do I; that is why 5 has a fallback.

**Risks carried over.**
- H3's licence grant excludes the US, EU, UK and South Korea, and asks products above US$20 million revenue for written permission ([RITS, secondhand](https://rits.shanghai.nyu.edu/ai/minimax-ships-h3-weights-with-the-us-and-eu-excluded/)). I found nothing on outputs. MiniMax calls the limit "not yet", not "not ever" ([licence Q&A](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/QA-about-License.md)). You are in New York, so Eigen's own terms decide.
- Exit routes exist: Atlas, which you already use, lists `minimax/h3-fast` at $0.044/s ([Atlas](https://www.atlascloud.ai/models/minimax/h3-fast/text-to-video)); fal lists H3 at $0.06/s for 768p and returns the `expanded_prompt` ([fal](https://fal.ai/models/minimax/h3/text-to-video/llms.txt)). A few cents there would show us official dialogue formatting.

**Could not verify:** speech, text and multi-shot quality on Eigen (all untested); that Eigen is H3; Eigen's terms; any figures for the Twitch stream.
