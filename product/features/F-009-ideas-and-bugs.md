# F-009: Ideas and bugs

| Field | Value |
|---|---|
| Label | MVP |
| Size | complex |
| Journeys | - |
| Decisions | - |

## Goal

A new idea becomes a later feature in the inbox; a bug takes the short path to a fix unless it changes decided behaviour.

## Scope

- In: /chef:idea, /chef:bug.
- Out: a full issue tracker.

## Items

### F-009.1 Ideas and bugs

- **AC-001** Given a new idea, when `/chef:idea` runs, then it is recorded as a later feature at stage `idea`. Verified by `tests/`.
- **AC-002** Given a bug whose fix changes decided behaviour, when `/chef:bug` runs, then it becomes an idea instead of a fix. Verified by `tests/`.

## Open points

None.
