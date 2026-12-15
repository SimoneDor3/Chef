Result: pass

TESTS step, round 1. Tests are written and fail for the right reason (the missing behaviour). Run: `python -m unittest discover -s tests`.

## New file

- tests/test_s3_commands.py: 49 tests; 39 fail now, 10 pass (regressions kept as controls: positive settling, `stage later` refused, MVP id in dashboard, an idea stays at idea).
  - AC-004: TestShapingRefused. Fails: `stage F-001 shaping` exits 0 with open points ("0 != 1 : F-001: exploring -> shaping"); `skills/shape/SKILL.md` missing.
  - AC-005: TestSettling. Fails: settles with an item without criteria, with placeholder criteria, with no `Screens` row, with `Screens: maybe` ("0 != 1 : F-001: shaping -> settled"); approve skill has no `Screens` rule.
  - AC-006: TestNoScreens. Fails: "F-001 is settled; it can only move to designing, one stage at a time"; dashboard state has no "not needed"; `next` says `/chef:design system`; approve skill has no `Screens: no`.
  - AC-007: TestExplore. Fails: `skills/explore/SKILL.md` and `skills/shape/SKILL.md` missing.
  - AC-008: TestSignpost. Fails: discover skill is 92 lines, has no `/chef:explore`; other skills and chef.py still name `/chef:discover`.
  - AC-009: TestHelp, TestQuestionDuringBuild. Fails: `checklist` not a command (argparse exit 2), `map` and `gap` still listed, `add-question --item` unknown (exit 2), `log --slice` still accepted, build skill has no `add-question`, skills still name `chef.py map`/`chef.py gap`.
  - AC-010: TestIdea. Fails: `'explore now' not found` in skills/idea/SKILL.md.
  - AC-019: TestMilestoneOrFeature, TestFlags. Fails: skill hints still `<mvp | feature>`; `stage --help` has no word "milestone"; `log --feature/--milestone` and `lesson --feature/--milestone` unknown (exit 2).

## Existing tests updated to the new names (the builder may not edit tests)

- tests/test_chef.py: `map` -> `checklist`; `gap` test rewritten as `add-question --milestone mvp --item S2`; `/chef:discover` -> `/chef:explore`; skills list adds `explore` and `shape`; `set_screens` helper added; small-feature settle test sets `Screens: no`; internal calls `chef.map_checks` and `chef.open_gaps` replaced by `stage` output checks; `encoding="utf-8"` added in the docs-command test (it was one of the 9 Windows failures; it now passes the read).
- tests/test_flows.py: `--item <feature|mvp>` -> `--feature`/`--milestone`; `--slice` -> `--item`; `gap` -> `add-question --item`; `map` -> `checklist`; `/chef:discover` -> `/chef:explore`; adopt journey sets `Screens: no` before settling; dashboard inbox kind `gap` no longer named (asserts two cards, one `stuck`).
- tests/test_s2_layout.py, test_s2_r3.py, test_s2_verify.py: same renames. Two S2 tests that required `gap` to be refused before `settled` became: a plain question is accepted at every stage; a question with `--item` is accepted at settled or later.
- Dashboard JSON keys (`slice`, `slices`, event `slice`) are kept as they are: S6 owns the dashboard words.

## Baseline

Original 9 failures at HEAD (checked in a copy of HEAD): test_dashboard_escapes_and_shows_next_move, test_dashboard_has_a_theme_switch, test_every_chef_py_command_named_in_skills_and_design_exists, test_ten_commands_plus_the_shared_rules_skill, test_the_builder_never_edits_a_test, test_deps_names_the_fallback, test_deps_reports_missing, test_each_task_gets_a_packet_for_one_fresh_agent, test_skills_reports_curated_and_unknown_ecc_names. Now 191 -> 240 tests; every failure outside that list is a renamed command, flag or word the slice must add.

## Decisions I made where the packet is silent (builder and QA, check)

- `add-question --item` is accepted with `--feature` and with `--milestone mvp`, is always blocking, and is refused when it has `|` or a line break. Whether `--item` is refused before `settled` is not decided: not tested.
- `plan --approve` does not settle (the S3 note holds over the plan line); settling is `stage <feature> settled`.
- For a settled feature with `Screens: no`, `next` must not propose `/chef:design`, and must name the feature.
- Dashboard: designing and designed "not needed" is tested as the text `not needed` somewhere in `dashboard_state`, only for a `Screens: no` feature.
- `stage`, `checklist`, `reopen`, `plan` help must contain the word "milestone".
- The MVP is not required to carry a `Screens` row.
