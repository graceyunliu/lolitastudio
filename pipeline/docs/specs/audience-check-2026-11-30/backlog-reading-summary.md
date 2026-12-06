# Backlog: the reading always says what was in the comments (Audience check, Dec 1 2026)

Status: approved by Grace (Dec 1, 00:25) for the backlog. For ChatGPT or the engineer who picks it up. Read ux-pass3.md first; this adds to it.

## Why
The first real reading (V08, 武当 idea, job da47ec24630b255686823158, $0.25) showed only "No recurring request · low confidence". Grace: "even if it doesn't answer the questions I asked, shouldn't it at least tell me a summary of what was scraped?"

What the 198 commenters actually said (checked by hand from `audience/readings/da47ec24630b255686823158/comments.csv`):
- The post is a Taoist-themed coffee shop (robes, burning paper over the cup, a bell, a bagua and yin-yang look); one commenter places it in Dalian. No comment mentions Wudang, Tai Chi or Zhang Sanfeng.
- Languages: Vietnamese 114, Chinese 47, English 29, Thai 4, Indonesian or Malay 4.
- Tone: almost all jokes about the concept ("法事咖啡", "道士咖啡廳 not maid café", "Trà đạo đúng nghĩa" 1,887 likes, a game stat card "+50% Ghost Penetration").
- The only repeated ask: "where is this / address" from about 11 people across languages, none in the 20 most liked, so the evidence rule dropped it.
- Grace's question (international and English-speaking familiarity with Wudang, Taoism, Tai Chi, Zhang Sanfeng; travel interest) is not touched by these comments.

## How it works today (the cause)
- `bin/audience_jobs.py` `research()`: the Research strategist's instructions ask only for themes of concrete requests (name, ask, comment rows, quotes) and one test. Nothing asks for a summary, for the post's subject, for the audience, or for an answer to the question.
- `bin/audience.py` `evidence_themes()`: drops any theme with fewer than 3 commenters or with no comment in the top 20 by likes. Correct as an evidence rule, but nothing else survives.
- `build_reading()` then writes verdict, confidence, reason, themes, test to `reading.yaml`; `bin/ui.html` (~line 1762 and 1897) shows only those.

## What to build
Keep the evidence rule and the themes exactly as they are. Add three things to every reading, including "No recurring request".

1. **What the comments are about** (always shown, at the top of step 4, before themes)
   - The post's subject in one line, as the comments reveal it (here: "a Taoist-themed coffee shop, not Wudang").
   - Who is commenting: language counts computed in code from the saved rows (not by the model), plus one line from the strategist on who they seem to be.
   - The overall tone in one line (for example "mostly jokes about the concept").
   - The 5 most-liked comments, with likes, each with an English gloss when not in English. Code picks them; the strategist only translates.
   - "Below the bar": asks made by 2 or more people that did not pass the evidence rule, each with its count and why it did not pass ("11 people, none among the most liked"). Clearly labelled as not evidence.
2. **Your question, answered or not**
   - The strategist splits Grace's question into its parts (at most 5) and gives each one: "Answered" with the comment rows behind it, "Partly", or "These comments don't touch this". No answer without cited rows.
3. **Post fit, before and after**
   - Before spending (on the cost step): from the oEmbed title, author and caption already fetched in `resolve_post()`, the strategist (or a cheap check) says whether the post's subject matches the idea and the question, and warns in one line if not: "This post looks like a Taoist-themed café, not Wudang. Its comments may not answer your question." Grace can still spend.
   - Too-broad questions: if the question asks about a whole population or market ("how familiar are English-speaking audiences with..."), say before spending that one post's comments can only give a hint, and suggest a closer post (for example an English-language Wudang or Tai Chi travel post) or another method (search trends).
   - After the reading: if most comments are in a language other than the one the question is about, say so in the confidence line ("Mostly Vietnamese and Chinese commenters; your question is about English speakers").

## Instructions for the strategist (change in `research()`)
Add to the instructions, keeping the current JSON contract and adding fields to the same `audience_reading` proposal args:
- `subject`: one line, what the post is about as the comments show it.
- `audience`: one line, who seems to be commenting (never names or handles).
- `tone`: one line.
- `glosses`: {row number: English gloss} for the top-liked rows Studio sends (code sends their row numbers).
- `near_misses`: [{"ask": "...", "comments": [rows]}] for asks by 2 or more people; code recounts and labels them.
- `question_parts`: [{"part": "...", "status": "answered|partly|not_touched", "comments": [rows], "answer": "one line, only if answered or partly"}]. Code rejects answered or partly parts with no valid rows.
All of it is data from comments: no outside knowledge, no guesses about the whole population.

## Code (Studio computes, never the model)
- Language counts per row (script detection as in the manual check; a simple per-character script test is enough; label unknown as "other").
- Top 5 by likes; near-miss recount from cited rows; drop near misses under 2 commenters.
- Save all of it in `reading.yaml` under `summary:`; old readings without it show "Summary not available for this reading" and a free "Summarise these comments" button that reruns only the strategist on the saved `comments.csv` (no Apify call, no charge).

## Screen (step 4, in this order)
1. Verdict and the trust meter (as now), with the fit and language line added to the reason.
2. **What the comments are about**: subject, who, tone; the 5 most-liked with glosses; below the bar (greyed).
3. **Your question**: one line per part with its status.
4. Themes (unchanged) or "No request was repeated enough to count."
5. The test, if any; then the decisions (Start, Change the angle, Set aside, Read another post). "Read another post" may carry a suggestion of what kind of post to look for.

## Tests (no real Apify or Claude calls; fixtures only)
- The V08 comments fixture has 198 rows. The regression records the current estimates of Vietnamese 119, Chinese 47, English 21, Thai 4, and Indonesian or Malay 7. The earlier hand count above is approximate. The review found three additional Indonesian or Malay comments with phrases such as “Inilah jalan”, “pemurni jiwa”, and “arwah lgsg kmbl”. The first two comments by likes have 1887 and 521.
- A fake strategist reply with no themes still yields a summary block, question parts and near misses; the screen never shows only a verdict.
- An "answered" part without valid rows is rejected.
- "Summarise these comments" on an old reading makes no Apify call and costs nothing.
- Post-fit warning shows on the cost step when the fake oEmbed title does not match the idea.

## Saved V08 reading (Dec 1, 17:51)
Studio shows a manual summary from the original 198 saved comments. The review found 16 comments asking for the café’s address or location, all outside the top 20 by likes. The original $0.25 pull covers the entire reading.

## Rules
Row at the top of docs/HISTORY.md and CHANGELOG.md with the reason; backups to `_to_delete/`; plain words on screen (no ids, paths, JSON, model names); no usernames anywhere.
