# F-008: Bundled tools and the catalogue

| Field | Value |
|---|---|
| Label | MVP |
| Size | complex |
| Journeys | - |
| Decisions | - |

## Goal

Chef comes with its agents and pinned plugins, offers optional tools by category, and installs anything only on the owner's yes.

## Scope

- In: pinned plugins in marketplace.json and plugin.json, the ECC copies, catalogue.json, /chef:skills and the skills.sh search.
- Out: installing anything without the owner's yes.

## Items

### F-008.1 Bundled tools and the catalogue

- **AC-001** When `chef.py deps` runs, then each missing bundled plugin is listed with how to install it and the fallback. Verified by `tests/`.
- **AC-002** When `chef.py skills` runs, then the catalogue is listed by category with what is installed, and unknown ECC names are flagged. Verified by `tests/`.

## Open points

None.
