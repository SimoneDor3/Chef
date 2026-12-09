# D-005: The dashboard's framework

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-09 |
| Answers | - |
| Supersedes | - |
| Source | owner, 2026-12-09 |

## Decision

Keep Preact and htm, and add Preact Signals for live data, all vendored, with no build step; the design system is plain CSS custom properties; charts and the factory view are hand-written SVG. Revisit only if a screen needs something these cannot do.

## Why

The owner lifted the framework limit. What the new design needs (a board, a timeline, SVG diagrams, live updates) fits in about 17 KB with no build; a bundler or a component kit (React, Tailwind, shadcn) adds a build step to a plugin that is plain files, and a kit's defaults are what makes a page look generated. Lit was the only real alternative, a sideways move. Signals (about 2 KB) let a live event re-render only the card or bar it changes, not the whole screen.

## Consequences

- The redesign vendors `@preact/signals-core` and `@preact/signals` next to Preact, unmodified.
- Live state (`/state.json` and its events) lives in signals; components read them directly.
- Every component and chart is written by hand, including the board's drag and drop.
