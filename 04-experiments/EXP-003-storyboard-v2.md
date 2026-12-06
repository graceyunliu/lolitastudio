# EXP-003 · 出分镜 (storyboard) · v2 · the hall at 闲庄, daytime

Script: `EXP-003-bestie-wake-up-cauldron-script.md` (v3 section). Masters: `~/Claude/Projects/Digital Arts/assets/weirao/exp003/masters/MASTERS.md` (all fal URLs there). Replaces storyboard v1 (night courtyard).

## Room setup

- **Set:** the 花厅 (flower hall) at 闲庄, 寿安君's country estate. Bright daytime. Master: `SET_hall.jpg`.
- **Camera home:** at the tall carved front doors, looking into the hall toward the dais.
- **Cauldron:** huge black iron cauldron on a brick stove, dead center of the polished wooden floor. Fire faces the camera. Wooden water basin with a ladle on its right.
- **Back:** raised dais with a carved armchair and tea table; open lattice doors to the garden, white curtains, green daylight. Red lacquer pillars, painted flower screens at the sides.
- **Wei Rao:** kneels left of the cauldron, roped. **霍玦:** stands behind her left shoulder gripping the rope.
- **丽昭仪:** stands right of the cauldron, in front of the dais steps. **Jun Dai:** just in front of her, between her and Wei Rao.
- **寿安君:** stands back left near the dais, both hands on her cane. Silent the whole scene.
- **Front doors:** behind the camera in the home angle. 陆濯 enters through them (shot 11 is the reverse angle).
- **Light:** bright natural daylight from the garden doors and front doors. The stove fire is a small warm accent only. No blue tint.

**Paste into every image prompt (replaces LAYOUT):** Keep the flower hall from the hall reference exactly: huge black iron cauldron on a brick stove in the middle of the polished wooden floor, fire glowing under it, wooden water basin with a ladle to its right, raised dais with a carved armchair at the back, open lattice doors and white curtains with green garden light behind, red lacquer pillars, painted flower screens. Bright natural daylight.

## Sound plan

- **Bed, whole video:** rolling boil + fire crackle + soft breeze through the curtains + faint birdsong from the garden. About −20 dB under lines, −14 dB with no one talking. Ducks under every line; cut to silence on the door crash (0:38); fades out under the last whisper.
- **Court lines (TTS, Chinese):** roomy, light wooden-hall echo. 丽昭仪 cold and measured; Jun Dai projected; 霍玦 impatient; 陆濯 low and hard.
- **English whispers (TTS, two young American female voices):** dry, close, no reverb. The contrast is the joke.
- **Music:** none until the doors. Optional single low guqin note under shot 13. Silence under the end card. Mix to −14 LUFS, true peak −1 dB.
- Tags: **H3** goes in the video prompt's `Sound:` line. **library** added in the edit. **TTS** generated voices.

Mouths stay closed in every video (hard_rules). Lines play as voice over reaction shots and inserts.


**Start and end frames (lesson from episode 1):** every shot with real movement gets two frames, passed to H3 turbo as `image_url` (start) and `end_image_url` (end), so the motion lands where we want and the next shot can pick up from the same pose. Generate the frame listed under Image prompt first; make the second frame as a Seedream edit of it, so face, costume and room stay identical. Static shots (2, 3, 6, 8) keep one frame. Chains: 5 to 7, 7 to 9, 11 to 12, 12 to 13.

Total: 16 shots, 53 s, 13 video runs.

---

## Shot 1 · You wake up (0:00–0:03) · VIDEO · POV

**What we see:** First person, kneeling. You look down at your own roped wrists in pale sleeves. A young man's hand in a sky-blue sleeve grips the rope. Past your hands, the cauldron boils in the middle of a bright, elegant hall.

**In the room:** Camera low by the cauldron's left, facing the dais. 霍玦 stands behind your left shoulder, only his hand in frame.

- On screen: "POV: where am I? must be a dream, my face looks like Wei Rao"

**Image refs (in order = Figure 1, 2, …):** M1 hands, Wei Rao, 霍玦, Hall

