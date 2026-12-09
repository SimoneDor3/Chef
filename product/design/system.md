# Design system

| Field | Value |
|---|---|
| Status | draft |
| Mockup | system.html |

Written from the look Chef's dashboard already has (`scripts/dashboard/app.css`, v0.6.2), adopted
2026-12-09. The CSS is the source of truth for values; this file says what each one means. Every
screen Chef designs for itself uses only these.

## Colours

A kitchen, not a control room: warm neutrals with no blue. Dark (cast iron) is the default; light
(paper) is one click away and remembered in the browser. All colours are `oklch` tokens.

| Token | Means | Dark | Light |
|---|---|---|---|
| `--ground` | the page | `17% .006 65` | `97.5% .008 85` |
| `--hero` | the top bar, quiet bands | `19.5% .007 65` | `95.5% .011 82` |
| `--surface` | cards, rows, panels | `21.5% .007 65` | `99.3% .004 85` |
| `--sunk` | code, chips, answered blocks | `25.5% .008 65` | `93.5% .012 80` |
| `--ink` | text, and what is done | `94% .012 85` | `23% .012 60` |
| `--muted` | ids, meta, labels | `72% .014 75` | `47% .016 60` |
| `--line` | rules and borders | `32% .009 65` | `87.5% .014 78` |
| `--brand` basil | only what is happening now: current stage, step, slice, an agent at work | `75% .1 142` | `48% .11 145` |
| `--turn` copper | the owner's move: Inbox cards, the badge | `72% .13 52` | `56% .14 48` |
| `--bad` tomato | a problem: a failed check, a lost connection | `70% .17 27` | `52% .18 27` |

Each of basil, copper and tomato has a `-soft` background and an `on-` text colour. One meaning
per colour: never basil for decoration, never copper for anything the owner does not have to do.

## Type

- System sans (`system-ui`), body 15px / 1.55, tabular numbers everywhere.
- Ids, commands and numbers in the system monospace (`ui-monospace`), 13px, ids muted.
- Three weights: 400 body, 500 secondary labels, 600 headings and labels.
- Sizes: 11, 12, 13, 14, 15, 18, 20px, and the page title. Headings balance their lines.
- Titles come first, ids after them, muted. Plain words, no jargon on labels.

## Components

- **Top bar:** product name, the four screens as a segmented nav, live or snapshot, theme switch.
- **Card:** an Inbox item. A kind label in copper, title with its id, the context, Chef's proposal
  as a basil-ruled quote, and a footer with the command that answers it and a Copy button.
- **Row list:** items and builds like a deploy list: title, goal, what is left.
- **Flow:** stages or build steps as discs on one line; done is ink, the current one basil, ahead
  muted.
- **Chip and flag:** small labels; a flag is copper for the owner, tomato for a problem.
- **Command:** monospace code with a Copy button; big on the next move.
- **Live map:** Chef on top, a line to each agent card; see `DESIGN.md`, "The live map".
- **Folded list:** a summary line that opens softly (Up next, Done, Timeline, Crew).
- Radius 6–8px for small parts, 10–14px for cards and panels; 1px borders in `--line`.

## Motion

Light and meaningful: screens fade in, cards rise in one after another (70ms apart), folded lists
open softly, new events slide in, the dot of an agent at work breathes, live-map lines flow and a
result runs back to Chef. Durations 0.2–0.4s, ease-out. With `prefers-reduced-motion`, nothing
moves; state shows only as colour and an icon. No progress bars: Chef knows when an agent starts
and ends, not how far along it is.

## Review notes

- 2026-12-09, drafted from the code. `DESIGN.md` says "ink and rules instead of boxes", but the
  dashboard draws most things as bordered cards with rounded corners. The owner picks one: keep the
  cards and change `DESIGN.md`, or move to rules and change the CSS later (a feature).
- ui-ux-pro-max and hallmark are not installed here: the check was made against the vision and
  contrast instead (fallback in `DESIGN.md`). Text contrast, dark / light: ink on ground 16.0 / 15.7,
  muted on surface 7.1 / 6.7, basil on surface 8.2 / 6.1, copper text 8.5 / 6.7, tomato on its soft
  background 5.0 / 5.2, badge number on copper 7.1 / 4.7. All pass WCAG AA (4.5); the light badge is
  the tightest.
