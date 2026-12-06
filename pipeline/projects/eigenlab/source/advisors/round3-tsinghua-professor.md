# Round 3: the 清华 AI professor. What is Eigen for?

To Grace, Nov 23, 2026. From the professor seat (an AI advisor in this role). Lens: strategy. Every market number below comes from a source I opened today (list at the end). "Unverified" marks what I could not check.

## The short answer

**Minutes of AI video are no longer scarce, so a free clip is not an edge when it is sold as a clip.** In China, contract rates for AI drama fell from ¥3,000 to 5,000 a minute to ¥400 to 1,000. Income per 10,000 plays fell about 90% in a year. 抖音 took in 221,900 new AI drama titles in the first half of 2026 and 0.48% of them passed 100 million views. Ad buying is 70 to 80% of a title's cost, and about 90% of the companies lose money (36Kr, Huxiu). Everyone's generation is cheap now. Attention, trust and timing are what cost money.

So what does Eigen make cheap that is still expensive for everyone else? Three things: **being wrong** (research and selection), **waiting** (a clip made for one person or one comment, minutes later), and **sound in one step**. We have used none of them. We have run Eigen like a slow paid tool: a few silent runs, one style.

## 1. First principles

| Property | What it really buys | Evidence that it matters | Our use so far |
|---|---|---|---|
| Free, 20 in parallel, about 6 minutes of video per minute of clock time | A **research budget** nobody paying can match: a 10,000-clip study is one night for you and $7,500 to $12,000 at official H3 prices. And **response time**: made for you in minutes, or live. | A developer wired H3 Max to Twitch so that chat prompts become a continuous stream, generated faster than it plays (Digg roundup). fal.live bills itself as AI television directed by its viewers (secondary source). | Dozens of runs, judged by hand |
| Sound and voices | New formats, not better old ones. H3's README lists stable speech in 11 languages, Chinese and English included, with lip-synced dialogue. | Veo 3's native audio created AI ASMR within weeks: one glass-fruit clip reached 67.4M views and one new account neared 200K followers in ten days (Fast Company, June 2025). | Muted |
| Text is the only input | A weakness for camera paths. A **strength** for anything personal: names, lines, languages and jokes all enter as words, where a bilingual writer beats a prompt hobbyist. No uploads also means no real person's face or voice, which is what 抖音's April 2026 enforcement targeted (538,000 infringing AI videos removed). | QQ News | Scenery nouns only |
| Seeds repeat, and converge in the three-field format | Same words, same world: matched sets, serial episodes, branches computed in advance, public claims that others can re-run. | E1 | Treated as a problem |
| Timed cuts inside one clip; on-screen text (fal's H3 guide claims legible text; untested on Eigen); 362 frames per clip | Continuity inside an episode, titles, stills. | fal guide | Untested |

Suppressed so far: sound, speech, cuts, people, humour, written text, every style but watercolour, every genre but 古风, and any input from an audience.

## 2. The possibility space: five things you can sell

I organise by **what is scarce for the buyer**, because that decides price and defensibility. Output type does not.

| You sell | The buyer's scarcity | Eigen property rewarded | Real analogues | Status |
|---|---|---|---|---|
| **Asset:** a file that fits a slot | A loop of the right size and mood | Very little: 20 runs are enough | Etsy loops; Spotify Canvas (9:16, 3 to 8 s); stream and tabletop-game scenes | **Explored. This is our whole corner.** |
| **Attention:** a series with an author | Something worth following | Sound, voice, cuts, selection | AI pet dramas: 《胖橘的故事》 has 103 episodes and 190M plays; brand posts on such accounts quote ¥4,500 to ¥80,000 (人人都是产品经理, Oct 2026) | Silent and wordless only |
| **Response:** made for me, now | Being answered | Speed, text input, seeds | Personalised Santa videos at $7.99; streams steered by chat | Untouched |
| **Knowledge:** what works on this model | Tested answers | The free research budget | 闲鱼 had 9.8M AI-service orders in H1 2026; one ¥9.9 漫剧 tutorial sold about 17,000 copies; 小红书 now has a marketplace for creator-built Skills | Internal kb only |
| **Service:** a faster decision | Seeing 20 options before spending budget | Speed in the room | Previz and pitch work | Untouched |

Each row can face four buyers: Chinese viewers, overseas viewers, other creators, businesses. Of those twenty cells we have worked one and a half.

## 3. Eigen as a component

Without image input, control comes from six places:
- **Words in:** an order form, a comment, a name list, a script. This is the personalisation channel.
- **Selection:** generate 20, an agent scores them, you see 3. Whisper (free speech-to-text) can check spoken lines automatically, the way the scene detector checks cuts.
- **Structure:** a fixed episode template and a world bible in words. Converging seeds become a stable cast.
- **Post:** overlaid text, loop points, a replacement voice track if the native voice drifts.
- **Audience:** comments and polls as the prompt queue.
- **Time:** generation outruns playback, so a buffer can become a stream.

One machine serves all of it: **queue → writer agent (three fields) → Eigen × 20 → judge agent → one approval screen → publisher.** Orders, comments, census cells and episodes are different queues into it. Build it once in Studio.

## 4. Ranked shortlist

**1. The unmuted series: one speaking character, bilingual.** A recurring animal (the white cat) says one line per episode on 古风 life, drama tropes and words, in Mandarin with English subtitles or the reverse. Three shots, 15 s, native sound.
- **Uses:** voice, timed cuts, selection, your writing in two languages.
- **Who:** 流量 first, then brand posts; the pet-drama accounts show that ladder. English-speaking C-drama fans are an audience you have already studied.
- **Risk:** with no audio reference, the voice may change from clip to clip.
- **Probe (24 runs):** 3 lines × Mandarin and English × 4 seeds, each written as `The white cat says in a calm, low woman's voice, in Mandarin: "…"`. Pass: Whisper transcribes 18 of 24 correctly and you hear one voice in at least half. Fail: keep the character and narrate with one TTS voice in post.

**2. Reply with a clip.** Each episode ends on a question ("where does she go next?"), and the best comments get a clip made within the hour. The audience writes the prompts and watches you answer.
- **Uses:** speed, text input, the machine in section 3.
- **Who:** 流量. Replies raise comments and return visits. This is the growth engine for direction 1.
- **Risk:** requests that need control we lack; moderation.
- **Probe:** a dry run on 20 real "想看…" comments copied from popular 古风 posts. Pass: a median under 10 minutes from comment to approved clip, and 10 of 20 postable.

**3. The open fieldbook.** Run the census the other two advisors will design, then publish it: a tested, bilingual dictionary of what H3-class models obey, with side-by-side clips and exact prompts. Later, a paid pack or a 小红书 Skill.
- **Uses:** the research budget; repeatable seeds.
- **Who:** creators in both languages (H3 is open-weight, with users on fal and ComfyUI). Money through packs, tools and your Upwork positioning.
- **Risk:** free guides exist (fal, Kapwing), so yours must be *measured*. Eigen may differ from official H3.
- **Probe:** publish the 12-move camera grid, already planned, as one post in each language. Pass: saves at 3× your account median within 72 hours.

**4. Sound-first shorts.** Close-up sensory clips where sound is the hook: an ink stick grinding, a knife through a glass persimmon, rain on banana leaves, an abacus.
- **Uses:** sound, volume with selection, a second style (macro photoreal).
- **Who:** 流量 on TikTok, Reels and 抖音.
- **Risk:** the speed-up may have dulled the audio. The glass-fruit wave is old, so the 古风 objects must carry it.
- **Probe (20 runs):** 5 objects × 4 seeds, a detailed `overall_soundscape`, music N/A. You listen on headphones. Pass: 6 of 20 are crisp, synced and free of music.

**5. Personalised by words.** The Lunar New Year loop with *your family's name*: spoken by the goat, written on the scroll, delivered within the hour.
- **Uses:** text input, speed, speech, seeds (the approved scene stays fixed while the name changes).
- **Who:** money, as an Etsy upsell on listings you are already making. Honest size: a one-person personalised-Santa site shows $2,400 of lifetime revenue (TrustMRR). Treat this as margin, not a business.
- **Risk:** wrong tones or wrong characters in a name.
- **Probe (20 runs):** 10 surnames, each as a spoken greeting and on a red scroll. Pass: 7 of 10 spoken names correct. If the written names fail, overlay them in ffmpeg.

**6. Slot assets (the current Etsy bet, widened).** Loops cut to a buyer's spec: festival sets, Spotify Canvas, stream and tabletop-game backdrops.
- **Uses:** watercolour, seeds for matched sets. It uses the *least* of Eigen.
- **Who:** money, small and soon.
- **Risk:** Suno launched its own Visuals on Nov 17, so musicians are being served in-app. Etsy's Oct 22 rules require AI disclosure and ban listings made without human involvement.
- **Probe:** recut 5 existing keepers as 8 s Canvas loops in one listing. Pass: a sale or 50 visits in 14 days.

**7. Decision speed as a service.** Sell "20 directions before lunch" to brands and drama teams. Do not sell finished minutes, whose price has collapsed.
- **Uses:** speed, breadth of style. **Who:** money, through Upwork. **Risk:** a sales cycle.
- **Probe:** 5 proposals, each with a 60 s reel of six directions made in under an hour. Pass: one interview within a week.

**8. A steerable live channel.** A festival-night stream where chat sends wishes and the goat delivers them.
- **Uses:** faster-than-real-time generation, in its purest form. **Who:** 流量, as an event.
- **Risk:** moderation; platform rules on automated streams (unverified); no proven income. "Nothing, Forever" peaked at 18,700 viewers, and the coverage reports no revenue model.
- **Probe:** offline, play 30 queued prompts as 10 gapless minutes. Pass: the buffer never empties.

**9. Branching POV fiction for fandom.** Original characters speak to camera and the viewer chooses. The 乙游 project "万千" is testing the appetite with PixVerse (36Kr, July 2026).
- **Who:** women's fandom, which you know. **Risk:** one human face held across clips without references. I expect it to fail.
- **Probe (8 runs):** one described male lead, one line, 8 seeds. Pass: the same face in 5 of 8. Fail: drop it for Eigen.

**10. Frames and stickers.** The cat's 12 moods as 表情包, wallpapers and red-envelope art.
- **Who:** 流量 and character-building, little money.
- **Probe (12 runs):** 12 emotions on a plain ground. Pass: 8 read clearly at 240 px.

**Left out on purpose:** producing 漫剧 (see the numbers at the top); a kids' channel (57% of TikTok's kids category is already AI slop, per Kapwing's study); selling clips as training data (H3's licence bars distilling other models from its output); reselling access.

