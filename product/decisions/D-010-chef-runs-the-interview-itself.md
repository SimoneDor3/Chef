# D-010: Chef runs the interview itself

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-09 |
| Answers | - |
| Supersedes | - |
| Source | - |

## Decision

During Exploring, Chef calls mattpocock-skills:grilling for the interview and mattpocock-skills:domain-modeling for the words, in the same conversation, recording into Chef's own questions, decisions and glossary. The owner is not sent to /mattpocock-skills:grill-with-docs. Wayfinder stays the owner's command for a feature too big for one session.

## Why

One guided flow with no hand-off; grill-with-docs writes decisions as ADRs in docs/adr/, a second place for decisions beside decisions/; it is only those two skills joined, so nothing is lost.

## Consequences


