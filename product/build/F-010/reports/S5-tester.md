Result: pass

VERIFY round 1. Full suite: 457 tests, 4 failures + 4 errors = the 8 baseline Windows failures (test_deps_*, test_each_task_gets_a_packet..., test_skills_reports_curated..., rmtree PermissionError); none in S5. tests/test_s5_glossary.py: 19 pass. New tests/test_s5_verify.py: 15 pass (whitespace-only term/definition refused; padded term matches; accented capitals update in place; empty avoid entries dropped; empty `--avoid` on update stays valid; `## ` in definition; line break in avoid refused; CRLF and no final newline kept; map without final newline; map spelled otherwise not doubled; long definition; markdown chars round trip; no product folder and read-only glossary give no traceback; Chef repo map and avoid kept).

Low (no failing test left):
- Low: two `add-term` calls at once lose terms (6 parallel calls: T1 and T4 missing from PRODUCT-GLOSSARY.md). Read-modify-write without lock. The explore skill calls it one term at a time.

Old text (TESTS round 1) below.

---

Result: pass

TESTS round 1. 19 tests in tests/test_s5_glossary.py, all fail now (19 failures, 0 errors), for the right reason: `add-term` does not exist.

- tests/test_s5_glossary.py AddTerm (12 tests), AC-014: `AssertionError: 2 != 0 : ('add-term', ...)` (argparse: `invalid choice: 'add-term'`). Cover: file at root beside product/ with title, `## Term`, definition, last line `_Avoid_: a, b`; empty avoid line; map created with `- [<product name>](./PRODUCT-GLOSSARY.md)`; second term leaves map as is; update in place, any capitals, avoid kept, `--avoid` replaces; owner text and accents (UTF-8) kept; existing map keeps lines, gets one line, no second line; map already pointing unchanged; same call twice changes nothing; map pointing to CHEF-GLOSSARY.md: writes there, map untouched, no PRODUCT-GLOSSARY.md.
- tests/test_s5_glossary.py Refused (5 tests), AC-014: `AssertionError: '' is not true : refusal needs a plain message`. Empty term or definition, line break in term, definition or avoid, term starting with `#`: non-zero exit, plain message in output, nothing written. (Fails now since argparse prints to stderr; a SystemExit message will pass.)
- tests/test_s5_glossary.py Wiring, AC-014: `'add-term' not found` in `--help` output; `'add-term' not found` in skills/explore/SKILL.md (also asserts it names PRODUCT-GLOSSARY.md and GLOSSARY.md, the latter to forbid domain-modeling's own file).

Note: the SKILL.md check is loose (strings present); it cannot prove "domain-modeling must not create its own GLOSSARY.md" beyond naming it. Nothing under c:\Dev\Chef\product or Chef's glossary files was written; tests use temp folders.
