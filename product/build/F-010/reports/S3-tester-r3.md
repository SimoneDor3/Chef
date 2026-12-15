Result: pass

Tests written; each new test that tests missing behaviour fails for the right reason. Finding 4 raises an error (the traceback is the bug).

New: tests/test_s3_r3.py (38 tests, 21 failures, 2 errors; the rest guard behaviour that works already).
- Finding 1 (AC-009): TestMvpFeatureQuestionCountsForTheMvpBuild (rewritten after the coordinator's correction), 9 tests, feature made with `add-feature --label MVP`, no stage set. Fail today: Blocking `no` not `yes` and no Found in; no point on checklists/mvp.md; `stage mvp shipped` does not name the question; `--item S1` refused with `F-001 is labelled MVP: it travels with the MVP (use `mvp`)`. Pass today (guards): item not in the plan refused, plain question while the MVP is exploring, shaping or shipped, item refused while the MVP is not at building.
- Finding 2 (AC-009): TestItemOnlyForARunningBuild. Fail: `0 != 1 : Q-001` for feature at settled, feature at building with no plan, shipped feature whose plan lists the item, MVP at building with no plan, MVP not at building with a plan, refused item leaves no checklist. Pass today: item not in plan, MVP with listed item.
- Finding 3 (AC-004): TestEmptyChecklistBlocksShaping. Fail: `stage F-001 shaping` on an empty checklist gives `0 != 1 : F-001: exploring -> shaping` (also a checklist written by the command, a file of only prose); `stage F-001` shows `PASS no open point on the checklist`, not OPEN with `chef.py checklist F-001`; `next` for empty differs from missing.
- Finding 4 (AC-004): TestUnreadableChecklist. Both ERROR with a raised `PermissionError: [Errno 13] Permission denied: '...\checklists\F-001.md'` (and `mvp.md`): the traceback is the bug. Existing test_s3_r2_verify.TestShapingChecklistEdges.test_ac_004_a_checklist_file_that_is_a_folder_is_refused_without_a_traceback errors the same way.
- Finding 5 (AC-019): TestItemIsNotAnItemId. Fail: `log ... --item F-001` gives `0 != 1 : F-001: logged`; `task F-001 --item F-001` says `no slice 'F-001' in build/F-001/plan.md; slices: S1, S2` and `task mvp --item mvp` says the same: neither names `--feature` or `--milestone`. `lesson` has no `--item`, so argparse already refuses it (only stderr): that test passes and cannot see the message.
- Finding 6 (AC-016): TestBareHeading. Fail: `###` then a real criterion gives has_criteria False (`False is not true`); bare `###` between two items the same; a bare `###` with no criterion gives True (`True is not false`).
- Finding 7 (AC-009): TestChecklistSpacing. Fail: `OPEN    Open one (Q-001)` (4 spaces, stage uses 3); empty checklist prints `MISSING checklists/F-001.md lists the points to settle (none yet)` instead of OPEN. No existing test expected MISSING from `checklist`.

Corrected existing tests (contradicted findings 2 and 3):
- tests/test_chef.py: new helper `write_plan(cmd, root, item, ids)`; test_a_question_found_during_build_pauses_the_item_until_settled gets a plan listing S1 and S2.
- tests/test_flows.py: the retro test adds S1 to the MVP plan before `add-question --item S1`.
- tests/test_s2_layout.py: test_ac_020_a_question_found_during_build_stores_feature and test_ac_020_a_question_found_during_build_stays_open_and_blocks use a feature at building with a plan; test_ac_020_a_question_with_an_item_is_accepted_at_settled_or_later is now ..._accepted_only_at_building_with_a_plan_that_lists_it (fails today: `0 == 0 : Q-001` at settled).
- tests/test_s2_r3.py: test_ac_020_gap_refuses_the_same_titles uses a real item, so the title is the only fault.
- tests/test_s3_r2_verify.py: the empty checklist test now expects refusal with `chef.py checklist F-001` (fails today: `0 != 1 : F-001: exploring -> shaping`).

Full suite: besides the failures above, these fail before and after my change, on environment grounds (Windows paths, plugins installed, dashboard): test_dashboard_escapes_and_shows_next_move, test_dashboard_has_a_theme_switch, test_ten_commands_plus_the_shared_rules_skill, test_the_builder_never_edits_a_test, test_deps_reports_missing, test_deps_names_the_fallback, test_each_task_gets_a_packet_for_one_fresh_agent (`prompt: Read product\build\...` backslashes), test_skills_reports_curated_and_unknown_ecc_names.

Note: while looking for the has_criteria signature I read one line of scripts/chef.py (pre-existing function); tests rest on the findings only.
