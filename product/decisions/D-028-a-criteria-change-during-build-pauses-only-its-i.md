# D-028: A criteria change during build pauses only its item

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-15 |
| Answers | Q-019 |
| Supersedes | - |
| Source | owner, 2026-12-15 |

## Decision

When acceptance criteria must change during a build, that is an open question for the owner: the feature stays at building and only the affected item pauses until it is settled, like every other question found during build. The owner can still send the whole feature back with reopen. Replaces the part of D-014 that sent the feature back to exploring.

## Why

One rule for every question found during a build; finished work is not put on hold over one criterion.

## Consequences


