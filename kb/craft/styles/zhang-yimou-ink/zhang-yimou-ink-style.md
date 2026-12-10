---
library_setting: period
---

# 张艺谋水墨电影风格 (《影》) · prompt library

Source: 小红书 X-Pem, "AI张艺谋水墨电影风格提示词skill", 中国导演美学 第四十二期 (12 slides, saved Nov 11, 2026). Prompts were written for Midjourney v8.2. Screenshots in `refs/`.

Why 《影》 and not the red of 《红高粱》 or the color chapters of 《英雄》: the near-monochrome ink look is what carries 压迫感 (pressure). One small pale figure against massed, ordered, dark crowds and architecture.

## The formula (shared by all 11)

1. **One small pale figure** (young woman, pale grey-white robe, low loose knot, plain dark wooden hairpin) against something huge and ordered: cliffs, a wall, rows of soldiers or officials, a grid of umbrellas.
2. **Prop motif:** traditional oil-paper umbrella, pale grey waxed canopy, split-bamboo ribs, straight bamboo shaft. It repeats in every frame (open, closed, floating, as a weapon).
3. **Composition:** strict symmetry, one-point perspective, top-down grids, extreme low or high angles. Scale does the emotional work.
4. **Palette:** black, charcoal, slate blue-grey, mist white. Overcast soft light, no sun. **Natural warm skin is the only color.**
5. **Texture:** rain, mist spilling over edges, wet stone, deep blacks, brightest area in distant fog, fine film grain.
6. **Last clause is a mood line,** not a description: "one person standing on the balance of the world", "a face read through someone else's words".
7. **Negatives:** modern umbrella, nylon umbrella, metal umbrella frame, curved handle, sunlight, warm tones, saturated color, modern objects, text, watermark.

Reusable suffix:
```text
Overcast soft light, no sunlight, near-monochrome black, charcoal, slate blue-grey and mist white, natural warm skin the only color, deep blacks, the brightest area in the distant fog, fine film grain.
```

## Using these outside Midjourney

- Drop `--chaos 3 --ar 16:9 --raw --stylize 150 --hd --v 8.2` and the `--no` list. Seedream and H3 have no negative prompt, so write negatives positively ("a bamboo-shaft oil-paper umbrella with split-bamboo ribs"; "overcast, no sunlight").
- These are 16:9. For TikTok 9:16, the vertical ones translate best: 城下 (wall), 百官 (hall), 伞下 (umbrella close-up), 关前 (gate). Re-describe the frame vertically ("the wall fills the frame from bottom to top"); don't just crop.
- Crowds of identical soldiers and officials are hard for video models to keep still. Use these as **stills** with a slow push-in, or animate only rain, mist and one element (umbrella turning, hair moving).
- The "only warm skin" rule fights the 魏娆 palette (lacquer red). Use this style for a separate piece or one deliberate dream / memory beat, not mixed into the red house.

---

## 01 江行 (River journey) · 玄墨 #0D1B1C · 黛青 #33464E · 烟雨蓝灰 #687985
```text
Extreme wide establishing shot of a grey river winding between layered ink-wash mountains in heavy rain mist, ridges fading from near-black in the foreground to pale white in the distance like a Chinese landscape scroll. A narrow wooden boat drifts at lower center, a lone young Chinese woman in a pale grey-white robe stands on it holding a traditional Chinese oil-paper umbrella, its pale grey waxed paper canopy a shallow flat dome on dozens of thin split-bamboo ribs, a straight dark bamboo shaft, tiny against the valley. Faint rain lines cross the frame, low clouds drift through the peaks. Overcast soft light, no sunlight, near-monochrome palette of black, charcoal, slate blue-grey and mist white, deep blacks, the brightest area in the distant fog, faint atmospheric haze, fine film grain, one person carried through an ink painting
```

