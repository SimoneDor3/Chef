# Task: Tester, slice S5

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S5 |
| Role | Tester |
| Agent | chef:tester |
| Model | sonnet |
| Step | TESTS |
| Round | 1 |
| Report | product\build\F-010\reports\S5-tester.md |

## The slice

- S5 The product's own glossary - terms agreed while exploring a product go to its `PRODUCT-GLOSSARY.md`, with a `GLOSSARY-MAP.md` pointing to it (AC-014). Interface: `chef.py add-term <term> "<definition>" [--avoid w1,w2]` writes the term in S1's format at the product's root and creates the map if missing; `/chef:explore` calls it.

## What to do

Write tests that fail until this slice works, from the acceptance criteria and the screens only: at least one per criterion, named after its AC id, against the interface the plan names. Run them: each must fail for the right reason. Use the stack's test tools.

## Read

- product\build\F-010\plan.md (slice S5)
- product\toolset.json (the test tools)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S5-note.md (input for this round)

## Do not read

- the builder's work: code written for this slice, its diff, the builder's notes and reports

## Report

Write `product\build\F-010\reports\S5-tester.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Write no product code.
- Test what the criteria say, not how it might be built.
- Write the report terse: facts, file paths, exact errors.