**Image prompt:**
> First-person point of view, kneeling on the polished wooden floor, looking down at her own two slender hands (from Figure 1) in her lap, wrists bound with coarse brown rope, sleeves of the plain off-white and pale blue-grey robe from Figure 2. From the upper left, a young man's hand in the sky-blue embroidered sleeve from Figure 3 grips the rope at her wrists. Beyond her hands, about two meters ahead, the huge black iron cauldron from Figure 4 boils on its brick stove, steam rolling up, the bright flower hall from Figure 4 behind it. Keep the flower hall from the hall reference exactly: huge black iron cauldron on a brick stove in the middle of the polished wooden floor, fire glowing under it, wooden water basin with a ladle to its right, raised dais with a carved armchair at the back, open lattice doors and white curtains with green garden light behind, red lacquer pillars, painted flower screens. Bright natural daylight. Shallow depth of field, cinematic Chinese costume drama still, vertical 9:16. No face, no text.

**Start and end frames:** Start: the same frame, but soft and out of focus as if just waking. End: the sharp frame (the image prompt above). Make the start by blurring the end frame in the edit, not by a second generation.

**Video prompt (+ hard_rules):**
> Static first-person view, slight breathing sway. The image starts softly blurred and comes into focus. Her bound hands tremble slightly; the young man's hand tightens on the rope. Steam rolls up from the cauldron. Sound: water at a rolling boil, fire crackling, faint birdsong from the garden.

**Sound:** [H3] Sound: water at a rolling boil, fire crackling, faint birdsong from the garden; [library] 0:00 muffled ringing, like waking up; [TTS] your quick shallow breath

## Shot 1b · Your face in the basin (0:03–0:04) · STILL · Insert

**What we see:** One second: Wei Rao's frightened face on the trembling water of the basin.

**In the room:** The wooden basin on the cauldron's right.


**Image refs (in order = Figure 1, 2, …):** Wei Rao, Hall

**Image prompt:**
> Close-up looking down into the wide wooden water basin from Figure 2: on the trembling water surface, the reflection of the young woman from Figure 1, same face, loose hair, pale robe, eyes wide with fear. Daylight glints on the ripples. Her face is clearly recognizable through the slight ripple distortion. No text.

**Video prompt (+ hard_rules):**
> Still. 2% zoom in.

**Sound:** [library] one water drip into the basin

## Shot 2 · The whole room (0:04–0:06) · VIDEO · Wide

**What we see:** The establishing wide shot. Wei Rao kneels roped beside the cauldron, 霍玦 gripping her wrists. 丽昭仪 stands to the right of the cauldron, Jun Dai in red just in front of her. 寿安君 stands back left by the dais, both hands on her cane.

**In the room:** Camera at the front doors, looking toward the dais. Everyone in their marks (see the room map).


**Image refs (in order = Figure 1, 2, …):** Hall, Wei Rao, 霍玦, 丽昭仪, Jun Dai, 寿安君

**Image prompt:**
> Wide cinematic shot of the bright flower hall from Figure 1, seen from the front doors toward the dais. In the middle, the huge steaming cauldron. Left of the cauldron, the young woman from Figure 2 kneels on the floor in her pale robe, wrists roped; the young man in sky blue from Figure 3 stands behind her gripping the rope. Right of the cauldron stands the consort in rose-pink and gold from Figure 4, cold and proud; just in front of her, the young lady in vivid red from Figure 5. At the back left near the dais, the elderly matriarch from Figure 6 stands with both hands on her cane, watching. Every face and costume exactly as in its reference. Keep the flower hall from the hall reference exactly: huge black iron cauldron on a brick stove in the middle of the polished wooden floor, fire glowing under it, wooden water basin with a ladle to its right, raised dais with a carved armchair at the back, open lattice doors and white curtains with green garden light behind, red lacquer pillars, painted flower screens. Bright natural daylight. Cinematic Chinese costume drama still, vertical 9:16. No text.

**Video prompt (+ hard_rules):**
> Static wide shot. Everyone holds still; steam drifts up from the cauldron, the matriarch's prayer beads sway slightly, curtains move in a soft breeze. No one speaks. Sound: rolling boil, fire, soft breeze, birdsong outside.

**Sound:** [H3] Sound: rolling boil, fire, soft breeze through curtains, birdsong outside

## Shot 3 · 丽昭仪 passes sentence (0:06–0:09) · VIDEO · Medium

**What we see:** 丽昭仪 in rose-pink and gold, looking down at Wei Rao. 寿安君 soft in the background.

**In the room:** Camera low at Wei Rao's eye line, looking up and right at 丽昭仪. Dais behind her.

- 丽昭仪: 假的就是假的。 / "She's a fake."

**Image refs (in order = Figure 1, 2, …):** 丽昭仪, 寿安君, Hall