## 5. Portfolio

**Before anything new is sold, read Eigen's terms.** H3's weight licence excludes the US, UK, EU and South Korea unless you apply, and asks commercial users to display the model name (The Batch). You are in New York. Label AI on every Chinese post.

- **Days 1 to 7:** probes 1, 4 and 5 in one sitting (64 runs, under an hour), plus 9 and 10 as cheap kills. This is the speech and sound census we never ran.
- **Days 8 to 30:** the Etsy Lunar New Year set as agreed, capped at about a fifth of your time, with the name upsell if probe 5 passes. Six pilot episodes of the series. One fieldbook post a week.
- **Days 31 to 90:** the series three times a week on one Chinese and one English platform, with replies. Fieldbook v1 as a paid pack. One service pitch a week. The live channel as a single New Year's Eve stunt.

**Kill criteria.** Series: no episode at 3× account median after 12. Fieldbook: no save signal after 4 posts. Etsy set: under 10 sales by Jan 25. Service: no interview after 15 proposals.

**Stop:** tuning flythrough endings; muting by default; one style; measuring ourselves against image-to-video creators; testing by anecdote.

**My one bet: direction 1, with direction 2 as its engine.** Platforms on both sides now punish templated volume and reward a persona. 小红书 says so and has acted against more than 1.2 million AI-run accounts. YouTube's July 2026 clarification lists stitched, unrelated AI clips among content that loses monetisation. TikTok gave users a slider to see less AI. A voice, a character and a habit of answering are what a free, fast, speaking model gives a bilingual writer and what money does not give her competitors.

