Result: pass

VERIFY round 2: both findings of S5-findings-r1.md are fixed. No medium or higher defect, no low defect found.
tests/test_s5_r2.py: 20 tests, all pass (15 from the tests step, now green; 5 added).
Added:
- AC-014 definition starting with `- `, `* `, `+ `, `1. `, `1) `, `> `, `|`, a backtick or tilde fence, `  - `, `  > `, `# `, `***` is refused (exit 1, plain message), nothing written (snapshot equal); same on an existing glossary.
- AC-014 4-backtick fence holding a 3-backtick fence plus `## X` and `_Avoid_:` lines stays whole; real avoid line replaced.
- AC-014 list under the definition kept when the term has no avoid line.
- AC-014 update twice with a list under the definition: stable, one avoid line.
- AC-014 CRLF file with list and fence under the definition: bytes kept, only the definition replaced.
Full suite: 492 tests, 4 failures + 4 errors = the 8 known Windows baseline; nothing new.
Low, no failing test left: `    code` or tab-led definition is accepted with its indent stripped (becomes plain text, harmless); a definition of `---` is read by the argument parser as an option (exit 2, usage text, nothing written). Carried from round 1 and left as agreed: concurrent add-term, `## Term ##`, `<./X>` links, hostile link file, mixed line endings.

--- Earlier text (tests step) ---

TESTS round 2, tests/test_s5_r2.py: 15 tests, 11 fail for the right reason, 4 guards pass.

Finding 1 (6 fail): list, numbered list, quote, table, backtick fence, tilde fence directly under the definition are deleted on update. `AssertionError: ... block under the definition was deleted`.
Finding 2 (5 fail):
- fenced example `## Chapter` (backtick and tilde) before the real term is rewritten with the new definition: `fenced example was rewritten`.
- `# `/`## `/`_Avoid_:` lines inside a fence in the term's own section (backtick and tilde), update with `--avoid`: the fence is taken as the section end or the avoid line; `_Avoid_: fresh` lands inside the fence and `_Avoid_: real` is left (`real avoid line not replaced`).
- `_Avoid_:` line in a fence taken as the avoid line.
Guards that pass today: wrapped definition replaced whole; plain update keeps all else byte for byte; two fence-with-headings tests without `--avoid` (output equal either way).
Full suite: 487 tests, 15 failures + 4 errors = 8 baseline Windows + 11 new. Nothing else changed.