**Image prompt:**
> Medium shot from a low kneeling eye line looking up at the consort from Figure 1, same face, rose-pink and gold gown, gold phoenix crown: she looks down at the camera with cold certainty, mouth closed. Behind her, soft and out of focus, the elderly matriarch from Figure 2 standing by the dais. Steam drifts across the foreground. Keep the flower hall from the hall reference exactly: huge black iron cauldron on a brick stove in the middle of the polished wooden floor, fire glowing under it, wooden water basin with a ladle to its right, raised dais with a carved armchair at the back, open lattice doors and white curtains with green garden light behind, red lacquer pillars, painted flower screens. Bright natural daylight. Vertical 9:16. No text.

**Video prompt (+ hard_rules):**
> Static low camera. She stands still, looking down at the camera; her eyes narrow slightly and her chin lifts. Steam drifts. Mouth closed. Sound: rolling boil, silk rustle.

**Sound:** [H3] Sound: rolling boil, a silk rustle; [TTS] 丽昭仪 line, cold, measured, slight hall echo

## Shot 4 · Jun Dai: wait (0:09–0:12) · VIDEO · Medium

**What we see:** Jun Dai in vivid red steps forward and raises a hand toward her mother.

**In the room:** Camera at Wei Rao's left. Jun Dai steps between 丽昭仪 and the cauldron.

- JUN DAI: 阿母，且慢。 / "Mother, wait."

**Image refs (in order = Figure 1, 2, …):** Jun Dai, 丽昭仪, Hall

**Image prompt:**
> Medium shot: the young lady in vivid crimson red from Figure 1, same face and gilded hair ornaments, steps forward between the camera and the consort from Figure 2, her right hand raised toward the consort as if saying wait, her face in three-quarter profile, composed and commanding, mouth closed. The cauldron's steam on the left edge. Keep the flower hall from the hall reference exactly: huge black iron cauldron on a brick stove in the middle of the polished wooden floor, fire glowing under it, wooden water basin with a ladle to its right, raised dais with a carved armchair at the back, open lattice doors and white curtains with green garden light behind, red lacquer pillars, painted flower screens. Bright natural daylight. Vertical 9:16. No text.

**Start and end frames:** Start: Jun Dai standing a step further back beside the consort, hands lowered at her sides, same framing. End: the image above (she has stepped forward, hand raised).

**Second frame (Seedream edit of the first):**
> Edit the end frame: move the red lady one step back toward the consort, both hands lowered at her sides, everything else identical.

**Video prompt (+ hard_rules):**
> She takes one step forward and raises her hand toward the consort, then holds. Her red sleeve sways, gold tassels swing. Static camera. Mouth closed. Sound: silk sleeve swish, gold ornaments tinkling. Use the start frame as image_url and the end frame as end_image_url.

**Sound:** [H3] Sound: a silk sleeve swishing, gold ornaments tinkling, rolling boil; [TTS] Jun Dai line, projected, commanding

## Shot 5 · The reveal (0:12–0:16) · VIDEO · POV close

**What we see:** Jun Dai turns and crouches to you, face close. Your face, in red and gold. She leans in as if inspecting you.

**In the room:** POV from Wei Rao. Steam between you.

- JESSIE (whisper): "It's me, Jessie. You fell asleep on my couch during episode 14."

**Image refs (in order = Figure 1, 2, …):** Jun Dai, Hall

**Image prompt:**
> First-person point of view from a kneeling position: the young lady in vivid red from Figure 1, same face and gilded ornaments, has turned and crouched down close to the camera, her face near, eyes searching and recognizing, a flicker of conspiracy, mouth closed. Steam softly between them, the bright hall blurred behind. Vertical 9:16. No text.

**Start and end frames:** Start: Jun Dai still standing, half turned toward the camera, looking down, a meter away. End: the image above (crouched close, face near). End frame = start of shot 7's pose (crouched close).

**Second frame (Seedream edit of the first):**
> Edit the end frame: the red lady is still standing about a meter away, half turned toward the camera, looking down at it, same costume and hall, same light.

**Video prompt (+ hard_rules):**
> Static camera. She leans a little closer to the camera, eyes softening for a moment, one slow blink. Mouth closed. Sound: gold tassels tinkling, distant boiling. Use the start frame as image_url and the end frame as end_image_url.

**Sound:** [H3] Sound: gold tassels tinkling softly, distant boiling; [TTS] Jessie whisper, dry and close; [library] boil ducks to −26 dB

## Shot 6 · Your reaction (0:16–0:19) · VIDEO · Close

