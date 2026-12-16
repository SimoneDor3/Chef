Result: pass

Reviewed: the slice from d57b20d plus the uncommitted working tree on f08524c. Behaviour checked in a temporary product folder, since removed. No defect of medium severity or higher.

Low:
- LOW, not new (same code at d57b20d, as `--slice`), scripts/chef.py:870 and :886 `cmd_task`: `--item` is not checked against the plan for the Planner role, and it becomes part of the file name. `task mvp --item ../../../../escape --role Planner` exits 0 and writes `escape-planner.md` outside the product folder. Every other role refuses an unknown item. Only someone who can already run commands here can do it. Fix: refuse `--item` for the Planner, or check it like the other roles.

Round 2 security findings:
- A question on a feature labelled MVP while the MVP is building: fixed. It gets `Found in`, goes on checklists/mvp.md, and `stage mvp` shows it OPEN as blocking shipping. With `--item S2`, `task mvp --item S2` is refused and S1 still runs.
- `--item` accepted when the plan lists no items: fixed. Refused for no plan, an unknown id, an empty id and a feature that is not building.

Checked, no defect:
- Targets: `../x` as `--feature`, an unknown feature, and `[`, `]` in the title of a question found during build are refused.
- Stage rules: shaping is refused for a complex feature with no checklist or an empty one. Settled with `Screens: no` refuses designing, and refuses building until the MVP is shipped.
- Checklist path that is a folder: `checklist`, `stage`, `check`, `dashboard` and `add-question` give a plain message, no traceback; no question is left behind.
- Dashboard server (read, not run): still 127.0.0.1 only with the Host check; the error message is escaped; the "not needed" text is a constant.
- Pattern search for hardcoded secrets in the diff: none.

Tests: 342 run, 6 failures, 4 errors. Two are in this slice's tests, neither a security defect; for the tester and orchestrator:
- test_s3_commands `test_ac_009_checklist_lists_the_open_points`: the test's pattern `^OPEN\s+.*Hosting` now matches the check line "OPEN   every settled point names an accepted decision (Hosting (D-001))".
- test_s3_r2_verify `test_ac_009_design_md_example_uses_an_id_the_plan_accepts`: it rejects `F-004.1` in DESIGN.md, which finding 8 of S3-findings-r2.md asks for.
The other 8 are in test_chef.py and test_flows.py: Windows code page (3), access denied on a temporary git file (1), path separators (1), plugins installed on this machine (3). Not compared with a run on the base commit.
Not run: `npm audit` and eslint (no npm dependencies in the change).
