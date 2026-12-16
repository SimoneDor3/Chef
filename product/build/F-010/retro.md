# Retro: F-010

| Field | Value |
|---|---|
| Date | 2026-12-16 |

Written by `chef.py retro` from the activity log. The facts are not edited; Chef adds the lessons.

## What the checkers caught

- Code reviewer: 2 problems
  - S2: Simplicity review: topics marked later lose their to-sort mark in the move
  - S2: Simplicity: about 45 lines could go; the old-folder block also stops deps
- Extra reviewer: 2 problems
  - S2: Silent failures: the rollback can claim success when git reset failed, and three more
  - S2: Silent failures: all ten fixed; 2 medium, 4 low new
- Language reviewer: 2 problems
  - S3: Python review: next can still propose design for a feature with no screens; a missing checklist lets shaping start
  - S3: Python review: stage and next disagree on an empty checklist; small leftovers
- QA: 1 problem
  - S6: An MVP at shaping is sent to /chef:explore instead of /chef:shape
- Security reviewer: 5 problems
  - S2: Security: the move-over can lose files git ignores (2 medium, 2 low)
  - S3: Security: a question found during build can fail to pause its item, or to block shipping (2 medium)
  - S3: Security: a question on an MVP feature still does not block the MVP's shipping (1 medium, 1 low)
  - S4: A split changed after the owner's yes needs no new yes
  - S5: Both fixes hold, but a term inside a hidden comment is still taken for the real one
- Tester: 3 problems
  - S2: Verified: 2 edge cases fail (empty title, question naming a feature that does not exist)
  - S3: Three tests corrected; one real failure: a mistyped item id pauses nothing
  - S3: All findings hold; one far-fetched case crashes (a folder named like a checklist)

## Questions that reached build

- Q-015 What is the one word for 'the MVP or a feature' (the thing with a stage, a build folder and screens), and is the stored Item: field renamed? (building, decided)
- Q-016 When /chef:start moves a feature that already has numbered item sections (### F-010.1), are they kept? (building, decided)
- Q-017 What does /chef:start do with a product whose build is in progress? (building, decided)
- Q-018 When topics go away, where do topics labelled later and their questions go, and what does a question tied to no feature store? (building, decided)
- Q-019 When acceptance criteria must change during a build, does the feature stay at building while the owner settles it, or go back to exploring? (build S4, decided)

## Rounds

- S1: 1
- S2: 3
- S3: 3
- S4: 2
- S5: 3
- S6: 2

## Tokens by role

Total 2,749,873.
- Tester: 743,932 (27%)
- Builder: 646,284 (23%)
- Security reviewer: 515,782 (18%)
- Code reviewer: 292,685 (10%)
- Language reviewer: 287,475 (10%)
- QA: 263,715 (9%)

## Trials: keep or drop

- caveman (terse output for worker agents): keep for now. The checkers' reports stayed short and usable, but no item was built without it, so there is no number to compare with.

## Lessons

A few lines, in plain words. Add each with `chef.py lesson "..." --feature F-010`; one about Chef
itself with `--about chef`.

- The token total is too low: the planner, the extra reviewer, and the builders of S1 to S3 were not counted.
- Checking in rounds paid off: the checks found 2 ways for the move-over to lose files, 2 ways for a question to
  block nothing, a split nobody approved, and 3 ways for a glossary update to delete the owner's text.
- S6, a rename across about 40 files, cost 42% of the counted tokens, because every checker read the whole change.
