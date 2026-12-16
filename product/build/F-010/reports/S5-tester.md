Result: pass

TESTS round 1. 19 tests in tests/test_s5_glossary.py, all fail now (19 failures, 0 errors), for the right reason: `add-term` does not exist.

- tests/test_s5_glossary.py AddTerm (12 tests), AC-014: `AssertionError: 2 != 0 : ('add-term', ...)` (argparse: `invalid choice: 'add-term'`). Cover: file at root beside product/ with title, `## Term`, definition, last line `_Avoid_: a, b`; empty avoid line; map created with `- [Sample App](./PRODUCT-GLOSSARY.md)`; second term leaves map as is; update in place, any capitals, avoid kept, `--avoid` replaces; owner text and accents (UTF-8) kept; existing map keeps lines, gets one line, no second line; map already pointing unchanged; same call twice changes nothing; map pointing to CHEF-GLOSSARY.md: writes there, map untouched, no PRODUCT-GLOSSARY.md.
- tests/test_s5_glossary.py Refused (5 tests), AC-014: `AssertionError: '' is not true : refusal needs a plain message`. Empty term or definition, line break in term, definition or avoid, term starting with `#`: non-zero exit, plain message in output, nothing written. (Fails now since argparse prints to stderr; a SystemExit message will pass.)
- tests/test_s5_glossary.py Wiring, AC-014: `'add-term' not found` in `--help` output; `'add-term' not found` in skills/explore/SKILL.md (also asserts it names PRODUCT-GLOSSARY.md and GLOSSARY.md, the latter to forbid domain-modeling's own file).

Note: the SKILL.md check is loose (strings present); it cannot prove "domain-modeling must not create its own GLOSSARY.md" beyond naming it. Nothing under c:\Dev\Chef\product or Chef's glossary files was written; tests use temp folders.
