Result: pass

No screens in this slice. Checked by reading the files as a user.

- AC-001 pass: `CHEF-GLOSSARY.md` has 26 `## Term` headings and 26 `_Avoid_:` lines. Every D-011 term is there (milestone, feature, item, task, release, backlog, stage, checklist, open question, decision, product, vision, MVP, idea, bug, question, lesson, review, acceptance criteria, design system, screen, journey, dashboard, session, label, size). Each has 1-2 sentences. Avoid lists: slice; discovering, scoped, scope locked, design locked; map, topic; gap. Milestone (line 8), Release (line 32) and Backlog (line 38) say "coming with F-011".
- AC-002 pass: `GLOSSARY-MAP.md:3` links `./CHEF-GLOSSARY.md`. `DESIGN.md:6` links `CHEF-GLOSSARY.md`. `skills/chef/SKILL.md:12` links `../../CHEF-GLOSSARY.md`, which resolves to the root file.
- DESIGN.md in the new words: pass. A case-insensitive whole-word search for slice, discovering, scoped, map, topic, gap, "scope locked" and "design locked" finds none. The only "discover" hit is `DESIGN.md:138`, the allowed `/chef:discover` signpost.

Observation, not a failure: the glossary entry is headed `## Stage` (singular). D-011 says "Stages". S6's drift test reads only the `_Avoid_:` lines, so this has no effect on it.
