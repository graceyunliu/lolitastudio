# 长风谣 · Camera and blocking plan v1 (Nov 26, 2026)

Merged into Studio on Nov 26 (mirrored to the west side); shots.yaml is now the source of truth.

Copied into Studio from the Claude project doc `claude/changfengyao-camera-blocking-v1.md` by the chair on Nov 26, 17:25, so Room seats can read it. CONFLICT NOTE (chair): this sheet puts cameras on the EAST bank with him and the glow at frame RIGHT. Studio's `scenes.yaml` (built earlier the same day) puts every camera on the WEST side with the glow and him at frame LEFT. The two are mirror images. Per this sheet's own rule, Studio's map wins and this sheet must be corrected (mirror every side) before its camera moves are merged into shots.yaml.

Draft from the showrunner and script supervisor. Adds the camera moves from the 小红书 "AI漫剧运镜" post to the 10 draft beats (S01 to S10), with one axis line and a defined camera for every motion.

Status: written without access to Studio's `changfengyao/scenes.yaml`. Before any still is made, the script supervisor must reconcile this with the existing blocking and re-run `lgc.py blocking changfengyao`. Where Studio's map differs, the map wins and this sheet gets corrected.

## The axis

- **Axis line:** the centre line of the bamboo road. One end is the **Glow end (G)**, where the road runs into the dusk glow and bends left. The other is the **Near end (N)**.
- **Start marks:** he enters from G and walks toward N. She holds the road near N.
- **Camera side: the east bank only** (the right-hand bank as seen in S01). Every side-on camera stands on this bank. No camera goes to the west bank.
- **What that locks on screen** in every side-on shot:
  - G end, the glow, him: **frame right**
  - N end, her: **frame left**
  - Wind blows from G down the road: **right to left** (toward camera in S01 and S10)
  - Key light is the dusk glow from **frame right**
- **On-axis shots** (S01 and S10 only) sit on the road at the N end looking toward G. They are neutral, so her body is biased to the left third and him to the right of her, which keeps the sides the same as the side-on shots.

## Shot by shot

| Shot | Time | Camera spot | Size / height | Move (from the post) | Blocking: who, where, facing | Join |
|---|---|---|---|---|---|---|
| S01 | 0 to 3 s | On axis at N, behind her | Wide, knee height | Slow push in (#14 step 1) | He walks out of the glow at G toward camera. Her back fills the left third of the near frame. | HOLD into S02 |
| S02 | 3 to 6 s | East of axis, over her right shoulder | Medium, shoulder height | Breathing push (#15): push in, settle, ease back | She frame left foreground, facing right. He stops at mark G2, frame right, facing left. Snow blows right to left between them. | CUT |
| S03 | 6 to 8 s | East bank, ahead of her (north-east of her) | Close on hands and hip, low | Static | Her right hand crosses her body to the sabre on her **left** hip and draws it across her front. Blade against bright snow. Scabbard stays on her left hip. | CUT |
| S04 | 8 to 11 s | East bank, side-on to the road | Medium two-shot, low | Weaving lite (#3): short slide along the east bank toward the contact point, never past the axis | Both advance to centre mark C. She frame left facing right, he frame right facing left. First clash, snow shakes off the bamboo. **[CLASH-FX]** | CUT on the spark |
| S05 | 11 to 14 s | East bank at mark C | Close two-shot, eye level, profile | Breathing push-pull (#15) | Blades locked at C. Same sides and facings as S04. Cold breath. | CUT |
| S06 | 14 to 16 s | East bank, up at canopy height | Low-angle start, then follows one killer down | Leaping dive (#2): camera drops with one killer into the road | Killers drop from the bamboo and land at mark KG (G end, frame right) and mark KN (N end, frame left). Two or three killers per end, all masked, never in the camera's half of the frame. | CUT |
| S07 | 16 to 19 s | East bank, side-on | Medium, static | None | **Blocking change:** they break the lock and each turns half round to stand back to back at C. She now faces the N end (frame left), he faces the G end (frame right). Profile view, so neither hides the other; her scabbard (left hip) is on the camera side. | CUT |
| S08 | 19 to 22 s | East bank, high (bamboo-top height) | Wide, high angle | Slow lateral track along the east bank, rising (#14 step 2) | Killers close in from both ends. The glow and the bend are visible frame right, so the ends can't flip. | CUT |
| S09 | 22 to 25 s | Starts east bank profile, ends on axis at N | Medium, low | Quarter orbit (#4), east bank toward N only, never past the axis. Slow motion and freeze added in the edit (#6). Dodge shake (#5) and one afterimage (#11) optional, edit only. | The shared hero move: they spin once together as a pair, jian and sabre sweeping one arc, and **finish in the S07 facings** (she toward N, he toward G). Killers thrown back toward both ends. **[CLASH-FX]** | CHAIN into S10 |
| S10 | 25 to 30 s | On axis at N (where S09's orbit ends) | Wide, knee height | Slow pull back and rise (#14 step 3) | Mirrors S01: she faces camera now, he stands back to back behind her toward the glow. Shaken bamboo drops its snow. Only the wind moves. | END (loops to S01) |

## Blocking changes to review on the map

Each of these moves a mark or a facing, so each gets its own check in the blocking engine (screen side, facing, camera side, out of frame):

1. **S02:** he stops at G2. Check the distance to her matches S01's framing.
2. **S04:** both advance to C. Check that her move and his move both stay on their own side of C.
3. **S06:** killers land at KG and KN. Check that no killer stands on the camera's side of the road.
4. **S07:** both turn half round to back to back. This is the biggest change. Check facings reverse correctly and her sabre hip stays on the left.
5. **S09:** the orbit moves the camera from side-on to on axis. Check it ends exactly at S10's camera spot, and that the pair ends in S07's facings, not swapped.

## Prompt rules for Seedance

- Describe one camera move per clip in plain words. No timings like "0.3 s" or "30% transparency": the model won't follow them. Precise timing, freezes, ramps, flash and shake are done in the edit.
- Every prompt repeats the side lock: "he on the right, facing left; she on the left, facing right; the glowing end of the road on the right."
- Test one S09 quarter-orbit clip first. Seedance orbits are untested for us, and this is the riskiest move.
- Contact between blades is hidden by a cut or a spark, as agreed earlier.

## Still open (unchanged)

Song section (30 s, with the hit around 20 s for S09), her hair (bun or 朝天髻), the killer look, and the two $0.04 turnaround edits.
