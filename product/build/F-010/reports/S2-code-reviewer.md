Result: fail

Defects
- scripts/chef.py:1500-1504 (move_over_plan, topics): the topic's `later` label is dropped; `later` topics become plain `- [ ]` points on the MVP checklist, same as MVP topics. D-027 says later topics become points "to sort". They cannot be told apart, and open ones (e.g. "Gaps found during build") will block `settled` for the MVP (map_checks "no open point"). Seen on a temp copy of Chef's own product folder at 6754d17: `- [ ] Gaps found during build: ...` with no question ref.
- scripts/chef.py:1486-1496 (move_over_plan, maps): a moved checklist is rewritten from `read_text` and goes to a new path with no CRLF snapshot, so `apply_move_over` (scripts/chef.py:1598-1603) writes it with LF even when `maps/X.md` was CRLF. Files rewritten in place keep their endings; moved maps do not.
- scripts/chef.py:1431-1436 (old_layout): detects only maps/topics/stages/question rows/slices.json. A folder with only an old screen `Item:` row, a feature `## Acceptance criteria`, or a plan `## Slices` is reported "already in the new layout" and the guard lets every command run; `has_criteria` (scripts/chef.py:231) then finds no criteria. Low: such a folder only arises from a half-done hand edit.

Checked, no defect
- Temp copy of Chef's own product folder at 6754d17: `move-over` listed 47 changes and wrote nothing; `--yes` made one commit with a clean tree; `next` then proposed the sorting interview (13 questions); `check` had no error other than the separation errors on the temp path.
- Guard refuses every command except `detect` and `move-over`; rollback restores files and resets the index.
- `python -m unittest discover -s tests`: 4 failures and 5 errors. Two failures (test_deps_reports_missing, test_deps_names_the_fallback) are the guard stopping on Chef's own un-moved `product/`: expected until the move-over is applied. The other errors are Windows cp1252 reads, a temp-dir permission error and path-separator/skill-name assertions, not caused by this slice.

Over-engineering (ponytail)
- scripts/chef.py:1431-1436, 1435: `list(OLD_STAGES)` in `in` tests; `in OLD_STAGES`.
- scripts/chef.py:1553-1561: git_or_stop repeats git() (scripts/chef.py:588) with a raising variant; one helper with a `strict` flag, or reuse subprocess.run(check=True) inline.
net: -6 lines possible.
