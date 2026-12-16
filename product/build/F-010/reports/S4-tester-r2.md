Result: pass
VERIFY step, round 2. Full suite: 438 tests, 8 failures/errors, all the Windows baseline (test_dashboard_escapes_and_shows_next_move, test_dashboard_has_a_theme_switch, test_ten_commands_plus_the_shared_rules_skill, test_the_builder_never_edits_a_test, test_deps_reports_missing, test_deps_names_the_fallback, test_each_task_gets_a_packet_for_one_fresh_agent, test_skills_reports_curated_and_unknown_ecc_names). tests/test_s4_r2.py 29 tests, all pass; test_s4_items.py and test_s4_verify.py pass.
Findings 1 to 4 fixed: no failing test, no medium or higher defect, no low defect found.
Added 5 edge tests in tests/test_s4_r2.py (TestR2Edges), all pass: change put back closes the open approval (F1); approve twice keeps approval (F1); a changed split refuses every piece (F1); capital piece letter next to valid pieces fails check (F3); piece with no question not paused (F2 guard).
Low defects: none.

---- TESTS step report (old text) ----
Result: pass
TESTS step: tests written, 11 fail for the right reason. Full suite: 433 tests, 19 failures = 8 Windows baseline + 11 new. tests/test_s4_items.py and tests/test_s4_verify.py (now 23 tests, the code-fence and six-at-once tests removed) pass; no test contradicted findings 1 to 4.
tests/test_s4_r2.py: 23 tests, 12 pass (guards), 11 fail:
- F1 test_ac_013_a_piece_added_after_the_yes_opens_the_approval: `plan F-001` output has no "split changed since"; approval kept.
- F1 test_ac_013_a_criterion_moved_between_pieces_opens_the_approval: same.
- F1 test_ac_013_a_piece_removed_after_the_yes_opens_the_approval: same.
- F1 test_ac_013_a_piece_renamed_by_id_opens_the_approval: same.
- F1 test_ac_013_a_whole_item_turned_into_a_split_opens_the_approval: same.
- F1 test_ac_013_approve_again_approves_the_new_split_and_tasks_run: same (first assert, before the re-approve).
- F2 test_ac_013_a_question_on_the_item_pauses_its_pieces_after_the_split: task for F-001.1a prints the packet, no "paused by" while the question on F-001.1 is open.
- F3 test_ac_013_a_capital_letter_piece_without_a_split_note_fails_check_as_a_wrong_piece_id: `check` gives "0 != 1 : 0 problem(s)". With a split note it is already reported; only the bare `- F-001.1A Title - how` line slips.
- F4 test_ac_013_an_item_listed_whole_and_split_fails_check_naming_the_item: "0 != 1 : 0 problem(s)".
- F4 test_ac_013_an_item_listed_whole_and_split_refuses_the_approval: "0 != 1 : F-001: plan and crew approved".
- F4 test_ac_013_the_whole_line_after_the_pieces_fails_too: "0 != 1".
Guards that pass (must keep passing): title, how text, piece order, criteria order inside a piece need no new yes; plan without a split stays approved; old approval record with only date and crew stays approved; unchanged split stays approved; other items go on after a question on a split item; question on one piece pauses only it; small-letter piece passes; one item whole and another split passes.
Note: the F2 test opens the question on F-001.1 while the plan lists it whole, then splits and re-approves (add-question refuses an id the plan does not list).
