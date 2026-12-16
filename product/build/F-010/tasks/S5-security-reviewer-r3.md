# Task: Security reviewer, slice S5, round 3

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S5 |
| Role | Security reviewer |
| Agent | chef:security-reviewer |
| Model | opus |
| Step | REVIEW |
| Round | 3 |
| Report | product\build\F-010\reports\S5-security-reviewer-r3.md |

## The slice

- S5 The product's own glossary - terms agreed while exploring a product go to its `PRODUCT-GLOSSARY.md`, with a `GLOSSARY-MAP.md` pointing to it (AC-014). Interface: `chef.py add-term <term> "<definition>" [--avoid w1,w2]` writes the term in S1's format at the product's root and creates the map if missing; `/chef:explore` calls it.

## What to do

Review the changes of this slice for defects in your field: what is wrong, where, why. Defects only, not missing abstractions.

## Read

- the changes: `git diff 08d3d9528c317a14c25f575d566af29ab70ed14a..HEAD`
- product\build\F-010\plan.md (slice S5)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S5-findings-r2.md (input for this round)

## Do not read

- the builder's notes and reports: judge the changes, not the story about them

## Report

Write `product\build\F-010\reports\S5-security-reviewer-r3.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Change nothing; report only.
- Write the report terse: facts, file paths, exact errors.
