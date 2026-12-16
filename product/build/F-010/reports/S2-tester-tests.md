Result: pass

TESTS step, round 1. Tests written; each fails for the missing behaviour (old STAGES, no `old_layout`, no `move-over` subcommand, no `--milestone`/`--feature`, templates still `Topic`/`Item`, no `checklists/`, `## Slices`). Old `check` passes on the old-layout fixture, so a fixture fault is ruled out.

- tests/test_s2_layout.py:TestStages - AC-003 stored values: `chef.STAGES` is the eight words; `stage F-001` shows exploring/shaping/settled; new product stages are `{mvp: idea, F-001: idea}`.
- tests/test_s2_layout.py:TestProductFolder - AC-011: `init` (and `init --keep`) makes `checklists/`, no `topics.md` or `maps/`; fresh product passes `check`; `add-topic` and `topic` fail; `map mvp|F-001` writes `checklists/<item>.md`.
- tests/test_s2_layout.py:TestMilestoneOrFeature - AC-020: `add-question --milestone mvp | --feature F-NNN` stores `Milestone`/`Feature`, never `Item`/`Topic`; exactly one of the two, `--topic` refused; question and screen templates; `gap` stores `Feature`, refused below `settled`, accepted at `settled` and `building`.
- tests/test_s2_layout.py:TestItems - criteria read under `## Items` only (`chef.has_criteria`); plan has `## Items`, not `## Slices`; running build keeps ids S1/S2 and `task` writes `build/F-001/items.json`, not `slices.json`.
- tests/test_s2_layout.py:TestGuard - AC-015: `chef.old_layout(p)` for each of 7 marks (maps/, topics.md, `discovering`, `scoped`, `Item:`, `Topic:`, `slices.json`); status, check, next, dashboard, stage, plan, add-question, map, add-feature exit 1 with "Run /chef:start" and write nothing; `move-over` not stopped.
- tests/test_s2_layout.py:TestMoveOver - AC-016/017/021 on a hand-built old product in a git repo: no-`--yes` lists all changes and writes nothing; `--yes` makes exactly one commit, clean tree, `check` ends "0 problem(s)"; stage, maps, topics (covered `[x]` naming D-001, open `[ ]`), `Item:` lines, `### F-NNN.n` kept, flat list becomes `F-001.1`, build `## Items` and `items.json`; dirty tree refused with nothing written; second `--yes` no new commit; sessions, activity log, build reports and tasks byte-identical; every question has one of Milestone/Feature (Q-001, Q-002, Q-004 mvp; Q-003 F-002); `next` after the move mentions mvp and "sort", and not when no question is on the MVP.

Current failures (expected, 45 failures and 10 errors counting subtests), exact first errors:
- `AttributeError: module 'chef' has no attribute 'old_layout'` (TestGuard marks, fixture, fresh-product test)
- `AssertionError: 2 != 0 : ('move-over', '--yes')` (argparse: no such command) across TestMoveOver
- `AssertionError: 0 != 1 : the sample product: MVP idea` (guard does not stop `status`)
- `AssertionError: Lists differ: ['idea', 'discovering', 'scoped', ...] != ['idea', 'exploring', 'shaping', 'settled', ...]`
- `AssertionError: False is not true : checklists/ missing`
- `AssertionError: 2 != 0 : ('add-question', '--milestone', 'mvp', ...)`
- `AssertionError: '| Topic |' unexpectedly found` (templates/question.md); `'| Item |'` in templates/screen.md
- `AssertionError: '## Items' not found` (plan template)

Assumptions the builder must match (not stated in the plan; say if wrong):
1. `chef.old_layout(p)` takes a `Product`; `chef.has_criteria(text)` keeps its name and now reads `## Items`.
2. `map` keeps its name in S2 and writes `checklists/<item>.md`.
3. `move-over` without `--yes` exits 0; `--yes` on a dirty tree or a second time exits non-zero or does nothing, with no new commit.
4. `next` after the move prints "sort" and "mvp" while a question sits on the MVP.
5. Guard test covers `status check next dashboard stage plan add-question map add-feature`; `detect` and `init` are not tested.
6. Old tests in tests/test_chef.py and tests/test_flows.py use `--topic`, `topics.md`, `discovering`: they must be updated in the build step; not touched here.

## Orchestrator's note for round 2

Point 6 is tester work, because the builder may never edit a test. Update tests/test_chef.py and
tests/test_flows.py to S2's layout (stages, checklists, Milestone:/Feature:, Items, no topics);
drop only the assertions about topic behaviour that S2 removes, and list each one. Keep every
other behaviour covered. Leave map, gap and /chef:discover as they are: S3 renames them.
