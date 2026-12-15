# F-005: Orchestrated build loop

| Field | Value |
|---|---|
| Label | MVP |
| Size | complex |
| Journeys | - |
| Decisions | - |

## Goal

Chef plans with the owner's approved crew and hands each task to a fresh agent with a handoff packet; tests come first, the builder never edits a test, and independent checkers review.

## Scope

- In: /chef:build, plan and crew gate, task handoff packets, guard, Chef's builder, tester and QA, ECC reviewers, Ponytail during Build.
- Out: running several builds at once.

## Items

### F-005.1 Orchestrated build loop

- **AC-001** Given a plan whose crew is not approved, when any step after PLAN is logged, then `chef.py log` refuses. Verified by `tests/`.
- **AC-002** Given a required role with no agent or model, when the plan is approved, then it refuses. Verified by `tests/`.
- **AC-003** When `chef.py task` runs, then it writes one handoff packet with what to read and not read, and logs the start. Verified by `tests/`.
- **AC-004** Given a test file changed since the slice's tests were committed, when `chef.py guard` runs, then it fails and later tasks refuse to start. Verified by `tests/`.

## Open points

None.
