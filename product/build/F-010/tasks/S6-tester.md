# Task: Tester, slice S6

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S6 |
| Role | Tester |
| Agent | chef:tester |
| Model | sonnet |
| Step | TESTS |
| Round | 1 |
| Report | product\build\F-010\reports\S6-tester.md |

## The slice

- S6 The new words everywhere and the drift test - skills, agents, templates, README, `chef.py` help and messages and the dashboard in the glossary's words, then the test that keeps them (AC-003 dashboard labels, AC-018). Interface: `tests/test_words.py` reads every `_Avoid_:` word in `CHEF-GLOSSARY.md`, scans skills/, agents/, templates/, DESIGN.md, README.md, scripts/chef.py and the dashboard for whole words, fails naming file and word; allowed exceptions are a short list `(file, word, reason)` in the test itself.

## What to do

Write tests that fail until this slice works, from the acceptance criteria and the screens only: at least one per criterion, named after its AC id, against the interface the plan names. Run them: each must fail for the right reason. Use the stack's test tools.

## Read

- product\build\F-010\plan.md (slice S6)
- product\toolset.json (the test tools)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S6-note.md (input for this round)

## Do not read

- the builder's work: code written for this slice, its diff, the builder's notes and reports

## Report

Write `product\build\F-010\reports\S6-tester.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Write no product code.
- Test what the criteria say, not how it might be built.
- Write the report terse: facts, file paths, exact errors.
