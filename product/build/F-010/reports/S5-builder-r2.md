Result: pass

Files changed this round: scripts/chef.py only (FENCE and BLOCK above put_term, put_term, the definition check in cmd_add_term). No test file, no dependency.

Commands:
- `python -m unittest tests.test_s5_r2` before the change: 4 / 15 pass.
- `python -m unittest discover -s tests -p "test_s5*.py"`: 49 / 49 pass.
- `python -m unittest discover -s tests`: 479 / 487 pass; the 8 left are exactly the Windows baseline of S4-note.md.
- 12 more glossaries tried by hand, LF and CRLF, with and without `--avoid`: all kept the owner's text, and a repeated add-term changed nothing.

Fixes:
- Finding 1: the old definition is only the running text the section starts with. It ends at a blank line or at the first line that opens a list, quote, table, HTML, heading, code fence, rule or `_Avoid_:`.
- Finding 2: headings and `_Avoid_:` lines are looked up in a copy of the text whose fenced lines are masked. Backtick and tilde fences, longer and indented fences are covered.

For the reviewers:
- Behaviour change: add-term now also refuses a definition that starts with a list, quote, table, HTML or code block mark (before: only `#` and `_Avoid_:`). Without it, such a definition would never be replaced by a later update. No test covers this refusal.
- A section that starts directly with a list, quote, table or fence has no definition: the new one goes above it, and the block stays.
- A wrapped definition line that happens to start with such a mark (for example `2020. `) stays as the owner's text: old words may remain, none are lost.
- A fence that is never closed is not treated as a fence, so the terms after it are still found.
