# Round 3: top-down. Stop optimising the flythrough. What is Eigen for?

Grace (Nov 23, 04:34): "I think we are still too limited in our thinking. Let's have our advisory board take a higher level look at what we're doing. Think top down, don't get stuck on specific items we've been working on, but work through systematically how we can get to new ways of using Eigen and stretching what we can do with it beyond where we've gotten."

You are one of three AI advisors (roles below). Rounds 1 and 2 are on disk: read `/home/claude/adv/README-advisors.md` (the facts about Eigen and Grace's goal), `advisory-board-eigen.md` (the board's summary so far), the six memos (`memo-*.md`, `round2-*.md`) and `e1/E1-results.md`. Skim `kb/` and `trend/` only as needed. Then **step back**.

## The trap we are in
Everything so far explores one small corner: wordless 古风 watercolour clips with animals, and one-take flythroughs, judged against what image-to-video creators post. Rounds 1 and 2 improved that corner (the H3 three-field format). Round 3 is not about that corner. Do not spend your memo on flythrough endings, tiling or camera words.

## The asset, stated plainly (think from these properties, not from our past work)
- A text-to-video-plus-audio generator, very probably a distilled MiniMax H3. Up to 15 s, 768p, 16:9 / 9:16 / 1:1, 24 fps.
- **Near-zero marginal cost** for Grace. **Fast:** a 15 s clip in about 36 to 51 s; **20 jobs in parallel**. Throughput is several minutes of video per minute of wall time, i.e. faster than real time.
- **Deterministic seeds.** Same prompt and seed gives nearly the same clip.
- **It generates sound:** ambience, music, and voices (it has spoken lines and narration; we have been muting all of it).
- **It can cut:** multi-shot clips with timed cuts inside one generation (`[Shot 2] At 00:05.000 …`), which may keep a character consistent across shots. Untested by us.
- It follows a structured caption format with a camera vocabulary. Every frame is also a free 768×1344 image (362 per clip).
- No image, video or audio input. API access (scriptable). Grace also has: Python and ffmpeg on a Mac, her Studio pipeline app, Claude agents that can write prompts, judge contact sheets and run batches unattended, paid image-to-video models on Atlas for finishing, an Etsy shop, and accounts on TikTok, Reels, Shorts, 小红书, 抖音, Bilibili, Upwork. She is bilingual (English and Mandarin), based in New York, a product manager by trade, and knows Chinese fandom and 古风 culture well.
- Unknowns to respect: Eigen's licence terms for commercial use; whether it stays free; silent model changes.

## What we want from Round 3
A systematic, top-down map of **new ways to use Eigen**, not a longer list of prompt tweaks. Work in this order:
1. **First principles.** Which of the properties above are rare and valuable, alone or combined? What does each one make possible that paid, slow, image-conditioned tools make hard? What have we been ignoring or actively suppressing (sound, voices, cuts, speed, volume, frames as images, non-古风 genres, non-watercolour styles, people, text, humour)?
2. **The full possibility space,** organised by a framework you choose and defend (for example: output types × where control comes from × who the audience or buyer is). Mark what we've explored (a small corner) and what is untouched. Be exhaustive in categories, then selective in depth.
3. **System designs.** Treat Eigen as one component in a machine, not as the product. Where else can control come from when there is no image input: post-production (compositing layers, masks, reverse, speed, stitching, grids, frame extraction, panoramas), selection (generate many, score, keep few), structure (multi-shot, series, formats), audience input, other models before or after it, or code? What becomes possible when generation is faster than real time and free?
4. **A ranked shortlist of 8 to 12 genuinely different directions** (different in kind, not variations), each with: what it is in two sentences; which properties it exploits; who wants it (流量 or money, and how); the main risk or unknown; and **one probe**: the cheapest experiment (mostly free Eigen runs the main chat can execute in under an hour) that would tell us whether the direction is real, with a clear pass/fail.
5. **A portfolio view:** how you'd sequence these over 30 / 90 days, what to stop doing, and the one direction you would bet on if forced to choose. Say where you expect the other advisors to disagree with you.

Ground claims in sources where they matter (papers, model docs, platform policies, real creator or business examples with links). Mark anything unverified. Don't invent quotes, people or numbers. Write for Grace: plain language, no em dashes, under about 2,200 words. Bold is welcome; depth over breadth in the shortlist.

## Your lens
- **Seedance engineer** → `round3-seedance-engineer.md`. Lens: **the machine.** What H3-class models can do end to end per their documentation and what production teams build around such models: audio and speech, multi-shot, styles and genres beyond ours, text rendering, people, product shots; and pipeline architectures with Eigen as a component (layered compositing with keying, frame harvesting, panorama and long-scroll assembly, loops, upscaling and interpolation, chaining into paid models only where they add value, real-time or always-on generation). Start with a capability census: what should we test once, broadly, to know the true shape of the model?
- **Text-to-video research scientist** → `round3-t2v-scientist.md`. Lens: **the method.** How to explore a model's capability space systematically instead of by anecdote: a designed census (dimensions, sampling, automatic scoring), generation as search, an autonomous research loop (agents propose, generate, score, learn, repeat overnight), what the literature says on text-only control, world consistency without references, long-form assembly and evaluation. And what new *kinds* of output a fast free sampler enables (datasets, variations at scale, interactive or branching media, personalisation).
- **清华 professor** → `round3-tsinghua-professor.md`. Lens: **the strategy.** Map properties to business and attention models in China and the US: which markets reward speed, volume, personalisation, sound, series, tools or services; what analogous businesses exist (cite real examples); where a bilingual one-person studio is defensible; platform and legal constraints; and a portfolio with kill criteria. Challenge the board's own Etsy-loops consensus if a better use of the asset exists.

Reply with a short summary of your main points when your memo is written.
