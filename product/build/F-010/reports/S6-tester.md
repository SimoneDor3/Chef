Result: pass

Tests written; each new test fails for the missing behaviour. Suite: 583 tests, 61 not passing = the 8 Windows failures of S4-note.md + 50 new tests (44 fail, 6 error on a missing key or file) + 3 corrected tests in test_flows.py (they expect the new names). No product code written; nothing written in product/ but this report.

## Files

- tests/test_words.py: AC-018, drift test. 18 tests. Reads `_Avoid_:` words, scans skills/, agents/, templates/, DESIGN.md, README.md, scripts/chef.py, scripts/dashboard/ (not vendor/, not __pycache__). Whole words, any capitals, plural, split at `_`; `GLOSSARY-MAP.md` is not a word. Fails now: `test_ac_018_chef_files_hold_no_avoided_word` lists 369 hits per file and word with line numbers (chef.py: slice 128, map 44, gap 29, topic 20, design locked 1; app.js, app.css, agents, skills, templates, README, DESIGN.md). 16 tests of the scanner on temp files pass.
- tests/test_words.py:EXCEPTIONS: 16 entries (file, text, reason), cap 20, each text exact and never a bare word. An unused exception fails the test. The builder must leave these texts in place and may not add to the list (report a need instead):
  - app.js `.map(`, `.slice(`; app.css `gap:`; agents/code-reviewer.md `.map(`, `spread, map, filter`.
  - chef.py (move-over, old names it reads): `"discovering"`, `"scoped"`, `topics.md`, `maps/`, `"maps"`, `slices.json`, `## Slices`, `"Slices"`, `"Topic"`, `# Map:`, `"slice"` (old activity key).
  - `test_ac_018_every_exception_is_still_used` fails now only on `scripts/chef.py` `# Map:`: the move-over must write the new title by replacing the text `# Map:` (so that text exists in chef.py). If it is done another way, report it; the entry changes.
- tests/test_s6_words.py: points 5 to 12, AC-003, AC-009, AC-018 (messages). 58 tests. Uses a copy of the S2 old-layout fixture for the move-over title.
- tests/test_flows.py: words corrected only: `build["slices"]`->`build["items"]`, `build["slice"]`->`build["place"]` (3 places), `e["slice"]`->`e["item"]`, and the next-move strings `slice S1/S2` -> `item S1/S2` (6 places). 3 tests now fail until the build: test_dashboard_shows_board_build_phase_and_plain_words, test_dashboard_names_slices_and_titles_ids, test_the_next_move_follows_the_build. Fixtures of the old layout (test_s2_*) keep their old words.

## Names the builder must use (read by the tests)

- Dashboard state of a running build (`builds[i]`): plan items under `items` (was `slices`; each `{id, title, state, ...}`), place in the plan `[2, 4]` under `place` (was `slice`). Neither `slices` nor `slice` may remain. Kept names: `board` (label, stage), `inbox` kind `ready` with `from`/`to`, `questions` (groups with `items[].id`), `builds[i].trail`, `.team`, `.tokens.total`, `state.questions`.
- activity.jsonl, new lines: `feature` (F-NNN) or `milestone` (`mvp`) for the home, `item` (S1, F-004.1) for the plan item; never `slice`; `item` never holds `mvp` or F-NNN. Every line but kind `start` has a home. Old lines (`item` = home, `slice`) are read as before.
- `chef.py cost`: heading `by item` (was `by slice`).
- Packet: first line `# Task: Tester, item S1` (`, round 2` after for later rounds); rows `| Item | S1 |` and `| Feature | F-001 |` or `| Milestone | mvp |`, no `| Slice |`; tester text "Write tests that fail until this item works"; report line offers `Result: question`, not `gap`.
- Retro heading `## Questions that reached build` (template and output). Next-move text: `item S1: ...`, `Tester at work on item S1 (Tests first); ...`, `item S2 failed its checks 3 times`. Errors: `no item 'S9' in build/...`, `item S2 is paused by Q-...`.
- Help: `--feature F-NNN` (metavar), not `--feature ITEM`, for every command with `--feature`.
- `templates/checklist.md` exists, `templates/map.md` gone.
- skills/build: `- F-NNN.n Title` (not `- S1 Title`); `Result: pass | fail | question`; a changed split needs a new yes beside "A crew change later needs a new yes". Agents that give the Result line: "`Result: pass`, `fail` or `question`". No `chef.py <command> <item>` in skills, agents or README (use `<milestone | feature>`). skills/chef lists "Idea, Exploring, Shaping, Settled, Designing, Designed, Building, Shipped" (no "Design locked").
- Open question with no valid home (unknown feature, or no home row): its `id` appears in `state.questions[].items`; the dashboard does not go fatal.

