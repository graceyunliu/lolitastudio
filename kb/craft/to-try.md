---
library_setting: any
---

# To try

Every camera, edit and look technique saved but not yet tested. Untested is not a reason to leave something out (Grace, Dec 8: "We shouldn't keep them off the table just because they haven't been tested").

**How it is used.** Studio loads this list at source development, story review, shot and storyboard planning, fight planning, prompt direction, Eigen prompts and edit planning (not at the group prompt step: picks are made at planning, the prompt writes the chosen ones; the fight prompt pack is at its size budget) (`pipeline/rules/knowledge-packs.yaml`). At each of those steps the seat proposes, without being asked, any row that fits this film's story, feeling or a beat, says why it fits and what to watch in the first take, and marks it untested. Showrunner and Creative director bring them up at the creative pass; Cinematographer and Seedance engineer when they plan or prompt a shot; Editor when it writes the edit plan. Grace or the Creative director picks. After the take review, log the result in the source file's test log and move the row to **Done**.

Fight moves to try (hand-to-hand, 轻功, elemental and weapon moves) have their own list: `moves-to-try.md`. This list is camera, edit and look techniques.

Order: cheapest and most useful first. Cost is per test.

| # | Technique | Solves | Cost | Try it on | Details in |
|---|---|---|---|---|---|
| 1 | Phone reference for a camera path (walk a 5 s arc, feed it as the motion reference) | Camera moves the model won't do from text | Free + 1 clip | 关前 or 百官 frame, Seedance / Kling | `camera-paths-no-3d.md` #3 |
| 2 | Start + end frame for a move | Reliable crane down, arc or reveal | 2 images + 1 clip | Any establishing shot | `camera-paths-no-3d.md` #2 |
| 3 | Wong Kar-wai step-printing in ffmpeg | Memory or dream beats | Free | An existing clip from 替嫁第一日 | `camera-moves.md` director moves |
| 4 | 2.5D parallax on a still (depth map + zoompan) | Motion on shots that don't need video | Free | Any approved first frame | `camera-paths-no-3d.md` #5 |
| 5 | Realism fixes: overcast light, one subject, air perspective, real-place anchor, no "epic" words | The "AI photoreal" look | 2 images | 九尾狐 bridge shot, old vs new | chat 2026-11-12 (move into `seedream-prompting.md` once tested) |
| 6 | Composition rules (lead room, over-the-shoulder, horizon) | Frames that look like surveillance | 3 images | Next shot list | `composition.md` |
| 7 | 《影》 ink style on one frame | Pressure, scale, near-monochrome | 1 image | Makeathon piece | `styles/zhang-yimou-ink/` |
| 8 | Hitchcock dolly zoom, 2 to 3 s, pose locked | Shock beat | 1 clip | A reveal line | `camera-moves.md` |
| 9 | Tarantino "inside the container" shot | Strong hook, keeps restraints out of frame | 1 clip | Cauldron scene (EXP-003) | `camera-moves.md` |
| 10 | Kubrick low symmetrical corridor | Order and unease, once per video | 1 clip | A palace corridor | `camera-moves.md` |
| 11 | Carousel version of a finished video (6 frames, overlay spec) | Cheap reach test, no video spend | Free | 魏娆 frames in the asset pack | `text-overlay.md` |
| 12 | Cinemap 3D path + TapNow | Long one-take through a space | ~¥1 + 1 clip | Only if 1 and 2 fail on a long take | `camera-paths-no-3d.md` |
| 13 | Drop-in entrance: second character crosses the sky tiny, lands crouched above the first | A meeting that shows the dynamic | 2 clips | 李白 arriving at 露娜, 九重天 meeting | `techniques.yaml` drop_in_entrance |
| 14 | Wonder stretch: 3 to 8 short shots, tiny figure under a huge wonder | Scale of the world inside a story | 1 grouped clip | 山海经 open (九尾狐), 九重天 entering the heavens | `techniques.yaml` wonder_stretch |
| 15 | Mark ignites: forehead mark flares then settles while the face changes, macro | A power waking, on the face | 1 clip | 露娜 or 九重天 awakening | `techniques.yaml` mark_ignites |
| 16 | Hands reveal face: hands cross over the face, pull apart, the face changed | A true form revealed | 1 clip | any power awakening | `techniques.yaml` hands_reveal_face |
| 17 | Pass behind: the other crosses behind the still hero, then eyes open, head turns | First sight in few long shots | 1 grouped clip + 1 solo eye shot | 罗真与杨也 first sight, 九重天 meeting | `techniques.yaml` pass_behind, `structure.md` first sight |
| 18 | See, then react: eye, POV through a frame, eyes light up (2.5 to 3 s) | A look that tells the story | 2 clips | 李白 seeing 露娜 | `techniques.yaml` see_react_eyes |
| 19 | 万剑出土: thousands of swords rise from the ground around the hero, very low angle up the sword forest | A power reveal, tiny vs huge | 1 clip | chibi side series (Grace's scope, Dec 8) | `sources/narrative-refs/20261208_behappy-nuonuo-sword-chibi*` 9.5 to 14 s |
| 20 | 万剑化兽: the flying swords gather and lock into one giant crystal beast | The peak of a power move | 1 clip | chibi side series (Grace's scope, Dec 8) | same, 15.5 to 18 s |

## Rules

- **Several untested techniques can go into one film.** Name each one in the take log with what to watch, so the review can tell which worked.
- New tutorials go into the right file first, then get a row here, ranked by cost and how soon a project needs them.
- If something sits at the bottom for a month and nothing needs it, delete the row (the notes stay in its file).

## Done

| Date | Technique | Video | Verdict |
|---|---|---|---|
| | | | |
