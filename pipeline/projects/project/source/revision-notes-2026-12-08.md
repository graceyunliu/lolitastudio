# 罗真与杨也: revision notes from the modern-drama references (Dec 8, 2026)

Mood reference: 《冬屿来信》 EP01 (`kb/craft/sources/narrative-refs/20261208_songlu-dongyulaixin-ep01*`). Grace: its vibe is closest to 罗真与杨也, calmer, 虐恋, the feeling in small details. Second reference, for structure: 《今天别走，行吗?》 (`kb/craft/sources/narrative-refs/20261208_xiaoyuchuan-jintian-biezou*`), almost the same setup (a couple, an apartment at night, the entryway, shoes). Grace picked for this revision (Dec 8): **one depth shot that holds both people and the whole apartment** (her at the shoe bench in front, him at the table by the window behind), and **one master wide reused at every turn, the same layout at another time of day** (dialogue-scenes rule 39). For 罗真与杨也: open scene 2 on a depth shot of the entryway with 杨也 coming out of the inner room behind 罗真, and build every apartment shot from one approved master.

The other four Dec 8 references (越禾医院, 漂亮的恶意, 我的超级女星, the Republic-era divorce) are for shared camera and cutting rules, not mood.

## What the r2 cut breaks (export-10904a96546ccc8514016507-r2, 88 s)

| Time | Problem | Rule |
|---|---|---|
| 0 to 11 s | The gallery is two places: a modern white hall at 0 s, a vaulted arched gallery behind him at 8 to 11 s | one place per scene, one set master (continuity) |
| 24 to 47 s | The apartment changes every shot: door and wall behind the over-the-shoulder (24 to 31 s), a pendant lamp and dining area behind him (38 to 43 s), a wall sconce behind her (44 to 47 s), the exit door facing another way (57 to 65 s) | one room map, one light anchor (dialogue-scenes rules 3, 6, 33) |
| 38 to 47 s | He is frame left looking right; her reverse close-up looks toward frame right instead of left | sides and eyelines (L079, 180-degree line in scenes.yaml) |
| 24 to 56 s | He holds the boxes at 24 to 31 s, empty-handed at 38 to 43 s, boxes on a cabinet at 48 to 56 s; never seen putting them down | changes on screen |
| whole cut | 13 cuts in 88 s, most shots planned fully static, a 9 s static two-shot (S12) | L086, dialogue-scenes rule 32 |
| words | four voiceover slots still to write | L087, dialogue-scenes rules 22 and 31 |

Root cause found: `project.yaml` masters hold only the two characters and the height pair. There is no approved set master for the gallery or the apartment, so each still invented its own room. Code ask: AGE-440 (set masters required per scene, plus automatic set, side and eyeline, and prop checks on every still).
