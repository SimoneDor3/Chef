Result: pass

TESTS step, round 3. Tests written for findings 1-10; each new test fails on today's chef.py for the missing behaviour (18 failures in the three S2 files, all from the findings). Nothing was run on c:\Dev\Chef itself; all fixtures are in temp folders.

New file tests/test_s2_r3.py (finding, test, exact failure today):
- 1: TestUntrackedAndIgnored x3 (ignored+untracked topics.md deleted; ignored+untracked feature file rewritten; ignored checklists/ written): `0 == 0 : product.json: mvp discovering -> exploring` (move-over --yes goes ahead, should refuse and name the file).
- 2: TestRollback.test_ac_016_a_failed_restore_is_reported_as_failed_with_the_first_error: hook refuses the commit and leaves index.lock so `git reset` fails; output is `move-over failed, every file is back as it was: git commit failed: HOOK-REFUSED`; regex for "restore failed" not found.
- 3: TestListedChangeNotMatching x2 (`|Item|F-002|` odd row; feature file without the criteria heading): pass today (move or named, no silent skip seen). Kept as guards; I could not make a silent skip happen from outside.
- 4: TestRollback.test_ac_016_a_failed_commit_leaves_no_empty_folder_behind: `product/checklists` still listed after rollback.
- 5: TestLaterTopics: `'(to sort)' not found in '- [ ] Billing: How people pay (Q-002)'`. Read as D-027: later topic point carries "(to sort)", MVP topic point does not. If you meant the reverse, say so.
- 7: TestAddQuestionTitle x4 (spaces, line break, pipe, gap with the same titles): `0 == 0 : 'A | B?': Q-001` etc.
- 8: TestLineEndings.test_ac_016_crlf_checklists_stay_crlf: `b'\r\n' not found in b'# Map: the MVP\n...'`. LF case passes.
- 9: TestScreenWithItem: old_layout is False for design/home.md with `| Item | mvp |` (`False is not true`); `status` exits 0, should exit 1 with "Run /chef:start". Move test (screen Item to Milestone/Feature) passes today.
- 10: TestSortingCountsOnlyWhatIsOpen: no open question and no open later topic still gives `sort the 2 question(s) moved to the mvp: ...`; the "interview ends when the last open one is decided" test fails the same way. Two guard tests (one open question, one open later topic still propose) pass.

Existing tests, findings 6 and 7 already had failing tests: tests/test_s2_verify.py test_ac_021_a_question_naming_an_unknown_feature_still_names_something_valid (`1 != 0 : check fails after a move with an unknown feature`) and test_ac_020_an_empty_title_is_refused (`0 == 0 : Q-001`).

Adjusted existing tests:
- tests/test_s2_layout.py test_ac_021_next_does_not_propose_the_interview_when_no_question_is_on_the_mvp: also removes the "(to sort)" point, because an open later topic on the MVP counts as to sort under D-029 (finding 10).
- tests/test_s2_verify.py test_ac_020_a_title_with_table_pipes_...: was "pipe title is accepted and check passes"; now "pipe title is refused and check passes" (contradicts finding 7). The task did not name this one; flagging it.

Suite: python -m unittest discover -s tests, 11 other failures/errors are the Windows ones from r2 (dashboard, SkillsTest, deps, packet, builder-edits-test); not touched.
