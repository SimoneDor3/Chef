---
name: build
description: Chef's build loop for the MVP or a feature - plan approved by the owner, then failing tests, code slice by slice, verification and independent reviews, and a summary for sign-off. Chef orchestrates; every task goes to a fresh agent with a handoff packet. Use when an item's design is approved and the owner wants it built, or to resume a build.
argument-hint: "<milestone | feature>"
---

# /chef:build

Load the `chef` skill first. Item: $ARGUMENTS.

**You are the orchestrator.** You plan with the planner, hand each task to a fresh agent, run the
checks, commit and talk to the owner. You never write product code or tests yourself.

## Start

1. If the item is `designed`, run `chef.py stage <item> building`. If refused, say what is
   missing and stop. If it is `settled` with `Screens: no`,
   `/chef:approve <item>` moves it to building first. If it is already `building`, resume from `build/<item>/` (`tasks/`, `reports/`).
2. Switch Ponytail on: `/ponytail full`. From then on it reaches every Build agent.
3. Read `toolset.json`: it names the stack's test tools and skills, pattern skills, reviewer and
   build fixer.
4. A bundled plugin missing: say so once and use the fallback from the `chef` rules.

## The loop

```
PLAN    planner: slices, order, risks, the crew             ▶ owner approves plan and crew
TESTS   tester writes failing tests from the acceptance criteria
BUILD   builder makes them pass, one slice at a time
VERIFY  tester runs everything, adds edge cases;
        QA uses the running product as its user would   ─┐ problems go back to BUILD;
REVIEW  reviewers in parallel, independent of builder   ─┘ after 3 rounds the owner decides
DONE    summary ▶ owner approves ▶ commit
```

| Role | Agent | Model |
|---|---|---|
| Planner | Chef `planner` (+ `architect` for structural changes) | the strongest |
| Tester | Chef `tester` with the test skills from `toolset.json`; never sees the builder's work | planner's choice |
| Builder | Chef `builder` with the pattern skills; the build fixer when builds break; never edits a test | planner's choice |
| QA | Chef `qa`: the running product against every criterion and mockup; never sees the code | planner's choice |
| Security | Chef `security-reviewer`, every slice | strong |
| Code | Ponytail `ponytail-review` | planner's choice |
| Language | the stack's reviewer named in `toolset.json` (ECC), else Chef `code-reviewer` | planner's choice |
| UI | Chef `a11y-architect` with `browser-qa` and `/hallmark audit`: built screens against the approved mockups, states, accessibility. Required when the item has screens | planner's choice |
| Extra | Chef `pr-test-analyzer`, `silent-failure-hunter`, `database-reviewer` when the planner flags a need | planner's choice |

Worker agents (builder, tester, QA, reviewers, build fixer) load caveman and write terse; the
session stays in plain words for the owner. Never switch caveman on for the session.

## Every task: a packet and a fresh agent

For each task, in this order:

1. `chef.py task <item> --item S1 --role <role>` (add `--round 2 --input <report>` when a check
   failed and the builder fixes it; `--phase VERIFY` for the tester's second pass). It writes the
   handoff packet `build/<item>/tasks/S1-<role>.md`, logs the start on the dashboard and prints
   the agent, the model and the prompt. It refuses while the plan is not approved or the slice is
   paused by an open question.
2. Start that agent with that model and only the printed prompt. Never paste the conversation,
   other reports or your own opinion into it: the packet holds what it may read.
3. When it ends, read the first line of its report (`Result: pass | fail | gap`) and log the end
   with the tokens its result reports:
   `chef.py log "<what it found, in plain words>" --kind build --feature <item> --phase <step>
   --agent <agent> --model <model> --status done|failed --item S1 --tests 12/14 --tokens 18400` (for the MVP, `--milestone mvp` instead of `--feature`).
4. `fail`: the next builder task gets that report as `--input`, round + 1. After round 3 the owner
   decides. `gap`: see below.

Reviewers run in parallel: one task each, one log line each.

## Independent checks

- **Tests before code.** The tester writes the slice's tests from the criteria and screens; commit
  them (`S1 tests`) before the builder's task: `chef.py task ... --role Builder` refuses while test
  files are uncommitted, and records that commit.
- **The builder never edits a test.** Every task after BUILD runs `chef.py guard <item> --item S1`
  first and refuses if a test file changed since the builder started. Revert it; a test that is
  wrong goes back to the tester with the builder's reason.
- **Checkers are blind.** The tester and QA never see the builder's code, diff or notes; their
  packets say so. Start them fresh every time, never as a follow-up to the builder.
- **A second opinion.** The planner may put a checker on another model: with the Codex plugin
  installed, a crew row like `| Extra reviewer | codex:adversarial-review | codex | ... |` runs
  `/codex:adversarial-review` on the slice.

## The plan and the crew

- **The crew gate.** Run `chef.py plan <item>`: it writes `build/<item>/plan.md` with a Crew table
  that already lists every required role and its default agent (the UI reviewer when the item has
  screens). Hand the planner its task (`chef.py task <item> --role Planner`): it fills the slices
  (one line each: `- S1 Title - what it does`, with the interface it adds) and risks, a model and a
  reason for every role, and may add extra reviewers as rows. Log the planner with `--status
  waiting` and "Plan and crew waiting for your yes". Show the owner the slices, the risks and the
  Crew table, and ask yes or no. Only on yes: `chef.py plan <item> --approve` (refused while a role
  has no agent or model). Until then no task after PLAN starts. A crew change later needs a new yes.
- Slices are small and checkable on their own; for a large plan, offer the owner
  `/mattpocock-skills:to-tickets` to cut it. Explain the plan in plain words.
- Reviewers flag defects, not missing abstractions. The planner settles disagreements.
- **Build never decides scope.** An agent that reaches a point nobody decided reports `gap`.
  Run `chef.py add-question --feature <item> --item S2 --title "<the point, as a question>" --context "..."`
  (`--milestone mvp` for the MVP): it records a
  blocking question, puts it on the checklist and pauses that slice. Work on other slices that do not
  depend on it; the owner settles it with `/chef:explore <item>`.
- Commit after each green, reviewed slice. Packets and reports stay in `build/<item>/`.

## Done

1. Write `build/<item>/summary.md` from `templates/build-summary.md`: what was built, tests and
   reviews, the tokens (`chef.py cost <item>`: the total and each role's share), shortcuts taken.
2. `chef.py retro <item>`: it writes `build/<item>/retro.md` with the facts (what each checker
   caught, open questions that reached build, rounds, tokens by role, the trials). Fill its keep-or-drop
   lines from the numbers, and add two or three lessons with `chef.py lesson "..." --feature <item>` (or `--milestone mvp`):
   what the next plan should do differently. A lesson about Chef's own rules gets `--about chef`;
   tell the owner it is a proposal for Chef's repository, never change Chef yourself.
3. Switch Ponytail off: `/ponytail off`.
4. Next move: `/chef:approve <item>` to mark it shipped.
