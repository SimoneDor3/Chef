# Task: Security reviewer, item S6, round 2

| Field | Value |
|---|---|
| Feature | F-010 |
| Item | S6 |
| Role | Security reviewer |
| Agent | chef:security-reviewer |
| Model | opus |
| Step | REVIEW |
| Round | 2 |
| Report | product\build\F-010\reports\S6-security-reviewer-r2.md |

## The item

- S6 The new words everywhere and the drift test - skills, agents, templates, README, `chef.py` help and messages and the dashboard in the glossary's words, then the test that keeps them (AC-003 dashboard labels, AC-018). Interface: `tests/test_words.py` reads every `_Avoid_:` word in `CHEF-GLOSSARY.md`, scans skills/, agents/, templates/, DESIGN.md, README.md, scripts/chef.py and the dashboard for whole words, fails naming file and word; allowed exceptions are a short list `(file, word, reason)` in the test itself.

## What to do

Review the changes of this item for defects in your field: what is wrong, where, why. Defects only, not missing abstractions.

## Read

- the changes: `git diff 7c1483e5c6571bd0b1e17efbbbb983c06e125152..HEAD`
- product\build\F-010\plan.md (item S6)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S6-findings-r1.md (input for this round)

## Do not read

- the builder's notes and reports: judge the changes, not the story about them

## Report

Write `product\build\F-010\reports\S6-security-reviewer-r2.md`. First line: `Result: pass`, `Result: fail` or `Result: question`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `question`: you reached a point nobody decided. Stop at once; write the question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Change nothing; report only.
- Write the report terse: facts, file paths, exact errors.
