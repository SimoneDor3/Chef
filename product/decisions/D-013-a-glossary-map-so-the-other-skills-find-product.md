# D-013: A glossary map so the other skills find PRODUCT-GLOSSARY.md

| Field | Value |
|---|---|
| Status | accepted |
| Date | 2026-12-09 |
| Answers | - |
| Supersedes | - |
| Source | - |

## Decision

Chef writes a GLOSSARY-MAP.md at each product's repository root with one line pointing to PRODUCT-GLOSSARY.md. In Chef's own repository the map points to CHEF-GLOSSARY.md, which is also Chef's product glossary.

## Why

domain-modeling, tdd and diagnosing-bugs look for GLOSSARY.md or GLOSSARY-MAP.md; without either, domain-modeling creates a stray GLOSSARY.md beside PRODUCT-GLOSSARY.md.

## Consequences


