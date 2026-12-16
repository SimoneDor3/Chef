Result: fail

Defects
- scripts/chef.py:2449 (guard): stops every command but detect and move-over when ./product is old layout, including deps, skills, scan, which read no product folder. From c:\Dev\Chef (own folder still old) tests test_chef.ChefTest.test_deps_reports_missing and test_flows.FlowTest.test_deps_names_the_fallback / test_skills_reports_curated_and_unknown_ecc_names fail with "...layout of an earlier Chef. Run /chef:start". Exempt commands that do not open the product, or the tests must pass --dir to a temp folder.
- tests/test_s2_r3.py:185 test_ac_016_lf_checklists_stay_lf passes alone, failed once in the full run (CRLF in a checklist made from LF maps): flaky, cause not found (likely git autocrlf=true in this checkout and the shared setup).
- Full run on this tree: 5 failures, 5 errors. The remaining errors are Windows-only (cp1252 read_text in tests, WinError 5 deleting .git objects, path separators in the task prompt), not S2 logic; confirm they fail on main too.

Over-engineering (ponytail)
- scripts/chef.py:~1660-1690 apply_move_over: shrink: per-file restore, `made` folder tracking and `stuck` list (~25 lines) duplicate what git already gives, because require_way_back guarantees a clean, fully tracked tree. On error: `git checkout HEAD -- <product root>` + `git clean -fd -- <product root>` + `git reset -q`; drops before/made/stuck. (Keep one message for a failed restore.)
- scripts/chef.py:~1585 `outside` check ("leads outside the product folder"): yagni: nobody puts symlinks in a product folder; delete (4 lines + the file-wide resolve calls).
- scripts/chef.py:409 require_title(text, also=""): yagni: one caller passes also="[]". Always forbid "|[]" in both places, drop the parameter.
- scripts/chef.py home_key(item) and old_home(value): shrink: two helpers map mvp-or-feature to a row key; build the row once, `("Milestone","mvp") if item=="mvp" else ("Feature",item)`.
- scripts/chef.py:~1555 screen change message: shrink: `old_home(...).strip('| ').replace(' | ', ': ')` rebuilds text from a table row; print f"Item: {s['Item']} -> {new}" from the same value used to build the row.
- scripts/chef.py:~1503 topic_point: shrink: sorted refs, scope suffix and to-sort suffix in one f-string expression with three conditionals; split the refs into two lines or drop the `(to sort)` text mark in favour of the existing `Moved from` mechanism used for questions (one to_sort source instead of two).
- tests/test_s2_layout.py, test_s2_r3.py, test_s2_verify.py (1164 lines, named by round): shrink: merge into one tests/test_move_over.py after the build; many cases repeat the same fixture and move-over run.

net: -45 lines possible (code), tests merge not counted.
