# Build summary: F-010 One vocabulary for Chef

| Field | Value |
|---|---|
| Date | 2026-12-16 |
| Commit | 6633319 |

## What was built

- S1 **Glossary.** `CHEF-GLOSSARY.md` gives one word to each thing Chef names; `GLOSSARY-MAP.md` points other skills to it.
- S2 **New layout and the move-over.** New stages, `checklists/`, no topics, items inside the feature file. On an old product
  every command stops and sends the owner to `/chef:start`, which lists the changes and applies them in one commit on a yes.
  Chef's own folder has been moved (d57b20d).
- S3 **Commands and stage rules.** `/chef:explore` and `/chef:shape`; `/chef:discover` only points to the new name.
  Shaping is refused while a point is open; a feature without screens skips design.
- S4 **Items and splits.** Items have their own criteria. The planner may split one in the plan; the pieces together keep
  exactly its criteria, and the owner's yes approves the split. A changed split needs a new yes.
- S5 **Product glossary.** `chef.py add-term` writes the product's own words to `PRODUCT-GLOSSARY.md`.
- S6 **The new words everywhere.** 369 old words replaced; a test fails when one comes back. Old activity lines are
  read as before and never rewritten.

## Tests and reviews

- 639 tests: 631 pass. The other 8 failed on Windows before this feature and have nothing to do with it (lessons.md).
- Each item was checked by a tester, QA, security, simplicity and Python reviewers, in 1 to 3 rounds (retro.md). In
  later rounds only the checks the fixes needed were run again. Two medium points from S2 are still open, see below.
- The dashboard was opened in a real browser after S6's first round: four pages, no errors.
- **Not tried in a live session:** the conversations of `/chef:explore`, `/chef:shape`, `/chef:idea` and the
  `/chef:discover` pointer (AC-004, AC-007, AC-008, AC-010). Their texts were read and their commands run.

## Tokens

From `chef.py cost F-010`: 2,749,873. Tester 27%, builder 23%, security 18%, simplicity 10%, Python 10%, QA 9%.
The real total is higher: the planner, the extra reviewer and the builders of S1 to S3 were not counted.

## Shortcuts taken

- **Two medium points from S2's error reviews, not fixed.** (1) An old product folder already changed partly by hand (no `maps/`
  or `topics.md`, new stage names, no old question rows) is not recognised as old, so the move-over is never offered and its
  features read as having no criteria. (2) A damaged `build/<id>/items.json` reads as empty: the builder's test lock is lost
  without a message. This second one is older than this feature.
- Left for later, all low: the follow-up files in `reports/` (S2 to S6). The ones most worth doing: records added at the
  same instant can get the same id; piece ids with a typo pass `check` unseen.
- An MVP whose features all have no screens still goes through design.
- The plan's S3 line says `plan --approve` settles a feature. AC-005 and the code use `chef.py stage <feature> settled`.
- The installed plugin is still 0.6.2, without any of this, until a new version is released.
