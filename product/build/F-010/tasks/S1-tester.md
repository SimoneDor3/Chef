# Task: Tester, slice S1

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S1 |
| Role | Tester |
| Agent | chef:tester |
| Model | sonnet |
| Step | TESTS |
| Round | 1 |
| Report | product\build\F-010\reports\S1-tester.md |

## The slice

- S1 Chef's glossary - `CHEF-GLOSSARY.md` and `GLOSSARY-MAP.md` at the root, DESIGN.md changed first to the new words and linked to the glossary, the shared rules skill links it (AC-001, AC-002). Interface: one `## Term` heading per term of D-011, one or two sentences, then a line `_Avoid_: word, word`; milestone, release and backlog marked "coming with F-011"; S6's drift test reads only the `_Avoid_:` lines.

## What to do

Write tests that fail until this slice works, from the acceptance criteria and the screens only: at least one per criterion, named after its AC id, against the interface the plan names. Run them: each must fail for the right reason. Use the stack's test tools.

## Read

- product\build\F-010\plan.md (slice S1)
- product\toolset.json (the test tools)
- product\features\F-010-one-vocabulary-for-chef.md

## Do not read

- the builder's work: code written for this slice, its diff, the builder's notes and reports

## Report

Write `product\build\F-010\reports\S1-tester.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Write no product code.
- Test what the criteria say, not how it might be built.
- Write the report terse: facts, file paths, exact errors.
