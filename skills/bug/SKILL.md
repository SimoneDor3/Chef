---
name: bug
description: Chef's short path from a bug to a fix - reproduce it as a failing test, fix, review, commit. If the fix would change decided behaviour, it becomes an idea instead. Use when the owner reports something broken in what was built.
argument-hint: "<text>"
---

# /chef:bug

Load the `chef` skill first. The bug: $ARGUMENTS

1. Find what it touches: the feature, its acceptance criteria, the accepted decisions.
2. **Decided behaviour?** If the fix would change what an acceptance criterion or an accepted
   decision says, it is not a bug: hand it to `/chef:idea` and stop.
3. Otherwise, with Ponytail on (`/ponytail full`):
   - find the cause with `mattpocock-skills:diagnosing-bugs`; log each agent as in `/chef:build`
     (`chef.py log "..." --kind bug --feature <feature> --phase ... --agent ...`);
   - a fresh Chef `tester` reproduces it as a failing test from the bug report alone; commit it;
   - a fresh Chef `builder` fixes it with the smallest change and never edits the test; the build
     fixer from `toolset.json` if the build breaks;
   - run all tests; Chef's `security-reviewer` and the language reviewer check the diff;
   - `/ponytail off`.
4. Show the owner the test and the fix. Commit on their yes, with a message naming the bug.
5. Session note, `dashboard`, next move.
