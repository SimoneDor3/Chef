Result: pass

Reviewed: uncommitted diff on HEAD 08cdcb3. Repros run in temp product folders.

## Round 1 findings

1. (medium) Split changed after the owner's yes: fixed. The approval record keeps a split fingerprint (`scripts/chef.py` `split_sig`, `plan_checks`). Criteria swapped, piece added, removed or renamed, whole to split and split to whole: `plan` prints `OPEN ... (the split changed since)`; `task` and `log --phase BUILD` are refused; `--approve` approves the new split. Title, how text and order need no new yes. An old approval without a split stays approved.
2. (low) A question on F-001.1 pauses its pieces: fixed (`cmd_task`, `paused`).
3. (low) `- F-001.1A Title`: fixed. `check` fails with `a piece of F-001.1 needs the id F-001.1 and one small letter`; also in bold, in a table row, with two letters and with a Cyrillic letter.
4. (low) Item listed whole and also split: fixed. `check` exits 1 and `plan --approve` is refused.

## Low (do not fail the slice)

1. `scripts/chef.py` `plan_checks`: a whole line `- F-001.1 W - w` added beside its approved pieces keeps the approval, because the fingerprint covers only pieces. `task --item F-001.1 --role Tester` exits 0. `check`, `plan`, a new approval and the move to shipped do report or refuse it.
2. `scripts/chef.py` `cmd_task`, `paused`: the reverse of finding 2. Question open on F-001.1a, pieces merged back to `- F-001.1 W - w` and approved again: `task --item F-001.1` exits 0. Shipping stays blocked by the open question.
3. `scripts/chef.py` `SLICE_ID`: piece ids with no `(split of ...)` mark still pass `check` unseen (`0 problem(s)`) when mistyped another way: `- f-001.1a A` is read as `f-001`, `- F-001.1-a A` and `- F-001.1.a A` as `F-001.1`, `- F-001.1a` without a title as `1`.

## Checked, no defect

- No new secret, dependency, shell call, network call or path built from unchecked input. `task` refuses an id the plan does not list, the planner's included.
- Long lines: 200,000 letters in an id 0.1 s; 8,000 unclosed `(split of` on one line 2.9 s for `check`.
- Tests: the S4 tests pass. Full suite: 438 run, 4 failures and 4 errors; the same 8 tests fail on HEAD without the diff.