**What we see:** Wei Rao's face, close: disbelief turning to panic.

**In the room:** Over Jun Dai's shoulder (red sleeve edge in frame).

- YOU (whisper): "Jessie? WHY ARE YOU TRYING TO BOIL ME"

**Image refs (in order = Figure 1, 2, …):** Wei Rao, Jun Dai

**Image prompt:**
> Close-up of the young woman from Figure 1, same face, loose hair, pale robe, kneeling, eyes wide with disbelief turning to panic, lips pressed together. A blurred vivid red sleeve with gold embroidery from Figure 2 at the edge of the frame. Bright soft daylight. Vertical 9:16. No text.

**Video prompt (+ hard_rules):**
> Static camera. Her eyes widen, flick to the cauldron and back. Lips stay pressed together. Sound: quick breath, distant boil.

**Sound:** [H3] Sound: a quick sharp breath, distant boiling; [TTS] your whisper, panicked

## Shot 7 · Pretending to check the rope (0:19–0:24) · VIDEO · Two-shot

**What we see:** Close two-shot: Jun Dai's hand on your rope, both identical faces inches apart.

**In the room:** Side angle, cauldron soft behind them.

- JESSIE (whisper): "I'm not. Jun Dai is. I've been here two minutes."
- 丽昭仪 (off): 你们在说什么？ / "What are you saying?"

**Image refs (in order = Figure 1, 2, …):** Jun Dai, Wei Rao

**Image prompt:**
> Close two-shot in profile: the young lady in vivid red from Figure 1 bends close to the kneeling young woman in pale clothes from Figure 2; their faces are identical, inches apart, one cold and composed, one frightened. The red lady's hand grips the coarse rope on the pale woman's wrists as if testing the knot. Steam behind them. Vertical 9:16. No text.

**Start and end frames:** Start: the image above. End: same two-shot, the red lady's hand has tugged the rope and both faces have turned slightly toward the right, toward the consort's voice. End frame leads into shot 9's start.

**Second frame (Seedream edit of the first):**
> Edit the start frame: both women have turned their heads slightly toward the right of frame as if hearing a voice, the red lady's hand still on the rope.

**Video prompt (+ hard_rules):**
> Static camera. The red lady tugs the rope once as if testing it. Both hold still, eyes locked. Mouths closed. Sound: rope creak, distant boil. Use the start frame as image_url and the end frame as end_image_url.

**Sound:** [H3] Sound: rope creaking, distant boiling; [TTS] Jessie whisper; [TTS] 丽昭仪 off screen, suspicious, farther away

## Shot 8 · 霍玦 pushes (0:24–0:27) · VIDEO · Medium

**What we see:** 霍玦, impatient, still gripping the rope.

**In the room:** Camera low beside Wei Rao, looking up at him.

- 霍玦: 表妹，还拦她做什么？ / "Rao, why are you stopping it?"

**Image refs (in order = Figure 1, 2, …):** 霍玦, Hall

**Image prompt:**
> Medium shot from a low angle: the young man in sky blue from Figure 1, same face, silver crown, stands gripping a coarse rope in his fist, glaring toward the right of frame, impatient and tense, mouth closed. The steaming cauldron soft behind him. Keep the flower hall from the hall reference exactly: huge black iron cauldron on a brick stove in the middle of the polished wooden floor, fire glowing under it, wooden water basin with a ladle to its right, raised dais with a carved armchair at the back, open lattice doors and white curtains with green garden light behind, red lacquer pillars, painted flower screens. Bright natural daylight. Vertical 9:16. No text.

**Video prompt (+ hard_rules):**
> Static camera. He tightens his grip on the rope and jerks his chin toward the cauldron, impatient. Mouth closed. Sound: rope tightening, boil.

**Sound:** [H3] Sound: rope tightening, rolling boil; [TTS] 霍玦 line, impatient

## Shot 9 · Jun Dai goes full villain (0:27–0:32) · VIDEO · Medium wide

**What we see:** Jun Dai straightens and turns on her mother and cousin, cold and imperious.

**In the room:** Camera from the cauldron's left, Jun Dai center, 丽昭仪 right.

- JUN DAI: 煮了太便宜她了。把她押去我院子，我亲自审。 / "Boiling is too quick for her. Bring her to my courtyard. I'll question her myself."

**Image refs (in order = Figure 1, 2, …):** Jun Dai, 丽昭仪, Hall

