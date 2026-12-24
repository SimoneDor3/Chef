---
name: build
description: Chef's build loop for the MVP or a feature - plan approved by the owner, then failing tests, code item by item, verification and independent reviews, and a summary for sign-off. Chef orchestrates; every task goes to a fresh agent with a handoff packet. Use when the MVP or a feature is ready to build and the owner wants it built, or to resume a build.
argument-hint: "<milestone | feature>"
---

# /chef:build

Load the `chef` skill first. Target: $ARGUMENTS. `<id>` below is `mvp` or the feature's id.

**You are the orchestrator.** You plan with the planner, hand each task to a fresh agent, run the
checks, commit and talk to the owner. You never write product code or tests yourself.

## Start

1. If it is `designed`, run `chef.py stage <id> building`. If refused, say what is
   missing and stop. If it is `settled` with `Screens: no`,
   `/chef:approve <id>` moves it to building first. If it is already `building`, resume from `build/<id>/` (`tasks/`, `reports/`).
2. Switch Ponytail on: `/ponytail full`. From then on it reaches every Build agent.
3. Read `toolset.json`: it names the stack's test tools and skills, pattern skills, reviewer and
   build fixer.
4. A bundled plugin missing: say so once and use the fallback from the `chef` rules.

## The loop

```
PLAN    planner: order of the items, risks, the crew        ▶ owner approves plan and crew
TESTS   tester writes failing tests from the acceptance criteria
BUILD   builder makes them pass, one item at a time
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
| Security | Chef `security-reviewer`, every item | strong |
| Code | Ponytail `ponytail-review` | planner's choice |
| Language | the stack's reviewer named in `toolset.json` (ECC), else Chef `code-reviewer` | planner's choice |
| UI | Chef `a11y-architect` with `browser-qa`, and `/hallmark audit` when installed: built screens against the approved mockups, states, accessibility. Required when there are screens | planner's choice |
| Extra | Chef `pr-test-analyzer`, `silent-failure-hunter`, `database-reviewer` when the planner flags a need | planner's choice |

Worker agents (builder, tester, QA, reviewers, build fixer) load caveman and write terse; the
session stays in plain words for the owner. Never switch caveman on for the session.

## Every task: a packet and a fresh agent

For each task, in this order:

1. `chef.py task <id> --item F-NNN.n --role <role>` (add `--round 2 --input <report>` when a check
   failed and the builder fixes it; `--phase VERIFY` for the tester's second pass). It writes the
   handoff packet `build/<id>/tasks/F-NNN.n-<role>.md`, logs the start on the dashboard and prints
   the agent, the model and the prompt. It refuses while the plan is not approved or the item is
   paused by an open question.
2. Start that agent with that model and only the printed prompt. Never paste the conversation,
   other reports or your own opinion into it: the packet holds what it may read.
3. When it ends, read the first line of its report (`Result: pass | fail | question`) and log the end
   with the tokens its result reports:
   `chef.py log "<what it found, in plain words>" --kind build --feature <id> --phase <step>
   --agent <agent> --model <model> --status done|failed --item F-NNN.n --tests 12/14 --tokens 18400` (for the MVP, `--milestone mvp` instead of `--feature`).
4. `fail`: the next builder task gets that report as `--input`, round + 1. After round 3 the owner
   decides. `question`: see below. A first line that is none of the three comes from an earlier Chef:
   read it as `question`.

Reviewers run in parallel: one task each, one log line each.

## Independent checks

- **Tests before code.** The tester writes the item's tests from the criteria and screens; commit
  them (`F-NNN.n tests`) before the builder's task: `chef.py task ... --role Builder` refuses while test
  files are uncommitted, and records that commit.
- **The builder never edits a test.** Every task after BUILD runs `chef.py guard <id> --item F-NNN.n`
  first and refuses if a test file changed since the builder started. Revert it; a test that is
  wrong goes back to the tester with the builder's reason.
- **Checkers are blind.** The tester and QA never see the builder's code, diff or notes; their
  packets say so. Start them fresh every time, never as a follow-up to the builder.
- **A second opinion.** The planner may put a checker on another model: with the Codex plugin
  installed, a crew row like `| Extra reviewer | codex:adversarial-review | codex | ... |` runs
  `/codex:adversarial-review` on the item.

## The plan and the crew

- **The crew gate.** Run `chef.py plan <id>`: it writes `build/<id>/plan.md` with a Crew table
  that already lists every required role and its default agent (the UI reviewer when there are
  screens). Hand the planner its task (`chef.py task <id> --role Planner`): it puts the
  items of the feature file in order (one line each: `- F-NNN.n Title - how`, with the interface it
  adds), may propose splitting one that is too big, and writes the risks, a model and a reason for
  every role. It may add extra reviewers as rows. Log the planner with `--status
  waiting` and "Plan and crew waiting for your yes". Show the owner the items, the risks and the
  Crew table, and ask yes or no. Only on yes: `chef.py plan <id> --approve` (refused while a role
  has no agent or model). Until then no task after PLAN starts. A crew change later needs a new yes, and so does a changed split.
- Items are small and checkable on their own; for a large plan, offer the owner
  `/mattpocock-skills:to-tickets` to cut it. Explain the plan in plain words.
- Reviewers flag defects, not missing abstractions. The planner settles disagreements.
- **Build never decides scope.** An agent that reaches a point nobody decided reports `question`.
  Run `chef.py add-question --feature <id> --item F-NNN.n --title "<the point, as a question>" --context "..."`
  (`--milestone mvp` for the MVP): it records a
  blocking question, puts it on the checklist and pauses that item. Work on other items that do not
  depend on it; the owner settles it with `/chef:explore <id>`.
- Commit after each green, reviewed item. Packets and reports stay in `build/<id>/`.

## Done

1. Write `build/<id>/summary.md` from `templates/build-summary.md`: what was built, tests and
   reviews, the tokens (`chef.py cost <id>`: the total and each role's share), shortcuts taken.
2. `chef.py retro <id>`: it writes `build/<id>/retro.md` with the facts (what each checker
   caught, open questions that reached build, rounds, tokens by role, the trials). Fill its keep-or-drop
   lines from the numbers, and add two or three lessons with `chef.py lesson "..." --feature <id>` (or `--milestone mvp`):
   what the next plan should do differently. A lesson about Chef's own rules gets `--about chef`;
   tell the owner it is a proposal for Chef's repository, never change Chef yourself.
3. Switch Ponytail off: `/ponytail off`.
4. Next move: `/chef:approve <id>` to mark it shipped.
