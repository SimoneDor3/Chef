Result: fail

Suite: `python -m unittest discover -s tests` ran 284 tests before my file: 8 fail, all on lessons.md's known Windows list (encoding cp1252 in test_dashboard_escapes_and_shows_next_move, test_dashboard_has_a_theme_switch, test_ten_commands_plus_the_shared_rules_skill; WinError 5 in test_the_builder_never_edits_a_test; bundled plugins present in test_deps_reports_missing, test_deps_names_the_fallback, test_skills_reports_curated_and_unknown_ecc_names; path separator in test_each_task_gets_a_packet_for_one_fresh_agent). Nothing beyond that list fails. All round 1 finding tests (tests/test_s3_r2.py) pass; findings 1 to 7 hold.

New tests: tests/test_s3_r2_verify.py, 15 tests (item id exactness, refusal names plan items, item before a plan exists, DESIGN.md example id accepted, no skill shows `--item F-NNN.n`, two questions without item, non-ASCII title, milestone question at building, empty checklist, settling complex without checklist, aligned labels with non-ASCII and long points, MVP labels). 14 pass, 1 fails.

Failure:
- tests/test_s3_r2_verify.py test_ac_004_a_checklist_file_that_is_a_folder_is_refused_without_a_traceback (AC-004): `chef.py stage F-001 shaping` crashes when `checklists/F-001.md` cannot be read. Error: `PermissionError: [Errno 13] Permission denied: '...\checklists\F-001.md'` at scripts/chef.py:366 (`map_points`, reached from `move_checks` :300, `cmd_stage` :947). Expected: exit 1 with a message, as `add-question` does for the same file. Low priority: the file is a folder, an unreadable file gives the same traceback.

Not defects (noted): `--item "S2 "` with trailing or leading space is accepted (trimmed). Criteria are silent on it.
