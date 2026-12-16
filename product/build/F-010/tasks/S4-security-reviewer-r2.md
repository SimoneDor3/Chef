# Task: Security reviewer, slice S4, round 2

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S4 |
| Role | Security reviewer |
| Agent | chef:security-reviewer |
| Model | opus |
| Step | REVIEW |
| Round | 2 |
| Report | product\build\F-010\reports\S4-security-reviewer-r2.md |

## The slice

- S4 Items while shaping and plan splits - `/chef:shape` writes the items into the feature file and the planner can split an item in a build plan (AC-012, AC-013). Interface: `templates/feature.md` has `## Items` with `### F-NNN.n Title` and the item's criteria under it; a split in `## Items` of a plan is `- F-NNN.na Title - ... (split of F-NNN.n, AC-xxx)`, `check` fails when a split's criteria are not exactly those of its item; the plan's approval approves the split; a change to criteria goes through `add-question --feature`.

## What to do

Review the changes of this slice for defects in your field: what is wrong, where, why. Defects only, not missing abstractions.

## Read

- the changes: `git diff 840c63fa23372644c93779dd134a5d0a87d04dec..HEAD`
- product\build\F-010\plan.md (slice S4)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S4-findings-r1.md (input for this round)

## Do not read

- the builder's notes and reports: judge the changes, not the story about them

## Report

Write `product\build\F-010\reports\S4-security-reviewer-r2.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Change nothing; report only.
- Write the report terse: facts, file paths, exact errors.
