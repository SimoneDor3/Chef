# Task: Tester, slice S4

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S4 |
| Role | Tester |
| Agent | chef:tester |
| Model | sonnet |
| Step | TESTS |
| Round | 1 |
| Report | product\build\F-010\reports\S4-tester.md |

## The slice

- S4 Items while shaping and plan splits - `/chef:shape` writes the items into the feature file and the planner can split an item in a build plan (AC-012, AC-013). Interface: `templates/feature.md` has `## Items` with `### F-NNN.n Title` and the item's criteria under it; a split in `## Items` of a plan is `- F-NNN.na Title - ... (split of F-NNN.n, AC-xxx)`, `check` fails when a split's criteria are not exactly those of its item; the plan's approval approves the split; a change to criteria goes through `add-question --feature`.

## What to do

Write tests that fail until this slice works, from the acceptance criteria and the screens only: at least one per criterion, named after its AC id, against the interface the plan names. Run them: each must fail for the right reason. Use the stack's test tools.

## Read

- product\build\F-010\plan.md (slice S4)
- product\toolset.json (the test tools)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S4-note.md (input for this round)

## Do not read

- the builder's work: code written for this slice, its diff, the builder's notes and reports

## Report

Write `product\build\F-010\reports\S4-tester.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Write no product code.
- Test what the criteria say, not how it might be built.
- Write the report terse: facts, file paths, exact errors.
