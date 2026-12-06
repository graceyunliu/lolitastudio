# EXP-003 · 出分镜 (storyboard) · v1

Script: `EXP-003-bestie-wake-up-cauldron-script.md` (v2, locked 2026-11-06).
Asset pack: `~/Claude/Projects/Digital Arts/assets/weirao/`.

## Reference images (upload these with every edit that needs them)

- **F = face.** `frames/cut03_i069_1105T1834_f3f900.jpg` (the bronze-mirror shot). This is Wei Rao's face AND Jun Dai's face.
- **H = hands.** `masters/M1_hands.jpg` (her slender, work-worn hands).
- **M = the mother.** New master, made first (see "The mother" below). Saved to the asset pack as `masters/M4_mother.jpg`.
- **R = the new courtyard.** Doesn't exist yet. Shot 1 creates it; every later shot uses shot 1 as R.

Note: `frames/cut04_…` in the pack is a lantern corridor, not the mirror push-in. The pack's cut/frame mapping is off for some shots, so check by eye before reusing a frame.

## Look (same for every shot)

- Night. A stone side courtyard of the mansion. A large black iron cauldron on a brick stove, fire underneath, steam rising.
- **Light from the left:** the fire is the only warm source, on the left side of frame. Cool blue night elsewhere.
- Muted reds and ink blacks, fine film grain, shallow depth of field. Same film look as episode 1.

## The two women (same face F, different styling)

- **Wei Rao (you):** hair loose and messy, plain pale undyed hemp robe, wrists bound with coarse rope. Never shown except as hands and one reflection.
- **Jun Dai (bestie):** deep indigo-black silk robe with silver embroidery, formal high updo, several heavy silver-and-pearl hairpins, one long silver pin at the back. Composed, cold posture.

Rule for telling them apart: pale and loose = Wei Rao. Dark and pinned = Jun Dai. Never mix.

## The mother (new master M4, text-to-image)