**Image prompt:**
> Medium wide shot: the young lady in vivid red from Figure 1 stands tall in the middle of the hall, turned toward the consort from Figure 2, chin raised, cold and imperious, one hand lifted in a dismissive gesture. The steaming cauldron at the left. Keep the flower hall from the hall reference exactly: huge black iron cauldron on a brick stove in the middle of the polished wooden floor, fire glowing under it, wooden water basin with a ladle to its right, raised dais with a carved armchair at the back, open lattice doors and white curtains with green garden light behind, red lacquer pillars, painted flower screens. Bright natural daylight. Vertical 9:16. No text.

**Start and end frames:** Start: Jun Dai still bent toward Wei Rao (matches the end of shot 7). End: the image above (standing tall, turned toward her mother). Start matches the end of shot 7.

**Second frame (Seedream edit of the first):**
> Edit the end frame: the red lady is bent down toward the kneeling woman at the lower left, not yet turned to the consort, same hall and light.

**Video prompt (+ hard_rules):**
> Static camera. She straightens, turns her head toward the consort, chin lifting, and flicks her sleeve in a dismissive gesture. Mouth closed. Sound: silk rustle, ornaments, boil. Use the start frame as image_url and the end frame as end_image_url.

**Sound:** [H3] Sound: silk rustling, gold ornaments, rolling boil; [TTS] Jun Dai line, the loudest court line

## Shot 10 · 丽昭仪 hesitates (0:32–0:35) · VIDEO · Close

**What we see:** 丽昭仪 holds her daughter's gaze. One long beat. She almost nods.

**In the room:** Close on 丽昭仪, 寿安君 soft behind.


**Image refs (in order = Figure 1, 2, …):** 丽昭仪, 寿安君

**Image prompt:**
> Close-up of the consort from Figure 1, same face and crown, hesitating, cold eyes uncertain for the first time, mouth closed. The matriarch from Figure 2 soft and blurred behind her. Bright daylight. Vertical 9:16. No text.

**Start and end frames:** Start: the image above. End: same close-up, her chin dipped in a small nod, eyes lowered.

**Second frame (Seedream edit of the first):**
> Edit the start frame: her chin dips slightly in a small nod, eyes lowering, everything else identical.

**Video prompt (+ hard_rules):**
> Static camera. She holds her gaze for a long beat, then her chin dips slightly as if about to nod. Mouth closed. Sound: near silence, only the fire. Use the start frame as image_url and the end frame as end_image_url.

**Sound:** [H3] Sound: near silence, a low fire crackle

## Shot 10b · Your whisper (0:35–0:38) · STILL · Close

**What we see:** Wei Rao glances up at Jun Dai.

**In the room:** Reuse shot 6 framing.

- YOU (whisper): "did you just save me by being evil?"

**Image prompt:**
> Reuse the shot 6 frame (or its last video frame).

**Video prompt (+ hard_rules):**
> Still, 2% push.

**Sound:** [TTS] your whisper

## Shot 11 · The doors (0:38–0:41) · VIDEO · Wide, reverse

**What we see:** Crash. The front doors bang open. 陆濯 in armor and crimson cloak stands in the doorway, backlit.

**In the room:** Reverse angle: camera by the dais looking toward the front doors.


**Image refs (in order = Figure 1, 2, …):** 陆濯, Hall

**Image prompt:**
> Reverse wide angle inside the bright flower hall from Figure 2, looking toward the tall carved front doors, which have just been flung open: the young general from Figure 1, same face, hair all bound up on the crown with a silver crown, dark steel armor and crimson cloak, stands in the doorway, backlit by bright daylight, stern and urgent. Steam from the cauldron in the foreground. Vertical 9:16. No text.

**Start and end frames:** Start: the front doors closed, light leaking through the gap, steam in the foreground, no one in frame. End: the image above (doors flung open, 陆濯 in the doorway). End: 陆濯 two steps in, matches shot 12's start (him striding up).

**Second frame (Seedream edit of the first):**
> Edit the end frame: the tall carved front doors are closed, a bright line of daylight through the gap between them, no person, same steam and angle.

**Video prompt (+ hard_rules):**
> The doors swing fully open and he strides in two steps, cloak swinging. Camera static. Mouth closed. Sound: doors slamming against walls, armor clanking, boots on wood. Use the start frame as image_url and the end frame as end_image_url.

**Sound:** [H3] Sound: heavy doors slamming open, armor clanking, boots striding on wood; [library] boil cut to silence on the crash

## Shot 12 · 陆濯 takes her (0:41–0:46) · VIDEO · Medium

