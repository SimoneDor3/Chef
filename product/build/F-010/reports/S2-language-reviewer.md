Result: pass
- Checked by moving a copy of the old-layout product folder (6754d17) in a temp git repo: dry run listed 47 changes, `--yes` made one commit, `check` shows only the "separation" errors (the Chef kit path), `next` proposes `/chef:discover mvp`. Nothing run on c:\Dev\Chef.
- Low: decided questions also get `Moved from` and are counted by `next` ("sort the 13 question(s)", Q-001, Q-003, Q-004 and others are decided): scripts/chef.py:1011 (`to_sort`) and :1536 (only `dropped` is excluded). A decided question needs no sorting.
- Low: moved checklist files lose their CRLF line endings: scripts/chef.py:1514-1515 builds the new text with read_text, and :671 only restores CRLF when the target file already existed (`before[path]` is None for the new path).
- Low: `rel = lambda ...` assigned to a name (PEP 8 E731): scripts/chef.py:1492 (also :620, :879, older).
- Low: `s in list(OLD_STAGES)` builds a list per call, `s in OLD_STAGES` does it: scripts/chef.py:1435, :1494.
- Low: `except BaseException` in `apply_move_over` turns Ctrl-C into a `SystemExit` message: scripts/chef.py:1612 area. Files are put back, so harmless; `except (Exception, KeyboardInterrupt)` with a re-raise is clearer.
- Low: rollback leaves empty folders it created (for example `checklists/`): scripts/chef.py `apply_move_over` except block. Git ignores them.
- Low: `closer()` returns `" F-001"` with no command for target `shaping`: scripts/chef.py:1903 (`.get(target, "") + f" {item}"`). It did the same for `discovering`; not new.
- Tests (python -m unittest discover -s tests): 4 failures, 5 errors on this Windows machine. Causes seen: `read_text()` without encoding in tests/test_chef.py:539 (cp1252 UnicodeDecodeError), `\` against `/` in the task prompt in tests/test_flows.py:430, temp .git files that cannot be deleted in test_flows.py:31, `deps` tests that read the machine's installed plugins. None is in chef.py's new code, and I did not compare with a clean checkout.
