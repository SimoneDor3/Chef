Result: pass

TESTS step, round 2: tests/test_chef.py and tests/test_flows.py moved to S2's layout. Run against today's chef.py (in a scratch copy), 23 failures and 8 errors in these two files, all from missing S2 behaviour (argparse rejects `settled`/`exploring`/`--milestone`; `checklists/` and `## Items` absent; `Milestone` field missing). 9 of those are the Windows failures that fail before any change (test_dashboard_escapes_and_shows_next_move, test_dashboard_has_a_theme_switch, SkillsTest x2, test_the_builder_never_edits_a_test, test_deps_reports_missing, test_deps_names_the_fallback, test_each_task_gets_a_packet_for_one_fresh_agent, test_skills_reports_curated_and_unknown_ecc_names).

## Blocker outside my task (fix before the build step)

- product/build/F-010/reports/S2-tester-tests.md and S2-tester.md (round 1) contain the sample product's name. `chef.py check` reports a separation problem ("mentions" the name) for both, so every test that runs `check` on a temp product exits 1 (test_init_creates_skeleton, test_drop_keeps_the_file_and_the_id, test_proposed_then_accepted, test_later_feature_gets_a_stage..., TestProductFolder and TestMoveOver in tests/test_s2_layout.py, and more). With both files removed the baseline is the 9 Windows failures only. I did not edit them: the task does not name them. Reword the name out of them (or have the owner say so) before VERIFY.

## Changes

- tests/test_chef.py: new helpers `set_criteria(path, fid, text)` (writes one item `### F-NNN.1` with one criterion under `## Items`, whatever the template looks like) and `screen_text(item, status, name)` (a screen with `Milestone: mvp` or `Feature: F-NNN`). `q()` uses `--milestone mvp`. `make_scope_ready` no longer touches topics; `write_map` writes `checklists/<item>.md`. `start_discovery` moves to `exploring`; new `start_shaping` sets `shaping` through product.json (S2 states no check for exploring to shaping, so no test depends on one).
- tests/test_chef.py renamed: test_drop_refused_once_settled, test_settling_passes_when_ready, test_settling_needs_a_checklist_with_nothing_open, test_a_small_feature_needs_no_checklist_a_complex_one_does. Stage words: discovering to exploring, scoped to settled (reached through shaping).
- tests/test_chef.py:test_check_catches_bad_stage_and_label: the bad label now sits on a feature file (`| Label | soon |`), because the topic label check is gone.
- tests/test_chef.py:test_a_gap_found_...: question stores `Milestone: mvp`, no `Item`; point lands in `checklists/mvp.md`; the "no checklist" message is checked for `checklists/mvp.md`, not the full old text.
- tests/test_chef.py:test_settling_needs_...: "no open point on the <word> (Payments" matched by regex, because the word `map` may stay until S6.
- tests/test_flows.py: imports the two helpers; `criteria()` uses `set_criteria`; new `set_stage` helper; plan text goes under `## Items` (inserted after the heading, not after the old `TODO: small slices` line); `items.json` asserted and `slices.json` asserted absent; screens use `screen_text`; `add-question --milestone mvp`; stage steps `exploring`, then shaping by product.json, then `settled`.
- Board test: the old assertion for the label "Scope locked" is now `[st["stage"] for st in board] == chef.STAGES` (labels belong to S6, AC-003 dashboard labels).

## Assertions dropped (topic behaviour S2 removes)

1. tests/test_chef.py:test_init_creates_skeleton: `Product.topics()` is `["stack"]`.
2. test_unknown_topic_refused (whole test).
3. test_add_topic_with_label (whole test).
4. test_topic_status (whole test).
5. test_add_topic_refuses_table_breaking_text (whole test).
6. test_topic_status_only_changes_its_own_row (whole test).
7. test_scope_refused_says_what_is_missing: `"not yet: stack"` (topic check).
8. test_check_catches_bad_stage_and_label: the topic label `soon` check (replaced by the feature-label check above).
9. test_next_move_follows_the_flow: `next` is `/chef:discover stack` while exploring (a topic).
10. tests/test_flows.py:test_journey_new_product...: `topic stack covered`.

## Assumptions the builder must match (say if wrong)

1. `next` and the inbox card name the question's milestone or feature where they named the topic: `/chef:discover mvp` for a question on the MVP (test_next_move_puts_waiting_decision_first, test_dashboard_inbox..., test_journey_continue_names_the_next_move).
2. `waiting_on_owner` and `next` keep the wording `ready to be settled` / `/chef:approve mvp` for shaping to settled, and `/chef:design system` after settled.
3. `drop` allows idea and exploring only.
4. `gap mvp` stores `Milestone: mvp` (AC-020); `gap F-NNN` stores `Feature:` (round 1).
5. Settling the MVP keeps the old checks minus topics (vision, mvp.md, MVP feature with criteria, toolset.json, checklist, no blocking question, no proposed decision).
6. `add-feature` may keep `## Acceptance criteria` in its template until S4; `has_criteria` reads only `## Items`, so the tests write criteria with `set_criteria`.
7. The plan template has an `## Items` heading followed by `## Risks`.
8. Dashboard state keys (`slices`, `items`, `board[].stage`) keep their names in S2.
9. `map`, `gap`, `/chef:discover`, `lesson --item` and `--slice` keep their names (orchestrator's note).

Files: C:\Dev\Chef\tests\test_chef.py, C:\Dev\Chef\tests\test_flows.py.
