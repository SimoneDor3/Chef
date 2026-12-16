# D-026: The move-over converts a running build

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-10 |
| Answers | Q-017 |
| Supersedes | - |
| Source | owner, 2026-12-10 |

## Decision

When /chef:start moves a product with a build in progress, in build/<feature>/ the Slices heading of plan.md becomes Items and slices.json becomes items.json; ids (S1, S2) stay as they are inside that build; packets and reports are left as history. Refines D-020.

## Why

No dead end: the new Chef blocks other commands until the move, and F-010's own build is in this case.

## Consequences


