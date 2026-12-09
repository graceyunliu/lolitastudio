# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked the one current still listed in the brief (S17 start c5) against `shots.yaml` (S17 and its neighbours S16 and S18), `scenes.yaml` (scene 3 marks, the `insert_hand` camera and the scene lighting), the layout guide `media/qc/blocking/S17_view.png`, and the approved masters with their zoomed crops for 罗真 and 杨也. Nothing was changed, moved or approved; approvals stay with Grace.

**Result: 0 KEEP, 0 FIX, 1 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S17 | start c5 | 16:9 correct, but the framing is a medium close two-element shot, not the planned extreme close insert at 85mm; camera sits well above table height so her head, shoulders and the far room all read, and the layout guide shows the subject filling almost the whole frame at this lens | Her hand enters from frame left and hovers over the keyring on the near table corner with a clear gap, correct, but her face is in frame and is the dominant subject, against the plan's explicit "no face" and against the brightness-gap note that the hand and keyring are the only bright point | The light is flat, cool and daylight-even; scene 3 is evening with the warm lamp dominant and only a cool dusk edge from the window, and the background reads as a pale grey room with framed panels, not the living room and dining area established around the table | Face and hair match the 罗真 master, but the costume is the master's scene 1 look, camel coat over cream turtleneck with long loose hair; scene 2 and 3 need the dusty rose loungewear sleeve and the low bun, as the shot decision states; hand carries no jewellery, correct | Will not cut on action out of S16, which ends on her head lowering at the table in the scene 3 wardrobe and warm light; the keyring itself, metal ring with two keys and a worn dark leather fob, matches the S09 and S18 prop spec | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

None: the single still is a REDO, not a one-edit fix.

~~~autofix
S17 start | REDO | auto | - | wrong camera and wrong wardrobe and wrong light at once: the frame shows her face from above table height instead of an extreme close insert at table height, she wears the scene 1 camel coat with loose hair instead of the scene 2 loungewear sleeve, and the light is flat cool daylight instead of the warm evening lamp
~~~

## Notes

- The generation prompt in `media/stills/S17_start_c5.json` carried the decision line correctly, including "no face" and "her sleeve in the scene 2 loungewear". The model kept the master's scene 1 coat look instead. When this one is made again it is worth naming the loungewear by colour and the low bun in the prompt, and saying the face is out of frame above the top edge, so the model has no room to compose a portrait.
- Light continuity across scene 3 is the bigger risk than framing here. S17 must sit between S16 and S18 as the same warm evening room; the current still is the only cool daylight frame in the run.
- Cross shot flag for Grace, outside this brief: the keyring in `media/stills/S18_start_c1.png` is a plain round metal disc fob, while the S17 still and the scene 3 prop spec call for a worn old leather fob. S09, S17 and S18 must be the same object for the episode 2 memory line, so one of the two will need to give way.
