# Studio usability and visual-design review

Date: 2026-12-06  
Scope: Demand Research, global navigation, Story/preproduction, artifact review, Beats, Jobs, Cut/release, and learning approval.

## Verdict

Studio has a distinctive visual foundation: warm paper tones, restrained red, editorial serif headings, and quiet borders. It feels closer to a filmmaker's working notebook than a generic SaaS dashboard. Keep that direction.

It is not yet polished enough for an end-to-end production tool. The main problem is **uneven information density**: some screens are mostly empty canvas inside very large cards, while other screens present long prose, tables, or serialized data with almost no hierarchy. The global header tries to show project identity, next action, gates, budget, research, room, navigation, alerts, rules, and appearance at once. It looks calm at first glance but becomes cognitively busy during work.

## What is visually working

1. The cream, oxblood, fine rules, and serif display type suit a creative-production studio.
2. Primary actions are recognizable and easy to find.
3. Cards avoid excessive shadows, gradients, and decorative chrome.
4. The serif/sans pairing can support a strong editorial hierarchy.
5. Learning promotion is the strongest review pattern: evidence, current versus proposed content, and a deliberate final action.

## Cross-product findings

### 1. The header is overloaded — P0

At laptop width, the project name, format, duration, next action, progress dots, phase, budget, Demand Research, Room, tabs, stuck-job warning, rules, and theme compete across two narrow rows. Important text truncates and there is no single focal point.

Recommendation:

- Row 1: project identity on the left; phase and budget on the right.
- Row 2: production navigation only.
- Put Next in a compact sticky work bar below navigation.
- Move research, Room, rules, appearance, and cross-project warnings into a utility area or overflow.
- Replace nine tiny dots with a labeled stepper or “3 of 9 · Structure.” Do not rely on color alone.

### 2. Density changes unpredictably — P0

Story contains a large stage card with four short rows and substantial unused space, then a huge raw text area. Beats and Cut devote nearly the whole viewport to empty cards. Jobs compress multiple meanings into a thin table with tiny text.

Use three consistent density modes:

- **Overview:** compact status cards with one clear next action.
- **Workspace:** the artifact or media gets most of the viewport.
- **Review:** summary, evidence, issues, then expandable detail.

Empty states should be compact panels, not full-sized workspaces pretending content exists.

### 3. Reading width is too wide — P0

Long project ideas, scripts, reports, and approval content run across broad containers. Chinese and English prose become tiring to scan. The original approval modal compounded this by showing escaped JSON in a monospaced block.

Recommendation:

- Cap prose at roughly 70–85 characters per line.
- Use a centered reading column for briefs and scripts.
- Give structured plans a summary/detail layout.
- Use sticky review actions.
- Keep raw JSON only in a closed technical disclosure.

### 4. Visual hierarchy is too flat — P1

Headings, labels, status, provenance, guidance, and results often differ only slightly in size or gray value. On Jobs, artifact, event detail, state, price, and timestamp read as one line. On Story, stages look like an unconnected list.

Recommendation:

- Define four explicit text roles: page title, section title, primary content, metadata.
- Increase contrast between primary content and metadata instead of adding borders.
- Make stages sequential with a rail, numbers, or connected status markers.
- Give warnings a clear icon/title/action pattern.

### 5. Buttons do not always communicate consequence — P1

The same red treatment appears for Review, Build the cut, and Use quick search, despite different consequences. On empty Cut, Build the cut looks available even though an approved plan is required. Link-like and bordered buttons mix without a clear system.

Recommendation:

- Filled red: the one recommended action that advances the project.
- Outline: safe alternate action.
- Text link: navigation or disclosure only.
- Disabled actions must look disabled, with the prerequisite adjacent.
- Labels should state the result: “Review source brief,” “Approve and save brief,” “Create edit plan,” “Build approved cut.”

### 6. Small muted text is overused — P1

The warm gray palette is attractive, but key instructions and state explanations are frequently small and low contrast. Raise metadata contrast, keep functional copy at a comfortable minimum size, and reserve the faintest color for optional information.

### 7. Responsive behavior needs deliberate design — P1

The header is compressed at 1280 px. Long project names, Chinese text, job alerts, and utilities make narrower widths risky. Test 1440, 1280, 1024, and tablet widths. At 1024 and below, collapse utilities, stack Jobs cards, and place the Cut inspector below the viewer.

