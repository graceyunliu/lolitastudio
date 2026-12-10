# Studio rules audit · December 9, 2026

## Part A · Lessons

I compared the same `project` record (罗真与杨也, 16:9, Seedance Dreamina) and its 18 shot rows before and after the trigger changes. Studio currently reports its phase as `learn`. The plan comparison uses those same records with the phase set to `plan`.

| Phase | Before | After |
|---|---|---|
| Learn | L002, L004, L008, L011, L013, L019, L022, L025, L026, L027, L075, L086, L087 | L002, L008, L011, L022, L026, L075, L086, L087 |
| Plan | L001, L002, L004, L008, L011, L013, L016, L019, L020, L022, L023, L025, L026, L027, L053, L062, L063, L066, L075, L076, L086, L087 | L001, L002, L008, L011, L020, L022, L026, L062, L063, L066, L075, L076, L086, L087 |

L004 previously applied everywhere. It now requires 9:16. L013 previously matched any project using character continuity. It now requires the historical module. L025 previously matched any tier-C shot. It now also requires that the shot's effective model is Wan or Kling.

The existing shot-level `model` trigger already inherits the project default when a shot has no model override, but it needs an eligible shot. The new `video_model` trigger uses the effective project default and works before any shots exist. It keeps the Seedance grouping rule available at planning.

L018 uses an explicit `project.reference_route: chatgpt` during continuity, and L024 uses explicit `project.new_universe: true` during continuity. A missing route or flag leaves the corresponding rule inactive. L019 uses `project.still_model: cloudflare_flux2dev`. L027 uses a populated `project.universe`. The audit did not backfill project facts.

L016 was the only hiding instruction found in the active Studio code and workflow instructions reviewed. Deleting it removes that guidance. L021 was removed from the lessons and the auto-fix wording. The start-before-end behavior is covered by the auto-fix regression test.
