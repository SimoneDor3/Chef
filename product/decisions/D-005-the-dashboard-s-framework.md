# D-005: The dashboard's framework

| Field | Value |
|---|---|
| Status | proposed |
| Date | 2026-12-09 |
| Answers | - |
| Supersedes | - |
| Source | - |

## Decision

Keep Preact and htm, vendored, with no build step; the design system is plain CSS custom properties; charts and the factory view are hand-written SVG. Revisit only if a screen needs something these cannot do.

## Why

The owner lifted the framework limit. What the new design needs (a board, a timeline, SVG diagrams, live updates) fits in about 17 KB with no build; a bundler or a component kit (React, Tailwind, shadcn) adds a build step to a plugin that is plain files, and a kit's defaults are what makes a page look generated.

## Consequences


