# Task: Security reviewer, slice S1

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S1 |
| Role | Security reviewer |
| Agent | chef:security-reviewer |
| Model | opus |
| Step | REVIEW |
| Round | 1 |
| Report | product\build\F-010\reports\S1-security-reviewer.md |

## The slice

- S1 Chef's glossary - `CHEF-GLOSSARY.md` and `GLOSSARY-MAP.md` at the root, DESIGN.md changed first to the new words and linked to the glossary, the shared rules skill links it (AC-001, AC-002). Interface: one `## Term` heading per term of D-011, one or two sentences, then a line `_Avoid_: word, word`; milestone, release and backlog marked "coming with F-011"; S6's drift test reads only the `_Avoid_:` lines.

## What to do

Review the changes of this slice for defects in your field: what is wrong, where, why. Defects only, not missing abstractions.

## Read

- the changes: `git diff 5d2724d76c5b12eefbf92702537ca88ca7d23cdf..HEAD`
- product\build\F-010\plan.md (slice S1)
- product\features\F-010-one-vocabulary-for-chef.md

## Do not read

- the builder's notes and reports: judge the changes, not the story about them

## Report

Write `product\build\F-010\reports\S1-security-reviewer.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Change nothing; report only.
- Write the report terse: facts, file paths, exact errors.
