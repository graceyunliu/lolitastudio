# YouTube comment study

Pulls top comments (ranked by relevance) for a set of AI dramas through the YouTube Data API, for hook and Studio-rule research.

- Slots live in `study.json`. Run from GitHub: Actions > "YouTube comment study" > Run workflow. Needs the `YOUTUBE_API_KEY` repo secret.
- No commenter names, handles or channel ids are kept.
- This repo is public, so results are never committed. The run uploads `out.json` as a workflow artifact that GitHub deletes after 1 day.
- YouTube API Developer Policies III.E.4: raw comments may be kept 30 days at most, then deleted. Keep only paraphrased takeaways longer.
- Cost: about 100 quota units per search plus about 1 per comment page; a 10-video study is roughly 900 units of the 10,000 daily.
