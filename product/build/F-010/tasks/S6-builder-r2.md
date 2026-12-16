# Task: Builder, item S6, round 2

| Field | Value |
|---|---|
| Feature | F-010 |
| Item | S6 |
| Role | Builder |
| Agent | chef:builder |
| Model | opus |
| Step | BUILD |
| Round | 2 |
| Report | product\build\F-010\reports\S6-builder-r2.md |

## The item

- S6 The new words everywhere and the drift test - skills, agents, templates, README, `chef.py` help and messages and the dashboard in the glossary's words, then the test that keeps them (AC-003 dashboard labels, AC-018). Interface: `tests/test_words.py` reads every `_Avoid_:` word in `CHEF-GLOSSARY.md`, scans skills/, agents/, templates/, DESIGN.md, README.md, scripts/chef.py and the dashboard for whole words, fails naming file and word; allowed exceptions are a short list `(file, word, reason)` in the test itself.

## What to do

Make this item's failing tests pass with the smallest change that works. Use the stack's pattern skills; if the build breaks, its build fixer.

## Read

- product\build\F-010\plan.md (item S6)
- product\toolset.json (pattern skills, build fixer)
- the failing tests of this item (read only)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S6-findings-r1.md (input for this round)

## Do not read

- nothing is off limits for this role

## Report

Write `product\build\F-010\reports\S6-builder-r2.md`. First line: `Result: pass`, `Result: fail` or `Result: question`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `question`: you reached a point nobody decided. Stop at once; write the question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Never edit, add or delete a test file. A test you think is wrong: report `fail` and why.
- No feature beyond what the failing tests need.
- Write the report terse: facts, file paths, exact errors.
