# F-006: Tokens and learning

| Field | Value |
|---|---|
| Label | MVP |
| Size | complex |
| Journeys | - |
| Decisions | - |

## Goal

Every agent's tokens are logged; each build ends with a retro of facts and lessons that the next plan reads.

## Scope

- In: --tokens on log, chef.py cost, retro, lesson (and --about chef), lessons.md read by every plan.
- Out: automatic changes to Chef's own rules.

## Items

### F-006.1 Tokens and learning

- **AC-001** Given agents logged with tokens, when `chef.py cost` runs, then it shows tokens by role, slice, agent and model. Verified by `tests/`.
- **AC-002** When `chef.py retro` runs at DONE, then `build/<item>/retro.md` holds what each checker caught, gaps, rounds, tokens and trials. Verified by `tests/`.
- **AC-003** When `chef.py lesson` runs, then the lesson is added to `lessons.md`; with `--about chef` it is a proposal for the owner. Verified by `tests/`.

## Open points

None.
