# D-003: The full ECC for Chef's own builds

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-09 |
| Answers | Q-003 |
| Supersedes | - |
| Source | - |

## Decision

Chef's own builds use the full ECC from the catalogue: python-reviewer as the language reviewer, python-patterns and python-testing, build-error-resolver. ECC's hooks stay off, as for every product.

## Why

Chef stays on Python (D-002); the bundle has no Python reviewer, and ECC is already installed in this environment.

## Consequences


