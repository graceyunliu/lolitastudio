# Character bibles in Studio (backlog, Nov 30)

From the 长风谣 production chat. Grace, 14:55: "bible 这个流程我们还需要再研究怎么build into studio，需要加到我们的backlog. 先按你这样从casting kit里面找可以。" Not designed and not built. For the pipeline chat to pick up after its current backlog; how it works is still to be studied with Grace.

## First implementation

Studio reads a project-local character bible, shows draft lines in the prompt editor, and lets Grace approve entries in Story once their linked master has passed. Prompt insertion is a separate switch. Shot-specific state can override the default state line. 长风谣 has draft entries for the two leads and the masked figures. The approved video prompts are preserved while the drafts are reviewed. Both spend routes now require a project, and a confirmation can only be used once on that project. Backfill of other projects is open.

## The problem

- Lessons L013 (one signature per character, named in every prompt) and L014 (five-field costume) and the Seedance engineer card all say every prompt with the same person carries the same character lines, from the project's `bibles/` folder.
- 长风谣 has an empty `bibles/`. The real costume words live only inside the ChatGPT prompts that made the turnaround masters (`source/changfengyao-casting-kit.md`, Messages 4 and 5), and the killer's only in a note on its `masters:` entry in project.yaml.
- So for S09 prompt v3 (Nov 30, 14:20) the lines were copied by hand from the casting kit. A different chat or seat would write them differently, which is how identity drifts.
- Studio adds no character lines to a video prompt by itself (the universe `magic` line was removed on purpose, Nov 26). Whatever the bible becomes, the decision about what Studio inserts and what the Seedance engineer writes is still open.

## Questions to study with Grace

1. Where a bible lives and its shape: one file per character (Markdown or YAML), with the five-field costume, the signature, hair, weapon and how it is worn, palette hexes, and a short Chinese and English prompt line.
2. When it is written: at the continuity gate, from the approved turnaround master and the prompt that made it (the casting kit), checked by the Production designer.
3. How prompts use it: Studio inserts the character line for every person named in a shot's blocking, or the Seedance engineer copies it and `lgc.py status` warns when a shot's prompt does not carry it.
4. States that change in a shot (sword drawn, so the back scabbard is empty; hood up or down) and how a shot overrides the bible.
5. Backfill: 长风谣 (from the casting kit), then the other live projects.

## Also found while making the S09 clip (for the same chat)

- Storyboard intake: filing by name now keeps S09_hit1, S09_hit2, and S09_hit3 as separate keys. Use `lgc.py ingest <id> <fallback-key> --by-name` to file recognized names first and use the key only for unrecognized names. With a key alone every image is still filed under it.
- The Studio server keeps one current project for every tab (`?project=` sets it globally). Opening a second project in another tab, or a chat driving Studio, switches the project under Grace's open tab. The S09 clip was sent this way and the project set back to jiuweihu4 straight after.
- The cost window hint "Two camera moves in one shot" fired on S09, whose prompt says the camera does not move (固定机位 ... 不推不摇不切). The camera-word check may be reading negated words.
- Two clips sent 35 s apart onto the same Dreamina canvas (S09 options A and B, Nov 30): B downloaded, A finished on Dreamina but Studio's poller kept it `submitted`, then `stuck`; job_check said "still no result". It was downloaded by hand from the canvas.
- **Global current project caused a wrong spend (Nov 30, 16:56).** A spend sent from one window went to jiuweihu4's S01 (102 credits) because another window had switched the server's current project between the estimate and the spend. The spend token checks the project at spend time, but the project is the server's global, not the caller's. Priority fix: name the project in every estimate and spend request.
- In a batch of 8 (16:44), the first job (S01) was logged `submitted` with a job id but never ran on Dreamina, and the poller kept it `submitted`. The same first-of-run job stalled in the A/B pair.
- Done Dec 2 (ChatGPT, 19:44): spend now requires an explicit project, so the wrong-project spend above cannot recur.
