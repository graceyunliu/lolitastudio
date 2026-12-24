# 山海经 / 九尾狐 photo audit ledger

This ledger overrides filenames. **Pending full re-audit** means the asset is usable for comparison but must not be treated as a final video endpoint. Audit anatomy before aesthetics.

## Audit order

1. Count every person, arm, hand, leg, foot, weapon, tail, wing and creature.
2. Trace every limb from torso through each joint to its endpoint.
3. Assign every visible hand to an arm and person.
4. Check wrists, palms, fingers, grips and all contact points.
5. Check feet, stance, balance and ground plane.
6. Compare faces and body ratios with the canonical references.
7. Verify costume, ornaments, ribbons, footwear and props.
8. Verify that every effect has a physical source and interaction.
9. Check the intended cinematic realism and absence of glossy CGI drift.
10. Compare landmarks, slope, screen direction, sun/moon and horizon with the landscape master.

## Canonical references

| ID | Asset | Anatomy | Identity/design | Geography | Status | Notes |
|---|---|---|---|---|---|---|
| C01 | `canonical/characters/character-reference-girl-turnaround.png` | Pass | Pass | N/A | **Approved canonical** | Primary woman identity and costume lock |
| C02 | `canonical/characters/character-reference-man-upper-turnaround.png` | Pass | Pass | N/A | **Approved canonical** | Face and upper-body lock |
| C03 | `canonical/characters/character-reference-man-full-turnaround.png` | Pass | Pass | N/A | **Approved canonical** | Full-body proportions and footwear lock |
| C04 | `canonical/characters/character-reference-couple-scale.png` | Pass | Pass | N/A | **Approved canonical** | Relative height and width authority |
| C05 | `canonical/characters/character-reference-nine-tailed-fox.png` | Pass | Pass | N/A | **Approved canonical** | Nine tails must remain individually readable |
| C06 | `canonical/characters/character-reference-phoenix.png` | Pass | Pass | N/A | **Approved canonical** | Wing, tail and rider-scale authority |
| L01–L08 | `canonical/landscapes/` | N/A | N/A | Pass as current reference | **Approved geography reference** | L05–L08 still need future clean plates without characters |

## Part 3: the arrow

The prior full-resolution check recorded seven KEEP and two FIX states for the first nine starts. Those findings are retained below. Later variants require direct comparison before promotion.

| ID | Scene file | Character ref | Landscape | Anatomy | Identity | Effect | Geography | Status | Notes |
|---|---|---|---|---|---|---|---|---|---|
| P3-S01 | `actions/part-3-arrow/S01_start_gpt2.png` | Girl | L02 riverbank | Pass | Pass with crown watch | N/A | Pass | **Approved keeper** | Use gpt2, not centered gpt1 |
| P3-S02 | `actions/part-3-arrow/S02_start_gpt1.png` | Hunters, faceless | L02 riverbank/grove | Pass | Pass | Bow draw pass | Pass | **Approved keeper** | Slow push occurs in edit |
| P3-S03 | `actions/part-3-arrow/S03_start_gpt1.png` | Couple | L02 riverbank | Pass | Pass | N/A | Fail scale/blocking | **Rejected as-is** | Woman too far back and too small; use corrected variant only after full re-audit |
| P3-S04 | `actions/part-3-arrow/S04_start_gpt1.png` | Girl | L02 riverbank | Pass | Pass | Mist start pass | Pass | **Approved keeper** | Human first stride before transformation |
| P3-S05 | `actions/part-3-arrow/S05_start_gpt1.png` | Archer insert | Grove | Pass | N/A | Arrow release pass | Pass | **Approved keeper** | Check bowstring remains taut in any replacement |
| P3-S06 | `actions/part-3-arrow/S06_start_gpt1.png` | Man + fox | L02 riverbank | Pass | Pass | Arrow/fox paths pass | Pass | **Approved keeper** | Fox rightward, arrow leftward |
| P3-S07 | `actions/part-3-arrow/S07_start_gpt1.png` | Man + fox | L02 riverbank | Pass | Pass | Flash pass | Direction fail | **Rejected as-is** | Fox faces left; corrected version must face right with tails left |
| P3-S08 | `actions/part-3-arrow/S08_start_gpt1.png` | Man | L02 riverbank | Pass | Pass | Falling-fur cue pass | Pass | **Approved keeper** | Man lunges right |
| P3-S09 | `actions/part-3-arrow/S09_start_gpt1.png` | Man + fox | L02 riverbank | Pass | Pass | Transform mist begins | Pass | **Approved keeper** | Watch lower robe color in end frame |
| P3-S10 | `actions/part-3-arrow/S10_start_gpt1.png` and `S10_end_gpt1.png` | Couple | L02 riverbank | Pending | Pending | Arrow in water | Pending | **Pending full re-audit** | Audit catch-to-aerial continuity and hand placement |
| P3 variants | Remaining files in `actions/part-3-arrow/` | Per shot | L02 | Pending | Pending | Pending | Pending | **Replacement generated but unverified** | Filename/version number is not approval |

