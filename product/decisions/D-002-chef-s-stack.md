# D-002: Chef's stack

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-09 |
| Answers | - |
| Supersedes | - |
| Source | - |

## Decision

Python 3.9+ standard library for chef.py, Preact and htm vendored for the dashboard, unittest for tests, packaged as a Claude Code plugin; see toolset.json.

## Why

Recorded from the code as it is today, and kept after weighing Rust and Node (2026-12-09): a plugin stays readable source with no build step, so pinning by commit still means reviewed code; the work is small file reads and writes, where speed does not matter; agents change Python with fewer rounds and tokens. Node is the fallback if requiring Python ever stops users.

## Consequences

chef.py is 2,236 lines in one file: splitting it into standard-library modules and adding type hints is a later feature (F-017). Rust is not reconsidered unless one binary with no runtime becomes a need.