**What we see:** He throws his crimson cloak around Wei Rao and lifts her into his arms.

**In the room:** By the cauldron; 霍玦 stepping back.

- 陆濯: 她是拜过我陆家宗祠的妻子。 / "She is my wife. She bowed before my family's ancestors."

**Image refs (in order = Figure 1, 2, …):** 陆濯, Wei Rao, Hall

**Image prompt:**
> Medium shot by the steaming cauldron: the young general from Figure 1 in armor has wrapped his crimson cloak around the young woman in pale clothes from Figure 2 and lifts her in his arms, her roped hands against his chest, her face turned toward him. His face stern, jaw set, mouth closed. Spilled water glints on the floor. Keep the flower hall from the hall reference exactly: huge black iron cauldron on a brick stove in the middle of the polished wooden floor, fire glowing under it, wooden water basin with a ladle to its right, raised dais with a carved armchair at the back, open lattice doors and white curtains with green garden light behind, red lacquer pillars, painted flower screens. Bright natural daylight. Vertical 9:16. No text.

**Start and end frames:** Start: 陆濯 striding up to Wei Rao, cloak in his hand, she still kneeling roped, 霍玦 stepping back. End: the image above (she is wrapped and lifted). End frame (carried) leads into shot 13's POV.

**Second frame (Seedream edit of the first):**
> Edit the end frame: the young general stands over the kneeling young woman, reaching down with the crimson cloak in his hands, about to wrap it around her; the young man in sky blue stepping back in surprise, same hall and light.

**Video prompt (+ hard_rules):**
> He settles her in his arms and turns toward the doors, cloak swinging. Static camera. Mouths closed. Sound: cloak whoosh, armor, water dripping. Use the start frame as image_url and the end frame as end_image_url.

**Sound:** [H3] Sound: a cloak whooshing, armor shifting, water dripping; [TTS] 陆濯 line, low and hard

## Shot 13 · Over his shoulder (0:46–0:50) · VIDEO · POV

**What we see:** Carried out. Over his armored shoulder you see Jun Dai standing among the stunned family, the smallest smile.

**In the room:** POV from Wei Rao in his arms, moving toward the doors.

- JESSIE (whisper): "I've seen this episode three times. Keep up."

**Image refs (in order = Figure 1, 2, …):** Jun Dai, 丽昭仪, 寿安君, 霍玦, Hall

**Image prompt:**
> First-person point of view being carried, looking back over a steel-armored shoulder with a crimson cloak edge in the foreground: in the hall behind, the young lady in vivid red from Figure 1 stands with the smallest knowing smile; the consort from Figure 2, the matriarch from Figure 3 and the young man in sky blue from Figure 4 stand stunned around the steaming cauldron. Keep the flower hall from the hall reference exactly: huge black iron cauldron on a brick stove in the middle of the polished wooden floor, fire glowing under it, wooden water basin with a ladle to its right, raised dais with a carved armchair at the back, open lattice doors and white curtains with green garden light behind, red lacquer pillars, painted flower screens. Bright natural daylight. Vertical 9:16. No text.

**Start and end frames:** Start: the image above, close. End: the same view from about three meters farther back toward the doors, the family smaller around the cauldron, Jun Dai still smiling.

**Second frame (Seedream edit of the first):**
> Edit the start frame: the view is now about three meters farther back, closer to the front doors, so the people and the cauldron look smaller, the armored shoulder and cloak edge still in the foreground.

**Video prompt (+ hard_rules):**
> The camera moves slowly backward as if being carried away; the red lady keeps her eyes on the camera with a tiny smile. Mouths closed. Sound: armored footsteps, fading boil. Use the start frame as image_url and the end frame as end_image_url.

**Sound:** [H3] Sound: armored footsteps walking away, the boiling fading; [TTS] Jessie whisper, smiling; [library] optional single low guqin note

## Shot 14 · End card (0:50–0:53) · STILL · Insert

**What we see:** The empty spot by the cauldron: spilled water, a cut rope on the floor.

**In the room:** Cauldron base.

- On screen: "villainess or FL, which one are you?"

**Image refs (in order = Figure 1, 2, …):** Hall

**Image prompt:**
> Close insert on the polished wooden floor beside the cauldron's brick stove from Figure 1: a cut coarse brown rope lying in a puddle of spilled water, steam thinning above. Daylight. Vertical 9:16. No people, no text.

**Video prompt (+ hard_rules):**
> Still. Silence under the end card.

**Sound:** [library] last bubble of the pot, then silence
