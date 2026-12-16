Result: fail

All 8 findings are built. Two existing tests contradict findings 7 and 8, so they now fail. The tester decides; no test file touched, nothing committed.

## Tests that contradict a finding

- tests/test_s3_commands.py:321 test_ac_009_checklist_lists_the_open_points, against finding 7. It refuses any `OPEN` line that names Hosting. With `OPEN` in place of `MISSING`, the failed check prints `OPEN   every settled point names an accepted decision (Hosting (D-001))`; D-001 does not exist in the test. test_s3_r3 (test_ac_009_an_empty_checklist_says_open_not_missing) requires `OPEN` for failed checks. Possible change: give the test an accepted D-001, or match only the point's own line.
- tests/test_s3_r2_verify.py:48 test_ac_009_design_md_example_uses_an_id_the_plan_accepts, against finding 8. It refuses an id like F-004.1 in DESIGN.md's `add-question --item` example and runs the example on a plan of S1 and S2. Finding 8 asks for F-004.1. Possible change: expect F-004.1, on a plan that lists it.

## Commands run

- `python -m unittest discover -s tests`: 332 / 342 pass. Before this round: 304 / 342.
- The 10 left: the 2 above, and the 8 known environment failures: test_dashboard_escapes_and_shows_next_move, test_dashboard_has_a_theme_switch, test_ten_commands_plus_the_shared_rules_skill, test_the_builder_never_edits_a_test, test_deps_reports_missing, test_deps_names_the_fallback, test_each_task_gets_a_packet_for_one_fresh_agent, test_skills_reports_curated_and_unknown_ecc_names.
- tests/test_s3_r3.py: all pass.
- Findings 1, 2, 4 and 5 also run by hand on a temporary folder.

## Files changed

- scripts/chef.py: `built_with` and `found_in_build` (new), `open_gaps`, `cmd_retro`, `cmd_add_question` (1, 2); `move_checks`, `checklist_missing` (new), `next_move_full` (3); `map_points`, `problems`, `do_GET` (4); `main` (5); `has_criteria` (6); `cmd_checklist` (7).
- DESIGN.md, "Questions found during build" (1, 2, 8).

## For the reviewers

- Finding 1: the question keeps `Feature: F-NNN`; its log event is filed under `mvp`, so it shows in the MVP's build. The retro of the MVP counts it too.
- Finding 3: the rule covers the MVP as well as complex features, as the missing-file rule already did.
- Finding 4: `check` lists the unreadable checklist as an error. `do_GET` now answers 500 with the message when building a page stops; that branch was not exercised (the folder tried answered 200, because its vision was unfinished).
- Finding 5: the refusal is in `main`, so it also covers `guard` and `add-question`. `lesson` has no `--item`: alone, argparse says `one of the arguments --milestone --feature is required`; next to `--feature` it only says `unrecognized arguments: --item mvp`, which does not name the flags to use.
- Not changed: `settle_command` answers `/chef:explore F-NNN` for a proposed decision on a question of an MVP feature, while `stage` and `checklist` refuse that id and say to use `mvp`. Older than this round; finding 1 makes it easier to reach.
- Not changed: skills/explore/SKILL.md:37 still tells the agent to add the checklist line after `add-question`; at building the command adds it (already in S3-followups.md).
