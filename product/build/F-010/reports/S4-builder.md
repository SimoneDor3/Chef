Result: pass

Files changed: DESIGN.md, scripts/chef.py, agents/planner.md, templates/build-plan.md, skills/shape/SKILL.md, skills/explore/SKILL.md. No test file, no dependency.

Commands:
- `python -m unittest tests.test_s4_items`: 44 / 44 pass.
- `python -m unittest discover -s tests`: 378 / 386 pass; the 8 left are exactly the Windows baseline of S4-note.md.
- `problems()` read on Chef's own product folder, without the separation rule: 0 problems. The F-010 plan with S1..S6 still reads as before.

What was built (scripts/chef.py):
- `feature_items`: items and criteria of a feature file; `check` reports an item numbered in another feature or a number used twice.
- `plan_lines` and `SLICE_ID`: `F-001.1a` is an id of its own; S1, S0.3, 2 unchanged. `plan_slices` still returns id and title.
- `split_problems` / `split_checks`: pieces together name exactly the item's criteria. Used by `check`, `plan`, `plan --approve`, the owner's-turn check, the shipped gate and the dashboard's plan checks. Nothing shows when a plan has no split.
- `task --role Planner --item X` refuses an id the plan does not list.
- Shaping with no points: `checklists/F-001.md has at least one point (chef.py checklist F-001)`. Same text for a missing file, because tests/test_s3_r3.py asks for the same words in both cases.
- The planner's packet: order the items, propose a split, never change criteria.

For the reviewers:
- A split changed after the owner's yes does not take the approval back (only a crew change does, as today). `check` and the shipped gate catch wrong criteria, not a new correct split. DESIGN.md does not settle this; no test asks for it.
- A plan that lists an item whole and also in pieces passes; the criteria do not forbid it.
- A wrong split after approval does not stop `task` or `log`, so the other items go on (D-028, A criteria change during build pauses only its item).
- `log --item` and `guard --item` still accept an id the plan does not list (`log` also takes `2/5`).
- skills/build/SKILL.md still says the planner "fills the slices (`- S1 Title`...)"; not named in this slice, left for S6.