- 丽昭仪, Wei Rao's mother, an imperial consort. Mid-40s. Severe, controlled, grief turned to suspicion.
- Deep plum-brown brocade with dull gold, a dark fur-trimmed outer robe for the night chill, a tall formal updo with a single heavy gold crown pin. Different palette from both daughters' looks and from episode 1's green-robed elder.
- Family resemblance: confirmed (she is Wei Rao's mother, and Wei Rao and Jun Dai look identical). Use the face reference as a second image: same eye shape and face structure, aged about 20 years.
- Likeness check: Grace plus one friend, 5 seconds; if anyone names the actress who plays the mother in the show, redo.

**Master prompt (Seedream edit with the face reference cut03 as Figure 1, 3 candidates):**
> Use the young woman's face from Figure 1 only as family resemblance: same eye shape and bone structure, aged about twenty years. Original character portrait, three-quarter view, vertical 9:16. A Chinese imperial consort in her mid-forties, an imperial consort of high rank (昭仪), standing in a stone courtyard at night. Elegant but severe face with fine lines at the eyes and mouth, high cheekbones, thin firm lips, cold searching eyes, faint shadows of grief and sleeplessness. Tall formal palace updo with an ornate gold phoenix crown, gold hairpins and pearl tassels befitting a high-ranking imperial consort. Deep plum-brown silk brocade robe with dull gold embroidery, a dark fur-trimmed outer robe over her shoulders. Warm firelight from the left lights half her face, the other half in cool blue night shadow. Cinematic Chinese costume drama still, muted reds and ink blacks, shallow depth of field, fine film grain, natural skin texture. No text, no other person, not resembling any real actress.

---


## Room setup (the set never changes; every shot is a view of this one courtyard)

Night, late autumn, cold. A stone service courtyard at the back of 丽昭仪's palace quarters. Seen from where Wei Rao kneels, facing the cauldron:

- **Wei Rao (camera):** kneeling on damp grey flagstones, front-center, about 3 m from the cauldron. Eye line low.
- **Cauldron:** large black iron cauldron on a waist-high brick stove, **center-left**. Fire mouth opens to the left, so the fire is always the left-side light. A long iron ladle leans on the rim.
- **Woodpile:** split firewood stacked against the stove's left side. Two loose logs on the ground.
- **Doorway (the mother's door):** tall rectangular opening in the **right** half of the back wall, dark wooden double doors pushed open, a corridor beyond lit by one warm paper lantern. The mother appears here.
- **Archway (the exit):** a darker round moon-gate at the **back left**, behind the cauldron, unlit. Jun Dai walks out through it in shot 9.
- **Water basin:** wide shallow wooden basin of dark water on the ground, **just right of Wei Rao's knees**. Shot 1b looks into it.
- **Jun Dai's mark:** standing between camera and cauldron, about 1.5 m in front of Wei Rao, slightly left of center.
- **Servants:** two, standing back right in shadow beside the doorway. Only their hands ever appear (shot 8).
- **Back wall:** grey brick, a dark tiled roof eave across the top, one bare plum branch reaching in from the top left.
- **Light:** fire (warm orange, left) + lantern in the corridor (warm, small, right, behind the mother) + cool blue night fill everywhere else. No moon in frame.
- **Air:** steam from the cauldron drifts right across the frame; faint breath-fog is fine but not required.

Fixed props that must not change between shots: cauldron, ladle, stove, woodpile, basin, rope (coarse brown, two loops at the wrists), doorway with lantern, moon-gate.

Add this sentence to every Seedream edit after shot 1: "Keep the courtyard layout from Figure X exactly: cauldron and fire center-left, open doorway with a lantern on the right of the back wall, dark moon-gate at back left, wooden water basin on the ground at the right."

## Sound plan (built in the shot list, not added in the edit afterwards)

**Rule from episode 1:** the cut is only done when the sound is done. Every shot below lists its sound cues. Where the cue says **H3**, write it into the video prompt's `Sound:` line so the model generates it; where it says **library** or **TTS**, it goes in the edit at the time listed.

**Continuous bed (whole video):** rolling boil + fire crackle + faint cold wind through the courtyard.
- Source: H3 native audio on each clip, glued with a looped 4 s bed (library: "large pot boiling" + "wood fire crackle" + "light wind") so cuts don't jump.
- Level: about -20 dB under dialogue, -14 dB when no one speaks. Boil gets **louder** for the first 7 s (threat), **ducks** under every line, **dies down** at 0:33 when you're untied, and is **almost gone** under the last line.
- If any H3 clip adds music or random voices, mute that clip's audio and use the bed.

**Voices:**
- Court lines (Chinese): roomy, a little reverb of a stone courtyard. Mother: low, measured. Jun Dai public voice: cold, projected.
- English whispers: dry, close, no reverb, almost ASMR. Generated with TTS in a whisper style (two distinct young American female voices, one for you, one for Jessie). Dry, close, no reverb. The difference between the two sounds is the joke.

**Music:** none until 0:33. Optional single low guqin or bowed note under 0:36 to 0:43. Silence under the end card.

**Mix:** loudnorm -14 LUFS, true peak -1 dB, same as episode 1.

---

## Shot 1 · You wake up (0:00–0:03) · VIDEO

**What we see:** Looking down at your own bound hands in your lap. Past them, the cauldron, steam rolling, fire on the left.

**Image (Seedream edit, refs: H):**
> Keep the same young woman's slender, slightly work-worn hands and skin tone from Figure 1. New scene at night: first-person point of view, kneeling on cold stone flagstones, looking down at her own two hands in her lap, wrists tied together with coarse brown rope, sleeves of a plain pale undyed hemp robe. Beyond her hands, a few steps away, a large black iron cauldron sits on a brick stove; orange fire burns beneath it on the left side of the frame and thick white steam rolls up from the boiling water. A dark stone service courtyard inside an imperial palace, cool blue night around the warm firelight. Shallow depth of field, fine film grain, muted reds and ink blacks, cinematic film still, vertical 9:16. No face, no other person, no text.

**Video (H3, ends with hard_rules):**
> Static first-person view, slight breathing sway only. The image starts softly blurred and slowly comes into focus. Her bound hands tremble very slightly against the rope. Steam rolls up from the cauldron, the fire flickers on the left. Sound: water at a rolling boil, fire crackling. + hard_rules


**Sound:** 0:00 muffled ringing as if waking (library), boil and fire swell up under it as the image sharpens (H3: "Sound: water at a rolling boil, fire crackling, cold wind"). Your breath, quick and shallow (TTS).

## Shot 1b · Your face in the water (0:02, one second) · STILL

**What we see:** A quick glimpse of Wei Rao's face reflected on the dark surface of a water basin beside you. Tells the viewer who "you" are.

**Image (Seedream edit, refs: F, R=shot 1):**
> Use the young woman's face from Figure 1 exactly, and the courtyard, firelight and film look from Figure 2. Close-up, looking down into a wide shallow wooden basin of dark water on the stone floor: on the trembling surface, the reflection of the young woman from Figure 1, same face, but now her black hair hangs loose and messy, a plain pale robe, eyes wide with confusion. Firelight from the left glints on the ripples. The reflection is slightly distorted by ripples but her face is clearly recognizable. No text, no other person.

Edit: 2% zoom in. On screen: the opening text.


**Sound:** a single water drip into the basin as the face appears (library). Bed continues.

## Shot 2 · The mother (0:03–0:07) · VIDEO

**What we see:** Looking up from your knees: the mother stands in the doorway, then steps forward into the firelight. Her face is now seen: cold, certain.

**Image (Seedream edit, refs: M, R=shot 1):**
> Use the noblewoman from Figure 1 exactly (same face, plum-brown brocade, fur-trimmed outer robe, gold crown pin), and the courtyard, firelight and film look from Figure 2. First-person point of view from a kneeling position, looking up at her: she stands just inside a tall open doorway in the courtyard wall, lantern light behind her rimming her outline, warm firelight from the left lighting half her face. She looks down at the camera with cold certainty, mouth closed. Steam drifts across the foreground. No text, no other person.

**Video:**
> Static low camera. She stands still in the doorway, looking down at the camera; her eyes narrow slightly and her chin lifts. Firelight flickers across her face from the left, steam drifts. Mouth closed. + hard_rules

Line: 假的就是假的。 / "She's a fake."


**Sound:** her slow footsteps on stone stop at the threshold (H3: "Sound: two slow footsteps on stone, then stillness, a large pot boiling nearby"). Fabric rustle of the fur robe. Line lands in the boil duck.

## Shot 3 · Jun Dai stops it (0:07–0:13) · VIDEO

**What we see:** Jun Dai seen from behind, standing between you and the cauldron, sleeve raised.

**Image (Seedream edit, refs: R):**
> Same courtyard, cauldron, fire on the left and film look as Figure 1. First-person point of view from a kneeling position: a young noblewoman stands a few steps in front of the camera, seen from behind, between the camera and the steaming cauldron. Deep indigo-black silk robe with silver embroidery, a formal high updo with several heavy silver and pearl hairpins and one long silver pin at the back. Her right arm is raised, sleeve falling, palm out toward the doorway as if saying "wait". Firelight rims her silhouette from the left; steam rises past her. Her face is not visible. No text.

**Video:**
> Static camera. She holds her raised hand still, then slowly lowers it. Her sleeve sways, steam drifts past her, the fire flickers on the left. Sound: boiling water, fire. + hard_rules

Line: 阿母，且慢。 / "Mother, wait."

**This shot is Jun Dai's styling master. Approve it before shot 4.**


**Sound:** silk sleeve swish as her arm rises (H3: "Sound: a silk sleeve swishing, boiling water, fire"). Hairpin ornaments tinkle faintly. Line "等等" is projected, slight courtyard echo.

## Shot 4 · The reveal (0:13–0:17) · VIDEO

**What we see:** Jun Dai turns and leans down toward you through the steam. She has your face.

**Image (Seedream edit, refs: F, shot 3):**
> Use the young woman's face from Figure 1 exactly, with the hair, hairpins and indigo-black silver-embroidered robe of the woman in Figure 2. Same courtyard, cauldron and fire on the left. First-person point of view from a kneeling position: she has turned and leans down toward the camera, her face close, half lit by the fire on the left, half in cool shadow, steam drifting across. Her expression: cold and composed on the surface, but her eyes searching, as if recognizing someone. Mouth closed. No text.

**Video:**
> Static camera, slight breathing sway. She holds still, close to camera, then her eyes soften for a moment and she blinks once slowly. Steam drifts across her face. Mouth stays closed. + hard_rules

Voice (recorded, added in edit): "It's me, Jessie. You fell asleep on my couch during episode 14."


**Sound:** boil ducks to -26 dB. Her footsteps, two, close (H3: "Sound: two soft footsteps close by, a hairpin ornament tinkling, distant boiling"). Whisper is dry and close (TTS).

## Shot 5 · Her hairpin (0:17–0:20) · STILL

**Image (Seedream edit, refs: shot 3):**
> Extreme close-up insert, same lighting and film look as Figure 1: the long silver hairpin and pearl ornaments in the formal updo of the woman in Figure 1, inches from the camera, firelight glinting on the silver from the left, steam softly blurred behind. No face, no text.

Edit: hold, tiny push. Voice: "Jessie? WHY ARE YOU TRYING TO BOIL ME"


**Sound:** small metallic tick of pearl on silver (library). Your whisper (TTS).

## Shot 6 · Her hand on the rope (0:20–0:24) · STILL or short video

**Image (Seedream edit, refs: shot 1, shot 3):**
> Same bound hands, coarse rope, pale hemp sleeves and lighting as Figure 1. Close-up from first-person view: a second woman's elegant pale hand in an indigo-black silk sleeve with silver embroidery (from Figure 2) enters from the top of the frame and grips the rope on the bound wrists, as if testing the knot. No face, no text.

Voice: "I'm not. Jun Dai is. I've been here two minutes."
Then mother (over the shot, off screen): 你们在说什么？


**Sound:** rope creak as she tugs it (library: "rope tension creak"). Whisper (TTS). Mother's line comes from further away, slight echo.

## Shot 7 · She turns on her mother (0:27–0:33) · VIDEO (reuse shot 3 frame)

No new image. Reuse the shot 3 first frame.

**Video:**
> Static camera. The young noblewoman, seen from behind, slowly straightens her back and turns her head toward the doorway on the right, shoulders squared, cold and commanding. Her sleeve settles. Steam drifts, fire flickers. + hard_rules

Line: 煮了太便宜她了。把她押去我殿里，我亲自审。

Then cut back to the mother (shot 2 frame) and **hold one beat** before she nods. One short video from the shot 2 frame: she holds Jun Dai's gaze, then gives one slow, small nod.


**Sound:** silk rustle as she straightens (H3). Her line is the loudest court line in the video. 7b: total stillness for one beat, only the fire; the nod is silent.

## Shot 8 · Untied (0:33–0:36) · VIDEO

**Image (Seedream edit, refs: shot 1):**
> Same bound hands, rope, pale sleeves and lighting as Figure 1. Close-up from first-person view: two servants' rough hands in plain grey sleeves untie the coarse rope from her wrists; the rope is already half loosened. Their faces are out of frame. No text.

**Video:**
> Static camera. The servants' hands pull the last loop of rope free and the rope falls away. Her freed hands stay still. Sound: rope rasping, fire dying down. + hard_rules


**Sound:** rope rasping through, then the rope drops on stone (H3: "Sound: rope rasping, a rope falling on stone, the fire burning lower"). Bed starts to fade here. You exhale (TTS).

## Shot 9 · The exit (0:36–0:43) · VIDEO

**Image (Seedream edit, refs: shot 3, F):**
> Same young noblewoman in the indigo-black robe and silver hairpins from Figure 1, same courtyard. First-person point of view from a kneeling position: she walks away toward the dark archway, seen from behind, and glances back over her left shoulder; only the line of her cheek and the corner of her eye are visible, the faintest hint of a smile. Firelight on the left, steam thinning. No text.

**Video:**
> She takes two slow steps away, glances back over her shoulder, then faces forward again and keeps walking. Static camera. + hard_rules

Voices: "did you just save me by being evil?" / "I've seen this episode three times. Keep up."


**Sound:** her footsteps walking away on stone, slower and fainter (H3: "Sound: unhurried footsteps on stone walking away, a low fire"). Both whispers dry and close (TTS). Optional single low guqin note.

## Shot 10 · Empty cauldron (0:43–0:45) · REUSE

Reuse a clean frame of shot 1 with the hands cropped out (or the last frame of the shot 1 video). Silence. End text: "villainess or FL, which one are you?"

---


**Sound:** last bubble of the pot, then silence under the end card.

## Run order and gates

0. Mother master M4 (3 candidates). **Gate: approve her face** + likeness check.
1. Shot 1 image (3 candidates). **Gate: approve the courtyard.** Everything else depends on it.
2. Shot 3 image (3 candidates). **Gate: approve Jun Dai's styling.**
3. Shot 4 image (3 candidates). **Gate: likeness check** (you + a friend, 5 seconds each; if anyone says 田曦薇, redo). **And:** does she read as the same woman as the mirror shot?
4. Remaining images: 1b, 2, 5, 6, 8, 9.
5. Video, one seed each, keep first 4 s: shots 1, 2, 3, 4, 7, 7b (mother's nod), 8, 9. (8 videos.)
6. TTS: English whispers (two voices) + four Chinese court lines (mother, Jun Dai). Audition 2 voices each, cheap.
7. Edit with the episode 1 assembly script; LAB-match to shot 1.

Count: about 30 image candidates (Seedream, cents each) + 8 video runs. Inside the $15 cap.
