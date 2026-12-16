# F-001: Start a session: new, adopt or continue

| Field | Value |
|---|---|
| Label | MVP |
| Size | complex |
| Journeys | - |
| Decisions | - |

## Goal

Every session starts with /chef:start, which looks at the repository, recommends new, adopt or continue, and runs it.

## Scope

- In: detect, scan, deps, settings, init (and --keep), adopt; /chef:start and its three options.
- Out: hosting, team accounts.

## Items

### F-001.1 Start a session: new, adopt or continue

- **AC-001** Given a repository with no product folder and no code, when `chef.py detect` runs, then it answers `new`. Verified by `tests/`.
- **AC-002** Given source files and no product folder, when `detect` runs, then it answers `adopt`; given a product folder, `continue`. Verified by `tests/`.
- **AC-003** Given a product folder that holds a product, when `init` runs, then it refuses and never overwrites it. Verified by `tests/`.
- **AC-004** Given a vision filled in, `toolset.json` and one MVP feature, when `adopt --reason` runs, then the MVP is `shipped` and the reason and date are kept; otherwise it refuses and lists what is missing. Verified by `tests/`.
- **AC-005** When `settings` runs, then Chef's settings are merged into `.claude/settings.json`, never overwritten. Verified by `tests/`.

## Open points

None.
