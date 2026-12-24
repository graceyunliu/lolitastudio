# Nordic Fantasy Image Bank — Claude Handoff

## Mission

Continue building a coherent Nordic-fantasy image and video-reference bank around the same two lead characters. The work should look like unretouched live-action film photography, not polished CGI or generic AI xianxia art. Character identity and location geography are hard continuity constraints.

Project folder:

`/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/`

Detailed camera-motion chart:

`/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/power-camera-motion-chart.md`

Current audit ledger:

`/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/POWER_PHOTO_AUDIT.md`

## Critical current-state warning

As of 2026-12-11, **none of the 20 power photos is approved for canonical use**. Existing `-approved.png` and `-final.png` suffixes are stale candidate names and must not be interpreted as QA status. The previous audit missed blatant anatomy failures, including a missing hand in slot 04 and ambiguous duplicated/floating hand staging in slot 03. Read the audit ledger before using any power still.

## Canonical character references

These two files are the identity source of truth. Always include the relevant turnaround when generating or animating a shot.

- Prince: `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/character-reference-prince-turnaround.png`
- Fairy: `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/character-reference-fairy-turnaround.png`

### Prince identity and wardrobe

- Tall, slender young man with a specific realistic face from the turnaround.
- Long silver hair, half undone, with the same crown/hair ornament.
- Steel-blue heavy wool outer coat/robes with worn embroidery and a thin fur collar.
- Matte, weathered materials. Never glossy fantasy armor.

### Fairy identity and wardrobe

- Young dark-haired woman with the exact face from the turnaround.
- Softer oval face, original eye shape and spacing, natural straight brows, original cheek width, nose, jaw and lips.
- Faint freckles and realistic skin texture.
- Long dark hair with the same floral ornaments.
- Ivory worn silk robes with embroidery and a red silk thread on her wrist.
- Do not make her severe, angular, older, villainous, doll-like or airbrushed.

### Known identity and anatomy issues

The original talisman image drifted badly on her face. Do not use this as the face reference:

`/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-18-talismans.png`

The later `-approved` version also remains rejected. Use neither talisman image as a face reference; use the canonical fairy turnaround only.

Slot 03 is rejected because her two hands read as emerging from the same patch of his clothes, with an obscured lower arm path.

Slot 04 is rejected because his injured forearm ends without a visible wrist, palm or fingers.

## Visual language

- Unretouched live-action film photograph.
- Matte, subdued contrast, fine visible film grain.
- Faces must look like real people: pores, uneven skin tone, faint freckles, chapped lips, tired expressions, imperfect symmetry.
- Weather affects the people: wet flyaway hair stuck to cheeks, melting snow, rain on skin, cold breath, dirty hems and scraped hands.
- Use real lens language: 35–85 mm depending on the shot, shallow depth of field for intimacy, restrained handheld texture for panic.
- Fabrics are heavy, worn and physically plausible.
- Landscapes use dull ice, real snow, mineral stains, weathered wood, black rock, practical fire and natural steam.
- Aurora, if present, is faint and pale—not neon.
- Avoid game-character faces, concept-art polish, porcelain skin, glossy ice, perfect symmetry and hyper-clean fabrics.

## Magic design rule: energy clings

This is the central design principle.

Power must cling to or deform something physically present: clothes, blade, skin, water, snow, roots, paper, chains, rock or ground. Do not put a generic colored aura around the character.

Examples:

- Frost begins at a gripping hand, travels along real steel and sleeve embroidery, then erupts only where the blade contacts ice.
- Water is heavy, foamy and affected by gravity; it stays attached to a wet sleeve before becoming a whip.
- Wind is visible through sleet, sea spray, loose threads and fabric pressure—not a transparent glowing arc.
- Healing follows fingertips and wet fabric fibers; it melts frost and triggers real moss or flowers at the contact area.
- Fire uses real fuel, smoke, steam, sparks and scorched fabric. Blue-white core, orange only at edges.
- Time arrest suspends physical debris in a tight directional cone; no clock symbols or rings.

Avoid floating runes, decorative light streaks, energy domes, generic spheres and clean neon effects unless a shot explicitly requires them.

## Body mechanics: 起 / 出 / 收

Every fight or spell action must have three readable stages:

1. **起 / LOAD:** weight loads into the floor, hips and shoulders coil, weapon or hands gather near the body.
2. **出 / STRIKE:** weight transfers, hips and torso drive the action, effect follows the actual line of force.
3. **收 / STOP:** the strike stops decisively while hair, cloth, snow, water or debris continues moving.

The camera should generally accelerate during 出 and lock, settle or decelerate during 收. Constant-speed action makes impacts float.

## Canonical landscape masters

