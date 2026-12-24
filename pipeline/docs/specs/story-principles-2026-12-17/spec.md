# Spec: deterministic checks for the story principles (Dec 17, 2026)

Source: Grace, Dec 17. "I want ways to verify and check those outputs based on the principles (using deterministic ways where possible and independent checking agents elsewhere)." The principles are in `kb/story/structure.md`, "Character drives the story".

## The split
- **Deterministic (code).** It checks that the pieces exist and are linked: what can be counted or matched.
- **Independent checker (already live).** It checks whether they are any good: five questions added to `rules/story-check.yaml` (common). They are printed by `lgc.py storycheck` and judged by the independent checker card.

## Two small structured files per project (written by the Showrunner)
`source/characters.yaml`:
```yaml
leads:
  - name: prince
    want: bring the girl to his brother and be cured
    need: to be touched without burning anyone
    fear: being a monster who hurts what he loves
    keep: his brother          # what he won't give up
question: can a man nobody can touch be loved?
```
`structure/beats.yaml`:
```yaml
beats:
  - {id: b1, part: 1, kind: obstacle, what: ..., because: null}
  - {id: b2, part: 1, kind: choice, what: she takes his hand / he lets her, costs: ..., because: b1}
  - {id: b9, part: 1, kind: other, what: ..., because: b8, answers: question}
```

## Checks (`lgc.py storylint <id>`, prints PASS or FLAG lines; also shown on the Story tab)
1. Every lead has `want`, `need`, `fear` and `keep`, none empty. `want` and `keep` must differ.
2. `question` is present.
3. Every part has at least one `kind: choice` beat with a non-empty `costs`.
4. Every beat after the first has `because` pointing to an earlier beat id. Flag forward or unknown ids.
5. Dead ends: flag a beat that no later beat names in `because`, except the last beat of the last part (a possible 流水账 beat; the checker decides).
6. The last beat has `answers: question`.
7. Every shot in `shots.yaml` names a `beat` that exists in `beats.yaml`. Every choice beat has at least one shot.

A FLAG blocks nothing on its own. It goes into the story-check packet so the independent checker looks there first.

## Chat-only runs (no Studio project)
Before the Studio command exists, the production skill runs the same seven checks with a short Python script on the two files.

## Not in scope
Judging whether a fear is believable, or whether a choice really costs. That stays with the independent checker and with Grace.
