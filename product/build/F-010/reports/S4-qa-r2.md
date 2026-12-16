Result: pass

Run: temp product C:\Users\Simone\AppData\Local\Temp\qa2\product (made with `chef.py init`, own MVP plan with a split, `plan mvp`). No screen. Nothing written in c:\Dev\Chef\product except this report.

Criteria
- AC-012 pass: feature file has `## Items`, `### F-001.1 Button` and `### F-001.2 Format`, each with its own AC lines; `stage F-002 settled` accepted with items + Screens: no (and refused earlier without a checklist point). Template `templates/feature.md` has the same shape.
- AC-013 pass: plan `- F-001.1a ... (split of F-001.1, AC-001)` / `1b ... AC-002` -> `check`: "PASS every split keeps its item's criteria". `plan mvp --approve` approves it; tasks run. A question on a piece (`--item F-001.1b`, `--item F-001.2`) pauses only that item: F-001.2 task refused only while its own question open, others run; `status` stays "MVP building".
- Round 1 finding 1 (medium) pass: after approval, regrouping to one piece `F-001.1a (split of F-001.1, AC-001, AC-002)` -> `plan mvp` shows "OPEN plan and crew approved by the owner (the split changed since)"; `task` -> "refused: the plan and crew of mvp are not approved yet (/chef:approve mvp)"; `plan mvp --approve` -> approved, tasks run. Title/how-only change and reordering: stays approved, tasks run. Whole-item plan (no split) approved stays approved.
- Round 1 finding 2 pass: Q-001 blocking on F-001.1 (whole), then plan split into 1a/1b and re-approved: `task --item F-001.1a` and `1b` -> "refused: slice F-001.1a is paused by Q-001"; F-001.2 not paused.
- Round 1 finding 3 pass: `- F-001.1A Title (split of F-001.1, ...)` -> `check` ERROR "a piece of F-001.1 needs the id F-001.1 and one small letter, like F-001.1a"; approve refused.
- Round 1 finding 4 pass: F-001.1 whole plus F-001.1a split -> ERROR "F-001.1 is listed whole and also split: its work would be done twice"; `plan mvp --approve` -> "refused: the plan of mvp cannot be approved yet".

Medium or higher: none.

Low findings
1. After F-001.1 is split, `add-question --feature F-001 --item F-001.1` is refused: "no item 'F-001.1' in build/mvp/plan.md; items: F-001.1a, F-001.2". The plan template tells the owner to use `--item F-NNN.n` for a criteria change, but only a piece id works once split. A question on a piece pauses only that piece, not its sibling (1b stays free when 1a is paused; not checked against a spec, report only).
2. Plan listing F-001.1 whole and also split (finding 4 state): `check` and `plan` show the error, but `task mvp --item F-001.1a --role Tester` still prints a prompt (the earlier approval stays). Approval refuses; task does not.
3. Messages still say "slice" ("refused: slice F-001.1a is paused ...", "no slice 'F-001.1' ...; slices: ...") and "/chef:explore mvp" for a paused item; S6 word work, noted only.
4. Not S4 and not run by QA beyond one pass: `python -m unittest discover -s tests` shows 4 failures + 4 errors (test_deps_reports_missing, test_deps_names_the_fallback, test_each_task_gets_a_packet_for_one_fresh_agent, test_skills_reports_curated_and_unknown_ecc_names; errors: dashboard escapes/theme switch, ten_commands_plus_the_shared_rules_skill, builder_never_edits_a_test). Names look unrelated to splits; tester to confirm.
5. `chef.py check` in a temp product also scans the Chef repo for the product name (separation): a product named "Demo" gave ERRORs for Chef's own files. Not S4.
