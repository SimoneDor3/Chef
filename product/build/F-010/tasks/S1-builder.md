# Task: Builder, slice S1

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S1 |
| Role | Builder |
| Agent | chef:builder |
| Model | opus |
| Step | BUILD |
| Round | 1 |
| Report | product\build\F-010\reports\S1-builder.md |

## The slice

- S1 Chef's glossary - `CHEF-GLOSSARY.md` and `GLOSSARY-MAP.md` at the root, DESIGN.md changed first to the new words and linked to the glossary, the shared rules skill links it (AC-001, AC-002). Interface: one `## Term` heading per term of D-011, one or two sentences, then a line `_Avoid_: word, word`; milestone, release and backlog marked "coming with F-011"; S6's drift test reads only the `_Avoid_:` lines.

## What to do

Make this slice's failing tests pass with the smallest change that works. Use the stack's pattern skills; if the build breaks, its build fixer.

## Read

- product\build\F-010\plan.md (slice S1)
- product\toolset.json (pattern skills, build fixer)
- the failing tests of this slice (read only)
- product\features\F-010-one-vocabulary-for-chef.md

## Do not read

- nothing is off limits for this role

## Report

Write `product\build\F-010\reports\S1-builder.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Never edit, add or delete a test file. A test you think is wrong: report `fail` and why.
- No feature beyond what the failing tests need.
- Write the report terse: facts, file paths, exact errors.