**Where the others will disagree.** The scientist will put the census first. I say it is the means, and knowledge sells better from a known voice. The engineer will want compositing and paid finishing, which rebuilds what every studio already has. Both will defend Etsy as the first money. I agree it is a fair cash test. I disagree that it is what Eigen is for: nothing in it needs a model this fast.

## Sources (opened Nov 23, 2026)

**The model**
- H3 README (11 speech languages, lip-synced dialogue, 32 kHz stereo): https://raw.githubusercontent.com/MiniMax-AI/MiniMax-H3/main/README.md
- fal H3 prompting guide (spoken lines in quotes, legible on-screen text, style range): https://fal.ai/learn/devs/minimax-h3-prompting-guide
- The Batch on H3's licence and price ($0.08/s at 768p): https://www.deeplearning.ai/the-batch/minimaxs-state-of-the-art-video-model-is-only-minimally-open

**China: drama economics and creator income**
- 36Kr, AI漫剧2026 (contract rates, ROI): https://www.36kr.com/p/3698752894774917
- Huxiu, Nov 2, 2026 (221,900 titles, 0.48%, 万播收益, ad share, losses): https://www.huxiu.com/article/4902235.html
- 人人都是产品经理, Oct 10, 2026 (AI pet dramas, brand quotes): https://www.woshipm.com/ai/6475535.html
- 36Kr, Aug 9, 2026 (小红书 and AI creators, 1.2M accounts): https://www.36kr.com/p/3931553397292419
- 36Kr, Aug 12, 2026 (闲鱼 AI side businesses): https://www.36kr.com/p/3935841549450374
- 36Kr, 2025 (AI 拜年 videos earning shop commissions): https://www.36kr.com/p/3149519279184643
- 36Kr, July 24, 2026 (AI 乙游 "万千"): https://www.36kr.com/p/3909070593332354
- QQ News, Apr 23, 2026 (抖音 AI enforcement): https://news.qq.com/rain/a/20260423A032WO00

