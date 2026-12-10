---
library_setting: any
---

# Camera paths without 3D

Source: a Douyin tutorial on Cinemap + TapNow (2026-11-11) and the reply in that chat. In that tutorial the 3D world only produces a **reference video of the camera path**; the real footage comes from a scene image plus that reference. So the question is how to get a path to the model. From easiest to most control:

1. **Describe one move in the prompt.** Image-to-video plus "slow dolly in from medium to close-up, she stays kneeling." Fine for push-ins, pull-outs, tilts, slow pans and short arcs. One move per clip, speed and end framing spelled out.
2. **Start frame + end frame.** Make both in Seedream as edits of the same master, then let H3 (`end_image_url`) or Seedance fill the motion. Best no-3D trick for a reliable crane down, arc or reveal.
3. **Shoot your own reference on your phone.** Walk the path: circle a chair for an arc, rise from crouching for a crane-up, push through a doorway for a Fincher pass. Feed it as the motion or camera reference with your scene image (Kling motion control, Seedance video reference, Runway video-to-video, TapNow). Free. **Untested; first test to run:** a 5 s phone arc on the 关前 or 百官 frame.
4. **Built-in camera presets.** Kling, Seedance / 即梦, Higgsfield have one-click orbit, crane, dolly zoom. Fast but generic.
5. **2.5D on a still.** Depth map on a Seedream frame, then parallax or zoompan (DepthFlow, ffmpeg, 剪映). Push-ins and drifts, free and stable, no generation.
6. **Chain segments for a long take.** 3 or 4 clips, end frame of each = start frame of the next, cut on the move.

**When 3D earns its place:** long continuous takes through a whole space (Cuarón, Scorsese), or the same geography from many angles across episodes. Cinemap's worlds are prebuilt (you choose a building), and its 白模 only gives the path; the look still comes from your scene image. Blender blockouts are the free equivalent (see the free-workflows research in the project).
