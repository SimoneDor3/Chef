# D-015: /chef:discover becomes /chef:explore, plus /chef:shape

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-09 |
| Answers | Q-008 |
| Supersedes | - |
| Source | owner, 2026-12-09 |

## Decision

/chef:explore starts exploring, /chef:shape starts shaping (refused while the checklist has an open point); /chef:approve moves a feature to settled, designed and shipped. /chef:discover stays one release as a signpost that says it is now /chef:explore and runs it, then is removed. chef.py follows the glossary: map becomes checklist, gap becomes a question raised during build, the topic commands go.

## Why

One word everywhere (D-007); the signpost keeps old notes and habits working for one release.

## Consequences


