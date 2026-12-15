Result: fail

Tests written: tests/test_s3_r2.py (14 tests). 8 fail, 6 pass. No existing test contradicts a finding, so none was changed.

Failing, for the right reason (missing behaviour):
- tests/test_s3_r2.py TestQuestionWithoutItemDuringBuild.test_ac_009_a_question_without_item_at_building_is_blocking_and_on_the_checklist (finding 2): `AssertionError: ('F-001', 'no', 'open') != ('F-001', 'yes', 'open')`; Blocking is no.
- tests/test_s3_r2.py TestQuestionWithoutItemDuringBuild.test_ac_009_a_question_without_item_at_building_blocks_shipped_and_next_says_explore (finding 2): refusal of `stage F-001 shipped` does not name Q-001; it lists only summary.md and retro.md.
- tests/test_s3_r2.py TestShapingNeedsTheChecklist.test_ac_004_a_complex_feature_without_a_checklist_file_cannot_move_to_shaping (finding 4): `stage F-001 shaping` returns 0 for a complex feature with no checklist file, expected 1.
- tests/test_s3_r2.py TestAddQuestionWritesNothingOnFailure.test_ac_009_a_checklist_that_cannot_be_written_leaves_no_question (finding 5): `PermissionError: [Errno 13]` uncaught from add-question (checklists/F-001.md is a folder); the question file was already written.
- tests/test_s3_r2.py TestAddQuestionWritesNothingOnFailure.test_ac_009_an_unreadable_checklist_never_leaves_a_question_without_its_point (finding 5): `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff` uncaught; the question file was already written.
- tests/test_s3_r2.py TestAddQuestionWritesNothingOnFailure.test_ac_009_a_refused_item_leaves_no_question_and_no_checklist_point (finding 1): `--item S9` returns 0, expected non-zero. Same cause as the existing test_s3_verify.py test_ac_009_an_item_the_plan_does_not_have_is_refused.
- tests/test_s3_r2.py TestAddQuestionWritesNothingOnFailure.test_ac_009_every_question_has_its_checklist_point_after_a_refusal_and_a_success (finding 1): `['Q-001', 'Q-002'] != ['Q-002']`; the refused item left Q-001.
- tests/test_s3_r2.py TestChecklistLabels.test_ac_009_checklist_labels_are_aligned (finding 6): `text starts in columns [7, 8]`. `OPEN   ` and `PASS   ` are 7 wide, `MISSING ` is 8.

Passing already (guards):
- tests/test_s3_r2.py TestNoScreensNextMove (finding 3): the dashboard check command for the unshipped MVP is `/chef:build mvp`, never `/chef:design`. `next` never reaches a feature while the MVP is unshipped, because it always picks `mvp`. I found no public route to the failing path in finding 3. Question for the orchestrator: which command or screen shows it? Without that, I can't write a test that fails.
- tests/test_s3_r2.py TestShapingNeedsTheChecklist: a small feature needs no checklist file, and a complex one shapes once the file exists.
- tests/test_s3_r2.py TestChecklistLabels: checklist uses only the words `OPEN`, `PASS` and `MISSING`. `MISSING` is what `stage` prints for a failed check; the finding names only PASS and OPEN. If `stage` should print other words, say which.
- tests/test_s3_r2.py TestQuestionWithoutItemDuringBuild: before building, a question without `--item` stays non-blocking.

Full suite: 284 run, 11 failures and 6 errors.
- My 8 failing tests, plus the existing test_s3_verify.py test_ac_009_an_item_the_plan_does_not_have_is_refused (finding 1).
- Not S3 findings, I did not investigate them: test_chef.ChefTest.test_deps_reports_missing, test_dashboard_escapes_and_shows_next_move, test_dashboard_has_a_theme_switch, test_chef.SkillsTest.test_ten_commands_plus_the_shared_rules_skill, test_flows.FlowTest.test_deps_names_the_fallback, test_each_task_gets_a_packet_for_one_fresh_agent, test_skills_reports_curated_and_unknown_ecc_names, test_the_builder_never_edits_a_test.
- The packet-path failure is a `\` against `/` mismatch on Windows. The test_the_builder_never_edits_a_test error is a `PermissionError` when it deletes a `.git` object.

Finding 7 is a DESIGN.md wording fix with no test.