Use the appropriate master as a geography reference whenever the camera moves. These are not only mood boards; they define the environment around the action.

| Landscape | Master file | Fixed geography |
|---|---|---|
| Volcanic coast | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-15-volcanic-coast.png` | Black beach, stranded longboat left, basalt arch right, sea cliffs and wave direction |
| Glacial crevasse | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-16-glacial-crevasse.png` | Narrow passage, vertical ice walls, daylight opening, dirty snow ledges and mineral streaks |
| Tundra plateau | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-17-tundra-plateau.png` | Standing-stone spacing, amber grass, snow patches, ridge and horizon |
| Geothermal ravine | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-18-geothermal-ravine.png` | Hot-pool shoreline, mineral channels, steam sources, dark rocks and birches |
| Lighthouse skerry | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-19-lighthouse-skerry.png` | Lighthouse and beacon, ascending wet stairs, railings, roofline and ocean side |
| Birch forest | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-20-birch-forest.png` | Birch-trunk spacing, snowy path, snow depth, foreground hero trees and background sightline |

### Geography continuity rules

- Preserve landmark order and screen side through pans, trucks, arcs and orbits.
- Preserve horizon height unless the camera physically cranes or tilts.
- Use master landmarks as parallax markers so a camera move reads as travel through the same 3D place.
- Do not generate a new version of the location for each angle.
- Never mirror the master silently. If the camera crosses the action axis, show the crossing.
- For partial orbits, stop before fixed landmarks reverse order unless the camera has visibly passed behind the characters.

## Power-photo and 运镜 map

The table below preserves the planned action and landscape pairings. Every listed still is a candidate only until `POWER_PHOTO_AUDIT.md` records a full-resolution pass.

| Slots | Current audit state |
|---|---|
| 03, 04, 11, 12, 13, 18, 19 | **Rejected** |
| 06, 07 | **Rejected; replacement unverified** |
| 10 | **Rejected; replacement incomplete/unverified** |
| 01, 02, 05, 08, 09, 14, 15, 16, 17, 20 | **Pending full re-audit** |
| All 20 | **No approved canonical power stills** |

| # | Power still | Landscape master | Power | Preferred 运镜 |
|---:|---|---|---|---|
| 01 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-01-frost-sword-approved.png` | `nordic-fantasy-16-glacial-crevasse.png` | 玄冰术 + 直刺 | 攻击轨迹跟拍 + 碰撞点锁焦 |
| 02 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-02-water-whip-approved.png` | `nordic-fantasy-15-volcanic-coast.png` | 引水成鞭 + 云手 | 主角动量跟随 + 横移并反摇 |
| 03 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-03-wind-blades-approved.png` | `nordic-fantasy-19-lighthouse-skerry.png` | 风罡术 + 白鹤亮翅 | 贴身平行极速横移 |
| 04 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-04-healing-approved.png` | `nordic-fantasy-18-geothermal-ravine.png` | 回春术 | 呼吸推拉镜 + rack focus |
| 05 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-05-wood-leaf-blades-approved.png` | `nordic-fantasy-17-tundra-plateau.png` | 木灵术 + 落叶成刃 + 单鞭 | 主角动量跟随 + 攻击轨迹跟拍 |
| 06 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-06-time-arrest-approved.png` | `nordic-fantasy-20-birch-forest.png` | 时间凝滞镜 | 推轨急镜 + 急停 |
| 07 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-07-fire-ring-approved.png` | `nordic-fantasy-15-volcanic-coast.png` | 火环护身 | 贴地滑行 + restrained partial orbit |
| 08 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-08-lightning-sword-approved.png` | `nordic-fantasy-19-lighthouse-skerry.png` | 九霄雷法 | 低角度仰拍 + 倾斜上摇 |
| 09 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-09-earth-pressure-approved.png` | `nordic-fantasy-17-tundra-plateau.png` | 山岳印 | 拉镜 + 升镜 |
| 10 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-10-falling-stars-approved.png` | `nordic-fantasy-20-birch-forest.png` | 星辰术 | 推镜 + 虚实焦切换 |
| 11 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-11-sword-array-approved.png` | `nordic-fantasy-16-glacial-crevasse.png` | 剑阵术 | 90° arc + 主角动量跟随 |
| 12 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-12-red-chain-seal-approved.png` | `nordic-fantasy-19-lighthouse-skerry.png` | 封印术 | 碰撞点锁焦 + 受力反馈跟随 |
| 13 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-13-purification-approved.png` | `nordic-fantasy-18-geothermal-ravine.png` | 净化术 | 固定镜头 + subtle breathing push |
| 14 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-14-space-tear-approved.png` | `nordic-fantasy-16-glacial-crevasse.png` | 空间术 | 横移并反摇 + 前景遮挡 |
| 15 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-15-invisibility-approved.png` | `nordic-fantasy-20-birch-forest.png` | 隐身术 | 侧移窥视 + 推镜; use its three panels as LOAD/STRIKE/STOP |
| 16 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-16-beast-summon-approved.png` | `nordic-fantasy-17-tundra-plateau.png` | 御兽术 | 降镜 + animal-eye-level tracking |
| 17 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-17-storm-dragon-approved.png` | `nordic-fantasy-15-volcanic-coast.png` | 龙魂术 | restrained 120–180° hero orbit + crane up |
| 18 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-18-talismans-approved.png` | `nordic-fantasy-19-lighthouse-skerry.png` | 符箓术 | 攻击轨迹跟拍 + 长焦压缩 |
| 19 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-19-dual-swords-approved.png` | `nordic-fantasy-17-tundra-plateau.png` | 双剑合璧 | 双体中心等距同步跟移 + 碰撞点锁焦 |
| 20 | `/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/nordic-fantasy-power-20-water-drill-approved.png` | `nordic-fantasy-18-geothermal-ravine.png` | 弹指神通 + 水柱螺旋 | 推轨急镜 + 接触点锁焦 |

For full per-shot start position, path, speed, lock point, endpoint and fixed-landmark notes, read:

`/Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/power-camera-motion-chart.md`

## Useful camera principles

- Static: let effects and fabric move inside frame; use for purification and quiet aftermath.
- Dolly in: emotion, pressure, secret or awakening.
- Dolly out/crane up: reveal scale, disaster or isolation.
- Tracking/momentum follow: chases, lunges, dodges and spins.
- Weapon-path follow: attack and parry in one readable line.
- Contact-point lock: blades meet, chain catches, fingertip hits water, ice strikes wall.
- Pair-centre track: two people charge or strike together while remaining equidistant.
- Close parallel rush: blows, dodges or wind effects pass close to lens.
- Arc/orbit: use only when energy builds around a hero or for a standoff. Avoid gratuitous full 360° rotations.
- Crash push: sudden impact or realization; stop dead at contact.
- Rack focus: reveal a clue, hand detail or power mechanism.
- Foreground drift/occlusion: create depth and hide a transition without changing geography.

## Video prompt template

```text
Use [POWER STILL ABSOLUTE PATH] as the strict character, wardrobe, pose, effect-logic and endpoint reference.
Use [LANDSCAPE MASTER ABSOLUTE PATH] as the strict 3D environment and landmark reference.

