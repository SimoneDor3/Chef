# Task: QA, slice S1

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S1 |
| Role | QA |
| Agent | chef:qa |
| Model | sonnet |
| Step | VERIFY |
| Round | 1 |
| Report | product\build\F-010\reports\S1-qa.md |

## The slice

- S1 Chef's glossary - `CHEF-GLOSSARY.md` and `GLOSSARY-MAP.md` at the root, DESIGN.md changed first to the new words and linked to the glossary, the shared rules skill links it (AC-001, AC-002). Interface: one `## Term` heading per term of D-011, one or two sentences, then a line `_Avoid_: word, word`; milestone, release and backlog marked "coming with F-011"; S6's drift test reads only the `_Avoid_:` lines.

## What to do

Run the product and check every acceptance criterion of this slice as its user would, start to end. Screens: compare each state (default, empty, loading, error) with its approved mockup. For every criterion give the steps, what you saw, and evidence (a screenshot path or the output).

## Read

- product\toolset.json (how to run the product)
- product\features\F-010-one-vocabulary-for-chef.md

## Do not read

- the source code, the diff, the tests, and every note or report from the builder and the tester

## Report

Write `product\build\F-010\reports\S1-qa.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Use the product only as its user would: no source code, no diff, no test code.
- Change nothing; report only.
- Write the report terse: facts, file paths, exact errors.
