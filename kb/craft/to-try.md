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
| 21 | Surreal set pieces built into the set: a ring of water spinning round the swordsman, a girl behind cracked glass, silhouettes before a moon-sized yin-yang disc | A wuxia world that looks AI-native, not effects laid on top | 1 clip | wuxia adaptations, fantasy or dream sequences, standalone concept trailers (Grace's scope, Dec 8) | `sources/20261209_review-packet-wuxia-and-guofeng-mood.md` A5 4.6 to 13.2, 26.8 to 31.5 s |
| 22 | Cosmic cultivation images: an eye that becomes a gold vortex, a yin-yang orb turned in the fingers, a bridge of light through a ring gate, a wave drawn out of a circle | A power or breakthrough moment at cosmic scale | 1 clip | 仙侠 power showcases, trailers and titles, standalone posts, breakthrough scenes (Dec 9) | same, B4 5.2 to 8.6, 17.3 to 22.4, 27.5 to 30.7, 53 to 57 s; palette 黑金银 in `../shenmei/palettes.md` |
| 23 | White robe opening like a flower: top-down on her spin, then blooming again as she falls through blue | Costume that moves like a flower | 1 clip | character MVs, mood reels, flashbacks (Dec 8) | same, A4 4.0 to 7.7, 14.8 to 23.0 s |
| 24 | Falling petal to reflection in one 15 s take, in rain: follow the petal down to her, tilt into her reflection where it lands and rings spread, back up, push in on hair and ribbons | A quiet mood piece in one move | 1 clip | guofeng mood loops, standalone posts, quiet beats in a story (Dec 9) | same, B1; deck `tracking`, `tilt` |
| 25 | One-take rescue: her blade close with the rider far off, he leaps from the saddle, flips, lands arms wide in front of her, the army rises behind | A rescue or entrance, and a couple image, in one take | 1 clip | wuxia rescue or entrance beats, romance pairing clips, short hooks (Dec 8) | same, A6 0 to 9.5 s; deck `long_take`, `arc` |
| 26 | A child with a gentle giant animal (a giraffe and a white bear, a giant crane lowering its head) in a locked-off extreme wide | Calm, healing | 1 clip | healing or calm posts, children's stories or fables, standalone posts (Dec 9) | same, B2 14.6 to 19.7, 24.7 to 29.8 s; deck `static` |
| 27 | Scenery set to a guofeng song: lantern pier and boat, a top-down boat among koi, mist over a water town, a blossom path and valley, a tiny figure in pale blue | A dreamlike lyric video | 1 clip (probably not AI, a target look) | guofeng lyric videos, scenery mood posts, standalone posts (Dec 9) | same, B3 0.9 to 25.5 s |
| 28 | Caravan cold open: an aerial descent into a sideways track through camp, one 10 s take, over a date-and-place voiceover | An opening that sets time and place fast | 1 clip | historical or wuxia openings, episode cold opens (Dec 8) | same, A3 0 to 19.8 s; `../story/structure.md`, "Voiceover openings" |
| 29 | The pair twice: crossed blades and locked eyes at night, then the same two sparring for fun in a flower field | A couple shown as fight, then play | 1 clip | character MVs, flashbacks (Dec 8) | same, A4 23.0 to 41.5 s; concept `flirt-fight` |
| 30 | Group formations: 品字形护卫, 环形防御阵, 双龙出水夹击, 一字长蛇阵, each placed so the layout says who protects, commands or is trapped | Group shots that clump; power told by position | 1 carousel (stills) | story entrances, court and power scenes, fights and ambushes (Grace, Dec 10) | `composition.md`, "Group formations that tell power"; `sources/20261210_junjiao-zhanwei-formations.md` |
| 31 | Ancient meets neon: a hooded swordsman leaps from tiled roofs into a neon city in one long chase from behind, a dust ring on every landing | A world crossing in one move | 1 clip | ancient-meets-modern world, standalone showcases, fights in a story (Grace, Dec 10) | `sources/20261210_lansenai-wuxia-cyberpunk-onetake.mp4`; deck `long_take`, `tracking`, `shock_ring` |
| 32 | Power ring: an element or creature coils round the subject (a fire dragon round a vortex, a fire ring tunnel) | The peak of a power, or one duel moment | 2 clips | fights, showcases, sacrifice climaxes (Grace, Dec 10) | deck `power_ring`; R31, R32 |
| 33 | Gold double helix of light, red threads like veins, in a red-gold look | A power or bloodline reveal | 1 clip | showcases, trailers (Grace, Dec 10) | `sources/20261210_donghuaph-trailer-redgold.mp4` 1 to 3 s; palette 赤金 |
| 34 | Named moves: each signature move gets its own element and place (water dragon, parted sea, snowy bamboo, ice fan) and its name in brush calligraphy beside the action | A character's moves read as a set, each one memorable | 1 clip | character showcases, fights in a story, series intros and trailers, 露娜 / 李白 (Grace, Dec 11) | `sources/fight-refs/20261211_beautifulhouse-xuezhong-lichungang-moves.mp4`; deck `calligraphy_text`; `moves-to-try.md` 梦龙旋, 刀断沧海 |
| 35 | SeedAudio 1.5 (即梦): sound design from the finished cut plus one sentence; asks for the five layers (ambience, environment, foley, voice, music) and splits them into separate tracks to keep | A full sound pass without hunting for effects | needs a 即梦 membership; API about 6 to 9 yuan a minute, rerolls extra; spend only with Grace's yes | one finished cut, music videos or fights (Grace, Dec 12) | an ad seen via an AI summary, Dec 12; untested |

## Rules

- **Several untested techniques can go into one film.** Name each one in the take log with what to watch, so the review can tell which worked.
- New tutorials go into the right file first, then get a row here, ranked by cost and how soon a project needs them.
- If something sits at the bottom for a month and nothing needs it, delete the row (the notes stay in its file).

## Done

| Date | Technique | Video | Verdict |
|---|---|---|---|
| | | | |
