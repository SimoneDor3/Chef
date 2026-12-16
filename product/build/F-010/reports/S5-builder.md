Result: pass

Action needed before the suite is green in place: product/build/F-010/reports/S5-tester.md quotes the tests' sample product name, and `check` (separation_problems) scans product/ too, so 38 tests of other slices fail. Not mine to edit: replace that name in the tester's report with `<product name>`.

Files changed: DESIGN.md, scripts/chef.py, skills/explore/SKILL.md, skills/chef/SKILL.md (one line in the command list). No test file, no dependency.

Commands:
- `python -m unittest discover -s tests -p test_s5_glossary.py`: 19 / 19 pass.
- `python -m unittest discover -s tests` in a temp copy without S5-tester.md: 449 / 457 pass; the 8 left are exactly the Windows baseline of S4-note.md.
- `python -m unittest discover -s tests` in the repository: 411 / 457 pass; the 8 baseline failures plus the 38 above. Before the change: 392 / 457 (the same 46, plus this slice's 19).
- Edge cases tried by hand in a temp folder, not covered by tests: CRLF file, no final newline, BOM, wrapped definition, owner's note inside a term, empty section, not UTF-8, read-only file, file locked by another handle, read-only map, map that is a folder. Each kept the file or refused with a plain message; no temp file left behind.

For the reviewers (scripts/chef.py, read_owned to cmd_add_term):
- On update only the first paragraph of the section is the definition; other paragraphs the owner wrote in that section stay.
- Files are replaced through a temp file beside them. Glossary first, then map: if the map write fails, the term stays and the message says so; running again adds the map line.
- Read from point 5 of S5-note.md: a term with a comma is refused, and a definition starting with `#` or `_Avoid_:`.
- `--avoid ""` clears the avoided words.
- A changed glossary logs one line to activity.jsonl (kind discovery), as the other add- commands do; an unchanged one logs nothing.
- A whole `## Term` line inside a fenced code block counts as a heading.
