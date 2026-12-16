# Task: Tester, item S6, round 2

| Field | Value |
|---|---|
| Feature | F-010 |
| Item | S6 |
| Role | Tester |
| Agent | chef:tester |
| Model | sonnet |
| Step | VERIFY |
| Round | 2 |
| Report | product\build\F-010\reports\S6-tester-r2.md |

## The item

- S6 The new words everywhere and the drift test - skills, agents, templates, README, `chef.py` help and messages and the dashboard in the glossary's words, then the test that keeps them (AC-003 dashboard labels, AC-018). Interface: `tests/test_words.py` reads every `_Avoid_:` word in `CHEF-GLOSSARY.md`, scans skills/, agents/, templates/, DESIGN.md, README.md, scripts/chef.py and the dashboard for whole words, fails naming file and word; allowed exceptions are a short list `(file, word, reason)` in the test itself.

## What to do

Run every test. Then add tests for the awkward cases the acceptance criteria allow: empty, wrong, too much, twice, at once, without access. Report every failure.

## Read

- product\build\F-010\plan.md (item S6)
- product\toolset.json (the test tools)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S6-findings-r1.md (input for this round)

## Do not read

- the builder's work: code written for this item, its diff, the builder's notes and reports

## Report

Write `product\build\F-010\reports\S6-tester-r2.md`. First line: `Result: pass`, `Result: fail` or `Result: question`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `question`: you reached a point nobody decided. Stop at once; write the question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Write no product code.
- Test what the criteria say, not how it might be built.
- Write the report terse: facts, file paths, exact errors.
