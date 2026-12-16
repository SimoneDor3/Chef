Result: pass

All 7 findings handled; finding 6 differs from its wording (below). No test file touched, nothing committed.

## Commands run

- `python -m unittest discover -s tests`: 276 / 284 pass. The 8 left failed before this round too and are known Windows or installed-plugin failures: test_dashboard_escapes_and_shows_next_move, test_dashboard_has_a_theme_switch, test_ten_commands_plus_the_shared_rules_skill, test_the_builder_never_edits_a_test, test_deps_reports_missing, test_deps_names_the_fallback, test_each_task_gets_a_packet_for_one_fresh_agent, test_skills_reports_curated_and_unknown_ecc_names.
- test_s3_r2, test_s3_verify, test_s3_commands: 93 / 93.
- Findings 1, 2, 4 and 6 also run by hand on a temporary folder: as specified.

## Files changed

- scripts/chef.py: `cmd_add_question` (1, 2, 5), `next_move_full` (3), `move_checks` (4), `cmd_checklist` (6); `write_checklist` became `new_checklist`, which only returns the text.
- DESIGN.md, "Questions found during build" (7): the example is `--item S2`, an id the build plan lists; what happens without `--item` is written down.

## For the reviewers

- Finding 6: labels are aligned, but a failed check still prints `MISSING`, not `OPEN`. With `OPEN`, test_s3_commands.py:321 test_ac_009_checklist_lists_the_open_points fails: a settled point without an accepted decision is then on an `OPEN` line. `MISSING` is the word `stage` prints when it refuses a move. If `OPEN` is wanted, the tester must change that test.
- Finding 1: the id is checked whenever the plan lists items, approved or not. With no plan or no items in it, any id is still accepted: 5 existing tests in test_chef.py, test_flows.py and test_s2_layout.py rely on it.
- Finding 3: the last line of `next_move_full` now uses `closer` for every stage. Side effect: at designing with the design system not approved, `next` says `/chef:design system`, as the dashboard does, not `/chef:design <item>`.
- Finding 4: the rule covers the MVP too (`needs_map`, as settling does). A checklist file with no points still passes `stage ... shaping`; `next` proposes `/chef:explore` in that case.
- Finding 5: the checklist is read before anything is written; if a write fails, the new question file is removed and the command exits with the reason.
- Not settled by the findings, left as is: `add-question --feature F-NNN` on a feature labelled MVP while the MVP is building stays a plain question, because that feature has no stage of its own. `gap` refused it and said to use `mvp`.
- Not changed, outside this round: skills/explore/SKILL.md:37 tells the agent to add the checklist line after `add-question`; at building the command now adds it, so the line could be doubled.
