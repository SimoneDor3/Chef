Result: fail

Reviewed: uncommitted diff on HEAD cc13cea. Findings 1 and 2 reproduced in a temp product folder.

## Medium

1. A split added after the plan's approval needs no new yes. `scripts/chef.py:499` (`plan_checks`) and `:585` (`cmd_plan --approve`) compare only `crew_sig(plan_crew(...))`; the splits are not in the approval record. Repro: plan with `- F-001.1 Export`, `plan F-001 --approve`, then replace the line with `F-001.1a` (AC-001) and `F-001.1b` (AC-002). `plan F-001` prints `PASS   plan and crew approved by the owner`, `check` prints `0 problem(s)`, `task F-001 --item F-001.1a --role Tester` exits 0. The two plan gates for shipped pass too, so nothing later catches it. Why: AC-013 and DESIGN.md say the owner's yes on the plan approves the split; an agent that can edit plan.md bypasses that yes.
   Same cause: `cmd_task` (`:908`) and `cmd_log` (`:1198`) never call `split_checks`. After approval, with `F-001.1b` removed (AC-002 named by no piece), `plan` prints `OPEN   every split keeps its item's criteria (split of F-001.1: no piece names AC-002)` but `task F-001 --item F-001.1a --role Builder` exits 0. `check` and the move to shipped do catch this one.

## Low (do not fail the slice alone)

2. Splitting a paused item lifts its pause. `scripts/chef.py:916` matches `Found in` to the exact id. With Q-001 found in `build F-001.1`, `task --item F-001.1` is refused; after splitting the item, `task --item F-001.1a --role Tester` exits 0 with Q-001 still open. Shipping stays blocked by the open question.
3. An unmarked piece with a capital letter passes unseen: `- F-001.1A Ex - x` gives `check` `0 problem(s)`. `SLICE_ID` (`scripts/chef.py:2118`) reads it as id `F-001`, so `split_problems` skips it. No approval or criteria check on that line.

## Checked, no defect

- Packet paths: `task --role Planner --item` now refuses an id the plan does not list; split ids hold only letters, digits, `-` and `.`.
- Plan text in the dashboard: state goes through `script_json`; no `innerHTML` in app.js.
- Split and item patterns: no runaway matching (6000 unclosed `(split of` on one line: whole test 1.5 s).
- No secret, new dependency, shell call or network call in the diff.
