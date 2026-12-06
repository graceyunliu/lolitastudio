# UX notes: the slowness Grace feels (Product designer, UX researcher, 2026-11-29)

From Grace's words (Nov 28, 02:26: "running slower and slower"), the chair's measurements, the stuck-job report (Nov
28, 12:34) and a walk through ui.html. No browser session this pass.

## What she feels, worst first
1. **The page redraws by itself while she is working.** Every fingerprint change runs load(): /api/state and a full
   re-render of every tab, the open drawer included. With thumbnails changing the fingerprint, this happens again
   and again while pictures load. She sees it as lag, flicker, thumbnails popping in late, and a drawer that jumps.
   This is the first thing to fix and the one she will notice.
2. **Thumbnails arrive one by one, slowly** (about 1.3 s each on a miss), more on the board and in the drawer of a
   shot with many stills. Opening a shot is "slow" mostly because of this.
3. **Opening the Projects menu waits about a second** before the list appears ("Loading..."), and switching project
   is a full page load plus /api/state (about 0.25 s) plus every thumbnail of the new project.
4. **Clicks wait behind polls.** Several open tabs (hers, the chair's, agents') each poll every 3 s; a click during a
   burst waits its turn.
5. **"Generating" that never ends in another project** (changfengyao S04, S05). Not speed, but it reads as Studio
   being stuck.

## Waits that matter most
Opening a shot (drawer and its stills), switching project, the Projects menu, Room replies appearing. A wait under
about 0.1 s feels instant; 0.3 to 1 s is noticed; above 1 s with no sign of progress feels broken.

## What the fixes must not change visibly
- A change made outside the page (CLI, a chat, Finder, a new still in the inbox, a job finishing) must still show up
  by itself, as fast as today when the tab is in front.
- A still replaced under the same name must show the new picture, never the old one from a cache.
- The Jobs button, "N generating" and "N stuck" stay where they are; other projects' jobs appear as an extra short
  line, never as this project's.
- The Room keeps its 1.5 s pace while a seat is answering and the tab is in front.
- No layout change at her 160% zoom; no new buttons.
- The stale-code bar ("restart Studio") still appears.
