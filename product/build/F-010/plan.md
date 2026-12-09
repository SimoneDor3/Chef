# Build plan: F-010

## Slices

TODO: small slices in order, each one checkable on its own. One line each, an id then a title:
`- S1 Export button - what it does`.

## Risks

TODO

## Crew

Who builds F-010, on which model, and why. The owner approves this crew with the plan; a change
to it after approval needs a new yes.

| Role | Agent | Model | Why |
|---|---|---|---|
| Planner | chef:planner | - | plans the slices and settles disagreements |
| Tester | chef:tester | - | writes the tests from the acceptance criteria, never sees the code being built |
| Builder | chef:builder | - | writes the code, never edits a test |
| QA | chef:qa | - | uses the running product as its user would, never sees the code |
| Security reviewer | chef:security-reviewer | - | checks every slice for security problems |
| Code reviewer | ponytail-review | - | checks the code stays simple |
| Language reviewer | python-reviewer | - | checks the code fits the language and framework |
