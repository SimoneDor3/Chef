# D-014: Items are written while shaping; the planner orders them and may propose a split

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-09 |
| Answers | Q-013 |
| Supersedes | - |
| Source | owner, 2026-12-09 |

## Decision

Items, each with its acceptance criteria, are written while shaping, with the owner. At build the planner orders them, picks the crew, names the risks and adds the technical plan to each item. It may propose splitting an item that is too big (same acceptance criteria) in the plan, which the owner approves. It never adds, drops or changes acceptance criteria: that is an open question that sends the feature back to exploring. A small feature is one item.

## Why

Owner's choice: build adds the how, never the what; the plan already waits for the owner's yes, so a split is approved there.

## Consequences