Preserve the exact two identities from:
- /Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/character-reference-prince-turnaround.png
- /Users/graceliu/lolitagc/Image Bank/Nordic Fantasy/character-reference-fairy-turnaround.png

Motion structure:
- 起 / LOAD: [body weight, hands/weapon and camera start]
- 出 / STRIKE: [force line, effect attachment and camera acceleration]
- 收 / STOP: [contact/lock point, camera stop and secondary cloth/weather motion]

Camera: [运镜 name], beginning at [position], moving [path/direction], accelerating during 出, then [locking/settling/decelerating] at 收.

Geography: preserve [fixed landmarks] in their established positions and screen order from the landscape master. Maintain the same horizon, terrain topology, architecture and lighting direction. Do not mirror or redesign the location.

Magic: the effect clings to and deforms real [material]. No generic aura, dome, floating rune circle, decorative light trail or neon glow.

Look: unretouched live-action film, matte, fine grain, realistic skin and fabric, practical weather, physically plausible debris and weight.
```

## Quality-control checklist

Before accepting an image or video:

- Count every person, arm, hand, leg, foot and weapon before evaluating style.
- Trace every visible limb continuously from torso through each joint to its endpoint.
- Can every hand be assigned to one person through a visible, physically plausible arm path?
- Does every visible forearm terminate in a wrist, palm and hand rather than disappearing under contact?
- Are stacked hands deliberately staged, or do they read as duplicated/floating anatomy?

- Do both faces still match the canonical turnarounds?
- Is the fairy's face soft and recognizable rather than angular or villainous?
- Do the wardrobe, ornaments and red wrist thread remain consistent?
- Does the location still match the paired landscape master?
- Are fixed landmarks on the correct sides and at plausible distances?
- Does the camera move have a clear beginning, path and stop?
- Is 起 / 出 / 收 readable in the body?
- Does the power attach to real material?
- Do fabric, hair, water, debris and snow retain weight?
- Is the image matte and photographic rather than glossy CGI?
- Are extra auras, rings, runes or light trails absent?

## Existing exploratory image bank

The folder also contains `nordic-fantasy-01.png` through `nordic-fantasy-14.png`. Treat these as exploratory plates and style development. The six named landscape masters and the 20 named power images above are the more organized canonical set for continued work.
