Result: fail

All ten findings are fixed. One test of the slice cannot pass on Windows; the tester decides. `move-over --yes` was NOT run on Chef's own folder.

## The test that is wrong

- tests/test_s2_r3.py `TestLineEndings.test_ac_016_lf_checklists_stay_lf`: the fixture writer `write()` (tests/test_s2_layout.py:49-51) uses `write_text` without `newline`, so on Windows `maps/mvp.md` is already CRLF. The test then wants no `\r` in the moved file.
- Its input is byte for byte the input of `test_ac_016_crlf_checklists_stay_crlf`, which wants CRLF kept (compared in a scratch script), so no code passes both on Windows. It passed before only because of finding 8.
- With the maps really rewritten to LF before the move, the moved checklist stays LF (scratch script). Proposed fix: make the test write LF bytes first, as the CRLF test does with CRLF.

## Tests

- `python -m unittest discover -s tests`: 178 passed / 188. The 10 left: the test above and the 9 Windows failures recorded before the slice.
- With `PYTHONUTF8=1`: 182 / 188. The 6 left: the test above and 5 of the same 9.

## Files

- scripts/chef.py: findings 1-10 and both small cuts (`git_or_stop` is now `git(..., must=True)`).
- skills/discover/SKILL.md: the sorting step also covers checklist points marked `(to sort)` and skips decided and dropped questions; without it `next` would propose the interview with no way to end it.
- DESIGN.md: "sorts those" is now "sorts those still open" (D-029).

## Tried in scratch folders

- Clone of this repository (committed state): 48 changes, one commit, clean tree, `next` says 1 left to sort (it was 13).
- An unexpected KeyError halfway: files back, no `checklists/` left, type and text shown. `checklists/` ignored by git: refused, the three files named.

## For the reviewers

- Finding 3: every replaced row is read back; if the field is still there the move stops and names the file (`swap_row`). This also fixes a loss not in the findings: a question with only `Topic` lost the first `| Item | ... |` row of a table in its body.
- Finding 5: only an open later topic gets `(to sort)`; a covered one is a settled point (D-027, D-029).
- Finding 6: the unknown id shows in the listed change, not in the question, because `check` refuses unknown ids. Screens and checklists naming an unknown feature keep the id: the finding covers questions only.
- Finding 9: any file under design/ (not README.md or system.md) whose first table has an `Item` row counts as a screen, so a notes table headed `| Item | ... |` would too.
- `git()` now reads git's output as UTF-8 everywhere; with `must` it has no timeout, so a hook that hangs also hangs the move.
