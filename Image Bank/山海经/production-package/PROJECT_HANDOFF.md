# 山海经 / 九尾狐 continuity production handoff

This package turns the existing image bank into an operational continuity system. It does not replace the full archive at `../approved-images/`; it identifies the references and shot assets that should drive future still and video generation.

## Directory map

```text
production-package/
├── canonical/
│   ├── characters/       # identity, hair, costume, creature anatomy and scale
│   └── landscapes/       # recurring geography, horizon, landmarks and light direction
├── actions/
│   ├── part-2-meeting/   # older approved candidates and alternates
│   ├── part-3-arrow/     # riverbank arrow sequence and alternates
│   └── part-4-journey/   # selected 18-frame journey set
├── PROJECT_HANDOFF.md
├── PHOTO_AUDIT.md
└── CAMERA_MOTION_CHART.md
```

## Canonical character references

Use these before any scene still. They control identity and proportions; a scene image never overrides them.

| Character | Canonical file | Locked traits |
|---|---|---|
| Woman | `canonical/characters/character-reference-girl-turnaround.png` | Young face; braided crown; pearl-and-flower band; side gold plum pin; long red ribbons; red crescent mark; beauty mole; vermilion plum-embroidered robe; blush gauze; jade-and-white-tassel waist ornament |
| Man, face/upper body | `canonical/characters/character-reference-man-upper-turnaround.png` | Face; cream head band; horizontal gold pin; long half-up hair; cream and sage layers |
| Man, full body | `canonical/characters/character-reference-man-full-turnaround.png` | Natural athletic proportions; long robe covering the ankles; historical cloth footwear |
| Couple scale | `canonical/characters/character-reference-couple-scale.png` | She is about one head shorter; the top of her head reaches approximately his chin; he is modestly broader, never giant or lanky |
| Nine-tailed fox | `canonical/characters/character-reference-nine-tailed-fox.png` | Samoyed-scale body; nine readable tails; white coat; dark-edged ears; amber eyes |
| Phoenix | `canonical/characters/character-reference-phoenix.png` | Gold-led plumage; white-gold chest; ember-brown feather edges; five long ribbon tails; broad level back; restrained edge-fire only |

## Canonical landscape references

| ID | Location | Master | Fixed geography |
|---|---|---|---|
| L01 | Mountain world | `canonical/landscapes/landscape-01-cliffs-sea-of-clouds.png` | Jagged vertical peaks, cloud sea, olive pines, grey stone, warm light breaking through mist |
| L02 | Riverbank | `canonical/landscapes/landscape-02-riverbank-sunrise.png` | Shallow slow river, broad warm-grey shelf, pines across water, distant layered ridges |
| L03 | World river aerial | `canonical/landscapes/landscape-03-world-river-aerial.png` | River corridor through the mountain system; bridges, temples, waterfalls and ridge order |
| L04 | 弱水 at dawn | `canonical/landscapes/landscape-04-weak-water-dawn.png` | Very still pale water, low mist, faint far shore at frame right, lotus-light path, low sun right |
| L05 | 青丘 foothill path at dusk | `canonical/landscapes/landscape-05-qingqiu-dusk-path.png` | Stone path climbs toward frame right; pines frame both sides; warm light ahead |
| L06 | 青丘 night path | `canonical/landscapes/landscape-06-qingqiu-night-path.png` | Same path and tree spacing as L05; deep-blue night; fox statues and lantern positions fixed |
| L07 | 昆仑 cliff at moonrise | `canonical/landscapes/landscape-07-kunlun-cliff-moonrise.png` | Grey cliff edge, dwarf pines, vast cloud sea, moon fixed upper left in current continuity |
| L08 | 扶桑 sunrise tree | `canonical/landscapes/landscape-08-fusang-sunrise-tree.png` | One immense tree: bare branches left, gold leaves right; mist at roots; low sun frame right |

Some location masters contain characters because no clean plate exists yet. Use them for geography and light only. A clean character-free plate should eventually replace L05–L08 without changing their landmark layout.

## Continuity laws

1. **Reference hierarchy:** character master → couple-scale master → landscape master → approved action still → prompt prose. A lower layer cannot silently override a higher layer.
2. **Screen direction:** in the journey sequence they travel east toward frame right. He is frame left; she is frame right unless a shot card explicitly establishes a justified reversal.
3. **Sun and moon:** keep celestial bodies on the side set by the location master. Do not let a new camera angle move them arbitrarily.
4. **Path and terrain:** establish whether a path rises or descends in the map before generating. A foreground segment must preserve that slope through subsequent angles.
5. **Character scale:** her head reaches roughly his chin. The man is taller and modestly broader, not oversized.
6. **Signature recognition:** preserve her red crescent, beauty mole, plum ornaments, red ribbons and plum embroidery. Preserve his cream band, horizontal gold pin and sage panels.
7. **Effects have causes:** lotus light sits on and disturbs the water surface; fox fire belongs to lanterns or a source; phoenix heat lights cloud and feathers; mist wraps feet, roots and water rather than becoming a free-floating aura.
8. **Action uses 起 / 出 / 收:** show weight loading, a readable force line, then a stop while cloth, hair, feathers, mist or debris finish the motion.
9. **No automatic approval:** filenames such as `final`, `approved`, `gpt2` or a location in this package are not proof of approval. `PHOTO_AUDIT.md` is authoritative.

## Still-to-video workflow

1. Choose one canonical character set and one landscape master.
2. Confirm map, elevation, screen direction and celestial-body side.
3. Generate the start frame. Generate an end frame only for a true camera or state change.
4. Inspect at full resolution in this order: count anatomy; trace limbs; check hands/feet; compare faces; compare costume; check effect causality; check geography; check realism.
5. Record the result in `PHOTO_AUDIT.md`.
6. Fix only failed elements and inspect again.
7. Promote to **Approved** only when all audit columns pass.
8. Use `CAMERA_MOTION_CHART.md` to construct the video prompt, keeping named landmarks fixed during motion.

## Visual target

Stylized cinematic Chinese mythological realism: believable Chinese characters with subtly idealized features, natural anatomy and restrained performances, tactile silk, gauze, jade, bronze, stone, water and bark; monumental shanshui depth; muted cinematic color; controlled volumetric light; restrained bloom; physically grounded magic; no glossy mobile-game finish.