## 02 关前 (Before the pass) · 黛蓝 #253B45 · 雾白 #DDEBF9 · 远山蓝 #8BA8C0
```text
Symmetrical wide shot of a dark wooden gate pavilion with heavy upturned eaves at the center of a misty mountain pass, racks of long crescent-bladed halberds standing inside it like black teeth, steep dark slopes converging on both sides, pale layered mountains fading behind. A rigid row of soldiers in dark lacquered lamellar armor and conical helmets stands on each side holding tall halberds, a commander in a black robe at the left edge, and at the right edge a young woman in a pale grey-white robe faces them alone, a closed traditional oil-paper umbrella with split-bamboo ribs held low at her side. Flat grey overcast sky, mist drifting between ridges, all wood and armor desaturated to grey and black. Strict symmetry, figures small against the mountains, oppressive stillness before violence, deep blacks, fine film grain
```

## 03 黑纱 (Black gauze) · 烟灰 #6B6C67 · 玄墨 #0A1311 · 纱白 #B8CBD4
```text
Medium shot inside a dim hall hung with layers of translucent black gauze panels covered in wild cursive brush calligraphy, a young Chinese woman walks between them, her face half seen through one panel, the brushstrokes crossing her cheek like shadows. Grey daylight from a distant open door filters through the gauze, layer after layer fading into soft grey depth. Pale grey-white cross-collar robe with faint ink water-marbled patterns on the sleeves, black hair in a low loose knot with a plain dark wooden hairpin, calm lowered gaze. Her natural warm skin is the only color, everything else black and slate grey, deep shadows, shallow depth of field, fine film grain, a face read through someone else's words
```

## 04 伞下 (Under the umbrella) · 墨黑 #080B07 · 宣纸白 #DFE3E1 · 竹褐 #633F2B
```text
Low-angle close-up beneath a traditional Chinese oil-paper umbrella, its underside filling the top of the frame: dozens of thin split-bamboo ribs radiating from a straight bamboo shaft, short bamboo stretchers bound together with fine woven thread in a tight ring near the center, the translucent pale grey waxed paper glowing softly with faint ink-wash mountains painted on it, rain beads dripping from the paper rim. Her face in the lower center tilted up, eyes on the rain beyond the edge, lips closed, a wet strand of black hair across her cheek, low loose knot with a plain dark wooden hairpin, pale grey-white collar. Past the rim the world is a pale grey wash of mist. Natural warm skin the only color, everything else grey and black, shallow depth of field, fine film grain, a small dry world held in one hand
```
Negatives also include: doll face.

## 05 城下 (Below the wall) · 铁青 #1C292A · 雨灰蓝 #576D7B · 天青 #9ABBD5
```text
Extreme low-angle wide shot at the foot of a colossal dark city wall rising out of frame in heavy rain, its weathered stone blocks streaked with water, a massive closed wooden gate studded with iron at the center. Along the battlements high above, an endless row of soldiers in dark armor stands silhouetted against a grey sky, halberd blades bristling like a fence, all looking down. At the bottom center a young woman in a pale grey-white robe stands tiny before the gate under a traditional oil-paper umbrella with a pale grey waxed paper canopy and split-bamboo ribs. The wall fills nine tenths of the frame, crushing scale, black, charcoal and slate grey, soft overcast light, rain mist at the base, fine film grain, a single person against a whole state
```

## 06 雨帘 (Rain curtain) · 雨丝灰 #9EADB9 · 玄墨 #030706 · 烟蓝 #81929E
```text
Medium-wide shot from inside a dark wooden veranda, a young woman sits in profile on the floor right of center, knees drawn up, looking out; in front of her, rain pours from black tiled eaves in a dense curtain of silver threads across the whole frame. Beyond the rain a pale courtyard and faint mountain ridges dissolve into white mist. The veranda pillars and interior fall to near-black, her pale grey-white robe and face lit softly by grey daylight, black hair in a low loose knot with a plain dark wooden hairpin. Black, slate grey and mist white, only her skin warm, deep blacks, gentle haze, fine film grain, waiting that is neither hope nor grief
```

