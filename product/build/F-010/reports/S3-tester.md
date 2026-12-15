Result: fail

Full suite: 270 tests, 1 new failure, 8 known Windows failures (lessons.md:17: cp1252 reads, `/` against `\`, WinError 5 temp git, plugin-installed assumptions). Nothing else fails.

Failure
- tests/test_s3_verify.py test_ac_009_an_item_the_plan_does_not_have_is_refused (AC-009, item note r1): `chef.py add-question --feature F-001 --item S9 --title ...` on a build whose plan has only S1, S2 returns code 0 and writes Q-001. Output: `S9 is paused until it is settled: /chef:explore F-001`. Expected: refused, no question written.

The three suspected tests, judged against the criteria; all three were test errors, corrected:
- tests/test_flows.py test_journey_adopt_existing_code_then_build_a_feature: AC-006, a settled feature with `Screens: no` skips design, so the next move is `/chef:approve F-NNN`, not `/chef:design system`. Now expects `/chef:approve {fid}`.
- tests/test_chef.py test_settling_needs_a_checklist_with_nothing_open: it settled the MVP a second time while already settled, so the refusal named the stage, not the checklist. Now sets the stage back to shaping before the second settle.
- tests/test_s3_commands.py test_ac_009_checklist_refuses_what_is_not_the_mvp_or_a_feature: a new product's `checklists/` holds README.md by design. Now ignores README.md.

Added: tests/test_s3_verify.py (30 tests): add-question with empty/unknown/both targets, twice, a title with markup, CRLF checklists, settled with `Screens:` in odd case, settling twice, building twice, old commands and stage words refused, no `Item:`/`Topic:` stored, the idea and discover skills. All pass except the failure above.

Interface wording, not a failure: the packet says `plan --approve` on a shaping feature settles it. The CLI refuses `plan` before building (`F-001 is shaping; its plan is written once it is building`), and skills/approve/SKILL.md settles with `chef.py stage <item> settled`. The settling rule is tested through `stage settled` (tests/test_s3_commands.py TestSettling). The planner should fix the wording in S3 of plan.md.