## Screen-by-screen review

### Demand Research

This is the clearest page. Title, question, platform, and actions form a sensible flow. The history rail is useful.

Problems:

- History cards repeat similar truncated text and are difficult to distinguish.
- Quick search and Anthropic planning look like competing primary paths.
- Provider setup receives similar weight to the research flow.
- Reports become long articles without a scannable decision summary.

Recommendation:

- Give history items a title, date, source, and outcome badge.
- Present one recommended search action and a small “More thorough, uses credits” alternative.
- Put provider setup in Settings unless blocking.
- Lead reports with evidence quality, strongest signal, and recommendation cards.

### Story and preproduction

The stage names, roles, and Review action are understandable.

Problems:

- The stage card is too tall for four rows.
- Tiny hollow circles do not communicate sequence strongly.
- Review sits far from Source brief.
- The wide project-idea textarea overwhelms the curated stages.

Recommendation:

- Use a compact vertical stepper: number/status, stage, owner, output, local action.
- Keep the action in the stage row.
- Put the idea in a readable document panel with an edit mode, not a permanently editable giant textarea.
- Show approved artifacts as document cards.

### Artifact approval

After correction, premise and human-readable sections precede technical detail, long plans collapse, and the consequence of approval is explicit.

Remaining problems:

- A modal is a poor container for long scripts, bibles, and shot plans.
- There is no persistent contents or issue summary.
- The footer can disappear below a long document.

Recommendation:

- Use a full-height review drawer or page.
- Add a sticky summary rail: output, decisions, open questions, validation.
- Keep Approve, Request changes, and Close visible in a sticky footer.

### Beats and production

- The empty state uses a large bordered surface for two lines and a button.
- When populated, new next-decision controls and older dense controls compete.
- Stills, prompt work, generation, and take review need different layouts.

Use a compact empty state. When active, show the current group, required evidence, next action, and recent output. Move manual controls to Advanced. Use media layouts for takes and document layouts for prompts.

### Jobs

- Creative tasks and provider jobs are visually indistinguishable.
- The layout acts like a table without visible headers.
- Internal event detail competes with Review.
- Rows are cramped while the rest of the page is empty.
- Cross-project failures are easy to miss.

Split “Studio work” from “Generation jobs.” Use task cards for creative work and a real table for provider jobs. Show title, project/group, state, last update, and action. Move event wording into Activity.

### Cut and release

- The empty viewer is enormous; the inspector has headings with no content.
- Build the cut looks actionable despite a missing plan.
- Settings and export controls appear before there is meaningful content.
- There is no platform-shaped release preview.

Before a cut exists, show a compact three-step setup: edit plan, review, build. Reveal viewer, versions, and export only after a cut exists. Replace Build with Create edit plan when prerequisites are missing. Add a preview for title, caption, hashtags, disclosure, and cover.

### Learning approval

Keep this pattern. Improve typography, reading width, and sticky actions, but preserve the clear before/after comparison and evidence-first structure.

## Recommended redesign sequence

### Slice 1 — global shell and design system

- Simplify the header and move Next into its own work bar.
- Define type, spacing, button, badge, alert, empty-state, and stepper components.
- Set readable content widths and responsive breakpoints.

### Slice 2 — review experience

- Replace long modals with a review drawer/page.
- Add summary rail, contents, sticky actions, and collapsed detail.
- Apply the shell to source, script, bibles, shot plan, prompt, take, release, and learning.

### Slice 3 — workspace-specific layouts

- Story: compact stepper plus artifact library.
- Jobs: creative work versus generation operations.
- Beats: media-first production workspace.
- Cut: purposeful pre-cut state and platform release preview.

### Slice 4 — Demand Research polish

- Redesign history cards and search-choice hierarchy.
- Add an executive summary to reports.
- Make refinement visually explicit.

## Acceptance criteria

- At 1280 px, primary header text and actions do not truncate.
- Every screen has one visually dominant next action.
- Empty states use only the space their information requires.
- Long-form text stays within a readable line length.
- Serialized data is hidden by default.
- State is communicated by text and shape, not color alone.
- Creative tasks and provider jobs are distinguishable at a glance.
- Cut does not invite an unavailable action.
- A first-time user can identify current stage, next action, and approval consequence within five seconds.