## 07 百官 (A hundred officials) · 玄墨 #020D0C · 雾白 #E2ECF5 · 黛青 #304B4D
```text
Wide one-point perspective down a long dark audience hall, both sides lined with tall translucent black gauze panels covered in wild cursive brush calligraphy, and before them rows upon rows of court officials in grey and black robes with tall black hats kneel behind low dark tables, every head turned toward the center. In the middle of the aisle a young woman in a pale grey-white robe kneels alone, head bowed, a closed traditional oil-paper umbrella with split-bamboo ribs laid on the floor beside her. At the far end a bright open doorway frames pale misty mountains, cold light running along the polished floor toward her. Strict symmetry, the rows converging on her like walls, black, charcoal and slate grey, natural skin the only warmth, deep shadows, fine film grain, judged by a hundred silent eyes
```

## 08 太极台 (Yin-yang platform) · 崖青 #172C2F · 雾白 #C9DAE2 · 青灰 #6A858E
```text
High-angle extreme wide shot down into a deep narrow ravine, a huge yin-yang disc painted in black ink and pale stone across a vast woven bamboo platform suspended between two sheer wet rock cliffs. Along both cliff tops, long unbroken rows of soldiers in dark armor stand shoulder to shoulder looking down, halberds raised, like lines of ink. On the platform a young woman stands tiny on the white eye inside the black half, a traditional pale grey oil-paper umbrella open above her, a circle inside a circle. Rain darkens the bamboo weave in streaks, mist spills over the cliff edges. Crushing scale and overhead pressure, black, charcoal and slate blue-grey, soft even overcast light, deep blacks, fine film grain, one person standing on the balance of the world
```

## 09 伞阵 (Umbrella formation) · 黛青 #223538 · 漆黑 #010504 · 雨石蓝 #6B8B97
```text
Straight top-down view of a vast wet stone square in heavy rain, filled edge to edge by hundreds of soldiers in perfect grid formation, each holding an identical dark brown-black traditional oil-paper umbrella, the round canopies with radiating bamboo ribs forming an endless repeating pattern like fish scales. At the exact center one gap in the grid, where a single pale grey oil-paper umbrella stands alone, a young woman beneath it. Rain streaks the stone between the canopies, the edges of the square sink into mist. Overwhelming repetition and order, black, charcoal and slate grey with one pale circle, soft overcast light, fine film grain, the only one who does not belong
```

## 10 伞刃 (Umbrella blade) · 墨黑 #08120D · 月白 #C5DBE1 · 石板蓝 #556F78
```text
Medium shot of frozen motion on wet stone flagstones in rain, a young woman spins an open traditional oil-paper umbrella with one arm extended, rain flung off its waxed paper rim in a perfect circle of glittering droplets, the split-bamboo ribs tipped with thin steel blades catching cold light; her pale grey-white robe and black hair swing out with the turn, face calm and focused. A man's dark blurred silhouette lunges at the frame edge. Grey courtyard walls behind, soft overcast light. Black, slate grey and mist white, motion blur only at the sleeve and droplets, umbrella ribs sharp, fine film grain, softness that cuts
```

## 11 伞去 (The umbrella remains) · 烟雨灰 #7D8F98 · 玄墨 #091411 · 远雾蓝 #9DB0BC
```text
Wide shot of a grey river between layered ink-wash mountains in rain mist, an open traditional Chinese oil-paper umbrella with a pale grey waxed paper canopy and split-bamboo ribs floating alone on the water at center, slowly turning, no one in sight, rain rings spreading around it. Ridges fade from black in the foreground to white in the distance, low clouds drifting. Overcast soft light, near-monochrome black, charcoal, slate blue-grey and mist white, deep blacks, the brightest area in the distant fog, fine film grain, the person gone and the shadow left on the water
```
Negatives also include: people, boat.

---

## Story shape hidden in the set

The numbering is a sequence, not just a gallery: 江行 (arrival) → 关前 (confrontation) → 黑纱 / 伞下 (interior) → 城下 / 雨帘 / 百官 (pressure, waiting, judgment) → 太极台 / 伞阵 (the trial) → 伞刃 (she fights) → 伞去 (only the umbrella left). It's an 11-shot storyboard for a wordless short. Worth considering as the makeathon piece's visual language if the "little-known historical woman" story fits it.
