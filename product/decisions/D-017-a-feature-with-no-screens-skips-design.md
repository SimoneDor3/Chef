# D-017: A feature with no screens skips design

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-09 |
| Answers | - |
| Supersedes | - |
| Source | owner, 2026-12-09 |

## Decision

While shaping, the owner and Chef record on the feature whether it has screens (Screens: yes or no). With no screens, /chef:approve moves it from settled straight to building; the dashboard shows designing and designed as not needed. Today such a feature can never reach designed, because the check needs at least one approved screen.

## Why

A yes about nothing is noise, and the current check leaves screenless features stuck at designing.

## Consequences


