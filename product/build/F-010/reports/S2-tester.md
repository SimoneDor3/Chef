Result: fail

VERIFY, round 1. Full suite: 166 tests, 11 not passing. 9 are the known Windows baseline (lessons.md:17); 2 are new findings below. All 49 tests in tests/test_s2_layout.py pass. Nothing was run with `move-over --yes` on c:\Dev\Chef; every move ran in temp folders.

New tests: tests/test_s2_verify.py (30 tests: move-over twice, no git, dirty or stray file, write error halfway, CRLF, UTF-8, maps and checklists both present, topics without an MVP map, mixed flat and numbered criteria, empty criteria, guard on detect, corrupt product.json, bad `add-question` values).

Failures
- tests/test_s2_verify.py:test_ac_020_an_empty_title_is_refused - AC-020: `add-question --milestone mvp --title ""` exits 0 and writes a question ("Q-001"). Expected refusal. Low: old behaviour may be the same; the owner decides.
- tests/test_s2_verify.py:test_ac_021_a_question_naming_an_unknown_feature_still_names_something_valid - AC-016 "then check passes": a question with `Item: F-099` (no such feature) moves to `Feature: F-099`; `check` then fails with "Feature 'F-099' is not the MVP or a feature" and "refers to unknown F-099". Move-over neither refuses nor sorts it to the MVP. Edge: needs the owner's call (refuse in the list, or move it to `Milestone: mvp`).

Baseline (9, unchanged, none caused by S2 tests)
- test_chef.ChefTest.test_dashboard_escapes_and_shows_next_move, test_dashboard_has_a_theme_switch, SkillsTest.test_every_chef_py_command_named_in_skills_and_design_exists, test_ten_commands_plus_the_shared_rules_skill, test_flows.FlowTest.test_the_builder_never_edits_a_test: cp1252 UnicodeDecodeError / WinError 5.
- test_each_task_gets_a_packet_for_one_fresh_agent: path separators `\` against `/`.
- test_skills_reports_curated_and_unknown_ecc_names: bundled plugins found, not missing.
- test_deps_reports_missing, test_deps_names_the_fallback: still baseline, but their output now is the guard text "product is in the layout of an earlier Chef. Run /chef:start..." because `deps` run with no `--dir` reads `./product` of c:\Dev\Chef, which is still the old layout. `deps` does not need a product, yet the guard blocks it (tests/test_chef.py:409, tests/test_flows.py:171). Goes away after the move-over on Chef's own folder; check again then.

Notes
- Guard, one error before argparse: `add-question` with no arguments exits 2 with usage, not the guard text. Argparse runs first; no fix asked.
- Not tested: AC-021 `next` interview on Chef's own folder (S2 ends with the owner's yes to `move-over --yes`, not mine to run).
