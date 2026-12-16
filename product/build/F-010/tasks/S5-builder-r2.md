# Task: Builder, slice S5, round 2

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S5 |
| Role | Builder |
| Agent | chef:builder |
| Model | opus |
| Step | BUILD |
| Round | 2 |
| Report | product\build\F-010\reports\S5-builder-r2.md |

## The slice

- S5 The product's own glossary - terms agreed while exploring a product go to its `PRODUCT-GLOSSARY.md`, with a `GLOSSARY-MAP.md` pointing to it (AC-014). Interface: `chef.py add-term <term> "<definition>" [--avoid w1,w2]` writes the term in S1's format at the product's root and creates the map if missing; `/chef:explore` calls it.

## What to do

Make this slice's failing tests pass with the smallest change that works. Use the stack's pattern skills; if the build breaks, its build fixer.

## Read

- product\build\F-010\plan.md (slice S5)
- product\toolset.json (pattern skills, build fixer)
- the failing tests of this slice (read only)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S5-findings-r1.md (input for this round)

## Do not read

- nothing is off limits for this role

## Report

Write `product\build\F-010\reports\S5-builder-r2.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Never edit, add or delete a test file. A test you think is wrong: report `fail` and why.
- No feature beyond what the failing tests need.
- Write the report terse: facts, file paths, exact errors.
