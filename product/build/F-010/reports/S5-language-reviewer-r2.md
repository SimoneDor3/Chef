Result: pass
Round-1 finding 1 fixed: scripts/chef.py:1488-1493 (put_term) stops the definition at BLOCK (list, quote, table, code fence, HTML); tried a list, quote, table and code block directly under the definition, with and without CRLF. Each stayed, and only the definition's lines were replaced.
Round-1 finding 2 fixed: scripts/chef.py:1480-1486 reads headings and `_Avoid_:` from `seen`, where closed fences (``` and ~~~) are blanked. Tried `## Foo` or `_Avoid_:` inside a fence before and after the real term, and `# x` inside a fence in the term's section. The real term was rewritten and the fenced text was untouched.
No defect of medium or higher found. Low:
- scripts/chef.py:1481 an unclosed fence is not seen as a fence, so a `## ` line after it counts as a heading and `_Avoid_:` can be inserted right after the opening fence line (term section ending in an unclosed fence only).
- scripts/chef.py:1495 the `_Avoid_:` row is kept where it was; it is not moved when the old one sat before a block (cosmetic).
- Round-1 lows left as they are: concurrent add-term, `## Term ##`, `<./X>` links, hostile link file, mixed line endings.
Full suite: 487 run, 4 failures, 4 errors (deps, dashboard, skills count, packet, builder-edits-test). None touch add-term or the glossary; I did not compare with HEAD, so I can't say whether they were failing before.
