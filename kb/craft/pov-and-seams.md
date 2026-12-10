---
library_setting: any
---

# POV video and hidden seams

Source: frame-by-frame breakdown of a viral xianxia POV TikTok (47 s, about 13 generated clips, 64.4K likes, 10.5K saves, labeled AI), 2026-11-09. Descriptors are reverse-engineered from the frames, written for Seedream (first frames) + H3 / Seedance (image-to-video). Chinese phrases included because ByteDance models take Chinese well.

## Why the format works

1. **The camera is the main character.** The only recurring "person" is a pale hand and a white sleeve. Faces appear only in the first shot and the twist, so identity drift can't happen.
2. **Every seam hides inside something passing the lens:** sleeve or robe wipes, a dive into fur, cloud whiteouts, a fade. The two real cuts are matched to an action (pushing a door, stepping onto the sword).
3. **One POV action per clip,** sized to about 5 s of image-to-video: look down, push, point, step on, stroke, ride, feed.
4. **The world holds together through repeated motifs,** not a world model: sea of clouds, waterfalls off cliffs, grey stone balustrades, white robes, one cool palette. Only the bedroom is warm.
5. **Structure is a genre wish list** (wake in another world, 御剑, ride a beast, a spirit pet) ending on a twist (medics doing CPR) that mirrors the opening composition, so the loop feels intended.

Visible flaws: dragon horns change count between long riding clips (past the 2 s drift point); bare feet in a palace; one-footed stance on the sword. Pace hides them.

## Seven descriptor layers

**1. World anchor** (one sentence, pasted unchanged into every image prompt):
> Xianxia immortal sect in the sky: a sea of clouds, waterfalls pouring off sheer cliffs, floating palaces with grey tiled roofs, weathered grey stone balustrades, mist. Muted white, grey and pale jade palette, soft overcast daylight, cinematic photoreal, film grain.
> 仙侠宗门、云海、悬崖瀑布、悬浮宫殿、青灰石栏杆、薄雾、白灰淡青色调、柔和阴天光、电影级写实

Pick 3 to 4 location motifs, named colors, light quality and medium once; never vary them.

**2. POV camera language:** first-person POV, point of view shot, seen through the viewer's eyes, 第一人称视角; where the camera is ("at eye level of a person lying in bed, looking up", "looking down at my own feet"); wide-angle 16mm with slight fisheye at the edges (makes it read as a body); subtle handheld sway, natural head movement (video only).

**3. Body anchor** (same wording every time):
> the viewer's own pale slender hand and forearm in a loose white silk hanfu sleeve enter the frame from the bottom right
> 画面下方右侧露出我自己的手和白色丝质宽袖

Fix the hand side, sleeve color and fabric, skin tone; "no rings, no nail polish"; count hands ("exactly one hand visible").

**4. Action** (one verb per clip, plus what the world does back):
- my hand pushes open a heavy dark wooden door; it swings outward revealing a sea of clouds
- my hand rises and points at the sky; a silver jian sword flies toward me and stops beneath my feet
- a small white fox steps closer and takes the food from my fingers

Add timing: slowly, in one continuous motion, over 4 seconds.

**5. Camera motion:** camera glides forward over the clouds; slow push in; camera tilts down to my feet; head turns slowly to the left; steady, no cuts, no shake.

**6. Seams** (ask at the end of clip N and the start of clip N+1; with H3 these become the end and start frames):

| Seam | End of N | Start of N+1 |
|---|---|---|
| Sleeve wipe | my white sleeve sweeps across the lens, filling the frame | my white sleeve moves away from the lens |
| Cloud whiteout | flying into thick cloud until the frame is fully white | emerging from white cloud |
| Fur or fabric dive | camera pushes into the white mane until the frame is filled with fur | pulling back out of fur |
| Matched action | the sword passes beneath the camera | standing on the sword blade, feet visible |

Other seam objects for 古装: curtains, veils, steam, doors, fans, umbrellas.

**7. Invariants** (end every video prompt):
> the dragon keeps two curved horns, same shape throughout; my sleeve stays white; no other people; no text, no watermark; no sudden cuts

Name anything that can drift: horn count, hair, sleeve color, hand count.

## Worked example (riding the sword)

First frame (Seedream):
> First-person POV looking down and forward, standing on a long silver jian sword blade, my bare feet and the hem of a white silk hanfu visible at the bottom of the frame, flying high above a sea of clouds toward waterfalls pouring off cliffs and floating grey-roofed palaces. [world anchor] Wide-angle 16mm, slight distortion at edges, photoreal.

Video (H3 / Seedance):
> First-person POV, smooth forward flight on the sword over the clouds, slow gentle descent toward a round white stone plaza, slight natural sway, robe hem fluttering in the wind. Ending: flying into thick cloud until the frame is fully white. My feet stay on the blade, the sword stays straight, no other people, no text.

## Shot-list fields this adds

`transition_in`, `transition_out` (seam type), `body_anchor`, `world_anchor`, `invariants`.
