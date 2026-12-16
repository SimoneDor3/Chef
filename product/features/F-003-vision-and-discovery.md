# F-003: Vision and discovery

| Field | Value |
|---|---|
| Label | MVP |
| Size | complex |
| Journeys | - |
| Decisions | - |

## Goal

The owner settles the vision and every point an item needs, one question at a time, with a discovery map and recorded decisions, before anything is built.

## Scope

- In: /chef:vision, /chef:discover, topics, questions, decisions, the discovery map, gap.
- Out: deciding scope during build.

## Items

### F-003.1 Vision and discovery

- **AC-001** Given the MVP or a complex feature with an open point in its map, when scope is approved, then `chef.py stage` refuses. Verified by `tests/`.
- **AC-002** Given a proposed decision, then a question is decided only once the owner accepts a decision that lists it under Answers. Verified by `tests/`.
- **AC-003** Accepted decisions are never edited, only superseded. Verified by `tests/`.
- **AC-004** Given an undecided point during build, when `chef.py gap` runs, then a blocking question is recorded, added to the map and the slice is paused. Verified by `tests/`.

## Open points

None.
