Result: pass

All product work of S6 is done. The clean-up of two tests in tests/test_s6_words.py was corrected by the tester (51c7879).

## Commands

- `python -m unittest discover -s tests`: 583 tests, 575 pass. 8 not passing = the 8 baseline Windows failures of S4-note.md. No new failure.
- tests/test_words.py: 18/18. No word left, all 16 exceptions used, none added.
- `node --check scripts/dashboard/app.js`: ok. Page rendered in node with a stub DOM (not a browser) from a temp product with old and new log lines, a paused item, a stuck item, a plan to approve and a question with no home: 8 views, no exception, no `undefined`.

## Files

- DESIGN.md, README.md, NOTICE-ECC.md (records that a few words were changed in the copied files)
- scripts/chef.py, scripts/dashboard/app.js, scripts/dashboard/app.css
- agents/*.md (all 12); skills: approve, bug, build, chef, codebase-onboarding, design, explore, idea, shape, start
- templates/map.md -> templates/checklist.md (git mv, so the rename is staged); build-plan, build-summary, question, retro, session, task, product/README, product/sessions/README
- .claude-plugin/plugin.json, catalogue.json: one old word each in a description (outside the drift test)

## For the reviewers

- scripts/chef.py `todays_keys`: old activity lines get today's keys when read, in `events()` only, so cost, retro, next and the dashboard share one path. The file is never rewritten.
- scripts/chef.py: the variable and argument that hold the MVP or a feature are now `home` (was `item`); `item` is only the item of a plan. Most of the diff is this rename.
- Dashboard state, beyond the names in S6-tester.md: `builds[]` and `inbox[]` name the MVP or the feature under `home` (was `item`); the stuck card and each team member name the plan item under `item`; the card kind `gap` is `question`. No test reads these.
- `product.json` `reopened[].item` keeps its key (point 10).
- Move-over: only a title line that starts with `# Map:` changes; the list says ", titled Checklist". The `Moved from` row now reads `topics.md: <id>`; only its presence is read.
- Skills say `<id>` (`mvp` or the feature's id, defined at the top of each) in command lines, not `<milestone | feature>`: an existing test needs `chef.py stage <one word> exploring`.
- skills/build says that a report of an earlier Chef may use another word for `question`, without naming it, so no exception is needed.
- Lines of `add-decision`, `add-term` and of a question raised outside a build still have no home in activity.jsonl, as before. S6-tester.md says every line but kind `start` has one; its test does not run these commands.
- Copied agents and skills: every old word was reworded, none left in.
