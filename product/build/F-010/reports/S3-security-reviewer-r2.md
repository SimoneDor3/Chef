Result: fail

Reviewed: uncommitted working tree on top of aaa6197. Findings reproduced in a temporary product folder.

- MEDIUM, scripts/chef.py `cmd_add_question` (`found = ... p.stage(home) == "building"`) with `open_gaps`: a question on a feature labelled MVP, raised while the MVP is building, does not block shipping. That feature has no stage of its own, so `found` is None. `add-question --feature F-001 --title "undecided" --blocking` (F-001 labelled MVP, mvp at `building`) exits 0, writes no `Found in` row and no checklist point, and prints no warning; `stage mvp` then shows "PASS   no question found during build left open". Same effect as round 1 finding 2, still open for this case. The removed `gap` refused such a feature ("is labelled MVP: it travels with the MVP (use `mvp`)"); with `--item` the new command still does. Fix: for a feature labelled MVP, use the MVP's stage, checklist and shipped check, or refuse with the same message while the MVP is building.
- LOW, scripts/chef.py `cmd_add_question` (`if planned and part not in planned`): with no plan items yet, any `--item` id is accepted. `add-question --feature F-002 --item s2` on a settled feature without a plan prints "s2 is paused until it is settled"; a later plan with S2 is not paused, because `cmd_task` compares `Found in` exactly. The question still blocks shipping. Fix: refuse `--item` while the plan lists no items.

Round 1 security findings:
- unknown `--item` id: fixed when the plan lists items (`s2`, `S9`, `F-002.1`, empty refused, nothing written).
- question at `building` without `--item`: fixed for a feature with its own stage and for `mvp`; open for a feature labelled MVP (above).

Checked, no defect: an unreadable checklist leaves no question behind; `../x`, `F-002/../../x` and a trailing line break refused as target and as `--feature`; `|`, brackets and line breaks in titles found during build; `Screens: no` still needs the MVP shipped and goes through `/chef:approve`; the dashboard's "not needed" text is a constant; no secrets in the diff.
Tests: 284 run, 4 failures and 4 errors, none in test_s3_*.py (decoding with the Windows code page, path separators, plugins installed on this machine, one locked temporary file). Not compared with a run on the base commit.
Not run: `npm audit` and eslint (no npm dependencies in the change).
