# Task: {{TASK}}

| Field | Value |
|---|---|
| {{KEY}} | {{TARGET}} |
| Item | {{ITEM}} |
| Role | {{ROLE}} |
| Agent | {{AGENT}} |
| Model | {{MODEL}} |
| Step | {{PHASE}} |
| Round | {{ROUND}} |
| Report | {{REPORT}} |

## The item

{{ITEM_LINE}}

## What to do

{{DO}}

## Read

{{READ}}

## Do not read

{{NOT}}

## Report

Write `{{REPORT}}`. First line: `Result: pass`, `Result: fail` or `Result: question`. Then the findings,
one line each: what, where (file:line, or the screen and step), why. Facts only, no recap.

- `question`: you reached a point nobody decided. Stop at once; write the question and why it blocks.

## Rules

- Only this task: change nothing it does not name.
{{RULES}}
