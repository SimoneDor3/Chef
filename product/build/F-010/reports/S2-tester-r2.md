Result: fail

Suite: 191 tests, 4 failures, 5 errors. All S2 tests (test_s2_layout, test_s2_verify, test_s2_r3, test_s2_r4) pass. Findings 1 to 10 of S2-findings-r1.md hold (r3 tests plus my edge cases).

Test fixed:
- tests/test_s2_r3.py:185 test_ac_016_lf_checklists_stay_lf: the note was right. write() (tests/test_s2_layout.py:49) writes CRLF on Windows, so the LF test ran on CRLF input. The test now rewrites maps/*.md to LF bytes and recommits before move-over. Passes.

Tests added: tests/test_s2_r4.py (AC-016 move-over twice changes nothing; AC-016 listing writes and commits nothing; AC-020 add-question refuses a tab-only title and a title with a bare CR). All pass.

Failures left (9), none in S2 tests:
- tests/test_chef.py:411 test_deps_reports_missing, tests/test_flows.py:172 test_deps_names_the_fallback: `deps` runs with cwd c:\Dev\Chef, whose own product/ is still the old layout. Guard (scripts/chef.py:2450) stops it: "product is in the layout of an earlier Chef. Run /chef:start". `deps` and `settings` read only --project, never product/. Passes from another cwd. Question for the owner: should `deps` and `settings` be exempt from the guard? Or is the fix the move-over on Chef's own folder (the slice's last step)? Not a gap for S2 tests, but it blocks `deps` in Chef's own folder until then.
- tests/test_chef.py:381 test_dashboard_escapes_and_shows_next_move; tests/test_chef.py:533 test_ten_commands_plus_the_shared_rules_skill; tests/test_chef.py:539 test_every_chef_py_command_named_in_skills_and_design_exists: UnicodeDecodeError, cp1252 in `read_text()` with no encoding (Windows). Test side, not S2.
- tests/test_flows.py:430 test_each_task_gets_a_packet_for_one_fresh_agent: expects `prompt: Read product/build/F-001/tasks/S1-tester.md`, gets backslashes (`product\build\...`). Windows path separator, not S2.
- tests/test_flows.py:157 test_skills_reports_curated_and_unknown_ecc_names: expects "MISSING grilling", but grilling is installed here. Machine-dependent, not S2.
- tests/test_flows.py:31 test_the_builder_never_edits_a_test: tearDown `shutil.rmtree` fails on Windows (read-only git files). Not S2.

Observation, not a failure: a checklist with mixed line endings (first line CRLF, rest LF) is written all CRLF. AC-016 and finding 8 do not say what mixed input should do.
