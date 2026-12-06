---
name: build
description: Chef's build loop for the MVP or a feature - plan approved by the owner, then failing tests, code slice by slice, verification and independent reviews, and a summary for sign-off. Use when an item's design is approved and the owner wants it built, or to resume a build.
argument-hint: "<mvp | feature>"
---

# /chef:build

Load the `chef` skill first. Item: $ARGUMENTS.

## Start

1. If the item is `designed`, run `chef.py stage <item> building`. If refused, say what is
   missing and stop. If it is already `building`, resume from `build/<item>/`.
2. Switch Ponytail on: `/ponytail full`. From then on it reaches every Build agent.
3. Map the code with Graphify (code only) and refresh it after each commit. Agents query it
   instead of reading files.
4. Read `toolset.json`: it names the stack's test skills, pattern skills, reviewer and build-fix agent.
5. Missing ECC, Ponytail or Graphify: say so once and use the fallback from the `chef` rules.
6. Keep the dashboard live: it shows the owner each step, and which agent is on it. Log every agent
   when it starts and when it ends, with the step, the slice and its model:
   `chef.py log "<its task, in plain words>" --kind build --item <item> --phase PLAN|TESTS|BUILD|VERIFY|REVIEW|DONE --agent <agent> --model <model> --status working|done|waiting|failed --slice S2 --round 1 --tests 12/14`. `--slice` takes the slice's id from the plan (or `2/5`); the
   dashboard shows its title and moves it across the slice board.
   Reviewers running in parallel each log their own line. `--role` is guessed from the agent's name
   (planner, tdd-guide, security-reviewer, ...); pass it for any other agent.

## The loop

```
PLAN    planner: slices, order, risks, the crew             ▶ owner approves plan and crew
TESTS   tester writes failing tests from the acceptance criteria
BUILD   builder makes them pass, one slice at a time
VERIFY  tester runs everything, adds edge cases         ─┐ problems go back to BUILD;
REVIEW  reviewers in parallel, independent of builder   ─┘ after 3 rounds the owner decides
DONE    summary ▶ owner approves ▶ commit
```

| Role | Agent | Model |
|---|---|---|
| Planner | ECC `planner` (+ `architect` for structural changes) | the strongest |
| Tester | ECC `tdd-guide` with the test skills from `toolset.json` | planner's choice |
| Builder | a builder agent with the pattern skills; the build-fix agent when builds break | planner's choice |
| Security | ECC `security-reviewer`, every slice | strong |
| Code | Ponytail `ponytail-review` | planner's choice |
| Language | the reviewer named in `toolset.json` | planner's choice |
| UI | ECC `a11y-architect` with `design:design-critique`, `design:accessibility-review` and ECC `browser-qa`: built screens against the approved mockups, states, accessibility. Required when the item has screens | planner's choice |
| Extra | ECC `pr-test-analyzer`, `silent-failure-hunter`, `database-reviewer` when the planner flags a need | planner's choice |

- **The crew gate.** Run `chef.py plan <item>`: it writes `build/<item>/plan.md` with a Crew table
  that already lists every required role and its default agent (the UI reviewer when the item has
  screens). The planner fills the slices (one line each: `- S1 Title - what it does`) and risks, a model and a reason for every role, and may add
  extra reviewers as rows. Log the planner with `--status waiting` and "Plan and crew waiting for
  your yes". Show the owner the slices, the risks and the Crew table, and ask yes or no. Only on yes:
  `chef.py plan <item> --approve` (refused while a role has no agent or model). Until then
  `chef.py log` refuses every step after PLAN. A crew change later needs a new yes.
  Slices are small and checkable on their own; for a large plan, offer the owner
  `/mattpocock-skills:to-tickets` to cut it. An item too big for one session gets a map first: ask
  the owner to run `/mattpocock-skills:wayfinder <item>`. Explain the plan in plain words.
- Reviewers flag defects, not missing abstractions. The planner settles disagreements.
- **Build never decides scope.** An agent that reaches a point nobody decided stops and says so.
  Run `chef.py gap <item> "<the point, as a question>" --slice S2 --context "..."`: it records a
  blocking question, puts it on the map and pauses that slice. Work on other slices that do not
  depend on it; the owner settles it with `/chef:discover <item>`.
- Commit after each green, reviewed slice. Keep test and review reports in `build/<item>/`.

## Done

1. Write `build/<item>/summary.md` from `templates/build-summary.md`: what was built, tests and
   reviews, cost, shortcuts taken.
2. Switch Ponytail off: `/ponytail off`.
3. Next move: `/chef:approve <item>` to mark it shipped.
