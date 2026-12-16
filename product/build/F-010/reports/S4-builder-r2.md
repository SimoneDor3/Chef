Result: pass

Files changed this round: DESIGN.md, scripts/chef.py. No test file, no dependency.

Commands:
- `python -m unittest tests.test_s4_r2`: 24 / 24 pass.
- `python -m unittest discover -s tests`: 425 / 433 pass; the 8 left are exactly the Windows baseline of S4-note.md.
- Read only on Chef's own product folder: F-010 (One vocabulary for Chef) plan still approved, no split, S1..S6 unchanged; `problems()` without the separation rule: 0.

What was built (scripts/chef.py):
- Finding 1: `plan --approve` stores `split` (`split_sig`: piece ids and the criteria each names, in any order; null with no split) beside `crew` in product.json. `plan_checks` compares both: "(the split changed since)", "(the crew and the split changed since)". `task`, `log`, the shipped gate, the next move and the dashboard follow, as they already read `plan_checks`.
- Finding 2: `cmd_task` also looks for questions on the piece's item.
- Finding 3: `PIECE_ID` and `SLICE_ID` read any letters after the number, so `F-001.1A` and `F-001.1ab` keep their id and `split_problems` reports them.
- Finding 4: `split_problems` reports "F-001.1 is listed whole and also split: its work would be done twice".

For the reviewers:
- An approval recorded before this round on a plan that already had a split reads as "split changed since": one new yes is needed. No split: stays approved.
- A split edited into a wrong one after approval now stops every task of the feature until it is fixed and approved again (round 1 let the other items go on).
- If a piece with an open question is renamed or merged back, its question no longer pauses anything; it still blocks shipping. Not asked for.
- skills/build/SKILL.md says "A crew change later needs a new yes", with no word on the split. Not named in this packet, left for S6 (The new words everywhere and the drift test).
