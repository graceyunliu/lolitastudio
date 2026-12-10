# Rules audit Part C · Shot fields and drawer

Revised proposal for review. No Studio behavior changes in this part. Recurring-prop continuity takes priority if implementation time is limited.

## Shot fields

Today the plan gate uses one required-field list for nearly every shot. Even a black title card must carry camera and performance fields. The template also still describes an end frame as required for moving tier-C shots. The runtime looks for a planned end frame in `end_frame`, and Part A changed the lesson to advise using one only to land on an exact image. Update the template and the plan gate together when implementing this proposal.

Keep the existing shot ledger. Every planned shot needs `id`, `time`, `beat`, `tier` and `transition_out` when it joins a following shot. The requirements below add to that common set. A shot can match multiple rows, such as a moving insert that shows a person's hands.

| Shot | Required when planning | Add only when applicable |
|---|---|---|
| Title card or black frame | `make: edit`, with `caption` for a card that displays text | Sound or ambience if it affects the cut. Omit scene, camera, set, action, blocking and still frames for a pure graphic. |
| Object or detail insert | `framing`, `composition`, `subject_action`, and `scene` when the insert belongs to a physical set | `room` when room geography applies and the background needs to match. A camera setup when the shot depends on a particular angle or shared layout. A hands-only insert specifies the hand action and its prop without requiring a facial emotion. |
| Shot with people | `scene`, `camera_setup`, `blocking`, `framing`, `composition`, and `subject_action` | `room` on projects that use room geography. `emotion` for visible performance, with the in-frame cast determined independently of `blocking` and `emotion`. Record position and facing where visible. |
| Moving shot | The subject or camera move, its direction, and what the shot needs to show. Use `camera_move` for the camera and blocking start/end marks for people who change position. | `motion_prompt` before generating video. A start image when the selected route uses image-to-video. `end_frame` only for a short shot that must land on an exact image. Grace will set any duration limit later. |
| Empty live-action set | `scene`, `framing`, `composition`, and a description of what the picture shows. Use the room look when it supplies the set and light. | `room` where room geography applies. A named setup when the framing will be reused or the shot needs a spatial check. Omit performance fields. |

Apply the field rules at the point they matter. The plan gate checks the creative plan. Generation checks the inputs needed by the selected route. A missing required input must still block the relevant action. Use the existing `make`, `framing` and `camera_move` fields to identify shot requirements. Use `blocking` for position and movement after establishing who is visible. Keep `tier` for production method.

For new plans, omit inapplicable keys. Read existing placeholders such as `emotion: {}` and `end_frame: "none: CUT"` as legacy values. Keep the raw historical records and skip a mass rewrite.

### Who is visible

Resolve the shot's `beat` against the structured script and use its `characters` as cast candidates. Match character names and known aliases in `subject_action` to identify who is visible in this shot. A beat can cover several shots, so a beat-level cast is a warning against assuming an empty set. It does not put everybody into every angle. The planner confirms a short in-frame cast list only when the beat and action leave it ambiguous. A pure title card bypasses cast checks. A character heard only in voice-over does not count as visible, and a hands-only insert needs the hand action and prop rather than a face or a full-body layout.

Once a person is identified on screen, the plan gate requires their applicable blocking even if the blocking and emotion fields are both missing. For a legacy shot without a usable beat link, use recognizable names in the action line. Where the evidence is unclear, surface one cast question in the plan review before classifying the shot as empty.

### Recurring props

Use the recurring-prop list from the props work as the authority for prop identity and approved references. Match a shot to that list using its explicit `refs` and recognized prop IDs or aliases in its action or set description. The scene's inventory alone does not put every recurring prop in every shot. Ask for one decision if the action indicates a prop but its identity is ambiguous.

If a shot shows a recurring prop, planning must link it to the prop record. Every applicable still or video request must resolve and attach the same approved reference. A missing or unapproved reference blocks generation with the prop name and a link to fix it. This applies to inserts, wide shots and grouped takes. The key ring is the regression case.

## Shots drawer

The drawer should open on the shot image or clip, one next action, and the items Grace can act on. A failed, expired, or required-but-unrun check gets a plain-language reason and a direct action. A decision row names the choice and offers the answer field in place. Passed checks take one line. Full shot spec, prompts, references and older takes stay available on demand.

| Today | Proposed |
|---|---|
| Status, verdict text, blocking, prompts, notes and history compete for the first view. | **Apartment entry · current shot** · current still and room master. **Stills check out of date** · the image changed after the last check · **Run check**. **Decision needed** · choose whether the door stays open · answer here. **3 checks passed** · expand to inspect. |

Keep `notes` for current direction and open questions. Put future fixes in the existing shot History view as a chronological change log, alongside the take's saved request record. Each entry should carry the date, affected take or shot version, what changed, who made the change and why. Existing retake reasons and saved request records can supply historical entries. Preserve older free-text notes unless their author identifies a passage to move.

## Before and after

Use Grace's December 9 baseline of **19 fields on S04** and **about 112,000 characters held by the Shots tab**. Compare S04 with a newly planned equivalent title card. It should need only the common fields plus its edit instruction and caption. Measure the same representative project and tab state before and after, counting both initially visible text and total text held by the tab, including collapsed sections. Report the counts and which content was deferred or omitted. Collapsing a section improves the first view but still counts toward total text held.

Long `framing`, `composition` and `camera` paragraphs are a separate follow-up. Keep those fields readable and available on demand in this pass. Schedule work on shorter or structured directions after the recurring-prop priority and Part C's basic drawer work.

## Acceptance examples

- A black card can pass planning with no camera fields. A person shot still fails for missing blocking when the beat and action establish that people are visible, even with no blocking or emotion fields. A named voice-over alone does not trigger the same check.
- A moving shot can generate start-only when its route supports that. An explicitly planned end image still reaches the existing approval check.
- A new image makes its old verdict read **Out of date**, with **Run check** beside it. Successful checks appear in the single summary line.
- The key ring insert and a wide shot that shows the same key ring both require the same approved reference. A shot where the ring is off-screen can proceed without it.
- A retake records its reason in History. The open creative direction remains in Notes.