## Failures now (expected, by test, with the missing behaviour)

- test_words.py: test_ac_018_chef_files_hold_no_avoided_word: 369 avoided words (list in the error). test_ac_018_every_exception_is_still_used: unused `('scripts/chef.py', '# Map:')`.
- test_s6_words.py TestStageLabels: board labels `[..., 'Design locked', ...] != [..., 'Designed', ...]`; ready card `('Designing', 'Design locked') != ('Designing', 'Designed')`; `'Design locked' unexpectedly found` in chef.py; skills/chef lacks the eight stage words.
- TestPackets (8): `'# Task: Tester, slice S1' != '# Task: Tester, item S1'`; `'| Item | S1 |' not found`; `'`Result: question`' not found`; avoided words in plan-planner.md.
- TestHelpAndMessages (7): help of add-feature line 12 `slice`; `--feature ITEM` in help; `refused: slice S2 is paused by`; `no slice 'S9' in build/F-001/plan.md`; `/chef:build F-001 / start slice S1` not `item S1`.
- TestLogLines: KeyError 'feature' / 'milestone' (new lines not written); `'by item' not found` (cost prints `by slice`); `F-001: 10,000 tokens` instead of 15,000 (new-key lines not counted by cost, retro, dashboard, next); `KeyError: 'items'` (build state); `'slices' unexpectedly found`; cost of Chef's own F-010 build prints `by slice`.
- TestRetro: `'## Questions that reached build' not found`. TestChecklistWords: `templates/checklist.md is missing`; README has no `checklist`; session template `[(1, 'topic'), (5, 'topic')]`. TestMoveOverTitle: `checklists/mvp.md: '# Map: the MVP'`.
- TestSkillsAndAgents (6) and TestNoHome (2: `the open question is only counted, not shown`).

Guards that already pass (they hold behaviour that must stay): old lines never rewritten; a checklist with its own title keeps it; moved checklist keeps its points; session notes, old reports and activity log unchanged by the move-over; a closed question with no home is not shown; a question with a home is shown once.

## Notes

- Baseline 8 failures unchanged (listed in S4-note.md): test_dashboard_escapes_and_shows_next_move, test_dashboard_has_a_theme_switch, test_ten_commands_plus_the_shared_rules_skill, test_the_builder_never_edits_a_test, test_deps_names_the_fallback, test_deps_reports_missing, test_each_task_gets_a_packet_for_one_fresh_agent, test_skills_reports_curated_and_unknown_ecc_names.
- `test_s6_cost_of_chefs_own_build_counts_both_kinds` runs `chef.py cost F-010` on c:\Dev\Chef\product (read only) and compares the total with old and new lines added up. Fails now on `by slice`; the total itself is already right.
- Old reports saying `Result: gap` are read as `question`: no chef.py reader exists, so no test; a skill sentence about old reports would need an exception (report it to the tester).
- Tests of `plain English copied from elsewhere` kept short on purpose: agents/pr-test-analyzer.md ("Coverage Gaps"), agents/a11y-architect.md ("Bridge the gap", "Map out"), skills/codebase-onboarding ("map", 4 places) get no exception; reword them. If a rewording is silly, report it.
