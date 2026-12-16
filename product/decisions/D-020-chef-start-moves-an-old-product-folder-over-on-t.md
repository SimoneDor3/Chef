# D-020: /chef:start moves an old product folder over, on the owner's yes

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-09 |
| Answers | Q-010 |
| Supersedes | - |
| Source | owner, 2026-12-09 |

## Decision

When /chef:start finds the old layout it shows what will change (stage values, maps/ to checklists/, topics.md rows to checklist points, one item per feature past shaping holding all its acceptance criteria), waits for the owner's yes, applies it in one commit and runs check. Until then every other Chef command stops and points to /chef:start. History (session notes, activity log, past build reports) is left as written.

## Why

Nothing changes without the owner seeing it; once per product; a half-moved folder cannot be worked on.

## Consequences


