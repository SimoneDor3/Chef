Result: pass
- tests/test_glossary.py: 10 tests, AC-001 (6) and AC-002 (4); all fail for the right reason.
- AC-001: `AssertionError: CHEF-GLOSSARY.md is missing at the repository root` (6 tests).
- AC-002: `GLOSSARY-MAP.md is missing at the repository root`; DESIGN.md and skills/chef/SKILL.md lack `CHEF-GLOSSARY.md`; DESIGN.md lacks `exploring`.
- Terms tested (D-011): milestone, feature, item, task, release, backlog, stage, checklist, open question, decision, product, vision, MVP, idea, bug, question, lesson, review, acceptance criteria, design system, screen, journey, dashboard, session. Heading match is case-insensitive.
- Format tested: exactly one `_Avoid_:` line, last in the section, 1-2 sentences before it. milestone/release/backlog contain "coming with F-011". slice, map, gap, topic appear under some `_Avoid_`; item avoids slice, checklist avoids map, open question avoids gap.
- Not tested (no criterion): "the MVP/later label" and "size" as terms; DESIGN.md dropping old stage words (S6 drift test covers it).
