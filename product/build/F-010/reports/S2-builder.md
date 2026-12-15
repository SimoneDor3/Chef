Result: pass

S2 stored layout and the move-over. `move-over --yes` NOT run on Chef's own folder: it waits for the owner's yes.

## Tests

- `python -m unittest discover -s tests`: 127 passed / 136. The 9 left are the 9 Windows failures recorded before the slice (names match S2-tester-r2.md). `tests/test_s2_layout.py`: all pass.
- With `PYTHONUTF8=1`: 131 / 136; the 5 left are in the same 9.
- test_deps_reports_missing and test_deps_names_the_fallback now fail for a second reason: they run `deps` without `--dir` from the repository root, so the guard stops on Chef's own old-layout `product/`. On Linux they would pass before S2 and fail until the move-over is applied here.

## Files

- scripts/chef.py: stages, checklists, Milestone/Feature, Items, items.json, topics removed, `old_layout`, `move-over`, guard in `main`.
- scripts/dashboard/app.js, app.css: open questions grouped by the MVP or the feature, in place of topics (`node --check` passes; not looked at in a browser).
- templates/: question, screen, map, feature, build-plan, product/README, product/design/README; product/checklists/README.md new; product/topics.md and product/maps/ removed.
- skills/ (start, discover, chef, approve, idea, build, design) and README.md: only removed commands, stored names, the move-over step in /chef:start, the sorting step in /chef:discover.

## Tried on a clone of this repository (scratch folder)

- `move-over --yes`: 48 changes, one commit, clean tree, sessions/reports/tasks untouched, `next` says to sort 13 questions; `check` reports only separation problems.
- A failing pre-commit hook: every file restored, exit 1, git's message shown; an empty `checklists/` folder stays behind.
- On the own folder: the dry run lists the same 48 changes and writes nothing.

## For the reviewers and the orchestrator

- Before `--yes` here, commit the work in progress: a dirty tree is refused. Until then the repository's chef.py refuses every command but `detect` and `move-over` on `product/`, so `guard` and `log` need the installed plugin.
- `detect` is not stopped: /chef:start runs it first. `deps`, `settings`, `scan` and `skills` are stopped, as the plan says every command.
- New field `| Moved from | topic x |` on a question that named neither the MVP nor a feature: `next` proposes the sorting while one is still on the MVP and not dropped. Nobody decided this marker; the criteria only ask for the proposal.
- exploring to shaping has no check and `next` proposes it through /chef:discover: S3 adds the check and /chef:shape.
- templates/feature.md already has `## Items` (planned for S4): criteria under the old heading are no longer read.
- The `gaps` topic becomes an open point on the MVP's checklist, as the rule for topics says. The owner can mark it out.
- The move stops, before writing, on a topics.md row it cannot read, on a file that exists in both layouts, and on both headings in one file.
- product/README.md of a moved product still names topics.md and maps/: the criteria do not list it, so it is untouched.
