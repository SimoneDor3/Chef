Result: fail

Slice built. 3 tests are wrong and cannot pass; the tester decides. Nothing committed, no test file touched.

## Tests to fix (tester)

- tests/test_flows.py:602 `test_journey_adopt_existing_code_then_build_a_feature`: a settled feature with `Screens: no` must have next move `/chef:design system`. tests/test_s3_commands.py `test_ac_006_the_next_move_for_a_settled_feature_without_screens_is_not_design` forbids it for the same state, and so does AC-006. Got `/chef:approve F-002`. Fix: expect `f"/chef:approve {fid}"`.
- tests/test_chef.py:273 `test_settling_needs_a_checklist_with_nothing_open`: the MVP is already settled (line before) when it runs `stage mvp settled` again and expects `checklists/mvp.md`. Got `mvp is settled; it can only move to designing, one stage at a time`. Fix: `self.set_stage("mvp", "shaping")` after `path.unlink()`.
- tests/test_s3_commands.py:331 `test_ac_009_checklist_refuses_what_is_not_the_mvp_or_a_feature`: expects no `*.md` in `checklists/`, but `init` creates `checklists/README.md` (templates/product/checklists/README.md). The refusals themselves pass. Fix: expect only `README.md`.
- With these 3 fixes in a temporary copy of the repository, all 3 pass, and test_s3_commands.py is 49/49.

## Commands run

- `python -m unittest discover -s tests`: 229 / 240 pass. 11 fail: the 3 above and 8 of the 9 baseline Windows failures (the ninth, test_every_chef_py_command_named_in_skills_and_design_exists, now passes).
- `python -m unittest` on test_s3_commands.py: 48 / 49.
- `node --check scripts/dashboard/app.js`: ok. The dashboard was not opened in a browser.
- idea to building by hand with chef.py on a temporary folder, then reopen and a question during build: as specified.

## Files changed

- scripts/chef.py, scripts/dashboard/app.js (StageFlow shows "not needed")
- skills/explore/SKILL.md and skills/shape/SKILL.md (new); skills/discover/SKILL.md (signpost)
- skills/approve, bug, build, chef, design, idea, start, vision (SKILL.md)
- templates/feature.md (`Screens` row), templates/retro.md, templates/product/checklists/README.md
- README.md (command table), DESIGN.md (`--item` added to the add-question example)

## For the reviewers

- chef.py flags changed: from now on this build's own commands need `task F-010 --item S3`, `guard F-010 --item S3`, `log --feature F-010 --item S3`, `lesson --feature F-010`.
- `has_criteria` (chef.py): every `###` heading under `## Items` counts as an item and needs a criterion; a list with no heading counts as one item. The MVP's features are held to the same rule, but not to `Screens`.
- `stage <feature> shaping` refuses on open points only, as AC-004 says: a complex feature with no checklist at all can enter shaping. `next` proposes `/chef:explore` in that case, and settling refuses it.
- `add-question --item` is refused before settled (kept from `gap`; the tester left it undecided). It does not check that the item is in the plan, as `gap` did not: a mistyped id pauses nothing.
- `chef.py checklist` prints `MISSING` instead of `OPEN` before a failed check, so `OPEN` marks only open points.
- Left for S6: "slice" and "gap" in messages, packets, JSON keys and the inbox card kind; templates/map.md and the `map_*` function names.
