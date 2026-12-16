Result: pass

TESTS step, round 1. File: tests/test_s4_items.py (44 tests; 28 fail for the missing behaviour, 16 pass already as guards). Round 1 corrections applied (log/guard test, answered-question test, S4-note point 6 tests, tests/test_s3_r2_verify.py item-example test now allows `--item F-NNN.n`).
Full suite: 386 run, 36 fail or error = the 8 Windows baseline + 28 new. Nothing else fails.
Pass already: whole-item and S-id plans, one-piece split, `before the yes no task`, unlisted id in add-question, add-feature/template items, settling needs criteria, planner without --item, skills/explore (no hand-added checklist line; the skill has none), shape skill has no 'slice'.
Point 6 failures: no-point shaping says `MISSING checklists/F-001.md written: every point...` (no 'at least one point', has 'written'); `task F-001 --item ../../x --role Planner` exits 0 and writes `product\build\F-001\tasks\..\..\x-planner.md`. Log/guard test fails first at `task --item F-001.1a --role Builder` (no slice). Answered-question test fails at add-question (no item 'F-001.1a').

Failing tests, by criterion and exact reason:
- AC-012 tests/test_s4_items.py TestItemsInTheFeatureFile.test_ac_012_check_fails_on_an_item_number_used_twice: `0 != 1 : 0 problem(s)` (check ignores a duplicate item number).
- AC-012 ...test_ac_012_check_fails_on_an_item_heading_that_belongs_to_another_feature: `0 != 1 : 0 problem(s)` (F-001 file holds `### F-002.1`).
- AC-012 ...test_ac_012_the_shape_skill_writes_items_in_the_feature_file_with_their_own_criteria: skills/shape/SKILL.md has no `(?i)order` (items are not said to be ordered).
- AC-013 TestSplit (check): a missing criterion, an unknown criterion, another item's criterion, a split naming no criteria, a split of a missing item, a split of another feature's item, a piece listed twice, the MVP plan with a wrong criterion: all `0 != 1 : 0 problem(s)`.
- AC-013 TestSplit.test_ac_013_a_missing_criterion_refuses_the_approval_and_names_them: `0 != 1 : F-001: plan and crew approved` (approve accepts a split that drops AC-002).
- AC-013 TestSplit (approval and tasks): the_owners_yes_on_the_plan_approves_the_split, the_packet_of_a_piece_stays_inside_the_build_folder: `task F-001 --item F-001.1a` fails with `no slice 'F-001.1a' in build/F-001/plan.md; slices: F-001, F-001` (split ids not read as items).
- AC-013 TestSplit.test_ac_013_the_mvp_plan_looks_the_item_up_in_its_own_feature: same error on `task mvp --item F-001.1b`.
- AC-013 TestSplit.test_ac_013_a_task_for_an_id_the_plan_does_not_list_is_refused: the refusal does not list `F-001.1a` (it says `slices: F-001, F-001`).
- AC-013 TestSplit.test_ac_013_the_piece_keeps_its_own_id_in_the_log_and_the_guard: `log --item F-001.1z` (unlisted id) exits 0, expected 1.
- AC-013 TestCriteriaChangeDuringBuild (4 tests: pauses_only_that_piece, the_feature_stays_at_building, after_the_question_is_answered..., check_still_passes_with_the_open_question): `add-question --feature F-001 --item F-001.1a` fails with `no item 'F-001.1a' in build/F-001/plan.md; items: F-001, F-001`.
- AC-013 TestCriteriaChangeDuringBuild.test_ac_013_the_plan_cannot_change_a_criterion_by_itself: `0 != 1 : 0 problem(s)` (a split naming AC-777 passes check).
- AC-013 TestPlannerInstructions: templates/build-plan.md has no `split of F-NNN.n, AC-` line; agents/planner.md has no split line and no `add-question --feature`; the plan template and planner never tie the owner's yes to the split; skills/shape/SKILL.md never mentions a split.

Notes on reading choices (no gap, stated for the builder and QA):
- "Same criteria" read as in S4-note point 3: the pieces together name exactly the item's criteria; one piece may carry all or some.
- Settling at shaping is tested through `stage <feature> settled` (as S3 does), not `plan --approve`; `plan` at shaping is refused by S3 ("written once it is building").
- Tests asserting wording in skills/agents/templates use loose regexes (split, order, add-question --feature); they check that the instruction exists, not its phrasing.
