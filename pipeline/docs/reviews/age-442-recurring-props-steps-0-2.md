# AGE-442 · Recurring props, Steps 0–2

## Step 0 audit

- **Creation.** The References upload supports `prop` and `weapon`. It copies an image into `masters/` and records it as approved in `project.yaml`. The dedicated reference generator was for characters. Props could also be entered as project masters by hand.
- **Stills.** ChatGPT jobs and OpenAI API stills call the legacy shot-master resolver. Atlas stills use the approved project masters selected by the shot's `refs` and other shot fields. The new room and camera-setup reference helper is separate from legacy prop selection.
- **Video.** Dreamina uses the legacy shot-master resolver and has a reference-image mode. Atlas, Fal and Eigen do not send a separate reference image through Studio's current adapters. The Part B reviewer reads prop evidence, but that is separate from what generation sends.

## Steps 1 and 2

A scene may now contain a `recurring_props` list. Existing scenes without this list keep their current behavior. Example in `scenes.yaml`:

```yaml
scenes:
  - id: 2
    recurring_props:
      - id: moving_boxes
        description: Two brown moving boxes, stacked by the door.
        aliases: [boxes, 纸箱]
        room: entry
        mark: by_door
        state_changes:
          - {shot: S06, new_state: carried by 杨也}
          - {shot: S13, new_state: gone, carried out}
```

The backend supports both reference paths. The prop must be registered in the scene before running either:

- Pick a current approved still from that scene with `python3 pipeline/bin/prop_refs.py PROJECT SCENE PROP use-still STILL`. Check that the prop reads clearly in the image before choosing it.
- Quote one dedicated OpenAI candidate with `python3 pipeline/bin/prop_refs.py PROJECT SCENE PROP generate`. Add `--run` to submit. After reviewing the candidate, use `python3 pipeline/bin/prop_refs.py PROJECT SCENE PROP approve PATH` with its exact path.

Both paths copy the image to a digest-addressed reference file. The first approved reference is locked. Modifying its bytes invalidates the reference. No existing project data was migrated.

The generation paths resolve explicit shot references and registered names or aliases in action and set text. They record linked prop IDs on the shot and the exact image and role in the request receipt. The same resolver supplies ChatGPT stills, Atlas/OpenAI stills and Dreamina video. Dreamina reference mode follows its existing first-frame behavior. Other current video adapters block before submission for a shot that needs a recurring prop reference. An unmentioned prop adds no reference. If the action or set describes a prop that is outside the frame, list its ID in the shot’s optional `offscreen_props` to omit it.

## Verification and checkpoint

The isolated test verifies a missing, unapproved or altered reference blocks the applicable request, and that both stills paths and the Dreamina request receive the same approved file. It covers a grouped take, the saved video request record and an off-screen prop. It uses a fixture and a stub upload, with no provider spend.

Stop here for review. State-transition and alternative-description checks, the prop findings in stills review, the Scenes and drawer controls, and the real key-ring and sculpture acceptance runs remain under Steps 3–4 and final acceptance.
