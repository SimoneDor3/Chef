# F-002: Product folder and stages

| Field | Value |
|---|---|
| Label | MVP |
| Size | complex |
| Journeys | - |
| Decisions | - |

## Goal

The product lives in small markdown files, and each item moves through the seven stages only when chef.py's checks pass and the owner approves.

## Scope

- In: product.json, stages, approve, reopen, drop, check (files, links, the separation).
- Out: editing stages by hand.

## Items

### F-002.1 Product folder and stages

- **AC-001** Given an item, when a stage move is asked, then `chef.py stage` makes it only one step at a time and refuses with the missing checks listed. Verified by `tests/`.
- **AC-002** Given a locked stage and a reason, when `reopen` runs, then the item goes back one step only. Verified by `tests/`.
- **AC-003** Given a later idea the owner turns down, when `drop` runs, then it leaves the stages and its file and id stay. Verified by `tests/`.
- **AC-004** Given Chef's files, when `check` runs for a product outside Chef, then it fails if any Chef file mentions that product. Verified by `tests/`.
- **AC-005** IDs (Q-, D-, F-) are never changed or reused. Verified by `tests/`.

## Open points

None.
