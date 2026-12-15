# F-004: Design system and screens

| Field | Value |
|---|---|
| Label | MVP |
| Size | complex |
| Journeys | - |
| Decisions | - |

## Goal

The shared look is set first, then screens per journey, reviewed and approved by the owner in the browser.

## Scope

- In: /chef:design system and per item, screens with states, mockups as HTML, hallmark check.
- Out: a design tool of Chef's own.

## Items

### F-004.1 Design system and screens

- **AC-001** Given no approved design system, when an item is moved to `designed`, then it refuses. Verified by `tests/`.
- **AC-002** Given an item with screens, when it is moved to `designed`, then every screen of the item must be approved. Verified by `tests/`.

## Open points

None.
