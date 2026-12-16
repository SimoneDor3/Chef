# Task: Security reviewer, slice S3, round 3

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S3 |
| Role | Security reviewer |
| Agent | chef:security-reviewer |
| Model | opus |
| Step | REVIEW |
| Round | 3 |
| Report | product\build\F-010\reports\S3-security-reviewer-r3.md |

## The slice

- S3 Commands and stage rules - `/chef:explore`, `/chef:shape`, the `/chef:discover` signpost, settling and the no-screens path, `checklist` and `add-question` in place of `map` and `gap`, milestone or feature in every command (AC-004 to AC-010, AC-019). Interface: `chef.py checklist <mvp|F-NNN>` replaces `map`; `gap` removed, a question raised during build is `chef.py add-question --feature F-NNN`; `chef.py stage` refuses exploring to shaping while the checklist has an open point and lists them; `plan --approve` on a shaping feature settles it only when every item has criteria and `Screens:` is yes or no; settled with `Screens: no` goes to building on approval and the dashboard shows designing and designed as "not needed"; commands take `<milestone | feature>`, `mvp` the only milestone; new `skills/explore/` and `skills/shape/`; `skills/discover/SKILL.md` becomes the signpost: says it is now `/chef:explore` and runs it; `/chef:idea` "explore now" starts exploring only on a yes.

## What to do

Review the changes of this slice for defects in your field: what is wrong, where, why. Defects only, not missing abstractions.

## Read

- the changes: `git diff d57b20d923ef7ffb76a56d9e65cc05a42c080048..HEAD`
- product\build\F-010\plan.md (slice S3)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S3-findings-r2.md (input for this round)

## Do not read

- the builder's notes and reports: judge the changes, not the story about them

## Report

Write `product\build\F-010\reports\S3-security-reviewer-r3.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Change nothing; report only.
- Write the report terse: facts, file paths, exact errors.