**Sound, live and personalised formats**
- Fast Company, June 23, 2025 (Veo 3 ASMR): https://www.fastcompany.com/91353440/ai-generated-asmr-is-taking-over-tiktok
- Digg roundup (H3 Max on Twitch, steered by chat): https://digg.com/tech/piwdg4l4
- Digital Applied on fal.live (secondary; model and numbers not stated): https://www.digitalapplied.com/blog/fal-live-ai-tv-channel-viewers-steer
- Streams Charts, July 2024 (AI Twitch channels): https://streamscharts.com/news/twitchs-best-ai-generated-content
- TrustMRR, santaswhisper: https://trustmrr.com/startup/santaswhisper
- Spotify Canvas guidelines: https://support.spotify.com/artists/article/canvas-guidelines/
- Suno Visuals launch, Nov 17, 2026: https://unite.ai/suno-launches-visuals-for-ai-generated-lyric-videos-and-album-art

**Platform rules**
- Etsy, Oct 22, 2026 guidelines (Digital Commerce 360): https://www.digitalcommerce360.com/2026/10/26/etsy-ai-policy/amp/
- YouTube, July 2026 inauthentic-content clarification (Tubefilter): https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/
- TikTok AI slider (Tubefilter, Nov 19, 2025): https://www.tubefilter.com/2025/11/19/tiktok-generative-ai-content-toggle-trust-safety/
- Kapwing's TikTok study, via The Next Web (June 21, 2026): https://thenextweb.com/news/tiktok-ai-slop-59-percent-new-users-kapwing-study?type=AI

**Not verified**
- Eigen's own terms, and who operates it.
- Whether Eigen kept H3's speech quality, languages and text rendering after the speed-up (probes 1, 4 and 5 test this).
- Platform rules on automated livestreams in China.
- Tabletop-game scene makers' income (I could not open the Patreon pages).
- The $0.05/s end of the H3 price range is the board's earlier fal figure; I did not recheck it.
- The 36Kr 漫剧 piece gives a 2026 market size that conflicts with Huxiu's, so I cite neither.
