Result: pass

## Commands

- `python -m unittest discover -s tests`: 638 tests, 630 pass. The 8 left (4 failures, 4 errors) also failed before this round's change.
- tests/test_s6_r2.py 21/21 (6 failed before), tests/test_words.py 18/18, no new exception.

## Changes, by finding

1. scripts/chef.py `closer`: "mvp.md filled in" leads to `/chef:shape mvp`. `next_move_full`: an open checklist point, open feature point or blocking question is named before any other missing check, so it leads to `/chef:explore`. The feature's goal, items, criteria and Screens already led to shape.
2. scripts/chef.py `require_way_back`: refuses in plain words when no `.git` is found in the product folder or above it. Other git errors keep git's own words.
3. templates/build-plan.md uses `{{NAME}}`; `cmd_plan` fills it with "the MVP" or the feature id.
4. scripts/chef.py `cmd_add_term`: `checklist_path` is now `index_path`.
5. scripts/chef.py `plan_lines`: the heading check of before S6 is back.
6. skills/build/SKILL.md step 4 (the findings say step 3): the sentence asked for.
7. DESIGN.md, Decisions: the sentence is now three.

## For the reviewers

- Finding 5: the word is written `"slice" + " |"`, which the existing exception `"slice"` allows. That exception's reason names the activity key only.
- Finding 5: no test failed on it; by reading, the S6 version skipped the same rows.
- Finding 1: the order change also applies to a feature with an open point and no goal: it now leads to explore, before to shape. No test covers the feature case.
- Not changed: the plan's title still reads `# Build plan: mvp`; "toolset.json written" still leads to `/chef:explore`, which writes that file.
