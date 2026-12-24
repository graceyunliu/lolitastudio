# Official character references

Status: **locked for future production** (approved 2026-11-26).

These character sheets are the canonical references for `jiuweihu2`. Use these files in prompts, image generation, video generation, and continuity checks. Files elsewhere in `masters/turnarounds/`, and files containing `candidate` in their names, are development variants and must not override this set.

## Canonical files

- `girl-turnaround-16x9.png` — official full-body design, costume, hair, accessories, scale, and three-view silhouette for the woman/fox human form.
- `fox-turnaround-16x9.png` — official full-body design, proportions, fur, nine tails, and three-view silhouette for the fox form.
- `man-upper-body-turnaround-16x9.png` — primary authority for the man's face, hairline, hairstyle, neck, shoulders, and upper-body identity.
- `man-full-body-turnaround-16x9.png` — primary authority for the man's full-body proportions, costume, footwear, stance, and overall silhouette. This is the approved smaller-head revision.
- `couple-scale-master-9x16.png` — primary authority whenever the woman and man share a frame: their approved relative height, adult body proportions, combined silhouette, man's official face and footwear, and the man's longer ankle-covering robe hems. The woman's head reaches approximately the man's chin/lower face.

## Reference priority

When a model produces conflicting details:

1. Preserve face identity from the relevant close or upper-body reference.
2. Preserve body proportions, costume, and footwear from the full-body reference.
3. Preserve relative scale: the woman is petite and about one head shorter than the man; the fox is roughly Samoyed-sized and about half the man's height.
4. When both human characters appear, reference `couple-scale-master-9x16.png` in addition to the individual identity sheets. The paired master controls their relative scale and shared-frame proportions.
5. Treat all older turnaround images and `candidate` files as experiments only.

Do not replace these canonical files silently. Add a dated revision, obtain approval, then update this manifest and `source/brief.md` together.
