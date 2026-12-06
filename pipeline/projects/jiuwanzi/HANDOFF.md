# 九万字 · production handoff (2026-11-12)

Start here in any new chat working on 九万字. Read this, then run `python3 pipeline/bin/lgc.py status jiuwanzi` from ~/lolitagc.

## Where things stand
- **Phase:** continuity (reference images). Intent, source and structure are done.
- **Story (locked):** 女魃, a young goddess in green, ends 蚩尤's storm by fighting 风伯, 雨师 and 蚩尤's masked warriors; the people she saved close their doors and she walks north as the ground cracks dry under her feet (drought, not snow, since 2026-11-13). `structure/story.md` has the 7-part beat map.
- **Song:** 九万字 (黄诗扶). Section = lead-in + first chorus, about 40 s. Published with the official TikTok sound; edit to a temp guide.
- **Style:** Style B 电影化国风幻想写实, shared 山海经 universe with the 九尾狐 video. `~/lolitagc/kb/craft/styles/stylized-cinematic-mythic-realism/style.md`. Every prompt ends with its block (`prompts.yaml` suffix).
- **Budget:** $15 production cap, $0 spent. Style tests ($7.43) are logged as type `test` and sit outside the cap.

## Open items, in order
1. **Guide audio:** Grace screen-records the TikTok 九万字 sound; Claude sets in/out and the beat grid.
2. **Reference images in Style B:** 女魃 (portrait, full body), 风伯, 雨师, 蚩尤 warrior, storm valley, village road north. The photoreal ChatGPT portrait no longer matches the style.
3. **Shot breakdown:** Grace writes it into `shots.yaml` (Claude's suggestion only on request, in `structure/claude-breakdown.md`). Each shot needs scene, camera_setup, blocking, tier, model.
4. **Blocking:** `lgc.py blocking jiuwanzi --maps` until no flags; paste each Layout line into the still prompt and attach the camera-view guide.
5. Stills → approval → motion → `lgc.py joins` → edit.yaml → `lgc.py render`.

## Tools and routing
- Stills: ChatGPT (hero quality, $0 on Plus). Cloudflare FLUX.2 is NOT used on this project (Grace, 2026-11-13: quality too low, and the free daily allowance only covers a few images).
- Motion (fal.ai): **Wan 3** $0.10/s at 720p for wides, storm, camera moves, magic; **Kling v4** $0.157/s for faces and quiet shots. Stay at 720p, upscale at export.
- Code-only shots ($0): `pipeline/bin/tierb_weather.py` (rain, steam, lightning, push-in on a still).

## Key files
`project.yaml` · `source/song-brief.md` · `structure/story.md` · `bibles/characters.md` · `bibles/world.md` · `scenes.yaml` (battlefield marks) · `prompts.yaml` · `shots.yaml` · `takes.csv` · `edit.yaml`

## Working agreements
- Grace writes the shot breakdown; Claude does not unless asked.
- Every take is logged in takes.csv with its cost, kept or not.
- Blocking flags are cleared before any image or video run.
- No em dashes in anything written for Grace.
