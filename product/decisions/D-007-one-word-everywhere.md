# D-007: One word everywhere

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-09 |
| Answers | Q-004 |
| Supersedes | - |
| Source | owner, 2026-12-09 |

## Decision

Every term Chef uses has one word, the glossary's, used alike in stored ids, commands, files, docs, agent prompts and dashboard labels. No separate internal names.

## Why

Two sets of words (discovering vs Exploring) is the problem F-010 exists to fix; a move-over step in chef.py is cheaper than keeping two vocabularies in agents and docs.

## Consequences


