Result: pass

No screen in S4: checked through chef.py on temp products in C:\Users\Simone\AppData\Local\Temp\claude\s\627163201823\scratchpad (p2, base, case_*, f_*). Nothing written on c:\Dev\Chef\product.

Criteria
- AC-012 pass: `add-feature` writes `## Items` with `### F-001.1 ...` and an `- **AC-001**` line. Two items (F-001.1 with AC-001/AC-002, F-001.2 with AC-003) check clean. Item heading of another feature: `ERROR F-001-import.md: item F-002.1 is numbered in another feature`. Same number twice: `ERROR F-001-import.md: item number F-001.1 is used 2 times`. Files: scratchpad\f_other, f_dup, f_ok.
- AC-013, split with same criteria, pass: pieces `F-001.1a (AC-001)` + `F-001.1b (AC-002)` of F-001.1: `check` 0 problems, `plan F-001 --approve` gives "plan and crew approved" (scratchpad\case_split_ok). Plan without a split also approves (case_plain).
- AC-013, split that drifts, pass: all refused by `check` and by `plan --approve`, each naming item and criteria: missing `split of F-001.1: no piece names AC-002`; unknown `AC-009 not among its criteria`; another item's `AC-003 not among its criteria`; no criteria named; item not in feature `F-001 has no such item`; piece id not matching (`F-001.2a` for F-001.1) ; same piece twice `F-001.1a is listed twice`; lowercase ac-001 not counted. Files: scratchpad\case_split_*, case_noac, case_mismatchid, case_dupe, case_otherfeat, case_lowerac.
- AC-013, yes approves split, pass: `plan F-001 --approve` is the only step; approved plan gives packets `task --item F-001.1a --role Tester` and `--item F-001.1b --role Builder`; `guard --item F-001.1a` runs; `log --item F-001.1a` works.
- AC-013, change goes to question, pass: `add-question --feature F-001 --item F-001.1a --blocking` gives Q-001, "F-001.1a is paused until it is settled". `status` still shows F-001 `building`. `task --item F-001.1b --role QA` works; `task --item F-001.1a --role QA` gives `refused: ... F-001.1a is paused by Q-001`. `add-question --item F-001.1` (not in plan) gives `no item 'F-001.1' in build/F-001/plan.md; items: F-001.1a, F-001.1b, F-001.2`. Path: scratchpad\case_flow.
- S3 leftovers, pass: `stage F-001 shaping` on an empty checklist gives `MISSING checklists/F-001.md has at least one point`. `task --item` with `F-001.1c`, `F-001.1`, `../../x`, `F-001.1a/../../zz` all refused, no file written outside build\F-001. skills/shape, agents/planner.md and templates/build-plan.md say the same (ordered items, split in the plan, criteria never change there).
- MVP plan (`plan mvp`) not run: needs a full MVP flow; the lookup in its own feature was not checked.

Low findings (no fail)
- `task` writes packets for later steps (Tester, Builder, QA) before `plan --approve`, for plans with and without a split (scratchpad\case_pre, case_pl). The note says none starts before the yes.
- `check` accepts a criterion named by two pieces (case_overlap), and an item listed whole and also split (case_wholeAndSplit). "Exactly the criteria" is open to two readings.
- `check` accepts a plan that omits a feature item (case_unlisted: F-001.2 not listed) .
- `log --feature F-001 --item F-001.1c` (not in the plan) answers `logged`; `task` and `add-question` refuse the same id.
- `check` accepts the same AC id in two items of one feature (f_ok after replacing AC-003 with AC-001) and a heading `### Writer` without a number.
- `check` on a product named `Demo` in a temp folder reports `separation: Chef\agents\code-reviewer.md mentions 'demo'` from the Chef repo, not from the product (scratchpad\p1). Product name choice only.
