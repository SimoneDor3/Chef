---
name: shape
description: Cut the MVP's features or one feature into items with the owner, each with its own acceptance criteria, and record whether a feature has screens. Refused while the checklist has an open point. Use when exploring is finished, or when an item still lacks acceptance criteria.
argument-hint: "<milestone | feature>"
---

# /chef:shape

Load the `chef` skill first. Target: $ARGUMENTS (default: what `chef.py next` suggests). `mvp` is the
only milestone; `<id>` below is `mvp` or the feature's id.

1. At `exploring`, run `chef.py stage <id> shaping`. It is refused while the checklist
   (`checklists/<id>.md`) has an open point: list each open point to the owner, name
   `/chef:explore <id>` as the next move and stop. Already at `shaping`: resume. At any other
   stage, say which command comes next and stop.
2. Read the feature file (for `mvp`: `mvp.md` and every feature labelled MVP), its checklist and the
   decisions it names. Fill its goal and scope.
3. Cut each feature into items with the owner, under `## Items` of its file, numbered within the
   feature: `### F-NNN.1 Title`, then its acceptance criteria as
   `- **AC-001** Given ..., when ..., then ...`. Every item needs at least one. A small feature is one
   item. Propose the cut, let the owner correct it. The build plan orders the items. An item that
   proves too big is split there, with the same criteria, not here.
4. Ask whether the feature has screens and write `yes` or `no` in its `Screens` row. With
   `Screens: no` it skips design: once settled, `/chef:approve` moves it to building.
5. A point nobody decided: never guess. `chef.py add-question`, put it on the checklist, and settle it
   with `/chef:explore <id>`.
6. `chef.py stage <id>` shows what is still missing. Then `check`, `dashboard`, session note, commit,
   next move: `/chef:approve <id>` when every check passes.
