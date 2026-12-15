# Task: Tester, slice S2, round 2

| Field | Value |
|---|---|
| Item | F-010 |
| Slice | S2 |
| Role | Tester |
| Agent | chef:tester |
| Model | sonnet |
| Step | TESTS |
| Round | 2 |
| Report | product\build\F-010\reports\S2-tester-r2.md |

## The slice

- S2 New stored layout and the move-over - stages, checklists, no topics, questions and screens with `Milestone:`/`Feature:`, items in feature files and builds, the old-layout guard and the move-over, in one slice so the build never runs on a half-changed layout (AC-003 stored values, AC-011, AC-015, AC-016, AC-017, AC-020, AC-021). Interface: `STAGES = [idea, exploring, shaping, settled, designing, designed, building, shipped]` (scripts/chef.py:57); checklist path `checklists/<mvp|F-NNN>.md` (replaces maps/, scripts/chef.py:351); `topics.md`, `add-topic`, `topic` and the topic checks removed (scripts/chef.py:274, :1228-1237, :1317-1327, :1367-1382); question and screen templates and `add-question --milestone mvp | --feature F-NNN` store `Milestone:`/`Feature:`, never `Item:` or `Topic:`; feature criteria read under `## Items` with `### F-NNN.n Title` sections; build plan section `## Items` and `build/<item>/items.json` (scripts/chef.py:605-619, :1778), item ids inside a running build stay S1, S2 (D-026); `gap` keeps its name until S3 but writes a question with `Feature:` and checks for `settled` or later (scripts/chef.py:415-425); `old_layout(p)` true when `maps/` or `topics.md` exists, an old stage value is stored, a question has `Item:`/`Topic:`, or a build has `slices.json`, and then every command but `move-over` and `start` stops with "Run /chef:start"; `chef.py move-over` lists every change and writes nothing, `chef.py move-over --yes` applies them in one git commit (D-020, D-025, D-026, D-027 mapping) and leaves sessions, the activity log and reports alone; after the move `next` proposes the sorting interview on the MVP; `/chef:vision` (init) creates `checklists/`. Ends with `move-over` shown on Chef's own folder and applied only on the owner's yes.

## What to do

Write tests that fail until this slice works, from the acceptance criteria and the screens only: at least one per criterion, named after its AC id, against the interface the plan names. Run them: each must fail for the right reason. Use the stack's test tools.

## Read

- product\build\F-010\plan.md (slice S2)
- product\toolset.json (the test tools)
- product\features\F-010-one-vocabulary-for-chef.md
- product/build/F-010/reports/S2-tester-tests.md (input for this round)

## Do not read

- the builder's work: code written for this slice, its diff, the builder's notes and reports

## Report

Write `product\build\F-010\reports\S2-tester-r2.md`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
- Write no product code.
- Test what the criteria say, not how it might be built.
- Write the report terse: facts, file paths, exact errors.
