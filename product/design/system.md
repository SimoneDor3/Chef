# Design system

| Field | Value |
|---|---|
| Status | draft |
| Mockup | system.html |

Redone on 2026-12-09 from the decisions, not from the current CSS: `DESIGN.md` (a kitchen, not a
control room; ink and rules instead of boxes; basil, copper and tomato), D-004 (the factory for the
live side, a DevOps board for the product side) and D-005 (Preact and htm, plain CSS tokens,
hand-written SVG). The values live in `tokens.css`; `system.html` shows every element of the
dashboard, with a theme switch and the two directions. `system-mockup.py` writes `system.html`.

## Directions

- **A, Recipe book** (recommended): serif headings, rules between things, small radius, almost no
  filled boxes. It is what the decisions describe, and it reads like the editorial diagram in the
  factory video.
- **B, The pass**: the same colours with sans headings, filled panels and rounder corners. More
  like an app; closer to today's dashboard.

## Colours

Warm neutrals with no blue, in `oklch`. Cast iron (dark) is the default; paper (light) is one click
away. One meaning per colour, with no exceptions:

| Token | Means |
|---|---|
| `--paper`, `--paper-2`, `--paper-3` | the page; bars, columns and bands; code and skeletons |
| `--ink`, `--ink-2` | text and what is done; secondary text and ids |
| `--rule`, `--rule-strong` | hairlines; done lines and strong dividers |
| `--basil` | only what is happening now: the current stage, step and slice, an agent at work, live |
| `--copper` | only your move: the next move, Inbox kinds, your gates, the badge, today on the roadmap |
| `--tomato` | only a problem: a failed check, a gap, an error, a lost connection |

Focus, the brand mark, recommendations and chart emphasis are ink, never an accent. Contrast,
dark / light: ink on paper 15.4 / 16.2; ink-2 on paper 8.2 / 7.0; basil 9.2 / 6.1; copper 7.9 / 5.2;
tomato 6.9 / 5.8; each accent on its wash 6.5, 6.2, 5.3 / 5.4, 4.7, 5.3. All pass WCAG AA.

## Type

System faces only, so the page loads nothing: the system serif for headings (direction A), the
system sans for text, the system mono for ids, commands and figures, tabular. Weights 400, 500,
600. Scale 1.2 from 15px: 13, 14, 15, 18, 21.6, 26. Titles first, ids after them in muted mono. No
label above a heading: the kind of an Inbox item is named after its title.

## Screens

Five in the top bar: **Inbox** (what waits on you), **Live** (the factory view and the build),
**Board** (features by stage, one lane per milestone), **Roadmap** (Now, Next, Later and a
timeline), **Decisions**. Activity and each item's page are linked from them.

## Components

All in `system.html`, each with its states:

- Top bar: product, screens, badge, connection (live, snapshot, disconnected), theme.
- Actions: primary (ink), your move (copper), secondary, quiet, disabled; a command with Copy is
  the main control, because the page never changes anything by itself.
- Flags: later, small, building, waits on you, failed, sample.
- Next move: copper outline when it is yours, basil while agents work.
- Inbox item: title, id, kind; what it answers with the options; Chef's proposal; the command. The
  plan item shows the slices and the crew as a flow with your two yeses in copper.
- Stage flow: seven nodes with their counts.
- **Factory view** (the signature): queue, the item's slices as loops (tests, build, verify,
  review), your review gate, shipped with tokens per item, lessons with the line back to the queue.
- Live map: Chef, a line to each agent at work, its result; the last events; replay controls
  (pause, step, replay) over the activity log.
- Build: step flow with times, slices (now, up next, done), problems and fixes, tests, crew.
- Board: lanes by milestone, columns by stage, cards with one flag. Moving a card is a command.
- Roadmap: Now, Next, Later in your order; a timeline with shipped, building, planned and
  forecast bars, and today in copper. Dates are forecast from past build times, never typed.
- Item page: breadcrumb, goal, acceptance criteria, items (slices), checks before the next stage
  with their commands, decisions.
- Decisions, Activity (by day, filtered by kind), charts (bars from zero, numbers as text too).
- States for every region that loads data: loading, empty, error, full; a toast for a new next move.
- On a phone: one column, a menu, the factory as a slice list, the board stacked by lane with each
  card's stage named.

## Motion

State, never decoration: 120 to 360ms, ease-out. A loop's current step and a live wire flow; an
agent at work breathes; folded lists open. With `prefers-reduced-motion`, nothing moves.

## What the mockup needs from Chef

The board and roadmap need milestones and an order (F-011), forecast dates need build times by
item (F-012), the factory view needs tokens per shipped item and the lesson count (F-014), replay
reads the activity log. Data marked sample is sample.

## Review notes

- 2026-12-09: redone from the decisions with ui-ux-pro-max and hallmark installed. ui-ux-pro-max's
  generated system (slate and blue, a dev-tool look) contradicted the decisions, so it was used for
  its checks, not its palette. Hallmark sloplint (app scope): 0 FAIL, 0 WARN, 2 REFLEX waived on the
  record (an id after a title is muted mono by decision; mono on numeric cells is for figures).
  Hallmark's render check needs puppeteer, not installed here; the page was checked in Chromium
  instead: no console errors, no sideways scroll at 1280px or on a phone.