## Part 4: journey through 山海经

The selected 18-frame set is operationally organized, but it has not received one final, uniform, anatomy-first pass after the most recent replacements. These states intentionally remain conservative.

| ID | Action still | Character ref | Landscape | Anatomy | Identity | Effect | Geography | Status | Notes |
|---|---|---|---|---|---|---|---|---|---|
| P4-S01a | `actions/part-4-journey/S01_start.png` | Couple | L04 | Pending | Pending | Lotus path start | Pending | **Pending full re-audit** | Check hand, reflection and first ripple |
| P4-S01b | `actions/part-4-journey/S01_end.png` | Couple | L04 | Pending | Pending | Lotus path | Pass candidate | **Pending full re-audit** | Current geography master for 弱水 |
| P4-S02 | `actions/part-4-journey/S02_start.png` | Girl | L04 | Pass candidate | Pass candidate | **Fix needed** | Pass candidate | **Replacement incomplete** | Near lotuses read as raised crystal flowers; flatten into ripple blooms |
| P4-S03 | `actions/part-4-journey/S03_start.png` | Couple | L05 | Pending | Pending | N/A | Pending | **Pending full re-audit** | Confirm path rises consistently toward frame right |
| P4-S04a | `actions/part-4-journey/S04_start.png` | Couple | L06 | Pending | Pending | Lanterns off | Pending | **Pending full re-audit** | Start must have unlit lanterns and empty palm |
| P4-S04b | `actions/part-4-journey/S04_end.png` | Couple | L06 | Pending | Pending | Ember + lanterns | Pending | **Pending full re-audit** | Check his three-quarter face and her crescent/mole |
| P4-S05a | `actions/part-4-journey/S05_start.png` | Couple | L07 | Pending | Pending | N/A | Pending | **Pending full re-audit** | Both backs to camera; moon upper left |
| P4-S05b | `actions/part-4-journey/S05_end.png` | Couple | L07 | Pending | Pending | Moonlight | Pending | **Pending full re-audit** | Confirm same cliff and moon side |
| P4-S06a | `actions/part-4-journey/S06_start.png` | Couple | L07 | Pending | Pending | Gold ring forming | Pending | **Pending full re-audit** | Couple scale must match C04; moon upper left |
| P4-S06b | `actions/part-4-journey/S06_end.png` | Couple + phoenix | L07 | Pending | Pending | Phoenix emergence | Pending | **Pending full re-audit** | Count wings, legs, five tail ribbons; moon upper left |
| P4-S07a | `actions/part-4-journey/S07_start.png` | Phoenix + couple | Sky/cloud sea | Pending | Pending | Flight | Pending | **Pending full re-audit** | Riders must sit between wing roots, he left/she right |
| P4-S07b | `actions/part-4-journey/S07_end.png` | Phoenix + couple | Sky/cloud sea | Pending | Pending | Flight | Pending | **Pending full re-audit** | Preserve eastward travel and sunrise right |
| P4-S08 | `actions/part-4-journey/S08_start.png` | Girl + man | Sky/cloud sea | Pass candidate | Pass candidate | Wind | Pass candidate | **Pending full re-audit** | Mole and crescent must remain clean in video |
| P4-S09a | `actions/part-4-journey/S09_start.png` | Couple | L08 | Pending | Pending | Descent | Pending | **Pending full re-audit** | Preserve bare-left/gold-right tree split |
| P4-S09b | `actions/part-4-journey/S09_end.png` | Couple | L08 | Pending | Pending | Dawn mist | Pass candidate | **Pending full re-audit** | Current geography master for 扶桑 |
| P4-S10 | `actions/part-4-journey/S10_start.png` | Couple | L08 | Pending | Pending | Bloom wave | Pending | **Pending full re-audit** | Blossoms should open along a physical branch, not float |
| P4-S11a | `actions/part-4-journey/S11_start.png` | Couple | L08 | Pending | Pending | Petals/embers | Pending | **Pending full re-audit** | Match S09 tree anatomy |
| P4-S11b | `actions/part-4-journey/S11_end.png` | Couple | L08 | Pending | Pending | Petals/embers | Pass candidate | **Pending full re-audit** | Pair tiny under same tree; sun fixed right |

## Part 2 archive

All 30 files in `actions/part-2-meeting/` remain **Pending full re-audit**. Several shots have `_a`, `_b` or `fix` suffixes; those names describe lineage, not approval. Audit the spatial map first: the fox begins above and left of the man, sees him down-right, runs downhill toward him, then both walk toward point C on the descending path.

## Allowed states

- **Approved canonical** — authoritative reference.
- **Approved geography reference** — authoritative location layout; may still contain characters until a clean plate exists.
- **Approved keeper** — audited action still suitable for video input.
- **Pending full re-audit** — not yet inspected under the complete anatomy-first procedure.
- **Rejected as-is** — known continuity or anatomy failure; retain only for comparison.
- **Replacement generated but unverified** — candidate exists but has not passed inspection.
- **Replacement incomplete** — known correction remains.

