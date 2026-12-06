# Task: {{TASK}}

| Field | Value |
|---|---|
| Item | {{ITEM}} |
| Slice | {{SLICE}} |
| Role | {{ROLE}} |
| Agent | {{AGENT}} |
| Model | {{MODEL}} |
| Step | {{PHASE}} |
| Round | {{ROUND}} |
| Report | {{REPORT}} |

## The slice

{{SLICE_LINE}}

## What to do

{{DO}}

## Read

{{READ}}

## Do not read

{{NOT}}

## Report

Write `{{REPORT}}`. First line: `Result: pass`, `Result: fail` or `Result: gap`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `gap`: you reached a point nobody decided. Stop at once; write it as a question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
{{RULES}}
