Result: pass

No defect of medium severity or higher in scripts/chef.py (uncommitted diff). The r1 finding 1 (split changed after the yes) is fixed: split_sig kept at approval, compared in plan_checks (chef.py:505), blocks tasks, plan_waits and the dashboard. Findings 2 to 4 are fixed too: task pause covers pieces (cmd_task), F-001.1A is reported by split_problems, whole plus split is reported. A plan approved before splits (no "split" key, no split) stays approved.

Low:
- chef.py:511 `re.I` on `(split of ...)`: `split of f-001.1` gives whole `f-001.1`; the error text then says a piece of `f-001.1` needs the id `f-001.1a`, and "has no such item" for a lowercase id. Check still fails, message is confusing.
- chef.py:929 a Planner task with `--item X` is now refused when X is not in the plan; a planner re-planning or splitting before the slice is listed cannot name it. Behaviour change, probably intended.
- chef.py:550 `dict(feature_items(...))` keeps the last of a duplicate item heading; duplicates are reported separately by `check`, so only message order is affected.
- Unrelated to S4: full test run on this Windows machine shows 4 failures and 4 errors (cp1252 decode of files read without encoding in tests, deps/skills tests that depend on installed plugins, path separators in a prompt line, a locked .git object in a temp folder). None touch the S4 code.
