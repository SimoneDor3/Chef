# D-021: A test keeps Chef's words from drifting

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-09 |
| Answers | Q-011 |
| Supersedes | - |
| Source | owner, 2026-12-09 |

## Decision

Each term in CHEF-GLOSSARY.md lists the words it replaces under _Avoid_. A unit test in Chef's repository reads them and fails if one appears, as a whole word, in what Chef ships: skills, agents, templates, DESIGN.md, README, chef.py, the dashboard. History (session notes, past reports) is skipped; a short list of allowed exceptions starts with GLOSSARY-MAP.md and the /chef:discover signpost. The same check for products' own glossaries is a later idea.

## Why

The tests run before every commit, so drift is caught without anyone remembering; review alone is how discovering vs Exploring happened.

## Consequences


