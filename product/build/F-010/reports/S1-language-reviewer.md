Result: pass
- No defects in S1 files: CHEF-GLOSSARY.md, GLOSSARY-MAP.md, DESIGN.md, skills/chef/SKILL.md, tests/test_glossary.py (all D-011 terms present, one/two sentences, `_Avoid_:` last line per section, milestone/release/backlog marked, ASCII, no CR, tests use encoding="utf-8" and Path).
- Note for S6 (not S1 defect): DESIGN.md:168 has `GLOSSARY-MAP.md`; a case-insensitive whole-word scan of `map` matches it (hyphen is a word boundary). Scan case-sensitively or list an exception.
- Note for S6: tests/test_glossary.py:40 `avoid_words` uses `\s*`; safe only because bodies are split per heading. On the whole file an empty `_Avoid_:` captures the next heading (builder already flagged).
- Note: S1 changes are uncommitted in the working tree; `git diff 5d2724d..HEAD` shows only the tests.
