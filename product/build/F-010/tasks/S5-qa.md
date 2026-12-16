# Task: QA, slice S5

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S5 |
| Role | QA |
| Agent | chef:qa |
| Model | sonnet |
| Step | VERIFY |
| Round | 1 |
| Report | product\build\F-010\reports\S5-qa.md |

## The slice

- S5 The product's own glossary - terms agreed while exploring a product go to its `PRODUCT-GLOSSARY.md`, with a `GLOSSARY-MAP.md` pointing to it (AC-014). Interface: `chef.py add-term <term> "<definition>" [--avoid w1,w2]` writes the term in S1's format at the product's root and creates the map if missing; `/chef:explore` calls it.

## What to do

Run the product and check every acceptance criterion of this slice as its user would, start to end. Screens: compare each state (default, empty, loading, error) with its approved mockup. For every criterion give the steps, what you saw, and evidence (a screenshot path or the output).

## Read

- product\toolset.json (how to run the product)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S5-note.md (input for this round)

## Do not read

- the source code, the diff, the tests, and every note or report from the builder and the tester

## Report

Write `product\build\F-010\reports\S5-qa.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Use the product only as its user would: no source code, no diff, no test code.
- Change nothing; report only.
- Write the report terse: facts, file paths, exact errors.
