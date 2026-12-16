# Task: QA, item S6, round 2

| Field | Value |
|---|---|
| Feature | F-010 |
| Item | S6 |
| Role | QA |
| Agent | chef:qa |
| Model | sonnet |
| Step | VERIFY |
| Round | 2 |
| Report | product\build\F-010\reports\S6-qa-r2.md |

## The item

- S6 The new words everywhere and the drift test - skills, agents, templates, README, `chef.py` help and messages and the dashboard in the glossary's words, then the test that keeps them (AC-003 dashboard labels, AC-018). Interface: `tests/test_words.py` reads every `_Avoid_:` word in `CHEF-GLOSSARY.md`, scans skills/, agents/, templates/, DESIGN.md, README.md, scripts/chef.py and the dashboard for whole words, fails naming file and word; allowed exceptions are a short list `(file, word, reason)` in the test itself.

## What to do

Run the product and check every acceptance criterion of this item as its user would, start to end. Screens: compare each state (default, empty, loading, error) with its approved mockup. For every criterion give the steps, what you saw, and evidence (a screenshot path or the output).

## Read

- product\toolset.json (how to run the product)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S6-findings-r1.md (input for this round)

## Do not read

- the source code, the diff, the tests, and every note or report from the builder and the tester

## Report

Write `product\build\F-010\reports\S6-qa-r2.md`. First line: `Result: pass`, `Result: fail` or `Result: question`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `question`: you reached a point nobody decided. Stop at once; write the question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Use the product only as its user would: no source code, no diff, no test code.
- Change nothing; report only.
- Write the report terse: facts, file paths, exact errors.
