Result: fail

Round 2 findings of S3, gathered by the orchestrator: the last round. All in scripts/chef.py unless named.

1. (medium, security) A question on a feature labelled MVP while the MVP is at building counts for the
   MVP's build: recorded as found during build, a point on checklists/mvp.md, blocks `stage mvp shipped`.
2. `add-question --item` is only for a running build: refused, with a plain message, unless the feature
   (or the MVP) is at building and its plan lists that item. Existing tests that use `--item` without
   such a plan need a plan in their setup.
3. `stage <feature> shaping` is refused for a complex feature whose checklist lists no points, the same
   as when the file is missing; `stage` and `next` say the same.
4. A checklist path that cannot be read (a folder, a locked file) gives a plain message, never a
   traceback. Test exists: test_ac_004_a_checklist_file_that_is_a_folder_is_refused_without_a_traceback.
5. `log`, `lesson` and `task` refuse `--item F-010` or `--item mvp` and say to use `--feature` or
   `--milestone`.
6. `has_criteria`: a bare `###` line never swallows the next line.
7. `checklist` prints PASS and OPEN with the same spacing as `stage`; the existing test that expects
   MISSING changes.
8. DESIGN.md names the plan's items one way in its examples, F-004.1 (S1, S2 live on only inside this
   running build).

Not taken: picking commands from check wording (fragile, correct today), missing docstrings.
