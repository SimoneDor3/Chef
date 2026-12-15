# F-007: Live dashboard

| Field | Value |
|---|---|
| Label | MVP |
| Size | complex |
| Journeys | - |
| Decisions | - |

## Goal

A local page shows what waits on the owner, how the build is going, what the product is and what was decided, updating as it happens.

## Scope

- In: chef.py serve and dashboard, Inbox, Build with the live map, Product, Decisions, Activity, themes.
- Out: hosting, progress bars or scores.

## Items

### F-007.1 Live dashboard

- **AC-001** When `chef.py serve` runs, then the page on localhost updates as product files or activity change, keeping focus and scroll. Verified by `tests/`.
- **AC-002** When `chef.py dashboard` runs, then a static snapshot is written that loads nothing from the network. Verified by `tests/`.
- **AC-003** Given cards waiting on the owner, then the Inbox lists only them and the nav badge counts only them. Verified by `tests/`.

## Open points

None.
