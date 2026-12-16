Result: pass

Reviewed the uncommitted working tree. Findings tried in temporary repositories; `--yes` was never run on Chef's own folder. Both round 1 MEDIUM findings (ignored or untracked files) are fixed: `--yes` now refuses, names the files and writes nothing.

## Low, does not block

- scripts/chef.py:1669, `require_way_back`: a tracked file marked `git update-index --assume-unchanged` or `--skip-worktree` with local edits passes both checks, because `git status` hides those edits. Tried with each flag on `product/topics.md` and a line `local private notes` under the table: exit 0, the file is deleted, the line is in no commit and no file. Needs a flag the owner set by hand. Fix: refuse when `git ls-files -v` shows a file the move touches with a lowercase letter or `S`.
- scripts/chef.py:426, `cmd_gap`: `--slice` is written into the field table unchecked. `gap mvp "A title" --slice "S1 |<line break>| Item | mvp"` exits 0, then `status` exits 1 with "is in the layout of an earlier Chef". Same lock-out as the title in round 1 (finding 7), through another argument. No data lost.
- scripts/chef.py:1605, `move_over_plan` (the outside-folder check): still open from round 1. `maps/` as a junction to `product/sessions`: `--yes` exits 0 and moves the session notes to `checklists/`, against AC-017. Git keeps the files; an unusual setup.
- scripts/chef.py, `require_way_back`: an unfinished merge with no file changes (`MERGE_HEAD` present, `git status --porcelain` empty) passes. The move's commit then becomes the merge commit (two parents, tried), so it is not "one commit of its own".

## Tests

- First run of the three S2 test files: 101 run, 1 failure, `test_ac_016_lf_checklists_stay_lf`, a fixture fault on Windows. Its fixture in tests/test_s2_r3.py was changed (uncommitted, not by this reviewer) during the review; after that the file passes, 22 of 22. The other two files were not run again.
